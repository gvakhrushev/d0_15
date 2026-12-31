"""Independent small-state audit of shortest raw disagreement and sharp probes."""
from itertools import product
from collections import Counter
from check_exchange import MOVES,require,bill,encode,raw,weighted

def dists(m,edges):
    # The raw first letter belongs to the preparation, not to the m-state set.
    w=[10**6]*m
    w[edges[-2]]=1
    w[edges[-1]]=min(2,w[edges[-1]])
    for _ in range(m):
        for i in range(m):
            for j in (0,1):
                v=edges[2*i+j]
                w[v]=min(w[v],w[i]+1+j)
    return w

def check_all(m):
    worst,tot=0,0
    distribution=Counter()
    for edges in product(range(m),repeat=2*m+2):
        w=dists(m,edges)
        # Enumerate all output tables by the nonempty sets of states
        # where at least one of the two answers is wrong.
        for mask in range(1<<m):
            ways=3**bin(mask).count('1')
            h=min([w[i]+1 for i in range(m) if (mask>>i)&1]+[10**6])
            if h>10**5:
                h=0
            tot+=ways
            distribution[h]+=ways
            worst=max(worst,h)
    require(tot==m**(2*m+2)*2**(2*m) and worst==2*m,distribution)
    print("states",m,"tables with two starts",tot,"first wrong horizon (0 none)",sorted(distribution.items()))

def transform(s,n):
    if not n:return ''.join("A" if b=="B" else "B" for b in s)
    k=0
    for i,b in enumerate(s):
        k+=int(b=="B")
        if k==n:
            return s[:i+1]+transform(s[i+1:],0)
    return s

def relabel(s,n):
    return s[:1]+transform(s[1:],n)

def run(s,h,n):
    out=[]
    goal=relabel(s,n)
    require(relabel(goal,n)==s,s,n)
    while h>0:
        out.append(s[0])
        h-=bill(s[0])
        s=relabel(relabel(s,n)[1:],n)
    require(goal.startswith(''.join(out)),out,goal)
    return ''.join(out)

def bounds(m):
    n=m-1
    trials=0
    first=None
    for D in range(2,2*m+2):
        for p in weighted(D-1):
            for a,b in MOVES:
                for t in raw(2):
                    l=p+a+t+"A"*(D+4)
                    r=p+b+t+"A"*(D+4)
                    trials+=1
                    if run(l,D,n)==run(r,D,n) and first is None:
                        first=(D,p,a,b,t)
    example="A"+"B"*n+"A"*(2*m+2)
    require(run(example,2*m,n)!=example[:m+1],example)
    require(run(example,2*m-1,n)==example[:m],example)
    require(first and first[0]==2*m+1,m,first)
    print("states",m,"probe pairs",trials,"first undetected pair at deadline",first)
if __name__=="__main__":
    for m in (1,2,3):check_all(m)
    for m in range(1,7):bounds(m)
