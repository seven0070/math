"""Bounded six-vertex classroom experiment. No generated code is executed."""
from itertools import combinations, permutations, product
from functools import lru_cache
from collections import Counter
from random import Random

V=range(6)
E=list(combinations(V,2))
def edges(mask):
    if type(mask)!=int or not 0<=mask<32768:raise ValueError('Expected a six-vertex mask.')
    return [e for j,e in enumerate(E) if mask>>j&1]

@lru_cache(None)
def split():
    maps=[[1<<E.index(tuple(sorted((p[a],p[b])))) for a,b in E] for p in permutations(V)]
    seen=set()
    shapes=[]
    for m in range(32768):
        if m in seen:continue
        shapes.append(m)
        bits=[i for i in range(15) if m>>i&1]
        seen.update(sum(p[i] for i in bits) for p in maps)
    Random(2026).shuffle(shapes)
    return tuple(shapes[:96]),tuple(shapes[96:])

@lru_cache(None)
def certificate(m):
    # Partition vertices into independent blocks, using order of first occurrence.
    es=edges(m)
    bins=[0]*4
    def visit(labels,k):
        v=len(labels)
        if v==6:
            bins[k]+=1
            return
        for c in range(min(3,k+1)):
            if all(labels[u]!=c for u,w in es if w==v):
                visit(labels+[c],max(k,c+1))
    visit([],0)
    return tuple(bins[1:])

def total(parts):
    return sum(a*b for a,b in zip(parts,(3,6,6)))

@lru_cache(None)
def enumerate_all(m):
    es=edges(m)
    return sum(all(s[u]!=s[v] for u,v in es) for s in product(range(3),repeat=6))

def verify(m,parts,count):
    return (type(count)==int and type(parts) in (list,tuple) and all(type(n)==int for n in parts)
            and tuple(parts)==certificate(m) and total(parts)==count==enumerate_all(m))

@lru_cache(None)
def features(m):
    es=edges(m)
    deg=sorted(sum(v in e for e in es) for v in V)
    tri=sum(all(e in es for e in combinations(t,2)) for t in combinations(V,3))
    squares=0
    for u,v in E:
        k=sum(tuple(sorted((u,w))) in es and tuple(sorted((v,w))) in es for w in V)
        squares+=k*(k-1)//2
    return (*deg,len(es),tri,squares//2)

@lru_cache(None)
def model(i):
    # Fixed subspace weights and reproducible subsampling for ten distinct regressors.
    train,_=split()
    rng=Random(100+i)
    weights=[rng.randint(1,6) for _ in range(9)]
    data=[(features(m),total(certificate(m)),m) for m in rng.sample(train,72)]
    return weights,data

def predict(i,m):
    weights,data=model(i)
    x=features(m)
    ranks=sorted((sum(w*(a-b)**2 for w,a,b in zip(weights,x,y)),t,n) for y,t,n in data)
    nearest=ranks[:3]
    guess=sorted(t for d,t,n in nearest)[1]
    return dict(count=guess,work='Three nearest training graphs give '+', '.join(str(t) for d,t,n in nearest)+'. Median = '+str(guess)+'.',neighbors=[n for d,t,n in nearest])
