"""Make a portable, offline visual index from verified daylight buffers."""
from pathlib import Path
from base64 import b64encode
import argparse
import json

from r1h_light import DESIGN,ROOT,require,digest

NOTES={
    'charlotte_st': 'P.S. 61. Look for the connected roof along the north side. Compare the H-shaped pilot with the outline study. The 26.31 m extrusion loses the stepped roof. Snow in the 2026 yard inspection gives no local depth.',
    'eastern_pkwy': 'Central Library. Start with 1924 to see the danger of placing the later building on an earlier photograph. Compare the forecourt and paths after opening. Public inspection took place February 1, 1941. Limited service began February 3. The round roof mass remains unsupported.',
    'union_square': 'North pavilion. Look for the central raised section and lower wings. The roof study uses modern laser returns. Compare the planting and paths across all four aerials. The 1924 image predates both proposed construction dates.',
    'astoria_33_31': '33rd Street at 31st Avenue. Inspect all four corners, especially the apparently open land in 1924. The overlay depicts modern outlines. The dining permits do not establish the placement of planters, ramps or tables.'
}


def build(frames,dest):
    require(not dest.resolve().is_relative_to(ROOT),'Private output only')
    receipts=json.loads((DESIGN/'checks.json').read_bytes())
    screen={}
    for slug,spec in json.loads((DESIGN/'design.json').read_bytes())['areas'].items():
        folder=frames/slug
        raw=(folder/'frames.json').read_bytes()
        require(digest(raw)==receipts['areas'][slug]['index'],'Frame index mismatch')
        years={}
        for row in json.loads(raw):
            role=row['role']
            if role not in ('photo','overlay','baseline') and not (
                role=='detail' and row['iso']=='2026-07-15' and row['hour']==17):
                continue
            content=(folder/row['frame']).read_bytes()
            require(not row['accepted'] and digest(content)==row['sha256'],'Unverified frame')
            image='data:image/png;base64,'+b64encode(content).decode()
            if role=='detail':
                detail=image
            else:
                years.setdefault(row['photo'],{})[role]=image
        require(len(years)==4 and all('photo' in r and 'overlay' in r for r in years.values()),'Missing pair')
        screen[slug]=dict(title=spec['title'],text=NOTES[slug],detail=detail,years=years)
    html=(ROOT/'viewer/daylight-reader.html').read_text()
    data=json.dumps(screen,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    result=html.replace('/*PACKET*/null',data).encode()
    require(len(result)<64000000,'Split review file')
    dest.write_bytes(result)
    print(digest(result),len(result))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('frames',type=Path)
    cli.add_argument('dest',type=Path)
    build(**vars(cli.parse_args()))
