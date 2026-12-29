"""Reproject dated USGS sheet details to the immutable aerial windows, privately."""
import argparse
import re
from pathlib import Path
from xml.etree import ElementTree
from urllib.parse import quote

import numpy as np
from PIL import Image
import pymupdf
from pyproj import Transformer
from shapely import Polygon, contains_xy
from city_frames import REG, digest, private_root, read
from city_model import encode, wire

BASE='https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/'
PINS={
    '139309':('NY', 'Brooklyn', 1898, '1888–89 and 1897', -74.0, 40.5, '6c87d5911bd53fffc9599a4a76d820d9205ee77c0c69793ef9011f3b6f38e96d'),
    '255388':('NJ', 'Staten Island', 1898, '1888–89 and 1897', -74.25, 40.5, '94503180288ff2152bb01394cc7fff965c2f387cb3412c43c3d8c1a95bce8248'),
    '472515':('NJ', 'Harlem', 1891, '1888–89', -74.0, 40.75, '971df71041801428f6e5f1630d6a54db1b0e051098b3f961c0adbcc8251d7d5d'),
    '255300':('NJ', 'Paterson', 1898, '1887, 1889 and 1897', -74.25, 40.75, '449509ad52522e959cd7165b4fe0887327d83d3f17f2171e158bf36cfa9b505c'),
    '139676':('NY', 'Hempstead', 1898, '1897', -73.75, 40.5, '8c50ca3d906877e5069e685909959bfef905c18c30812991358bb5683406bbc9'),
    '148121':('NY', 'Oyster Bay', 1898, '1897', -73.75, 40.75, '274ec1b286aab313d147aad8997bc598e18179b0c6a72517af95ea61173f2b9c'),
}
# Inverse of NAD27 to WGS 84 (4), 10 m published accuracy for the datum operation.
DATUM=('proj=pipeline step proj=unitconvert xy_in=deg xy_out=rad step proj=push v_3 '
       'step proj=cart ellps=WGS84 step proj=helmert x=8 y=-160 z=-176 '
       'step inv proj=cart ellps=clrk66 step proj=pop v_3')
SIDE=176
SCALE=6
STEPS=4
BOUNDS=('westbc','southbc','eastbc','northbc')


def sheet_url(key):
    state,name,date,*_=PINS[key]
    return f'{BASE}{state}/62500/{state}_{quote(name)}_{key}_{date}_62500_geo.pdf'


def verified_sheet(root,key):
    state,name,date,survey,west,south,pin=PINS[key]
    path=root/(key+'.pdf')
    if path.is_symlink() or digest(path.read_bytes())!=pin:
        raise ValueError('Unreviewed edition '+key)
    doc=pymupdf.open(path)
    page=doc[0]
    xml=doc.embfile_get(0)
    record=ElementTree.fromstring(xml)
    bounds=[float(record.findtext('.//'+v)) for v in BOUNDS]
    geo=doc.xref_get_key(page.xref,'LGIDict')[1]
    def field(k):
        return re.search('/'+k+r'\(([^)]+)\)',geo)[1]
    def array(k):
        return [float(t) for t in re.findall(r'\(([^)]+)\)',re.search('/'+k+r'\[([^]]+)\]',geo)[1])]
    if (bounds!=[west,south,west+.25,south+.25] or int(record.findtext('.//pubdate'))!=date
            or record.findtext('.//accconst')!='None' or not record.findtext('.//useconst').startswith('None.')
            or len(doc)!=1 or page.rotation or field('ProjectionType')!='PH' or field('Units').lower()!='m'
            or field('Description')!=name or field('Datum') not in ('NAS-E','NAS-C','NAS-A')
            or float(field('OriginLatitude'))!=south or float(field('CentralMeridian'))!=west+.125
            or any(float(field(k)) for k in ('FalseEasting','FalseNorthing'))):
        raise ValueError('Check dates, use constraints and georeference '+key)
    ctm=array('CTM')
    if any(abs(a-b)>1e-6 for a,b in zip(ctm[:4],[22.048611111,0,0,22.048611111],strict=True)):
        raise ValueError('Unexpected map scale')
    border=np.array(array('Neatline')).reshape((-1,2))
    border[:,1]=page.rect.height-border[:,1]
    proj=Transformer.from_pipeline(DATUM+f' step proj=poly lat_0={south} lon_0={west+.125} ellps=clrk66')
    meta=dict(title=name,year=date,survey=survey,url=sheet_url(key),bounds=bounds,datum=field('Datum'),
              sha256=pin,xml_sha256=digest(xml),ctm=ctm,height=page.rect.height,neatline=border.tolist())
    return doc,meta,proj


def grid(area):
    extent=256*(2**area['z'])
    u=np.linspace(-.5,1.5,STEPS+1)
    lon=(area['left']+u*area['size'])*360/extent-180
    lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(area['top']+u*area['size'])/extent))))
    if np.max(np.abs(np.array([lon[1],lat[-2],lon[-2],lat[1]])-area['bounds']))>1e-8:
        raise ValueError('Aerial frame changed')
    return np.meshgrid(lon,lat)


def points(axes,meta,proj):
    east,north=proj.transform(*axes,errcheck=True)
    a,_,_,d,x,y=meta['ctm']
    return np.stack([(east-x)/a,meta['height']-(north-y)/d],axis=2)


def patch(sheet,coords,border):
    # PIL MESH uses NW, SW, SE, NE corners. Clip to the survey border.
    n=SIDE*2
    width=n//STEPS
    mesh=[]
    mask=np.zeros((n,n),dtype=bool)
    f=(np.arange(width)+.5)/width
    u,v=np.meshgrid(f,f)
    for j in range(STEPS):
        for i in range(STEPS):
            nw,sw,se,ne=coords[[j,j+1,j+1,j],[i,i,i+1,i+1]]
            x,y=i*width,j*width
            corners=np.stack([nw,sw,se,ne])
            mesh.append(((x,y,x+width,y+width),tuple((corners*SCALE).ravel())))
            xx,yy=(nw[:,None,None]*(1-u)*(1-v)+sw[:,None,None]*(1-u)*v+
                   se[:,None,None]*u*v+ne[:,None,None]*u*(1-v))
            mask[y:y+width,x:x+width]=contains_xy(border,xx,yy)
    result=sheet.transform((n,n),Image.Transform.MESH,mesh,resample=Image.Resampling.BILINEAR)
    return result,mask


def make(root):
    root=private_root(root)
    entry=REG/'frame-sources.json'
    windows=read(entry)['windows']
    inputs={r['code']:grid(r) for r in windows}
    n=SIDE*2
    details={}
    layers={}
    for key in PINS:
        doc,meta,t=verified_sheet(root/'sources',key)
        edge=Polygon(meta['neatline'])
        layers[key]=meta
        pix=doc[0].get_pixmap(matrix=pymupdf.Matrix(SCALE,SCALE),alpha=False)
        sheet=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        del pix
        doc.close()
        for code,axes in inputs.items():
            pts=points(axes,meta,t)
            if not edge.intersects(Polygon(pts[[0,0,-1,-1],[0,-1,-1,0]])):
                continue
            im,mask=patch(sheet,pts,edge)
            if not mask.any():
                continue
            if code not in details:
                details[code]=(Image.new('RGB',(n,n),'#28453f'),np.zeros((n,n),dtype='bool'),{})
            out,used,fragments=details[code]
            overlap=int((mask&used).sum())
            mask &= ~used
            used |= mask
            out.paste(im,(0,0),Image.fromarray(mask))
            fragments[key]=dict(context=int(mask.sum()),inside=int(mask[n//4:-n//4,n//4:-n//4].sum()),
                                overlap=overlap,center=np.round(pts[2,2],5).tolist())
        sheet.close()
        print(key, sum(key in r[2] for r in details.values()),flush=True)
    frames={}
    media={}
    for code in inputs:
        out,used,parts=details[code]
        thumb=out.resize((SIDE,SIDE),Image.Resampling.LANCZOS)
        media[code]=encode(thumb,58)
        count=sum(v['inside'] for v in parts.values())
        if count==0:
            raise ValueError('Uncovered station '+code)
        frames[code]=dict(parts=parts,missing=SIDE*SIDE-count,context_missing=int((~used).sum()),
                          raster=digest(thumb.tobytes()),webp=digest(media[code].encode()))
    report=dict(historical_approval=False,public_export=False,prior=digest(entry.read_bytes()),
                side=SIDE,scale=SCALE,transform=DATUM,order=list(PINS),sheets=layers,frames=frames)
    payload=wire(report)
    pin=REG/'early-sources.json'
    if pin.exists() and payload.encode()!=pin.read_bytes():
        raise ValueError('Require a separate edition for a changed source or transform')
    (root/'early-sources.json').write_text(payload)
    (root/'maps.json').write_text(wire(media))
    print(len(frames),len(wire(media)),digest(payload.encode()))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    make(**vars(cli.parse_args()))
