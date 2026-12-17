import os,sys,threading,subprocess,tempfile,json,unittest
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
import lab
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_POST(self):
        self.server.calls.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
        n=len(self.server.calls)
        if n==3:
            self.send_error(503)
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(dict(choices=[dict(message=dict(content=f'answer-{n}!'))])).encode())
class Tests(unittest.TestCase):
    def test_graphs(self):
        self.assertIn('|5|1024|376|958|0|',lab.run())
        self.assertTrue(lab.two(3,[(0,1),(1,2)]))
        self.assertFalse(lab.two(4,[(1,2),(2,3),(3,1)]))
    def test_engine(self):
        with tempfile.TemporaryDirectory() as d, HTTPServer(('127.0.0.1',0),Handler) as server:
            server.calls=[]
            threading.Thread(target=server.serve_forever,daemon=True).start()
            def run(*args,fail=False):
                env=dict(os.environ,RENAISSANCE_KEY='',RENAISSANCE_URL=f'http://127.0.0.1:{server.server_port}/v1/chat/completions',RENAISSANCE_HOME=d,RENAISSANCE_MODEL='mock',RENAISSANCE_MODEL_2='second')
                r=subprocess.run([sys.executable,str(Path(__file__).with_name('institute.py')),*args],env=env,capture_output=True,text=True)
                self.assertEqual(r.returncode, int(fail),r.stderr)
                return r.stdout
            run('demo')
            self.assertEqual(len(server.calls),0)
            run('run',fail=True)
            self.assertIn('partial',run('list'))
            run('resume','2')
            self.assertEqual(len(server.calls),22)
            self.assertIn('answer-22!',run('show','2'))
            self.assertEqual(server.calls[1]['model'],'second')
            self.assertNotIn('answer-1!',str(server.calls[1:11]))
            self.assertIn('answer-2!',str(server.calls[11]))
            run('run','--parent','2','--members','1,2','--question','Explain')
            self.assertIn('answer-22!',str(server.calls[22]))
            self.assertEqual(len(server.calls),27)
            run('resume','3')
            self.assertEqual(len(server.calls),27)
            run('run','--members','1,2','--sources','--rounds','2','--question','Assess parity')
            self.assertEqual(len(server.calls),37)
            self.assertIn('01-note.txt',str(server.calls[32]))
            self.assertIn('answer-28!',str(server.calls[32]))
            self.assertNotIn('answer-29!',str(server.calls[32]))
            self.assertIn('answer-29!',str(server.calls[33]))
            self.assertNotIn('answer-28!',str(server.calls[33]))
            server.shutdown()
    def test_dashboard(self):
        import dashboard as ui,urllib.request as req,urllib.parse as parse,urllib.error as err
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{'RENAISSANCE_HOME':d}),patch.object(ui,'HOME',Path(d)),ui.ThreadingHTTPServer(('127.0.0.1',0),ui.UI) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            url=f'http://127.0.0.1:{server.server_port}/'
            self.assertIn('Gather the researchers',req.urlopen(url).read().decode())
            with self.assertRaises(err.HTTPError) as exc: req.urlopen(url+'start',b'job=demo')
            self.assertEqual(exc.exception.code,403)
            req.urlopen(url+'start',parse.urlencode(dict(job='demo',token=ui.TOKEN)).encode()).read()
            self.assertTrue(ui.LOCK.acquire(timeout=10))
            ui.LOCK.release()
            report=req.urlopen(url+'?id=1').read().decode()
            self.assertIn('66 distinct graphs',report)
            self.assertEqual(report.count('<blockquote>'),10)
            self.assertNotIn(ui.TOKEN,ui.page(offline=True))
            server.shutdown()
if __name__=='__main__': unittest.main()
