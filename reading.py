import re
from pathlib import Path

def retrieve(i,question,folder=Path(__file__).with_name('archive')):
    keys=set(re.findall(r'\w{4,}',question.casefold()))
    hits=[]
    for p in sorted(folder.glob(f'{i:02d}-*.txt')):
        if p.is_symlink() or p.stat().st_size>1000000: continue
        title,_,body=p.read_text(encoding='utf8').partition('\n')
        for j in range(0,len(body),900):
            excerpt=body[j:j+900].strip()
            if not excerpt: continue
            score=len(keys & set(re.findall(r'\w{4,}',excerpt.casefold())))
            hits.append((score,f'{p.name} • {title[:220]} • offset {j}\n{excerpt}'))
    return [text for _,text in sorted(hits,key=lambda pair:-pair[0])[:2]]
