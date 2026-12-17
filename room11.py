from html import escape as esc
import collective as c
from panel import form
import json

def panel(folder,token):
    team=c.roster()
    docs=c.documents(folder) if (folder/'collection.db').exists() else []
    out=['<details id="room"><summary>Institute · ten workspaces and shared library</summary>',
         '<p>Local preparation only. Node.js 22.22 or newer is required. A source on a member shelf is available to that role. Shared items support group discussion.</p>',
         form(token,'room_seed')+'<button>Load the example and ten reading notes</button></form>',
         '<details><summary>Ingest a text or Markdown document</summary>'+form(token,'room_doc'),
         '<label>Title<input required name=title maxlength=240></label><label>Text<textarea required rows=7 name=text maxlength=500000></textarea></label><label>Shelf<select name=owner><option value=0>Shared</option>']
    for k,v in team.items():out.append(f'<option value="{k}">{esc(v["name"])}</option>')
    out.append('</select></label><button>Extract and save</button></form></details>')
    for d in docs:
        key=d['id']
        cards=c.records(folder,key)
        out.append('<details><summary>'+esc(d['title'])+' · '+str(len(cards))+' decisions</summary><p>Document '+key[:12]+'</p>')
        for job,label in [('desk','Export offline roundtable'),('team','Prepare ten individual study folders')]:
            out.append(form(token,'room_'+job)+f'<input type=hidden name=key value="{key}"><button>{label}</button></form>')
        for item in cards:
            out.append('<details><summary>'+esc(team[str(item['member'])]['name'])+' · '+item['decision']+'</summary>')
            for field in ('claim','quote','analysis','challenge'):out.append('<p>'+esc(item[field])+'</p>')
            out.append('</details>')
        out.append('</details>')
    out.append('<details><summary>Import a shared review journal</summary>'+form(token,'room_import')+'<label>Paste transfer JSON<textarea name=packet required rows=6></textarea></label><button>Check excerpts and merge</button></form></details>')
    out.append('<details><summary>Individual shelves</summary>')
    if docs or (folder/'collection.db').exists():
        shared={d['id'] for d in docs}
        for k,v in team.items():
            owned=[d for d in c.documents(folder,int(k)) if d['id'] not in shared]
            out.append('<p>'+esc(v['name'])+' · '+str(len(owned))+' individual items</p>')
            for d in owned:out.append(form(token,'room_one')+f'<input type=hidden name=owner value="{k}"><input type=hidden name=key value="{d["id"]}"><button>Prepare · '+esc(d['title'])+'</button></form>')
    out.append('</details></details>')
    return ''.join(out)
def submit(folder,job,fields):
    field=lambda k:fields[k][0]
    if job=='room_seed':return 'Example loaded · '+c.seed(folder)[:12]
    if job=='room_doc':return 'Added to shelf · '+c.add(folder,[(field('title'),field('text'))],int(field('owner')))[0][:12]
    if job=='room_desk':return 'Open this local file · '+str(c.export(folder,field('key')))
    if job=='room_team':
        c.build(folder,field('key'))
        return 'Ten study folders prepared under '+str(folder)
    if job=='room_one':return 'Prepared · '+str(c.workspace(folder,field('key'),int(field('owner'))))
    if job=='room_import':return 'New journal entries · '+str(c.import_notes(folder,json.loads(field('packet'))))
    raise ValueError('Unknown action')
