"""Finite receiver and hostile tests. All coordinates lie in Q(r).
get() takes only h, the two-bit tag and the rational point.
read_at() accepts the public time as well. No hidden past is supplied.
"""
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from check_corner import Q,r,phi,quad,coord,cat,torus,front,twin,show
from check_exchange import require,bill,encode
from check_reversible import parts

def counts(n):
    a,b=1,2
    for _ in range(n):a,b=b,a+b
    return a
def cut(h,s):
    word=""
    for c in s:
        if h<=0:break
        word+=c
        h-=bill(c)
    require(h<=0)
    return word
def label(h,s):
    require(h>=4)
    initial=encode(s)[:4]
    start=initial<"0101"
    rank=0
    for c in s:
        if h<=0:break
        if c=="B":rank+=counts(h-1)
        h-=bill(c)
    require(h<=0)
    return 2*int(start)+rank%2

def scan(h,z):
    picked=[]
    while h>0:
        if z<r:
            picked.append("A")
            z=phi*z
            h-=1
        else:
            picked.append("B")
            z=phi*phi*(z-r)
            h-=2
    return "".join(picked)
@lru_cache(maxsize=8192)
def ends(word):
    return tuple(r*front((word,a)) for a in "AB")

def get(h,i,t):
    require(h>=4 and i in range(4) and all(0<=u<=1 for u in t))
    hits=set()
    d=r**(h+1)*F(1,2)
    e=r*F(1,2)
    for a,b in product((-1,0,1),repeat=2):
        x,y=t[0]+a,t[1]+b
        q=phi*x-y
        if not(q-e<r and r-1<q+e):continue
        z=r*(r*x+y)
        for near in (z-d,z+d):
            word=scan(h,near)
            if label(h,word)!=i:continue
            lo,hi=ends(word)
            if z-d<hi and lo<z+d:hits.add(word)
    require(len(hits)<=1,(h,i,t,hits))
    return next(iter(hits),None)

def read_at(h,n,i,t):
    x,y=t
    for _ in range(n):x,y=y-x,x
    return get(h,i,(x%1,y%1))

def nearest(pair,N):
    return tuple(F((x*N+F(1,2)).floor()%N,N) for x in pair)
def distance(z,t):
    def gap(x):
        u=x-x.floor()
        return min(u,1-u)
    return max(gap(a-b) for a,b in zip(z,t))

def cluster(h,n=0):
    # Four exact alternatives at one point, all at a command boundary.
    base=[]
    for left,side in product((True,False),repeat=2):
        s,a=twin(side)
        s=(("AA" if left else "B")+"A"*(h-3)+s,a)
        past=("" if left else "A","B")
        base.append((cut(h,show(s,h)),torus(cat(coord(s,past),n))))
    require(len(set(i for _,i in base))==1)
    require(len(set(w for w,_ in base))==4)
    require({label(h,w) for w,_ in base}==set(range(4)))
    return base

def near_boundary(h):
    base=cluster(h)
    t=base[0][1]
    N=100*counts(h+1)
    rounded=nearest(t,N)
    for w,_ in base:
        require(get(h,label(h,w),rounded)==w)
    require(len({get(h,i,rounded) for i in range(4)})==4)
    # A changed bit gives a genuine, different answer.
    require(get(h,0,rounded)!=get(h,1,rounded))

def sweep():
    tests=0
    for h in range(4,11):
        stops=parts(h)
        require(len(stops)==counts(h) and list(stops)==sorted(stops))
        for j,word in enumerate(stops):
            require(label(h,word)%2==j%2)
            for tail,old in product("AB",("","A","B","AB")):
                prev=(old,"B")
                y=coord((word,tail),prev)
                # Include the left and right extremes of both coordinates.
                for sign in ((-1,-1),(1,-1),(-1,1),(1,1)):
                    d=r**(h+1)*F(499,1000)
                    near=torus(tuple(u+v*d for u,v in zip(y,sign)))
                    rounded=nearest(near,4000*counts(h+1))
                    require(distance(y,rounded)<r**(h+1)*F(1,2))
                    got=get(h,label(h,word),rounded)
                    require(got==word,(h,word,j,tail,old,rounded,got))
                    tests+=1
        near_boundary(h)
        print("budget",h,"cuts",len(stops),"cumulative rational measurements",tests,flush=True)
    require([get(4,i,(F(0),F(0))) for i in range(4)]==[None,"BB","AAAA",None])
    return tests

if __name__=="__main__":
    print("tested",sweep(),"closed-form perturbations plus exact clusters")
