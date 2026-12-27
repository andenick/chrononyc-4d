"""Private, indexed photo book made from the checked browser canvas exports."""
from argparse import ArgumentParser
from io import BytesIO
import json
from math import hypot
from pathlib import Path

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from r1k_ground import ROOT, digest, require, ALL

AREAS = {"charlotte_st":"Charlotte Street", "eastern_pkwy":"Eastern Parkway",
         "union_square":"Union Square", "astoria_33_31":"Astoria · 33rd St & 31st Ave"}
INK, SEA, RUST, PALE, BG = "#122B37", "#006961", "#9F400E", "#405D66", "#F6F5EF"


def book(frames,report,output):
    require(not output.resolve().is_relative_to(ROOT),"Keep book private")
    audit=json.loads((frames/"audit.json").read_bytes())
    data=json.loads(report.read_bytes())
    require(not audit["errors"] and not audit["accepted"] and set(data)==set(AREAS),"Incomplete book")
    for name,suffix in [("plain",""),("heavy","-Bold"),("mono","Mono")]:
        pdfmetrics.registerFont(TTFont(name,"DejaVuSans"+suffix+".ttf"))
    c=canvas.Canvas(str(output),pagesize=(432,628),pageCompression=1,invariant=True)
    c.setTitle("ChronoNYC 4D | Four neighborhoods from above")
    c.setAuthor("ChronoNYC 4D")
    c.setCreator("ChronoNYC 4D")
    c.setSubject("Private review of four NYC OTI aerial mosaics across 58 locations")
    def text(x,y,body,size=11,color=INK,font="plain",right=False):
        c.setFillColor(HexColor(color))
        c.setFont(font,size)
        (c.drawRightString if right else c.drawString)(x,628-y,body)
    def wrap(y,body,size=11,leading=16,color=INK):
        for line in simpleSplit(body,"plain",size,388):
            text(22,y,line,size,color)
            y+=leading
        return y
    def page(title):
        c.setFillColor(HexColor(BG));c.rect(0,0,432,628,fill=1,stroke=0)
        text(22,26,"CHRONONYC  4D     /     R1K",9,SEA,"heavy")
        text(410,26,title,9,PALE,"mono",True)
        c.setStrokeColor(HexColor("#B3C6C3"))
        for y in [37,589]:c.line(22,628-y,410,628-y)
        text(22,607,"NYC OTI  /  CC BY 4.0   ·   Private review",9,PALE)
        text(410,607,f"{c.getPageNumber():02d}   /   60",9,PALE,"mono",True)
        if c.getPageNumber()>1:
            text(300,607,"Index",9,SEA,"heavy")
            c.linkRect("Index","index",(288,10,336,35),relative=0,thickness=0)
    def photo(slug,id,y,x,top,d=None,show=True):
        key=f"{slug}/{id}-{y}.png"
        b=(frames/key).read_bytes()
        require(digest(b)==audit["files"][key],"Capture drift")
        im=Image.open(BytesIO(b)).convert("RGB")
        w,h=190,118.75
        encoded=BytesIO()
        im.save(encoded,format="JPEG",quality=93,subsampling=0)
        c.drawImage(ImageReader(encoded),x,628-top-h,width=w,height=h)
        if not show or (y!="2024" and d is None):return
        def ring(cx,cy,r,color):
            for line,ink in [(2.5,"#0A1720"),(1.4,color)]:
                c.setStrokeColor(HexColor(ink));c.setLineWidth(line)
                c.circle(cx,cy,r,fill=0,stroke=1)
        ring(x+w/2,628-top-h/2,5.2,"#69FFE1")
        if d is not None:
            ring(x+w/2+d[0]*w/96,628-top-h/2+d[1]*w/96,2.3,"#FFC06A")
    page("FIELD BOOK   /   1924–2024")
    c.bookmarkPage("index")
    c.addOutlineEntry("Area index","index")
    text(22,71,"Four neighborhoods",26,INK,"heavy")
    text(22,100,"from above",26,INK,"heavy")
    wrap(127,"How closely do the same roads and paths line up decades apart? Tap an area to compare the aerials.",12,17)
    for i,(slug,name) in enumerate(AREAS.items()):
        x,top=22+(i%2)*198,169+(i//2)*161
        first=[2,17,32,50][i]
        photo(slug,["BX16","BK04","MN04","QN08"][i],["1951","2024","1996","1924"][i],x,top,show=False)
        c.setFillColor(HexColor(INK))
        c.rect(x,628-top-20,40,20,fill=1,stroke=0)
        text(x+7,top+14,["1951","2024","1996","1924"][i],10,"#FFFFFF","heavy")
        text(x,top+134,name,10,INK,"heavy")
        text(x,top+148,str(len(data[slug]["marks"]))+" places    /    p. "+str(first),9,SEA,"mono")
        c.linkRect(name,slug,(x,628-top-154,x+190,628-top),thickness=0)
    text(22,508,"58 reference points  /  127 readings  /  47 unresolved",11,SEA,"heavy")
    wrap(531,"Mint marks the 2024 reference. Orange marks a possible earlier counterpart. Missing readings have no rings. Each crop spans 96 m with grid north up. Offsets alone cannot prove that a street moved.",11,15)
    text(22,579,"Read the method and source credits on page 60.",9,PALE)
    c.showPage()
    for slug,name in AREAS.items():
        c.bookmarkPage(slug)
        c.addOutlineEntry(name,slug)
        for m in data[slug]["marks"]:
            id=m["id"]
            page(name)
            text(22,61,id+"     /     96 × 60 m     /     GRID N ↑",10,SEA,"mono")
            size=min(19,385*18/pdfmetrics.stringWidth(m["label"],"heavy",18))
            text(22,88,m["label"],size,INK,"heavy")
            text(22,109,m["feature"],10,PALE)
            for j,y in enumerate(ALL):
                x,top=22+(j%2)*198,145+(j//2)*155
                delta=m["observations"].get(y,{}).get("delta")
                photo(slug,id,y,x,top,delta)
                text(x,top-8,y,13,INK,"heavy")
                text(x+190,top-8,("2024 reference" if y=="2024" else
                     "Unresolved" if delta is None else f"{hypot(*delta):.1f} m apart"),10,
                     SEA if y=="2024" else RUST,"heavy",True)
            text(22,452,"Reading the evidence",14,INK,"heavy")
            end=wrap(475,m["reason"],11.5,16)
            require(end<=548,"Text exceeds layout")
            text(22,560,f"Estimated reading radius   {m['uncertainty_m']:g} m",10,SEA,"heavy")
            text(22,577,"Mint · reference     /     Orange · earlier reading     /     No shift applied",9,PALE)
            c.showPage()
    require(c.getPageNumber()==60,"Page count")
    page("METHOD   /   R1 OPEN")
    c.bookmarkPage("method")
    c.addOutlineEntry("Method and credits","method")
    text(22,77,"How to read the differences",21,INK,"heavy")
    y=111
    for head,body in [
        ("The images","Each plate uses the browser’s aerial layers with model geometry hidden. The four crops use the same projected window. At a source boundary the dark strip marks unavailable pixels. The cover shows examples from 1951, 2024, 1996 and 1924 in reading order."),
        ("The marks","Researchers read possible ground features by eye. The rings were redrawn from the app measurements for print. The radius is an estimate of reading uncertainty. It does not include every source of error. Shadows, rebuilt roads, roof lean and scan defects can all change the apparent position."),
        ("What remains open","No map was shifted to improve agreement. These photographs have already informed development. Historical placement still requires independent ground surveys and unused check points. The book covers the sampled features only."),
        ("Sources and credits","NYC Office of Technology and Innovation, aerial mosaics for 1924, 1951, 1996 and 2024. Cropped, projected, resampled, JPEG compressed and annotated for this private study. See R1B_TILES and R1K reports for original tile receipts and exclusions.")
    ]:
        text(22,y,head,12,SEA,"heavy")
        y=wrap(y+19,body,11,15)+15
    require(y<562,"Source notes exceed page")
    text(22,570,"https://creativecommons.org/licenses/by/4.0/",10,SEA,"mono")
    c.showPage()
    c.save()


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ["frames","report","output"]:
        p.add_argument(k,type=Path)
    book(**vars(p.parse_args()))
