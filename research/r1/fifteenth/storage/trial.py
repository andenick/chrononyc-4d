"""Offline transport bound for an exact private site, including invalid-response checks."""
import json, sys, gzip, ctypes as c, re
from pathlib import Path
from collections import defaultdict,Counter
from hashlib import sha256
from struct import pack,unpack_from
import zstandard as zst

HERE=Path(__file__).resolve().parent
MIB=1024**2
MAX=10_000_000
read=lambda p:json.loads(p.read_bytes())
d=lambda b:sha256(b).hexdigest()
compact=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
opt='materials_ktx2_2k/'
def safe(k):
    if not re.fullmatch(r'[A-Za-z0-9_.\-/]+',k) or set(k.split('/'))&{'','.','..'}:raise ValueError(k)
    return k

def inventory(root):
    result={}
    for f in sorted(root.rglob('*')):
        assert not f.is_symlink()
        if not f.is_file():continue
        k=safe(f.relative_to(root).as_posix())
        body=f.read_bytes()
        assert 0<len(body)<=MAX
        result[k]=body
    return result

# Debian libbrotli. Node's zlib also supports these standard RFC 7932 bodies.
enc=c.CDLL('libbrotlienc.so.1').BrotliEncoderCompress
dec=c.CDLL('libbrotlidec.so.1').BrotliDecoderDecompress
formats=[c.c_size_t,c.c_char_p,c.POINTER(c.c_size_t),c.c_void_p]
enc.argtypes=[c.c_int,c.c_int,c.c_int]+formats
dec.argtypes=formats
def br(body):
    n=c.c_size_t(len(body)+65536)
    out=c.create_string_buffer(n.value)
    if enc(9,22,0,len(body),body,c.byref(n),out)!=1:raise ValueError('Brotli compression')
    return out.raw[:n.value]
def unbr(body,n):
    out=c.create_string_buffer(n)
    size=c.c_size_t(n)
    if dec(len(body),body,c.byref(size),out)!=1 or size.value!=n:raise ValueError('Brotli decode')
    return out.raw
z=zst.ZstdCompressor(level=16,write_checksum=True)
uz=zst.ZstdDecompressor()
def restore(method,b,n):
    if method=='identity':return b
    if method=='gzip':return gzip.decompress(b)
    if method=='br':return unbr(b,n)
    if method=='zstd':return uz.decompress(b,max_output_size=n)
    raise ValueError('Unknown method')

def candidates(raw):
    for name,blob in [('identity',raw),('gzip',gzip.compress(raw,compresslevel=9,mtime=0)),
                      ('br',br(raw)),('zstd',z.compress(raw))]:
        if restore(name,blob,len(raw))!=raw:raise ValueError('Round trip')
        yield name,blob

def verify(wire,expected):
    size,=unpack_from('<I',wire)
    index=json.loads(gzip.decompress(wire[4:4+size]))
    if set(index)!=set(expected):raise ValueError('Paths')
    for k,(digest,method,at,n,raw) in index.items():
        safe(k)
        if not 0<raw<=MAX or at<0 or n<=0:raise ValueError('Bad range')
        start=4+size+at
        body=restore(method,wire[start:start+n],raw)
        if d(body)!=digest or body!=expected[k]:raise ValueError('Bad body')
    return len(index)

def build(files):
    best={}
    rows={}
    seen={}
    payload=bytearray()
    for k,b in files.items():
        h=d(b)
        if h not in best:
            codes=dict(candidates(b))
            choice=min(codes,key=lambda key:len(codes[key]))
            sizes={key:len(value) for key,value in codes.items()}
            best[h]=(choice,len(payload),len(codes[choice]),len(b),sizes)
            payload.extend(codes[choice])
        choice,at,n,raw,sizes=best[h]
        seen[k]=[h,choice,at,n,raw]
        rows[k]=dict(digest=h,method=choice,bytes=raw,best=n,
            gzip=min(raw,sizes['gzip']),br=min(raw,sizes['br']),zstd=min(raw,sizes['zstd']))
    header=gzip.compress(compact(seen),compresslevel=9,mtime=0)
    wire=pack('<I',len(header))+header+payload
    paths=verify(wire,files)
    print('archive',len(wire),'paths',paths,'unique',len(best),flush=True)
    report=dict(bytes=len(wire),payload=len(payload),framing=4+len(header),paths=paths,
        sha256=d(wire),deficit=len(wire)-45*MIB,methods=dict(Counter(r['method'] for r in rows.values())))
    return report,rows,wire,seen

def solid(files):
    # Cross-file comparison. Prefix each original, even aliases, with name and body lengths.
    buf=bytearray()
    for k in sorted(files,key=lambda k:(Path(k).suffix,k)):
        buf.extend(pack('<HI',len(k),len(files[k])))
        buf.extend(k.encode())
        buf.extend(files[k])
    payload=zst.ZstdCompressor(level=19,write_checksum=True).compress(buf)
    back=uz.decompress(payload)
    assert back==buf
    n=0;recovered={}
    while n<len(back):
        a,b=unpack_from('<HI',back,n);n+=6
        k=safe(back[n:n+a].decode());n+=a
        recovered[k]=back[n:n+b];n+=b
    assert n==len(buf) and recovered==files
    return dict(bytes=len(payload),deficit=len(payload)-45*MIB,sha256=d(payload))

def report(rows,keys,active=False):
    keys=set(keys)
    ids={rows[k]['digest']:k for k in keys}
    r=dict(files=len(keys),unique=len(ids))
    for col in ['bytes','gzip','br','zstd','best']:
        r[col]=sum(rows[k][col] for k in keys)
        r['unique_'+col]=sum(rows[k][col] for k in ids.values())
    if active:r['excess_vs_25MiB']={col:r[col]-25*MIB for col in ['bytes','gzip','best']}
    return r

def dates(files):
    for k,b in files.items():
        if not k.endswith('/scene.json'):continue
        for r in json.loads(b).get('dates',{}).get('cases',[]):
            if d(files[r['path']])!=r['sha256']:raise ValueError('Date mismatch')
def meshes(files):
    for k,b in files.items():
        if not k.endswith('/tileset.json'):continue
        for r in json.loads(b)['root']['children']:
            if str(Path(k).parent/r['content']['uri']) not in files:raise ValueError('Missing mesh')
def negatives(files,wire,index):
    dates(files);meshes(files)
    results={}
    def rejects(label,fn,*args):
        try:fn(*args)
        except (ValueError,OSError,EOFError,zst.ZstdError):
            results[label]=True
        else:raise AssertionError(label)
    rejects('parent path',safe,'review/../index.html')
    trial=dict(files); del trial[next(k for k in files if k.startswith('tilesets/') and k.endswith('.glb'))]
    rejects('missing mesh',meshes,trial)
    trial=dict(files);a,b=sorted(k for k in files if '/dates-' in k and k.endswith('webp'))[:2]
    trial[a]=files[b];rejects('swapped WebP',dates,trial)
    _,method,at,n,_=next(row for row in index.values() if row[1]=='br')
    damage=bytearray(wire);damage[4+unpack_from('<I',wire)[0]+at+n//2]^=1
    rejects('corrupt br',verify,bytes(damage),files)
    return results

def main(app,qa,out):
    all_files=inventory(app/'site')
    compact_files=inventory(app/'pack')
    full=read(qa/'full.json')
    short=read(qa/'comparison.json')
    pins={k:d(b) for k,b in all_files.items()}
    assert pins==full['files']
    assert {k:dict(bytes=len(b),sha256=d(b)) for k,b in compact_files.items()}==short['files']
    files={k:v for k,v in all_files.items() if not k.startswith(opt)}
    assert sum(map(len,files.values()))==full['default_tree_bytes']
    changed={k:len(files[k])-len(b) for k,b in compact_files.items() if k!='index.html' and files[k]!=b}
    assert all(k.endswith('/scene.json') and json.loads(files[k])==json.loads(compact_files[k]) for k in changed)
    assert 1<=len(files)<len(all_files)
    output=dict(compact_reserialized_scenes=changed,accepted=False,public=False,scope=d((HERE/'design.json').read_bytes()),
         source={k:d((qa/(k+'.json')).read_bytes()) for k in ['full','comparison']},
         inventory=d(compact({k:d(b) for k,b in files.items()})),
         excluded_2k_bytes=sum(len(v) for k,v in all_files.items() if k.startswith(opt)))
    indexed,rows,wire,index=build(files)
    output.update(indexed=indexed,full=report(rows,files),negative=negatives(files,wire,index))
    ext={Path(k).suffix for k in files}
    output['extensions']={e:report(rows,(k for k in files if k.endswith(e))) for e in sorted(ext)}
    groups={k.split('/')[0] for k in files}
    output['folders']={e:report(rows,(k for k in files if k.split('/')[0]==e)) for e in sorted(groups)}
    for name,types in [('raster',{'.png','.webp','.jpg','.jpeg'}),('raster_texture',{'.png','.webp','.jpg','.jpeg','.ktx2'})]:
        output[name]=report(rows,(k for k in files if Path(k).suffix in types))
    dup=defaultdict(list)
    for k,r in rows.items():dup[r['digest']].append(k)
    output['aliases']={h:paths for h,paths in dup.items() if len(paths)>1}
    print(output['full'],output['raster_texture'],flush=True)
    output['solid']=solid(files)
    print('solid',output['solid'],flush=True)
    # Save independent costs under scratch for the separate reachability walk.
    out.mkdir(exist_ok=True)
    (out/'costs.json').write_bytes(compact(rows))
    (out/'delivery.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
