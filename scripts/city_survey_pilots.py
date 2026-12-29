"""Extract four pilot windows, preserving the exact Survey engine and the 56 aerial slots."""
from pathlib import Path
import argparse
from city_field import MARKER, pinned_reader
from city_frames import private_root, digest
from city_model import wire

PILOTS=['union_square','astoria_33_31','charlotte_st','eastern_pkwy']


def extract(reader,out):
    data=pinned_reader(reader,'early-views.json','html')
    data['index']=[r for r in data['index'] if r['kind']=='pilot']
    if ([r['code'] for r in data['index']]!=PILOTS or data['field']['draft']
            or any(len(r['frames'])!=14 for r in data['index'])):
        raise ValueError('Check the four pilots')
    for obj,key in [(data,'reviews'),(data,'studies'),(data['phase'],'cases'),(data['early'],'cases')]:
        obj[key]={k:obj[key][k] for k in PILOTS}
    data['phase']['order']=PILOTS
    data['field']=None
    data['islands']=[]
    data['anomalies']=[v for v in data['anomalies'] if v['code'] in PILOTS]
    shell,payload=reader.read_text().split(MARKER,1)
    css="""#changes,#search,#group{display:none!important}
    .tools.withSurvey #place{flex:1 1 100%;min-width:0;width:100%}
    #survey[aria-pressed=true]{border-color:#c6d5cf}
    #survey{font-size:14px;padding-inline:8px}
    @media(max-width:360px){#place{font-size:14px}}"""
    button='<button id="survey" hidden>Early map</button>'
    if shell.count(button)!=1:
        raise ValueError('Missing survey control')
    shell=shell.replace(button,'').replace('</style>',css+'</style>').replace('<div id="fieldOpen"',button+'<div id="fieldOpen"')
    shell=shell.replace('<title>','<title>Four pilots · ')
    result=(shell+MARKER+wire(data).replace('<',r'\u003c')+'</script>'+payload.split('</script>',1)[1]).encode()
    if len(result)>10_000_000:
        raise ValueError('Check mobile edition size')
    private_root(out).write_bytes(result)
    print(len(result),digest(result))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reader',type=Path)
    p.add_argument('out',type=Path)
    extract(**vars(p.parse_args()))
