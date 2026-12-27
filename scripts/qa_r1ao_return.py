"""Challenge framing independently from selection and ground displacement on loopback."""
from pathlib import Path
import sys
from qa_r1an_resize import run, HELD, PROBE

# Apply ±25 cm only in false-color passes. Only change the ground vertex shader.
probe=PROBE.replace('gl.shaderSource=function(shader,text){',"""gl.shaderSource=function(shader,text){
 if(text.includes('pos.y += disp;'))
   text=text.replace('uniform float uTerrainExag;', 'uniform float uTerrainExag, uOffsetQA;').replace('pos.y += disp;', 'pos.y += disp + uOffsetQA;');""").replace(
     'uR1Test uR1Bits','uR1Test uOffsetQA uR1Bits').replace('if(loc.uR1Test)window.ground=',
     """if(loc.uOffsetQA)change('uOffsetQA','uniform1f',mode==='coded'?(window.qaOffset||0):0);
     if(loc.uR1Test)window.ground=""")


def challenge(p,short,selector,frame,key,slider,size,settle):
    def describe():
        return p.evaluate("""()=>{
          const c=document.getElementById('viewport-canvas'),b=document.querySelector('#subject-selection');
          return {selected:c.dataset.selectedUid, badge:b.hidden?'':b.innerText,
            year:+document.querySelector('#hud-year').textContent,
            inspector:document.getElementById('inspector-body').innerText.match(/bldg_\\w+/)?.[0]||''}
        }""")
    def snap(name,mask=False):
        frame(name,mask,describe=describe)
    def year(n):
        slider('era',n)
        settle()
    def point():
        box=p.locator('#viewport-canvas').bounding_box()
        return lambda x,y:(box['x']+box['width']*x,box['y']+box['height']*y)
    snap('base')
    if short=='2010282':
        key(selector)
        settle()
        p.mouse.click(*point()(.13,.45))
        p.focus('#subject-clear')
        snap('picked')
        key('#subject-back')
        snap('retained')
        key('#subject-clear')
        snap('clean')
    key(selector)
    key('#subject-reverse')
    snap('reverse',True)
    for label,offset in [('high',.25),('low',-.25)]:
        p.evaluate('h=>{window.qaOffset=h}',offset)
        frame(label,modes=['coded'])
    p.evaluate('()=>{window.qaOffset=0}')
    held=HELD[short]
    year(held)
    size(390)
    p.focus('#subject-back')
    snap('held')
    year(held+1)
    snap('open')
    key(selector)
    key('#subject-reverse')
    snap('explicit')
    year(held)
    key('#subject-back')
    snap('fallback')
    year(2026)
    key(selector)
    snap('phone')
    at=point()
    p.mouse.move(*at(.46,.49))
    p.mouse.down()
    p.mouse.move(*at(.59,.46),steps=7)
    p.mouse.up()
    # Observe the changing view before settling. A resize mid-damping must not refit.
    p.evaluate("""async()=>{window.pathQA=[];
      for(let i=0;i<6;i++){await new Promise(requestAnimationFrame);pathQA.push(window.ground.viewMatrix)}}""")
    size(320)
    p.evaluate("""async()=>{for(let i=0;i<98;i++){
      await new Promise(requestAnimationFrame);pathQA.push(window.ground.viewMatrix)}}""")
    frame('orbit',describe=lambda:dict(describe(),damping=p.evaluate('window.pathQA')))
    size(390)
    snap('manual')
    year(1900)
    key('#subject-back')
    snap('early')
    year(2026)
    size(1034)
    snap('return')


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],probe=probe,exercise=challenge)
