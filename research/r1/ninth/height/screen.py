"""Independent raster audit of the QA z-buffers against the sealed analytic zones."""
import json
from pathlib import Path
import sys
from PIL import Image
import numpy as np
from shapely import Polygon, contains_xy, prepare, union_all, distance, points
from returns import AREAS, sha
from measure import FREEZE

SPANS = {'charlotte_st':110,'eastern_pkwy':184}


def mask(folder,name):
    with Image.open(folder/(name+'.png')) as file:
        rgba = np.asarray(file,dtype=np.int32)
    assert rgba.shape[:2]==(1536,1536)
    assert set(np.unique(rgba[:,:,2]))=={0,255}
    return rgba[:,:,2]==255,(rgba[:,:,0]*256+rgba[:,:,1])/1000-1


def audit(site,study,folder):
    span = SPANS[site]
    zones = [(s['height'],union_all([Polygon(t[0],t[1:]) for t in s['parts']]))
             for s in study['solids']]
    ground = union_all([part for h,part in zones])
    cx,cy = ground.centroid.coords[0]
    visible,z = mask(folder,'study')
    prior,pz = mask(folder,'old')
    step = span/1536
    xy = (np.arange(1536)+.5-768)*step
    x,y = cx+xy[None,:],cy+xy[:,None]
    expected = np.full(z.shape,-50.)
    for h,region in zones:
        prepare(region)
        expected[contains_xy(region,x,y)] = h
    target = expected>0
    omitted = target & ~visible
    extra = visible & ~target
    off = visible & target & (abs(z-expected)>.01)
    rows,cols = np.nonzero(omitted|extra|off)
    extent = union_all([region.boundary for h,region in zones])
    gaps = distance(extent,points(cx+xy[cols],cy+xy[rows]))
    print(site,'valid centers',target.sum(),'omitted',omitted.sum(),'extra',extra.sum(),
          'wrong height >1 cm',off.sum(),'max gap mm',1000*max(gaps,default=0))
    print('projected area m²',visible.sum()*step**2,'prior',prior.sum()*step**2,
          'study only',(visible&~prior).sum()*step**2,'prior only',(prior&~visible).sum()*step**2)
    # Reproduce 900 query locations per radial section from HeightSection.ts.
    theta = np.radians(np.arange(360)[:, None])
    u = ((np.arange(900) + .5) / 900 - .5) * span
    dx,dy = -np.cos(theta)*u, np.sin(theta)*u
    i,j = [(1536 * (.5 + v/span)).astype(int) for v in (dx,dy)]
    section = np.where(visible[j,i], z[j,i], -50.)
    vector = np.full_like(section, -50.)
    for h,region in zones:
        vector[contains_xy(region,cx+dx,cy+dy)] = h
    bad = abs(section - vector) > .01
    gaps = distance(extent,points(cx+dx[bad],cy+dy[bad]))
    print('section disagreements',bad.sum(),'/',bad.size,'max distance mm',
          1000*max(gaps,default=0),'worst count per cut',max(bad.sum(axis=1)))
    for angle in ([90,150] if site=='charlotte_st' else [45,300,303]):
        widths = [(float(v), round(int(k)*span/900, 2)) for v,k in zip(*np.unique(
            section[angle], return_counts=True)) if v>0]
        print('section',angle,'height/width m',widths)
    if site=='eastern_pkwy':
        d = FREEZE['drum']
        inside = ((x-d['center'][0])**2+(y-d['center'][1])**2)<d['radius']**2
        print('disk centers',inside.sum(),'study range',z[inside].min(),z[inside].max(),
              'original cap',((pz>29.29)&inside).sum())


def run(payload,tests):
    assert sha(payload)==FREEZE['geometry']
    data = json.loads(payload.read_bytes())
    for site in AREAS:
        folder = tests/site
        record = json.loads((folder/'browser.json').read_bytes())
        assert not record['errors'] and not record['accepted']
        for filename,h in record['files'].items():
            assert sha(folder/filename)==h
        print(record['app'])
        audit(site,data['areas'][site],folder)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
