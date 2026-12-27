"""In-memory counterfactuals in a fixed-sun draw. No changes to production weather."""
import json
from pathlib import Path
import sys

from qa_r1ag_snow import TEST, capture, digest

ROOT=Path(__file__).resolve().parents[1]/'research/r1/thirtyfourth'
RUNS={'target':(45,1996),'rival':(45,1951),'reserve':(45,1951)}
LEVELS={'none':0,'half':.2125,'all':.425,'mid':.7125,'max':1}
PASSES=['all','tag','none','half','mid','max','repeat','image']
# Retain the original shader masks on all fragments. "all" and "repeat" leave
# the station uniform untouched, so both also provide ordinary baselines.
PROBE=TEST.replace('const bits=window.r1Masks[mode]??7;',"""
       const bits=7;
       if(loc.uSnowCover && (loc.uR1Test||loc.uR1Bits) && Object.hasOwn(window.snowLevels,mode)){
           change('uSnowCover','uniform1f',window.snowLevels[mode]);
       }""")
OVERRIDES={k:v for k,v in LEVELS.items() if k!='all'}


def run(full,out):
    design=json.loads((ROOT/'design.json').read_bytes())
    assert list(LEVELS.values())==design['levels'] and digest((full/'index.html').read_bytes())==design['pilot']
    capture(full,out,probe='window.snowLevels='+json.dumps(OVERRIDES)+';\n'+PROBE,
            runs=RUNS,passes=PASSES,drag=(329,405),levels=LEVELS)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
