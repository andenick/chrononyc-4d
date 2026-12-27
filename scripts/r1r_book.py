"""Render the private no-WebGL comparison from verified browser captures."""
from r1q_book import verified, BytesIO, b64encode, Image, sha256, ArgumentParser
from r1r_section import E, Q, stations, Path, json, read


def collect(root,history):
    images={}
    def add(raw,small=False):
        key=sha256(raw).hexdigest()
        if key not in images:
            if small:
                out=BytesIO()
                Image.open(BytesIO(raw)).convert("RGB").save(out,format="WEBP",quality=93)
                raw=out.getvalue()
            images[key]='data:image/'+('webp' if small else 'png')+';base64,'+b64encode(raw).decode()
        return key
    current=read(E/'section/b.json')
    earlier=read(Q/'street/final.json')
    verified(root/'pack/index.html',current['app'])
    if read(root/'grades/run.json')!=current or current['errors']:
        raise ValueError('Grade run differs')
    old=read(E/'section/earlier.json')
    metrics=read(E/'section/metrics.json')
    results={}
    for station in stations():
        key=station['key']
        result=results[key]=dict(station=station,metrics=metrics[key],prior=old[key],frames={},maps={})
        for path,pin in current['captures'].items():
            if not path.endswith('-'+key):
                continue
            mode,name=path.split('/')
            f=root/'grades'/mode
            meta=json.loads(verified(f/(name+'.json'),pin))
            assert meta['stable']==3 and key==meta['key']
            result['frames'][mode]=add(verified(f/(name+'-color.png'),meta['sha256']['color']))
            if mode=='survey':
                result['tag']=name[:2]
                for t,k in [('2024','map'),('Sightline','trace')]:
                    result['maps'][t]=add(verified(f/(name+'-'+k+'.png'),meta['sha256'][k]),True)
                result['width']=meta['box'][2]
        assert len(result['frames'])==4
        for year in (1924,1951,1996):
            name=result['tag']+'-'+str(year)+'-07-01-'+('bxFront' if key=='bxWalk' else key)
            meta=json.loads(verified(history/'frames'/(name+'.json'),earlier['frames'][name]))
            result['maps'][year]=add(verified(history/'frames'/(name+'-map.png'),meta['sha256']['map']),True)
        if result['tag']=='mn':
            result['maps']['Wurts']=add(verified(history/'studies/Wurts.png',earlier['plate']))
    return dict(views=results,images=images,data=read(E/'section/profile.json'))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for key in ('root','history','dest'):
        cli.add_argument(key,type=Path)
    args=cli.parse_args()
    page=Path(__file__).with_suffix('.html').read_text()
    payload=json.dumps(collect(args.root,args.history),separators=(',',':'),allow_nan=False)
    args.dest.write_text(page.replace('/*BOOK*/',payload.replace('</','<\\/')))
