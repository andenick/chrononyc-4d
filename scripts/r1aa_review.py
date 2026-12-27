"""Assemble a self-contained review of the source comparisons and four investigations."""
from r1z_pilot_book import pair,frame,read,Path,pin,Image,sys,b64encode,csv
from html import escape

D=Path(__file__).resolve().parents[1]/'research/r1/twentyseventh'
HEAD="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>ChronoNYC · Four neighborhood studies</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:12px}body{background:#f3f0e9;color:#142d39;max-width:1420px;margin:auto;padding:clamp(14px,3vw,56px);font:17px/1.55 system-ui,sans-serif;overflow-wrap:anywhere}
h1,h2,h3{font:normal 2.15em/1.08 Georgia,serif;letter-spacing:-.03em;margin:.3em 0}h1{font-size:clamp(2.4em,6vw,5em)}
p{max-width:78ch;margin:.6em 0}a{color:#00685f;text-decoration-thickness:1px;text-underline-offset:4px;display:inline-block;padding:.5em 1.1em .5em 0}
header{padding-bottom:1em}small,figcaption,nav{font-weight:650;font-size:14px}small{color:#00685f;letter-spacing:.1em}
section{border-top:1px solid #87a09a;padding:1.4em 0}
div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));gap:15px;margin:14px 0}figure{margin:0;min-width:0}figcaption{margin:0 0 6px}
img{border-radius:5px;display:block;max-width:100%;width:100%;height:auto}
.tiles{grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.trip{grid-template-columns:repeat(3,minmax(0,1fr))}
article{margin-top:15px;padding:clamp(12px,2vw,30px);background:#102630;color:#f1eee6;border-radius:10px}
article a,article small{color:#95e4cf}article h3{font-size:1.7em}b{color:#ffcb89}
footer{font-size:14px;max-width:100ch;margin-top:1.7em}
@media(max-width:850px){.trip{grid-template-columns:1fr}.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}body{font-size:16px}h2{font-size:1.8em}}
</style>
<header id="top"><small>CHRONONYC 4D &nbsp; / &nbsp; PRIVATE REVIEW &nbsp; / &nbsp; R1 OPEN</small>
<h1>What the image can tell us</h1>
<p>Four neighborhoods, a street photograph, city aerials and two height surveys. Each study pairs the historical evidence with a view from the app. Gold outlines mark disputed records. Teal shows a present-day candidate.</p>
<nav><a href="#home">Union Square</a><a href="#school">Charlotte Street</a><a href="#park">Eastern Parkway</a><a href="#roof">Astoria</a><a href="#ground">15 ground tests</a></nav></header>"""

def image(file,label):
    data=b64encode(file.read_bytes()).decode()
    media='png' if file.suffix=='.png' else 'jpeg'
    return f'<figure><figcaption>{escape(label)}</figcaption><img alt="{escape(label)}" src="data:image/{media};base64,{data}"></figure>'

def build(root,proof,out):
    app=root/'d'
    captures=app/'capture'
    checks=read(captures/'report.json')['frames']
    def viewer(stem,label):
        f=captures/(stem+'.jpg')
        assert checks[f.name]==pin(f)
        return image(f,label)
    def ortho(site,years):
        meta=read(D/'pilots/windows.json')
        block='<div class="tiles">'
        for y in years:
            f=proof/f'{site}-{y}.png'
            assert pin(f)==meta[f.name]['sha256']
            block+=image(f,'OTI · '+str(y))
        return block+'</div>'
    for fig in read(D/'queens/illustrations.json'):
        assert pin(proof/fig['file'])==fig['sha256']
    chunks=[HEAD]
    def title(slug,area,name,description):
        chunks.append(f'<section id="{slug}"><small>{area}</small><h2>{name}</h2><p>{description}</p>')
    def close(note):
        chunks.append('<p>'+note+'</p><a href="#top">Return to contents ↑</a></section>')
    title('home','01 / UNION SQUARE','Two numbers, one frontage',
          'Look for the two stepped entrances to the Margaret Louisa Home. The 1904 publication gives both 14 and 16 East 16th Street. Eight years later, the atlas places both numbers on lot 39 between 12 and 18.')
    chunks.append(image(app/'front/pair.jpg','Viewer · historical photograph and atlas detail'))
    chunks.append('<div>'+viewer('union_square-03-held','Disputed outline · BIN 1016077')+viewer('union_square-03-current','Present candidate · BIN 1091051')+'</div>')
    close('Recent filings give 16, while the scene gives 14. The photograph cannot identify the present doorway. Temporary support for a remaining façade was described in a job filing. How much of it survived is unresolved.')
    title('school','02 / CHARLOTTE STREET','Which roof disappeared?',
          'The 1997 school filing distinguishes the main building and the metal-sided MINI. Watch the lower roof give way to exposed ground and then play courts. The taller school remains.')
    chunks.append(ortho('BX01',[1951,1996,2014,2016,2018,2020,2022,2024]))
    chunks.append('<div>'+viewer('charlotte_st-01-held','Viewer · disputed building on the school lot')+image(proof/'BX01-2018.png','2018 · compare the two roofs')+'</div>')
    close('The pale surface changes between 2018 and 2020. A permit and two mosaic years cannot fix the physical removal date. The 1951 image is too blurred to identify the annex.')
    title('park','03 / EASTERN PARKWAY','The fountain and the entrance',
          'The fountain appears west of its modeled position. Moving the six modeled supports by that same amount would increase their joint overlap with a mapped road from 4.0 to 13.4 m².')
    chunks.append(ortho('BK01',[1951,1996,2014,2016]))
    chunks.append('<div>'+viewer('eastern_pkwy-01-held','Viewer · disputed basin position')+viewer('eastern_pkwy-02-held','Viewer · disputed entrance extent')+'</div>')
    chunks.append(ortho('BK02',[1951,1996,2014,2016]))
    chunks.append('<div>'+image(proof/'BK02-2014.png','2014 · city image')+image(proof/'BK02-2014-marks.png','2014 · trial marks in cyan, modeled sections in magenta')+'</div>')
    close('Four dark marks persist as their shadows change. The other two cyan positions test possible roof forms. A failed test remains visible. No mark has been accepted as a surveyed base.')
    title('roof','04 / ASTORIA','One outline, two roof levels',
          'Near 30 Drive, two bands measured in 2014 predicted 2017 returns more closely than a single height. Average absolute error fell from 1.64 to 1.32 metres. The line between the levels is still uncertain.')
    chunks.append('<div>'+viewer('astoria_33_31-12-held','Viewer · Q12')+image(proof/'QN12.png','2014 and 2017 · height above nearby ground')+'</div>')
    chunks.append('<h2>Two assignments on 37th Street</h2><p>A half-metre test shift reverses the leading overlap. Both comparisons below use the original coordinates.</p>')
    chunks.append('<div>'+viewer('astoria_33_31-16-current','Viewer · Q16 largest overlap')+viewer('astoria_33_31-16-alternate','Viewer · Q16 second candidate')+'</div>')
    chunks.append('<div>'+image(proof/'QN16.png','Block 649 · conflicting street numbers')+viewer('astoria_33_31-14-held','Viewer · neighboring Q14')+'</div>')
    close('Lot 55 agrees at 31-34. Lots 56 and 157 have conflicting numbers. A shared billing lot cannot identify the historical doorway.')
    chunks.append("""<article id="ground"><small>CAMERA TESTS / 14 SCENES + ONE RESERVED VIEW</small>
    <h2>Can you recognize the ground?</h2>
    <p>Compare the same camera in the city source projection, the ordinary viewer and aerial-only inspection. The inspection mode hides the model and simulated conditions. It keeps the dated terrain and any mosaic registration. Each number is a luminance correlation. Higher is closer. Controls use other years, a flip and displacements.</p>
    <p>The first two rows preserve the winter failures. Returning to the model restored the original image in each measured interior. These tests assess image transfer. They cannot certify survey accuracy or historical geometry.</p></article>""")
    for stage,version in [('matrix','a'),('reserve','c')]:
        folder=root/version/stage
        report=read(folder/'report.json')
        with (D/(stage+'.csv')).open() as source:metrics={r['frame']:r for r in csv.DictReader(source)}
        cases=[k for k in metrics if not k.endswith(('-image','-return'))]
        for key in sorted(cases,key=lambda k:(not k.startswith('BK2026'),k)):
            e=report['events'][key]
            a,b=metrics[key],metrics[key+'-image']
            area,slug=('Charlotte Street','charlotte_st') if key.startswith('BX') else ('Eastern Parkway','eastern_pkwy')
            ref,obs=pair(root/version/'full',folder,slug,key,e)
            capture=folder/(key+'-image.jpg')
            assert pin(capture)==report['events'][key+'-image']['sha256']
            isolated=Image.open(capture).crop((round(e['left'])+18,round(e['top'])+180,round(e['left']+e['width'])-18,round(e['top']+e['height'])-133))
            label=' · reserved zoom' if stage=='reserve' else ''
            note='<b>A control beat the ordinary image.</b>' if a['passed']=='False' else 'The ordinary image led its controls.'
            assert b['passed']=='True'
            chunks.append(f'<article id="{stage}-{key}"><h3>{area} · scene {e["year"]} / aerial {e["image"]}{label}</h3><div class="trip">'+
                          frame(ref,'Projected city source')+frame(obs,'Ordinary · '+a['fixed'])+frame(isolated,'Aerial only · '+b['fixed'])+
                          '</div>'+note+' The isolated image led its controls. <a href="#top">Contents ↑</a></article>')
    chunks.append("""<footer>NYC OTI aerial mosaics, CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ · cropped, projected and annotated for review. Original low-resolution PNGs are projected through the measured camera and terrain. Each displayed source pixel takes its nearest sample within 12 px. The scores use the samples directly. Early registered layers use their declared inverse transformation. Elevation via NOAA. Survey and parcel credits appear in the figures. Columbia University Libraries via Internet Archive, Margaret Louisa Home, AV00070904, published 1904, plate n10, and G. W. Bromley &amp; Co., 1912, AR01414488, plate 100. US public domain. See R1AA reports for receipts and limitations. Private use only. All six rounds remain open.</footer></html>""")
    out.write_text(''.join(chunks))
    print(out.stat().st_size,pin(out))

if __name__=='__main__':build(*map(Path,sys.argv[1:]))
