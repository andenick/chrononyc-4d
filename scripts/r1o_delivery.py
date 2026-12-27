"""Build a byte-preserving private archive or serve it locally from a trusted manifest pin."""
from argparse import ArgumentParser
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip
import json
import re
import zlib

ROOT=Path(__file__).resolve().parents[1]
MAX=10_000_000
TYPES={
    '.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8',
    '.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8',
    '.wasm':'application/wasm','.json':'application/json','.geojson':'application/geo+json',
    '.ktx2':'image/ktx2','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp',
    '.glb':'model/gltf-binary','.gz':'application/gzip','.svg':'image/svg+xml',
}


def digest(data):
    return sha256(data).hexdigest()


def valid(key):
    return (re.fullmatch(r'[a-zA-Z0-9_./-]+',key) and not key.startswith('materials_ktx2_2k/')
            and not set(key.split('/'))&{'','.','..'})


def read(path):
    if path.is_symlink() or not path.is_file() or not 0<path.stat().st_size<=MAX:
        raise ValueError('Invalid file or size')
    return path.read_bytes()


def encode(doc):
    return (json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n').encode()


def decode(dest,row):
    if dest.is_symlink() or (dest/'blobs').is_symlink() or not re.fullmatch('[a-f0-9]{64}',row['blob']):
        raise ValueError('Invalid blob path')
    coded=read(dest/'blobs'/row['blob'])
    if digest(coded)!=row['blob'] or len(coded)!=row['stored']:
        raise ValueError('Stored content mismatch')
    if row['coding']=='gzip':
        stream=zlib.decompressobj(31)
        data=stream.decompress(coded,MAX+1)
        if not stream.eof or stream.unused_data:
            raise ValueError('Invalid gzip member')
    elif row['coding']=='identity':
        data=coded
    else:
        raise ValueError('Unknown encoding')
    if len(data)!=row['bytes'] or len(data)>MAX or digest(data)!=row['sha256']:
        raise ValueError('Source content mismatch')
    return data,coded


def pinned(dest,pin):
    if dest.is_symlink():
        raise ValueError('Invalid archive')
    raw=read(dest/'manifest.json')
    if digest(raw)!=pin:
        raise ValueError('Manifest pin mismatch')
    return raw


def verify(dest,pin):
    raw=pinned(dest,pin)
    doc=json.loads(raw)
    if encode(doc)!=raw or doc['version']!=1 or doc['public'] is not False or 'index.html' not in doc['files']:
        raise ValueError('Invalid archive or missing index')
    for key,row in doc['files'].items():
        if not valid(key):
            raise ValueError('Invalid public path')
        decode(dest,row)
    return doc['files']


def build(site:Path,dest:Path):
    """Create a new archive outside the repository. Never overwrite a previous archive."""
    if site.is_symlink() or dest.is_symlink() or not site.is_dir():
        raise ValueError('Invalid root')
    site=site.resolve()
    dest=dest.resolve()
    if dest.is_relative_to(ROOT) or dest.is_relative_to(site) or site.is_relative_to(dest):
        raise ValueError('Choose a separate private destination')
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        raise ValueError('Destination not empty')
    dest.parent.mkdir(exist_ok=True,parents=True)
    files={}
    with TemporaryDirectory(dir=dest.parent,prefix='.delivery-') as td:
        stage=Path(td)
        (stage/'blobs').mkdir()
        for path in sorted(site.rglob('*')):
            if path.is_symlink():
                raise ValueError('Link in site')
            key=path.relative_to(site).as_posix()
            if path.is_dir() or key.startswith('materials_ktx2_2k/'):
                continue
            if not valid(key):
                raise ValueError('Invalid site path')
            data=read(path)
            coded=gzip.compress(data,compresslevel=9,mtime=0)
            coding='gzip'
            if len(coded)>=len(data):
                coded=data
                coding='identity'
            else:
                # CPython 3.11–3.12 may emit a platform-specific OS byte.
                coded=coded[:9]+b'\xff'+coded[10:]
            h=digest(coded)
            target=stage/'blobs'/h
            if not target.exists():
                target.write_bytes(coded)
            files[key]=dict(bytes=len(data),sha256=digest(data),stored=len(coded),coding=coding,blob=h)
        manifest=encode(dict(version=1,public=False,files=files))
        (stage/'manifest.json').write_bytes(manifest)
        pin=digest(manifest)
        verify(stage,pin)
        stage.rename(dest)
    return pin


def accepts_gzip(value):
    choices={}
    for item in value.lower().split(','):
        token,_,params=item.partition(';')
        try:
            weight=float(params.strip().removeprefix('q=')) if params else 1
        except ValueError:
            weight=0
        choices[token.strip()]=0<weight<=1
    return choices.get('gzip',choices.get('*',False))


def interval(value,size):
    m=re.fullmatch(r'bytes=(\d{0,15})-(\d{0,15})',value)
    if m:
        a,b=m.groups()
        if a:
            start=int(a)
            end=min(size-1,int(b)) if b else size-1
            if start<=end:
                return start,end
        elif b and int(b):
            return max(0,size-int(b)),size-1
    return None


def server(dest:Path,pin:str,port=0):
    """Validate every body now and recheck the pin and requested body before each response."""
    dest=dest.absolute()
    files=verify(dest,pin)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def reply(self,status,data=b'',headers=None):
            self.send_response(status)
            self.send_header('Cache-Control','private, no-cache, must-revalidate' if status in (200,206,304) else 'no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.send_header('Vary','Accept-Encoding')
            for name,value in (headers or {}).items():
                self.send_header(name,value)
            if status!=304:
                self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            if self.command=='GET' and data:
                try:
                    self.wfile.write(data)
                except (BrokenPipeError,ConnectionResetError):
                    pass

        def do_GET(self):
            host=self.headers.get('Host','')
            if (self.headers.get_all('Host')!=[host] or
                    host not in {f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'} or
                    self.headers.get_all('Origin') not in (None,['http://'+host]) or
                    self.headers.get('Sec-Fetch-Site')=='cross-site'):
                return self.reply(403)
            # Inspect the original request target before BaseHTTPRequestHandler normalizes //.
            path=self.requestline.split()[1].split('?',1)[0]
            key='index.html' if path=='/' else path[1:]
            if not path.startswith('/') or not valid(key) or key not in files:
                return self.reply(404)
            row=files[key]
            try:
                pinned(dest,pin)
                raw,coded=decode(dest,row)
            except (OSError,ValueError,zlib.error):
                return self.reply(500)
            span=self.headers.get('Range')
            identity='"'+row['sha256']+'"'
            if span is not None and self.headers.get('If-Range',identity)!=identity:
                span=None
            use_gzip=span is None and row['coding']=='gzip' and accepts_gzip(self.headers.get('Accept-Encoding',''))
            body=coded if use_gzip else raw
            etag='"'+row['blob']+'"' if use_gzip else identity
            h={'Content-Type':TYPES.get(Path(key).suffix.lower(),'application/octet-stream'),
               'Accept-Ranges':'bytes','ETag':etag}
            if use_gzip:
                h['Content-Encoding']='gzip'
            tags={v.strip().removeprefix('W/') for v in self.headers.get('If-None-Match','').split(',')}
            if tags&{'*',etag}:
                return self.reply(304,headers=h)
            if span is not None:
                pair=interval(span,len(body))
                if not pair or len(self.headers.get_all('Range'))!=1:
                    return self.reply(416,headers={'Content-Range':f'bytes */{len(body)}'})
                i,j=pair
                h['Content-Range']=f'bytes {i}-{j}/{len(body)}'
                return self.reply(206,body[i:j+1],h)
            return self.reply(200,body,h)

        do_HEAD=do_GET

    return ThreadingHTTPServer(('127.0.0.1',port),Handler)


def main():
    cli=ArgumentParser(description=__doc__)
    cmds=cli.add_subparsers(dest='operation',required=True)
    make=cmds.add_parser('build')
    make.add_argument('site',type=Path)
    make.add_argument('dest',type=Path)
    serve=cmds.add_parser('serve')
    serve.add_argument('dest',type=Path)
    serve.add_argument('--pin',required=True)
    serve.add_argument('--port',type=int,default=0)
    args=cli.parse_args()
    if args.operation=='build':
        print(build(args.site,args.dest))
    else:
        with server(args.dest,args.pin,args.port) as handle:
            print(f'http://127.0.0.1:{handle.server_port}/',flush=True)
            handle.serve_forever()


if __name__=='__main__':
    main()
