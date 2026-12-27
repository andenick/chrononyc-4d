"""Build a single private R1AB comparison book from the inspected runs and archive receipts."""
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import sys

from PIL import Image


def book(work, output):
    a = work/'r1ab'
    full = a/'b/full'
    trials = a/'b/trials'
    previous = work/'r1aa/d/capture'
    mn = work/'r1ab-manhattan'
    qn = work/'r1ab-queens'
    records = Path(__file__).resolve().parents[1]/'research/r1/twentyeighth'
    markup = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ChronoNYC • What disappeared?</title>
<style>
*{box-sizing:border-box}body{background:#f6f2e9;color:#123239;margin:0;font:17px/1.5 system-ui,sans-serif}
main,header,footer{max-width:1190px;padding:2rem 4%;margin:auto}
section{border-top:1px solid #879f99;margin-bottom:3rem}
h1,h2,h3{font-family:Georgia,serif;font-weight:500;line-height:1.05}
h1{font-size:clamp(2.7rem,7vw,6.6rem);margin:.35em 0}h2{font-size:clamp(2rem,4vw,3.4rem);margin:.5em 0}
h3{font-size:1.8rem;margin-bottom:.4rem}p{max-width:74ch}
nav{background:#103338;color:#eaf5eb;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:.4em 1em;padding:.8rem;font-size:.91rem}
a{color:inherit;text-underline-offset:.3em}b,small{color:#006960;font-weight:700}small{display:block;margin-top:1rem}
.grid{display:grid;grid-template-columns:repeat(var(--n),1fr);gap:1em;margin:1.4em 0}
figure{margin:0;min-width:0}figcaption{margin:.45em 0;font-size:.89em}img{width:100%;display:block;background:#173038}
footer{border-top:1px solid #879f99;font-size:.88em}summary{color:#006960;cursor:pointer}
@media(max-width:730px){.grid{grid-template-columns:1fr}header,main{padding:1.2rem}figure{max-width:530px}nav{font-size:.8rem}}
@media print{figure{break-inside:avoid}section{break-before:page}}
</style>
<nav><strong>CHRONO NYC &nbsp; / &nbsp; 4D</strong><a href="#bx">Charlotte Street</a><a href="#bk">Eastern Parkway</a>
<a href="#mn">Union Square</a><a href="#qn">Astoria</a><a href="#notes">Sources</a></nav>
<header><small>PRIVATE REVIEW &nbsp; / &nbsp; R1 • 28 &nbsp; / &nbsp; 0 OF 6 ROUNDS ACCEPTED</small>
<h1>What disappeared?</h1>
<p>Missing buildings can tell us something about our software. Establishing what stood at an address takes a different kind of evidence. Follow one model through a failed download, then compare the historical records at four sites.</p>
<b>230 observations · 161 of 480 research questions referenced · 0 closed</b></header><main>''']
    def add(html):
        markup.append(html)

    def grid(*items):
        add(f'<div class="grid" style="--n:{len(items)}">')
        for source, caption in items:
            data = source if isinstance(source, bytes) else source.read_bytes()
            kind = 'png' if data.startswith(b'\x89PNG') else 'jpeg'
            add(f'<figure><img loading="lazy" alt="{caption}" src="data:image/{kind};base64,{b64encode(data).decode()}">'
                f'<figcaption>{caption}</figcaption></figure>')
        add('</div>')

    def section(code, label, title, line):
        add(f'<section id="{code}"><small>{label}</small><h2>{title}</h2><p>{line}</p>')

    section('bx','01 &nbsp; SOUTH BRONX / CHARLOTTE STREET','The gap beside the bend',
            'The scene clock reads October 1977. The ground image is a 1951 mosaic in illustrative color. Look at the bend to the right of the school. In the old viewer a failed request and a different valid file both left a misleading scene.')
    grid((a/'old/503.jpg','Server unavailable. The earlier viewer reported idle despite the gap.'),
         (a/'old/wrong.jpg','Valid file, wrong building. Stray walls appear. No console errors.'))
    grid((trials/'loss/checksum.jpg','Revised view. A single changed byte blocks the model and triggers a warning.'),
         (trials/'loss/restored.jpg','After a successful retry. Eight models submitted, including 1500 Boston Road.'))
    add('<h3>What a phone user could see</h3><p>At 320 × 568, the first correction left much of the scene behind text. The revision keeps the date difference on screen and moves the historical warnings below it. Keyboard retries share the pending request. These are simulated browser dimensions.</p>')
    grid((a/'a/trials/loss/phone.jpg','First correction. The school is obscured.'),
         (trials/'loss/retrying.jpg','Revised layout. Waiting for the building.'),
         (trials/'loss/phone-restored.jpg','Recovered on the same narrow screen.'))
    add('<h3>Does the shape agree?</h3><p>Compare a fixed 82 m window about the bounding box of BIN 2010278. The later mosaics show a curved corner and a recess. The early dark arc cannot establish a specific 1977 roof. The current lot 17 and the curated lot 1 still conflict.</p>')
    area = json.loads((full/'review/charlotte_st/scene.json').read_bytes())
    low, bottom, high, top = area['box']
    crops = []
    for year in ('1924','1951','1996','2024'):
        meta = area['images'][year]
        path = full/meta['path']
        assert sha256(path.read_bytes()).hexdigest()==meta['sha256']
        img = Image.open(path)
        x, y = 3.051, -59.666
        rect = ((x-41-low)/(high-low)*img.width,(top-y-41)/(top-bottom)*img.height,
                (x+41-low)/(high-low)*img.width,(top-y+41)/(top-bottom)*img.height)
        stream = BytesIO()
        img.crop(tuple(round(v) for v in rect)).save(stream,format='PNG')
        crops.append((stream.getvalue(),year+' · OTI mosaic, approximate location'))
    grid(*crops)
    grid((previous/'charlotte_st-05-held.jpg','1565 Charlotte • The gold box crosses paths and rooftops. The modeled shell remains withheld.'),
         (previous/'charlotte_st-01-held.jpg','School comparison • The change from a light roof to courts cannot date the transfer by itself.'))
    add('<p>The printed frontage is about 687 feet long. The 1565 proxies begin beyond 732 feet in the tested reconstruction. The straight-line comparison rejects this placement without assigning a predecessor lot.</p></section>')
    section('bk','02 &nbsp; BROOKLYN / EASTERN PARKWAY','A hill before the plaza',
            'The 1863 survey shows hachures and roads at Mount Prospect. It provides historical context. Its scale and orientation here do not establish where a later pavilion stood.')
    stream = BytesIO()
    Image.open(work/'r1ab-pilots/will-13-1_1.jpg').transpose(Image.Transpose.ROTATE_180).save(stream,format='JPEG',quality=94)
    grid((stream.getvalue(),'NOAA T00917 • Detail turned 180 degrees to read the lettering.'),
         (previous/'eastern_pkwy-02-held.jpg','Gold candidate extent • The combined pavilion and column model remains out of chronology.'))
    add('<p>Two elevation surveys put the east center near 5.6 m above local ground. Moving 4–6 m out drops the median below 0.7 m. Around the western mark the same band rises above 8 m. Canopy or a structure can produce those elevated returns. A shadow could explain a mark in an aerial image. Neither establishes a footing.</p>')
    grid((trials/'switch/pending.jpg','Bronx • One pending building request prevents an idle reading.'),
         (trials/'switch/brooklyn.jpg','Brooklyn • After switching, only Brooklyn identifiers remain. This checks isolation between areas.'))
    add('</section>')
    section('mn','03 &nbsp; MANHATTAN / UNION SQUARE','Which side of the square?',
            'Saltus and Tisné describe Washington on the southeast island and Lincoln southwest. Their plates show different figures, but give no surveyed coordinates. The 1923 publication date does not date either exposure.')
    images=[]
    for plate in json.loads((records/'manhattan/plates.json').read_bytes()):
        path=mn/plate['id']
        assert sha256(path.read_bytes()).hexdigest()==plate['sha256']
        images.append((path,plate['title']+' • '+plate['note']))
    grid(*images)
    wide=mn/'wide/panel.jpg'
    assert sha256(wide.read_bytes()).hexdigest()==json.loads((records/'manhattan/wide.json').read_bytes())['panel_sha256']
    grid((wide,'The wider map follows the same two locations across four mosaics. A is the current Parks point. B tests a dark mark on the 1924 image.'))
    add('<p>The close 56 m view excludes the second location. Five zoom-out steps on the main plan bring both into view. The mark roughly 43 m east and 63 m south of the modern point might represent another object entirely. Neither the move date nor the older base is approved.</p></section>')
    section('qn','04 &nbsp; QUEENS / 33RD STREET AT 31ST AVENUE','A corner is not a doorway',
            'Two ramp surveys in March 2018 put markers 3.25 m apart. A 1969 sign order is closer to the neighboring building. An address pin falls almost 20 m outside the cited footprint. These are different ways of describing a corner.')
    grid((qn/'Corner.png','North up • Original comparison of public street records on a modern plan.'))
    views=json.loads((records/'queens/views.json').read_bytes())
    def frame(key, caption):
        file=qn/(key+'.jpg')
        assert sha256(file.read_bytes()).hexdigest()==views[file.name]['sha256']
        return file,caption
    for years in [('1924','1951'),('1996','2024')]:
        grid(*(frame('4008898-'+yr,yr+' • '+('33-02 held. Flight timing is unresolved.' if yr=='1924' else 'The yellow selection is a modern footprint hypothesis.')) for yr in years))
    grid(frame('4008899-2024','Neighbor control • BIN 4008899'),frame('4009053-2024','Across the avenue • BIN 4009053'))
    add('''</section></main><footer id="notes">
<b>Credits and limits</b>
<p>NYC Office of Technology and Innovation aerial mosaics, 1924, 1951, 1996 and 2024. Crops, projections, overlays and illustrative colors for private comparison.
<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
NYC Open Data, NYC Parks, Department of Transportation, Department of Environmental Protection and Department of City Planning.
<a href="https://www.nyc.gov/home/terms-of-use.page">NYC terms</a>.</p>
<p>NOAA Historical Map &amp; Chart Collection, <a href="https://historicalcharts.noaa.gov/preview/T00917-00-1863_files/13/1_1.jpeg">T00917-00-1863</a>. Do not use for navigation. NOAA Office for Coastal Management elevation surveys 4920 and 9306.</p>
<p>J. Sanford Saltus and Walter E. Tisné, <i>Statues of New York</i> (G. P. Putnam’s Sons, 1923).
<a href="https://archive.org/download/statuesofnewyork0000salt/page/n82.jpg">Washington</a> and
<a href="https://archive.org/download/statuesofnewyork0000salt/page/n86.jpg">Lincoln</a>, via Internet Archive. US public domain. G. W. Bromley, Bronx atlas, 1912, plate 127, Columbia University Libraries.</p>
<p>ChronoNYC 4D • Selected comparisons only. Keep offline. No historical approval, community sign-off or public release.</p></footer></html>''')
    output.write_text('\n'.join(markup))


if __name__=='__main__':
    book(Path(sys.argv[1]),Path(sys.argv[2]))
