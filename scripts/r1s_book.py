"""Reuse verified R1R controls and add actual renderer outputs from A and C."""
from r1r_book import collect,verified,sha256,b64encode,Image,BytesIO,json,Path,ArgumentParser,read
from r1s_terrain import ROOT


def build(root,prev,history):
    book=collect(prev,history)
    surveys={k:read(ROOT/(k+'.json')) for k in ('a','b')}
    book['surveys']=surveys
    book['accuracy']=read(ROOT.parent/'verification/paired.json')['poses']
    metrics=read(ROOT/'metrics.json')
    for stage in ['a','c']:
        variant='a' if stage=='a' else 'b'
        src=root/stage
        meta=read(ROOT/('run'+stage.upper()+'.json'))
        if read(src/'terrain/run.json')!=meta or meta['errors']:
            raise ValueError('Unverified browser pass')
        verified(src/'pack/index.html',meta['app'])
        for ref,pin in meta['captures'].items():
            mode,name=ref.split('/')
            key=name.split('-')[-1]
            item=book['views'][key]
            p=src/'terrain'/mode
            e=json.loads(verified(p/(name+'.json'),pin))
            assert e['terrain']==len(surveys[variant][key])
            frame=verified(p/(name+'-color.png'),e['sha256']['color'])
            digest=sha256(frame).hexdigest()
            item['frames'][variant+mode]=digest
            item['metrics'][variant+mode]=metrics[ref][variant]
            book['images'][digest]='data:image/png;base64,'+b64encode(frame).decode()
            if stage=='c' and mode=='survey':
                trace=verified(p/(name+'-trace.png'),e['sha256']['trace'])
                image=BytesIO()
                Image.open(BytesIO(trace)).convert('RGB').save(image,format='WEBP',quality=93)
                slot=sha256(trace).hexdigest()
                item['maps']['Sightline']=slot
                book['images'][slot]='data:image/webp;base64,'+b64encode(image.getvalue()).decode()
    used={k for item in book['views'].values() for k in list(item['maps'].values())+
          [v for label,v in item['frames'].items() if not label.startswith('level')]}
    book['images']={k:v for k,v in book['images'].items() if k in used}
    return book


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for key in ('root','prev','history','dest'):
        cli.add_argument(key,type=Path)
    args=cli.parse_args()
    page=Path(__file__).with_suffix('.html').read_text()
    payload=json.dumps(build(args.root,args.prev,args.history),separators=(',',':'),allow_nan=False)
    args.dest.write_text(page.replace('/*BOOK*/',payload.replace('</','<\\/')))
