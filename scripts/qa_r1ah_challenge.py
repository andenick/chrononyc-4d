"""Reviewer-requested post hoc contrast, no use as a tuning target."""
from pathlib import Path
import sys
from qa_r1ag_snow import capture, SNAP, TEST

# Change the observed uniform before the shader hook, while keeping both mesh
# fragment groups active. Read it back from every intercepted onscreen draw.
PROBE=TEST.replace("const bits=window.r1Masks[mode]??7;", """
       const bits=7;
       if(loc.uSnowCover && (loc.uR1Test||loc.uR1Bits)){
         if(mode==="none" || (mode==="models" && loc.uR1Test) || (mode==="ground" && loc.uR1Bits))
           change("uSnowCover","uniform1f",0);
         if(window.covers){
           const type=loc.uR1Test?"terrain":"model";
           const value=String(read("uSnowCover"));
           const group=window.covers[type];
           group[value]=(group[value]||0)+1;
         }
       }""")
SHOT=SNAP.replace("window.testMode=mode", "window.covers={terrain:{},model:{}};window.testMode=mode").replace(
    "tagDraws:window.tagDraws","covers:window.covers,tagDraws:window.tagDraws")
PASSES=('all','tag','none','ground','models','repeat','image')


if __name__=='__main__':
    capture(*map(Path,sys.argv[1:]),probe=PROBE,runs={'reserve':(45,1996),'control':(45,1951)},
            drag=(329,405),passes=PASSES,snapshot=SHOT)
