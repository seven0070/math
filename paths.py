"""Finite enumeration for seven labeled vertices. Edges are individual choices."""
from itertools import permutations,product
from collections import Counter
from fractions import Fraction
from classify import BIT,PAIRS,edges

def outside():
    # Remove all subsets of a properly colored complete tripartite graph.
    table=bytearray([1])*(1<<21)
    for tail in product(range(3),repeat=6):
        c=(0,)+tail
        if 2 in c and (1 not in c or c.index(1)>c.index(2)): continue
        allowed=sum(k for (a,b),k in BIT.items() if c[a-1]!=c[b-1])
        mask=allowed
        while mask:
            table[mask]=0
            mask=(mask-1)&allowed
    table[0]=0
    return table

def extend(_):
    from array import array
    flags=outside()
    owner=array('i',[-1])*len(flags)
    maps=[tuple(BIT[tuple(sorted((p[a-1],p[b-1])))] for a,b in PAIRS) for p in permutations(range(1,8))]
    reps=[]
    for m,present in enumerate(flags):
        if not present or owner[m]>=0: continue
        bits=[j for j in range(21) if (m>>j)&1]
        orbit={sum(t[j] for j in bits) for t in maps}
        for q in orbit:
            if not flags[q] or owner[q]>=0: raise ArithmeticError('Orbit mismatch')
            owner[q]=len(reps)
        reps.append(dict(mask=m,size=len(orbit),edge_count=len(bits)))
    for r in reps:
        m=r['mask']
        r['moves']=[[''.join(map(str,e)),owner[m^BIT[e]]] for e in edges(m) if flags[m^BIT[e]]]
    return reps

def evaluate(rows):
    results={}
    for i in sorted(range(len(rows)),key=lambda j:rows[j]['edge_count']):
        children=[j for _,j in rows[i]['moves']]
        if not children:
            results[i]=({i:Fraction(1)},Counter({i:1}))
            continue
        step=Counter()
        totals=Counter()
        for j in children:
            probabilities,counts=results[j]
            for k,v in probabilities.items():step[k]+=v/len(children)
            totals.update(counts)
        results[i]=step,totals
    out=[]
    for i in range(len(rows)):
        step,totals=results[i]
        n=sum(totals.values())
        complete={k:Fraction(v,n) for k,v in totals.items()}
        if sum(step.values())!=1 or sum(complete.values())!=1:raise ArithmeticError('Not normalized')
        out.append(dict(total=n,agree=step==complete,distribution=[dict(end=k,step=str(step[k]),paths=str(complete[k]),count=totals[k]) for k in sorted(step)]))
    return out

def audit(rows,results):
    """For each target embedding H, every order of deleting E(G) minus E(H) works."""
    from math import factorial
    terminals=[i for i,r in enumerate(rows) if not r['moves']]
    labels={}
    for i in terminals:
        pairs=edges(rows[i]['mask'])
        labels[i]={sum(BIT[tuple(sorted((p[a-1],p[b-1])))] for a,b in pairs)
                   for p in permutations(range(1,8))}
    for row,stats in zip(rows,results):
        expected={}
        for i,subgraphs in labels.items():
            n=sum((row['mask'] & m)==m for m in subgraphs)
            if n:expected[i]=n*factorial(row['edge_count']-rows[i]['edge_count'])
        if expected!={x['end']:x['count'] for x in stats['distribution']}:raise ArithmeticError('Embedding audit failed')
    return len(rows)

def trace(mask):
    """Direct verification for small examples. No class lookup or probability recurrence."""
    from functools import lru_cache
    from classify import count_colors
    @lru_cache(None)
    def allowed(m):return count_colors(edges(m))==0
    if mask.bit_count()>13 or not allowed(mask): raise ValueError('Use a small non-three-colorable example.')
    records=[]
    def walk(m,history,weight):
        moves=[e for e in edges(m) if allowed(m^BIT[e])]
        if not moves:
            records.append(dict(sequence=history,step=str(weight),remaining=m.bit_count()))
        for e in moves:walk(m^BIT[e],history+[''.join(map(str,e))],weight/len(moves))
    walk(mask,[],Fraction(1))
    return records

def features(row,result):
    degree=Counter(v for e in edges(row['mask']) for v in e)
    return {'edges':row['edge_count'],'legal first moves':len(row['moves']),
        'distinct child shapes':len(set(j for _,j in row['moves'])),
        'largest degree':max(degree.values()),'isolated vertices':7-len(degree),
        'reachable terminal shapes':len(result['distribution'])}

def generate(rows,results):
    # Fit univariate implications on a finite prefix. Evaluate every survivor
    # separately on the remaining graphs. No free-form code evaluation.
    stats=[features(r,s) for r,s in zip(rows,results)]
    first=[i for i,s in enumerate(stats) if s['edges']<=12]
    rest=[i for i,s in enumerate(stats) if s['edges']>12]
    hypotheses=[]
    for key in stats[0]:
        for value in sorted({stats[i][key] for i in first}):
            for op,fn in [('=',int.__eq__),('≤',int.__le__),('≥',int.__ge__)]:
                matched=[i for i in first if fn(stats[i][key],value)]
                if len(matched)<3 or len(matched)==len(first):continue
                outcomes={results[i]['agree'] for i in matched}
                if len(outcomes)!=1:continue
                expected=outcomes.pop()
                tests=[i for i in rest if fn(stats[i][key],value)]
                failed=[i for i in tests if results[i]['agree']!=expected]
                sample=min(failed or tests or matched,key=lambda i:(rows[i]['edge_count'],results[i]['total'],i))
                hypotheses.append(dict(rule=f'{key.capitalize()} {op} {value}',expected=expected,
                    initial=len(matched),tested=len(tests),failed=len(failed),sample=sample))
    return sorted(hypotheses,key=lambda x:(-x['failed'],-x['tested'],x['rule']))

def study(d):
    rows=d['universe']
    results=evaluate(rows)
    audited=audit(rows,results)
    original={x['mask']:chr(65+i) for i,x in enumerate(d['summarize']['classes'])}
    for r,s in zip(rows,results):
        r.update(s)
        r['name']=original.get(r['mask'],'')
        r['edges']=[''.join(map(str,e)) for e in edges(r['mask'])]
    f=next(i for i,r in enumerate(rows) if r['name']=='F')
    counter=min((i for i,x in enumerate(rows) if not x['agree']),key=lambda i:(rows[i]['edge_count'],rows[i]['total'],i))
    examples={}
    for i in (f,counter):
        records=trace(rows[i]['mask'])
        if len(records)!=rows[i]['total']:raise ArithmeticError('Trace count mismatch')
        for outcome in rows[i]['distribution']:
            terminal=rows[outcome['end']]['edge_count']
            subset=[x for x in records if x['remaining']==terminal]
            if len(subset)!=outcome['count'] or sum(Fraction(x['step']) for x in subset)!=Fraction(outcome['step']):
                raise ArithmeticError('Trace weights mismatch')
        examples[str(i)]=records
    return dict(rows=rows,audited=audited,original=f,counter=counter,traces=examples)

def conjectures(d):
    rows=d['probabilities']['rows']
    return generate(rows,rows)
TASKS=dict(universe=extend,probabilities=study,conjectures=conjectures)
