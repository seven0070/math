"""Small, auditable numerical probes. The solver only receives question text."""
from itertools import product
from math import comb
from functools import lru_cache

@lru_cache(None)
def partitions(n,k):
    if n==0: return 1
    if n<0 or k==0: return 0
    return partitions(n,k-1)+partitions(n-k,k)

def cases(i):
    for n in (5,8):
        if i==1:
            yield (f'An undirected complete graph on {n} vertices has adjacency lists. Scan every list once, reading each neighbor entry once. How many entries are read?',n*(n-1),'Each vertex has n−1 neighbors. Both appearances of each edge count.')
        if i==2:
            yield (f'Exactly one of {n} sealed boxes has a coin. Opening a box tells whether it contains the coin. How many openings are necessary in the worst case to identify its box with certainty?',n-1,'After n−2 misses two boxes remain possible. After n−1 misses the last box is forced.')
        if i==3:
            word='1011' if n==5 else '111010'
            x=0
            for b in word: x=(2*x+int(b))%7
            yield (f'Start at state 0. Read {word} left to right. For each bit b replace state s by the remainder of 2s+b modulo 7. What is the final state?',x,'This recurrence reads a binary integer while retaining only its remainder modulo 7.')
        if i==4:
            yield (f'How many unordered sums of positive integers equal {n}? Include {n} alone.',partitions(n,n),'Split partitions by whether they contain the largest allowed summand. Count the empty sum once when the remainder reaches zero.')
        if i==5:
            actual=sum(all(x!=y for x,y in zip(a,a[1:])) for a in product(range(3),repeat=n))
            yield (f'How many graph homomorphisms send the path on {n} labeled vertices to the loopless triangle with three labeled vertices?',actual,'Choose among three images for the first vertex. Each next image must differ from its predecessor, leaving two choices.')
        if i==6:
            yield (f'A sends a light signal when its clock reads 2. It returns at {2*n+2} on that clock after instantaneous reflection at B. With equal outward and return times, what should the synchronized B clock show at reflection?',n+2,'Take the midpoint between departure and return readings. Equal travel time is an explicit assumption.')
        if i==7:
            yield (f'For f(x)=x², find the limit of (f({n}+h)−f({n}))/h as h tends to zero.',2*n,'Expand the square and cancel h for nonzero h before taking the limit.')
        if i==8:
            yield (f'How many integers x from 0 through {3*n-1} satisfy 6x ≡ 3 modulo {3*n}?',sum((6*x-3)%(3*n)==0 for x in range(3*n)),'A solution exists exactly when gcd(6, modulus) divides 3. When it exists the number of residues is that gcd.')
        if i==9:
            yield (f'At least how many edge-disjoint nonempty trails are needed to cover every edge of the complete graph on {n} vertices exactly once? Closed trails are permitted.',max(1,n//2 if n%2==0 else 0),'Every odd vertex needs an endpoint. Pair the odd vertices using temporary extra edges, take an Euler circuit, then cut at those edges. With no odd vertices one circuit suffices.')
        if i==10:
            yield (f'{n} distinct counters each go into exactly one of two labeled drawers. Both drawers must be nonempty. How many assignments are possible?',sum(comb(n,k) for k in range(1,n)),'Each counter has two choices. Exclude the two assignments with an empty drawer.')
