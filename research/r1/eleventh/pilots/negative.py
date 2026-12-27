"""Destructive simulations on in-memory copies. Do not alter the frozen data."""
from copy import deepcopy
from replay import HERE, area, data, verify_readings


def require_rejection(fn, *args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise RuntimeError('Unexpected acceptance of corrupted input')


def main():
    rows={p['id']:p for p in data(HERE/'points.json')}
    plan=data(HERE/'plan.json')
    read=verify_readings(plan,rows)
    src=data(HERE/'sources.json')
    for region,key,mask in [('charlotte_st','BX13',[1171,720]),
                            ('eastern_pkwy','BK05',[1110,912])]:
        assert len(area(key[:2],src[region],rows,read,None)['points'])==15
        copied=deepcopy(rows)
        copied[key]['pixels']['1951'][1]+=0.5
        require_rejection(verify_readings,plan,copied)
        copied=deepcopy(rows)
        copied[key]['pixels']['1924']=mask
        require_rejection(area,key[:2],src[region],copied,read,None)
        print(region, 'rejected 0.5 px transcription change and stripe insertion')


if __name__=='__main__':
    main()
