"""Reconcile every borough guide, link, image, date, reading and QA row."""
import argparse
import csv
import json
from pathlib import Path
from io import StringIO
from collections import Counter

import pymupdf
from city_frames import digest, read, YEARS, BASE
from city_field import check, observations, MARKER
from city_cases import reviews

NYC='https://www.nyc.gov/home/terms-of-use.page'
CC='https://creativecommons.org/licenses/by/4.0/'


def norm(txt):
    return ' '.join(txt.split())


def verify(stage, folder, html, shots, campus):
    manifest=read(stage/'manifest.json')
    areas={w['code']:w for w in manifest['windows']}
    readings=observations(areas)
    proof=read(folder/'books.json')
    if (proof['capture_log']!=digest((shots/'results.json').read_bytes())
            or proof['manifest']!=digest((stage/'manifest.json').read_bytes())
            or proof['public_export'] is not False or proof['historical_approval'] is not False):
        raise ValueError('Unverified capture log')
    captures=read(shots/'results.json')['captures']
    patch=read(campus/'results.json')
    if (proof['campus_capture_log']!=digest((campus/'results.json').read_bytes())
            or not patch['passed'] or patch['errors'] or set(patch['captures'])!={'MN0902'}
            or proof['campus_html']!=patch['html'] or not patch['campus']):
        raise ValueError('Missing revised comparisons')
    captures.update(patch['captures'])
    raw=check((folder/'Scene-review.csv').read_bytes(),proof['ledger'])
    entries=list(csv.DictReader(StringIO(raw.decode('utf-8-sig'))))
    cells={r['id']:r for r in entries}
    if len(entries)!=1890 or len(cells)!=1890 or {r['result'] for r in entries}!={'open'}:
        raise ValueError('Incomplete ledger')
    if any(row['replay_fragment']!='#'+row['id']+'/orbit/dated' for row in entries):
        raise ValueError('Unexpected replay link')
    doc=check(html.read_bytes(),patch['html'])
    reader=json.loads(doc.decode().split(MARKER,1)[1].split('</script>',1)[0])
    if reader['field']['draft'] or reader['reviews']!={**readings,**reviews()}:
        raise ValueError('Wrong reader edition')
    links=0
    visited=set()
    count=Counter()
    for name,meta in proof['books'].items():
        raw=check((folder/name).read_bytes(),meta['sha256'])
        with pymupdf.open(stream=raw,filetype='pdf') as pdf:
            if len(pdf)!=meta['pages'] or len(pdf)!=len(pdf.get_toc()):
                raise ValueError(name)
            for page,bookmark in zip(pdf,pdf.get_toc(),strict=True):
                heading=page.get_text().splitlines()[0].split('/')[-1].strip()
                r=areas[heading]
                body=norm(page.get_text())
                if (r['name']!=bookmark[1] or bookmark[2]!=page.number+1 or
                        r['borough']!=name[:-4].replace('-',' ') or norm(r['name']) not in body):
                    raise ValueError('Wrong page '+heading)
                if any(x<0 or x2>page.rect.width or y<0 or y2>page.rect.height
                       for x,y,x2,y2,*_ in page.get_text('words')):
                    raise ValueError('Text bounds '+heading)
                refs=page.get_links()
                if (len(refs)!=23 or [m['uri'] for m in refs[-2:]]!=[NYC,CC] or
                        any(a['from'].intersects(b['from']) for i,a in enumerate(refs) for b in refs[i+1:])):
                    raise ValueError('Check links '+heading)
                links+=len(refs)
                tiles=page.get_image_info(xrefs=True)
                if len(tiles)!=7 or page.get_pixmap(matrix=pymupdf.Matrix(.25,.25)).is_unicolor:
                    raise ValueError('Empty guide '+heading)
                for j,y in enumerate(YEARS):
                    key=heading+'/'+str(y)
                    note=readings[heading][str(y)]
                    saved=cells[key]
                    if key in visited or norm(note) not in body or saved['reading']!=note:
                        raise ValueError('Page reading '+key)
                    visited.add(key)
                    camera=captures[heading][j]
                    if camera['year']!=y or camera['sha256']!=saved['strip_sha256']:
                        raise ValueError('Date or capture '+key)
                    for field in ('outlines','volumes'):
                        if camera[field]!=int(saved[field]):
                            raise ValueError('Miscount '+key)
                    label=f"{camera['outlines']} outlines / {camera['volumes']} volumes"
                    if label not in body:
                        raise ValueError('Missing counts '+key)
                    img=pdf.extract_image(tiles[j]['xref'])['image']
                    capture,difference,text_hash,photo_hash=proof['audit'][key]
                    if (capture!=camera['sha256'] or difference>9 or text_hash!=digest(note.encode())
                            or digest(img)!=photo_hash):
                        raise ValueError('Mismatched evidence '+key)
                    expected=BASE+manifest['services'][str(y)]+f"/MapServer/tile/16/{r['top']//256}/{r['left']//256}"
                    if expected not in manifest['aerial']:
                        raise ValueError('Verify source '+key)
                    panel=refs[3*j:3*j+3]
                    if [o['uri'] for o in panel]!=[expected,r['url'],r['retired_url']]:
                        raise ValueError('Link target '+key)
                    x,t,_,_=tiles[j]['bbox']
                    for k,m in enumerate(panel):
                        if tuple(m['from'])!=(x+164*k,t,x+164*(k+1),t+164):
                            raise ValueError('Link coordinates '+key)
                    count[r['borough']]+=1
        print(name,count[name[:-4].replace('-',' ')],flush=True)
    if len(visited)!=1834 or set(proof['audit'])!=visited or links!=6026:
        raise ValueError('Review coverage')
    return dict(html=digest(doc), books=proof['books'], ledger=proof['ledger'],
                campus_captures=proof['campus_capture_log'], baseline=proof['html'],
                captures=proof['capture_log'], source_manifest=proof['manifest'],
                visual_cases=dict(count), links=links, max_aerial_mae=max(row[1] for row in proof['audit'].values()),
                historical_approval=False, public_export=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('stage','folder','html','shots','report'):
        p.add_argument(name,type=Path)
    p.add_argument('--campus',type=Path,required=True)
    args=p.parse_args()
    result=verify(args.stage,args.folder,args.html,args.shots,args.campus)
    args.report.write_text(json.dumps(result,indent=2)+'\n')
