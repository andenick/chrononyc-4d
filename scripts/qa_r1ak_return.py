"""Repeat the same 1996 round trip, including a clock refresh at each pose."""
from pathlib import Path
import sys,json
from hashlib import sha256

from qa_r1ak_ground import DATA,PLAN,PROBE,SHOT,controls,capture

RUNS=dict.fromkeys(('reserve','above','refresh','return','settled'),(PLAN['day'],1996))


if __name__=='__main__':
    site,out=map(Path,sys.argv[1:])
    index=sha256((site/'index.html').read_bytes()).hexdigest()
    if index not in [json.loads((DATA/name).read_bytes())['index.html'] for name in ('build.json','fixed.json')]:
        raise ValueError('Unrecognized build')
    capture(site,out,expected_index=index,probe=PROBE,snapshot=SHOT,runs=RUNS,passes=['all','repeat'],
            drag=tuple(PLAN['drag']),before_group=controls)
