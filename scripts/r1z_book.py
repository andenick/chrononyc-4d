"""Extend the R1Y contact book with independent transition evidence and alternative hypotheses."""
from r1y_book import build,Image,BytesIO,b64encode,HERE,sys,Path,read,pin,NOTES
import subprocess

root=HERE.parent/'twentysixth'
intro="""<style>.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(196px,100%),1fr));gap:8px}
aside{padding:16px;background:#142d38;border-left:3px solid #83e1c9;margin-block:16px}
h3{margin:0}td,th{text-align:left;padding:3px 9px 3px 0;font-size:.92em}</style>
<aside><h3>Where the evidence changed</h3>
<a href="#BX01">Roof to courts</a> · <a href="#BK01">Basin offset</a> ·
<a href="#MN03">Façade support</a> · <a href="#MN13">Two roof levels</a> ·
<a href="#QN12">Height disagreement</a> · <a href="#QN16">Two candidates</a>
<p>The three alternate outlines use the same teal as the largest overlap and have their own panels. The additional strips below selected records use independent windows and scales. Select the area and record in Explore to switch the outlines.</p></aside>"""
notes=NOTES|dict(MN03="The 2021 bracing permit for 16 East 16th calls for temporary support of the remaining historic façade. The images cannot establish how much survived.",
                 MN13="A single outline in the later inventory spans both MN13 and MN19. Their 2017 roof returns have different levels.",
                 QN16="Compare both teal candidates. Current addresses and the 2011 document index disagree. The 3.86 m² lead is sensitive to small shifts.")
hints={
 'BX01':'BIN 2117970 · The pale surface disappears between the 2018 and 2020 images. Courts appear by 2022. The demolition permit was issued on March 5, 2020. A completion date remains unknown.',
 'BK01':'The Parks point falls close to the observed core. The modeled center is about 20.5 m away. Look west of the gold square.',
 'BK02':'A test shift based on the basin increased the modeled supports’ overlap with the road from 4.0 to 13.4 m². Keep the column positions unresolved.',
 'MN03':'The 2022 roof pattern changes markedly. Temporary support filing M00400453-I1, demolition 123923102 and replacement 121206408 all use 16 East 16th. The scene label uses 14.',
 'MN13':'The 2017 inner roof medians differ by 13.27 m. A filing for demolition work on selected floors of the combined property cannot establish which former part changed.',
 'MN19':'This repeats the MN13 window. The two cases share one observation. The job describes work on selected floors.',
 'QN12':'A pair of independent surveys places the median near 21.85 m, with a lower band around 18.4 m. The measured heights could reflect a stepped roof.',
 'QN14':'On block 649, lot 56 and lot 157 exchange street numbers between the 2011 index and current address points. Inspect QN16 before assigning the entrances.',
 'QN16':'A sensitivity test moves only the retired outline. Neither candidate establishes the address of the predecessor.'
}


def fig(im,title,code):
    b=BytesIO()
    im.thumbnail((480,480),Image.Resampling.LANCZOS)
    im.save(b,format='JPEG',quality=91)
    src=b64encode(b.getvalue()).decode()
    return f'<figure><figcaption>{title}</figcaption><img class="epoch" alt="{code} · NYC OTI {title}" src="data:image/jpeg;base64,{src}"></figure>'

def details(code,case):
    if code not in hints:return ''
    group=code[:2]
    row=''
    table=''
    if group in ('BX','BK'):
        for year,meta in read(root/'pilots/epochs.json')['sites'][code]['layers'].items():
            path=scratch/'r1z-pilots'/code/(year+'.png')
            assert pin(path)==meta['sha256']
            row+=fig(Image.open(path),year,code)
    elif group=='MN':
        for year in [2020,2022,2024]:
            raw=subprocess.check_output([sys.executable,'-B',root/'manhattan/inspect_window.py',scratch,
                    'MN03' if code=='MN03' else 'MN1319',str(year),'20'])
            row+=fig(Image.open(BytesIO(raw)),year,code)
    else:
        file=scratch/'r1y-queens'/('q'+code[2:]+'.jpg')
        assert pin(file)==read(root/'strips.json')[code]
        strip=Image.open(file)
        for j,year in enumerate([2006,2008,2010,2012],3 if code=='QN12' else 4):
            row+=fig(strip.crop((200*j,0,200*(j+1),200)),year,code)
        if code=='QN16':
            import csv
            table='<table><tr><th>Test shift</th><th>4538649</th><th>4538648</th></tr>'
            with (root/'queens/shift.csv').open() as f:
                for r in csv.DictReader(f):
                    d=float(r['shift'])
                    title='Original' if not d else f'{abs(d):g} m '+('SW' if d>0 else 'NE')
                    table+=f'<tr><td>{title}</td><td>{100*float(r["share4538649"]):.1f}%</td><td>{100*float(r["share4538648"]):.1f}%</td></tr>'
            table+='</table><small>Share of the held outline inside each candidate. Both viewer panels use the original coordinates.</small>'
    return '<aside><h3>Additional evidence · NYC OTI</h3><div class="row">'+row+'</div><p>'+hints[code]+'</p>'+table+'</aside>'


if __name__=='__main__':
    pack,tiles,capture,scratch,out=map(Path,sys.argv[1:])
    build(pack,tiles,capture,out,sys.modules[__name__])
