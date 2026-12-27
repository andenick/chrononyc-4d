"""Reuse verified R1R controls and add actual renderer outputs from A and C."""
from r1r_book import collect,verified,sha256,b64encode,Image,BytesIO,json,Path,ArgumentParser,read
from r1t_grid import ROOT


def build(root,prev,history):
    book=collect(prev,history)
    surveys={k:read(ROOT/(k+'.json')) for k in ('a','b','c')}
    book['surveys']=surveys
    book['accuracy']={}
    for k in surveys:
        v=read(ROOT.parent/'verification'/(k+'.json'))
        book['accuracy'][k]={area:{axis:r[axis]['score'] for axis in ['X','Y']}
                             for area,r in v['areas'].items()}
    book['flags']={area:row['extra_X']['flagged_cells']+row['extra_Y']['flagged_cells']
                   for area,row in v['recovery'].items()}
    book['omitted']={'b':read(ROOT/'limits.json'),'c':read(ROOT/'limitsC.json')}
    book['omitted']['a']={area:[[r['x'],r['y'],r['reason']] for r in row['cells'] if r['reason']!='fit']
                          for area,row in read(ROOT/'audit.json').items()}
    metrics=read(ROOT/'metrics.json')
    for stage in ['a','b','d']:
        variant='c' if stage=='d' else stage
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
            assert e['terrain']==len(surveys[variant][e['area']])
            frame=verified(p/(name+'-color.png'),e['sha256']['color'])
            digest=sha256(frame).hexdigest()
            item['frames'][variant+mode]=digest
            item['metrics'][variant+mode]=metrics[ref][stage]
            book['images'][digest]='data:image/png;base64,'+b64encode(frame).decode()
            if stage=='d' and mode=='survey':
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
