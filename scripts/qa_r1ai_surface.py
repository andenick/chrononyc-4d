"""Hold a new orbit across three years. Instrument the unmodified private pilot."""
from pathlib import Path
import sys
import json
from qa_r1ah_challenge import PROBE, SHOT, capture

DATA=Path(__file__).resolve().parents[1]/'research/r1/thirtyfifth'
PLAN=json.loads((DATA/'design.json').read_bytes())
RUNS={k:(PLAN['day'],v) for k,v in zip(('reserve','earlier','later'),PLAN['years'],strict=True)}
MODES=PLAN['modes']
# Count before skipping and after interception. Keep offscreen draws untouched.
MARKER='if(loc.uR1Mask)change'
PATCH="""
       if(loc.uR1Bits && !loc.uR1Test && (mode==='terrain'||mode==='terrainNative')){
         window.skips++;
         return;
       }
       if(loc.uR1Test && (mode==='native'||mode==='terrainNative'))
         change('uColorizeMix','uniform1f',0);
       """
assert PROBE.count(MARKER)==1
TEST=PROBE.replace(MARKER,PATCH+MARKER)
SNAP=SHOT.replace('window.covers={','window.skips=0;window.covers={').replace(
    'covers:window.covers','skipped:window.skips,covers:window.covers')


if __name__=='__main__':
    capture(*map(Path,sys.argv[1:]),probe=TEST,snapshot=SNAP,runs=RUNS,
            passes=MODES,drag=tuple(PLAN['drag']))
