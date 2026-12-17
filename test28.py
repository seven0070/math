from pathlib import Path
import hashlib,json,unittest
import algebra28 as a
P=a.ROOT/'Studio28'
class Algebra(unittest.TestCase):
    def test_benchmark(self):
        items=a.benchmark()
        self.assertEqual(len(items),20)
        self.assertEqual(len({r['reviewer'] for r in items}),10)
        for n,r in enumerate(items):
            self.assertEqual(r['valid'],n%2==0)
            if n%2:self.assertEqual(r['witness'],1+(n//2)%3)
    def test_grammar(self):
        for formula in ['__import__("os")','x/2','y','x^0','x**1000','2**8','(x^8)^2','x.attr','x[x]','x+1.2','True','x'*161]:
            with self.assertRaises(ValueError):a.check(formula,'0')
    def test_domain(self):
        self.assertTrue(a.check('(-x)^2','x*x')['valid'])
        self.assertTrue(a.check('13-9','4')['valid'])
        self.assertEqual(a.check('x*(x-1)*(x-2)','0')['witness'],3)
        self.assertEqual(a.check('1','0')['witness'],0)
    def test_receipt(self):
        data=json.loads((P/'results.json').read_text())
        self.assertEqual(data['rows'],a.benchmark())
        self.assertEqual(data['receipt']['verified'],20)
        self.assertEqual(data['receipt']['sha256'],hashlib.sha256((P/'Seminar.lean').read_bytes()).hexdigest())
        self.assertEqual(a.source(data['rows']),(P/'Seminar.lean').read_text())
        self.assertEqual(a.render(data),(P/'ProofStudio.html').read_text())
    def test_notebooks(self):
        people=a.resources()
        self.assertEqual(len(people),10)
        for i in range(10):
            f=P/f'Terminal{i+1:02}.ipynb'
            cells=json.loads(f.read_text())['cells']
            self.assertEqual([''.join(c['source']) for c in cells],[c['source'] for c in a.notebook(i,a.benchmark(),people)['cells']])
            outs=[''.join(o['text']) for c in cells for o in c.get('outputs',[])]
            self.assertEqual(len(outs),2)
            self.assertTrue(outs[0].startswith('Residual 0\n'))
            self.assertFalse(outs[1].startswith('Residual 0\n'))
