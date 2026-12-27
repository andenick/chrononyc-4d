"""Assemble a stand-alone inspection of saved views, using the original JPEG bytes."""
from pathlib import Path
import json
import sys
from r1al_pages import jpg
from r1am_subjects import DATA,PLAN,pin,read

READINGS={
    '1892':('Eastern Parkway','Soldiers’ and Sailors’ Arch',1902,
      'The arch-shaped dark area remains in the photograph even with the model withheld. The opening in the model reveals the plaza. An unknown flight time makes this shadow unsuitable for dating the crown or measuring its height.'),
    '2009865':('Charlotte Street','P.S. 61',1921,
      'The 1924 mosaic shows a stepped school footprint. The rectangular recesses do not follow every projection of the simplified wings. Check the outer edges and the yard separately.'),
    '2010282':('Charlotte Street','BIN 2010282',1986,
      'The roof appears over an earlier street image. The sixty-two year difference rules out a direct check of this later house. The image does not prove what stood at that entrance.'),
}


def assemble(qa,out):
    if out.resolve().is_relative_to(DATA.parents[2]) or out.exists():
        raise ValueError('Use a new private path')
    items=[]
    for v in PLAN['views']:
        code=v['uid'].split('_')[-1]
        area=v['area']
        neighborhood,title,year,text=READINGS[code]
        item=dict(area=neighborhood,title=title,year=year,text=text,views={})
        for name,source,frame in [
            ('older','dates-'+area,'previous'),('scene','dates-'+area,'again'),
            ('aerial','dates-'+area,'image'),('high','prior-'+area+'-1034','control'),
            ('near','focus-'+area+'-1034','first'),('side','focus-'+area+'-1034','other')]:
            folder=qa/source
            report=read(folder/'report.json')
            if not report['passed'] or report['errors']:raise ValueError(source)
            key=code+'-'+frame
            if name in ('older','scene','aerial'):
                state=report['frames'][key]
                if state['records']!=year-int(name=='older') or state['mosaic']!=1924:
                    raise ValueError('Clock mismatch')
                digest=state['sha256']
            else:
                state=report['events'][key]
                if state['image']!=1996 or state['year']!=2026 or state['uid']!=v['uid']:
                    raise ValueError('Wrong control')
                digest=state['page']
            item['views'][name]=dict(src=jpg((folder/(key+'.jpg')).read_bytes(),digest),sha=digest)
        items.append(item)
    template=(DATA.parents[2]/'viewer/subject.template.html').read_text()
    out.write_text(template.replace('/*DATA*/',json.dumps(items,separators=(',',':')).replace('<','\\u003c')))
    print(pin(out),out.stat().st_size)


if __name__=='__main__':assemble(*map(Path,sys.argv[1:]))
