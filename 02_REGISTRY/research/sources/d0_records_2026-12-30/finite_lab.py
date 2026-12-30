"""Run the finite black-box experiment. The tester sees equality and
inequality of actual answers only. The hidden-state and access bounds are
separate inputs to the completeness theorem. This is a reference runner,
not a claim that physical preparations already satisfy those bounds.
"""
from itertools import product
from typing import NamedTuple
from functools import lru_cache

EDITS=(("AA","B"),("AB","BA"),("AAB","BAA"))
def require(ok,*args):
    if not ok:raise RuntimeError(args)

def words(n):
    return tuple(map("".join,product("AB",repeat=n)))

@lru_cache(None)
def paid(n):
    if n<0:return ()
    if n==0:return ("",)
    return tuple("A"+s for s in paid(n-1))+tuple("B"+s for s in paid(n-2))
def fib(n):
    a,b=0,1
    for _ in range(n):a,b=b,a+b
    return a

class Result(NamedTuple):
    ok:bool
    work:int
    cause:object

def test(read,m,r=0,modes=1,stop=None):
    require(m>=1 and r>=0 and modes>=1)
    T=2*m if stop is None else stop
    samples=[(z,s) for z in range(modes) for s in words(r+2)]
    trace=lambda h,z,s,n:read(z,s,h,n)
    out={h:{b:{trace(h,z,s,1) for z,s in samples if s[0]==b}
            for b in "AB"} for h in range(1,4)}
    if len(out[1]["A"]|out[1]["B"])>1:return Result(False,0,"budget one")
    if out[2]["A"] & out[2]["B"]:return Result(False,0,"budget two")
    if len(out[3]["A"]|out[3]["B"])>2:return Result(False,0,"budget three")
    work=0
    first=None
    for n in range(1,T+1):
        for p,(a,b),v,l,j in product(paid(n),EDITS,words(r),range(modes),range(modes)):
            x,y=p+a+v,p+b+v
            px,py=trace(n+1,l,x,len(p)),trace(n+1,j,y,len(p))
            work+=1
            if first is None and px==py:first=(n+1,p,a,b,v,l,j)
    require(work==3*modes*modes*2**r*(fib(T+3)-2),work,m,r,modes)
    return Result(first is None,work,first)

def turn(s,n):
    if n is None:return s
    out=[]
    for b in s:
        if n==0:out.append("A" if b=="B" else "B")
        else:
            out.append(b)
            n-=int(b=="B")
    return "".join(out)

def state_machine(n):
    # Each command conjugates ordinary deletion by the same involution.
    def relabel(s):return s[:1]+turn(s[1:],n)
    def run(z,w,h,j):
        s=w+"A"*(j+1)
        for _ in range(j):
            if h<=0:return None
            h-=1+(s[0]=="B")
            s=relabel(relabel(s)[1:])
        return s[0] if h>0 else None
    return run

def unseen(index):
    # One residual function. A later input bit governs the current decision.
    # At the omitted depth its value is always A on the finite test suite.
    def run(z,w,h,j):
        s=w+"A"*(index+j+2)
        for _ in range(j):
            if h<=0:return None
            h-=1+(s[0]=="B")
            v=s[1]
            if s[1+index]=="B":v="A" if v=="B" else "B"
            s=v+s[2:]
        return s[0] if h>0 else None
    return run

if __name__=="__main__":
    for m in range(1,8):
        ok=test(state_machine(None),m)
        earlier=test(state_machine(m-1),m,stop=2*m-1)
        exact=test(state_machine(m-1),m)
        require(ok.ok and earlier.ok and not exact.ok and exact.cause[0]==2*m+1,m)
        print("m",m,"tests",ok.work,"first collision",exact.cause)
    for r in range(4):
        # At m=1 the longest prepared word is 5+r.
        later=5+r
        fake=unseen(later)
        ok=test(fake,1,r)
        exposed=test(fake,1,later)
        require(ok.ok and not exposed.ok and fake(0,"AA"+"A"*(later-1)+"B",2,1)=="B",r,ok,exposed)
        print("claimed lookahead",r,"actual",later,"false pass",ok.ok,"detected",exposed.cause)
    for m,r,k in [(3,0,2),(3,2,4)]:
        z=test(state_machine(None),m,r,k)
        require(z.ok)
        print("m,r,modes",m,r,k,"calibrations",k*2**(r+2),"tests",z.work)
