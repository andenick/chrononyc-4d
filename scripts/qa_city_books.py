"""Audit each private PDF page against the HTML payload and check its rendered bounds."""
from pathlib import Path
import json
import argparse
import hashlib
import pymupdf


def check(html, books):
    data=json.loads(html.read_text().split('<script id="payload" type="application/json">')[1].split('</script>')[0])
    expected={r.get('code',r.get('id')).upper():r for r in data['areas']+data['items']}
    seen=set()
    reports={}
    for name in ('Field-guide','Regional','Bronx','Brooklyn','Manhattan','Queens','Staten-Island'):
        path=books/(name+'.pdf')
        info={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'links':0,'images':0}
        with pymupdf.open(path) as doc:
            info['pages']=len(doc)
            if len(doc)!=len(doc.get_toc()) or (name=='Field-guide' and len(doc)!=8):
                raise ValueError('Incomplete bookmarks or field guide')
            for page in doc:
                t=page.get_text()
                k=t.splitlines()[0].split('/')[-1].strip()
                row=expected[k]
                if name!='Field-guide':
                    if k in seen:
                        raise ValueError('Duplicate '+k)
                    seen.add(k)
                if 'years' in row:
                    urls=[r['url'] for r in row['years'].values()]
                    images=sum('src' in r for r in row['years'].values())
                    if name!='Field-guide' and row['borough']!=name.replace('-',' '):
                        raise ValueError('Borough '+k)
                else:
                    urls=[row['url']]
                    images=int('src' in row)
                    if row.get('license_url'):
                        urls.append(row['license_url'])
                    if not images and 'Preview withheld' not in t:
                        raise ValueError('Missing hold '+k)
                links=[r.get('uri','') for r in page.get_links()]
                if len(page.get_image_info())!=images or not set(urls).issubset(links):
                    raise ValueError('Media or links '+k+' '+str(links))
                info['images']+=images
                info['links']+=len(links)
                for x,y,right,base,*_ in page.get_text('words'):
                    if min(x,y)<0 or right>420 or base>724:
                        raise ValueError('Bounds '+k)
                pixmap=page.get_pixmap(matrix=pymupdf.Matrix(.4,.4))
                if pixmap.is_unicolor:
                    raise ValueError('Blank '+k)
        reports[name]=info
        print(name,info['pages'],info['images'],info['links'],flush=True)
    if seen!=set(expected):
        raise ValueError('Missing city pages')
    print('Unique pages outside the sampler',len(seen))
    (books/'qa.json').write_text(json.dumps(reports,indent=2)+'\n')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('html',type=Path)
    ap.add_argument('books',type=Path)
    args=ap.parse_args()
    check(args.html,args.books)
