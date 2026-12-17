"""Fixed finite enumeration. One bit per labeled simple graph on seven vertices."""
from itertools import combinations,product,permutations
from functools import reduce
from operator import and_,or_
import json

def run(return_masks=False):
    vertices=range(7)
    pairs=list(combinations(vertices,2))
    n=2**len(pairs)
    universe=(1<<n)-1
    # Position m of column j is one iff bit j of graph mask m is set.
    col={}
    for j,p in enumerate(pairs):
        step=1<<j
        width=max(8,2*step)
        block=sum(((1<<step)-1)<<k for k in range(step,width,2*step))
        col[p]=int.from_bytes(block.to_bytes(width//8,'little')*(n//width),'little')
    def e(u,v): return col[min(u,v),max(u,v)]
    cliques=reduce(or_,(reduce(and_,(e(a,b) for a,b in combinations(t,2))) for t in combinations(vertices,4)))
    # Canonicalize colors by first appearance.
    possible=0
    for tail in product(range(3),repeat=6):
        colors=(0,)+tail
        if 2 in colors and (1 not in colors or colors.index(1)>colors.index(2)):continue
        bad=reduce(or_,(col[a,b] for a,b in pairs if colors[a]==colors[b]))
        possible|=universe^bad
    wheels=0
    for hub in vertices:
        for rim in combinations(sorted(set(vertices)-{hub}),5):
            spokes=reduce(and_,(e(hub,v) for v in rim))
            for rest in permutations(rim[1:]):
                if rest[0]>rest[-1]: continue
                path=(rim[0],)+rest+(rim[0],)
                wheels|=reduce(and_,(e(a,b) for a,b in zip(path,path[1:])),spokes)
    assert not possible & (cliques|wheels)
    failures=universe^(possible|cliques)
    extra=failures & ~wheels
    if return_masks:
        buf=extra.to_bytes(n//8,'little')
        return [8*j+k for j,b in enumerate(buf) if b for k in range(8) if b&(1<<k)]
    mask=(extra & -extra).bit_length()-1
    return dict(total=n,three_colorable=possible.bit_count(),four_clique=cliques.bit_count(),
                exceptions=failures.bit_count(),exceptions_with_wheel=(failures&wheels).bit_count(),
                exceptions_without_wheel=extra.bit_count(),witness=[[u+1,v+1] for j,(u,v) in enumerate(pairs) if mask>>j&1])
if __name__=='__main__':print(json.dumps(run(),indent=2))
