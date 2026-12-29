"""Four-date private reader with an optional start-year sensitivity test."""
import argparse
from base64 import b64decode
from collections import Counter
import gzip
import json
from pathlib import Path

from city_block_sources import DATES, SITES, PILOTS, catalog_urls, detail, url
from city_field import pinned_reader
from city_block_lines import bright_lines
from city_frames import REG, ROOT, addresses, digest, private_root, read
from city_model import wire
from city_phases import comparisons

# Points of interest expressed east and south from upper left as fractions.
FOCUS={
 'union_square':(.73,.76), 'astoria_33_31':(.46,.84),'charlotte_st':(.71,.76),'eastern_pkwy':(.62,.68),
 'BK1801':(.68,.41),'BK1602':(.39,.45),'QN1001':(.26,.54),'QN1101':(.19,.52),
 'SI9561':(.26,.39),'BK0261':(.36,.39),'BX0491':(.42,.58),'MN0902':(.48,.43),
}
OVERRIDE={'astoria_33_31':1921, 'BK1201':1920, 'SI0202':1925, 'MN0902':1930}


def dated(rows,t,choice):
    return [r for r in rows if r[5] and r[5]<t and ((r[6] and r[6]>t) if r[7] else not r[6])
            and r[0] not in choice['hide']]


def audit(rows,t,choice):
    active=dated(rows,t,choice)
    def count(rr):
        return Counter(str(r[5]) for r in rr)
    heights=[r for r in active if r[2] and r[1]!='3347227' and r[0] not in choice['flat']]
    if (len(active),len(heights))!=(choice['outlines'],choice['volumes']):
        raise ValueError('Baseline changed')
    return dict(years=dict(sorted(count(active).items())),raised=dict(sorted(count(heights).items())),
                outlines=len(active),volumes=len(heights))


def select_year(code,by_date):
    if code in OVERRIDE:
        return OVERRIDE[code]
    for row in by_date.values():
        if row['years']:
            return int(max(row['years'],key=row['years'].get))
    return 1920


def notes(draft):
    if draft:
        return {k:{str(y):'Initial view for inspection.' for y in DATES} for k in SITES}
    result={}
    lanes=('bronx','brooklyn','queens','west')
    for line in (line for lane in lanes for line in (REG/f'blocks-{lane}.txt').read_text().splitlines()):
        k,*values=line.split('|')
        if k in result or any(not 30<=len(v)<=245 or v!=v.strip() for v in values):
            raise ValueError('Invalid image observation '+k)
        result[k]=dict(zip(map(str,DATES),values,strict=True))
    if set(result)!=set(SITES) or len({v for r in result.values() for v in r.values()})!=len(SITES)*len(DATES):
        raise ValueError('Expected a separate reading per frame')
    return result


def verify_citations(source):
    """Bind every ordered tile list, including gaps, to its original survey window."""
    windows={r['code']:r for r in read(REG/'frame-sources.json')['windows']}
    used=set()
    if set(source['catalog'])!=set(map(str,DATES)):
        raise ValueError('Unexpected citation catalog')
    for year in DATES:
        layer=source['catalog'][str(year)]
        if (layer.get('url'),layer.get('item'))!=catalog_urls(year):
            raise ValueError('Wrong service citation '+str(year))
        for code in SITES:
            key=f'{code}/{year}'
            frame=source['frames'][key]
            grid=detail(windows[code],year)
            tiles=[url(year,grid['z'],x,y) for x,y in addresses(grid)]
            if any(frame.get(k)!=v for k,v in grid.items()) or frame.get('tiles')!=tiles:
                raise ValueError('Wrong frame citation '+key)
            used.update(tiles)
    if used!=set(source['tiles']):
        raise ValueError('Incomplete tile citation inventory')


def load_frames(root):
    source=read(REG/'block-sources.json')
    media=read(private_root(root)/'blocks.json')
    if (source['parent']!=read(REG/'early-views.json')['html'] or source['public_export'] is not False
            or source['historical_approval'] is not False or set(source['frames'])!={f'{k}/{y}' for k in SITES for y in DATES}
            or set(media)!={k for k,v in source['frames'].items() if v['webp']}):
        raise ValueError('Wrong source edition')
    verify_citations(source)
    for key,src in media.items():
        if digest(src.encode())!=source['frames'][key]['webp']:
            raise ValueError('Unexpected thumbnail '+key)
    return source,media


def assemble(reader,root,draft,compact):
    data=pinned_reader(reader,'early-views.json','html')
    readings=notes(draft)
    source,media=load_frames(root)
    idx={a['code']:a for a in data['index']}
    codes=list(SITES)+([] if compact else sorted(set(idx)-set(SITES)))
    data['index']=[idx[k] for k in codes]
    data['services']={str(y):data['services'][str(y)] for y in DATES}
    data['phase']=dict(order=list(SITES),cases={},layers={})
    if compact:
        data['field']=None
        data['islands']=[]
        data['early']['cases']={k:data['early']['cases'][k] for k in codes}
    else:
        data['field']['draft']=draft
    data['anomalies']=[v for v in data['anomalies'] if int(v['year']) in DATES and v['code'] not in SITES and v['code'] in codes]
    block=data['block']=dict(draft=draft,compact=compact,points=FOCUS,focus={},notes=readings,catalog=source['catalog'])
    from city_block_archive import sources
    block['archive']=sources(root)
    parent_tiles=read(REG/'frame-sources.json')['aerial']
    evidence={}
    for r in data['index']:
        code=r['code']
        r['frames']={str(y):r['frames'][str(y)] for y in DATES}
        rows=json.loads(gzip.decompress(b64decode(r['vectors'],validate=True)))
        decisions=data['phase']['cases'][code]={}
        checks=evidence[code]={}
        for year in DATES:
            y=str(year)
            decision=decisions[y]=comparisons(code,rows,year)
            checks[y]=audit(rows,year,decision)
            if code not in SITES:
                f=r['frames'][y]
                if not f['coverage']:
                    # Some island mosaics have a mix of transparent and unavailable tiles.
                    tiles=[parent_tiles[url(year,r['z'],x,j)] for x,j in addresses(r)]
                    if any(t.get('status')=='unavailable' for t in tiles):
                        f['missing_http']=True
                    elif not all(t.get('quality')=='transparent' for t in tiles):
                        raise ValueError('Unclassified imagery gap '+code+'/'+y)
                else:
                    columns,lines=bright_lines(f)
                    if columns or lines:
                        alert=next((v for v in data['anomalies'] if v['code']==code and int(v['year'])==year),None)
                        if alert is None:
                            alert=dict(code=code,year=year,white=f['white'],coverage=f['coverage'])
                            data['anomalies'].append(alert)
                        if columns:
                            alert['white_columns']=True
                        if lines:
                            alert['white_rows']=True
                continue
            key=code+'/'+y
            m=source['frames'][key]
            f=r['frames'][y]={k:m[k] for k in ('coverage','white','z','size','tiles')}
            if m['webp']:
                f['src']=media[key]
            if not m['raw']:
                f['missing_http']=True
            if m['white_rows'] or m['white_columns'] or f['coverage']<1 or f['white']>.08:
                data['anomalies'].append(dict(code=code,year=year,**{v:m[v] for v in ('white','coverage','white_rows','white_columns')}))
        block['focus'][code]=select_year(code,checks)
    data['reviews']={k:{str(y):data['reviews'][k][str(y)] for y in DATES} for k in codes}
    return data,evidence


def build(reader,root,engine,out,draft=False,compact=False):
    data,checks=assemble(reader,root,draft,compact)
    shell=(ROOT/'viewer/city-compare.html').read_text().replace('Building studies','Block history')
    shell=shell.replace('/*MODEL*/',wire(data).replace('<',r'\u003c'))
    raw=shell.replace('/*BUNDLE*/',engine.read_text().replace('</script',r'<\/script')).encode()
    if len(raw)>=64_000_000:
        raise ValueError('Check file budget '+str(len(raw)))
    private_root(out).write_bytes(raw)
    out.with_suffix('.json').write_text(wire(dict(html=digest(raw),draft=draft,compact=compact,checks=checks)))
    print(len(checks),len(raw),digest(raw))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('reader','root','engine','out'):
        p.add_argument(key,type=Path)
    p.add_argument('--draft',action='store_true')
    p.add_argument('--compact',action='store_true')
    build(**vars(p.parse_args()))
