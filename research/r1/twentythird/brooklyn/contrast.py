"""Post-inspection sensitivity, independent of the transfer. No endpoint tuning."""
from native import *
im=np.asarray(tile_cut('1648')[0].convert('L'))
# At each column ask how long a run below the cutoff includes center row 29.
def run(x,cutoff):
    if im[29,x]>=cutoff:return None
    i=j=29
    while i>0 and im[i-1,x]<cutoff:i-=1
    while j+1<len(im) and im[j+1,x]<cutoff:j+=1
    return [i,j,j-i]
answers={x:[run(x,t) for t in (120,130,140,150,160)]for x in (32,41,42,43,52)}
print(json.dumps(answers,indent=1))
assert answers[42][0]!=answers[42][-1]
assert answers[52][-1] is not None
