import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from app import create_server

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.server=create_server(0,Path(self.tmp.name)/'test.db')
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f'http://127.0.0.1:{self.server.server_address[1]}'
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def request(self,path,body=None,method='GET',headers=None):
        data=None if body is None else json.dumps(body).encode()
        req=Request(self.base+path,data=data,method=method,headers={'Content-Type':'application/json',**(headers or {})})
        with urlopen(req,timeout=3) as resp:return json.load(resp)
    def test_full_workflow(self):
        demo=self.request('/api/demo')
        report=self.request('/api/analyze',{**demo,'title':'Demo','save':True},'POST')
        self.assertGreater(report['result']['score'],0)
        saved=self.request('/api/reports');self.assertEqual(saved,[report])
        self.assertNotIn('resume',saved[0]);self.assertNotIn('job',saved[0])
        self.request('/api/reports/'+str(report['id']),method='DELETE')
        self.assertEqual(self.request('/api/reports'),[])
    def test_no_save(self):
        demo=self.request('/api/demo');r=self.request('/api/analyze',{**demo,'save':False},'POST')
        self.assertNotIn('id',r);self.assertEqual(self.request('/api/reports'),[])
    def test_invalid(self):
        with self.assertRaises(HTTPError) as cm:self.request('/api/analyze',{'resume':'short','job':'short'},'POST')
        self.assertEqual(cm.exception.code,400)
    def test_foreign_origin(self):
        with self.assertRaises(HTTPError) as cm:self.request('/api/reports',headers={'Origin':'https://evil.example'})
        self.assertEqual(cm.exception.code,403)
    def test_static(self):
        with urlopen(self.base,timeout=3) as resp:self.assertIn(b'SkillMatch',resp.read())
