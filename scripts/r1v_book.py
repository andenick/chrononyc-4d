"""Build a standalone four-area transit study with authenticated 1924 frame pairs."""
from r1u_book import collect, Path, ROOT, ArgumentParser, b64encode, Image, BytesIO, json, digest
from PIL import ImageChops

TRIAL=ROOT/'research/r1/twentysecond/trial'


def diagnostic(probe, row):
    frames={}
    result={}
    for field,name in (('off','base'),('on','rails')):
        path=probe/(row[field]+'.png')
        if digest(path)!=row[field]:
            raise ValueError('Frame changed')
        frames[name]=Image.open(path).convert('RGB')
        result[name]=path.read_bytes()
    delta=ImageChops.difference(frames['base'],frames['rails'])
    a,b,c=delta.split()
    mask=ImageChops.lighter(a,ImageChops.lighter(b,c)).point(lambda n:255 if n else 0)
    if mask.histogram()[255]!=row['changed'] or not row['changed'] or row['comparison'] or row['fail']:
        raise ValueError('Unexpected difference')
    tmp=BytesIO()
    mask.save(tmp,'PNG')
    result['diff']=tmp.getvalue()
    return {k:'data:image/png;base64,'+b64encode(v).decode('ascii') for k,v in result.items()}


def run(pack,maps,probe,out):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError('Private research only')
    book=collect(pack,maps,True)
    pairs=json.loads((TRIAL/'c.json').read_bytes())['areas']
    for tag,slug in [('bx','charlotte_st'),('bk','eastern_pkwy')]:
        book[slug]['diagnostic']=diagnostic(probe,pairs[tag]['cases']['1924'])
    def source(name):
        return (ROOT/'viewer'/name).read_text()
    body=source('surveys.html')
    for token,replacement in [
        ('Four neighborhoods in 1888–89','The transit record'),
        ('New York in <em>1888–89</em>','Where did the <em>trains run?</em>'),
        ('Choose a neighborhood and a later map or aerial. Drag the divider to compare the same stretch of ground.',
         'Read the route accounts alongside the maps. Drag the divider to compare 1888–89 with a later layer.'),
        ('<h2>Wider survey',source('transit.fragment.html')+'<h2>Wider survey'),
        ('function select(key){',source('transit.fragment.js')+'\nfunction select(key){'),
        (' compare(year);',' showTransit(slug);\n compare(year);'),
        ('/*LIGHT*/false','true'),
        ('/*DATA*/null',json.dumps(book,separators=(',',':')))]:
        if body.count(token)!=1:
            raise ValueError('Template mismatch '+token)
        body=body.replace(token,replacement)
    if len(body.encode())>10_000_000:
        raise ValueError('Review size')
    out.write_text(body)
    print(out.stat().st_size,digest(out))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('pack','maps','probe','out'):
        parser.add_argument(arg,type=Path)
    run(**vars(parser.parse_args()))
