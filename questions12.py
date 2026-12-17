"""New finite practice items. Each numbered form contains the same ten tasks for all roles."""
from cases import partitions
TOPICS=['Resource counts','Worst cases','State transitions','Partitions','Graph maps','Measurement','Limits','Congruences','Graph trails','Counting assignments']
FORMS=12
def question(topic,form):
    if type(topic)!=int or type(form)!=int or not (1<=topic<=10 and 1<=form<=FORMS):
        raise ValueError('Topic must be 1–10 and form 1–12.')
    j=form-1
    n=6+j
    if topic==1:
        r=1+j%4
        q=f'A simple complete graph on {n} vertices loses {"one edge" if r==1 else str(r)+" distinct edges"}. In a symmetric adjacency list, how many neighbor entries remain?'
        a=n*(n-1)-2*r
        why=f'Each undirected edge appears twice. {n} × {n-1} − 2 × {r} = {a}.'
    elif topic==2:
        k=1+j%3
        q=f'Exactly one of {n} boxes contains a coin. One test asks whether any chosen subset of at most {k} unopened boxes contains the coin. What is the fewest tests guaranteeing identification of the box?'
        costs=[0,0]
        for size in range(2,n+1):
            costs.append(1+min(max(costs[b],costs[size-b]) for b in range(1,min(k,size-1)+1)))
        a=costs[n]
        why=f'One candidate costs zero. For each possible group size b up to {k}, consider the worse of the two groups of sizes b and m−b, then minimize and add one test. At m = {n} this gives {a}.'
    elif topic==3:
        word=format(99+13*j,'b')
        mod=7+j%5
        q=f'Start at state 0. Read {word} left to right. For each bit b update s to (2s + b) modulo {mod}. Give the final state.'
        a=int(word,2)%mod
        why=f'The state tracks the binary prefix modulo {mod}. The full binary value is {int(word,2)}, whose remainder is {a}.'
    elif topic==4:
        cap=3+j%4
        q=f'How many unordered sums of positive integers give {n} when no summand exceeds {cap}? Repetition is allowed.'
        a=partitions(n,cap)
        why=f'Split into partitions with and without a part of size k. The two counts are P(n−k,k) and P(n,k−1). With the empty sum counted once, P({n},{cap}) = {a}.'
    elif topic==5:
        q=f'How many proper colorings of a cycle on {n} labeled vertices are there with three named colors? A color may be unused.'
        a=2**n+2*(-1)**n
        why=f'For a fixed first color, track whether the current vertex matches it. The counts (same, different) update to (different, 2×same + different). Start at (1,0), update {n-1} times and multiply different by 3. Result: {a}.'
    elif topic==6:
        t=4+j*3;u=t+2*n+2
        q=f'A pulse leaves station A at time {t} and returns at {u}. Station B holds it for exactly 2 time units before sending it back. Travel times are equal and clocks synchronized. When did it first reach B?'
        a=t+n
        why=f'Subtract the 2-unit delay before halving the round-trip duration. Add {n} to the departure time to obtain {a}.'
    elif topic==7:
        q=f'Let f(x) = x³ − 2x. Evaluate the limit of (f({n}+h) − f({n}))/h as h tends to zero.'
        a=3*n*n-2
        why=f'For nonzero h the quotient is 3×{n}² − 2 + 3×{n}h + h². Its limit is {a}.'
    elif topic==8:
        m=2*n;d=2*(2+j%5);b=2*(1+j%4)
        q=f'Count integers x with 0 ≤ x < {m} satisfying {d}x ≡ {b} modulo {m}.'
        a=sum((d*x-b)%m==0 for x in range(m))
        from math import gcd
        g=gcd(d,m)
        why=f'The greatest common divisor is {g}. If it divides {b}, exactly {g} residue classes work. Otherwise none work. Count: {a}.'
    elif topic==9:
        r=1+j%3
        odd=n-2*r if n%2==0 else 2*r
        q=f'Remove {"one edge" if r==1 else str(r)+" pairwise vertex-disjoint edges"} from the complete graph on {n} vertices. What is the minimum number of nonempty trails needed to use every remaining edge exactly once? Closed trails are allowed.'
        a=max(1,odd//2)
        why=f'The graph stays connected and the number of odd-degree vertices is {odd}. Pairing those vertices with temporary edges and cutting an Euler circuit at them attains the endpoint lower bound, with at least one trail. Result: {a}.'
    else:
        q=f'Distribute {n} distinct tokens among three named boxes. Every box must receive at least one token. How many assignments are possible?'
        a=3**n-3*2**n+3
        why=f'Inclusion–exclusion gives 3^{n} − 3 × 2^{n} + 3 = {a}.'
    return dict(topic=topic,form=form,name=TOPICS[topic-1],question=q,answer=a,reason=why)
def deck():
    return [question(i,f) for i in range(1,11) for f in range(1,FORMS+1)]
