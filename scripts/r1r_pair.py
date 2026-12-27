"""Small aligned reader projection. Withhold old unsupported and crossing windows."""
from r1r_section import E, read, json


def pair(profiles,flight):
    if flight['flight']!='4920' or flight['missing']:
        raise ValueError('Expected earlier complete receipts')
    def value(obs):
        return obs['median'] if obs['ok'] else None
    result={}
    for key,r in profiles.items():
        old=flight['locations'][key]
        if old['pose']['bin']!=r['bin']:
            raise ValueError('Building mismatch')
        samples=[]
        for w,v in zip(r['sections'],old['stations'],strict=True):
            if w['s']!=v['m']:
                raise ValueError('Distance mismatch')
            samples.append(value(v['center']) if w['before'] else None)
        result[key]=dict(eye=value(old['eye']),n=old['eye']['n'],grade=samples)
    return result


if __name__=='__main__':
    result=pair(read(E/'section/profile.json'),read(E/'verification/4920.json'))
    print(json.dumps(result,indent=2,allow_nan=False))
