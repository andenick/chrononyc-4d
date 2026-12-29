"""Make a phone-sized before/after plate directly from the two app capture logs."""
import argparse
from io import BytesIO
from pathlib import Path

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

import city_books as layout
from city_books import INK, RED, MUTED, link, text
from city_field import check
from city_frames import REG, read, private_root, digest
from city_scene_books import dimensions, BY

DOB = 'https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=1088609'
CUNY = 'https://asrc.gc.cuny.edu/headlines/2015/11/cuny-asrc-highlighted-in-architectural-record/'


def build(original, revised, output):
    area=next(a for a in read(REG/'frame-sources.json')['windows'] if a['code']=='MN0902')
    logs=[]
    for folder,name in [(original,'scene-strips'),(revised,'scene-campus')]:
        data=read(folder/'results.json')
        if data!=read(REG/(name+'.json')) or not data['passed'] or data['errors']:
            raise ValueError('Use verified captures')
        logs.append({k['year']:k for k in data['captures']['MN0902']})
    size=183
    layout.W,layout.H=420,844
    out=BytesIO()
    c=layout.c=Canvas(out,pagesize=(layout.W,layout.H),invariant=1)
    c.setTitle('The running track at City College')
    c.setAuthor('ChronoNYC 4D')
    c.setFillColor(HexColor('#F8F6EE'))
    c.rect(0,0,420,844,fill=1,stroke=0)
    text('CHRONONYC  4D      /      MANHATTAN      /      MN0902',18,11,'bold',RED)
    text('The track under the towers',39,26,'title')
    text('Three modern footprints carry a 1930 date. Placing them on the 1996 aerial puts a science building on a running track at City College.',83,14,n=3)

    def panel(col,top,label,which,year,pane):
        x=22+col*193
        y=layout.H-top-size
        row=logs[which][year]
        source=(original,revised)[which]/f'MN0902-{year}.jpg'
        image=ImageReader(BytesIO(check(source.read_bytes(),row['sha256'])))
        if image.getSize()!=(960,320):
            raise ValueError('Use the 320 pixel comparison')
        text(label,top-18,11,'bold',RED,x,w=size)
        c.saveState()
        border=c.beginPath()
        border.rect(x,y,size,size)
        c.clipPath(border,stroke=0,fill=0)
        c.drawImage(image,x-pane*size,y,3*size,size)
        c.restoreState()
        link(dimensions(area,year),x,top,size,size)

    panel(0,172,'1996  /  AERIAL',0,1996,0)
    panel(1,172,'2024  /  AERIAL',1,2024,0)
    panel(0,392,'1996  /  ORIGINAL 3D',0,1996,2)
    panel(1,392,'1996  /  CORRECTED 3D',1,1996,2)
    text('What changed',592,20,'title')
    text('The city logged a new building filing in 2006. CUNY documented the two science centers together by 2015. Earlier dated views now omit both wings and the low connecting shape. Exact completion dates remain open.',626,13.5,n=5)
    for i,(title,url) in enumerate([('Building filings',DOB),('CUNY notice',CUNY),('Footprints',area['url'])]):
        x=22+i*128
        c.setFillColor(HexColor('#DFEAE1'))
        c.roundRect(x,844-730-35,120,35,4,fill=1,stroke=0)
        text(title,739,12,'bold',INK,x+7,w=106)
        link(url,x,730,120,35)
    text('Tap a view for its source. NYC OTI · NYC, reduced and overlaid.',780,11,'body',MUTED)
    text('CC BY 4.0',805,11,'bold',RED)
    link(BY,22,802,75,24)
    text('PRIVATE STUDY    /    R1 OPEN',805,11,'bold',MUTED,x=198,w=200)
    c.showPage()
    c.save()
    body=out.getvalue()
    with pymupdf.open(stream=body,filetype='pdf') as doc:
        page=doc[0]
        if len(doc)!=1 or len(page.get_links())!=8 or page.get_pixmap().is_unicolor:
            raise ValueError('Incomplete page')
    private_root(output).write_bytes(body)
    print(len(body),digest(body))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('original','revised','output'):
        cli.add_argument(name,type=Path)
    build(**vars(cli.parse_args()))
