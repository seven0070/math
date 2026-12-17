"""Human-reviewed, per-member notes. Only the local operator changes status."""
import json,sqlite3,re,hashlib
from contextlib import contextmanager
@contextmanager
def connection(home):
    home.mkdir(exist_ok=True,parents=True,mode=0o700)
    db=sqlite3.connect(home/'lessons.db')
    db.row_factory=sqlite3.Row
    try:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, fingerprint TEXT UNIQUE,
        member INTEGER, origin TEXT, topic TEXT, claim TEXT, correction TEXT,evidence TEXT);
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,item INTEGER, state TEXT,
        at TEXT DEFAULT CURRENT_TIMESTAMP, note TEXT);
        CREATE VIEW IF NOT EXISTS latest AS SELECT i.*,e.seq,e.state,e.at,e.note FROM items i JOIN events e
        ON i.id=e.item WHERE e.seq=(SELECT MAX(seq) FROM events WHERE item=i.id);
        """)
        with db: yield db
    finally: db.close()

def clean(item):
    if not isinstance(item,dict) or type(item.get('member'))!=int or not 1<=item['member']<=10: raise ValueError('Member must be 1 to 10.')
    out={'member':item['member']}
    for k,limit in [('topic',90),('claim',1200),('correction',900),('evidence',900)]:
        s=item.get(k)
        if not isinstance(s,str) or not s.strip() or len(s.strip())>limit or '\0' in s: raise ValueError('Missing or oversized '+k)
        out[k]=s.strip()
    return out

def submit(home,batch,origin='Offline submission'):
    if not isinstance(batch,list) or not 1<=len(batch)<=50: raise ValueError('Submit 1 to 50 notes.')
    count=0
    with connection(home) as db:
        for raw in batch:
            item=clean(raw)
            key=hashlib.sha256(json.dumps(item,sort_keys=True).encode()).hexdigest()
            c=db.execute('INSERT OR IGNORE INTO items(fingerprint,origin,member,topic,claim,correction,evidence) VALUES(?,?,?,?,?,?,?)',(key,origin,*item.values()))
            if c.rowcount:
                db.execute("INSERT INTO events(item,state,note) VALUES(?,'pending','Submitted for review')",(c.lastrowid,))
                count+=1
    return count

def decide(home,item,seq,target,note):
    if not note.strip() or len(note)>400: raise ValueError('Enter a short review reason.')
    with connection(home) as db:
        db.execute('BEGIN IMMEDIATE')
        row=db.execute('SELECT * FROM latest WHERE id=?',(item,)).fetchone()
        if not row or row['seq']!=seq: raise ValueError('Stale decision. Refresh first.')
        if target not in {'pending':('approved','rejected'),'approved':('retired',),'retired':('pending',),'rejected':('pending',)}[row['state']]:
            raise ValueError('Invalid review transition.')
        db.execute('INSERT INTO events(item,state,note) VALUES(?,?,?)',(item,target,note.strip()))

def records(home):
    if not (home/'lessons.db').exists(): return []
    with connection(home) as db:
        return [dict(row,history=[dict(e) for e in db.execute('SELECT * FROM events WHERE item=? ORDER BY seq',(row['id'],))]) for row in db.execute("SELECT * FROM latest ORDER BY state='pending' DESC,seq DESC")]

def pick(home,ids,question):
    terms=lambda s:set(re.findall(r'\w{3,}',s.casefold()))-{'the','and','are','for','why','how','can','what','does','with','that','from','this'}
    query=terms(question)
    choices={str(i):[] for i in ids}
    for row in records(home):
        key=str(row['member'])
        if key not in choices or row['state']!='approved': continue
        match=len(terms(row['topic']) & query)
        if match: choices[key].append((match,row['seq'],row['id']))
    return {key:[t[2] for t in sorted(rows,reverse=True)[:3]] for key,rows in choices.items()}

def active(home,member,ids):
    if not ids: return []
    with connection(home) as db:
        result=[]
        for item in ids:
            row=db.execute("SELECT id,seq,topic,correction,evidence FROM latest WHERE id=? AND member=? AND state='approved'",(item,member)).fetchone()
            if row: result.append(dict(row))
        return result
