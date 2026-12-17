import unittest,tempfile,os,json
from pathlib import Path
from unittest.mock import patch
import lessons,institute
class Review(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.h=Path(temp.name)
        env=patch.dict(os.environ,RENAISSANCE_HOME=temp.name,RENAISSANCE_MAX_REQUESTS='21')
        env.start()
        self.addCleanup(env.stop)
        self.item=dict(member=1,topic='graph',claim='bad claim',correction='test correction',evidence='example evidence',state='approved')
    def decision(self,target):
        row=lessons.records(self.h)[0]
        lessons.decide(self.h,row['id'],row['seq'],target,'manual review')
    def test_import(self):
        with self.assertRaises(ValueError): lessons.submit(self.h,[self.item,{}])
        self.assertEqual(lessons.records(self.h),[])
        self.assertEqual(lessons.submit(self.h,[self.item,self.item]),1)
        self.assertEqual(lessons.pick(self.h,[1],'graph'),{'1':[]})
        self.decision('rejected')
        with self.assertRaises(ValueError): lessons.decide(self.h,1,1,'approved','stale')
        self.decision('pending')
        self.decision('approved')
        self.assertEqual(lessons.pick(self.h,[1,2],'graph'),{'1':[1],'2':[]})
        self.assertEqual(lessons.pick(self.h,[1],'chemistry'),{'1':[]})
        self.assertEqual(len(lessons.records(self.h)[0]['history']),4)
    def test_resume(self):
        lessons.submit(self.h,[self.item])
        self.decision('approved')
        args=['run','--model','mock','--members','1,2','--question','graph']
        with patch('institute.call',return_value='dummy') as c:
            institute.main(args)
            self.assertNotIn('test correction',str(c.call_args_list))
        with patch('institute.call',side_effect=['dummy',ValueError('stop')]) as c:
            with self.assertRaises(ValueError):institute.main(args+['--lessons'])
            self.assertIn('test correction',str(c.call_args_list[0]))
            self.assertNotIn('bad claim',str(c.call_args_list[0]))
            self.assertNotIn('test correction',str(c.call_args_list[1]))
        self.decision('retired')
        with patch('institute.call',return_value='dummy') as c:
            institute.main(['resume','2'])
            self.assertNotIn('test correction',str(c.call_args_list))
        self.assertIn('review event 2',(self.h/'session-2.md').read_text())
    def test_web(self):
        import dashboard as ui,urllib.request as req,urllib.parse as parse,threading
        with patch.object(ui,'HOME',self.h),ui.ThreadingHTTPServer(('127.0.0.1',0),ui.UI) as srv:
            threading.Thread(target=srv.serve_forever,daemon=True).start()
            def post(**data):
                url=f'http://127.0.0.1:{srv.server_port}/start'
                return req.urlopen(url,parse.urlencode(dict(data,token=ui.TOKEN)).encode()).read().decode()
            self.assertIn('#1 · pending',post(job='import',batch=json.dumps([self.item])))
            self.assertIn('#1 · approved',post(job='decide',item=1,seq=1,state='approved',note='checked'))
            srv.shutdown()
