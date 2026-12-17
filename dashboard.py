"""Single-user loopback dashboard. Run with python3 dashboard.py."""
import html,os,secrets,sqlite3,sys,json,threading,webbrowser,subprocess
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs,urlsplit
from pathlib import Path
import algebra28,research20,terminal13,evaluate12,assignments,room11,director,agenda_view,atlas,desk10,bridge
import institute,proof,reading,budget,lessons,panel,exchange,metrics
ROOT=Path(__file__).resolve().parent
HOME=Path(os.getenv('RENAISSANCE_HOME',Path.home()/'RenaissanceJournal')).resolve()
TOKEN=secrets.token_hex(24)
LOCK=threading.Lock()
status='Ready'
lean='No proof check run'
model=os.getenv('RENAISSANCE_MODEL','')
def esc(x): return html.escape(str(x))
def records():
    if not (HOME/'journal.db').is_file(): return []
    db=sqlite3.connect(HOME/'journal.db')
    try:
        if not db.execute("select 1 from sqlite_master where name='entries'").fetchone(): return []
        return [(sid,json.loads(cfg),dict(((phase,i),text) for phase,i,text in db.execute('select phase,who,body from entries where sid=?',(sid,)))) for sid,cfg in db.execute('select id,config from sessions order by id desc')]
    finally: db.close()

def page(selected=None,offline=False):
    rows=records()
    parts=[(ROOT/'style.html').read_text(encoding='utf8')]
    add=parts.append
    add('<header>RENAISSANCE &nbsp; / &nbsp; 28<span>Historical simulations</span></header>')
    if not offline:
        add(f'<p>Request limit per launch · {budget.limit()} &nbsp; / &nbsp; <a href="/workbook">Open 20 calibration questions</a> · <a href="#lessons">Review corrections</a></p>')
        add(f'<p class="bar">{esc(status)} · <a href="/">Refresh journal</a></p>')
        add('<p><a href="/proof28">Proof studio · ten notebooks and polynomial checks</a></p>')
        add('<p><a href="/local20">Research observatory · run a local round</a> · <a href="/endpoint20">Endpoint reviews</a></p>')
        add('<p><a href="/boards">Open the ten chalkboard terminals</a></p>')
        add('<details><summary>Performance lab · model assignments</summary><p><a href="/performance">Practice and view paired evaluations</a>. Reload the page after a new run.</p><div class=scroll><table><tr><th>Member</th><th>Seminar</th><th>Feynman</th></tr>')
        for i,p in institute.profiles().items():
            add('<tr><td>'+esc(p.splitlines()[0])+'</td><td>'+esc(assignments.choose(i,'seminar') or 'Unconfigured')+'</td><td>'+esc(assignments.choose(i,'feynman') or 'CLI default')+'</td></tr>')
        add('</table></div><p>Configure model names in models12.json. A pair sends the same question with and without the role profile. Use python3 evaluate12.py plan to inspect the proposed run. Provider calls require an explicit --send in the CLI.</p></details>')
        add(room11.panel(HOME/'collective',TOKEN))
        add(desk10.panel(HOME,TOKEN))
        add(agenda_view.render(HOME,TOKEN))
        add(metrics.render(HOME,rows))
        add('<details><summary>Project handoff</summary><p>Open ResearchLab.html from the extracted folder. Use the Projects tab to assign a pair, save the record as JSON and preview it with python3 projects.py Project.json. A live round requires --send and a configured model. Project snapshots remain local to the standalone lab.</p></details>')
        add('<details><summary>Import chat session</summary>'+panel.form(TOKEN,'chat')+'<p>Open SeminarDesk.html in your browser. Paste the transfer JSON here to add a completed session as unverified text. No provider request is made.</p><textarea aria-label="Session JSON" name=packet required rows=5></textarea><button>Save to journal</button></form></details>')
    add('<main><aside>')
    if not offline:
        add(f"""<form method="post" action="/start"><input type=hidden name=token value="{TOKEN}">
        <h2>New seminar</h2><button name=job value=demo>Run offline demo</button>
        <details><summary>Model session</summary>""")
        if model:
            add(f'<p>Default model · {esc(model)}</p><label>Question<textarea name=q rows=5>{esc(institute.QUESTION)}</textarea></label><label>Member IDs<input name=members value="1,2,3,4,5,6,7,8,9,10"></label><label>Rounds (1–5)<input type=number min=1 max=5 value=1 name=rounds></label><label>Continue from<select name=parent><option value="">Fresh start</option>')
            for sid,cfg,e in rows:
                if ('Summary',0) in e: add(f'<option value="{sid}">Session {sid}</option>')
            add('''</select></label><label><input type=checkbox name=sources> Include local readings</label><label><input type=checkbox name=lessons> Send up to three approved topic matches per member, including evidence</label>
            <p>Each round sends two requests per member plus one to the chair. Provider charges may apply. Prior notes and selected readings go to configured endpoints. Responses may cross providers during review and synthesis.</p><button name=job value=run>Send to model</button>''')
        else: add('<p>Set RENAISSANCE_MODEL before launch to enable live rounds. See README.md.</p>')
        add(f'</details><details><summary>Lean 4 · triangle</summary><pre>{esc(proof.SOURCE)}</pre><p>{esc(lean)}</p><button name=job value=proof>Check fixed theorem</button></details></form>')
        if model:
            add(f"""<form method=post action="/start"><input type=hidden name=token value="{TOKEN}"><details><summary>Compare with a baseline</summary>
            <p>Four calls per member to {esc(model)}. Sends exercises and profiles only. Each launch may incur costs.</p>
            <label>Member IDs<input name=members value="1,2,3,4,5"></label>
            <button name=job value=compare>Run comparison</button></details></form>""")
        for d in sorted(HOME.glob('comparison-*'),reverse=True):
            if (d/'review.html').is_file(): add(f'<a class="entry" href="/review/{esc(d.name)}">Review · {esc(d.name[11:])}</a>')
        add('<h2>Journal</h2>')
        for sid,cfg,e in rows:
            add(f'<a class="entry" href="/?id={sid}">№ {sid} · {len(e)}/{2*len(cfg["team"])+1}<br>{esc(cfg["question"][:55])}</a>')
    add('<h2>Research notebooks</h2>')
    for i,p in institute.profiles().items():
        name,role,*rest=p.splitlines()
        add(f'<details><summary>{i:02} &nbsp;{esc(name)}</summary><b>{esc(role)}</b><p>{esc(" ".join(rest))}</p>')
        for r in reading.retrieve(i,''): add(f'<p>{esc(r)}</p>')
        for sid,cfg,e in rows:
            if ('Opening',i) in e:
                add(f'<details><summary>№ {sid} · {esc(cfg["mode"])}</summary><p>{esc(e["Opening",i])}</p><p>{esc(e.get(("Review",i),"Pending"))}</p></details>')
        add('</details>')
    add('</aside><section>')
    row=next((r for r in rows if selected is None or r[0]==selected),None)
    if row:
        sid,cfg,e=row
        add(f'<small>SESSION {sid:02} &nbsp; / &nbsp; {esc(cfg["mode"])}</small><h1>{esc(cfg["question"])}</h1>')
        if cfg.get('parent'): add(f'<p>Continued from № {cfg["parent"]}</p>')
        add(f'<article><small>CHAIR’S RECORD</small><p>{esc(e.get(("Summary",0),"Session incomplete. Refresh for new contributions."))}</p></article>')
        if cfg['lab']:
            add('<h2>Graph laboratory</h2><div class=scroll><table>')
            for line in cfg['lab'].splitlines():
                if line.startswith('|') and '---' not in line:
                    add('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in line.strip('|').split('|'))+'</tr>')
            add('</table></div><p>All labeled simple graphs of each size. The queue check applies to two colors only.</p>')
            if 'Five-vertex' in cfg['lab']: add('<p>'+esc(cfg['lab'].split('Five-vertex')[-1].split('. ',1)[-1])+'</p>')
        add('<h2>Discussion</h2>')
        for j,m in enumerate(cfg['team']):
            i=m['id']
            reviewer=cfg['team'][j-1]
            add(f'<details open><summary>{esc(m["profile"].splitlines()[0])} · {esc(m["model"])}</summary><p>{esc(e.get(("Opening",i),"Pending"))}</p><blockquote><b>Review · {esc(reviewer["profile"].splitlines()[0])}</b><p>{esc(e.get(("Review",reviewer["id"]),"Pending"))}</p></blockquote></details>')
            if not offline and ('Opening',i) in e: add(panel.new(TOKEN,sid,i,e['Opening',i]))
    else: add('<h1>Gather the researchers</h1><p>Run the scripted demo for a computational experiment, or connect a model for a new question.</p>')
    add('</section></main>')
    if not offline: add(panel.render(TOKEN,HOME,institute.profiles()))
    add('</body></html>')
    return ''.join(parts)

def worker(args):
    global status,lean
    try:
        if args[0]=='advance':
            finished=director.run(HOME,args[1])
            status=f'Completed {len(finished)} ready steps.'
            return
        if args[0]=='proof': lean=proof.check()
        else:
            result=subprocess.run([sys.executable,'-X','utf8',str(ROOT/('compare.py' if args[0]=='compare' else 'institute.py')),*(['run']+args[1:] if args[0]=='compare' else args)],capture_output=True,encoding='utf8')
            if result.returncode:
                status='Stopped • '+result.stderr[-380:]
                return
        status='Completed'
    except Exception as err: status='Stopped • '+str(err)
    finally: LOCK.release()
class UI(BaseHTTPRequestHandler):
    def valid(self): return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
    def do_GET(self):
        if self.valid() and self.path.startswith('/review/'):
            import re
            name=self.path[len('/review/'):]
            if not re.fullmatch(r'comparison-[0-9]{8}-[0-9]{6}-[a-f0-9]{6}',name): return self.send_error(404)
            path=HOME/name/'review.html'
            if not path.is_file() or path.is_symlink() or path.parent.is_symlink(): return self.send_error(404)
            data=path.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'")
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(data)
            return
        if self.valid() and urlsplit(self.path).path in ('/local20','/endpoint20','/proof28'):
            mode='local' if self.path.startswith('/local20') else 'endpoint'
            try:
                if urlsplit(self.path).path=='/proof28':
                    report=json.loads((ROOT/'Studio28/results.json').read_text(encoding='utf8'))
                    data=algebra28.render(report,TOKEN).encode()
                else:data=research20.render(HOME,mode,TOKEN).encode()
            except (ValueError,sqlite3.Error):return self.send_error(409)
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Security-Policy',"default-src 'none'; font-src data:; connect-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(data)
            return
        if self.valid() and self.path in ('/performance','/boards'):
            data=(terminal13.render(TOKEN) if self.path=='/boards' else evaluate12.page(HOME)).encode()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Security-Policy',"default-src 'none'; font-src data:; connect-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(data)
            return
        if self.valid() and self.path in ('/atlas','/policy-lab'):
            import policy_lab
            try:data=(policy_lab.render(HOME) if self.path=='/policy-lab' else atlas.render(director.output(HOME,'summarize'))).encode()
            except ValueError:return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(data)
            return
        if self.valid() and self.path=='/workbook':
            import compare
            data=compare.workbook().encode()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)
            return
        if not self.valid() or urlsplit(self.path).path!='/': return self.send_error(404)
        val=parse_qs(urlsplit(self.path).query).get('id',[''])[0]
        data=page(int(val) if val.isdecimal() and len(val)<15 else None).encode()
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)
    def do_POST(self):
        global status
        if self.valid() and self.path=='/check28':
            if self.headers.get('X-Board-Token')!=TOKEN:return self.send_error(403)
            try:
                n=int(self.headers.get('Content-Length',0))
                if not 0<n<=4000:return self.send_error(400)
                d=json.loads(self.rfile.read(n))
                result=algebra28.check(d['lhs'],d['rhs'])
                code=200
            except (ValueError,TypeError,KeyError,ImportError) as err:
                result={'error':str(err)}
                code=400
            self.send_response(code)
            self.send_header('Content-Type','application/json')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
            return
        if self.valid() and self.path=='/run20':
            if self.headers.get('X-Board-Token')!=TOKEN:return self.send_error(403)
            if (HOME/'STOP20').exists() or not LOCK.acquire(False):return self.send_error(409)
            try:research20.run(HOME,'local')
            except (OSError,ValueError,sqlite3.Error):return self.send_error(409)
            finally:LOCK.release()
            self.send_response(204)
            self.end_headers()
            return
        if self.valid() and self.path=='/board-step':
            if self.headers.get('X-Board-Token')!=TOKEN:return self.send_error(403)
            try:
                n=int(self.headers.get('Content-Length',0))
                if not 0<n<=40000:return self.send_error(400)
                d=json.loads(self.rfile.read(n))
                data=json.dumps(terminal13.ask(d['member'],d['question'],d['notes'])).encode()
            except (ValueError,TypeError,IndexError,KeyError,OSError):
                return self.send_error(400,'Check model setup, input length and request limit.')
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(data)
            return
        if not self.valid() or self.path!='/start': return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<2000000: raise ValueError()
            fields=parse_qs(self.rfile.read(size).decode())
            if fields.get('token')!=[TOKEN]: return self.send_error(403)
            job=fields['job'][0]
            if job.startswith('room_'):
                try:status=room11.submit(HOME/'collective',job,fields)
                except (OSError,subprocess.SubprocessError,ValueError,sqlite3.Error):
                    return self.send_error(400,'Check Node.js 22.22+, field sizes, source ID and exact quotations.')
                self.send_response(303)
                self.send_header('Location','/#room')
                self.end_headers()
                return
            if job=='prepare10':
                case=fields.get('case',[''])[0].strip()
                paper=fields.get('paper',[''])[0].strip()
                if paper and not case:return self.send_error(400,'Include a project to define the scope.')
                if case and not isinstance(json.loads(case),dict):return self.send_error(400,'Supply a project object.')
                try:
                    w=bridge.prepare(HOME/'feynman',json.loads(case) if case else None,paper or None)
                except (OSError,subprocess.SubprocessError,ValueError):
                    return self.send_error(400,'Unable to prepare. Check Node.js, valid project fields and paper size.')
                status='Prepared locally · '+str(w)
                self.send_response(303)
                self.send_header('Location','/')
                self.end_headers()
                return
            if job=='chat':
                try: sid,created=exchange.ingest(HOME,json.loads(fields['packet'][0]))
                except (TypeError,KeyError,ValueError,RecursionError): return self.send_error(400,'Invalid or incomplete seminar packet.')
                status='Imported as unverified chat.' if created else 'Already in the journal.'
                self.send_response(303)
                self.send_header('Location',f'/?id={sid}')
                self.end_headers()
                return
            if job in ('new','import','decide'):
                field=lambda k: fields[k][0]
                try:
                    if job=='decide':
                        lessons.decide(HOME,int(field('item')),int(field('seq')),field('state'),field('note'))
                        status='Decision saved.'
                    elif job=='import':
                        count=lessons.submit(HOME,json.loads(field('batch')))
                        status=f'Imported {count} pending notes. Duplicates skipped.'
                    else:
                        sid=int(field('sid'))
                        i=int(field('member'))
                        if not any(n==sid and ('Opening',i) in ent for n,_,ent in records()): raise ValueError('Unknown opening')
                        record={k:field(k) for k in ('claim','topic','correction','evidence')}
                        count=lessons.submit(HOME,[dict(record,member=i)],f'Session {sid} • member {i}')
                        status='Saved for review.' if count else 'Already submitted.'
                except (ValueError,TypeError,KeyError,RecursionError):
                    return self.send_error(400,'Invalid submission or stale decision. Refresh and check all fields.')
                self.send_response(303)
                self.send_header('Location','/#lessons')
                self.end_headers()
                return
            if job in ('initialize','proposal','timing','study9'):
                if job=='study9':director.seed9(HOME)
                elif job=='initialize':director.seed(HOME)
                elif job=='proposal':director.submit(HOME,json.loads(fields['doc'][0]),int(fields['rank'][0]))
                else:director.schedule(HOME,fields['key'][0],int(fields['rank'][0]),int(fields['delay'][0]))
                status='Agenda updated.'
                self.send_response(303)
                self.send_header('Location','/#agenda')
                self.end_headers()
                return
            if job=='advance':
                steps=int(fields['steps'][0])
                if not 1<=steps<=100:raise ValueError()
                args=[job,steps]
            elif job in ('demo','proof'): args=[job]
            elif job=='compare' and model:
                ids=list(dict.fromkeys(map(int,fields['members'][0].split(','))))
                if not ids or not set(ids)<=set(range(1,11)): raise ValueError()
                args=['compare','--members='+','.join(map(str,ids))]
            elif job=='run' and model:
                ids=list(dict.fromkeys(map(int,fields['members'][0].split(','))))
                n=int(fields['rounds'][0])
                if len(ids)<2 or not set(ids)<=set(range(1,11)) or not 1<=n<=5: raise ValueError()
                args=['run','--question='+fields['q'][0],'--members='+','.join(map(str,ids)),'--rounds='+str(n)]
                if 'lessons' in fields: args.append('--lessons')
                if 'sources' in fields: args.append('--sources')
                if 'parent' in fields: args+=['--parent',str(int(fields['parent'][0]))]
            else: raise ValueError()
        except (KeyError,ValueError,TypeError,RecursionError): return self.send_error(400)
        if not LOCK.acquire(False): return self.send_error(409,'A session is already running')
        status='Working • Refresh for progress'
        threading.Thread(target=worker,args=(args,)).start()
        self.send_response(303)
        self.send_header('Location','/')
        self.end_headers()
if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',0),UI) as server:
        url=f'http://127.0.0.1:{server.server_port}/'
        print(url,flush=True)
        webbrowser.open(url)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
