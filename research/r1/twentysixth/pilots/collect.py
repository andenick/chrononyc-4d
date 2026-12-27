"""Pin and assemble 12 unregistered reference crops from the reserved OTI epochs."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
from urllib.request import urlopen
from urllib.parse import urlencode
import io,json,sys
from PIL import Image
from r1b_epochs import grid,HOST,LAYERS
D=Path(__file__).resolve().parent
R=D.parents[1]
def read(f):return json.loads(f.read_bytes())
def pin(f):return sha256(f.read_bytes()).hexdigest()
assert pin(D/'design.json')=='2f3b4975f337c9c06ce3deafc480413c4b6a50a1fc498735ed2331ccbe6cbc9c'
SITES={'BX01':'bldg_bx_b2965_2117970','BK01':'bldg_bk_gap_bailey_fountain_1932','BK02':'bldg_bk_gap_mckim_columns_1901'}
def get(path,url,fetch):
    if fetch and not path.is_file():
        with urlopen(url,timeout=20) as response:data=response.read(500001)
        assert len(data)<=500000
        path.write_bytes(data)
    return {'url':url,'sha256':pin(path),'bytes':path.stat().st_size,'utc':datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()}
def build(pack,base,dest,fetch):
    assert not dest.resolve().is_relative_to(R.parents[1])
    prior=read(R/'second/epochs/epochs.json')
    catalog=base/'r1b/epochs/catalog'
    assert pin(catalog)==prior['catalog_sha256']
    output=dict(public=False,accepted=False,terms=prior['terms'],sites={})
    for key,uid in SITES.items():
        slug='charlotte_st' if key=='BX01' else 'eastern_pkwy'
        path=pack/'review'/slug/'scene.json'
        assert pin(path)==read(R/'twentyfourth/verification/revised.json')['inputs']['pack/review/'+slug+'/scene.json']
        scene=read(path)
        row,=[r for r in scene['records'] if r['id']==uid]
        l,t,tiles,shape=grid(scene,row)
        info=output['sites'][key]=dict(uid=uid,slug=slug,scene=pin(path),origin=[l,t],size=256,zoom=18,shapes=shape,layers={})
        folder=dest/key
        folder.mkdir(parents=True,exist_ok=True)
        for y in read(D/'design.json')['years']:
            address=HOST+LAYERS[y]+'/MapServer'
            ref,=[r for r in read(catalog)['results'] if r.get('url')==address and r['owner']=='maps.nyc.data' and r['access']=='public' and prior['terms'] in (r.get('licenseInfo') or '')]
            layer=info['layers'][str(y)]=dict(title=ref['title'],catalog_id=ref['id'],description=ref.get('snippet'),tiles=[])
            image=Image.new('RGB',(256,256))
            for i,j in tiles:
                url=f'{address}/tile/18/{j}/{i}'
                old=prior['sites'][slug]['layers'][str(y)]['tiles'] if y!=2024 else read(R/'second/tiles/receipts.json')['tiles']
                frozen=next((r for r in old if r['url']==url),None)
                tile=f'{y}_{i}_{j}.tile'
                source=base/('r1b/epochs/'+slug+'/'+tile if y!=2024 else f'r1b/tiles/{y}/{i}_{j}.tile') if frozen else dest/tile
                meta=get(source,url,fetch and not frozen)
                if (D/'epochs.json').is_file():
                    known,=[row for row in read(D/'epochs.json')['sites'][key]['layers'][str(y)]['tiles'] if row['url']==url]
                    assert known['sha256']==meta['sha256']
                    meta['utc']=known['utc']
                if frozen:assert meta['sha256']==frozen['sha256']
                layer['tiles'].append(dict(x=i,y=j,cache=str(source.relative_to(base)) if frozen else None,**meta))
                data=Image.open(source).convert('RGB')
                assert data.size==(256,256)
                image.paste(data,(256*i-l,256*j-t))
            crop=folder/(str(y)+'.png')
            image.save(crop)
            layer['sha256']=pin(crop)
            if key=='BX01':assert layer['sha256']==prior['sites'][slug]['layers'][str(y)]['sha256']
    target=dest/'epochs.json'
    target.write_text(json.dumps(output,indent=2)+'\n')
    if (D/'epochs.json').is_file():assert pin(target)==pin(D/'epochs.json')
if __name__=='__main__':build(*(Path(x) for x in sys.argv[1:4]),'--fetch' in sys.argv)
