import json,time
from html import escape as esc
import director,panel

def render(folder,token):
    rows=director.status(folder)
    parts=['<details id="agenda"><summary>Research director · '+str(sum(r['status']=='done' for r in rows))+' of '+str(len(rows))+' complete</summary>',
    '<p>Local experiments and research briefs only. No external model calls. Ready jobs run in order of priority. Closing the dashboard stops scheduling after the current batch.</p>',
    panel.form(token,'study9')+'<button>Queue probability study · 8 steps</button></form>',
    panel.form(token,'initialize')+'<button>Queue seven-vertex study</button></form>',
    panel.form(token,'advance')+'<label>Maximum ready steps<input type=number min=1 max=100 value=8 name=steps required></label><button>Run ready jobs</button></form>',
    '<details><summary>Add a project brief</summary>'+panel.form(token,'proposal')+'<label>Paste project JSON from ResearchLab.html<textarea required name=doc rows=6></textarea></label><label>Priority (0–100)<input type=number name=rank min=0 max=100 value=60 required></label><button>Queue local reading and review plan</button></form></details>']
    for r in rows:
        k=r['id']
        parts.append('<details><summary>'+str(r['priority'])+' · '+esc(r['label'])+' · '+esc(r['status'])+'</summary>')
        if r['status']=='done':
            parts.append('<p>Completed '+esc(r['finished'])+' UTC</p>')
            if r['data']:
                obj=director.output(folder,k)
                parts.append('<b>'+esc(obj['action'])+'</b><p>'+esc(obj['prompt'])+'</p>')
                for role in ('lead','reviewer'):
                    parts.append('<details><summary>'+role.title()+' and readings</summary><p>'+esc(obj[role]['profile']+'\n'+'\n'.join(obj[role]['readings']))+'</p></details>')
            if k=='conjectures':
                parts.append('<a href="/policy-lab">Explore probabilities and conjectures</a>')
            if k=='summarize':
                obj=director.output(folder,k)
                parts.append(f'<p>{obj["minimal"]:,} of {obj["total"]:,} graphs are edge-minimal. There are {len(obj["classes"])} shapes in all.</p><a href="/atlas">Explore deletion results</a>')
        else:
            if r['due']:parts.append('<p>Eligible after '+time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime(r['due']))+'</p>')
            parts.append(panel.form(token,'timing')+f'<input type=hidden name=key value="{esc(k)}"><label>Priority<input name=rank type=number min=0 max=100 value="{r["priority"]}" required></label><label>Delay from now in seconds<input type=number name=delay min=0 max=31536000 value=0 required></label><button>Update timing</button></form>')
        parts.append('</details>')
    parts.append('</details>')
    return ''.join(parts)
