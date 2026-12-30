"""Independent raw archive replay. Uses only exact integers and Q(r)."""
from functools import lru_cache
from math import isqrt
from check_timing import *
from check_corner import step

@lru_cache(maxsize=192)
def slots(i):return (i+2)**4
@lru_cache(maxsize=None)
def stage(i):return (stage(i-1)+2)**2+2 if i else 2
@lru_cache(maxsize=None)
def inside(i):return (stage(i-1)+2)**3 if i else 6
def threshold(i):return stage(i+1)-1
@lru_cache(maxsize=160)
def jump(v):
    k=isqrt(isqrt(v))-2
    require(slots(k)<=v<slots(k+1))
    return k,v%slots(k)
def residue(i,v):
    b=v.bit_length()
    count=0
    while slots(i)<=v:
        k,v=jump(v)
        require(k>=i)
        count+=1
    require(count<=b+8)
    return v
def raw(z,s,t):
    require(len(s)==len(t))
    for i,(a,b) in enumerate(zip(s,t)):
        if b=='B':z+=slots(inside(i))
        if a=='B':z+=slots(threshold(i))
        require(z<slots(stage(i+1)))
    return z
def both(m,v):
    def extract(i,j):return "A" if residue(i,v)<slots(j) else "B"
    return ("".join(extract(stage(i+1),threshold(i)) for i in range(m)),
            "".join(extract(inside(i)+1,inside(i)) for i in range(m)))
def clock(n,s,t):
    while n:
        if show(s,1)=="B" and n==1:return s,t,True
        n-=bill(show(s,1))
        s,t=step(s,t)
    return s,t,False
def send(h,z,s,t):
    n,N=schedule(h)
    M=6*N//5
    k=h+1-n
    L=k+10
    x=raw(z,show(s,h),show(t,h))
    initial=both(h,x)
    require(initial==(show(s,h),show(t,h)))
    tag=label(h,initial[0])
    a,b,phase=clock(n,s,t)
    actual=cat(coord(s,t),n)
    require(torus(actual)==torus(cat(coord(a,b),int(phase))))
    y=raw(z,show(a,L),show(b,L))
    u,v=both(L,y)
    require((u,v)==(show(a,L),show(b,L)))
    pix=nearest(cat(coord((u,"A"),(v,"A")),int(phase)),M)
    require(distance(actual,pix)<=2*r**(k+9)+F(1,2*M))
    require(2*(2*r**(k+9)+F(1,2*M)+r**k*F(1,100))<r**k)
    decoded=read_at(h,n,tag,pix)
    require(decoded==cut(h,show(s,h)))
    return x,y,tag,M,tuple(int(c*M) for c in pix),decoded
def test():
    for v in range(4096):
        for i in (0,1,2,3,5,6):
            t=v
            for j in range(6,i-1,-1):t%=slots(j)
            require(t==residue(i,v))
    # A direct residue modulo the target loses the intermediate projections.
    require(residue(0,81)==0 and 81%slots(0)==1)
    count=0
    for z in range(256):
        for a,b in product(parts(3),repeat=2):
            s,t=show((a,'A'),3),show((b,'A'),3)
            w=raw(z,s,t)
            require(residue(2,w)==z and both(3,w)==(s,t))
            count+=1
    print("Adjacent projection controls",4096*6,"two ports",count)
    actual=[send(h,43,("BAB","A"),("B","A")) for h in (5,8)]
    require(actual==[(709713147877409659981,709713147877409659981,0,14,(11,7),"BAB"),
        (709713147877409659981,4100097555361116,0,21,(6,17),"BABAAA")])
    print("Lean cross-check",actual)
    cases=0
    for h in range(4,10):
        for u in parts(h):
            for t in ("","AB","BA"):
                send(h,255,(u,"A"),(t,"A"))
                cases+=1
    for h in (4,5,6,7):
        x,y,*_=send(h,0,("","B"),("","B"))
        print("All B",h,"read lengths in bits",x.bit_length(),y.bit_length())
    print("Actual raw packets",cases+6)
if __name__=="__main__":test()
