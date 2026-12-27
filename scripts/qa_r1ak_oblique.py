"""Compare a frontal and two symmetric obliques from the new controls. No camera fit."""
import sys
from pathlib import Path
from qa_r1ai_arch import run

if __name__=='__main__':
    site,root=map(Path,sys.argv[1:])
    for key,plate,angle in (('oblique','5',30),('reverse','5',-30),('straight','5',0),('piers','4',0)):
        run(site,root/key,front=True,plate=plate,angle=angle)
