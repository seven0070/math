"""Finite, fixed graph jobs. All vertices are numbered from 1."""
from itertools import combinations, permutations, product
from collections import Counter
import seven
PAIRS=list(combinations(range(1,8),2))
BIT={p:1<<i for i,p in enumerate(PAIRS)}
def edges(mask):
    return [e for e in PAIRS if BIT[e]&mask]
def scan(_):
    return seven.run(return_masks=True)
def deletions(d):
    pool=set(d['scan'])
    # Deletion cannot introduce either forbidden subgraph. Thus leaving the
    # exception set after deleting one edge is equivalent to being 3-colorable.
    return {str(m):[m^BIT[e] for e in edges(m) if m^BIT[e] in pool] for m in sorted(pool)}
def orbits(d):
    left=set(d['scan'])
    result=[]
    while left:
        m=min(left)
        pairs=edges(m)
        orbit={sum(BIT[tuple(sorted((p[a-1],p[b-1])))] for a,b in pairs)
               for p in permutations(range(1,8))}
        if not orbit<=left:raise ArithmeticError('Relabeling closed-set check failed')
        result.append(dict(mask=m,size=len(orbit),members=sorted(orbit)))
        left-=orbit
    return result
def count_colors(pairs):
    return sum(all(x[a-1]!=x[b-1] for a,b in pairs) for x in product(range(3),repeat=7))
def check(d):
    checked=[]
    for o in d['orbits']:
        m=o['mask']
        pairs=edges(m)
        if count_colors(pairs):raise ArithmeticError('Colorable representative')
        counts=[count_colors([e for e in pairs if e!=removed]) for removed in pairs]
        zeros=[m^BIT[e] for e,n in zip(pairs,counts) if not n]
        if zeros!=d['deletions'][str(m)]:raise ArithmeticError('Deletion mismatch')
        if any(len(d['deletions'][str(x)])!=len(zeros) for x in o['members']):
            raise ArithmeticError('Orbit inconsistency')
        checked.append(counts)
    return checked
def summarize(d):
    index={m:i for i,o in enumerate(d['orbits']) for m in o['members']}
    classes=[]
    for i,o in enumerate(d['orbits']):
        m=o['mask']
        dest=Counter(index[x] for x in d['deletions'][str(m)])
        row=dict(mask=m,size=o['size'],edges=edges(m),colorings=d['check'][i],
                 minimal=not dest,targets={str(j):n for j,n in sorted(dest.items())})
        classes.append(row)
    return dict(total=len(d['scan']),tested=sum(len(edges(m)) for m in d['scan']),
                minimal=sum(r['size'] for r in classes if r['minimal']),classes=classes)
JOBS=dict(scan=scan,deletions=deletions,orbits=orbits,check=check,summarize=summarize)
