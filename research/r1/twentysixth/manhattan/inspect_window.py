"""View a native private XYZ neighborhood. No georeferencing adjustment."""
from challenge import Image, frame, groups, pixel, site, sys
from PIL import ImageDraw

name, year, level = sys.argv[2:5]
assert name in ['MN03','MN1319'] and level in ('18','20')
zoom = int(level)
img, (x0,y0) = frame(name,int(year),zoom==20)
view = Image.fromarray(img)
if '--outline' in sys.argv:
    scale = 2**(zoom-18)
    draw = ImageDraw.Draw(view)
    for key,shape in groups.items():
        if site(key)!=name or key=='MN1319':
            continue
        for ring in (shape.exterior,*shape.interiors):
            xy = [(u*scale-x0,v*scale-y0) for u,v in (pixel(*pt) for pt in ring.coords)]
            draw.line(xy, fill='yellow' if key.startswith('MN') else 'cyan',width=1)
view.save(sys.stdout.buffer,format='PNG')
