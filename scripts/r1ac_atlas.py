"""Bind reviewed frames and the complete 3D roof study into one private offline review."""
from pathlib import Path
from html import escape
import hashlib
import base64
import json
import sys

SITES=[
    ("charlotte_st","Charlotte Street","A roof across a low strip",
     "The 1500 Boston Road model spans a strip where both later surveys report much lower returns. A 1977 façade and the precise roof edges remain unresolved.",
     "The inventory starts in 1933. The current outline helps locate the bend. It cannot establish a 1924 building.",
     "r1ac-pilots/comparison.jpg","4a42b2561eea2dd79c93df5772a85940af1f9d8950c4eb86f6ab9d60e9c88756",
     "Left to right, 1924, 1951, 1996 and 2024. The lower panels add the current outline in yellow and low survey groups from 2013–14 and 2017. A shifted group also matches. No roof edit follows."),
    ("eastern_pkwy","Eastern Parkway","Trees beside the pavilion marks",
     "Two surveys put the eastern candidate near 5.6 m above local ground. Readings also rise among branches farther west. Neither result locates a footing.",
     "The combined columns and pavilions remain withheld. A blank area cannot establish absence.",
     "r1aa/d/capture/eastern_pkwy-02-held.jpg","fec65071ed7615d63cf8ab77b325b6350c9b3cee3de4f59e66684d68b0dbb0c5",
     "Earlier diagnostic from the same compact build. The gold extent tests a disputed model against paths and roofs. Shadow can explain an aerial mark. Canopy can contribute elevated first returns."),
    ("union_square","Union Square","Washington changed position",
     "The 1923 description places the rider on the southeast island. The 1939 guide places him inside the park near 14th Street. The precise move date remains open.",
     "The monument is tied to a modern inventory point only. The white strip across the 1924 mosaic is a source gap.",
     "r1ac-manhattan/comparison.jpg","ecd86a68b2f171bca521348adba4a6b53fcab34606f9426c6844b15c317634bf",
     "The two plates distinguish Washington from Lincoln. The right panel uses modern points. The 1939 order and spacing disagree with parts of this arrangement. A current flagstaff cannot date the earlier pole."),
    ("astoria_33_31","Astoria","33rd Street at 31st Avenue",
     "The first retrieved record explicitly naming 33-02 dates to 1983. A 1966 deed identifies lot 39 without a street number. No entrance has been located.",
     "The 1924 image and the recorded construction year do not establish flight order. The present outline falls partly over apparent roadway. The viewer warns of a 12.75 m mismatch.",
     "r1ac-queens/SignOrders.png","390ade77abc8d48573a42fc0c18db6c3f673954a0a584adcc72554c72bf405d6",
     "The southern sign references agree after adjusting their baselines. They favor 33-04 over 33-02 under one-metre perturbations. They cannot identify a historical doorway.")
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def image(path, expected):
    if sha(path)!=expected:
        raise ValueError(f'Changed image {path}')
    fmt='png' if path.suffix=='.png' else 'jpeg'
    return 'data:image/'+fmt+';base64,'+base64.b64encode(path.read_bytes()).decode()


def build(work, qa, target):
    report=json.loads((qa/'final-areas/report.json').read_bytes())
    roof=work/'r1ac/d.html'
    assert not report['errors'] and len(report['items'])==20
    assert sha(roof)==json.loads((qa/'link-d/report.json').read_bytes())['study']
    rows=[]
    for area,name,title,text,limit,ref,code,note in SITES:
        images=[]
        for year,clock in [(1924,1924),(1924,2026),(1951,2026),(1996,2026),(2024,2026)]:
            key=f'{area}-{year}-{clock}.jpg'
            entry=report['items'][key]
            state=entry['state']
            assert int(state['displayedYear'])==year and state['area']==area
            images.append(dict(src=image(qa/'final-areas'/key,entry['sha256']),year=year,
                               clock=clock,selection=state['selection']))
        rows.append(dict(name=name,title=title,text=text,limit=limit,figure=image(work/ref,code),note=note,images=images))
    path=Path(__file__).resolve().parents[1]/'viewer/atlas.template.html'
    page=path.read_text().replace('<!-- ROOF -->',escape(roof.read_text(),quote=True))
    target.write_text(page.replace('/* DATA */',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')))
    print(sha(target),target.stat().st_size)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
