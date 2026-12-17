import json,os,threading,tempfile,unittest,urllib.request,urllib.error
from pathlib import Path
from unittest.mock import patch
import dashboard,terminal13 as t

class Boards(unittest.TestCase):
    def test_standalone(self):
        self.assertEqual(t.render().strip(),Path('ChalkRoom.html').read_text(encoding='utf8').strip())
        self.assertEqual(len(t.WORK),10)
        self.assertNotIn(dashboard.TOKEN,t.render())

    def test_cli_separate(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,RENAISSANCE_HOME=d):
            for i in (6,7):
                with patch('sys.argv',['terminal13.py',str(i)]),patch('builtins.input',side_effect=['/example','/quit']),patch('builtins.print'):
                    t.main()
            for i in (6,7):
                s=(Path(d)/'boards'/f'{i:02}.txt').read_text(encoding='utf8')
                self.assertIn(t.WORK[i-1][0],s)
                self.assertNotIn(t.WORK[12-i][0],s)

    @patch('institute.call')
    def test_input(self,call):
        for i in [True,0,11,'1']:
            with self.assertRaises(ValueError):t.ask(i,'x','')
        with self.assertRaises(ValueError):t.ask(1,'','')
        with patch.dict(os.environ,RENAISSANCE_MODEL_1='mock',RENAISSANCE_MAX_REQUESTS='0'):
            with self.assertRaises(ValueError):t.ask(1,'x','')
        call.assert_not_called()

    @patch('institute.call',return_value='2 + 2\n= 4')
    def test_local_board(self,call):
        with patch.dict(os.environ,RENAISSANCE_MODEL_6='mock'),dashboard.ThreadingHTTPServer(('127.0.0.1',0),dashboard.UI) as srv:
            thread=threading.Thread(target=srv.serve_forever,daemon=True)
            thread.start()
            try:
                root=f'http://127.0.0.1:{srv.server_port}'
                with urllib.request.urlopen(root+'/boards') as r:self.assertIn(dashboard.TOKEN,r.read().decode())
                req=urllib.request.Request(root+'/board-step',json.dumps(dict(member=6,notes='local note',question='sum')).encode())
                with self.assertRaises(urllib.error.HTTPError) as err:urllib.request.urlopen(req)
                self.assertEqual(err.exception.code,403)
                call.assert_not_called()
                req.add_header('X-Board-Token',dashboard.TOKEN)
                with urllib.request.urlopen(req) as r:self.assertEqual(json.load(r)['lines'],['2 + 2','= 4'])
                self.assertEqual(call.call_args.kwargs['member'],6)
                self.assertIn('Albert Einstein',call.call_args.args[1])
                self.assertNotIn('Isaac Newton',call.call_args.args[1])
            finally:srv.shutdown();thread.join()
