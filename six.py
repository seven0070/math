"""Exhaustive, fixed six-vertex teaching experiment. No model input."""
from itertools import combinations,product,permutations
from collections import Counter

def run():
    V=range(6)
    pairs=list(combinations(V,2))
    lookup={p:1<<i for i,p in enumerate(pairs)}
    def edge(a,b): return lookup[tuple(sorted((a,b)))]
    cliques=[sum(edge(u,v) for u,v in combinations(t,2)) for t in combinations(V,4)]
    forbidden={sum(edge(u,v) for u,v in pairs if labels[u]==labels[v]) for labels in product(range(3),repeat=6)}
    wheels=set()
    for hub in V:
        for rim in permutations(set(V)-{hub}):
            wheels.add(sum(edge(hub,x)+edge(x,y) for x,y in zip(rim,rim[1:]+rim[:1])))
    counts=Counter()
    failures=set()
    for mask in range(1<<15):
        colorable=any((mask & f)==0 for f in forbidden)
        clique=any((mask & c)==c for c in cliques)
        counts[colorable,clique]+=1
        if not colorable and not clique: failures.add(mask)
    return dict(total=sum(counts.values()),three_colorable=counts[True,False]+counts[True,True],
        with_four_clique=counts[False,True]+counts[True,True],colorable_with_four_clique=counts[True,True],
        exceptions=len(failures),labeled_wheels=len(wheels),exact_match=failures==wheels)
if __name__=='__main__': print(run())
