"""Run: python app.py. A loopback-only JSON API and static UI."""
import argparse
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from skillmatch.engine import analyze
from skillmatch.storage import ReportStore

ROOT = Path(__file__).resolve().parent
MAX_BODY = 300_000
ASSETS = {'/':('index.html','text/html; charset=utf-8'), '/style.css':('style.css','text/css; charset=utf-8'), '/app.js':('app.js','text/javascript; charset=utf-8')}

class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, code, data, mime):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(data)

    def json(self, code, value):
        self.send_bytes(code,json.dumps(value,ensure_ascii=False).encode(),'application/json; charset=utf-8')

    def error(self, code, message):
        self.json(code,{'error':message})

    def local_request(self):
        port = self.server.server_address[1]
        hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
        host = self.headers.get('Host','').lower()
        origin = self.headers.get('Origin')
        if host not in hosts or (origin and origin not in {f'http://{h}' for h in hosts}):
            self.error(403,'Only same-origin local requests are allowed.')
            return False
        return True

    def do_GET(self):
        if not self.local_request(): return
        path = urlsplit(self.path).path
        if path in ASSETS:
            file,mime = ASSETS[path]
            self.send_bytes(200,(ROOT/'static'/file).read_bytes(),mime)
        elif path == '/api/reports':
            self.json(200,self.server.store.list())
        elif path == '/api/demo':
            self.json(200,{k:(ROOT/'examples'/f'{k}.txt').read_text(encoding='utf-8') for k in ('resume','job')})
        else:
            self.error(404,'Not found.')

    def do_POST(self):
        if not self.local_request(): return
        if urlsplit(self.path).path != '/api/analyze':
            return self.error(404,'Not found.')
        if self.headers.get_content_type() != 'application/json':
            return self.error(415,'Expected application/json.')
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= MAX_BODY:
                return self.error(413,'Request too large or empty.')
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict): raise ValueError
        except (ValueError, UnicodeError):
            return self.error(400,'Invalid JSON request.')
        resume, job, title = data.get('resume'),data.get('job'),data.get('title','Untitled analysis')
        if not all(isinstance(x,str) for x in (resume,job,title)):
            return self.error(400,'Text fields must be strings.')
        if not (20 <= len(resume.strip()) <= 25000 and 20 <= len(job.strip()) <= 25000):
            return self.error(400,'Each text must contain 20–25,000 characters.')
        if len(title)>100:
            return self.error(400,'Title must be at most 100 characters.')
        result = analyze(resume,job)
        record = {'title':title.strip() or 'Untitled analysis','result':result}
        if data.get('save') is True:
            record = self.server.store.save(record['title'],result)
        self.json(200,record)

    def do_DELETE(self):
        if not self.local_request(): return
        match = re.fullmatch(r'/api/reports/([1-9][0-9]{0,15})',urlsplit(self.path).path)
        if not match: return self.error(404,'Not found.')
        if self.server.store.delete(int(match[1])):
            self.json(200,{'deleted':True})
        else:
            self.error(404,'Report not found.')


def create_server(port=8000, db_path=None):
    if db_path is None:
        db_path = ROOT/'data'/'reports.sqlite3'
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True,exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.store = ReportStore(db_path)
    return server

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8000)
    parser.add_argument('--db',default=os.environ.get('SKILLMATCH_DB'))
    args=parser.parse_args()
    with create_server(args.port,args.db) as server:
        print(f'SkillMatch is running at http://127.0.0.1:{server.server_address[1]}',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: print('\nStopped.')
