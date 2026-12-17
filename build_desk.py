from institute import ROOT,profiles
import json
from exchange import validate
def js(obj):
    return json.dumps(obj,ensure_ascii=False).replace('<','\\u003c')
example=validate(json.loads((ROOT/'example6.json').read_text(encoding='utf8')))
text=(ROOT/'studio.template').read_text(encoding='utf8').replace('TEAM_DATA',js(profiles())).replace('SAMPLE_DATA',js(example))
(ROOT/'SeminarDesk.html').write_text(text,encoding='utf8')
