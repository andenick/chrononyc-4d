"""Constrain final build changes to the two alternate date labels and their chunk references."""
import sys
from PIL import Image, ImageChops
from r1y_cases import Path,pin,read


def verify(before,after):
    def paths(base):
        return {p.relative_to(base).as_posix():p for p in base.rglob('*') if p.is_file()}
    a,b=paths(before/'full'),paths(after/'full')
    for root,tree in ((before,a),(after,b)):
        manifest=read(root/'integrity/full.json')['files']
        assert {k:pin(f) for k,f in tree.items()}=={k:v if isinstance(v,str) else v['sha256'] for k,v in manifest.items()}
    edits={}
    for stem in ('index','spark.module','HistoricalReview'):
        x,=[k for k in a if k.startswith('assets/'+stem+'-') and k.endswith('.js')]
        y,=[k for k in b if k.startswith('assets/'+stem+'-') and k.endswith('.js')]
        edits[Path(x).name]=Path(y).name
    changes=[]
    for name,path in a.items():
        dst='assets/'+edits[Path(name).name] if Path(name).name in edits else name
        if name==dst and pin(path)==pin(b[dst]):continue
        assert name=='index.html' or Path(name).name in edits
        text=path.read_text()
        for old,new in edits.items():text=text.replace(old,new)
        if 'HistoricalReview' in name:
            for key in ('Alternate · ','Teal · alternate '):
                assert text.count(key+'BIN ')==1
                text=text.replace(key+'BIN ',key+'2026 BIN ')
        assert text==b[dst].read_text(),name
        changes.append(name)
    assert len(a)==len(b)
    print(len(a),'files checked, only alternate date labels and chunk references changed',changes)
    prior=read(before/'capture/report.json')
    final=read(after/'capture/report.json')
    assert set(prior['items'])==set(final['items']) and len(final['items'])==44
    count=0
    for uid,case in prior['items'].items():
        new=final['items'][uid]
        assert new==case
        for mode,doc in new['files'].items():
            count+=len(doc['panels'])
            file=doc['file']
            if 'alternate' not in case['files']:
                assert prior['frames'][file]==final['frames'][file]
            else:
                # The button is visible in every mode of these three cases.
                first,second=[Image.open(root/'capture'/file) for root in (before,after)]
                box=ImageChops.difference(first,second).getbbox()
                assert box and box[2]<doc['panels'][0]['left'],box
                print(file,box)
    assert count==496
    print(count,'stable canvas digests, orientations, viewport coordinates and record keys')


if __name__=='__main__':verify(*map(Path,sys.argv[1:]))
