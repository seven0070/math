from pathlib import Path
import json
from institute import ROOT,profiles
def load(name):return json.loads((ROOT/name).read_text(encoding='utf8'))
data=dict(profiles=profiles(),methods=load('methods.json'),links=load('sources.json'),sample=load('project7.json'),results=load('seven.json'))
(ROOT/'ResearchLab.html').write_text((ROOT/'lab.template').read_text(encoding='utf8').replace('LAB_DATA',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')),encoding='utf8')
