"""Inspect a private, self-contained roof study. No public URLs or device assertions."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from hashlib import sha256
import json,shutil,sys


def run(file,dest):
    dest.mkdir(parents=True,exist_ok=True)
    digest=lambda p:sha256(p.read_bytes()).hexdigest()
    report=dict(viewer=digest(file),errors=[],frames={})
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),
                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        report['browser']=b.version
        def page(width,height,disable=False):
            p=b.new_page(viewport=dict(width=width,height=height))
            p.on('pageerror',lambda err:report['errors'].append(str(err)))
            p.on('console',lambda m:report['errors'].append(m.text) if m.type=='error' else None)
            def block(route):
                report['errors'].append(route.request.url[:120])
                route.abort()
            p.route('**/*',block)
            p.evaluate("""()=>{
              const proto=CanvasRenderingContext2D.prototype, draw=proto.fillText;
              window.scaleLabels=[];
              proto.fillText=function(text,x,y,...rest){
                if(text==='10 m'||text==='N ↑'){
                  const m=this.measureText(text), matrix=this.getTransform();
                  const q=matrix.transformPoint({x:x+m.width,y});
                  window.scaleLabels.push({text,canvas:this.canvas.id,right:q.x,bottom:q.y,
                    fits:q.x<this.canvas.width && q.y<this.canvas.height &&
                    q.y-m.actualBoundingBoxAscent*matrix.d>=0});
                }
                return draw.call(this,text,x,y,...rest);
              }
            }""")
            if disable:
                p.evaluate("""()=>{const f=HTMLCanvasElement.prototype.getContext;
                HTMLCanvasElement.prototype.getContext=function(t,...a){
                  return t==='webgl2'?null:f.call(this,t,...a)}}""")
            p.set_content(file.read_text())
            p.wait_for_selector('body[data-ready="'+('plan' if disable else '3d')+'"]')
            return p
        def snap(key,full=False):
            p.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))')
            d=p.evaluate("""()=>({state:document.body.dataset.state,width:innerWidth,
              overflow:document.documentElement.scrollWidth-innerWidth,
              readings:document.getElementById('values').textContent.trim(),
              grid:document.getElementById('gridNote').textContent})""")
            img=dest/(key+'.jpg')
            p.screenshot(path=img,full_page=full,quality=94)
            report['frames'][key]=dict(**d,sha256=digest(img))
            print(key,d['state'],d['overflow'],flush=True)
            assert not report['errors'] and d['overflow']==0
            labels=p.evaluate("()=>window.scaleLabels")
            assert len(labels)>=4 and all(m['fits'] for m in labels),labels[-4:]
            report['frames'][key]['labels']=labels[-4:]
            return d['readings']
        try:
            p=page(1280,920)
            text=snap('start',True)
            assert all(t in text for t in ('21.41 m','2.18 m','2.17 m'))
            for i,year in enumerate(('1924','1951','1996','2024')):
                p.locator('#years button').nth(i).click()
                p.locator('#flights button').nth(i).click()
                p.locator('#modes button').nth(1+i%2).click()
                snap(year)
            p.click('#mesh')
            p.click('#top')
            p.click('#boundary')
            snap('above')
            p.click('#turnRight')
            p.click('#boundary')
            p.click('#late')
            p.locator('#flights button').nth(1).click()
            p.locator('#examples button').nth(1).click()
            p.locator('#values').scroll_into_view_if_needed()
            gap=snap('gap',True)
            assert 'Gap' in gap and '-0.46 m' in gap
            p.locator('#east').focus()
            for _ in range(6):p.keyboard.press('ArrowLeft')
            west=snap('west')
            assert '20.87 m' in west and '20.83 m' in west
            p.locator('#grid').click(position=dict(x=95,y=98))
            snap('point')
            p.locator('#examples button').first.click()
            if p.locator('#group').count():
                p.locator('#group').check()
                for i,n in enumerate([18,19,18],1):
                    p.locator('#flights button').nth(i).click()
                    snap('group'+str(i))
                    assert f'{n} of 23' in p.inner_text('#gridNote')
                p.locator('#group').uncheck()
                p.locator('#flights button').nth(1).click()
                for name,r,t in [('nw',.04,.04),('ne',.98,.01),('se',.89,.96),('sw',.01,.98)]:
                    p.click('#turnRight')
                    box=p.locator('#grid').bounding_box()
                    p.locator('#grid').click(position=dict(x=r*box['width'],y=t*box['height']))
                    snap(name)
                p.locator('#examples button').first.click()
                p.locator('#zoom').check()
                p.locator('#section').click(position=dict(x=90,y=50))
                p.locator('#examples button').first.click()
            p.locator('summary').click()
            for w,h in [(320,568),(390,844),(820,740)]:
                p.set_viewport_size(dict(width=w,height=h))
                snap('width'+str(w),True)
            p.close()
            p=page(1050,800,True)
            snap('no3d',True)
            p.close()
            report['passed']=True
        finally:
            (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            print(report['errors'])
            b.close()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
