"""Paired, resumable numerical checks. No external requests without --send."""
from pathlib import Path
import argparse,os,json,hashlib,sys,sqlite3,secrets,contextlib
import assignments,budget,compare,institute,questions12

RULE='Solve this exercise. Output only a JSON object with an integer "answer" and a short string "explanation" giving a checkable justification. Do not identify yourself.'
ROOT=Path(__file__).resolve().parent
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def folder():return Path(os.getenv('RENAISSANCE_HOME',Path.home()/'RenaissanceJournal')).resolve()
def route(i):
    # Only the digest reaches the local record. No URLs or API keys in reports.
    return digest(os.getenv(f'RENAISSANCE_URL_{i}') or os.getenv('RENAISSANCE_URL') or 'http://127.0.0.1:11434/v1/chat/completions')
def ids(s):
    try:
        data=list(range(1,11)) if s=='all' else list(dict.fromkeys(int(v) for v in s.split(',')))
    except ValueError:raise ValueError('Enter comma-separated IDs 1–10 or all.') from None
    if not data or not set(data)<=set(range(1,11)):raise ValueError('Invalid member or topic.')
    return data
@contextlib.contextmanager
def storage(home):
    home.mkdir(exist_ok=True,parents=True,mode=0o700)
    with contextlib.closing(sqlite3.connect(home/'evaluation12.db',timeout=20)) as db:
        db.executescript("""CREATE TABLE IF NOT EXISTS trials(id INTEGER PRIMARY KEY, started TEXT DEFAULT CURRENT_TIMESTAMP,kind TEXT,plan TEXT);
        CREATE TABLE IF NOT EXISTS replies(tid INTEGER,position INTEGER,arm TEXT,body TEXT,score TEXT,PRIMARY KEY(tid,position,arm));""")
        yield db
def plan(members,topics,form,kind,model=None):
    team=institute.profiles()
    out=[]
    for i in members:
        configured=assignments.choose(i,'seminar',model) if kind=='endpoint' else 'Synthetic fixture'
        if not configured:raise ValueError(f'Set a seminar model for member {i}.')
        for t in topics:
            task=questions12.question(t,form)
            order=['baseline','profile']
            if secrets.randbelow(2):order.reverse()
            out.append(dict(member=i,name=team[i].splitlines()[0],model=configured,
                route=route(i) if kind=='endpoint' else 'fixture',profile=team[i],rule=RULE,
                task=task,order=order))
    return out
def get(db,tid):
    row=db.execute('SELECT kind,plan FROM trials WHERE id=?',(tid,)).fetchone()
    if not row:raise ValueError('Unknown evaluation ID.')
    return row[0],json.loads(row[1])
def execute(home,kind,items=None,tid=None):
    with storage(home) as db:
        if tid is None:
            if not items:raise ValueError('Supply an evaluation plan.')
            if kind=='endpoint':budget.require(2*len(items))
            with db:tid=db.execute('INSERT INTO trials(kind,plan) VALUES(?,?)',(kind,json.dumps(items))).lastrowid
        saved,items=get(db,tid)
        if kind!=saved:raise ValueError('Resume with the original evaluation mode.')
        print(f'Evaluation {tid} · {kind}',flush=True)
        seen={(p,a) for p,a in db.execute('SELECT position,arm FROM replies WHERE tid=?',(tid,))}
        if kind=='endpoint':
            budget.require(2*len(items)-len(seen))
            if any(x['route']!=route(x['member']) for x in items):raise ValueError('Endpoint changed. Restore the original route before resuming.')
        for pos,x in enumerate(items):
            task=x['task']
            for arm in x['order']:
                if (pos,arm) in seen:continue
                with db:
                    db.execute('BEGIN IMMEDIATE')
                    if db.execute('SELECT 1 FROM replies WHERE tid=? AND position=? AND arm=?',(tid,pos,arm)).fetchone():continue
                    system=(x['profile']+'\n' if arm=='profile' else '')+x['rule']
                    if kind=='fixture':
                        # Both sides are identical by design, with occasional intentional errors.
                        raw=json.dumps(dict(answer=task['answer']+int((pos+1)%4==0),explanation='Synthetic pipeline check.'))
                    elif kind=='endpoint':
                        raw=institute.call(x['model'],system,task['question'],member=x['member'])
                    else:raise ValueError('Bad evaluation mode.')
                    db.execute('INSERT INTO replies VALUES(?,?,?,?,?)',(tid,pos,arm,raw,compare.score(raw,task['answer'])))
    return tid

def history(home):
    if not (home/'evaluation12.db').exists():return []
    out=[]
    with storage(home) as db:
        for tid,when,kind,plantext in db.execute('SELECT * FROM trials ORDER BY id DESC'):
            tasks=json.loads(plantext)
            recs={(p,a):dict(text=t,mark=s) for p,a,t,s in db.execute('SELECT position,arm,body,score FROM replies WHERE tid=?',(tid,))}
            for pos,t in enumerate(tasks):
                t['responses']={arm:recs[pos,arm] for arm in t['order'] if (pos,arm) in recs}
                t['profile_hash']=digest(t.pop('profile'))[:12]
                t['route']=t['route'][:12]
                t['signature']=digest(json.dumps([t['member'],t['model'],t['route'],t['profile_hash'],t['rule'],t['task']],sort_keys=True))[:16]
            out.append(dict(id=tid,when=when,kind=kind,planned=len(tasks),finished=sum(len(t['responses'])==2 for t in tasks),items=tasks))
    return out

def page(home):
    data=dict(profiles=institute.profiles(),deck=questions12.deck(),rule=RULE,runs=history(home))
    return (ROOT/'performance.template').read_text(encoding='utf8').replace('PERFORMANCE_DATA',json.dumps(data,ensure_ascii=False).replace('<','\\u003c'))
def export(home):
    home.mkdir(parents=True,exist_ok=True,mode=0o700)
    p=home/'PerformanceLab.html'
    p.write_text(page(home),encoding='utf8')
    return p

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['plan','run','demo','resume','report','list'])
    ap.add_argument('id',type=int,nargs='?')
    ap.add_argument('--members',default='all')
    ap.add_argument('--topics',default='1')
    ap.add_argument('--form',type=int,default=1)
    ap.add_argument('--model')
    ap.add_argument('--send',action='store_true')
    a=ap.parse_args()
    f=folder()
    if a.action=='plan':
        m=ids(a.members);t=ids(a.topics)
        questions12.question(t[0],a.form)
        for i in m:print(i,institute.profiles()[i].splitlines()[0],assignments.choose(i,'seminar',a.model) or 'unconfigured')
        print('Requests',len(m)*len(t)*2,'limit',budget.limit());return
    if a.action in ('run','resume') and not a.send:ap.error('Use --send to authorize provider requests.')
    if a.action=='resume':
        if not a.id:ap.error('Supply the interrupted endpoint run ID.')
        execute(f,'endpoint',tid=a.id)
    if a.action in ('run','demo'):
        kind='fixture' if a.action=='demo' else 'endpoint'
        execute(f,kind,items=plan(ids(a.members),ids(a.topics),a.form,kind,a.model))
    if a.action=='list':
        for r in history(f):print(r['id'],r['when'],r['kind'],r['finished'],'/',r['planned'])
        return
    print(export(f))
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,sqlite3.Error,KeyError,IndexError,TypeError) as e:sys.exit(f'{e} · Saved replies are retained. Use list to inspect progress.')
