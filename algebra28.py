"""Reproducible integer polynomial seminar. No model or user code execution."""
import ast,hashlib,json,os,subprocess,sys,tempfile,argparse
from pathlib import Path
import institute
ROOT=Path(__file__).resolve().parent
CASES=[
 ('Horner form','((2*x+3)*x+4)*x+5','2*x^3+3*x^2+4*x+5'),
 ('Difference of squares','(x+3)*(x-3)','x^2-9'),
 ('Repeated doubling','2*(2*(2*x+1)+1)+1','8*x+7'),
 ('Sum of cubes','(x+1)*(x^2-x+1)','x^3+1'),
 ('Composition of affine maps','3*(2*x-1)+4','6*x+1'),
 ('Symmetric displacement','(x+2)^2+(x-2)^2','2*x^2+8'),
 ('Forward difference','(x+1)^3-x^3','3*x^2+3*x+1'),
 ('Square of a residue representative','(5*x+2)^2','5*(5*x^2+4*x)+4'),
 ('Finite geometric series','(x-1)*(1+x+x^2+x^3)','x^4-1'),
 ('Two ways to count ordered pairs','(x+1)*x+x*(x-1)','2*x^2')]
def parse(text):
    if not isinstance(text,str) or len(text)>160:raise ValueError('Use at most 160 characters per side.')
    try:node=ast.parse(text.strip().replace('^','**'),mode='eval').body
    except (ValueError,SyntaxError):raise ValueError('Use a polynomial in x.') from None
    def read(n):
        if isinstance(n,ast.Constant) and type(n.value)==int and 0<=n.value<=10000:return str(n.value),0
        if isinstance(n,ast.Name) and n.id=='x':return 'x',1
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):
            s,d=read(n.operand)
            return '(-'+s+')',d
        if isinstance(n,ast.BinOp):
            a,d=read(n.left)
            b,e=read(n.right)
            if isinstance(n.op,ast.Pow) and b.isdigit() and 1<=int(b)<=8 and d>0:
                op='^';degree=d*int(b)
            elif isinstance(n.op,(ast.Add,ast.Sub,ast.Mult)):
                op={ast.Add:'+',ast.Sub:'-',ast.Mult:'*'}[type(n.op)]
                degree=d+e if op=='*' else max(d,e)
            else:raise ValueError('Use +, -, *, and powers 1 to 8 of nonconstant expressions.')
            if degree>12:raise ValueError('Maximum degree bound is 12.')
            return f'({a} {op} {b})',degree
        raise ValueError('Only x and integers up to 10000 are allowed.')
    expr,deg=read(node)
    return node,expr,deg

def value(n,x):
    if isinstance(n,ast.Constant):return n.value
    if isinstance(n,ast.Name):return x
    if isinstance(n,ast.UnaryOp):return -value(n.operand,x)
    a,b=value(n.left,x),value(n.right,x)
    if isinstance(n.op,ast.Add):return a+b
    if isinstance(n.op,ast.Sub):return a-b
    if isinstance(n.op,ast.Mult):return a*b
    return a**b

def check(lhs,rhs):
    import sympy as sp
    a,left,d=parse(lhs);b,right,e=parse(rhs)
    x=sp.Symbol('x')
    diff=sp.expand(value(a,x)-value(b,x))
    bound=max(d,e)
    table=[[k,value(a,k),value(b,k)] for k in range(bound+1)]
    witness=next((k for k,u,v in table if u!=v),None)
    ok=witness is None
    if ok!=(diff==0):raise ValueError('Symbolic and integer checks disagree.')
    stmt=f'∀ x : Int, {left} = {right}'
    proof=(stmt+' := by\n  intro x\n  ring' if ok else f'¬ ({stmt}) := by\n  intro h\n  have bad := h {witness}\n  revert bad\n  decide')
    return dict(lhs=lhs,rhs=rhs,bound=bound,table=table,witness=witness,valid=ok,residual=str(diff).replace('**','^'),proof=proof)

def benchmark():
    rows=[]
    for i,(title,l,r) in enumerate(CASES):
        for variant in range(2):
            rhs=r if not variant else r+'+'+'*'.join(['x','(x-1)','(x-2)'][:1+i%3])
            item=check(l,rhs)
            if item['valid']!=bool(1-variant):raise ValueError('Unexpected benchmark result')
            rows.append(dict(title=title,lead=i,reviewer=(i+3)%10,**item))
    return rows
def source(rows):
    return 'import Mathlib.Tactic.Ring\n\n'+'\n\n'.join(f"theorem experiment_{j+1} : "+r['proof'] for j,r in enumerate(rows))+'\n'
def formal(rows,project=None):
    # Only statements reconstructed from the restricted grammar reach the prover.
    clean=[check(r['lhs'],r['rhs']) for r in rows]
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'Seminar.lean'
        f.write_text(source(clean),encoding='utf8')
        cmd=['lean',str(f)] if not project else ['lake','env','lean',str(f)]
        proc=subprocess.run(cmd,cwd=project or ROOT,capture_output=True,text=True,timeout=180)
        if proc.returncode or 'sorry' in proc.stdout:raise ValueError((proc.stdout+proc.stderr)[:1400] or 'Lean failed')
        return dict(verified=len(clean),sha256=hashlib.sha256(f.read_bytes()).hexdigest())
def resources():
    links=json.loads((ROOT/'sources.json').read_text())
    result=[]
    for i,text in institute.profiles().items():
        lines=text.splitlines()
        note=next((ROOT/'archive').glob(f'{i:02}-note.txt')).read_text().splitlines()
        result.append(dict(name=lines[0],role=lines[1],reference=lines[3].split('—')[-1].strip(),link=links[i-1],note=note[1],method=lines[4],audit=next(t for t in lines if t.startswith('Audit'))))
    return result
def notebook(i,rows,people):
    p=people[i]
    cells=[]
    def add(k,s):
        c=dict(cell_type=k,id='cell-'+str(len(cells)),metadata={},source=s)
        if k=='code':c.update(outputs=[],execution_count=None)
        cells.append(c)
    add('markdown',f"# {p['name']} • Simulation\n\n[{p['reference']}]({p['link']})\n\n{p['note']}\n\n{p['method']}\n\nModern exercises. Change the expressions to investigate a related identity.")
    add('code',"from sympy import Symbol, expand\nx = Symbol('x')\ndef audit(a,b,d):\n    print('Residual', expand(a-b))\n    for k in range(d+1):\n        print(k, a.subs(x,k), b.subs(x,k))")
    for row in rows[2*i:2*i+2]:
        add('markdown','### '+row['title']+'\n\nOver the integers. Reviewer assignment — '+people[row['reviewer']]['name']+'. Check the degree bound after editing.')
        add('code',f"a = {row['lhs']}\nb = {row['rhs']}\naudit(a,b,{row['bound']})".replace('^','**'))
        add('markdown','Lean statement for the original exercise\n\n```lean\nexample : '+row['proof']+'\n```')
    add('markdown','### Research notes\n\nRecord a new hypothesis, a disproof attempt and what remains open.')
    return dict(cells=cells,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python')),nbformat=4,nbformat_minor=5)
def build(folder,verify=False,project=None):
    import sympy
    rows=benchmark();people=resources()
    receipt=formal(rows,project) if verify else None
    data=dict(rows=rows,people=people,receipt=receipt,version=sympy.__version__)
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'Seminar.lean').write_text(source(rows),encoding='utf8')
    (folder/'results.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    for i in range(10):(folder/f'Terminal{i+1:02}.ipynb').write_text(json.dumps(notebook(i,rows,people),ensure_ascii=False,indent=1),encoding='utf8')
    (folder/'ProofStudio.html').write_text(render(data),encoding='utf8')
def render(data,token=''):
    import base64
    return (ROOT/'proof28.template').read_text(encoding='utf8').replace('FONT_LICENSE',(ROOT/'OFL.txt').read_text()).replace('FONT_BYTES',base64.b64encode((ROOT/'Caveat_400Regular.ttf').read_bytes()).decode()).replace('STUDIO_DATA',json.dumps(dict(data,token=token),ensure_ascii=False).replace('<','\\u003c'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check',nargs=2,metavar=('LEFT','RIGHT'))
    p.add_argument('--lean',action='store_true')
    p.add_argument('--project',type=Path)
    p.add_argument('--out',type=Path,default=Path(os.getenv('RENAISSANCE_HOME',Path.home()/'RenaissanceJournal'))/'ProofStudio')
    a=p.parse_args()
    try:
        if a.check:
            r=check(*a.check);print(json.dumps(r,indent=2))
            if a.lean:print(formal([r],a.project))
        else:
            build(a.out,a.lean,a.project)
            print(a.out/'ProofStudio.html')
    except (OSError,ValueError,ImportError,subprocess.TimeoutExpired) as err:sys.exit(str(err))
