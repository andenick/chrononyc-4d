"""Offline chart of supported medians. No imagery or individual returns."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE=Path(__file__).resolve().parent
read=lambda name:json.loads((HERE/(name+'.json')).read_text())
grades=[read(f)['locations'] for f in ('4920','9306')]
comparison=read('comparison')['sites']
site={
    'bxFront':'School · park position','bxCorner':'School · corner','bxWalk':'School · sidewalk',
    'bkFront':'Library · plaza','bkWing':'Library · wing','bankfront':'Savings Bank · west',
    'bankcorner':'Savings Bank · corner','north31':'33-01 · north frontage','south31':'33-02 · south frontage'
}
paper='#faf9f5';ink='#163440'; hues=['#963e1b','#04707b'];neutral='#647b84'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,'axes.labelcolor':ink,
                     'xtick.color':ink,'ytick.color':ink,'axes.edgecolor':ink})
fig,axes=plt.subplots(3,3,figsize=(15,10.7),facecolor=paper)
fig.subplots_adjust(top=.82,left=.074,right=.97,bottom=.105,wspace=.245,hspace=.46)
fig.text(.075,.947,'Ground along nine virtual sightlines',size=24,weight='bold')
fig.text(.075,.907,'Ground samples end at least 2 m before the aim point. Axes vary by panel.',size=13)
legend=[Line2D([0],[0],color=hues[j],marker=m,linestyle='None',markerfacecolor='none' if j==0 else hues[j],
             markeredgewidth=1.5,markersize=8,label=t) for j,(t,m) in enumerate([('2013–14   NOAA 4920','o'),('2017   NOAA 9306','+')])]
legend += [Line2D([0],[0],color=neutral,lw=1.3,linestyle='--',label='2017 building datum'),
           Patch(facecolor='#dde1dc',label='Excluded near wall'),Patch(facecolor='#ffdea0',label='Difference > 20 cm')]
fig.legend(handles=legend,frameon=False,loc='center left',bbox_to_anchor=(.067,.872),ncol=5,columnspacing=1.45)
for (key,label),ax in zip(site.items(),axes.flat,strict=True):
    row=comparison[key]
    ax.set_facecolor('white')
    ax.set_title(label,fontsize=13,loc='left',weight='bold',color=ink,pad=9)
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',linewidth=.6,color='#dce2e3')
    ax.axhline(row['base'],ls='--',color=neutral,lw=1.25,zorder=2)
    ax.set_xlim(-.9,grades[0][key]['reach'])
    for s in row['samples']:
        if not s['before'] or abs(s['center'] or 0)>.2:
            ax.axvspan(s['m']-1,s['m']+1,color='#dde1dc' if not s['before'] else '#ffdea0',lw=0)
    for j,survey in enumerate(grades):
        data=survey[key]
        obs=[(0,data['eye'])]+[(s['m'],s['center']) for s,c in zip(data['stations'],row['samples'],strict=True) if c['before']]
        pts=[(m,g['median']) for m,g in obs if g['ok']]
        ax.scatter(*zip(*pts),marker='o' if not j else '+',facecolors='none' if not j else hues[j],
                   **({'edgecolors':hues[j]} if not j else {}),linewidths=1.4,s=40 if not j else 52,zorder=4+j)
    ax.set_xticks(np.arange(0,grades[0][key]['reach'],10 if grades[0][key]['reach']>30 else 5))
    ax.tick_params(length=3,labelsize=10)
    ax.margins(y=.14)
fig.text(.026,.475,'Ground elevation · NAVD88 metres',rotation=90,va='center',fontsize=12)
fig.text(.525,.052,'Horizontal metres along the aim direction · observer at 0',ha='center',fontsize=12)
fig.text(.075,.014,'ChronoNYC 4D   /   R1R     •     Private diagnostic     •     Present-day geometry     •     No historical grade or access determination',size=9,color=neutral)
fig.savefig(Path(sys.argv[1]),dpi=115,metadata={'Software':'ChronoNYC 4D'})
