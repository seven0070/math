import os,subprocess,threading,json,tempfile,unittest,shutil
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
import bridge
class Fixture(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        doc=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.docs.append(doc)
        n=(len(self.server.docs)-1)%5+1
        self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers()
        def send(delta,finish=None):
            chunk=dict(id='chatcmpl-test',object='chat.completion.chunk',created=100,model='localtest',choices=[dict(index=0,delta=delta,finish_reason=finish)])
            self.wfile.write(('data: '+json.dumps(chunk)+'\n\n').encode())
        send({'role':'assistant'})
        if n<=4:
            path=['artifact.md','outputs/.plans/probe-review-plan.md','outputs/.drafts/probe-review-evidence.md','outputs/probe-review.md'][n-1]
            name,args=('read',{'path':path}) if n==1 else ('write',{'path':path,'content':'# Synthetic tool test only\n'})
            send({'tool_calls':[{'index':0,'type':'function','id':'call_'+str(n),'function':{'name':name,'arguments':json.dumps(args)}}]})
            send({},'tool_calls')
        else:
            send({'content':'Synthetic tool test only'});send({},'stop')
        self.wfile.write(b'data: [DONE]\n\n')
class BridgeTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
    def test_audit(self):
        obj=bridge.evidence10.audit()
        self.assertEqual([p['shape'] for p in obj['paths']],list('ABBA'))
        self.assertEqual(obj['exceptions'],[339])
    def test_tamper(self):
        for name in ('classification.json','outcomes9.csv'):shutil.copyfile(bridge.ROOT/name,self.folder/name)
        p=self.folder/'outcomes9.csv'
        p.write_text(bridge.read(p).replace('339,F,','339,X,'))
        with self.assertRaises(ValueError):bridge.evidence10.audit(self.folder)
    @unittest.skipUnless(shutil.which('node'),'Node needed for Feynman')
    def test_extractor(self):
        w=bridge.prepare(self.folder)
        self.assertEqual(json.loads(bridge.read(w/'notes/sections.json'))['missing'],[])
        self.assertIn('roles/08.md',bridge.read(w/'AGENTS.md'))
        self.assertIn('roles/04.md',bridge.read(w/'AGENTS.md'))
        self.assertEqual(len(list((w/'roles').glob('*.md'))),10)
        x=bridge.extract('## Findings\n\nAn observed value.')
        self.assertIn('results',x['sections']['selected'])
        self.assertIn('limitations',x['sections']['missing'])
    @unittest.skipUnless(shutil.which('node'),'Node needed for Feynman')
    def test_collect(self):
        w=bridge.prepare(self.folder)
        bridge.put(w/'outputs/local.md','Review')
        self.assertTrue(bridge.index(w,'lit')['missing'])
        bridge.put(w/'outputs/local.provenance.md','Source log')
        self.assertFalse(bridge.index(w,'lit')['missing'])
        bridge.put(w/'artifact.md','changed')
        self.assertIn('changed input artifact.md',bridge.index(w,'lit')['missing'])
    @unittest.skipUnless(os.getenv('RENAISSANCE_TEST_FEYNMAN')=='1','Enable pinned CLI with RENAISSANCE_TEST_FEYNMAN=1')
    def test_cli(self):
        with HTTPServer(('127.0.0.1',0),Fixture) as s:
            s.docs=[];threading.Thread(target=s.serve_forever,daemon=True).start()
            home=self.folder/'home'
            bridge.dump(home/'.feynman/agent/models.json',dict(providers={'localprobe':dict(baseUrl=f'http://127.0.0.1:{s.server_port}/v1',api='openai-completions',apiKey='mock',models=[dict(id='localtest',contextWindow=128000)])}))
            env=dict(HOME=str(home),FEYNMAN_HOME=str(home),NO_PROXY='localhost,127.0.0.1',FEYNMAN_TELEMETRY='off',PI_SKIP_VERSION_CHECK='1')
            from unittest.mock import patch
            with patch.dict(os.environ,env):
                w=bridge.prepare(self.folder)
                record=bridge.run(w,'review','localprobe/localtest')
            s.shutdown()
            self.assertEqual(record['missing'],[])
            self.assertEqual(len(s.docs),5)
            self.assertIn('review-evidence.md',str(s.docs[0]['messages'][-1]))
            self.assertIn('Shape F refutes',str(s.docs[1]['messages'][-1]))
            self.assertIn('roles/08.md',str(s.docs[0]['messages']))
            self.assertEqual(len(record['files']),3)
    @unittest.skipUnless(shutil.which('node'),'Node needed for Feynman')
    def test_dashboard_prepare(self):
        import dashboard as ui,urllib.request as req,urllib.parse as parse
        from unittest.mock import patch
        with patch.object(ui,'HOME',self.folder),ui.ThreadingHTTPServer(('127.0.0.1',0),ui.UI) as srv:
            threading.Thread(target=srv.serve_forever,daemon=True).start()
            payload=parse.urlencode(dict(job='prepare10',token=ui.TOKEN,case=bridge.read(bridge.ROOT/'project8.json'),paper='## Results\n\nUnverified </script> data.')).encode()
            page=req.urlopen(f'http://127.0.0.1:{srv.server_port}/start',payload).read().decode()
            self.assertIn('Prepared locally',page)
            desk=bridge.read(next(self.folder.glob('feynman/study-*/EvidenceDesk.html')))
            self.assertNotIn('Unverified </script>',desk)
            self.assertNotIn('An offline test of Feynman',desk)
            srv.shutdown()
