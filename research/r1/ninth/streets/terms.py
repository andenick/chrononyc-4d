"""Record Open Data provenance and permission context. Never collect credentials."""
from datetime import datetime, timezone
import argparse
import json
from pathlib import Path

import requests

from acquire import HERE, digest, LIMIT

URLS = {'overview': 'https://www.nyc.gov/opendata/get-started/what-is-open-data-',
        'faq': 'https://www.nyc.gov/opendata/get-started/user-guides',
        'law': 'https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCadmin/0-0-0-216807',
        'availability': 'https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCadmin/0-0-0-42778',
        'statute': 'https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCadmin/0-0-0-204565#JD_L.L.2012/011',
        'reference': 'https://nycadmincode.readthedocs.io/t23/c05/',
        'publicdata': 'https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCadmin/0-0-0-42711',
        'bill': 'https://legistar.council.nyc.gov/LegislationDetail.aspx?ID=649911&GUID=E650813B-6F3C-4E89-88F8-76C834AE167B',
        'council': 'https://legistar.council.nyc.gov/LegislationDetail.aspx?ID=649911',
        'council-api': 'https://webapi.legistar.com/v1/nyc/matters/649911',
        'reuse': 'https://www.nyc.gov/main/about-our-content',
        'dataTerms': 'https://data.cityofnewyork.us/terms-of-use',
        'cityTerms': 'https://www.nyc.gov/main/terms-of-use'}


def read_page(root, key, url):
    if (root/key).exists():
        for prior in json.loads((root / "terms.json").read_text()):
            if prior["url"] == url and digest((root/key).read_bytes()) == prior["sha256"]:
                return prior
    rec = dict(id=key,url=url,utc=datetime.now(timezone.utc).isoformat(),sha256=None)
    with requests.get(url, timeout=25, stream=True, allow_redirects=False) as response:
        rec['status']=response.status_code
        if response.is_redirect:
            rec["moved"] = response.headers["Location"]
        if response.status_code == 200:
            data = bytearray()
            for block in response.iter_content(16384):
                data.extend(block)
                if len(data)>LIMIT:
                    raise ValueError('html size cap')
            rec.update(sha256=digest(data),size=len(data))
            (root/key).write_bytes(data)
    return rec


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    root = parser.parse_args().scratch.resolve()
    assert not root.is_relative_to(HERE.parents[3])
    out = [read_page(root,k,v) for k,v in URLS.items()]
    (root/'terms.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
