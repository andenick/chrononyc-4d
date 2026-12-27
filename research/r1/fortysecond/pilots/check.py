"""Verify private R1AP JPEG leaves, exact links, decisions and R1AO controls offline."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--pages', type=Path, default=Path('/dev/shm/ap-pilots'))
parser.add_argument('--qa', type=Path, default=Path('/dev/shm/chrononyc-r1ap/Evidence/QA'))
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
    'hgh': ('historicalstatis00houguoft','Hough, University of the State of New York, Albany 1885'),
    'bol': ('historyofseveral02bo', 'Bolton, History of the County of Westchester II, 1881'),
    'str': ('historyoftownoff00stro','Strong, History of the Town of Flatbush, New York 1842'),
    'vnd': ('socialhistoryoff00vand','Vanderbilt, Social History of Flatbush, New York 1899'),
    'cros': ('outlineofgeology00cros','Crosby, Outline of the Geology of Long Island, Technology Quarterly, June 1900'),
    'gl': ('ongeologyoflongi00merr','Merrill, Geology of Long Island, New York Academy of Sciences, 1886'),
}
loc = {
    'scha_n1029': 'p799 right, 1797 opening order and Coles or Boston road crossing sequence',
    'scha_n1030': 'p800 left, 1798 relief and 1808 maintenance requirement above toll list',
    'scha_n1045': 'p815 left, retrospective identification of 1727 route, and right near top on Lydig crossing',
    'scha_n1047': 'p817 left, De Lancey estate boundary qualification, mill and upstream holdings',
    'scha_n1100': 'p838 right, chapel formerly a Fordham district school on another site',
    'bol_442': 'p442 second paragraph above Revolutionary War, tentative academy attribution and trustees',
    'hgh_672': 'p672 North Salem Academy entry below North Hebron Institute',
    'str_99': 'p99 second half, August 1793 Flatbush meeting and building committee',
    'str_100': 'p100 upper paragraph, December dates and sources of foundation, wall and opening materials',
    'gl_n9': 'p344 second paragraph, uncertain estimate versus reported boring nearly five miles away',
    'cros_104': 'p104 bottom, Description of the Terminal Moraine including closed basins',
    'cros_105': 'p105 first lines, reported maximum Brooklyn thickness',
    'vnd_36': 'p36 middle, excavated pond and railway filling. Later paragraph attributes an unverified story to Indigenous people in Christian terms.',
    'vnd_181': 'p181 Vanderveer mill newspaper extract, reported 1804 completion and 1879 fire',
    'vnd_182': 'p182 first lines, sails and September 1821 gale. Further down contains historical racial terminology.',
    'vnd_281': 'p281 paragraphs on the tree bearing fruit in 1878 and the 1821 gale',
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
with (here.parents[1]/'fortyfirst/priorities.csv').open() as f:
    prompts = {r['id'] for r in csv.DictReader(f) if r['route']=='evidence' and not r['new_note_scopes']}


def note(cell, obs, scope, reason, limit, check, keys):
    assert cell in prompts and cell not in {n[0] for n in notes}
    notes.append([cell, obs, 'R1AP_PILOTS.md', limit, check, 'open'])
    scopes.append([cell, obs, scope, reason])
    for k in keys.split():
        r = pages[k]
        links.append([cell, obs, r['origin'], r['locator'], r['sha256']])



note('BX/E02/T06','Scharf places an earlier route at a bridge south of the West Farms mill and discusses a wading place separately',
     'rejected','An inferred crossing and a building threshold are distinct.','No authenticated 1735 access description.',
     'Test the 1727 road book and probate inventory against a mill plan','scha_n1045')
note('BX/E03/T02','Scharf qualifies the east-bank estate description and separately describes an upstream holding on both banks',
     'rejected','Neither phrase locates a midstream boundary.','The account mixes eras and is no 1784–1810 traverse.',
     'Seek dated grant calls across the channel','scha_n1047')
note('BX/E03/T04','Hough identifies the conversion of an unfinished residence into an academy in North Salem rather than West Farms',
     'rejected','The 1786 purchase and 1790 charter belong to another place.','Bolton only tentatively reports an academy in West Farms in 1803.',
     'Seek the West Farms trustee minutes and premises return','hgh_672 bol_442')
note('BX/E03/T06','The school building reused in a wooden chapel in the West Farms chapter had served Fordham and was moved',
     'rejected','The chapel passage gives no academy link.','Neither the reused structure nor the 1803 trustees establish access.',
     'Find a dated room lease or plan naming the institution','scha_n1100 bol_442')
note('BX/E03/T07','The account of Coles Road distinguishes the 1797 opening order from a route through West Farms with separate Mill Brook and Bronx crossings',
     'district','The itinerary distinguishes crossings along one route.','It uses later street names and cannot date completion at the Boston Road curve.',
     'Check the segment returns and original 1797 act','scha_n1029')
note('BX/E03/T09','Scharf reports changes to road repair duties in 1798 and an 1808 Harlem Bridge Company maintenance requirement',
     'unresolved','The obligation covers the route to East Chester.','No paid drainage item follows from that obligation.',
     'Check completed highway accounts by crossing','scha_n1029 scha_n1030')
note('BK/E01/T02','Merrill calls the 150 to 200 foot estimate for Brooklyn hill till uncertain while Crosby repeats that range as a maximum',
     'district','Both sources discuss the regional deposit.','The reported boring is distant and the older terrain remains undated at the plaza.',
     'Compare local dated core logs against mapped fill','gl_n9 cros_104 cros_105')
note('BK/E03/T02','Vanderbilt describes a Flatbush pond left by digging clay and later affected by railway fill',
     'rejected','An excavated pond cannot identify a natural depression from its name.','No onset date or tie to a 1784–1810 plan.',
     'Compare dated clay pit accounts and pre-railroad surveys','vnd_36 cros_104')
note('BK/E03/T04','A later newspaper account reproduced by Vanderbilt dates a Flatbush windmill to 1804 and places it in sight of a road',
     'district','The account identifies a particular mill.','The 1879 report does not locate the mill on the hill road.',
     'Seek 1804 assessments and an independent windmill plan','vnd_181')
note('BK/E03/T05','Strong distinguishes reused foundation stones from three upper courses of brownstone and brick around openings in the 1793–1796 Flatbush church',
     'district','The dates and materials apply to a named project.','Stone from Brooklyn woods cannot identify another building.',
     'Test the construction account against dated fabric surveys','str_99 str_100')
note('BK/E03/T06','The Flatbush public worship project includes a description of masonry around doors and windows',
     'unresolved','The references concern the same project.','They do not identify a public threshold or an approach from the hill.',
     'Seek a contemporary plan and access rule','str_99 str_100')
note('BK/E03/T09','The reported difficulty draining a clay pond and its filling for a railway do not establish early road drainage',
     'rejected','The described intervention concerns a different use.','No 1784–1810 culvert or paid road item.',
     'Check culvert receipts against the hill road route','vnd_36')
note('BK/E03/T10','Vanderbilt reports fruit in 1878 on a tree attributed to a Flatbush orchard mature in 1776',
     'unresolved','The account brackets the period without a management record.','No intervening inventory or approach location.',
     'Compare agricultural accounts from 1784–1810','vnd_281')
note('BK/E03/T12','The September gale reported for mill sails and recalled in orchard accounts is dated 1821',
     'rejected','Both descriptions fall outside the target interval.','Neither shows a road closure by 1810.',
     'Check independent dated highway returns and weather diaries','vnd_181 vnd_182 vnd_281')
csvout('review','id observation report limit next_check status',notes)
csvout('trace','id observation url locator sha256',links)
csvout('scope','id observation scope reason',scopes)
frames = {}
for slug in ['charlotte_st','eastern_pkwy']:
    for dates in ['1924-1924','1924-2026','2024-2026']:
        name = f'areas/{slug}-{dates}.jpg'
        frames[name] = pin(args.qa/name)
assert len(set(frames.values())) == 6
assert set(pages)=={key for key,r in pages.items() if any(t[-1]==r["sha256"] for t in links)}
result = dict(design=pin(here/'design.json'),pages=pages,frames=frames,public=False)
emit('receipts.json',(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
print(len(notes),len(links),len(pages),total,len(frames))
