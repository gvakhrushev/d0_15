"""Finite independent checks. Inputs may use hidden archive coordinates.
All moduli and adjacent reductions are integers. No list of full inverse
limits or of huge archive levels is enumerated.
"""
from itertools import product
from math import comb
from collections import Counter
from check_exchange import require,bill,raw,encode

def probes(n):
    # n = L+1, the final slot of the editable part is the reservoir.
    for i in range(1,n-1):
        for j in sorted({i+1,n-1}):
            for free in raw(n-2):
                l=free[:i]+"A"+free[i:j-1]+"B"+free[j-1:]
                r=free[:i]+"B"+free[i:j-1]+"A"+free[j-1:]
                tail=l.translate(str.maketrans("AB","BA"))
                require(i<j<n and len(l)==len(r)==n and l[:i]==r[:i],(n,i,j,free,l,r))
                require(Counter(l+tail)==Counter(r+tail)==Counter(A=n,B=n))
                require(bill(l+tail)==3*n==bill(r+tail))
                yield i,j,l+tail,r+tail

def inventory(n):
    seen=set()
    total=0
    for i,j,l,r in probes(n):
        total+=1
        # A and B have opposite fresh code bits at the declared deadline.
        require(encode(l)[bill(l[:i])]!=encode(r)[bill(r[:i])],(i,j,l,r))
        seen.add((i,l[:n-1],r[:n-1]))
    expected=set()
    for i in range(1,n-1):
        for p in raw(i):
            for v in raw(n-i-2):
                expected.add((i,p+"A"+v,p+"B"+v))
            if i+1<n-1:
                for v in raw(n-i-3):
                    expected.add((i,p+"AB"+v,p+"BA"+v))
    require(seen==expected,(n,len(seen),len(expected)))
    require(total==(2*n-5)*(2**(n-2)),(n,total))
    print("L",n-1,"inventory",n,n,"templates",total,"of",comb(2*n,n),"balanced orders")

def triangle():
    # AA,AB,BA,BB. First coordinate opposite for all one-letter
    # comparisons and AB/BA. The AA/AB comparison needs two code ticks.
    ok=[]
    for v in product("AB",repeat=4):
        if v[0]==v[2] or v[1]==v[3] or v[1]==v[2]:
            continue
        if v[0]==v[1]=="B":
            continue
        ok.append("".join(v))
    require(ok==["AABB"],ok)
    print("Unique first-letter assignment for AA AB BA BB",ok)

def slots(i):return (i+2)**4
def step(i):return (i+2)**2+2

def extension():
    k=2
    for i in range(7):
        t=step(k)-1
        require(slots(k)+slots(t)<=slots(t+1),k)
        for v in {0,1,slots(k)-1,slots(k)//2}:
            for b in (0,1):
                e=v+b*slots(t)
                require(e<slots(t+1) and (e>=slots(t))==bool(b))
                require(e%slots(t)==v and v<slots(k))
                if i<2:
                    for m in reversed(range(k,t+1)):
                        e%=slots(m)
                    require(e==v)
        k=t+1
    require(81%slots(1)%slots(0)==0 and 81%slots(0)==1)
    print("Archive extension at 7 sparse transitions. First two expanded, shortcut rejected.")

if __name__=="__main__":
    for n in range(4,13):inventory(n)
    triangle()
    extension()
