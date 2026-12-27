"""Exercise all four dates from a new fixed orbit in the corrected detailed pilot."""
from pathlib import Path
from hashlib import sha256
import sys
import json
from qa_r1ai_surface import TEST,SNAP,capture

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtysixth'
PLAN=json.loads((DATA/'design.json').read_bytes())
RUNS={k:(PLAN['day'],v) for k,v in zip(('reserve','earlier','later','original'),PLAN['years'],strict=True)}


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    pins=json.loads((DATA/'build.json').read_bytes())
    for name,digest in pins.items():
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    capture(root,out,probe=TEST,snapshot=SNAP,runs=RUNS,passes=PLAN['modes'],
            drag=tuple(PLAN['drag']),expected_index=pins['index.html'])
