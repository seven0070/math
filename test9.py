import tempfile,unittest,subprocess,shutil,threading,urllib.request
from pathlib import Path
from unittest.mock import patch
from fractions import Fraction
import director,dashboard,policy_lab
class TestStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.folder=Path(cls.tmp.name)
        director.seed9(cls.folder)
        cls.completed=director.run(cls.folder,8)
        cls.data=director.output(cls.folder,'probabilities')
        cls.rows=cls.data['rows']
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_run(self):
        self.assertEqual(len(self.completed),8)
        self.assertEqual(len(self.rows),377)
        self.assertEqual(self.data['audited'],377)
        self.assertEqual(sum(r['size'] for r in self.rows),640105)
        self.assertEqual(sum(not r['agree'] for r in self.rows),153)
        self.assertEqual(sum(r['size'] for r in self.rows if not r['agree']),269060)
        self.assertEqual(sum(bool(r['name']) for r in self.rows),7)
        self.assertTrue(all(r['agree'] for r in self.rows if r['name']))
        director.seed9(self.folder)
        self.assertEqual(director.run(self.folder),[])
    def test_sequences(self):
        for key,count in [('original',4),('counter',121)]:
            i=self.data[key]
            seq=self.data['traces'][str(i)]
            self.assertEqual(len({tuple(t['sequence']) for t in seq}),count)
            self.assertEqual(sum(Fraction(t['step']) for t in seq),1)
        self.assertEqual([o['step'] for o in self.rows[self.data['original']]['distribution']],['1/2','1/2'])
        self.assertEqual([(o['step'],o['paths']) for o in self.rows[self.data['counter']]['distribution']],[('5/6','120/121'),('1/6','1/121')])
    def test_rule_generation(self):
        rules=director.output(self.folder,'conjectures')
        self.assertEqual((len(rules),sum(not r['tested'] for r in rules),sum(bool(r['failed']) for r in rules)),(41,22,15))
        for r in rules:
            if r['failed']:
                self.assertNotEqual(self.rows[r['sample']]['agree'],r['expected'])
                self.assertGreater(self.rows[r['sample']]['edge_count'],12)
    def test_dashboard(self):
        with patch.object(dashboard,'HOME',self.folder),dashboard.ThreadingHTTPServer(('127.0.0.1',0),dashboard.UI) as s:
            threading.Thread(target=s.serve_forever,daemon=True).start()
            url=f'http://127.0.0.1:{s.server_port}/'
            self.assertIn('/policy-lab',urllib.request.urlopen(url).read().decode())
            self.assertEqual(urllib.request.urlopen(url+'policy-lab').read().decode(),policy_lab.render(self.folder))
            s.shutdown()
    @unittest.skipUnless(shutil.which('g++'),'optional compiler')
    def test_labeled(self):
        exe=self.folder/'independent'
        subprocess.run(['g++','-std=c++17','-O2','verify9.cpp','-o',exe],check=True)
        total,different,minimum=subprocess.check_output([exe],text=True).split()
        self.assertEqual((total,different),('640105','269060'))
        self.assertGreater(float(minimum),0.02)
