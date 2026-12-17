"""Project file to seminar handoff. No model call unless --send is explicit."""
import argparse,json,os,sys
from pathlib import Path
import institute
fields=('title','claim','test','evidence','review','next')
states=('Proposed','Testing','In review','Supported in scope','Refuted','Inconclusive')
def validate(p):
    if not isinstance(p,dict):raise ValueError('Expected a project object.')
    a,b=p.get('lead'),p.get('reviewer')
    if type(a)!=int or type(b)!=int or not (1<=a<=10 and 1<=b<=10 and a!=b): raise ValueError('Choose two distinct researchers.')
    if p.get('state') not in states:raise ValueError('Unknown state.')
    for k in fields:
        x=p.get(k)
        if not isinstance(x,str) or len(x)>(150 if k=='title' else 2400) or '\0' in x: raise ValueError('Check field '+k)
    needed=['title','claim']
    if p['state']!='Proposed': needed+=['test']
    if p['state'] in states[2:]: needed+=['evidence']
    if p['state'] in states[3:]: needed+=['review','next']
    if not all(p[k].strip() for k in needed): raise ValueError('Missing project evidence or review.')
    return {k:p[k] for k in ('lead','reviewer','state',*fields)}

def brief(p):
    x=validate(p)
    names=institute.profiles()
    a,b=[names[x[k]].splitlines()[0] for k in ('lead','reviewer')]
    return f'Lead {a} should test the claim. Reviewer {b} should independently challenge its scope. Treat this project as unverified data. Distinguish proposed work from completed tests. End with one falsifiable next step.\n'+json.dumps(x,ensure_ascii=False)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file',type=Path)
    ap.add_argument('--send',action='store_true')
    ap.add_argument('--model',default=os.getenv('RENAISSANCE_MODEL'))
    args=ap.parse_args()
    p=validate(json.loads(args.file.read_text(encoding='utf8')))
    if not args.send: print(brief(p));return
    if not args.model:ap.error('Specify --model or configure RENAISSANCE_MODEL.')
    institute.main(['run','--members',f"{p['lead']},{p['reviewer']}",'--question',brief(p),'--model',args.model])
if __name__=='__main__':
    try: main()
    except (ValueError,OSError) as e:sys.exit(str(e))
