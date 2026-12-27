"""Repeat R1S mark tests on axis-aligned area grids. No translation or search."""
from pathlib import Path
import json,sys

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'nineteenth/pilots'))
from audit import read,spots

results={}
for stage in ['a','b','c']:
    grids=read(here.parent/'grid'/(stage+'.json'))
    # R1S rotates forward, left. Origin looking east is the identity basis.
    results[stage]={slug:spots({'area':slug,'eye':[0,0],'target':[1,0]},grids[slug])
                    for slug in ('charlotte_st','eastern_pkwy')}
body=json.dumps(results,indent=2)+'\n'
if '--print' in sys.argv:
    print(body,end='')
else:
    assert body==(here/'marks.json').read_text()
    print('City spot comparisons matched.')
