"""Build a private offline contact viewer from three exact Chromium captures per case."""
from pathlib import Path
from base64 import b64encode
from hashlib import sha256
import json, sys

names={
    'charlotte_st':'Charlotte Street',
    'eastern_pkwy':'Eastern Parkway',
    'union_square':'Union Square',
    'astoria_33_31':'Astoria'
}

notes={
    '2127572':'The 1912 year belongs to the lot. Nothing here dates the narrow garage behind the Southern Boulevard frontage.',
    '2010282':'The 1985 deeds do not show when this footprint was occupied. The detailed pilot now follows the 1986 comparison threshold.',
    '2117978':'The short rectangle shares a lot with another structure. OTI code 5110 identifies the garage. A permit with the same street address cannot settle its date.',
    '2010278':'Recent city records support lot 17. The dossier says lot 1. The familiar curved corner cannot verify a historical lot line.',
    '3029618':'The 1930 lot date cannot date the garage at the end of the row. Shadow and image contrast complicate the comparison.',
    '3347227':'Compare the pier bases with the displaced dark shadow. The filter marks the dedication. Only the separate phase study can show an earlier form.',
    '3388743':'This building and its neighbor share a condominium billing label. Address points distinguish 26 from 34 Butler Place.',
    '1090923':'The current outline has no construction year. The white seam in the older aerial is a scan gap.',
    '1084649':'A 2026 record can represent a subdivision. The narrow roof strip alone cannot establish construction.',
    '1091051':'Address points and job 121206408 support 16 East 16th Street. The lot label begins with 14. Check the scan gap separately.',
    '1090084':'Parks identifies a newsstand. The 1800 field does not establish that the kiosk stood on this path in 1924.',
    '4538648':'The 37th Street records share a lot label. The address point for this footprint reads 31-38. The historical doorway is unknown.',
    '4625229':'The first certificate is dated December 2026. The outline was previously eligible in January. Dark margins are outside the aerial.',
    '4538650':'The adjacent 37th Street address point reads 31-36. The irregular number sequence is retained. The image cannot identify a doorway.'
}


def build(old,new,out):
    def read(folder):
        return json.loads((folder/'report.json').read_bytes())
    a,b=read(old),read(new)
    assert not a['errors'] and not b['errors'] and a['index']!=b['index']
    def frame(path,manifest,bin_id,stamp):
        key=bin_id+'-'+stamp
        payload=(path/(key+'.jpg')).read_bytes()
        assert sha256(payload).hexdigest()==manifest['shots'][key]
        return 'data:image/jpeg;base64,'+b64encode(payload).decode()
    items=[]
    for slug,area in b['areas'].items():
        for key,row in area['observations'].items():
            prior=a['areas'][slug]['observations'][key]
            assert prior['date']==row['date'] and row['snapshot']=='visible'
            items.append(dict(area=names[slug],key=key,name=row['detail'].splitlines()[0],
                note=notes[key],states=[prior['selection'],row['selection'],row['snapshot']],
                year=1951 if key=='3029618' else 1924,date=row['date'],detail=row['detail'],
                images=[frame(old,a,key,'early'),frame(new,b,key,'early'),frame(new,b,key,'late')]))
    assert len(items)==len({x['key'] for x in items})==len(notes)
    html=PAGE.replace('/*cases*/',json.dumps(items,separators=(',',':')).replace('<',r'\u003c'))
    assert len(html.encode())<64000000 and Path(__file__).resolve().parents[1] not in out.resolve().parents
    with out.open('x',encoding='utf-8') as f:
        f.write(html)


PAGE="""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><link rel=icon href="data:,">
<title>ChronoNYC · Four neighborhoods under review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f1e9;color:#153342;font:16px/1.5 system-ui,sans-serif}
header{background:#102933;color:white;padding:14px 4%;display:flex;align-items:center;justify-content:space-between;gap:4px;flex-wrap:wrap}
header b{font-size:20px}header em{font-style:normal;color:#76ddc5}header span,small{font:600 12px/1.5 ui-monospace,monospace;letter-spacing:.08em}
main{display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,25%);gap:24px;max-width:1630px;margin:auto;padding:22px 4%}
aside{grid-column:2;grid-row:1}section{grid-column:1;grid-row:1}h1{font:normal 30px/1.15 Georgia,serif;margin:10px 0}
p{margin:10px 0}button,select{font:inherit;color:inherit;background:transparent;border:1px solid #879795;border-radius:6px;padding:8px;min-height:44px;cursor:pointer}
select{width:100%;background:white}nav,footer,div{display:flex;align-items:center;gap:6px}nav button{flex:1;font-size:14px}
button[aria-pressed=true]{background:#0e544f;color:white;border-color:#0e544f}
#photo{display:block;width:100%;margin-top:10px;background:#102933;border-radius:6px;overflow:auto}img{display:block;width:100%;height:auto}
#photo.zoom{height:52vh}#photo.zoom img{width:1380px}#date{background:#fff3d9;border-left:4px solid #bd651c;padding:8px 12px;font-size:14px}
footer{justify-content:space-between;margin:12px 0;font-size:14px}#detail{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}
summary{cursor:pointer;font-weight:600;padding:12px 0}#source{overflow-wrap:anywhere;font-size:13px;color:#455c61}button:focus-visible,select:focus-visible{outline:3px solid #cc6900;outline-offset:2px}
@media(max-width:830px){main{display:flex;flex-direction:column;padding:12px 3%;gap:12px}aside{display:contents}section{order:2}aside>div{display:block;order:1}aside details,#source{order:3}#note{font-size:15px}h1{font-size:23px}nav{gap:3px}nav button{font-size:13px;padding:4px}header b{font-size:16px}header span{font-size:10px}}
</style>
<header><b>ChronoNYC <em>4D</em></b><span>R1 / PRIVATE RESEARCH</span></header>
<main><aside><div style="display:block"><label for="site"><small>PLACE &amp; BUILDING ID</small></label>
<select id="site"></select><h1 id="name"></h1><p id="note"></p></div>
<details><summary>Revised record for the older aerial</summary><p id="detail"></p></details>
<p id="source">Captured in Chromium. Orange marks a selected outline. A missing outline cannot establish vacancy. The December 26 snapshot is an inventory filter. No historical registration approved.<br><br>NYC OTI aerial mosaics, cropped and projected under CC BY 4.0. https://creativecommons.org/licenses/by/4.0/ NYC Open Data, Parks and DOB. Full sources in R1X Evidence.</p></aside>
<section><nav aria-label="Compare captures"><button>Prior build</button><button>Revised</button><button>Snapshot</button></nav>
<p id="date" aria-live="polite"></p><div id="photo" tabindex="0" aria-label="Scrollable capture"><img id="image" width=1380 height=1060 alt=""></div>
<footer><button id="prev">← Back</button><span id="count"></span><button id="size">Full size</button><button id="next">Next →</button></footer></section></main>
<script>
const cases=/*cases*/;
const el=id=>document.getElementById(id), buttons=Array.from(document.querySelectorAll("nav button"));
let index=0, mode=1;
for(const x of cases)el("site").add(new Option(x.key+" · "+x.area,x.key));
function show(){
 const x=cases[index];
 el("site").selectedIndex=index;
 for(const k of ["name","note","detail"])el(k).textContent=x[k];
 el("count").textContent=(index+1)+" / "+cases.length;
 el("date").textContent=(mode===2?2024:x.year)+" aerial · "+(mode===2?"2026-12-26":x.date)+" filter · selection "+x.states[mode];
 el("image").alt=x.area+" · "+x.name+" · "+buttons[mode].textContent+" · "+el("date").textContent;
 el("image").src=x.images[mode];
 buttons.forEach((b,i)=>b.setAttribute("aria-pressed",String(i===mode)));
}
function center(){
 const view=el("photo");
 view.scrollTo(516-view.clientWidth/2,564-view.clientHeight/2);
}
function go(i){index=(i+cases.length)%cases.length;mode=1;show();center()}
buttons.forEach((b,i)=>b.onclick=()=>{mode=i;show()});
el("site").onchange=()=>go(el("site").selectedIndex);
el("prev").onclick=()=>go(index-1);
el("next").onclick=()=>go(index+1);
el("size").onclick=()=>{const wide=el("photo").classList.toggle("zoom");el("size").textContent=wide?"Fit":"Full size";center()};
show()
</script></html>"""


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
