"""Join per-window visual leads to the open citywide research questions."""
import argparse
from pathlib import Path
from collections import Counter
import csv
from city_frames import REG, read, digest, private_root, YEARS
from city_cases import reviews
from city_model import wire


def eligible(row,year):
    start,end,past=row[5:8]
    if not start or year<=start:
        return False
    if past:
        return bool(end and end>max(year,2002 if year==2001 else year))
    return not end


def interim():
    notes={}
    for f in sorted(REG.glob('interim-*.txt')):
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            code,note=line.split('|',1)
            if code in notes or len(note.strip())<30:
                raise ValueError('Recheck '+code)
            notes[code]=note.strip()
    wanted={r['code'] for r in read(REG/'local.json')}
    if set(notes)!=wanted or len(set(notes.values()))!=len(wanted):
        raise ValueError('Missing, duplicated or unexpected interim notes')
    return notes


def entries(stage):
    controls=reviews()
    supplement=interim()
    receipts=read(REG/'frame-sources.json')
    if digest((stage/'manifest.json').read_bytes())!=digest((REG/'frame-sources.json').read_bytes()):
        raise ValueError('Unpinned stage')
    payload=read(stage/'payload.json')
    for r in receipts['windows']:
        code=r['code']
        sample=payload[code]
        if digest(wire([sample[k] for k in ('roofs','frames','outline','note')]).encode())!=r['payload_sha256']:
            raise ValueError('Payload mismatch')
        for yr in YEARS:
            f=r['frames'][str(yr)]
            era={1924:7,1951:8,1996:9}.get(yr,10)
            cell=f"{r['nta']}/E{era:02}/" if r['nta'] and r['kind']=='sample' else ''
            subset=[p for p in sample['roofs'] if eligible(p,yr)]
            visible=sum(1 for p in subset if p[2] and p[1]!='3347227')
            case=controls.get(code,{}).get(str(yr),'')
            subset_review=bool(r['kind']=='sample' and yr in (1924,1951,1996,2024))
            if f['coverage']==0:
                problem='No pixels. Locate an independent exposure.'
            elif f['white']>=.999:
                problem='White blank. Locate an independent exposure.'
            elif f['coverage']<1 or f['white']>.04:
                problem='Mask gaps and bright regions before matching.'
            elif r['share'] is not None and r['share']<.5:
                problem='Confirm attribution with another window.'
            elif not visible:
                problem='No dated volumes. Check maps, surveys and retired-register coverage.'
            else:
                problem='Reserve an independent scene control and measure error.'
            yield dict(id=code+'/'+str(yr),place=r['name'],borough=r['borough'],kind=r['kind'],
                       aerial='2001–02' if yr==2001 else str(yr),
                       image_question=cell+'T12' if cell else '',building_question=cell+'T04' if cell else '',
                       opacity=f['coverage'],near_white=f['white'],inside_modern_nta=r['share'],
                       outlines=len(subset),volumes=visible,retired=sum(r[7] for r in subset),
                       review='three app captures' if case else 'four-date aerial reading' if subset_review else 'interim contact sheet',
                       result='open',followup=problem,reading=case or (sample['note'] if subset_review else supplement[code]))


def build(stage,out):
    private_root(out)
    data=list(entries(stage))
    if len(data)!=1890 or len({r['id'] for r in data})!=1890:
        raise ValueError('Incomplete reader inventory')
    with out.open('w',encoding='utf-8-sig',newline='') as fh:
        writer=csv.DictWriter(fh,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
    print(len(data),Counter(r['review'] for r in data))
    print('No candidate volumes by date',Counter(r['aerial'] for r in data if not r['volumes']))
    print(digest(out.read_bytes()))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',type=Path)
    ap.add_argument('out',type=Path)
    args=ap.parse_args()
    build(args.stage,args.out)
