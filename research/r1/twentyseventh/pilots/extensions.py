"""Exploratory eastern extension after fixed BK02 search 6 failed. Reuses identical 4 raw tiles."""
from acquire import *
s=Path(sys.argv[1]);assert not s.resolve().is_relative_to(R.parents[1])
for y in [1996,2014,2016,2024]:
    r=read(D/'windows.json')[f'BK02-{y}.png']
    im=Image.new('RGB',(435,402))
    for b in r['tiles']:
        _,t,l=map(int,b['url'].split('/')[-3:])
        f=s.parent/b['path'];assert pin(f)==b['sha256']
        im.paste(Image.open(f).convert('RGB'),(256*l-r['origin'][0],256*t-r['origin'][1]))
    assert im.crop((0,0,256,256)).tobytes()==Image.open(s/f'BK02-{y}.png').tobytes()
    im.save(s/f'BKext-{y}.png')
