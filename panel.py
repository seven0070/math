from html import escape as esc
import lessons

def form(token,job):
    return f'<form method=post action="/start"><input type=hidden name=token value="{token}"><input type=hidden name=job value="{job}">'

def new(token,sid,i,text):
    return '<details><summary>Propose a correction</summary>'+form(token,'new')+f"""
    <input type=hidden name=member value="{i}"><input type=hidden name=sid value="{sid}">
    <label>Topic keywords<input name=topic required maxlength=90></label>
    <label>Claim to check<textarea name=claim required maxlength=1200>{esc(text[:1200])}</textarea></label>
    <label>Correction<textarea name=correction required maxlength=900></textarea></label>
    <label>Evidence or counterexample<textarea name=evidence required maxlength=900></textarea></label>
    <button>Submit for review</button></form></details>"""

def render(token,home,people):
    docs=lessons.records(home)
    h=['<section id="lessons"><h2>Correction register</h2><p>These are human review decisions. Approval does not establish a mathematical proof.</p>',
       '<details><summary>Import offline notes</summary>'+form(token,'import')+'<label>Paste the JSON array exported from ReviewStudio.html<textarea name=batch rows=6 required></textarea></label><button>Import as pending</button></form></details>']
    if not docs:h.append('<p>No proposals yet. Open a discussion to submit one.</p>')
    for r in docs:
        h.append(f"""<details><summary>#{r['id']} · {r['state']} · {esc(people[r['member']].splitlines()[0])} · {esc(r['topic'])}</summary>
        <small>{esc(r['origin'])}</small>""")
        for k in ('claim','correction','evidence'):h.append('<b> '+k.title()+'</b><p>'+esc(r[k])+'</p>')
        for e in r['history']:h.append(f"<p>{e['at']} UTC · {e['state']} · {esc(e['note'])}</p>")
        h.append(form(token,'decide')+f'<input type=hidden name=item value="{r["id"]}"><input type=hidden name=seq value="{r["seq"]}"><label>Review reason<input name=note required maxlength=400></label>')
        actions={'pending':['approved','rejected'],'approved':['retired'],'retired':['pending'],'rejected':['pending']}[r['state']]
        for action in actions:
            label=dict(approved='Approve',rejected='Reject',retired='Retire',pending='Reopen for review')[action]
            h.append(f'<button name=state value={action}>{label}</button>')
        h.append('</form></details>')
    return ''.join(h)+'</section>'
