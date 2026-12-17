from pathlib import Path
import json
from html import escape as esc
import bridge
def render(w):
    raw=lambda p:json.loads(bridge.read(w/p))
    profiles={i:bridge.read(w/f'roles/{i:02}.md') for i in range(1,11)}
    doc=raw('project.json')
    x=dict(sections=raw('notes/sections.json'),profiles=profiles,workflows=raw('notes/workflows.json'),project=doc,manifest=raw('manifest.json'),commands=raw('requests.json'))
    if x['manifest']['example']:x['audit']=raw('experiments/recount.json')
    return bridge.read(bridge.ROOT/'desk10.template').replace('DATA_10',json.dumps(x,ensure_ascii=False).replace('<','\\u003c'))

def panel(home,token):
    out=['<details><summary>Companion Feynman · local preparation</summary><p>Prepare a study from the included example, or paste a Renaissance project JSON below. With a custom project you may paste a paper in Markdown. Only local files are created. Node.js 22.22 or newer is needed. Model runs require the separate CLI command.</p>',
    f'<form method="post" action="/start"><input type=hidden name=token value="{token}"><label>Project JSON<textarea rows=3 name=case></textarea></label><label>Optional Markdown<textarea name=paper rows=4></textarea></label><button name=job value=prepare10>Prepare research workspace</button></form>']
    base=home/'feynman'
    for path in sorted(base.glob('study-*'),key=lambda p:p.stat().st_mtime,reverse=True)[:20]:
        if path.is_symlink() or not path.is_dir():continue
        out.append('<details><summary>'+esc(path.name)+'</summary><p>'+esc(str(path))+'</p>')
        for key in ['receipt.json','collection.json','notes/sections.json','experiments/recount.json']:
            p=path/key
            if p.is_file() and not p.is_symlink() and path.resolve() in p.resolve().parents and p.stat().st_size<=2000000:
                out.append('<details><summary>'+key+'</summary><pre style="white-space:pre-wrap">'+esc(bridge.read(p)[:10000])+'</pre></details>')
        out.append('</details>')
    return ''.join(out)+'</details>'
