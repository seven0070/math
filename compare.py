"""Paired profile comparison and offline seminar workbook."""
from pathlib import Path
import argparse,datetime,html,json,os,random,secrets,sys
from cases import cases
from institute import profiles,call,ROOT
import budget
esc=html.escape
def header(title,subtitle):
    return [(ROOT/'style.html').read_text(encoding='utf8'),
            '<header>RENAISSANCE &nbsp; / &nbsp; 04 <span>Research methods</span></header>',
            '<h1>'+esc(title)+'</h1><p>'+esc(subtitle)+'</p>']
def workbook():
    parts=header('Ten minds, twenty questions','Explore each method, solve the two problems, then open the answer keys. These are modern exercises written for simulated roles. The references link to historical works or catalogue records. No live model scores appear here.')
    add=parts.append
    urls=json.loads((ROOT/'sources.json').read_text())
    team=profiles()
    add('<nav class=bar>'+' · '.join(f'<a href="#m{i}">{esc(p.splitlines()[0])}</a>' for i,p in team.items())+'</nav>')
    for i,p in team.items():
        name,role,_,ref,method,question=p.splitlines()[:6]
        note=(ROOT/f'archive/{i:02d}-note.txt').read_text(encoding='utf8').splitlines()[1]
        add(f'<main id="m{i}"><aside><small>RESEARCHER {i:02}</small><h2>{esc(name)}</h2><b>{esc(role)}</b><p>{esc(method)}</p><a rel="noreferrer" target="_blank" href="{esc(urls[i-1])}">{esc(ref)}</a><details><summary>Editorial context</summary><p>{esc(note)}</p></details></aside><section>')
        add('<article>'+esc(question)+'</article>')
        for j,(q,key,reason) in enumerate(cases(i),1):
            add(f'<p><small>EXERCISE {i:02}.{j}</small><br>{esc(q)}</p><details><summary>Check answer</summary><h2>{key}</h2><p>{esc(reason)}</p></details>')
        add('</section></main>')
    return ''.join(parts)+'</body></html>'

def score(text,answer):
    try:
        obj=json.loads(text)
        if type(obj)!=dict or type(obj.get('answer'))!=int or not isinstance(obj.get('explanation'),str) or not obj['explanation'].strip(): return 'invalid'
        return 'correct' if obj['answer']==answer else 'wrong'
    except (ValueError,TypeError): return 'invalid'

def report(data):
    parts=header('Paired response review',f"Model {data['model']} · Seed {data['seed']} · {len(data['pairs'])} of {data['planned']} pairs complete. Read both answers before revealing the labels. Exact integer scoring cannot assess the argument. Style may reveal a role.")
    tally={'profile':[],'baseline':[]}
    for num,pair in enumerate(data['pairs'],1):
        parts.append(f'<h2>Pair {num}</h2><p>{esc(pair["question"])}</p>')
        reveal=[]
        for letter,response in zip('AB',pair['responses']):
            role=response['role']
            mark=response['score']
            tally[role].append(mark)
            parts.append(f'<article><small>{letter}</small><p>{esc(response["text"])}</p></article><br>')
            reveal.append(f'{letter} · {role} · {mark}')
        parts.append(f'<details><summary>Reveal labels and answer</summary><b>{esc(pair["name"])}</b><p>{esc(" / ".join(reveal))}</p><p>{pair["answer"]} — {esc(pair["reason"])}</p></details>')
    parts.append('<details><summary>Reveal overall scores</summary>')
    for role,marks in tally.items():
        parts.append(f'<p>{role} · {marks.count("correct")} correct · {marks.count("wrong")} wrong · {marks.count("invalid")} invalid</p>')
    parts.append('<p>Each pair uses the same model identifier. Two tailored exercises per profile cannot establish historical fidelity or general improvement. A longer prompt, randomness or prior familiarity may affect scores.</p></details></body></html>')
    return ''.join(parts)

def run(ids,model,seed,home):
    team=profiles()
    if not ids or not set(ids)<=team.keys() or not model: raise ValueError('Provide a model and valid member IDs.')
    budget.require(4*len(ids))
    rng=random.Random(seed)
    dest=home/('comparison-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(3))
    dest.mkdir(parents=True,mode=0o700)
    print(dest,flush=True)
    data=dict(seed=seed,model=model,planned=len(ids)*2,pairs=[],profiles={i:team[i] for i in ids})
    rule='Solve the exercise. Give only a JSON object with an integer field "answer" and a short string "explanation" justifying it. Do not name people or describe your role.'
    data['instruction']=rule
    def save():
        for filename,content in [('results.json',json.dumps(data,ensure_ascii=False,indent=2)),('review.html',report(data))]:
            tmp=dest/(filename+'.tmp')
            tmp.write_text(content,encoding='utf8')
            tmp.replace(dest/filename)
    save()
    for i in ids:
        for q,key,reason in cases(i):
            order=['baseline','profile']
            rng.shuffle(order)
            pair=dict(name=team[i].splitlines()[0],question=q,answer=key,reason=reason,responses=[])
            for role in order:
                system=rule if role=='baseline' else team[i]+'\n'+rule
                text=call(model,system,q)
                pair['responses'].append(dict(role=role,text=text,score=score(text,key)))
            data['pairs'].append(pair)
            save()
    return dest
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['workbook','run'])
    ap.add_argument('--model',default=os.getenv('RENAISSANCE_MODEL'))
    ap.add_argument('--members',default='1,2,3,4,5')
    ap.add_argument('--seed',type=int,default=42)
    args=ap.parse_args()
    try:
        home=Path(os.getenv('RENAISSANCE_HOME',Path.home()/'RenaissanceJournal'))
        if args.action=='workbook':
            home.mkdir(parents=True,exist_ok=True)
            out=home/'Workbook4.html'
            out.write_text(workbook(),encoding='utf8')
            print(out)
        else: run(list(dict.fromkeys(map(int,args.members.split(',')))),args.model,args.seed,home)
    except (OSError,ValueError,KeyError,IndexError,TypeError) as e: sys.exit(str(e))
