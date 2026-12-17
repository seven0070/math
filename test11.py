from pathlib import Path
import unittest,os,tempfile,json,threading,shutil
from http.server import HTTPServer
from fractions import Fraction
from unittest.mock import patch
import branches,collective as c,bridge
from test10 import Fixture

class Team(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.f=Path(t.name)
    def test_math(self):
        self.assertEqual(branches.study(),{'cases':41356,'equal':3888,'different':37468,'mixed_equal':1962})
        self.assertEqual(branches.evaluate((1,2,3),(1,0,2))[:2],(Fraction(5,9),Fraction(1,2)))
        with self.assertRaises(ValueError):branches.evaluate((0,3),(0,1))
    @unittest.skipUnless(shutil.which('node'),'Requires Node')
    def test_library(self):
        p=self.f/'texts';p.mkdir()
        for x in ['a.md','b.txt']:(p/x).write_text('## Results\n\nA tiny study.')
        (p/'x.py').write_text('excluded')
        a,b=c.ingest(self.f,p,2)
        self.assertEqual(a,b)
        self.assertEqual(len(c.documents(self.f,2)),1)
        self.assertEqual(c.documents(self.f,3),[])
        with self.assertRaises(ValueError):c.lookup(self.f,a,1)
        with self.assertRaises(ValueError):c.build(self.f,a)
        with self.assertRaises(ValueError):c.add(self.f,[('ok','present'),('missing','')])
        self.assertEqual(c.documents(self.f),[])
    @unittest.skipUnless(shutil.which('node'),'Requires Node')
    def test_merge(self):
        key=c.add(self.f,[('Sample',branches.paper(branches.study()))])[0]
        rows=c.examples(c.lookup(self.f,key))
        self.assertEqual(len(rows),10)
        packet=dict(format='renaissance11',source=key,cards=[dict(r,decision='Keep') for r in rows])
        with self.assertRaises(ValueError):c.import_notes(self.f,dict(packet,cards=packet['cards']+[dict(packet['cards'][0],quote='Fabrication')]))
        self.assertFalse(c.records(self.f,key))
        self.assertEqual(c.import_notes(self.f,packet),10)
        self.assertEqual(c.import_notes(self.f,packet),0)
        self.assertEqual(c.import_notes(self.f,dict(packet,cards=[dict(packet['cards'][0],decision='Dispute')])),1)
        self.assertEqual(len(c.records(self.f,key)),11)
        self.assertNotIn('TEAM11_DATA',bridge.read(c.export(self.f,key)))
        w=c.workspace(self.f,key,1,True)
        self.assertEqual(len(json.loads(bridge.read(w/'notes/discussion.json'))),11)
    @unittest.skipUnless(shutil.which('node'),'Requires Node')
    def test_shelves(self):
        key=c.seed(self.f)
        studies=c.build(self.f,key)
        self.assertEqual(len({p.parent for p in studies}),10)
        for i,w in enumerate(studies,1):
            self.assertEqual(bridge.sha(w/'artifact.md'),key)
            self.assertEqual(len(c.documents(self.f,i)),2)
            p=json.loads(bridge.read(w/'project.json'))
            self.assertEqual(p['lead'],i)
            self.assertNotEqual(p['reviewer'],i)
            self.assertFalse((w/'notes/discussion.json').exists())
    @unittest.skipUnless(os.getenv('RENAISSANCE_TEST_FEYNMAN')=='1','Needs Feynman CLI')
    def test_pair(self):
        key=c.add(self.f,[('Sample',branches.paper(branches.study()))])[0]
        with HTTPServer(('127.0.0.1',0),Fixture) as srv:
            srv.docs=[]
            threading.Thread(target=srv.serve_forever,daemon=True).start()
            home=self.f/'testhome'
            bridge.dump(home/'.feynman/agent/models.json',dict(providers={'localprobe':dict(baseUrl=f'http://127.0.0.1:{srv.server_port}/v1',api='openai-completions',apiKey='mock',models=[dict(id='localtest',contextWindow=128000)])}))
            with patch.dict(os.environ,HOME=str(home),FEYNMAN_HOME=str(home),NO_PROXY='localhost,127.0.0.1'):
                folder=c.paired(self.f,key,8,'localprobe/localtest')
            srv.shutdown()
            row=json.loads(bridge.read(folder/'record.json'))
            self.assertEqual([a['member'] for a in row['passes']],[8,4])
            self.assertEqual(len(srv.docs),10)
            self.assertIn('Second pass.',str(srv.docs[5]['messages']))
            self.assertEqual(bridge.read(self.f/row['passes'][1]['study']/'notes/first-review.md'),bridge.read(folder/'08-review.md'))
    @unittest.skipUnless(shutil.which('node'),'Requires Node')
    def test_dashboard(self):
        import dashboard as ui,urllib.request as req,urllib.parse as parse
        with patch.object(ui,'HOME',self.f),ui.ThreadingHTTPServer(('127.0.0.1',0),ui.UI) as srv:
            threading.Thread(target=srv.serve_forever,daemon=True).start()
            def post(**args):
                data=parse.urlencode(dict(args,token=ui.TOKEN)).encode()
                return req.urlopen(f'http://127.0.0.1:{srv.server_port}/start',data).read().decode()
            self.assertIn('Added to shelf',post(job='room_doc',owner=0,title='Study',text='## Results\n\nQuoted text'))
            key=c.ident('## Results\n\nQuoted text')
            self.assertIn('Roundtable-',post(job='room_desk',key=key))
            record=dict(member=1,claim='claim',quote='Quoted text',analysis='analysis',challenge='challenge',decision='Keep')
            self.assertIn('New journal entries · 1',post(job='room_import',packet=json.dumps(dict(format='renaissance11',source=key,cards=[record]))))
            srv.shutdown()
