"""Serve only the pinned private HTML, on the current device, using Python 3."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from hashlib import sha256
from pathlib import Path
from argparse import ArgumentParser
import json


def serve(reader,receipt):
    body=reader.read_bytes()
    reviewed=json.loads(receipt.read_bytes())
    if (reviewed['html']!=sha256(body).hexdigest() or reviewed['draft']
            or not reviewed['passed'] or reviewed['errors']):
        raise ValueError('Expected the verified private reader')

    class Reader(BaseHTTPRequestHandler):
        def do_GET(self):
            host='127.0.0.1:'+str(self.server.server_port)
            if self.headers.get('Host')!=host:
                self.send_error(403)
                return
            if self.path!='/':
                self.send_response(204 if self.path=='/favicon.ico' else 404)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Content-Security-Policy',
                "default-src 'none'; img-src data: blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self,*args):
            pass

    return ThreadingHTTPServer(('127.0.0.1',0),Reader)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('reader',nargs='?',type=Path)
    edition=parser.add_mutually_exclusive_group()
    edition.add_argument('--survey',action='store_true')
    edition.add_argument('--pilots',action='store_true')
    edition.add_argument('--blocks',action='store_true')
    edition.add_argument('--twenty',action='store_true')
    edition.add_argument('--atlas',action='store_true')
    edition.add_argument('--pairs',action='store_true')
    edition.add_argument('--five',action='store_true')
    parser.add_argument('--receipt',type=Path)
    args=parser.parse_args()
    page,proof=('ChronoNYC-Phases.html','phase-views.json')
    if args.survey:
        page,proof=('ChronoNYC-Survey.html','early-views.json')
    elif args.pilots:
        page,proof=('Four-pilots.html','early-pilots.json')
    elif args.blocks:
        page,proof=('ChronoNYC-Blocks.html','block-views.json')
    elif args.twenty:
        page,proof=('Twenty-blocks.html','block-pocket-ui.json')
    elif args.atlas:
        page,proof=('City-atlas.html','sheets-views.json')
    elif args.pairs:
        page,proof=('Map-pairs.html','sheets-pocket.json')
    elif args.five:
        page,proof=('Five-boroughs.html','sheets-quick.json')
    reader=args.reader or Path(page)
    receipt=args.receipt or Path('research/citywide')/proof
    with serve(reader,receipt) as http:
        print('Open this address on this device. Press Ctrl+C to close the reader.',flush=True)
        print(f'http://127.0.0.1:{http.server_port}/',flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
