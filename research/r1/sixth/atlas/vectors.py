"""Private schematic. Normal components only, no imagery or camera solution."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'stations.csv').open() as f:
    station={r['code']:r for r in csv.DictReader(f)}
with (root/'distances.csv').open() as f:
    rows=list(csv.DictReader(f))
items=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 1090" width="1020" height="1090">
<title>Apparent road midpoints against the mapped axes, private diagnostic</title>
<rect width="1020" height="1090" fill="#fbf8ee"/>
<text x="40" y="44" font-family="Georgia,serif" font-size="27" fill="#143949">Midblock sections · normal component only</text>
<g font-family="sans-serif" font-size="16" fill="#143949">
<text x="40" y="74">Vectors enlarged 5×. Orange is rough. Teal is clearer. Grey circles were excluded. Grid north is up.</text>
<text x="40" y="102">Labels match station suffixes. 100 m between grid ticks. Neither panel is an accepted registration.</text>''']
for i,area in enumerate(['MN','QN']):
    for j,yr in enumerate(['1924','1951']):
        items.append(f'<g transform="translate({262+490*i} {363+474*j})">')
        items.append(f'<text x="-207" y="-213" font-weight="bold">{area} · {yr}</text>')
        for k in range(-3,4):
            p=60*k
            color='#bcc8c8' if k else '#8b9b9c'
            items.append(f'<path d="M-204 {p}h408 M{p} -204v408" stroke="{color}"/>')
        for r in rows:
            if not r['code'].startswith(area) or r['year']!=yr:
                continue
            s=station[r['code']]
            x,y=.6*float(s['x']),-.6*float(s['y'])
            color={'read':'#007075','rough':'#bf4918'}.get(r['grade'],'#89929a')
            if r['mid_axis_m']:
                dx,dy=3*float(r['east_m']),-3*float(r['north_m'])
                items.append(f'<path d="M{x} {y}l{dx} {dy}" stroke="{color}" stroke-width="2.8"/>')
                items.append(f'<circle cx="{x+dx}" cy="{y+dy}" r="3.5" fill="{color}"/>')
            items.append(f'<circle cx="{x}" cy="{y}" r="3" stroke="{color}" fill="#fbf8ee"/>')
            items.append(f'<text x="{x-20}" y="{y+4}" fill="{color}" font-size="12">{r["code"][2:]}</text>')
        items.append('</g>')
items.append('</g></svg>')
(root/'vectors.svg').write_text('\n'.join(items)+'\n')
