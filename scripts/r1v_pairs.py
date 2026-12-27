"""Replay all three Class C browser trials and isolate the endpoint correction."""
from qa_r1v_rails import Path, ArgumentParser, json, sha256, np, Image, comparison, CASES, PILOTS

TRIAL = Path(__file__).resolve().parents[1]/'research/r1/twentysecond/trial'


def audit(frames):
    versions = [json.loads((TRIAL/(letter+'.json')).read_text()) for letter in 'abc']
    assert all(not t['errors'] and t['areas'].keys()==PILOTS.keys() for t in versions)
    result = {}
    def read(letter,code):
        path=frames/letter/'probe'/(code+'.png')
        if not path.exists():
            path=frames/(code+'.png')
        assert sha256(path.read_bytes()).hexdigest()==code
        return np.array(Image.open(path).convert('RGB'))
    for slug in PILOTS:
        areas=[d['areas'][slug] for d in versions]
        assert all(a['cases'].keys()==CASES.keys() for a in areas)
        assert all({**a,'cases':None}=={**areas[0],'cases':None} for a in areas)
        for key,args in CASES.items():
            rows=[a['cases'][key] for a in areas]
            a,b,c=rows
            assert a['off']==b['off']==c['off']
            assert not b['fail'] and not c['fail']
            assert b['allowed']==c['allowed']
            masks=[]
            for letter,row in zip('abc',rows):
                assert tuple(row['params'])==args
                off,on=[read(letter,row[t]) for t in ('off','on')]
                if letter=='b':
                    guarded=on
                mask=np.any(off!=on,axis=-1)
                masks.append(mask)
                other=comparison(areas[0],args[2],args[3])
                assert mask.sum()==row['changed'] and (mask&other).sum()==row['comparison']
                if letter!='a':
                    assert row['comparison']==0 and bool(mask.any())==row['allowed']
            expected=guarded.copy()
            if slug=='bk':
                expected[:,:320]=off[:,:320]
            assert np.array_equal(on,expected)
            assert not (masks[1]&~masks[0]).any()
            result[slug+'/'+key]=int(masks[1].sum()-masks[2].sum())
    assert result['bk/1924']==40
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('frames',type=Path)
    print(json.dumps(audit(parser.parse_args().frames),indent=2))
