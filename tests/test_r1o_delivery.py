"""Exercise a private, pinned transport using only synthetic files and loopback."""
from hashlib import sha256
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
import gzip
import importlib
import json

import pytest


@pytest.fixture
def delivery(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/'scripts'))
    return importlib.import_module('r1o_delivery')


@pytest.fixture
def fixture(delivery,tmp_path):
    site=tmp_path/'site'
    site.mkdir()
    raw=b'<html>abc</html>'*512
    for path,data in [('index.html',raw),('directory/copy.html',raw),('api/data.json',b'{}'),
                      ('materials_ktx2_2k/omit.ktx2',b'omit'),('data/station.json.gz',gzip.compress(b'{}'))]:
        (site/path).parent.mkdir(parents=True,exist_ok=True)
        (site/path).write_bytes(data)
    dest=tmp_path/'dest'
    pin=delivery.build(site,dest)
    return site,dest,pin


@pytest.fixture
def live(delivery,fixture):
    site,dest,pin=fixture
    before=Path.cwd()
    srv=delivery.server(dest,pin)
    thread=Thread(target=srv.serve_forever,kwargs={'poll_interval':.01},daemon=True)
    thread.start()
    def get(path='/',method='GET',**headers):
        con=HTTPConnection(*srv.server_address,timeout=4)
        try:
            con.request(method,path,headers=headers)
            resp=con.getresponse()
            return resp.status,dict(resp.getheaders()),resp.read()
        finally:con.close()
    try:
        assert srv.server_address[0]=='127.0.0.1'
        yield get
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join()
        assert Path.cwd()==before


def test_duplicate_and_rebuild(delivery,fixture,tmp_path):
    site,dest,pin=fixture
    raw=(dest/'manifest.json').read_bytes()
    assert sha256(raw).hexdigest()==pin
    m=json.loads(raw)
    assert len(m['files'])==4 and len(list((dest/'blobs').iterdir()))==3
    assert m['files']['index.html']==m['files']['directory/copy.html']
    assert delivery.build(site,tmp_path/'again')==pin
    assert (site/'materials_ktx2_2k/omit.ktx2').read_bytes()==b'omit'
    with pytest.raises(ValueError):delivery.server(dest,'0'*64)
    with pytest.raises(ValueError):delivery.build(site,dest)
    with pytest.raises(ValueError):delivery.build(site,site/'inside')


def test_identity_gzip_headers(live,fixture):
    site,_,_=fixture
    assert live('/?review=charlotte_st')[2]==(site/'index.html').read_bytes()
    code,h,body=live('/index.html',**{'Accept-Encoding':'gzip, br'})
    assert code==200 and h['Content-Encoding']=='gzip'
    assert len(body)==int(h['Content-Length']) and gzip.decompress(body)==(site/'index.html').read_bytes()
    assert 'no-cache' in h['Cache-Control'] and h['Vary']=='Accept-Encoding'
    assert live('/index.html','HEAD',**{'Accept-Encoding':'gzip'})[1]['Content-Length']==h['Content-Length']
    assert live('/index.html','HEAD')[2]==b''
    assert live('/',**{'Accept-Encoding':'gzip','If-None-Match':h['ETag']})[0]==304
    assert live('/',**{'Accept-Encoding':'gzip;q=0, *;q=1','If-None-Match':h['ETag']})[0]==200
    assert live('/data/station.json.gz')[2]==(site/'data/station.json.gz').read_bytes()
    assert live('/api/data.json')[1]['Content-Type'].startswith('application/json')


@pytest.mark.parametrize('query,expected',[('2-4',b'tml'),('8190-',b'l>'),('-3',b'ml>')])
def test_range(live,query,expected):
    code,h,body=live('/',Range='bytes='+query,**{'Accept-Encoding':'gzip'})
    assert code==206 and body==expected and h['Content-Range'].endswith('/8192')
    assert 'Content-Encoding' not in h and int(h['Content-Length'])==len(body)
    assert live('/','HEAD',Range='bytes='+query)[0::2]==(206,b'')
    assert live('/',Range='bytes=0-7',**{'If-Range':'"stale"'})[0]==200


def test_misses_and_unsafe_requests(live):
    for query in ['99999-','12-3','-0','1-3,6-8','-']:
        code,h,b=live('/',Range='bytes='+query)
        assert code==416 and h['Content-Range']=='bytes */8192' and not b
    for path in ['/does-not-exist','/manifest.json','/materials_ktx2_2k/omit.ktx2','/%2e%2e/index.html',
                 '/directory/../index.html','//index.html','/directory%2Fcopy.html']:
        assert live(path)[0]==404
    for headers in [{'Origin':'https://example.invalid'},{'Host':'example.invalid'},{'Sec-Fetch-Site':'cross-site'}]:
        assert live('/',**headers)[0]==403


@pytest.mark.parametrize('target',['body','manifest','link'])
def test_fail_closed_after_start(live,fixture,target,tmp_path):
    _,dest,_=fixture
    etag=live('/')[1]['ETag']
    path=dest/'manifest.json'
    if target!='manifest':path=dest/'blobs'/json.loads(path.read_text())['files']['index.html']['blob']
    if target=='link':
        path.rename(tmp_path/'moved')
        path.symlink_to(tmp_path/'moved')
    else:path.write_bytes(b'bad bytes')
    assert live('/',**{'If-None-Match':etag})[0]==500
    assert live('/','HEAD')[0]==500


def test_bad_input(delivery,tmp_path):
    site=tmp_path/'site'
    site.mkdir()
    (site/'index.html').write_bytes(b'hello')
    (site/'link').symlink_to('index.html')
    with pytest.raises(ValueError):delivery.build(site,tmp_path/'out')


@pytest.mark.parametrize('fault',['traversal','wrong-length','public','path','compressed-append'])
def test_malformed_manifest_before_bind(delivery,fixture,fault):
    """Even a matching manifest pin cannot authorize malformed entries."""
    _,dest,_=fixture
    path=dest/'manifest.json'
    doc=json.loads(path.read_bytes())
    row=doc['files']['index.html']
    if fault=='traversal':
        doc['files']['directory/../copy.html']=row
    elif fault=='wrong-length':
        row['bytes']+=1
    elif fault=='public':
        doc['public']=True
    elif fault=='path':
        row['blob']='../manifest.json'
    else:
        content=(dest/'blobs'/row['blob']).read_bytes()+gzip.compress(b'append')
        row['blob']=sha256(content).hexdigest()
        row['stored']=len(content)
        (dest/'blobs'/row['blob']).write_bytes(content)
    manifest=delivery.encode(doc)
    path.write_bytes(manifest)
    with pytest.raises(ValueError):
        delivery.verify(dest,sha256(manifest).hexdigest())
