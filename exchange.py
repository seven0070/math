"""Import completed single-chat simulations without executing any pasted content."""
import hashlib,json,sqlite3
from contextlib import closing
from institute import profiles

def validate(obj):
    def text(s,n):
        if not isinstance(s,str) or not s.strip() or len(s)>n or '\x00' in s: raise ValueError('Missing or oversized text.')
        s.encode('utf8')
        return s.strip()
    if not isinstance(obj,dict) or obj.get('format')!='renaissance6': raise ValueError('Expected a Renaissance 6 packet.')
    ids=obj.get('members')
    if not isinstance(ids,list) or not 2<=len(ids)<=10 or any(type(i)!=int or not 1<=i<=10 for i in ids) or sorted(set(ids))!=ids: raise ValueError('Invalid members.')
    doc=dict(format='renaissance6',question=text(obj.get('question'),3000),members=ids,summary=text(obj.get('summary'),4000))
    for k in ('openings','reviews'):
        raw=obj.get(k)
        if not isinstance(raw,dict) or set(raw)!=set(map(str,ids)): raise ValueError('Incomplete contributions.')
        doc[k]={str(i):text(raw[str(i)],3000) for i in ids}
    return doc

def ingest(home,obj):
    doc=validate(obj)
    digest=hashlib.sha256(json.dumps(doc,sort_keys=True).encode()).hexdigest()
    home.mkdir(parents=True,exist_ok=True,mode=0o700)
    team=profiles()
    cfg=dict(mode='Imported chat',question=doc['question'],memory='',parent=None,lab='',chair='unverified import',
             team=[dict(id=i,profile=team[i],model='imported text') for i in doc['members']])
    with closing(sqlite3.connect(home/'journal.db')) as db,db:
        db.executescript("""CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,config TEXT);
        CREATE TABLE IF NOT EXISTS entries(sid INTEGER,phase TEXT,who INTEGER,body TEXT,PRIMARY KEY(sid,phase,who));
        CREATE TABLE IF NOT EXISTS imports(digest TEXT PRIMARY KEY,sid INTEGER);""")
        db.execute('BEGIN IMMEDIATE')
        old=db.execute('SELECT sid FROM imports WHERE digest=?',(digest,)).fetchone()
        if old: return old[0],False
        sid=db.execute('INSERT INTO sessions(config) VALUES(?)',(json.dumps(cfg),)).lastrowid
        db.execute('INSERT INTO imports VALUES(?,?)',(digest,sid))
        for phase,key in [('Opening','openings'),('Review','reviews')]:
            db.executemany('INSERT INTO entries VALUES(?,?,?,?)',[(sid,phase,i,doc[key][str(i)]) for i in doc['members']])
        db.execute('INSERT INTO entries VALUES(?,?,?,?)',(sid,'Summary',0,doc['summary']))
        return sid,True
