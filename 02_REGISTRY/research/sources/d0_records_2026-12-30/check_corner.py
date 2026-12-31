"""Exact controls for D0Clock / D0Four. No floating-point tolerance.
Eventually constant words are denoted by (prefix,tail).
The archive lower mode is independent and ranges over 256 values.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from check_exchange import require,encode,bill
from check_reversible import parts

@dataclass(frozen=True)
class Q:
    a: F=F(0)
    b: F=F(0)
    def __add__(x,y):
        y=quad(y)
        return Q(x.a+y.a,x.b+y.b)
    __radd__=__add__
    def __neg__(x):return Q(-x.a,-x.b)
    def __sub__(x,y):return x+(-y)
    def __rsub__(x,y):return y+(-x)
    def __mul__(x,y):
        y=quad(y)
        return Q(x.a*y.a+x.b*y.b,x.a*y.b+x.b*y.a-x.b*y.b)
    __rmul__=__mul__
    def __pow__(x,n):
        require(n>=0)
        if n==0:return Q(1)
        p=x**(n//2)
        return p*p*(x if n%2 else 1)
    def sign(x):
        a,b=2*x.a-x.b,x.b
        if a==b==0:return 0
        if a*b>=0:return 1 if a+b>0 else -1
        c=a if a*a>5*b*b else b
        return 1 if c>0 else -1
    def __lt__(x,y):return (x-y).sign()<0
    def __le__(x,y):return (x-y).sign()<=0
    def __abs__(x):return -x if x<0 else x
    def floor(x):
        a,b=F(x.a),F(x.b)
        lo=(a+min(b,0))//1
        hi=(a+max(b,0))//1+1
        while lo+1<hi:
            mid=(lo+hi)//2
            if x<mid:hi=mid
            else:lo=mid
        return lo

def quad(x):return x if isinstance(x,Q) else Q(x)
r=Q(0,1)
phi=1+r
def front(s):
    u,a=s
    z=Q(int(a=="B"))
    for c in reversed(u):
        z=r*z if c=="A" else r+r*r*z
    return phi*z
def rear(t):
    v,a=t
    q=r if a=="B" else Q()
    for c in reversed(v):
        q=-r*q if c=="A" else r*r*(1+q)
    return q
def plane(p,q):
    x=(p+q)*(1+2*r)*F(1,5)
    return x,p-r*x
def cat(pair,n):
    x,y=pair
    for _ in range(n):x,y=y,x+y
    return x,y
def torus(pair):return tuple(a-a.floor() for a in pair)
def coord(s,t):return plane(front(s),rear(t))
def show(s,n):return (s[0]+s[1]*n)[:n]
def norm(s):return (s[0].rstrip(s[1]),s[1])
def step(s,t):
    a=show(s,1)
    return norm((s[0][1:],s[1])),norm((a+t[0],t[1]))
def run(s,t,h):
    while h>0:
        h-=bill(show(s,1))
        s,t=step(s,t)
    return norm(s),norm(t)
def twin(i):return ("A","B") if i else ("B","A")
def four():
    seen=set()
    blocks=set()
    corners=[]
    for a,b in product((0,1),repeat=2):
        x,y=twin(b)
        s=(("AA" if a else "B")+x,y)
        t=("" if a else "A","B")
        p,q=front(s),rear(t)
        require(p==r*r+(1-a) and q==r-(1-a))
        seen.add(torus(plane(p,q)))
        blocks.add(encode(show(s,3))[:3])
        corners.append((s,t))
        for _ in range(9):
            old=coord(s,t)
            paid=bill(show(s,1))
            s,t=step(s,t)
            require(torus(cat(old,paid))==torus(coord(s,t)))
    require(len(seen)==1 and blocks=={"000","001","100","101"})
    print("One torus point, four h=3 binary blocks",sorted(blocks))
    return corners

def exact_counts(h,corners):
    stops=parts(h)
    lost={(norm((u+s[0],s[1])),norm(t)) for s,t in corners for u in stops}
    require(len(lost)==4*len(stops))
    final=set()
    for s,t in lost:
        v=next(u for u in stops if show(s,len(u))==u)
        state=norm((s[0][len(v):],s[1])),t
        final.add(state)
    require(len(final)==4 and len({torus(coord(*z)) for z in final})==1)
    if h<2:return
    start=set()
    endpoints=set()
    reports=set()
    for i,j in product((0,1),repeat=2):
        u,a=twin(i)
        s=("A"*(h-1)+"B"+u,a)
        t=(("A" if j else "B")+"A","B")
        require(rear(t)==r**3)
        pair=[(s,t),step(s,t)]
        for x,y in pair:
            start.add((norm(x),norm(y)))
            e=run(x,y,h)
            endpoints.add(e)
            reports.add(torus(coord(*e)))
            debt=bill(next(p for p in stops if show(x,len(p))==p))-h
            require(torus(cat(coord(x,y),h+debt))==torus(coord(*e)))
    require((len(start),len(endpoints),len(reports))==(8,4,1))
    print("h",h,"archive lower bounds via stopped torus",256*len(start),256*len(lost))
if __name__=="__main__":
    c=four()
    for h in range(15):exact_counts(h,c)
