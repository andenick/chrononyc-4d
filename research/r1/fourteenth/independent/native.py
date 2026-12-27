"""Rebuild every crop via independent pixel addressing, verify the catalog, inspect images."""
from identity import *
from shapely.geometry import Point
from PIL import Image,ImageDraw
import cv2

def rates(actual,expected):
    diff=np.abs(actual.astype('i2')-expected)
    def test(dx,dy):
        return round(float(np.abs(actual[4:-4,4:-4].astype('i2')-expected[4+dy:252+dy,4+dx:252+dx]).mean()),4)
    return dict(mae=round(float(diff.mean()),5),p99=int(np.percentile(diff,99)),
        max_delta=int(diff.max()),interior=test(0,0),shifts=[test(x,y) for x,y in [(4,0),(-4,0),(0,4),(0,-4)]])

def audit(root,cache,catalog,out):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    path=cache/'sources.json'
    sources=read(path)
    assert digest(path)==digest(HERE.parent/'change/sources.json')
    assert not sources['public'] and not sources['accepted'] and sources['zoom']==18 and sources['size']==256
    identities=json.loads(json.dumps(prep(root)))
    assert identities==read(HERE/'identity.json')
    assert sources['catalog_sha256']==digest(catalog)
    meta=read(catalog)['results']
    assert set(map(int,sources['layers']))==set(LAYERS)
    for yr,row in sources['layers'].items():
        service,=[m for m in meta if m['id']==row['item'] and m['url']==row['url'] and
            m['title']==row['title'] and m['owner']=='maps.nyc.data' and m['access']=='public']
        assert sources['terms'] in service.get('licenseInfo','')
        assert yr in row['title'] and ('2002' in row['title'])==(yr=='2001')
    loaded={}
    result=dict(inputs=digest(path),accepted=False,public=False,sites={})
    for bn,case in identities['sites'].items():
        u,v=case['origin']
        src=sources['cases'][bn]
        assert src['bin']==bn and src['uid']==case['source']['id'] and src['area']==case['area']
        assert src['origin']==[u,v] and set(map(int,src['frames']))==set(LAYERS)
        pol=lambda p:unary_union([Polygon(g[0],g[1:]) for g in p])
        geometry=pol(case['current'])
        err=geometry.hausdorff_distance(pol(src['outlines']))
        assert err<1
        assert geometry.contains(Point(case['center']))
        info=result['sites'][bn]=dict(max_vertex_error=round(err,7),
             neighbor_inside=geometry.covers(Point(case['near'])),frames={})
        assert not info['neighbor_inside']
        sheet=Image.new('RGB',(256*4,280*4),'#111a26')
        draw=ImageDraw.Draw(sheet)
        for i,yr in enumerate(LAYERS):
            layer=sources['layers'][str(yr)]
            frame=src['frames'][str(yr)]
            files=set()
            yy,xx=np.mgrid[v:v+256,u:u+256]
            pixels=np.zeros((256,256,3),dtype=np.uint8)
            hit=np.zeros((256,256),dtype=np.uint8)
            for x,y in case['tiles']:
                name=f'{yr}_{x}_{y}.tile'
                files.add(name)
                f=cache/'raw'/name
                t=sources['tiles'][name]
                assert t['url']==layer['url']+'/tile/18/'+str(y)+'/'+str(x)
                assert digest(f)==t['sha256'] and t['bytes']==f.stat().st_size
                if name not in loaded:
                    rgb=cv2.imread(str(f),cv2.IMREAD_UNCHANGED)
                    assert rgb.shape[:2]==(256,256) and np.ptp(rgb)>0
                    if rgb.ndim==2:rgb=cv2.cvtColor(rgb,cv2.COLOR_GRAY2BGR)
                    if rgb.shape[2]==4:assert np.min(rgb[:,:,3])==255
                    loaded[name]=rgb[:,:,:3]
                region=(xx//256==x)&(yy//256==y)
                pixels[region]=loaded[name][yy[region]%256,xx[region]%256]
                hit[region]+=1
            assert np.all(hit==1) and files==set(frame['tiles']) and len(files)==len(frame['tiles'])
            p=cache/'crops'/bn/(str(yr)+'.png')
            assert digest(p)==frame['sha256']
            actual=cv2.imread(str(p))
            info['frames'][yr]=rates(actual,pixels)
            x,y=i%4*256,i//4*280
            sheet.paste(Image.fromarray(actual[:,:,::-1]),(x,y+24))
            draw.text((x+4,y+4),bn+'    '+('2001-02' if yr==2001 else str(yr)),fill='white')
        # Append modern inspection key. Pale line = anchor, orange = prior, circle = wrong neighboring record.
        key=Image.open(cache/'crops'/bn/'2024.png').convert('RGB')
        d=ImageDraw.Draw(key)
        for item,c in [(case['current'],'#64ffef'),*[(f['regions'],'#fba657') for f in case['former']]]:
            for part in item:
                for ring in part:d.line([tuple(v) for v in ring],fill=c,width=2)
        i,j=case['near'];d.ellipse([i-6,j-6,i+6,j+6],outline='#f05980',width=2)
        sheet.paste(key,(512,864))
        draw.text((516,844),'2024    Modern / earlier / neighbor',fill='white')
        sheet.save(out/(bn+'.png'))
    assert set(loaded)==set(sources['tiles'])
    result['tile_count']=len(loaded)
    save(out/'native.json',result)

if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
