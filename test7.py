from pathlib import Path
import json,itertools,unittest,subprocess,tempfile,shutil,sys
from unittest.mock import patch
import projects,institute,seven
class Research(unittest.TestCase):
    def test_counts(self):
        record=json.loads(Path('seven.json').read_text())
        self.assertEqual(seven.run(),record)
        a,b,c,d=[record[k] for k in ['three_colorable','four_clique','exceptions_with_wheel','exceptions_without_wheel']]
        self.assertEqual(a+b+c+d,2**21)
        self.assertEqual((a,b,c,d),(1457047,610555,20160,9390))
    @unittest.skipUnless(shutil.which('g++'),'optional C++ compiler')
    def test_independent(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'verify'
            subprocess.run(['g++','-std=c++17','-O2','verify7.cpp','-o',out],check=True)
            self.assertEqual(subprocess.check_output([out]).split(),[b'1457047',b'610555',b'20160',b'9390'])
    def test_witness(self):
        edges=json.loads(Path('seven.json').read_text())['witness']
        def count(e):return sum(all(c[a-1]!=c[b-1] for a,b in e) for c in itertools.product(range(3),repeat=7))
        self.assertEqual(count(edges),0)
        self.assertEqual(sorted(count([e for e in edges if e!=d]) for d in edges),[6]*9+[18]*3)
        self.assertLess(max(sum(v in e for e in edges) for v in range(1,8)),5)
        self.assertFalse(any(all(list(edge) in edges for edge in itertools.combinations(t,2)) for t in itertools.combinations(range(1,8),4)))
    def test_projects(self):
        p=json.loads(Path('project7.json').read_text())
        self.assertIn('Euler',projects.brief(p))
        for bad in [dict(p,evidence=''),dict(p,lead=7),dict(p,next='')]:
            with self.assertRaises(ValueError): projects.validate(bad)
        with patch.object(sys,'argv',['projects.py','project7.json','--send','--model','mock']),patch.object(institute,'main') as mock:
            projects.main()
            self.assertEqual(mock.call_args.args[0][2],'9,7')
    def test_roster(self):
        m=json.loads(Path('methods.json').read_text())
        self.assertEqual(len(m),10)
        self.assertEqual(sorted(x['reviewer'] for x in m.values()),list(range(1,11)))
        for i,x in m.items():
            self.assertNotEqual(int(i),x['reviewer'])
            self.assertIn(x['plan'],institute.profiles()[int(i)])
