"""Check drawing buffers and source identities in an air-gapped browser."""
from identity import *
import cv2,base64
sys.path.insert(0,str(HERE.parents[1]/'tenth/independent'))
from harness import browser
YEARS=[1924,1951,1994]+DATES
identity=read(HERE/'identity.json')['sites']

holds=read(HERE/'revision.json')['holds']
def held(bn,yr,revision):
    assert revision in {'a','b'}
    return revision=='b' and bn in holds and holds[bn][0]<=yr<=holds[bn][1]
def expected(site,y):
    return next((r['id'] for r in [dict(site['source'],period=site['period'])]+site['former']
      if r['bin']==site['source']['bin'] and r['period'] and r['period'][0]<=y<=r['period'][1]),'')

def screen(p,out,name):
    p.screenshot(path=out/(name+'.jpg'),quality=83)

def ready(p):
    p.wait_for_selector('#changes[open][data-state=ready]')

def run(root,old,out):
    with browser(root,out) as (p,url,q):
        q.update(accepted=False,public=False,years=YEARS,sites={})
        p.set_default_timeout(30000)
        for i,bn in enumerate(BINS):
            s=identity[bn]
            slug=s['area']
            if i%2==0:p.goto(url+slug+'&changes=1');ready(p)
            p.select_option('#n-case',bn);ready(p)
            screen(p,out,bn)
            assert bn in p.inner_text('#n-id') and s['source']['bbl'] in p.inner_text('#n-id')
            r=q['sites'][bn]=dict(former={},current=s['source']['id'],changes=[])
            data=p.evaluate("""ys=>{
              const get=k=>document.querySelector('#n-'+k),d=document.querySelector('#changes');
              return ys.map(y=>{
                get('date').value=y;get('date').dispatchEvent(new Event('change'));
                return [d.dataset.uid,d.dataset.phase,get('go').disabled,get('status').innerText]
              })
            }""",YEARS)
            r['active']=[];r['disabled']=[]
            for year,(uid,phase,disabled,note) in zip(YEARS,data,strict=True):
                expect=expected(s,year)
                if uid:r['active'].append(year)
                if uid and uid!=r['current']:r['former'][year]=uid
                if disabled:r['disabled'].append(year)
                if uid!=expect:r['changes'].append([year,expect,uid])
                assert disabled==bool(not uid)
                assert phase==('Absent' if not uid else 'Current' if uid==r['current'] else 'Former')
                assert note and 'undefined' not in note
            print(bn,r['changes'],flush=True)
            p.check('#n-sync')
            sheet=cv2.imread(str(root/'review'/slug/f'dates-{bn}.webp'))
            r['pixel_mae']=[];r['clear_mae']=[]
            for j,y in enumerate(LAYERS):
                data,yy,selected,txt=p.evaluate("""i=>{
                  const btn=document.querySelectorAll('#n-strip button')[i];btn.click();
                  return [document.querySelector('#n-second').toDataURL(),document.querySelector('#n-date').value,
                    document.querySelector('#n-right').value,btn.innerText]
                }""",j)
                assert yy==selected==str(y)
                assert txt==('2001–02' if y==2001 else str(y))
                img=cv2.imdecode(np.frombuffer(base64.b64decode(data.split(',')[1]),np.uint8),cv2.IMREAD_COLOR)
                r0,c0=j//7*256,j%7*256
                ref=cv2.resize(sheet[r0:r0+256,c0:c0+256],(512,512))
                err=cv2.absdiff(ref,img)
                r['pixel_mae'].append(round(float(err.mean()),4))
                mask=np.ones(err.shape[:2],bool)
                if bn=='2124572' and y==1924:
                    mask[:,322:348]=False
                    assert err[~mask].mean()>25
                r['clear_mae'].append(round(float(err[mask].mean()),4))
                assert err[mask].mean()<1
            p.click('#n-pin')
            assert p.input_value('#n-left')=='2024'
            assert p.evaluate("document.querySelector('#n-first').toDataURL()===document.querySelector('#n-second').toDataURL()")
            p.check('#n-trace')
            assert p.evaluate("document.querySelector('#n-first').toDataURL()===document.querySelector('#n-second').toDataURL()")
            data=p.locator('#n-first').evaluate('(c)=>c.toDataURL()')
            overlay=cv2.imdecode(np.frombuffer(base64.b64decode(data.split(',')[1]),np.uint8),cv2.IMREAD_COLOR)
            # Compare changed pixels near the 2024 guide against the independently projected current polygon.
            yy,xx=np.nonzero(np.max(cv2.absdiff(overlay,img),axis=2)>32)
            from shapely import points, distance
            from shapely.geometry import MultiPoint
            pts=np.column_stack((xx+.5,yy+.5))/2
            guide=polygon(dict(parts=s['current'])).boundary
            r['dash_distance']=round(float(distance(points(pts),guide).max()),4)
            r['line_gap']=round(float(guide.hausdorff_distance(MultiPoint(pts))),4)
            assert len(pts)>10 and r['line_gap']<5
            print('MAE',max(r['clear_mae']),'guide',r['dash_distance'],r['line_gap'],flush=True)
            save(out/'ui.json',q)
        save(out/'ui.json',q)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
