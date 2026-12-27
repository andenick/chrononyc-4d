"""Plot every B midpoint against earlier ground support using portable summaries."""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch

HERE=Path(__file__).resolve().parent
b=json.loads((HERE/'b.json').read_text())['poses']
labels={'bxFront':'School · park','bxCorner':'School · corner','bxWalk':'School · walk',
        'bkFront':'Library · plaza','bkWing':'Library · wing','bankfront':'Savings Bank · west',
        'bankcorner':'Savings Bank · corner','north31':'33-01 · north frontage','south31':'33-02 · south frontage'}
ink='#123340'
paper='#faf9f6'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
                     'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.edgecolor':ink})
fig,axes=plt.subplots(3,3,figsize=(15,9.8),facecolor=paper)
fig.subplots_adjust(left=.061,right=.965,bottom=.137,top=.776,wspace=.206,hspace=.805)
fig.text(.056,.918,'Where the earlier survey supports a comparison',weight='bold',fontsize=23)
fig.text(.056,.872,'B surface at each square center compared with 2013–14 ground medians. Rows run from the eye to the aim point.',fontsize=13)
palette={
 '≤ 5 cm':'#a9dbd0','> 5 to 10 cm':'#43898b','> 10 to 20 cm':'#183e50','> 20 cm':'#b33428',
 'Earlier support missing':'#e0ded7','No B square':'#ffffff'
}
legend=[Patch(facecolor=col,edgecolor='#98a6ac' if col=='#ffffff' else 'none',
              hatch='///' if col=='#ffffff' else '',label=key) for key,col in palette.items()]
fig.legend(handles=legend,loc='center left',bbox_to_anchor=(.049,.825),frameon=False,ncol=6,columnspacing=1.4)
for ax,(k,label) in zip(axes.flat,labels.items(),strict=True):
    bins=b[k]['stations']
    ax.set_title(label,fontsize=13,loc='left',weight='bold',pad=10)
    ax.spines[:].set_visible(False)
    ax.set_facecolor(paper)
    for j,strip in enumerate(('right','center','left')):
        for q in bins:
            cell=q[strip]
            d=cell['4920']
            if cell['condition']!='resolved':
                key=5
            elif d is None:
                key=4
            else:
                key=sum(abs(d)>bound for bound in (.05,.10,.20))
            ax.add_patch(Rectangle((q['m']-1,j),2,1,facecolor=list(palette.values())[key],
                                   edgecolor='#9aa6ae' if key==5 else paper,
                                   hatch='///' if key==5 else None,linewidth=.72))
    width=len(bins)*2
    ax.set(xlim=(0,width),ylim=(0,3),yticks=[.5,1.5,2.5],yticklabels=['R','C','L'])
    ax.set_xticks(range(0,width+1,10 if width>26 else 4))
    ax.tick_params(length=0,labelsize=10)
    ax.text(0,-.365,'Earlier comparison   '+str(sum(b[k]['scores']['4920_'+tag]['matched'] for tag in ('left','center','right')))+' / '+str(len(bins)*3)+' squares',transform=ax.transAxes,fontsize=10)
fig.text(.056,.058,'L, C, R show left, center and right channels. Horizontal distance in metres. Panel scales vary. Hatching includes the school wall exclusion.',size=11)
fig.text(.056,.023,'ChronoNYC 4D   /   R1S     •     Absolute differences     •     Local survey test only     •     No historical or access determination',size=9,color='#52616a')
fig.savefig(Path(sys.argv[1]),dpi=100,metadata={'Software':'ChronoNYC 4D'})
