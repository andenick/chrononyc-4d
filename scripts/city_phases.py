"""Bind the original reader, the new aerials and scoped negative evidence."""
from pathlib import Path
from base64 import b64decode
import argparse
import gzip
import json
from city_frames import digest, REG, ROOT, private_root, read
from city_field import pinned_reader, check
from city_model import wire
from city_phase_sources import AREAS, DATES

FIELD = '1064223 1013162 1096057 1075625 1055298 1089419 1084419 1040313 1086596'.split()
SOUTH = '1063488 1011551 1019746 1106847'.split()
CAMPUS = '1256116 1256117 1249848'.split()
CHANGES = {
    'BK1061':{
        1996:(FIELD,[],'Nine modern footprints are withheld over the ball fields. The southern roofs may be predecessors.'),
        2001:(FIELD,[],'The playing fields remain exposed. The nine modern shapes cross them in the register.'),
        2006:([],SOUTH,'Construction markings and a pale pad remain visible. Four southern outlines are retained for orientation only.'),
    },
    'QN8081':{
        1951:(['1216851','925082'],[],'A terminal already exists. The apron lacks the later paired arms. Neither that full polygon nor the tall form in the loop can be established here.'),
        **{y:(['1216851'],[],'Open ground or works in the road loop do not support the full tower. Its reported 1933 date needs investigation.') for y in [1996,2001,2006]},
    },
    'QN8381':{
        **{y:(['929257'],[],'The later terminal wedge crosses open apron or earlier forms. Withhold the combined shape until its phases can be separated.') for y in [1996,2001]},
        2006:([],['929257'],'Work appears incomplete. The outline is a modern reference and the full roof height is withheld.'),
    }
}

REVISIONS = {
    'BK1061/1996':'Green field separates the tan diamonds. The earlier nine intrusions are visible under Before review.',
    'BK1061/2001':'The eastern diamond remains visible across a gap between modeled rows. No distinct roofs support filling it.',
    'BK1061/2006':'Four southern outlines cross patchy bare ground. In tilt the ground remains visible between the raised rows.',
    'QN8081/1951':'Apparent aircraft remain exposed where the later arms crossed the apron in Before review.',
    'QN8081/1996':'The road loop south of the curved terminal remains flat. Its contents do not establish a tower.',
    'QN8081/2001':'A gray roof segment stays flat between raised candidates. The small loop to the south is also exposed.',
    'QN8081/2006':'Aircraft flank the narrow northern arms. The southern loop still lacks a clear tower footprint.',
    'QN8081/2008':'A mottled patch sits inside the road loop. The displayed tower is provisional and its construction stage unclear.',
    'QN8381/1996':'A small aircraft silhouette remains visible between narrow branches where the later wedge crossed open paving.',
    'QN8381/2001':'Pale apron is visible east of the roof cluster. The full later arm appears only under Before review.',
    'QN8381/2006':'The reference outline spans irregular exposed ground east of the faceted roof. No broad cap covers it in tilt.',
    'QN0707/2001':'Rows of dark spots on the eastern surface remain visible across the projected deck. Its boundary is provisional.',
    'QN0707/2006':'The eastern parking rows survive in tilt. Their appearance cannot verify the shallow height in the register.',
    'QN0707/2008':'Parallel rows of cars show through in tilt beside a sharply shadowed white building. The edge is approximate.',
    'BX0491/2024':'The red track and green infield remain visible on the large raised shape. Its uniform edge still simplifies the ramp.'
}


def decisions(code,year):
    hide,flat,note=CHANGES.get(code,{}).get(year,([],[],''))
    if code=='MN0902' and 1930<year<2015:
        if year in (2012,2014):
            hide,flat=CAMPUS[2:],CAMPUS[:2]
            note='Two curved bands are visible. The wing outlines are modern references. Finished heights and a low connector remain unconfirmed.'
        else:
            hide=CAMPUS
            note='The dated view leaves the former oval clear of all three disputed modern records.'
    if code=='BX0491' and year==2010:
        note='The track is already visible. The register date filter still excludes the garage. The flat surface cannot establish its absence.'
    if code=='BX0491' and year>=2012:
        note='The oval sits over a probable garage deck. The aerial is projected onto its reported height for comparison. Surveyed elevation is unknown.'
    garage=code=='QN0707' and year in (2001,2006,2008,2010,2012,2014,2016)
    if garage:
        note='DOB filings describe roof parking and phased removal. The image is projected on the reported 1.52 m cap for comparison. Deck extent and height are uncertain.'
    if code=='QN0707' and year in (2018,2020):
        note='The old footprint may extend over areas already altered. Phased removal records do not establish this surface or its height.'
    return dict(hide=hide,flat=flat,note=note,deck=garage or (code=='BX0491' and year>=2012))


def comparisons(code,rows,year):
    end=2002 if year==2001 else year
    base=[r for r in rows if r[5] and r[5]<year and ((r[6] and r[6]>end) if r[7] else not r[6])]
    decision=decisions(code,year)
    skip=decision['hide']+decision['flat']
    if len(set(skip))!=len(skip) or any(sum(r[0]==k and bool(r[2]) for r in base)!=1 for k in skip):
        raise ValueError(f'Unmatched adjustment {code} {year}')
    count=sum(bool(r[2]) and r[1]!='3347227' for r in base)
    return dict(original_outlines=len(base),original_volumes=count,
                outlines=len(base)-len(decision['hide']),volumes=count-len(skip),**decision)


def readings(draft):
    result={}
    for key in ('pilots','islands','sites','controls'):
        path=REG/('phases-'+key+'.txt')
        if not path.exists() and draft:
            continue
        for line in path.read_text().splitlines():
            code,*notes=line.split('|')
            if code in result or code not in AREAS or len(set(notes))!=7 or any(not 25<=len(n)<=210 for n in notes):
                raise ValueError('Check phase notes '+code)
            result[code]=dict(zip(map(str,DATES),notes,strict=True))
    if not draft and set(result)!=set(AREAS):
        raise ValueError('Incomplete date readings')
    return result

def build(reader,root,bundle,output,draft=False):
    root=private_root(root)
    data=pinned_reader(reader,'scene-ui.json','html')
    sources=read(REG/'phase-sources.json')
    if (sources['public_export'] is not False or sources['approved'] is not False
            or sources['source_manifest']!=digest((REG/'frame-sources.json').read_bytes())):
        raise ValueError('Verify source policy and base')
    photos=read(root/'photos.json')
    notes=readings(draft)
    data['field']['draft']=draft
    expected={}
    for r in data['index']:
        code=r['code']
        if code not in AREAS:
            continue
        rows=json.loads(gzip.decompress(b64decode(r['vectors'],validate=True)))
        for y in DATES:
            label=str(y)
            key=f'{code}/{y}'
            img=photos[key]
            meta=sources['frames'][key]
            if ({k:v for k,v in img.items() if k!='src'}!=meta
                    or digest(img['src'].encode())!=meta['encoded_sha256']):
                raise ValueError('Check photo '+key)
            r['frames'][label]=img
            data['reviews'][code][label]=notes.get(code,{}).get(label,'Draft comparison awaiting a visual reading.')
            data['services'][label]=sources['layers'][label]['layer']
        for y in r['frames']:
            if f'{code}/{y}' in REVISIONS:
                data['reviews'][code][y]=REVISIONS[f'{code}/{y}']
        expected[code]={int(y):comparisons(code,rows,int(y)) for y in r['frames']}
    if len(expected)!=16 or sum(map(len,expected.values()))!=224:
        raise ValueError('Incomplete study')
    data['phase']=dict(layers=sources['layers'],cases=expected,order=AREAS)
    shell=(ROOT/'viewer/city-compare.html').read_text()
    html=shell.replace('/*MODEL*/',wire(data).replace('<',r'\u003c')).replace('/*BUNDLE*/',bundle.read_text().replace('</script',r'<\/script'))
    if len(html.encode())>=63_900_000:
        raise ValueError('Keep individual private readers small')
    private_root(output).write_text(html)
    (root/'counts.json').write_text(wire(expected))
    print(len(html.encode()),digest(html.encode()),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('reader','root','bundle','output'):
        cli.add_argument(name,type=Path)
    cli.add_argument('--draft',action='store_true')
    build(**vars(cli.parse_args()))
