"""Per-role model names, never credentials or endpoint addresses."""
from pathlib import Path
import os,json,re
ROOT=Path(__file__).resolve().parent

def config():
    path=Path(os.getenv('RENAISSANCE_MODELS_FILE',ROOT/'models12.json'))
    obj=json.loads(path.read_text(encoding='utf8'))
    if not isinstance(obj,dict) or any(k not in {str(n) for n in range(1,11)} for k in obj):
        raise ValueError('Use member IDs 1–10 for model assignments.')
    for value in obj.values():
        if not isinstance(value,dict) or set(value)-{'seminar','feynman'}:raise ValueError('Only model names belong in the assignments file.')
        if any(not isinstance(m,str) or m and not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.:/@+-]{0,159}',m) for m in value.values()):
            raise ValueError('Use a model identifier, not flags or credentials.')
    return obj

def choose(i,kind,default=None):
    if kind not in ('seminar','feynman'):raise ValueError('Unknown engine')
    env='RENAISSANCE_MODEL' if kind=='seminar' else 'RENAISSANCE_FEYNMAN_MODEL'
    return os.getenv(f'{env}_{i}') or config().get(str(i),{}).get(kind) or default or os.getenv(env)
