import json,math,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import assignments,evaluate12 as e,questions12 as q

class Performance(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home=Path(d.name)
        self.cfg=self.home/'settings.json'
        self.cfg.write_text('{}')
        env=patch.dict(os.environ,{'RENAISSANCE_MODELS_FILE':str(self.cfg)},clear=True)
        env.start()
        self.addCleanup(env.stop)

    def test_deck(self):
        self.assertEqual(len({x['question'] for x in q.deck()}),120)
        for j in range(12):
            n=6+j
            cap=1
            tests=0
            while cap<n:
                cap+=min(cap,1+j%3)
                tests+=1
            s=0
            for b in bin(99+13*j)[2:]:s=(2*s+int(b))%(7+j%5)
            ways=[1]+[0]*n
            for k in range(1,4+j%4):
                for i in range(k,n+1):ways[i]+=ways[i-k]
            a,b=3,0
            for _ in range(n-1):a,b=b,2*a+b
            f=lambda x:x**3-2*x
            g=math.gcd(4+2*(j%5),2*n)
            degrees=[n-2 if i<2*(1+j%3) else n-1 for i in range(n)]
            count=sum(math.comb(n,r)*(2**(n-r)-2) for r in range(1,n))
            expected=[2*(math.comb(n,2)-1-j%4),tests,s,ways[n],b,10+4*j,
                      (f(n+1)-f(n-1))//2-1,g if (2+2*(j%4))%g==0 else 0,
                      max(1,sum(d%2 for d in degrees)//2),count]
            self.assertEqual([q.question(i,j+1)['answer'] for i in range(1,11)],expected)

    def items(self,form=1):
        return e.plan([8],[1],form,'endpoint','mock')

    def test_assignments(self):
        self.cfg.write_text('{"8":{"seminar":"a","feynman":"b"}}')
        self.assertEqual(self.items()[0]['model'],'a')
        self.assertEqual(assignments.choose(8,'feynman'),'b')
        os.environ['RENAISSANCE_MODEL_8']='c'
        self.assertEqual(self.items()[0]['model'],'c')
        self.cfg.write_text('{"8":{"key":"secret"}}')
        with self.assertRaises(ValueError):assignments.config()

    @patch('institute.call')
    def test_cap(self,call):
        with self.assertRaisesRegex(ValueError,'Budget'):
            e.execute(self.home,'endpoint',self.items()*11)
        call.assert_not_called()
        self.assertFalse(e.history(self.home))

    @patch('institute.call')
    def test_resume(self,call):
        good='{"answer":28,"explanation":"twice the edge count"}'
        call.side_effect=[good,ValueError('stop'),good]
        with self.assertRaisesRegex(ValueError,'stop'):e.execute(self.home,'endpoint',self.items())
        self.assertEqual(e.history(self.home)[0]['finished'],0)
        with patch.dict(os.environ,RENAISSANCE_URL_8='https://example.org'):
            with self.assertRaisesRegex(ValueError,'Endpoint changed'):e.execute(self.home,'endpoint',tid=1)
        for _ in range(2):e.execute(self.home,'endpoint',tid=1)
        self.assertEqual(call.call_count,3)
        self.assertEqual(e.history(self.home)[0]['finished'],1)
        x,y=call.call_args_list[::2]
        self.assertEqual(x.args[2],y.args[2])
        self.assertNotEqual(x.args[1],y.args[1])
        self.assertEqual(x.kwargs,y.kwargs)

    @patch('institute.call')
    def test_demo(self,call):
        e.execute(self.home,'fixture',e.plan([8],e.ids('all'),1,'fixture'))
        call.assert_not_called()
        row=e.history(self.home)[0]
        self.assertEqual((row['kind'],row['finished']),('fixture',10))
        for x in row['items']:self.assertEqual(x['responses']['baseline'],x['responses']['profile'])

    @patch('institute.call',return_value='</script><script>unexpected()')
    def test_report(self,call):
        os.environ.update(RENAISSANCE_URL_8='https://example.org/private_route',RENAISSANCE_KEY_8='private_key_8')
        for form in (1,1,2):e.execute(self.home,'endpoint',self.items(form))
        a,b,c=[row['items'][0]['signature'] for row in e.history(self.home)]
        self.assertEqual(b,c)
        self.assertNotEqual(a,b)
        html=e.page(self.home)
        for val in ('private_route','private_key_8','<script>unexpected()'):self.assertNotIn(val,html)
        self.assertEqual(e.history(self.home)[0]['items'][0]['responses']['baseline']['mark'],'invalid')

    @patch('institute.call')
    def test_send_required(self,call):
        with patch('sys.argv',['evaluate12.py','run','--model','mock']),patch('sys.stderr'),self.assertRaises(SystemExit):
            e.main()
        call.assert_not_called()
