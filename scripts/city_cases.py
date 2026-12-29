"""Tie each open visual review to its case and year without altering the model."""
import re
from pathlib import Path

REVIEWS=Path(__file__).resolve().parents[1]/'docs/program'
TOPICS={
    'PILOT_MN_QN':('union_square','astoria_33_31'),
    'PILOT_BX_BK':('charlotte_st','eastern_pkwy'),
    'ISLAND_REVIEW':('SI9591-1','SI9591-2','BX0291-1','BX0291-2')
}
TITLES=('Union Square','Astoria','Charlotte Street','Eastern Parkway',
        'Hoffman Island','Swinburne Island','North Brother Island','South Brother Island')
YEARS=('1924','1951','1996','2001','2006','2008','2024')


def reviews():
    result={}
    keys=dict(zip(TITLES,[x for group in TOPICS.values() for x in group],strict=True))
    for doc,places in TOPICS.items():
        area=None
        for line in (REVIEWS/('CITY_'+doc+'.md')).read_text().splitlines():
            if line.startswith('## '):
                area=next((v for k,v in keys.items() if line[3:].startswith(k)),None)
            if area and re.match(r'^\| [12][0-9]{3}',line):
                fields=[v.strip() for v in line.strip('|').split('|')]
                year=fields[0][:4]
                slot=result.setdefault(area,{})
                if area not in places or year not in YEARS or year in slot or len(fields[-1])<30:
                    raise ValueError('Ambiguous case '+area+' '+year)
                slot[year]=fields[-1]
    if set(result)!=set(keys.values()) or any(list(table)!=list(YEARS) for table in result.values()):
        raise ValueError('Incomplete seven-date comparison set')
    return result
