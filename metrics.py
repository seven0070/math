from collections import Counter,defaultdict
import json,html
from compare import score

def aggregate(home):
    data=defaultdict(Counter)
    skipped=0
    for p in home.glob('comparison-*/results.json'):
        if p.is_symlink() or p.parent.is_symlink(): continue
        try:
            doc=json.loads(p.read_text(encoding='utf8'))
            rows=[]
            if not isinstance(doc['pairs'],list): raise ValueError()
            for pair in doc['pairs']:
                marks={r['role']:score(r['text'],pair['answer']) for r in pair['responses']}
                if len(pair['responses'])!=2 or set(marks)!={'profile','baseline'}: raise ValueError()
                key=str(doc['model']),str(pair['name'])
                x,y=marks['profile']=='correct',marks['baseline']=='correct'
                rows.append((key,Counter(pairs=1,profile=x,baseline=y,only_profile=x and not y,only_baseline=y and not x,invalid='invalid' in marks.values())))
            for key,row in rows:data[key]+=row
        except (OSError,KeyError,ValueError,TypeError,RecursionError): skipped+=1
    return data,skipped

def render(home,sessions):
    esc=html.escape
    modes=Counter((cfg['mode'],('Summary',0) in e) for _,cfg,e in sessions)
    data,skipped=aggregate(home)
    out=['<details><summary>Research activity and paired scores</summary><p>Session totals by source</p>']
    for mode in ['Scripted demo','Imported chat','Model session']:
        out.append(f'<p>{mode} · {modes[mode,True]} complete · {modes[mode,False]} partial</p>')
    if not data:out.append('<p>No scored comparisons yet. Run a comparison to collect paired answers.</p>')
    else:
        out.append('<p>Counts across saved comparisons, including repeated questions. Invalid answers count as incorrect. Invalid pairs contain at least one format error. Scores measure numerical answers only.</p><div class=scroll><table><tr><td>Model</td><td>Member</td><td>Pairs</td><td>Profile correct</td><td>Baseline correct</td><td>Only profile correct</td><td>Only baseline correct</td><td>Invalid pairs</td></tr>')
        for (model,name),r in sorted(data.items()):
            out.append('<tr><td>'+esc(model)+'</td><td>'+esc(name)+'</td>'+''.join(f'<td>{r[k]}</td>' for k in ('pairs','profile','baseline','only_profile','only_baseline','invalid'))+'</tr>')
        out.append('</table></div>')
    if skipped:out.append(f'<p>Unreadable result files skipped · {skipped}</p>')
    return ''.join(out)+'</details>'
