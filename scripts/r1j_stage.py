"""Stage the two licensed historical illustrations in the private comparison only."""
from argparse import ArgumentParser
from pathlib import Path
import json
from r1h_light import ROOT,require,digest

PLATES={
    '1942.1233':'72bd13ae14358579ea009ee4a042f96f28ebb5e3efef568d4066ebad50fa5fc7',
    '1942.1471':'a4ce2f581bc7a624c1896e4c3ef974edaf71080cce1d07e47057687ffaca38d7',
}


def stage(source,web):
    folder=web/'review/union_square'
    filename=folder/'scene.json'
    require(not folder.resolve().is_relative_to(ROOT) and not filename.is_symlink(),'Private copies only')
    area=json.loads(filename.read_bytes())
    require(area['public'] is False and area['slug']=='union_square','Wrong scene')
    values=[]
    for i,(id,sha) in enumerate(PLATES.items(),1):
        data=(source/('CMA'+str(i)+'.jpg')).read_bytes()
        require(digest(data)==sha,'CC0 source mismatch')
        path=folder/(id+'.jpg')
        require(not path.is_symlink() and (not path.exists() or path.read_bytes()==data),'Wrong destination')
        values.append((path,data,dict(id=id,path=path.relative_to(web).as_posix(),sha256=sha)))
    for path,data,_ in values:
        if not path.exists():
            path.write_bytes(data)
    area['illustrations']=[record for _,_,record in values]
    filename.write_text(json.dumps(area,ensure_ascii=False,separators=(',',':'),allow_nan=False))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('web',type=Path)
    stage(**vars(parser.parse_args()))
