"""Finite check for simple, undirected, labeled graphs. No model-generated code runs."""
from itertools import combinations, product
from collections import deque

def check(edges, labels):
    return all(labels[u]!=labels[v] for u,v in edges)

def two(n,edges):
    adj=[[] for _ in range(n)]
    for u,v in edges:
        adj[u].append(v)
        adj[v].append(u)
    c=[None]*n
    for root in range(n):
        if c[root]!=None: continue
        c[root]=0
        queue=deque([root])
        while queue:
            u=queue.popleft()
            for v in adj[u]:
                if c[v] is None:
                    c[v]=1-c[u]
                    queue.append(v)
                elif c[v]==c[u]:
                    return False
    return check(edges,c)

def run():
    lines=['# Graph notebook','All labeled simple undirected graphs on 1 through 5 vertices. Brute force enumerates possible labels until a valid coloring is found or the choices run out. The queue algorithm is cross-checked only for two colors.','|Vertices|Graphs|Two colors suffice|Three colors suffice|Queue disagreements|','|---|---|---|---|---|']
    for n in range(1,6):
        pairs=list(combinations(range(n),2))
        total=2**len(pairs)
        a=b=d=0
        for mask in range(total):
            edges=[e for i,e in enumerate(pairs) if mask>>i&1]
            x,y=[any(check(edges,c) for c in product(range(k),repeat=n)) for k in (2,3)]
            a+=x
            b+=y
            d+=x!=two(n,edges)
        lines.append(f'|{n}|{total}|{a}|{b}|{d}|')
    return '\n'.join(lines+['','Finite checks only. These counts do not settle asymptotic complexity or P versus NP.'])

def followup():
    """Classify all five-vertex graphs by exact number of four-cliques."""
    from collections import Counter
    counts=Counter()
    pairs=list(combinations(range(5),2))
    for mask in range(1024):
        e={p for j,p in enumerate(pairs) if mask>>j&1}
        k=sum(set(combinations(t,2))<=e for t in combinations(range(5),4))
        colorable=any(check(e,c) for c in product(range(3),repeat=5))
        if colorable==bool(k): raise ArithmeticError('Five-vertex counterexample')
        counts[k]+=1
    return ('Five-vertex follow-up • '+', '.join(f'{k} four-clique(s) in {v} graph(s)' for k,v in sorted(counts.items()))+
            '. A graph failed three-coloring exactly when it contained a four-clique in this finite test. This equivalence fails for six vertices. Join a hub to every vertex of a five-cycle. The hub leaves only two colors for the odd cycle, yet no three rim vertices form a triangle.')
if __name__=='__main__': print(run(),followup(),sep='\n\n')
