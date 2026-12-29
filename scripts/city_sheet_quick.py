"""Small private mobile viewer using five complete sites from the verified map reader."""
from pathlib import Path
import argparse
from city_block_sources import PILOTS
from city_frames import ROOT, digest, private_root
from city_model import wire
from city_sheet_index import verified

CODES = PILOTS+('SI0191',)
CSS = """
body.blocks header>div{gap:6px;flex-wrap:nowrap;padding-inline:12px}
body.blocks header .word{margin-right:auto;font-size:clamp(15px,4.5vw,22px)}
body.blocks header #openSources,body.blocks header #survey{padding:5px 9px;min-width:0;font-size:14px}
body.blocks header #openSources{background:#fff6df;color:#133a32}
body.blocks #blockSources{max-width:min(94vw,610px)}
@media(max-width:355px){body.blocks header button{font-size:12px!important;padding:4px 6px!important}}
"""
START = """if(!location.hash)history.replaceState(null,'','#union_square/1951/orbit/dated');"""


def subset(source):
    data = verified(source, 'sheets-pocket.json')
    cards = data.pop('atlas')['cards']
    block = data['block']
    block['archive'] = []
    block['census'] = {r['code']:{k:r[k] for k in ('title','reading','limit','src','credit','url')}
                       for r in cards if r['group']=='county' and r['code'] in CODES}
    if set(block['census'])!=set(CODES) or not block['compact'] or block['draft']:
        raise ValueError('Check the five 1950 sources')
    places = {p['code']:p for p in data['index']}
    data['index'] = [places[k] for k in CODES]
    data['phase']['order'] = list(CODES)
    data['anomalies'] = [a for a in data['anomalies'] if a['code'] in CODES]
    for obj, keys in [(data,['reviews']), (data['phase'],['cases']),
                      (data['early'],['cases']), (block,['notes','focus','points'])]:
        for key in keys:
            obj[key] = {k:v for k,v in obj[key].items() if k in CODES}
    return data


def quick(source,engine,target):
    data = subset(source)
    shell = (ROOT/'viewer/city-compare.html').read_text().replace('Building studies','Five boroughs')
    shell = shell.replace('</style>',CSS+'</style>')
    shell = shell.replace('/*MODEL*/',wire(data).replace('<',r'\u003c'))
    raw = shell.replace('/*BUNDLE*/',START+engine.read_text().replace('</script',r'<\/script')).encode()
    if len(raw)>6_000_000:
        raise ValueError('Check quick reader size')
    target = private_root(target)
    target.write_bytes(raw)
    target.with_suffix('.json').write_text(wire(dict(html=digest(raw),sites=CODES,source=digest(source.read_bytes()))))
    print(len(raw),digest(raw))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ('source','engine','target'):
        cli.add_argument(k,type=Path)
    quick(**vars(cli.parse_args()))
