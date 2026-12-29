"""Additional independent exact tests. Python 3.11+, standard library. No project imports."""
from fractions import Fraction as F
from itertools import product, combinations
from heapq import heappop, heappush
from collections import Counter
from math import comb
import json

if not __debug__:
    raise RuntimeError("Run without -O")
out = {}
# Ring Z[p] with p^2 = 1-p. Compare signs by squaring only after fixing the signs.
def sign(x):
    a,b=x
    u,v=2*a-b,b  # 2(a+b*p) = u + v sqrt(5)
    t=u if u*u>=5*v*v else v
    return (t>0)-(t<0)
def mul(x,y):
    a,b=x; c,d=y
    return (a*c+b*d,a*d+b*c-b*d)
powers=[(1,0)]
for i in range(12):powers.append(mul(powers[-1],(0,1)))
res=[]
for n in range(1,5):
    counts=[w.bit_count() for w in range(1<<n)] # ones stand for A
    masses=[powers[2*n-k] for k in counts]
    assert tuple(map(sum,zip(*masses)))==(1,0)
    parity=sum((k%2)<<i for i,k in enumerate(counts))
    full=(1<<len(counts))-1
    equal=[]
    for g in range(full+1):
        a,b=1,0
        bits=g
        while bits:
            low=bits&(-bits)
            u,v=masses[low.bit_length()-1]
            a-=2*u;b-=2*v;bits-=low
        s=sign((a,b))
        u,v=powers[3*n]
        rel=sign((s*a-u,s*b-v))
        assert rel>=0
        if rel==0: equal.append(g)
    assert set(equal)=={parity,full^parity}
    res.append(dict(n=n,functions=full+1,equality=len(equal),twice_optimum_in_1_p=powers[3*n]))
out["parity"]=res
# Weighted enumeration of the four-copy events, independent of the marginal formula.
pairs=list(product(range(2),repeat=2))
count=zero=0
for w in product(range(6),repeat=4):
    m=sum(w)
    if not 1<=m<=5:continue
    p=dict(zip(pairs,w))
    u=[sum(p[a,b] for b in range(2)) for a in range(2)]
    v=[sum(p[a,b] for a in range(2)) for b in range(2)]
    defect=sum((m*p[a,b]-u[a]*v[b])**2 for a,b in pairs)
    z=0
    for x,y,s,t in product(pairs,repeat=4):
        if x[0]!=y[0]:continue
        z+=p[x]*p[y]*p[s]*p[t]*((x[1]==y[1])-2*(x[1]==s[1])+(s[1]==t[1]))
    assert defect==z and (z==0)==(w[0]*w[3]==w[1]*w[2])
    zero+=int(z==0);count+=1
out["preparation"]={"integer_tables":count,"independent":zero}

# Dijkstra with positive integer edge weights. Because weights are positive,
# the shortest-predecessor DAG also counts all shortest paths.
def shortest(edges,start,goal):
    q=[(0,start)]
    d={start:0}; way={start:Counter({0:1})}
    while q:
        w,x=heappop(q)
        if w!=d[x]:continue
        if x==goal:return d[x],dict(way[x])
        for y,ds,mult in edges(x):
            assert ds>0
            z=w+ds
            if z<d.get(y,z+1):
                d[y]=z;way[y]=Counter()
                heappush(q,(z,y))
            if z==d[y]:
                for length,num in way[x].items():way[y][length+1]+=mult*num
    raise AssertionError("unreachable")

# First example in PriceChoice.lean. Bits are written in ascending index order in the report.
masks=(1,2,4,8,1+2+16,4+8+16)
answers=[]
for charge in (lambda d:int(d>0),lambda d:d):
    def edges(x):
        for m in masks:yield x^m,charge(m.bit_count()),1
    answers.append(shortest(edges,0,15))
assert answers==[(2,{2:2}),(4,{4:24})]
out['lean_machine']=answers

# Stronger example at every calibration depth k>=2.
# Two endpoints differ in 2k bits. Scale costs by four to stay integral.
def discount(k,d):return min(4*d, 4*k+(d-k))
def verify_shape(k,n):
    for charge in (lambda x:4*x,lambda x:discount(k,x)):
        v=[charge(t) for t in range(n+1)]
        assert v[:k+1]==[4*t for t in range(k+1)]
        slope=[b-a for a,b in zip(v,v[1:])]
        assert slope==sorted(slope,reverse=True) and min(slope)>0
        assert all(v[min(n,a+b)]<=v[a]+v[b] for a,b in product(range(n+1),repeat=2))
price=[]
for k in (2,3,4,5,6,7,8,10,16,32):
    n=2*k+1;verify_shape(k,n)
    both=[]
    for charge in (lambda d:4*d,lambda d:discount(k,d)):
        def by_dist(x):
            # exactly i flips remove a mismatch with the fixed goal
            for d in (*range(1,k+1),n):
                for i in range(max(0,d+x-n),min(d,x)+1):
                    yield x+d-2*i,charge(d),comb(x,i)*comb(n-x,d-i)
        answer=shortest(by_dist,2*k,0)
        if k<=5:
            # Cross-check the orbit reduction on all bit masks, without quotienting.
            masks=[m for m in range(1,2**n) if m.bit_count()<=k or m==2**n-1]
            def raw(x):
                for m in masks:yield x^m,charge(m.bit_count()),1
            assert shortest(raw,0,2**(2*k)-1)==answer
        both.append(answer)
    assert both[0][0]==8*k and both[0][1][2]==comb(2*k,k)
    assert both[1]==(5*(k+1),{2:2})
    price.append(dict(k=k,states=2**n,unit_cost_shortest=2*k,
                    discounted_shortest=str(F(5*(k+1),4)),two_step_ties=[comb(2*k,k),2]))
out["same_duration"]=price

# Integer torus with det ±1. Counts for matrices with det(I−A^m) != 0.
def returns(d,t):
    return abs(1-t+d),abs((1-t+d)*(1+t+d))
def cycle2(A):
    def step(v):
        return tuple(sum(a*b for a,b in zip(row,v))%2 for row in A)
    v=(1,0)
    return len({v,step(v),step(step(v))})==3 and step(step(step(v)))==v
tor=[]
for A in (((0,1),(1,1)),((0,1),(1,3)),((2,1),(1,1))):
    (a,b),(c,d)=A
    assert cycle2(A)
    tor.append(returns(a*d-b*c,a+d))
assert tor==[(1,1),(3,9),(1,5)]
assert all((returns(d,t)[1]==1)==(d==-1 and abs(t)==1)
           for d,t in product((-1,1),range(-100,101)))
out["mod2_transitive_returns"]=tor

# Construct the graphs from scratch. Ordered walks include both orders and repeats.
def audit_graph(parts,missing=None):
    color=[i for i,n in enumerate(parts) for _ in range(n)]
    V=range(len(color))
    adj=[set() for _ in V]
    for x,y in combinations(V,2):
        if color[x]!=color[y] and (x,y)!=missing:adj[x].add(y);adj[y].add(x)
    e=sum(map(len,adj))//2
    tri=sum(len(adj[x]&adj[y]) for x in V for y in adj[x])//6
    w=sum(len(s)**2 for s in adj)
    return adj,[e,tri,w,w-2*e]
G,c=audit_graph([9,11,13]);H,rival=audit_graph([10,10,13],(0,10))
assert c==[359,1287,15708,14990] and rival==[359,1287,15690,14972]
v=0; back=[]
for nb in (False,True):
    law=Counter()
    for u in G[v]:
        options=G[v]-({u} if nb else set())
        for w in options:
            law[w]+=F(1,len(G[v])*len(options))
    assert law==Counter({x:F(1,24) for x in G[v]})
    p=0
    for w,z in law.items():
        for x in G[w]-({v} if nb else set()):
            if x==v:p+=z/len(G[w])
    back.append(F(p))
assert back==[F(23,480),0]
out['scene']={'original':c,'rival':rival,'return_2':[str(x) for x in back]}
print(json.dumps(out,ensure_ascii=False,indent=2))
