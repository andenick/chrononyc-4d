"""Fetch each private URL by GET with compression, compare independently to unencoded files."""
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from collections import Counter
import gzip,json,sys
from trial import HERE,inventory,opt,read,d
sys.path.insert(0,str(HERE.parents[3]/'scripts'))
import r1o_delivery


def inspect(app,out):
    reach=read(out/'reach.json')
    result=dict(public=False,accepted=False)
    for layer in ['site','pack']:
        a=reach[layer+'_archive']
        total=Counter()
        inputs={k:v for k,v in inventory(app/layer).items() if not k.startswith(opt)}
        with TemporaryDirectory(dir=out) as folder:
            dest=Path(folder)/layer
            assert a['pin']==r1o_delivery.build(app/layer,dest)
            srv=r1o_delivery.server(dest,a['pin'])
            worker=Thread(target=srv.serve_forever,kwargs={'poll_interval':.01},daemon=True)
            worker.start()
            try:
                for k,expected in inputs.items():
                    conn=HTTPConnection(*srv.server_address,timeout=10)
                    try:
                        conn.request('GET','/'+k,headers={'Accept-Encoding':'gzip, deflate, br'})
                        response=conn.getresponse()
                        assert response.status==200
                        body=response.read()
                        coding=response.getheader('Content-Encoding','identity')
                        assert len(body)==int(response.getheader('Content-Length'))
                        assert response.getheader('ETag')=='"'+d(body)+'"'
                        assert (gzip.decompress(body) if coding=='gzip' else body)==expected
                        total[coding]+=1
                        total['bodies']+=len(body)
                        total['raw']+=len(expected)
                    finally:conn.close()
            finally:
                srv.shutdown()
                srv.server_close()
                worker.join()
            assert a['bodies']==total['bodies'] and a['raw']==total['raw']
            assert a['paths']==total['gzip']+total['identity']
            result[layer]=dict(**total,pin=a['pin'])
            print(layer,result[layer],flush=True)
    (out/'loopback.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))
