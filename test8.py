import json,tempfile,unittest,shutil,subprocess,threading,urllib.request,urllib.parse
from unittest.mock import patch
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import director,atlas,dashboard as ui

class Agenda(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.f=Path(t.name)
    def test_order_and_recovery(self):
        director.seed(self.f)
        director.schedule(self.f,'orbits',100,0)
        self.assertEqual(director.run(self.f,1),['scan'])
        director.seed(self.f)
        self.assertEqual(director.one(self.f),'orbits')
        with patch.dict(director.JOBS,deletions=lambda d:1/0):
            with self.assertRaises(ZeroDivisionError):director.one(self.f)
        self.assertEqual(director.run(self.f),['deletions','check','summarize'])
        r=director.output(self.f,'summarize')
        self.assertEqual(r,json.loads(Path('classification.json').read_text()))
        self.assertEqual([x['size'] for x in r['classes'] if x['minimal']],[840,630])
        self.assertEqual(director.run(self.f),[])
        self.assertIn('Shape',atlas.render(r))
    def test_timing(self):
        director.seed(self.f)
        director.schedule(self.f,'scan',90,200)
        self.assertEqual(director.run(self.f),[])
        with patch('director.time.time',return_value=9999999999):self.assertEqual(director.one(self.f),'scan')
        with self.assertRaises(ValueError):director.schedule(self.f,'scan',90,0)
    def test_project(self):
        p=json.loads(Path('project8.json').read_text())
        k=director.submit(self.f,p,99)
        self.assertEqual(k,director.submit(self.f,p))
        director.seed(self.f)
        self.assertEqual(director.one(self.f),k)
        result=director.output(self.f,k)
        self.assertIn('Gauss',result['lead']['profile'])
        self.assertIn('Ramanujan',result['reviewer']['profile'])
        self.assertTrue(result['lead']['readings'])
        with self.assertRaises(ValueError):director.submit(self.f,dict(p,reviewer=8))
    def test_workers(self):
        director.seed(self.f)
        with ThreadPoolExecutor(max_workers=2) as pool:
            out=list(pool.map(lambda _:director.run(self.f),range(2)))
        self.assertEqual(sorted(out[0]+out[1]),sorted(director.JOBS))
    @unittest.skipUnless(shutil.which('g++'),'optional compiler')
    def test_independent_deletions(self):
        binary=self.f/'verify'
        subprocess.run(['g++','-std=c++17','-O2','verify7.cpp','-o',binary],check=True)
        rows=subprocess.check_output([binary,'details'],text=True).splitlines()
        independent=dict(tuple(map(int,r.split())) for r in rows[:-1])
        director.seed(self.f)
        director.run(self.f,2)
        expected={int(k):len(v) for k,v in director.output(self.f,'deletions').items()}
        self.assertEqual(independent,expected)
        self.assertEqual(len(expected),9390)
        self.assertEqual(sum(not n for n in independent.values()),1470)
    def test_ui(self):
        with patch.object(ui,'HOME',self.f),ui.ThreadingHTTPServer(('127.0.0.1',0),ui.UI) as srv:
            threading.Thread(target=srv.serve_forever,daemon=True).start()
            url=f'http://127.0.0.1:{srv.server_port}/'
            def post(**kv):
                return urllib.request.urlopen(url+'start',urllib.parse.urlencode(dict(token=ui.TOKEN,**kv)).encode()).read().decode()
            self.assertIn('0 of 5 complete',post(job='initialize'))
            post(job='advance',steps=5)
            self.assertTrue(ui.LOCK.acquire(timeout=12))
            ui.LOCK.release()
            self.assertIn('5 of 5 complete',urllib.request.urlopen(url).read().decode())
            self.assertIn('1,470',urllib.request.urlopen(url+'atlas').read().decode())
            srv.shutdown()
