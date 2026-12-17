"""Render the completed graph agenda without external libraries."""
from pathlib import Path
from itertools import permutations
from math import sin,cos,pi
import json
ROOT=Path(__file__).resolve().parent
def layout(edges):
    # Choose a circular vertex order minimizing crossings between disjoint edges.
    def score(order):
        pos={v:i for i,v in enumerate(order)}
        arcs=[sorted((pos[x],pos[y])) for x,y in edges]
        return sum(a<c<b<d or c<a<d<b for j,(a,b) in enumerate(arcs) for c,d in arcs[:j])
    order=min(((1,)+p for p in permutations(range(2,8))),key=score)
    return {v:[round(210+163*sin(i*2*pi/7)),round(205-163*cos(i*2*pi/7))] for i,v in enumerate(order)}
def render(result):
    rows=result['classes']
    if [r['size'] for r in rows]!=[840,630,1260,2520,2520,1260,360] or result['minimal']!=1470:raise ValueError('Unexpected classification. Review data before publishing.')
    data=[dict(r,layout=layout(r['edges'])) for r in rows]
    return (ROOT/'atlas.template').read_text(encoding='utf8').replace('ATLAS_DATA',json.dumps(data).replace('<','\\u003c'))
def write(folder,result):
    dest=folder/'GraphAtlas.html'
    dest.write_text(render(result),encoding='utf8')
    return dest
