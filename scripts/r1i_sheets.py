"""Private contact sheets for reviewed frames. Label every case by its local index."""
from argparse import ArgumentParser
import json
from pathlib import Path
from PIL import Image, ImageDraw
from r1i_sightlines import ROOT, RUN, digest, require


def sheet(dest,entries,columns,w,h):
    n=(len(entries)+columns-1)//columns
    img=Image.new('RGB',(columns*(w+3),n*(h+21)),(14,29,39))
    draw=ImageDraw.Draw(img)
    for index,(path,desc) in enumerate(entries):
        im=Image.open(path)
        im.thumbnail((w,h))
        x,y=index%columns*(w+3),index//columns*(h+21)
        img.paste(im,(x+(w-im.width)//2,y))
        draw.text((x+1,y+h+2),desc,fill='white')
    img.save(dest,quality=93)


def board(where,index,code,out):
    """Compact reading guide using the exact camera pairs in the frame ledger."""
    from PIL import ImageFont
    settings={
        'BX':('Charlotte Street   /   P.S. 61',150,90,
            'The yard projection drops below the wings. The small rise at the join is missing.'),
        'BK':('Eastern Parkway   /   Central Library',300,45,
            'The old drum sits roughly 13.6 m above the returns. The entrance is still unresolved.'),
        'MN':('Union Square   /   North pavilion',30,90,
            'Look for the two low wings. The white band on the 1924 scan is a source gap.'),
        'QN':('Astoria   /   33rd Street at 31st Avenue',300,90,
            'All four heights are unchanged. Look for returns above and beyond the flat roofs.')}
    title,az,cut,statement=settings[code]
    image=Image.new('RGB',(1896,2910),'#10212b')
    draw=ImageDraw.Draw(image)
    def label(x,y,value,size=34,accent=False):
        font=ImageFont.truetype('DejaVuSans-Bold.ttf' if accent else 'DejaVuSans.ttf',size)
        require(x+draw.textlength(value,font=font)<image.width,'Label clipped')
        draw.text((x,y),value,fill='#91e6cc' if accent else '#f0f1e9',font=font)
    label(36,24,'CHRONONYC 4D    /    R1 OPEN    /    '+code+'    /    PRIVATE REVIEW',30,True)
    label(36,72,title,60)
    label(36,166,statement,36)
    def tile(i,desc,**wanted):
        r,=[row for row in index if all(row[k]==v for k,v in wanted.items())]
        x,y=36+924*(i%2),255+635*(i//2)
        name=desc+'   /   '+r['frame'][:3]
        require(len(name)<48,'Tile name')
        label(x,y,name,31,True)
        image.paste(Image.open(where/r['frame']).convert('RGB'),(x,y+50))
    for i,year in enumerate(['1924','1951','1996','2024']):
        tile(i,year+'   NYC aerial',role='source',year=year)
    for i,(mode,caption) in enumerate([('old','Original'),('study','Study')],4):
        tile(i,caption+'   /   '+str(az)+'°',role='orbit',view='o'+str(az),mode=mode)
    for i,(layer,caption) in enumerate([('4920','2013–14'),('9306','2017')],6):
        tile(i,caption+'   /   '+str(cut)+'° section',view='o'+str(cut),mode='section',id=layer)
    label(36,2800,'Clay shows the study. Blue traces the original. The dots include returns up to 1.5 m off the cut.',31)
    label(36,2850,'NYC OTI aerials, cropped and projected · CC BY 4.0     /     NOAA Digital Coast · USGS and NYC surveys',28)
    image.save(out/(code+'-guide.jpg'),quality=95,subsampling=0)


def build(frames,out,slugs):
    require(not out.resolve().is_relative_to(ROOT),'Private output only')
    out.mkdir(exist_ok=True,parents=True)
    for slug in slugs or RUN['areas']:
        where=frames/slug
        index=json.loads((where/'frames.json').read_bytes())
        code={'charlotte_st':'BX','union_square':'MN','astoria_33_31':'QN','eastern_pkwy':'BK'}[slug]
        total=0
        for name,roles,c,w in [('orbit',['orbit'],5,248),('earlier',['earlier'],3,248),
                               ('named',['pose','raised','isolated','prior','recovered','stair'],4,255),
                               ('aerial',['source','map'],2,505),('points',['spot','tap'],5,212)]:
            pics=[]
            for r in index:
                if r['role'] not in roles:
                    continue
                path=where/r['frame']
                require(digest(path.read_bytes())==r['sha256'],'Frame drift')
                cap=path.name[:3]+' '
                if name=='points':
                    cap+=r['spot'].replace('9uxf-ng6q-','')
                elif name=='aerial':
                    cap+=r['year']+' '+r['role']
                else:
                    cap+=r['view']+' '+r['mode']+' '+r['id']+' '+(r['role'] if name=='named' else '')
                pics.append((path,cap))
            total+=len(pics)
            sheet(out/(code+'-'+name+'.jpg'),pics,c,w,round(w*560/900))
        require(total==len(index),'Missed thumbnail')
        sheet(out/(code+'-screens.jpg'),[(p,p.stem) for p in sorted(where.glob('*.jpg'))],4,350,490)
        board(where,index,code,out)
        print(code,total,'frames',flush=True)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('frames',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('slugs',nargs='*')
    build(**vars(cli.parse_args()))
