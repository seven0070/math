import unittest,os,json,tempfile
from pathlib import Path
from unittest.mock import patch
import compare, institute
class Tests(unittest.TestCase):
    def test_keys(self):
        self.assertEqual([[t[1] for t in compare.cases(i)] for i in range(1,11)],[[20,56],[4,7],[4,2],[7,22],[48,384],[7,10],[10,16],[3,0],[1,4],[30,254]])
        s=compare.workbook()
        self.assertEqual(s.count('Check answer'),20)
        self.assertEqual(s.count('target="_blank"'),10)
        self.assertEqual(compare.score('{"answer":true,"explanation":"test"}',1),'invalid')
    def test_paired(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,RENAISSANCE_MAX_REQUESTS='40'),patch('compare.call',return_value='{"answer":20,"explanation":"<script>"}') as call:
            out=compare.run(list(range(1,11)),'test',3,Path(d))
            self.assertEqual(call.call_count,40)
            for a,b in zip(call.call_args_list[::2],call.call_args_list[1::2]):
                self.assertEqual(a.args[2],b.args[2])
                self.assertNotEqual(a.args[1],b.args[1])
            self.assertNotIn('<script>',(out/'review.html').read_text())
            self.assertEqual(json.loads((out/'results.json').read_text())['pairs'][0]['responses'][0]['score'],'correct')
    def test_limits(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,RENAISSANCE_HOME=d,RENAISSANCE_MAX_REQUESTS='5'),patch('institute.call',return_value='answer') as c:
            with self.assertRaises(ValueError): institute.main(['run','--rounds','2','--members','1,2','--model','mock'])
            with self.assertRaises(ValueError): compare.run([1,2],'mock',42,Path(d))
            self.assertEqual(c.call_count,0)
            institute.main(['run','--members','1,2','--model','mock'])
            self.assertEqual(c.call_count,5)
    def test_comparison_web(self):
        import dashboard as ui,urllib.request as req,urllib.parse as parse,threading
        from test import Handler,HTTPServer
        with tempfile.TemporaryDirectory() as d, HTTPServer(('127.0.0.1',0),Handler) as api,ui.ThreadingHTTPServer(('127.0.0.1',0),ui.UI) as srv,patch.dict(os.environ,RENAISSANCE_HOME=d,RENAISSANCE_KEY='',RENAISSANCE_MODEL='mock',RENAISSANCE_URL=f'http://127.0.0.1:{api.server_port}/v1/chat/completions'),patch.object(ui,'HOME',Path(d)),patch.object(ui,'model','mock'):
            api.calls=[None]*3
            for s in [api,srv]: threading.Thread(target=s.serve_forever,daemon=True).start()
            url=f'http://127.0.0.1:{srv.server_port}/'
            self.assertEqual(req.urlopen(url+'workbook').read().count(b'Check answer'),20)
            req.urlopen(url+'start',parse.urlencode(dict(job='compare',members='3',token=ui.TOKEN)).encode()).read()
            self.assertTrue(ui.LOCK.acquire(timeout=10))
            ui.LOCK.release()
            self.assertEqual(len(api.calls),7)
            report=next(Path(d).glob('comparison-*'))
            self.assertIn('2 of 2 pairs complete',req.urlopen(url+'review/'+report.name).read().decode())
            api.shutdown()
            srv.shutdown()
