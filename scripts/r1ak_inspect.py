"""Build an offline close reading from pinned archive scans and actual desktop canvases."""
from pathlib import Path
from hashlib import sha256
from base64 import b64encode
from html import escape
import sys,json
from PIL import Image

PAGE="""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>Reading the Arch · ChronoNYC 4D</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1170px;background:#f6f3ea;color:#1e342f;padding:clamp(12px,3vw,34px);font:16px/1.48 system-ui}
header,nav,.switch{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
header{border-bottom:1px solid #9ba9a0;padding-bottom:12px;font-size:13px}
b,h2{font:700 12px/1.45 system-ui;letter-spacing:.1em;text-transform:uppercase}
h1{font:normal clamp(33px,4vw,55px)/1.04 Georgia;margin:20px 0 9px;letter-spacing:-.04em}
p{margin:7px 0 15px;max-width:80ch}
h2{margin:14px 0 6px}nav{justify-content:start;gap:5px}
label{border:1px solid #a0afa5;cursor:pointer;padding:10px 14px;border-radius:6px;font-weight:600}
input{position:absolute;opacity:0;width:1px;height:1px}
input:focus-visible+label{outline:3px solid #b25226;outline-offset:2px}
input:checked+label{background:#135945;border-color:#135945;color:white}
article{display:none}main:has(#p5:checked) .p5,main:has(#p4:checked) .p4,main:has(#p3:checked) .p3{display:block}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:18px}
svg{width:100%;display:block}small{display:block;padding:11px 0;border-top:1px solid #b5bdb3;font:13px/1.45 system-ui}
.switch{justify-content:start;font-size:14px;margin-top:8px}
.switch label{padding:8px 12px}
.original,main:has(#original:checked) .trial{display:none}
main:has(#original:checked) .original{display:block}
@media(max-width:700px){.pair{grid-template-columns:1fr;gap:0}nav label{font-size:13px;padding:9px 6px}header{font-size:11px}
h2{margin-top:10px}p{font-size:14px}h1{margin-top:13px}.switch{gap:5px;font-size:13px}}
</style>
<header><b>ChronoNYC 4D</b> Brooklyn · Private R1 study</header>
<h1>Reading the Arch</h1>
<p>Count the shafts on either side of the opening. Switch models to see where the two roundels fit between three shafts.</p>
<main>
<nav aria-label="Reference and viewpoint">
<input type="radio" name="plate" id="p5" checked><label for="p5">Rand · 1895</label>
<input type="radio" name="plate" id="p4"><label for="p4">Eagle · 1893</label>
<input type="radio" name="plate" id="p3"><label for="p3">Parks · 1894</label>
</nav>
<div class="switch" role="group" aria-label="Model version">
<input type="radio" name="model" id="original"><label for="original">Original model</label>
<input type="radio" name="model" id="study" checked><label for="study">Estimated piers</label>
</div>
"""
END="""</main>
<small>These are cropped captures of the private 1892 model on the 1924 NYC OTI aerial mosaic (CC BY 4.0). The headings identify the publications. Exposure dates, depth, spacing and historical accuracy remain open. The cameras differ from the printed views.</small>
</html>"""


def panel(path,pin,box,label,rotate=False,cls=''):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=pin:
        raise ValueError(path)
    with Image.open(path) as im:
        w,h=im.size
        mime=Image.MIME[im.format]
    transform=f'translate(0 {w}) rotate(-90)' if rotate else ''
    return (f'<svg class="{cls}" role="img" aria-label="{escape(label)}" viewBox="{" ".join(map(str,box))}">'
            f'<image width="{w}" height="{h}" transform="{transform}" '
            f'href="data:{mime};base64,{b64encode(data).decode()}"/></svg>')


def build(site,qa,out):
    cards=json.loads((site/'review/archive/eastern_pkwy.json').read_bytes())['cards']
    report=json.loads((qa/'report.json').read_bytes())
    if not report['passed'] or report['index']!=sha256((site/'index.html').read_bytes()).hexdigest():
        raise ValueError('Wrong viewer')
    page=PAGE
    for plate,angle,x,note in [
        (5,'+30°',283,'The left outside wall and the right passage wall are visible in both views. The print shows framed recesses, missing from the model. Its roof slopes the other way.'),
        (4,'Front',246,'Look for the circles between the uprights. The faint illustration supports a count. It cannot establish projection depth.'),
        (3,'−30°',209,'Use the opposite angle to challenge the interpretation. Compare the plain crown with the skyline of the print. This control leaves the camera uncalibrated.')]:
        c=cards[plate]
        page+=f'<article class="p{plate}"><div class="pair"><div><h2>Archive · {escape(c["label"])}</h2>'
        page+=panel(site/c['path'],c['sha256'],c['box'][1:],c['title'],plate!=4)
        page+=f'</div><div><h2>Viewer · {angle} · 1892 base</h2>'
        for suffix,cls,label in [('base','original','Original tall shafts'),('detail','trial','Estimated short groups of three shafts')]:
            k=f'1280-{plate}-{suffix}'
            page+=panel(qa/(k+'.png'),report['frames'][k]['canvas'],[x,198,440,358],label,False,cls)
        page+=f'</div></div><p>{note}</p><small>{escape(c["credit"])}</small></article>'
    out.write_text(page+END)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
