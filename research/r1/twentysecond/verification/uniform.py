"""Read actual terrain uniforms on the main pilot application. No network."""
import mimetypes, shutil
from urllib.parse import unquote,urlsplit
from playwright.sync_api import sync_playwright
from rails import Path, pin, json, sys, read, HERE, np

HOOK="""(()=>{
 const prototype=WebGL2RenderingContext.prototype;
 const draw=prototype.drawElements;
 window._railAudit={};
 prototype.drawElements=function(...args){
  let probe=window._railAudit;
  if(this.canvas.id==='viewport-canvas'&&args[1]===96*96*6&&probe.armed){
    const p=this.getParameter(this.CURRENT_PROGRAM);
    const get=(k)=>{
      const at=this.getUniformLocation(p,k);
      if(at==null)return null;
      const v=this.getUniform(p,at);
      return ArrayBuffer.isView(v)?Array.from(v):v;
    };
    if(get('uEraYear')!==null){
      probe.armed=false;
      probe.row={year:get('uEraYear'),mix:get('uStreetscapeMix'),enabled:get('uEstimatedRails'),
        xy:Array.from({length:10},(_,i)=>get('uTrack['+i+']')),opacity:get('uOpacity'),
        visible:this.getParameter(this.FRAMEBUFFER_BINDING)==null};
    }
  }
  return draw.apply(this,args);
 };
})()"""
READ="""()=>{
 const id=s=>document.getElementById(s), toggle=id('toggle-rails');
 return {hud:id('year-readout').textContent,pilot:document.querySelector('[data-pilot].active').dataset.pilot,
   checked:toggle?.checked??null,disabled:toggle?.disabled??null,
   note:id('rail-note')?.textContent??null,base:document.querySelector('#ortho-buttons button.active')?.dataset.ortho,
   draw:window._railAudit.row};
}"""


def inspect(full):
    host='https://rail-audit.invalid'
    result=dict(public=False,accepted=False,errors=[],rows={},build={p.name:pin(p) for p in
        (full/'index.html',*(full/'assets').glob('index-*.js'))})
    def local(route):
        path=(full/(unquote(urlsplit(route.request.url).path).lstrip('/') or 'index.html')).resolve()
        if not route.request.url.startswith(host+'/') or not path.is_file() or not path.is_relative_to(full):
            result['errors'].append(route.request.url)
            return route.abort()
        return route.fulfill(path=path,content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),
                        args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        result['browser']=browser.version
        page=browser.new_page(viewport={'width':1120,'height':725},service_workers='block')
        page.add_init_script(HOOK)
        page.set_default_timeout(60000)
        page.route('**/*',local)
        page.on('pageerror',lambda e:result['errors'].append(str(e)))
        page.on('console',lambda m:result['errors'].append(m.text) if m.type=='error' else None)
        def capture(name):
            page.evaluate("()=>window._railAudit={armed:true}")
            page.wait_for_function("()=>window._railAudit.row!==undefined",timeout=30000)
            state=result['rows'][name]=page.evaluate(READ)
            assert int(state['hud'])==state['draw']['year']
            key=state['pilot']
            coords=state['draw'].pop('xy')
            expected=read(HERE/'geometry.json')['pilots'][key]['screen_uniform_xz']
            error=float(np.abs(np.subtract(coords,expected)).max())
            assert error<.0001
            result.setdefault('x_z',{})[key]=coords
            state['max_xy_delta_m']=round(error,7)
            print(name,state['hud'],state['checked'],state['disabled'],state['draw']['enabled'],flush=True,file=sys.stderr)
        def set_slider(key,value):
            page.evaluate("""([key,v])=>{const el=document.getElementById(key+'-slider');el.value=v;
             el.dispatchEvent(new Event('input',{bubbles:true}))}""",[key,value])
        def select():
            page.evaluate("""()=>{const el=document.getElementById('toggle-rails');
              if(el&&!el.disabled&&!el.checked)el.click()}""")
        def wait_ready():
            page.wait_for_function("()=>/Tiles: [1-9].*Calls: [1-9]/.test(document.getElementById('hud-tiles-stats').textContent)")
        page.goto(host+'/?pilot=charlotte_st')
        wait_ready()
        capture('initial')
        for pilot in ['bx','bk']:
            if pilot=='bk':
                with page.expect_response('**/eastern_pkwy_buildings.geojson'):
                    page.evaluate("()=>document.getElementById('btn-pilot-b').click()")
                wait_ready()
                capture('bk-inherited')
            set_slider('era',1924)
            select()
            capture(pilot+'-default-layer')
            page.evaluate("()=>document.querySelector('#ortho-buttons [data-ortho=\"1924\"]').click()")
            page.evaluate('async()=>{for(let i=0;i<8;i++)await new Promise(requestAnimationFrame)}')
            select()
            capture(pilot+'-requested')
            set_slider('streetscape',0)
            capture(pilot+'-zero')
            set_slider('streetscape',38)
            for year in (1899,1900,1916,1924,1948,1950,1951,2024,1916):
                set_slider('era',year)
                capture(pilot+('-return' if year==1916 and pilot+'-1916' in result['rows'] else '-'+str(year)))
            select()
            capture(pilot+'-final')
        browser.close()
    return result


if __name__=='__main__':
    result=inspect(Path(sys.argv[1]).resolve())
    print(json.dumps(result,indent=2))
    assert not result['errors'],result['errors']
