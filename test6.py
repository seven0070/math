import unittest,os,tempfile,json,threading,urllib.request,urllib.parse
from pathlib import Path
from unittest.mock import patch
from http.server import HTTPServer,BaseHTTPRequestHandler
import exchange,metrics,institute,six,dashboard as ui
class Endpoint(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        self.server.log.append((self.headers.get('Authorization'),json.loads(self.rfile.read(int(self.headers['Content-Length'])))['model']))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"choices":[{"message":{"content":"42"}}]}')
class Session(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.h=Path(d.name)
        env=patch.dict(os.environ,RENAISSANCE_HOME=d.name,RENAISSANCE_MAX_REQUESTS='21')
        env.start()
        self.addCleanup(env.stop)
        self.packet=json.loads(Path(__file__).with_name('example6.json').read_text(encoding='utf8'))
    def test_graph(self):
        self.assertEqual(six.run(),dict(total=32768,three_colorable=27554,with_four_clique=5142,colorable_with_four_clique=0,exceptions=72,labeled_wheels=72,exact_match=True))
    def test_packet(self):
        with self.assertRaises(ValueError): exchange.ingest(self.h,dict(self.packet,reviews={}))
        self.assertEqual(exchange.ingest(self.h,self.packet),(1,True))
        self.assertEqual(exchange.ingest(self.h,self.packet),(1,False))
        with patch('institute.call') as mock:
            institute.main(['resume','1'])
            mock.assert_not_called()
        self.assertIn('Imported chat',(self.h/'session-1.md').read_text())
    def test_web(self):
        with patch.object(ui,'HOME',self.h),ui.ThreadingHTTPServer(('127.0.0.1',0),ui.UI) as s:
            threading.Thread(target=s.serve_forever,daemon=True).start()
            self.packet['summary']='<script>hi</script>'
            data=urllib.parse.urlencode(dict(token=ui.TOKEN,job='chat',packet=json.dumps(self.packet))).encode()
            page=urllib.request.urlopen(f'http://127.0.0.1:{s.server_port}/start',data).read().decode()
            self.assertIn('Imported chat · 1 complete',page)
            self.assertIn('&lt;script&gt;',page)
            self.assertEqual(page.count('<blockquote>'),10)
            s.shutdown()
    def test_providers(self):
        with HTTPServer(('127.0.0.1',0),Endpoint) as a,HTTPServer(('127.0.0.1',0),Endpoint) as b:
            for s in [a,b]:
                s.log=[]
                threading.Thread(target=s.serve_forever,daemon=True).start()
            with patch.dict(os.environ,RENAISSANCE_MODEL='default',RENAISSANCE_MODEL_2='other',RENAISSANCE_URL=f'http://127.0.0.1:{a.server_port}',RENAISSANCE_URL_2=f'http://127.0.0.1:{b.server_port}',RENAISSANCE_KEY='global',RENAISSANCE_KEY_2=''):
                institute.main(['run','--members','1,2','--question','check'])
                self.assertEqual(a.log,[('Bearer global','default')]*3)
                self.assertEqual(b.log,[(None,'other')]*2)
                os.environ['RENAISSANCE_KEY_2']='separate'
                institute.call('other','test','test',member=2)
                self.assertEqual(b.log[-1],('Bearer separate','other'))
            a.shutdown()
            b.shutdown()
    def test_metrics(self):
        d=self.h/'comparison-test'
        d.mkdir()
        pair=dict(name='role',answer=7,responses=[dict(role='baseline',text='invalid'),dict(role='profile',text='{"answer":7,"explanation":"test"}')])
        (d/'results.json').write_text(json.dumps(dict(model='model',pairs=[pair])))
        data,errors=metrics.aggregate(self.h)
        self.assertEqual(errors,0)
        tally=data['model','role']
        self.assertEqual((tally['pairs'],tally['only_profile'],tally['invalid'],tally['baseline']),(1,1,1,0))
