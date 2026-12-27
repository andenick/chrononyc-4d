"""Verify unchanged pilot code, actual case pixels and two historical source decodes."""
from pathlib import Path
import sys
from copy import deepcopy
from PIL import Image,ImageChops
import numpy as np
from r1y_cases import pin,read

def verify(root,previous):
    def files(stage):
        path=root/stage/'full'
        manifest=read(path.parent/'integrity/full.json')['files']
        out={f.relative_to(path).as_posix():f for f in path.rglob('*') if f.is_file()}
        assert {k:pin(f) for k,f in out.items()}=={k:v if isinstance(v,str) else v['sha256'] for k,v in manifest.items()}
        return out
    final=files('d')
    for stage in ['a','b','c']:
        prior=files(stage)
        assert len(prior)==len(final)==501
        changes={}
        for name in ['HistoricalReview','spark.module','index']:
            for ext in ['.js','.css']:
                a=[n for n in prior if n.startswith('assets/'+name+'-') and n.endswith(ext)]
                b=[n for n in final if n.startswith('assets/'+name+'-') and n.endswith(ext)]
                if not a and not b:continue
                assert len(a)==len(b)==1
                if a!=b:changes[a[0][7:]]=b[0][7:]
        for k,path in prior.items():
            dst='assets/'+changes[path.name] if path.name in changes else k
            if k==dst and pin(path)==pin(final[dst]):continue
            assert k=='index.html' or path.name in changes
            if k.startswith('assets/HistoricalReview-'):continue
            s=path.read_text()
            for old,new in changes.items():s=s.replace(old,new)
            assert s==final[dst].read_text(),k
        print('Verified pilot and all data for',stage,changes)
    final_report=read(root/'d/capture/report.json')
    for p in (previous,root/'c'):
        r=read(p/'capture/report.json')
        n=0
        for uid,case in r['items'].items():
            new=deepcopy(final_report['items'][uid])
            stem=case['files']['clean']['file'].removesuffix('-clean.jpg')
            notes={'astoria_33_31-16'}
            if p==previous:
                notes.update(('charlotte_st-01','eastern_pkwy-02','union_square-13','union_square-19','astoria_33_31-12'))
            if stem in notes:
                assert case['note']!=new['note']
                new['note']=case['note']
            if p==previous and stem=='union_square-03':
                # The source button changes vertical centering, not the panel pixels.
                for mode,info in new['files'].items():
                    for panel,old in zip(info['panels'],case['files'][mode]['panels']):
                        assert 11<old['top']-panel['top']<13
                        panel['top']=old['top']
            assert new==case,uid
            n+=4*len(case['files'])
        assert n==496
        edits=[k for k,v in r['frames'].items() if v!=final_report['frames'][k]]
        print(str(p),'496 canvas panels unchanged. Screens with differences',edits)
        if p==root/'c':
            for k in edits:
                assert 'astoria_33_31-16-' in k
                a,b=[Image.open(root/s/'capture'/k) for s in ('c','d')]
                box=ImageChops.difference(a,b).getbbox()
                print(k,box)
                edge=next(m['panels'][0]['left'] for case in final_report['items'].values() for m in case['files'].values() if m['file']==k)
                assert box and box[2]<edge
    q=root/'d/front'
    a=Image.open(root/'d/pack/review/union_square/Bromley-n119.jpg').convert('RGB').crop((250,2400,1320,3190))
    b=Image.open(Path('viewer/src/scene/MargaretLouisa.webp')).convert('RGB')
    for key,expected in [('atlas',a),('home',b)]:
        f=q/(key+'.png')
        assert pin(f)==pin(root/'d/singlefront'/f.name)==pin(root/'c/front'/f.name)
        rgb=Image.open(f).convert('RGB')
        x=np.array(expected.convert('L'),float)
        y=np.array(rgb.convert('L'),float)
        ncc=np.corrcoef(x.ravel(),y.ravel())[0,1]
        err=abs(x-y).mean()
        print(key,expected.size,ncc,err)
        assert ncc>.995 and err<2
    for stage in ['a/matrix','a/winter','a/lens','a/both','a/controls','a/delay','c/reserve','c/front','d/front','d/singlefront','d/capture']:
        p=root/stage
        r=read(p/'report.json')
        assert not r['errors']
        if 'events' in r:
            assert r['index']==pin(p.parent/'full/index.html')
            hashes={k+'.jpg':v['sha256'] for k,v in r['events'].items()}
        else:
            hashes=r.get('frames') or r['files']
        for name,h in hashes.items(): assert pin(p/name)==h
        print(stage,len(hashes),'verified files')

if __name__=='__main__':verify(*map(Path,sys.argv[1:]))
