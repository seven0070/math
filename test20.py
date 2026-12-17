import unittest,os,tempfile,json,threading
from http.server import BaseHTTPRequestHandler,HTTPServer
from unittest.mock import patch
from pathlib import Path
import research20 as t,finite20 as f

class Institute(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        env=patch.dict(os.environ,{'RENAISSANCE_MODEL':'stub'},clear=True)
        env.start()
        self.addCleanup(env.stop)
    def test_full_domain(self):
        a,b=f.split()
        self.assertEqual((len(a),len(b),len(set(a+b))),(96,60,156))
        for m in a+b:self.assertTrue(f.verify(m,f.certificate(m),f.enumerate_all(m)))
        self.assertEqual(f.enumerate_all(0),729)
        self.assertEqual(f.enumerate_all(32767),0)
        self.assertFalse(f.verify(0,[0,0,0],729))
    def test_peer_rotation(self):
        for i in t.IDS:self.assertEqual({t.target(i,r) for r in range(1,10)},set(t.IDS)-{i})
    @patch('institute.call')
    def test_permissions(self,call):
        for args in [(1,False),(2,True),(0,True)]:
            with self.assertRaises(ValueError):t.run(self.folder,'endpoint',*args)
        call.assert_not_called()
    @patch('institute.call')
    def test_resume(self,call):
        call.side_effect=['bad']*7+[OSError()]+['bad']*13
        with self.assertRaises(OSError):t.run(self.folder,'endpoint',send=True)
        self.assertEqual(t.snapshot(self.folder,'endpoint')['pending'],7)
        with patch.dict(os.environ,RENAISSANCE_MODEL_1='other'):
            with self.assertRaises(ValueError):t.run(self.folder,'endpoint',send=True)
        t.run(self.folder,'endpoint',send=True)
        self.assertEqual(call.call_count,21)
        self.assertIsNone(t.snapshot(self.folder,'endpoint')['rounds'][0]['cards'][0]['prediction'])
    def test_continuous(self):
        flag=self.folder/'STOP20'
        with patch('time.sleep',side_effect=lambda _:flag.touch()):
            t.run(self.folder,'local',0)
        self.assertEqual(len(t.snapshot(self.folder,'local')['rounds']),1)
        flag.unlink()
        t.run(self.folder,'local')
        self.assertEqual(len(t.snapshot(self.folder,'local')['rounds']),2)
    def test_replay(self):
        with patch('builtins.print'):t.run(self.folder,'local',60)
        x=t.snapshot(self.folder,'local')
        self.assertEqual(sum(c['prediction']==c['exact'] for r in x['rounds'] for c in r['cards']),291)
        self.assertEqual(t.render(self.folder,'local'),(t.ROOT/'Institute20.html').read_text())
    def test_corruption(self):
        t.run(self.folder,'local')
        with t.journal(self.folder) as db:
            v=t.get(db,'local',1,'result')[1]
            v['exact']+=1
            with db:db.execute("update notes set data=? where i=1 and phase='result'",(json.dumps(v),))
        with self.assertRaises(ValueError):t.snapshot(self.folder,'local')
    def test_ten_routes(self):
        docs=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                d=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                docs.append((self.path,d['model'],json.loads(d['messages'][1]['content'])))
                raw=json.dumps(dict(count=0,work='</script><script>mockOnly()'))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(dict(choices=[dict(message=dict(content=raw))])).encode())
        with HTTPServer(('127.0.0.1',0),Handler) as s:
            threading.Thread(target=s.serve_forever,daemon=True).start()
            try:
                for i in t.IDS:
                    os.environ[f'RENAISSANCE_URL_{i}']=f'http://127.0.0.1:{s.server_port}/{i}'
                    os.environ[f'RENAISSANCE_MODEL_{i}']=f'test{i}'
                for _ in range(2):t.run(self.folder,'endpoint',send=True)
            finally:s.shutdown()
        self.assertEqual(len(docs),40)
        for j,(path,model,data) in enumerate(docs):
            self.assertEqual((path,model),('/'+str(j%10+1),'test'+str(j%10+1)))
            self.assertEqual(len(data['prior_checked_results']),j//20)
            self.assertEqual(data['peer'] is None,j%20<10)
        self.assertNotIn('<script>mockOnly()',t.render(self.folder,'endpoint'))
