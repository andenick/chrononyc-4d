"""Cross-reference explicit R1T and R1U evidence without promoting any program cell."""
import csv
from collections import defaultdict
from pathlib import Path
from argparse import ArgumentParser

from plan_reconstruction import AREAS, ERAS, TRACKS, ROOT

HERE=ROOT/'research/r1/twentyfirst'
FIELDS=['id','observation','report','limit','next_check','status']


def cells():
    return {f'{tag}/E{i:02}/T{j:02}':(area,era,subject)
            for tag,area in AREAS.items() for i,era in enumerate(ERAS,1)
            for j,subject in enumerate(TRACKS,1)}


def load(registry):
    grouped=defaultdict(list)
    valid=cells()
    for path in registry:
        with path.open(newline='') as f:
            reader=csv.DictReader(f)
            if reader.fieldnames != FIELDS:
                raise ValueError('Unexpected fields')
            for row in reader:
                if (row['status']!='open' or row['id'] not in valid or None in row
                    or not all(row.values()) or Path(row['report']).name != row['report']
                    or not (ROOT/'docs/program'/row['report']).is_file()):
                    raise ValueError('Unsupported or promoted observation')
                bucket=grouped[row['id']]
                if row in bucket:
                    raise ValueError('Duplicate')
                bucket.append(row)
    return grouped


def build(out,transit=False,shadows=False,inventory=False,withheld=False,transitions=False,frontage=False,gaps=False,roofs=False,dating=False,winter=False,surfaces=False,snow=False,light=False,orbit=False,scope=False,relief=False,early=False,readings=False,controls=False,periods=False,followups=False):
    registry=[HERE.parent/'twentieth/review.csv',HERE/'pilots/review.csv',
                HERE/'atlas/review.csv',HERE/'maps/review.csv']
    periods=periods or followups
    controls=controls or periods
    readings=readings or controls
    early=early or readings
    if early:
        relief=True
    if relief:
        scope=True
    if scope:
        orbit=True
    if orbit:
        light=True
    if light:
        snow=True
    if snow:
        surfaces=True
    if surfaces:
        winter=True
    if winter:
        dating=True
    if dating:
        roofs=True
    if roofs:
        gaps=True
    if gaps:
        frontage=True
    if frontage:
        transitions=True
    if transitions:
        withheld=True
    if withheld:
        inventory=True
    if inventory:
        shadows=True
    if transit or shadows:
        registry.extend(HERE.parent/'twentysecond'/area/'review.csv' for area in ('pilots','atlas'))
    if shadows:
        registry.extend(HERE.parent/'twentythird'/area/'review.csv' for area in ('areas','brooklyn'))
    if inventory:
        registry.extend(HERE.parent/'twentyfourth'/area/'review.csv' for area in ('pilots','atlas'))
    if withheld:
        registry.extend(HERE.parent/'twentyfifth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if transitions:
        registry.extend(HERE.parent/'twentysixth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if frontage:
        registry.extend(HERE.parent/'twentyseventh'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if gaps:
        registry.extend(HERE.parent/'twentyeighth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if roofs:
        registry.extend(HERE.parent/'twentyninth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if dating:
        registry.extend(HERE.parent/'thirtieth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if winter:
        registry.extend(HERE.parent/'thirtyfirst'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if surfaces:
        registry.extend(HERE.parent/'thirtysecond'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if snow:
        registry.extend(HERE.parent/'thirtythird'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if light:
        registry.extend(HERE.parent/'thirtyfourth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if orbit:
        registry.extend(HERE.parent/'thirtyfifth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if scope:
        registry.extend(HERE.parent/'thirtysixth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if relief:
        registry.extend(HERE.parent/'thirtyseventh'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if early:
        registry.extend(HERE.parent/'thirtyeighth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if readings:
        registry.extend(HERE.parent/'thirtyninth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if controls:
        registry.extend(HERE.parent/'fortieth'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if periods:
        registry.extend(HERE.parent/'fortyfirst'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    if followups:
        registry.extend(HERE.parent/'fortysecond'/area/'review.csv' for area in ('pilots','manhattan','queens'))
    group=load(registry)
    out.mkdir(exist_ok=True,parents=True)
    with (out/'matrix.csv').open('w',newline='') as f, (out/'observations.csv').open('w',newline='') as g:
        overview=csv.writer(f,lineterminator='\n')
        notes=csv.DictWriter(g,fieldnames=FIELDS,lineterminator='\n')
        windows=[(followups,'R1AP'),(periods,'R1AO'),(controls,'R1AN'),(readings,'R1AM'),(early,'R1AL'),(relief,'R1AK'),(scope,'R1AJ'),(orbit,'R1AI'),(light,'R1AH'),(snow,'R1AG'),(surfaces,'R1AF'),(winter,'R1AE'),(dating,'R1AD'),(roofs,'R1AC'),(gaps,'R1AB'),(frontage,'R1AA'),
                 (transitions,'R1Z'),(withheld,'R1Y'),(inventory,'R1X')]
        latest=next((label for enabled,label in windows if enabled),None)
        prefix=(f'R1T_through_{latest}' if latest else 'R1T_R1U_R1V_R1W' if shadows else
                'R1T_R1U_R1V' if transit else 'R1T_R1U')
        overview.writerow(['id','area','period','question',prefix+'_observations','reports','status'])
        notes.writeheader()
        for key,description in cells().items():
            rows=group.get(key,[])
            reports=' | '.join(sorted(set(r['report'] for r in rows)))
            overview.writerow([key,*description,len(rows),reports,'open'])
            notes.writerows(rows)
    print('Open cells',len(cells()),'cross-referenced',len(group),'observations',sum(map(len,group.values())))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    cli.add_argument('--transit',action='store_true',help='Include R1V transit sources')
    cli.add_argument('--shadows',action='store_true',help='Include R1V transit and R1W shadow challenges')
    cli.add_argument('--inventory',action='store_true',help='Include through R1X identity and date checks')
    cli.add_argument('--withheld',action='store_true',help='Include through R1Y disputed footprint checks')
    cli.add_argument('--transitions',action='store_true',help='Include through R1Z source challenges')
    cli.add_argument('--frontage',action='store_true',help='Include through R1AA archive and surface checks')
    cli.add_argument("--gaps",action="store_true",help="Include through R1AB address and location tests")
    cli.add_argument("--roofs",action="store_true",help="Include through R1AC roof and street comparisons")
    cli.add_argument("--dating",action="store_true",help="Include through R1AD date and survey challenges")
    cli.add_argument("--winter",action="store_true",help="Include through R1AE winter and archive controls")
    cli.add_argument("--surfaces",action="store_true",help="Include through R1AF surface and archive controls")
    cli.add_argument("--snow",action="store_true",help="Include through R1AG snow and archive controls")
    cli.add_argument("--light",action="store_true",help="Include through R1AH source and snow comparisons")
    cli.add_argument("--followups",action="store_true",help="Include R1AP independent follow-ups")
    cli.add_argument("--periods",action="store_true",help="Include R1AO early period checks")
    cli.add_argument("--controls",action="store_true",help="Include R1AN independent controls")
    cli.add_argument("--readings",action="store_true",help="Include R1AM printed page comparisons")
    cli.add_argument("--early",action="store_true",help="Include R1AL records")
    cli.add_argument("--relief",action="store_true",help="Include R1AK records")
    cli.add_argument("--scope",action="store_true",help="Include through R1AJ evidence review")
    cli.add_argument("--orbit",action="store_true",help="Include through R1AI coverage and orbit checks")
    build(**vars(cli.parse_args()))
