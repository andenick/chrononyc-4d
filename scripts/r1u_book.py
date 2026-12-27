"""Build the private viewer comparison against the 1888–89 survey."""
from base64 import b64encode
from io import BytesIO
from r1u_sheets import HERE, PINS, ROOT, Path, Image, digest, check, json, ArgumentParser

PRINTS = {
    'astoria_33_31':('astoria.jpg','77a580caef29c9cc89588e0ed0874e24b181d0ed8f88755e08506fa193ee64aa'),
    'charlotte_st':('crotona.jpg','3c2a54bb0619d91d1b1e58586c8884e7ccf66fa48a7c89eb6d5d70873dfc1971'),
    'union_square':('manhattan.jpg','6b070b7e8d8368a5e2d186ca601e46884c4ab89873b2efe3162ce8a5416855b8'),
}
YEARS = ('1924','1947','1951','1996','2024')


def media(path, pin, light):
    check(path, pin)
    if light:
        with Image.open(path) as im:
            im.thumbnail((900,900),Image.Resampling.LANCZOS)
            b = BytesIO()
            im.convert('RGB').save(b,format='WEBP',quality=86,method=5)
            raw = b.getvalue()
            mime = 'webp'
    else:
        raw = path.read_bytes()
        mime = 'jpeg' if path.suffix == '.jpg' else path.suffix[1:]
    return 'data:image/'+mime+';base64,'+b64encode(raw).decode('ascii')


def collect(pack, maps, light):
    check(maps/'maps.json', digest(HERE/'b.json'))
    records = json.loads((maps/'maps.json').read_bytes())
    if set(records) != set(PINS['scenes']):
        raise ValueError('Area set changed')
    book = {}
    for slug,pin in PINS['scenes'].items():
        path = pack/'review'/slug/'scene.json'
        check(path,pin)
        a = json.loads(path.read_bytes())
        m = records[slug]
        if m['registered'] or a['registration_accepted'] or a['public'] or set(a['images'])!=set(YEARS):
            raise ValueError('Invalid scope')
        if any(m['early'][k] != a[k] for k in ('crs','extent')):
            raise ValueError('The comparison grid changed')
        x,y,u,v = a['box']
        data = {'ratio':(u-x)/(v-y),'width':round(u-x),'height':round(v-y),
                'masks':{k:len(r['affected']) for k,r in a['masks'].items()},
                'north':m['file']=='472515.pdf'}
        for key,filename in [('early','early.png'),('context','wide.png')]:
            data[key] = media(maps/slug/filename,m[key]['sha256'],light)
        for year in YEARS:
            spec = a['images'][year]
            data[year] = media(pack/spec['path'],spec['sha256'],light)
        if slug in PRINTS:
            filename,stamp = PRINTS[slug]
            data['print'] = media(maps/filename,stamp,light)
        book[slug] = data
    return book


def run(pack, maps, out, light):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError('Keep comparisons out of source control')
    template = (ROOT/'viewer/surveys.html').read_text()
    body = template.replace('/*DATA*/null',json.dumps(collect(pack,maps,light),separators=(',',':')))
    page = body.replace('/*LIGHT*/false','true' if light else 'false')
    if len(page.encode()) >= 64000000:
        raise ValueError('Book too large')
    out.write_text(page)
    print(out.stat().st_size,digest(out))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('pack','maps','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--light',action='store_true')
    args = parser.parse_args()
    run(args.pack,args.maps,args.out,args.light)
