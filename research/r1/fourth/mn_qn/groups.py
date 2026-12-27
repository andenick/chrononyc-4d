"""Stratify quantitative tests by road, screen quadrant and clip. Draw numeric residual arrows."""
from pathlib import Path
import csv
import json
import math
import statistics

root = Path(__file__).resolve().parent
summary = json.loads((root/'results.json').read_text())
with (root/'residuals.csv').open() as handle:
    points = list(csv.DictReader(handle))
rows = []
chart = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="640" viewBox="0 0 1040 640">',
         '<title>USGS minus NYC statutory axes, with displacements exaggerated twice</title>',
         '<rect width="100%" height="100%" fill="#f7f5ee"/>',
         '<g font-family="sans-serif" font-size="14" fill="#1c3241">',
         '<text x="24" y="32" font-size="22">USGS street symbol minus mapped city axis • north up</text>',
         '<text x="24" y="58">Tail at DCM crossing. Arrows ×2. Blue = NY grids. Rust = GDAL default. Inner frame = app extent.</text>']
for area,slug,panel in [('MN','union_square',0),('QN','astoria_33_31',1)]:
    bounds=json.loads((root/'replay.json').read_text())[area]['extent']
    left,bottom,right,top=bounds
    cx,cy=(left+right)/2,(top+bottom)/2
    data = [p for p in points if p['area']==area]
    def px(e):return (e-cx)*.46+260+panel*520
    def py(n):return (cy-n)*.46+345
    chart.extend([f'<text x="{25+panel*520}" y="96" font-size="18">{area} · {len(data)} checks</text>',
                  f'<rect x="{px(left):.1f}" y="{py(top):.1f}" width="{(right-left)*.46:.1f}" height="{(top-bottom)*.46:.1f}" fill="#ebece7" stroke="#9ca9a6"/>'])
    subsets = {'all':[], 'in':[], 'collar':[], 'NE':[], 'SE':[], 'NW':[], 'SW':[]}
    for r in data:
        e,n = float(r['axis_e']),float(r['axis_n'])
        subsets['all'].append(r)
        subsets['in' if left <= e <= right and bottom <= n <= top else 'collar'].append(r)
        subsets[('N' if n >= cy else 'S')+('E' if e >= cx else 'W')].append(r)
        subsets.setdefault(r['road1'],[]).append(r)
        x,y=px(e),py(n)
        chart.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#142033"/><text x="{x-10:.1f}" y="{y-5:.1f}" font-size="10">{r["id"][3:]}</text>')
        for mode,color in [('app','#ba502c'),('ny','#005f88')]:
            ox=(float(r[mode+'_e'])-e)*.92
            oy=(n-float(r[mode+'_n']))*.92
            a=math.degrees(math.atan2(oy,ox))
            h=math.hypot(ox,oy)
            chart.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})"><path d="M0 0 H{h:.1f} m-4 -2 l4 2 -4 2" stroke="{color}" fill="none" stroke-width="1.6"/></g>')
    for label,subset in subsets.items():
        for mode in ['app','ny']:
            row = dict(area=area,group=label,mode=mode,n=len(subset),area_total=len(data))
            if subset:
                diffs=[tuple(float(r[mode+'_'+d])-float(r['axis_'+d]) for d in 'en') for r in subset]
                dist=sorted(math.hypot(*p) for p in diffs)
                values=[statistics.mean(a) for a in zip(*diffs)] + [
                    math.sqrt(statistics.mean(d*d for d in dist)),statistics.median(dist),
                    dist[math.ceil(len(dist)*.95)-1],max(dist)]
                row.update({k:round(v,3) for k,v in zip(['mean_e','mean_n','rmse','median','p95','max'],values)})
            rows.append(row)
chart += ['<path d="M25 600 h46" stroke="#193043" stroke-width="4"/><text x="80" y="605">100 m position / 50 m displacement</text>','</g></svg>']
(root/'arrows.svg').write_text('\n'.join(chart)+'\n')
with (root/'groups.csv').open('w') as handle:
    writer=csv.DictWriter(handle,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
