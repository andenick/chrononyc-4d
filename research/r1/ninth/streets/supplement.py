"""Bounded searches for independent city crossing records. No credentials or uploads."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
import argparse
import json
from acquire import DATASETS, requests_for, fetch, NYC, HERE
from extract import read

MORE = {'raised':'uh2s-ftgh','enhanced':'6ax4-q5k4','leading':'xc4v-ntf4','accessible':'de3m-c5p4','plaza':'ue2e-9jm2'}


def collect(root):
    tasks = [(root, name, query) for key, resource in MORE.items() for name,query in requests_for(key,resource)]
    for key, dataset in DATASETS.items():
        meta = read(root,'metadata-'+key)
        for item in meta['metadata']['attachments']:
            if item['filename'].endswith('.xlsx'):
                url = NYC+'/api/views/'+dataset+'/files/'+item['assetId']+'?download=true&filename='+quote(item['filename'])
                tasks.append((root,key+'.xlsx',url))
    tasks.append((root,'plan-catalog','https://api.us.socrata.com/api/catalog/v1?domains=data.cityofnewyork.us&q=NYC+Planimetric+Database&limit=100'))
    with ThreadPoolExecutor(max_workers=3) as workers:
        receipts = list(workers.map(fetch,tasks))
    (root/'supplement-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
    print([r['id'] for r in receipts if not r['sha256']])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    root=parser.parse_args().scratch.resolve()
    assert not root.is_relative_to(HERE.parents[3])
    collect(root)
