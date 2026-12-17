from pathlib import Path
import director,json
def render(folder):
    data=director.output(folder,'probabilities')
    data['rules']=director.output(folder,'conjectures')
    source=Path(__file__).with_name('policy.template').read_text(encoding='utf8')
    return source.replace('POLICY_DATA',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))
def write(folder):
    p=folder/'ConjectureLab.html'
    p.write_text(render(folder),encoding='utf8')
    return p
