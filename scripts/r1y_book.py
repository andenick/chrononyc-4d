"""Make an offline, script-free contact book with original OTI samples beside actual browser frames."""
from html import escape
from io import BytesIO
from base64 import b64encode
from r1y_sources import Path,Image,np,sample_factory,read,pin,HERE,sys,YEARS,csv

NAMES={'charlotte_st':('BX','Charlotte Street'),'eastern_pkwy':('BK','Eastern Parkway'),
       'union_square':('MN','Union Square'),'astoria_33_31':('QN','33rd Street & 31st Avenue')}
NOTES={
    'BX01':'The 1996 roof and 2017 raised surface precede painted courts. A permit alone cannot settle a removal day.',
    'BX04':'Compare BX05 and BX06. Their boxes coincide and enclose the ranch shape. Reusing a box cannot prove a succession at this address.',
    'BK01':'Look left of the square in 1996 and 2024. The basin is offset even before adding a model.',
    'MN03':'16 East 16th has both demolition and replacement evidence. The city status alone misses this sequence.',
    'MN05':'Compare MN06 and MN15–18. Six lot filings share another BIN. Look for the common large shape in teal and the white seam in 1924.',
    'MN08':'The same-lot demolition entry predates the recorded start. The two may describe different buildings.',
    'MN19':'Compare MN13. The record reports a merger and part of the teal polygon extends beyond this crop.',
    'QN12':'At this corner the old and current height fields differ sharply, 16 and 60.81 ft. They share 82.3% of the combined area.',
    'QN16':'The two largest overlaps differ by just 3.86 m². Compare QN14 before assigning either current building.'
}
HEAD="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>ChronoNYC 4D · 44 withheld outlines</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0b1a23;color:#edf6fa;font:16px/1.5 system-ui}
main{max-width:1450px;padding:0 clamp(14px,4vw,62px);margin:auto}header{padding:34px 0 20px}
h1,h2{letter-spacing:-.03em;line-height:1.14;margin:10px 0}h1{font-size:clamp(32px,5vw,64px)}
h2{font-size:clamp(22px,3vw,34px)}p{max-width:84ch;margin:10px 0}strong,a{color:#7ce4cd}
a{display:inline-block;padding:9px 10px 9px 0;text-underline-offset:4px}section{border-top:1px solid #55717e;padding:25px 0}
.deck{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
figure{margin:0}img{width:100%;height:auto;display:block;border-radius:6px}
small,footer{color:#aac0ca;overflow-wrap:anywhere}figcaption{padding:6px 0;font-weight:600}
em{color:#ffda72;font-style:normal}details{padding:10px 0}summary{cursor:pointer}
@media print{section{break-inside:avoid}body{color:black;background:white}.deck{grid-template-columns:repeat(3,1fr)}}
</style><main><header id="top"><strong>CHRONONYC 4D &nbsp; / &nbsp; PRIVATE RESEARCH &nbsp; / &nbsp; R1 OPEN</strong>
<h1>44 withheld outlines</h1>
<p>Compare independently projected NYC aerial tiles with the built viewer. Each square reads left to right, <b>1924 and 1951</b> above <b>1996 and 2024</b>. North is up. Flight dates can vary.</p>
<p><em>Gold</em> marks a disputed outline. <strong>Teal</strong> marks the largest overlap in the December 2026 sample. Pink stripes mark scan damage. An outline over an older image is a question about the site. All 44 remain outside ordinary playback.</p>"""


def picture(im,label,code):
    im=im.resize((560,560),Image.Resampling.LANCZOS)
    stream=BytesIO()
    im.save(stream,format='JPEG',quality=90)
    encoded=b64encode(stream.getvalue()).decode()
    return f'<figure><figcaption>{label}</figcaption><img width="560" height="560" alt="{code} · {label}, 1924, 1951, 1996 and 2024" src="data:image/jpeg;base64,{encoded}"></figure>'


def build(pack,tiles,capture,out,extra=None):
    items=read(HERE/'intersections.json')
    report=read(capture/'report.json')
    assert not report['errors'] and report['index']==pin(pack/'index.html')
    log=read(HERE.parent/'second/tiles/receipts.json')
    with ((extra.root if extra else HERE)/'raw.csv').open() as f:stats=list(csv.DictReader(f))
    ids={}
    for area,(tag,name) in NAMES.items():
        for i,uid in enumerate((u for u,r in items.items() if r['area']==area),1):
            ids[tag+str(i).zfill(2)]=uid
    def link(code,label):
        return '<a href="#'+code+'">'+label+'</a>'
    body=[HEAD,*[link(tag+'01',name) for tag,name in NAMES.values()],
        '<details><summary>Jump to a record</summary>',*[link(code,code) for code in ids],
        '</details><small>NYC Office of Technology and Innovation, CC BY 4.0 · cropped, projected and resized. NYC DOB, NYC Parks and city footprints via NYC Open Data. Source receipts and limitations are in the R1Y reports.</small></header>']
    if extra:body.append(extra.intro)
    last=''
    for idx,(code,uid) in enumerate(ids.items()):
        spec=items[uid]
        area=spec['area']
        case=report['items'][uid]
        if last!=area:
            path=pack/'review'/area/'scene.json'
            assert pin(path)==spec['scene']
            sample=sample_factory(read(path),tiles,log,True)
            last=area
        w,s,e,n=spec['extent']
        t=(np.arange(278)+.5)/278
        raw=sample(*np.meshgrid(w+t*(e-w),n-t*(n-s)))
        composite=Image.new('RGB',(560,560),(11,26,35))
        for j,im in enumerate(raw):composite.paste(Image.fromarray(im),(282*(j%2),282*(j//2)))
        body.append(f'<section id="{code}"><strong>{code} &nbsp; / &nbsp; {NAMES[area][1]}</strong><h2>{escape(case["label"])}</h2>')
        body.append('<em>'+escape(case['why'])+'</em><p>'+escape(extra.notes.get(code,case['note']) if extra else NOTES.get(code,case['note']))+'</p><div class="deck">')
        body.append(picture(composite,'NYC OTI · source tiles',code))
        for mode,title in [('held','Viewer · withheld'),('current','Viewer · comparison'),('alternate','Viewer · alternate')]:
            if mode not in case['files']:continue
            meta=case['files'][mode]
            shot=capture/meta['file']
            assert pin(shot)==report['frames'][shot.name]
            a,b,c,d=meta['panels']
            assert [p['frame']['year'] for p in (a,b,c,d)]==list(YEARS)
            rect=[a['left'],a['top'],d['left']+d['width'],d['top']+d['height']]
            body.append(picture(Image.open(shot).crop(tuple(map(round,rect))),title,code))
        body.append('</div><p>'+escape(case['match'])+'</p>')
        if case['entry']:body.append('<p>'+escape(case['entry'])+'. A record edit or filing cannot establish the event day.</p>')
        if extra:body.append(extra.details(code,case))
        scores=[float(r['center']) for r in stats if r['uid']==uid]
        assert len(scores)==4*len(case['files'])
        body.append(f'<small>{uid} · {e-w:.1f} m across · Minimum image correlation {min(scores):.3f} · Historical registration unresolved</small><nav>'+
                    link('top','Index')+link(list(ids)[idx-1],'Previous')+link(list(ids)[(idx+1)%44],'Next')+'</nav></section>')
    assert len(ids)==44
    out.write_text(''.join(body)+'<footer>CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · Private local review only</footer></main></html>')
    print(out.stat().st_size,pin(out))


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
