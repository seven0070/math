"""Bounded local agenda. Runs only registered Python functions, never model output."""
import argparse,sqlite3,os,json,time,sys,hashlib
from pathlib import Path
from contextlib import contextmanager
from classify import JOBS
import projects,reading,institute,paths
ROOT=Path(__file__).resolve().parent
DEPS={'scan':[],'deletions':['scan'],'orbits':['scan'],'check':['orbits','deletions'],'summarize':['check']}
LABELS={'scan':'Filter all seven-vertex graphs','deletions':'Test every edge deletion','orbits':'Group graphs under relabeling','check':'Recheck representatives by coloring','summarize':'Assemble classification and deletion paths'}
PRIORITY={'scan':90,'deletions':80,'orbits':70,'check':95,'summarize':90}
DEPS.update(universe=['summarize'],probabilities=['universe'],conjectures=['probabilities'])
LABELS.update(universe='Extend to every seven-vertex shape needing more than three colors',probabilities='Compare policies and audit path counts',conjectures='Generate and challenge threshold conjectures')
def seed9(folder):
    seed(folder)
    with connect(folder) as db:
        db.executemany("INSERT OR IGNORE INTO agenda VALUES(?,85,0,'queued',NULL,NULL,NULL)",[(key,) for key in paths.TASKS])
def home():
    return Path(os.getenv('RENAISSANCE_HOME',Path.home()/'RenaissanceJournal')).resolve()
@contextmanager
def connect(folder):
    folder.mkdir(exist_ok=True,parents=True,mode=0o700)
    db=sqlite3.connect(folder/'director.db',timeout=15)
    db.row_factory=sqlite3.Row
    try:
        db.execute('CREATE TABLE IF NOT EXISTS agenda(id TEXT PRIMARY KEY,priority INTEGER,due INTEGER,status TEXT,data TEXT,output TEXT,finished TEXT)')
        db.execute('BEGIN IMMEDIATE')
        yield db
        db.commit()
    finally:db.close()

def seed(folder):
    with connect(folder) as db:
        db.executemany("INSERT OR IGNORE INTO agenda VALUES(?,?,0,'queued',NULL,NULL,NULL)",PRIORITY.items())
def submit(folder,project,priority=60):
    doc=projects.validate(project)
    raw=json.dumps(doc,sort_keys=True,ensure_ascii=False)
    key='brief-'+hashlib.sha256(raw.encode()).hexdigest()[:14]
    if not 0<=priority<=100:raise ValueError('Priority must be 0–100.')
    with connect(folder) as db:
        db.execute("INSERT OR IGNORE INTO agenda VALUES(?,?,0,'queued',?,NULL,NULL)",(key,priority,raw))
    return key
def schedule(folder,key,priority,delay):
    if not 0<=priority<=100 or not 0<=delay<=31536000:raise ValueError('Check priority and delay.')
    with connect(folder) as db:
        if not db.execute("UPDATE agenda SET priority=?,due=? WHERE id=? AND status='queued'",(priority,int(time.time())+delay,key)).rowcount:
            raise ValueError('Only queued jobs can be scheduled.')
def queue(db):
    rows=[dict(r) for r in db.execute('SELECT id,priority,due,status,data,finished FROM agenda ORDER BY priority DESC,rowid')]
    done={r['id'] for r in rows if r['status']=='done'}
    for r in rows:
        k=r['id']
        if k in LABELS:r['label']=LABELS[k]
        else:r['label']='Review plan · '+json.loads(r['data'])['title']
        if k not in done:
            missing=[p for p in DEPS.get(k,[]) if p not in done]
            if missing:r['status']='waiting for '+', '.join(missing)
            elif r['due']>time.time():r['status']='scheduled'
            else:r['status']='ready'
    return rows
def status(folder):
    if not (folder/'director.db').exists():return []
    with connect(folder) as db:return queue(db)
def briefing(doc):
    people=institute.profiles()
    result={'project':doc,'prompt':projects.brief(doc)}
    query=doc['claim']+' '+doc['next']
    for name in ('lead','reviewer'):
        i=doc[name]
        result[name]={'profile':people[i],'readings':reading.retrieve(i,query)}
    result['action']={'Proposed':'Define the test and a rejection condition.','Testing':'Record evidence and scope.','In review':'Address the strongest objection.'}.get(doc['state'],'Test the follow-up question separately.')
    return result
def one(folder):
    # All writes for one short step commit together. A killed process loses only
    # that step. Other workers wait for the same SQLite writer lock.
    with connect(folder) as db:
        job=next((r for r in queue(db) if r['status']=='ready'),None)
        if not job:return None
        k=job['id']
        if k in JOBS or k in paths.TASKS:
            results={r['id']:json.loads(r['output']) for r in db.execute("SELECT id,output FROM agenda WHERE status='done' AND data IS NULL")}
            result=(JOBS if k in JOBS else paths.TASKS)[k](results)
        else:result=briefing(json.loads(job['data']))
        db.execute("UPDATE agenda SET status='done',output=?,finished=CURRENT_TIMESTAMP WHERE id=?",(json.dumps(result,ensure_ascii=False),k))
        return k
def output(folder,key):
    with connect(folder) as db:
        row=db.execute("SELECT output FROM agenda WHERE id=? AND status='done'",(key,)).fetchone()
        if not row:raise ValueError('Job is unknown or unfinished.')
        return json.loads(row[0])
def run(folder,steps=5,wait=0):
    if not 1<=steps<=100 or not 0<=wait<=86400:raise ValueError('Use 1–100 steps and 0–86400 wait seconds.')
    deadline=time.monotonic()+wait
    done=[]
    while len(done)<steps:
        key=one(folder)
        if key:done.append(key);continue
        if time.monotonic()>=deadline or not any(r['status']=='scheduled' for r in status(folder)):break
        time.sleep(min(1,max(0,deadline-time.monotonic())))
    return done
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['init9','lab9','init','add','schedule','run','list','result','report'])
    ap.add_argument('target',nargs='?')
    ap.add_argument('--priority',type=int,default=60)
    ap.add_argument('--delay',type=int,default=0)
    ap.add_argument('--steps',type=int,default=5)
    ap.add_argument('--wait',type=int,default=0)
    a=ap.parse_args()
    f=home()
    if a.action in ('add','schedule','result') and not a.target:ap.error('Supply a project filename or job ID.')
    if a.action=='init':seed(f)
    if a.action=='init9':seed9(f)
    if a.action=='lab9':
        import policy_lab
        print(policy_lab.write(f));return
    if a.action=='add':print(submit(f,json.loads(Path(a.target).read_text(encoding='utf8')),a.priority))
    if a.action=='schedule':schedule(f,a.target,a.priority,a.delay)
    if a.action=='run':print('Completed',run(f,a.steps,a.wait))
    if a.action=='result':print(json.dumps(output(f,a.target),indent=2,ensure_ascii=False));return
    if a.action=='report':
        from atlas import write
        print(write(f,output(f,'summarize')));return
    for r in status(f):print(r['id'],r['status'],r['priority'],r['label'],time.ctime(r['due']) if r['due'] else '')
if __name__=='__main__':
    try:main()
    except (sqlite3.Error,ValueError,OSError) as exc:sys.exit(str(exc))
