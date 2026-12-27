"""Offline integrity and consistency checks for the recorded comparisons."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table(name):
    with (HERE/(name+'.csv')).open() as f:
        rows = list(csv.DictReader(f))
    assert rows and all(row['accepted']=='False' for row in rows)
    return rows


def digest(name):
    return hashlib.sha256((HERE/name).read_bytes()).hexdigest()


def run():
    freeze = json.loads((HERE/'freeze.json').read_text())
    assert digest('freeze.json')=='478de7bcb89ed1921e6036730be85c9bf9a3dcb7bedf668007e69166d3638c53'
    assert not freeze['public'] and not freeze['accepted']
    assert all(digest(k)==v for k,v in freeze['files'].items())
    cov = table('coverage')
    zones = table('zones')
    scores = table('metrics')
    stress = table('stress')
    assert len(cov)==4 and len(zones)==34 and len(scores)==54 and len(stress)==10
    for c in cov:
        slug,layer = c['area'],c['layer']
        assert c['role']==('test' if layer=='4920' else 'train')
        parts = [p for p in zones if p['area']==slug and p['layer']==layer]
        assert sum(int(p['n']) for p in parts)==int(c['roof_n'])
        assert abs(sum(float(p['area_m2']) for p in parts)-float(c['area_m2']))<.001
        rows = {(r['band'],r['model']):r for r in scores if r['area']==slug and r['layer']==layer}
        assert sum(int(rows[k,'zones']['n']) for k in ('inset','edge'))==int(c['roof_n'])
        for metric in ('mae','p90_abs'):
            assert float(rows['inset','zones'][metric])<float(rows['inset','flat'][metric])
            assert float(rows['inset','zones_on_hit'][metric])<float(rows['inset','glb_hit'][metric])
        assert float(rows['edge','zones']['mae'])>float(rows['inset','zones']['mae'])
        if layer=='4920':
            perturbations = [r for r in stress if r['area']==slug]
            assert len(perturbations)==5
            assert perturbations[0]['mae']==rows['inset','zones']['mae']
            assert all(r['n']==rows['inset','zones']['n'] for r in perturbations)
    drum = table('drum')
    assert [int(r['n']) for r in drum]==[1679,1665,452,449]
    assert all(int(r['above_25'])==0 and float(r['h_max'])<16 for r in drum)
    print('Frozen inputs, survey comparisons, position sensitivity and drum contradiction verified.')


if __name__=='__main__':
    run()
