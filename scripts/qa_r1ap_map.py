"""Measure selection and a failed pilot transfer using independently projected GeoJSON."""
from qa_r1am_subjects import (Host,ThreadingHTTPServer,partial,Thread,digest,sync_playwright,
                              shutil,STABLE,Path,json,sys)
from shapely.geometry import shape
import math
import numpy as np
from PIL import Image

BX='charlotte_st'
BK='eastern_pkwy'
HOUSE='bldg_bx_b2966_2010282'
NEAR='bldg_bx_b2966_2010281'
ARCH='bldg_bk_gap_arch_1892'
LIB='bldg_bk_central_library_1941'


def point(site,uid,w,h,draft=False):
    bx='_bx_' in uid
    name=BX if bx else BK
    data=json.loads((site/'data'/(name+'_buildings.geojson')).read_bytes())
    item,=[shape(f['geometry']) for f in data['features'] if f['properties']['building_uid']==uid]
    u,v=item.representative_point().coords[0]
    lon,lat,z=(-73.8935,40.8357,16 if draft else 15.66) if bx else (-73.9689,40.6728,15.05)
    def north(y):
        return math.degrees(math.asinh(math.tan(math.radians(y))))
    k=512*2**z/360
    return [int(w/2+k*(u-lon)),int(h/2-k*(north(v)-north(lat)))]


def run(site,out,draft=False,mobile=False):
    out.mkdir(parents=True)
    errors=[]
    doc=dict(index=digest((site/'index.html').read_bytes()),draft=draft,mobile=mobile,
             errors=errors,pages={},events={},passed=False,requests=[])
    def save():
        (out/'report.json').write_text(json.dumps(doc,indent=1)+'\n')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Host,directory=site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/'
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
            args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        try:
            p=b.new_page(viewport=dict(width=390,height=844) if mobile else dict(width=1034,height=672),
                         reduced_motion='reduce')
            p.set_default_timeout(90000)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
            p.on('request',lambda r:errors.append(r.url[:100]) if not r.url.startswith((url,'data:','blob:')) else None)
            def request(r):
                bk=BK+'_buildings' in r.request.url
                fail=bk and BK not in doc['requests']
                doc['requests'].append(BK if bk else BX)
                if fail:r.fulfill(status=204)
                else:r.continue_()
            p.route('**/*_buildings.geojson',request)
            c=p.locator('#viewport-canvas')
            m=p.locator('#minimap canvas')
            def settle():
                p.evaluate('()=>{window.stable=null}')
                p.wait_for_function(STABLE)
            def year(n):
                p.eval_on_selector('#era-slider',"(e,n)=>{e.value=n;e.dispatchEvent(new Event('input',{bubbles:true}))}",n)
                settle()
            def press(selector):
                p.focus(selector)
                p.keyboard.press('Enter')
            def measure(uid):
                w,h=m.evaluate('e=>[e.clientWidth,e.clientHeight]')
                return point(site,uid,w,h,draft)
            def click(uid):
                x,y=measure(uid)
                m.click(position=dict(x=x,y=y))
            def capture(label,expected='',target=HOUSE):
                settle()
                m.evaluate('e=>e.scrollIntoView({block:"center"})')
                p.mouse.move(3,3)
                p.wait_for_timeout(450)
                seen=c.get_attribute('data-selected-uid')
                field=p.locator('#inspector-body .inspector-k').filter(has_text='building_uid')
                actual=field.evaluate('e=>e.nextElementSibling.textContent') if field.count() else ''
                state=p.evaluate("""()=>({status:document.getElementById('map-status')?.textContent||'',
                 map:document.getElementById('minimap').dataset.state||'',
                 year:+document.getElementById('hud-year').textContent,
                 overflow:document.documentElement.scrollWidth>innerWidth,
                 active:document.activeElement.id,
                 label:document.getElementById('map-selection')?.innerText||'',
                 calls:document.getElementById('hud-tiles-stats').textContent,
                 uid:document.getElementById('subject-selected').textContent})""")
                path=out/(label+'.png')
                state.update(sha256=digest(m.screenshot(path=path)),picked=seen,inspector=actual,
                             xy=measure(target),target=target,expected=expected)
                doc['pages'][label]=digest(p.screenshot(path=out/(label+'.jpg'),quality=90))
                doc['events'][label]=state
                print(label,state['map'],seen,actual,state['xy'],flush=True)
                save()
                assert actual==seen==expected and not state['overflow']
            with p.expect_response('**/charlotte_st_buildings.geojson'):
                p.goto(url+'?pilot=charlotte_st&audit=1')
            if not draft:p.wait_for_selector('#minimap[data-state=ready]')
            year(2026)
            p.click('[data-ortho="1996"]')
            p.wait_for_selector('#aerial-status[data-state=ready][data-image="1996"]')
            capture('initial')
            click(NEAR)
            capture('near',NEAR,NEAR)
            press('#subject-clear' if draft else '#map-clear')
            capture('cleared')
            if not draft:
                click(HOUSE)
                capture('house',HOUSE)
                year(1985)
                capture('withheld')
                year(1986)
                capture('eligible')
                year(2026)
                press('[data-frame="'+HOUSE+'"]')
                settle()
                if not mobile:
                    rect=c.bounding_box()
                    p.mouse.click(rect['x']+rect['width']*.13,rect['y']+rect['height']*.45)
                    capture('clicked',NEAR,NEAR)
                    press('#map-clear')
                    capture('frame-clear')
                press('#subject-back')
            with p.expect_response('**/eastern_pkwy_buildings.geojson'):
                p.click('[data-pilot="eastern_pkwy"]')
            capture('failure',target=ARCH)
            if draft:
                return
            press('#map-retry')
            p.wait_for_selector('#minimap[data-state=ready]')
            year(2026)
            capture('brooklyn',target=ARCH)
            click(ARCH)
            capture('arch',ARCH,ARCH)
            assert 'LOCKED OFF' in p.locator('#inspector-body').inner_text()
            year(1901)
            capture('arch-held',target=ARCH)
            year(1902)
            capture('arch-open',target=ARCH)
            # The integer projection touches the gold outline. Also require a solid interior hit.
            x,y=measure(ARCH)
            m.click(position=dict(x=x,y=y+2))
            capture('arch-center',ARCH,ARCH)
            year(2026)
            click(LIB)
            capture('library',LIB,LIB)
            with p.expect_response('**/charlotte_st_buildings.geojson'):
                p.click('[data-pilot="charlotte_st"]')
            p.wait_for_selector('#minimap[data-state=ready]')
            year(2026)
            capture('returned')
            assert not errors
            doc['passed']=True
        finally:
            save()
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),'--draft' in sys.argv,'--mobile' in sys.argv)
