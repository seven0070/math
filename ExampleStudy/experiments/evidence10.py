"""Independent recount for the supplied project 9. Only fixed local inputs."""
import csv,json
from fractions import Fraction
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
def require(flag,description):
    if not flag:raise ValueError('Evidence check failed — '+description)
def replay(edge_list):
    @lru_cache(None)
    def colorable(edges):
        return any(all(c[u-1]!=c[v-1] for u,v in edges) for c in product(range(3),repeat=7))
    def traverse(edges,trace,weight):
        children=[(e,edges-{e}) for e in sorted(edges) if not colorable(edges-{e})]
        if not children:
            yield dict(edges=len(edges),sequence=trace,weight=str(weight))
        for e,t in children:
            yield from traverse(t,trace+[''.join(map(str,e))],weight/len(children))
    start=frozenset(tuple(map(int,k)) for k in edge_list.split())
    require(not colorable(start),'witness graph must need more than three colors')
    return list(traverse(start,[],Fraction(1)))

def audit(root=ROOT):
    items=defaultdict(list)
    with (root/'outcomes9.csv').open(encoding='utf8',newline='') as stream:
        for row in csv.DictReader(stream):items[int(row['shape_id'])].append(row)
    require(set(items)==set(range(377)),'shape coverage')
    counts=Counter()
    examples=[]
    for key,rows in items.items():
        require(len({r['terminal_edge_count'] for r in rows})==len(rows),'unique outcomes')
        require(len({r['vertex_pairs'] for r in rows})==1,'same starting edges')
        pa,pb=([Fraction(int(r[k+'_numerator']),int(r[k+'_denominator'])) for r in rows] for k in ('step','sequence'))
        require(sum(pa)==sum(pb)==1 and min(pa+pb)>0,'positive unit probability mass')
        if len(pa)<2: continue
        counts['initial' if len(rows[0]['vertex_pairs'].split())<=12 else 'followup']+=1
        if pa==pb:examples.append(key)
    require(counts=={'initial':8,'followup':146} and examples==[339],'training and follow-up groups')
    f=items[339]
    require(f[0]['atlas_name']=='F','shape identity')
    paths=replay(f[0]['vertex_pairs'])
    require(len(paths)==4 and len({tuple(x['sequence']) for x in paths})==4,'four distinct sequences')
    require(all(x['weight']=='1/4' for x in paths),'equal next-move weights')
    require(Counter(x['edges'] for x in paths)=={11:2,12:2},'terminal sizes')
    # Check the actual final edge sets against the two historical representatives.
    from itertools import permutations
    classes=json.loads((root/'classification.json').read_text(encoding='utf8'))['classes']
    for x in paths:
        end=set(f[0]['vertex_pairs'].split())-set(x['sequence'])
        index=0 if x['edges']==12 else 1
        pairs=classes[index]['edges']
        require(any({''.join(sorted((p[u-1],p[v-1]))) for u,v in pairs}==end for p in permutations('1234567')),'terminal relabeling')
        x['shape']='AB'[index]
    for r in f:
        require(all(Fraction(int(r[k+'_numerator']),int(r[k+'_denominator']))==Fraction(1,2) for k in ('step','sequence')),'recorded odds')
    return dict(records=len(items),groups=dict(counts),exceptions=examples,paths=paths)

def article(report):
    lines='\n'.join('- '+' → '.join(t['sequence'])+' ends at '+t['shape']+' with probability '+t['weight']+' under either rule.' for t in report['paths'])
    return f"""# Does the number of reachable shapes determine the odds?

## Abstract

This retrospective check tests the proposed implication that reaching two or more terminal graph shapes guarantees different probabilities under two deletion policies. Shape F refutes that implication.

## Methods

Start with a graph on seven named vertices that needs more than three colors. Delete an edge only when the remaining graph still needs more than three colors. Stop when no such edge remains. Compare choosing a legal edge uniformly at each step with choosing a complete labeled deletion sequence uniformly at the start. Identify final graphs up to relabeling.

The audit grouped outcomes9.csv by graph ID, recomputed the probabilities' equality using rational numbers, then enumerated every legal path of graph 339 directly from its edge list. Each coloring test checked candidate assignments unless it found one that worked. The two terminal shapes were matched to classification.json by explicit vertex permutations.

## Results

Of {report['records']} starting shapes in the saved data, 8 with at most twelve edges and 146 with more edges have at least two reachable terminal shapes. All eight in the first group and 145 in the second show different distributions. The exception is F, which has thirteen edges. An edge such as 12 joins vertices 1 and 2.

{lines}

Each legal first choice has exactly one completion. Both policies assign probability 1/2 to A and 1/2 to B.

## Limitations

This check recounts the saved table and independently tests the exception. It does not regenerate the full graph census. The initial group was used to generate the rule, so agreement there is not independent evidence. The observations concern terminal shapes, not exact labeled graphs. No literature priority or complexity separation is claimed.

## Conclusion

The number of terminal shapes alone cannot decide whether these policies disagree. A better follow-up is to compare the number of complete paths below each legal first move.
"""
