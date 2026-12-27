"""Verify private R1AO JPEG leaves, exact links, decisions and R1AN controls offline."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--pages', type=Path, default=Path('/dev/shm/ao-pilots'))
parser.add_argument('--qa', type=Path, default=Path('/dev/shm/chrononyc-r1ao/Evidence/QA'))
parser.add_argument('--write', action='store_true', help='Build from raw private retrieval receipts')
args = parser.parse_args()


def emit(name, data):
    path = here / name
    if args.write:
        path.write_bytes(data)
    assert path.read_bytes() == data, name


def csvout(name, header, rows):
    out = io.StringIO()
    csv.writer(out, lineterminator='\n').writerows([header.split(), *rows])
    emit(name+'.csv', out.getvalue().encode())


def pin(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


items = {
    'scha': ('historyofwestche00scha','Scharf, History of Westchester County I, Philadelphia 1886'),
    'hat': ('earlysettlersofw00hatf', 'Leggett and Hatfield, Early Settlers of West Farms, New York 1913'),
    'burr': ('memoirsofaaronbu01daviuoft', 'Davis, Memoirs of Aaron Burr I, 1837'),
    'bol': ('historyofseveral02bo', 'Bolton, History of the County of Westchester II, 1881'),
    'ond': ('revolutionaryinc00onde', 'Onderdonk, Revolutionary Incidents, Suffolk and Kings Counties, 1849'),
    'fld': ('battleoflongisla00fiel', 'Long Island Historical Society, Battle of Long Island, 1869'),
    'st1': ('historyofcityofb01stil', 'Stiles, History of the City of Brooklyn I, 1867'),
}
loc = {
    'scha_n497': 'p452 left column foot through right column top, bridges near the mill and three miles above, note 7',
    'st1_n435': 'p380 lower paragraph, attribution and date of the Brooklyn scrap-book',
    'hat_18': 'p18 bottom, 1711 second division and agreement for twelve lots. Earlier passages contain dehumanizing language about enslavement.',
    'hat_19': 'p19 above signatures, survey from chestnut to white wood, tract area and shortfall clause',
    'burr_158': 'p158 foot, Samuel Young to Commodore Valentine Morris, 25 January 1814',
    'burr_164': 'p164, rising ground, time within one mile, openings and upper story',
    'bol_442': 'p442, Military Blockhouse paragraph and attributed Young extract below it',
    'ond_128': 'p128 Kings County key, entries z and 4 through 5, mill versus Flatbush Pass',
    'ond_129': 'p129, supposed routes at top and Flatbush account at daybreak near foot',
    'fld_165': 'p165 Introductory Narrative, Valley Grove work and lower position, ridge and valley below',
    'fld_166': 'p166 Introductory Narrative, sight lines, logs and branches, oak and swamp',
    'st1_n436': 'p381 footnote, districts 3 and 4, Brooklyn and Bedford. Text above minimizes enslavement.',
    'st1_n446': 'p391, 1809 incorporation and paving above June 29 notice',
}
pages = {}
saved = {} if args.write else json.loads((here/'receipts.json').read_bytes())['pages']
for key, part in loc.items():
    stem, page = key.split('_')
    item, title = items[stem]
    stamp = json.loads((args.pages/(key+'.meta')).read_bytes()) if args.write else saved[key]
    origin = f'https://archive.org/download/{item}/page/{page}_w500.jpg'
    file = args.pages/(stamp['sha256']+'.jpg')
    if args.write and not file.exists():
        assert pin(args.pages/key) == stamp['sha256']
        file.write_bytes((args.pages/key).read_bytes())
    assert pin(file) == stamp['sha256'] and file.stat().st_size == stamp['bytes']
    assert stamp['status'] == 200
    with Image.open(file) as im:
        assert im.format == 'JPEG'
        dims = im.size
        im.verify()
    pages[key] = dict(stamp, origin=origin, locator=title+' '+part, size=dims,
                      rights='US public domain pre-1931 book, private inspection')
total = sum(p['bytes'] for p in pages.values())
assert total <= 2500000
notes, scopes, links = [], [], []
with (here.parents[1]/'fortieth/pilots/triage.csv').open() as f:
    prompts = {r['id'] for r in csv.DictReader(f) if r['action']=='evidence'}


def note(cell, obs, scope, reason, limit, check, keys):
    assert cell in prompts and cell not in {n[0] for n in notes}
    notes.append([cell, obs, 'R1AO_PILOTS.md', limit, check, 'open'])
    scopes.append([cell, obs, scope, reason])
    for k in keys.split():
        r = pages[k]
        links.append([cell, obs, r['origin'], r['locator'], r['sha256']])


note('BX/E02/T10','The 1711 West Farms division text runs from a riverside chestnut to a marked white wood',
     'district','Two distinct survey calls survive together.','Neither marking nor species shows planting.',
     'Check the original survey scheme and planting accounts','hat_18 hat_19')
note('BX/E03/T03','Using twelve uniform 100-acre parcels to match later West Farms deeds conflicts with the printed 1096-acre survey and its shortfall clause',
     'rejected','The earlier agreement allows supplementation from outside the survey.','No 1784–1810 chain established.',
     'Recover the annex and recorded shortfall allocations before linking later deeds','hat_18 hat_19')
note('BX/E02/T07','Scharf distinguishes a 1776 crossing near De Lancey’s mill from a second bridge three miles above it',
     'unresolved','The pair restricts alternatives but the later Young recollection gives no fixed tie.','The 1776 report cannot identify the 1779 crossing.',
     'Test a contemporary crossing plan against original correspondence','scha_n497 burr_158 burr_164 bol_442')
note('BX/E02/T05','The blockhouse recollection distinguishes an upper story and wall openings without specifying the exterior finish',
     'district','The stated openings are features of the reported work.','No measured height or cladding identified.',
     'Check a dated engineering return and section','burr_164 bol_442')
note('BX/E02/T12','Young recalls getting within a mile of the blockhouse by two in the morning',
     'rejected','A proximity report cannot set the lighting at the work.','No exact contact time or weather in this passage.',
     'Find a dated watch record with sky conditions','burr_164 bol_442')
note('BK/E02/T04','The 1776 key marks a Flatbush Pass redoubt while the ridge narrative distinguishes a lower abandoned work near the village',
     'district','The pass key and ridge narrative describe built works.','The narrative names Valley Grove pass. No map tie identifies the passes with each other or the later plaza.',
     'Test dated redoubt plans against separate road descriptions','ond_128 fld_165')
note('BK/E02/T05','The brick and stone house in the Kings County key is entry z while Flatbush Pass is entry 5',
     'rejected','The construction description belongs to another entry.','No transfer of building fabric across sites.',
     'Seek a dated building account specifically naming the approach','ond_128')
note('BK/E02/T10','The Flatbush narrative distinguishes felled trunks and branches along the front from an old oak across the lane',
     'district','The key specifies the pass while the narrative separates the woodland from the single oak.','No evidence of planting or measured canopy.',
     'Test the patent wording and an independent timber inventory','ond_128 fld_166')
note('BK/E02/T12','The August 27 account places action at Flatbush Pass at daybreak while the ridge narrative describes asymmetric forest screening',
     'unresolved','The two texts do not synchronize the reported sight lines with daybreak.','No timed atmospheric observation or sun vector.',
     'Find a dated daybreak observation at this pass','ond_129 fld_165 fld_166')
note('BK/E03/T03','Stiles distinguishes a Brooklyn district running toward Flatbush from a separate Bedford district in his seven-district account',
     'district','The footnote describes district relations and uses.','No deed traverse or precise hill boundary.',
     'Compare opposed 1784–1810 conveyances','st1_n435 st1_n436')
note('BK/E03/T07','The 1809 account names Main and Old Ferry streets for paving by the Brooklyn Jamaica and Flatbush Turnpike Company',
     'rejected','The company name cannot move the reported paving to the hill approach.','No completion evidence here for Flatbush.',
     'Find signed returns by road segment','st1_n446')
note('BK/E03/T11','Stiles reports June 29 proposals for a Brooklyn to Jamaica turnpike in 1809',
     'proposal','The notice seeks construction proposals.','It cannot supply a crew date or show which hill roads were worked.',
     'Check the Star notice and dated contractor payments','st1_n446')
csvout('review','id observation report limit next_check status',notes)
csvout('trace','id observation url locator sha256',links)
csvout('scope','id observation scope reason',scopes)
frames = {}
for slug in ['charlotte_st','eastern_pkwy']:
    for dates in ['1924-1924','1924-2026','2024-2026']:
        name = f'areas/{slug}-{dates}.jpg'
        frames[name] = pin(args.qa/name)
assert len(set(frames.values())) == 6
assert 12*100-1096 == 104
result = dict(design=pin(here/'design.json'),pages=pages,frames=frames,public=False)
emit('receipts.json',(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
print(len(notes),len(links),len(pages),total,len(frames))
