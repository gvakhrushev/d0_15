"""Reconstruct from two bits and rational coordinates in Q(r).
Direct tests against the defining intervals, not just the inverse algorithm.
"""
from check_palette import *
from check_port import raw,both
from check_reader import nearest
from check_paid import read
from functools import lru_cache

@lru_cache(maxsize=64)
def cells(b,h):
    return tuple((w,*interval(b,w)) for w in parts(h))
def candidates(b,h,x):
    d=r**(h+1)*F(1,2)
    tested=0
    def descend(n,p,e):
        nonlocal tested
        tested+=1
        if not(p-e<1 and quad(0)<p+e):return []
        if n<=0:return ['']
        s=1-phi*p if b else phi*p
        return (['A'+w for w in descend(n-1,s,phi*e)]+
                ['B'+w for w in descend(n-2,phi**2*(p-r),phi**2*e)])
    vals=descend(h,x,d)
    require(tested<=1+4*h and len(set(vals))==len(vals)<=2)
    if h<=9:
        direct={w for w,a,c in cells(b,h) if x-d<c and a<x+d}
        require(direct==set(vals))
    return vals
def receive(h,price,a,t):
    cfg=plan(h,price)
    _,l,k,_=cfg
    seen=[]
    hits=[]
    for i,j in product((-1,0,1),repeat=2):
        x,y=t[0]+i,t[1]+j
        front=candidates(False,k-1,r*(r*x+y))
        if not front:continue
        old=candidates(True,k-3,phi*x-y+r**2)
        for u,v in product(front,old):
            seen.append((u,v))
            if tag(cfg,u+'A'*h,v+'A'*h)==a:
                hits.append((cut(h,u),cut(h-price,v)))
    require(len(seen)<=36 and len(set(hits))<=1)
    return len(seen),len(hits),hits[0] if hits else None

trials=['','F','S','FS','SF','SS','FSF','FSFS','SFFSF','F'*11,'S'+'F'*10]
def replay(h,price,s,t,proxy=False):
    cfg=plan(h,price)
    _,l,k,_=cfg
    u,v=show(s,h),show(t,h)
    expected=(cut(h,u),cut(h-price,v))
    if proxy:
        value=raw(43,u,v)
        require(both(h,value)==(u,v))
        s,t=(u,'A'),(v,'A')
    N=divisions(k)
    y=nearest(coord(s,t),N)
    a=tag(cfg,u,v)
    require(distance(coord(s,t),y)*2*N<=1)
    size,num,words=receive(h,price,a,y)
    require(words==expected,(h,price,s,t,words,expected))
    def result(x,y):
        return ''.join(read((0,x,y),price,h,w)[-1] or '-' for w in trials)
    r0=result(u,v)
    require(result(*words)==r0)
    return (a,N,int(N*y[0]),int(N*y[1]),size,num,r0)
def test():
    n=0
    for b in (False,True):
        for h in range(10):
            for w,a,c in cells(b,h):
                d=r**(h+1)*F(1,2)
                for x in (a-d,a,c+d):
                    require((w in candidates(b,h,x))==(x==a))
                    n+=1
    print('Open edge cases',n,flush=True)
    seen=[]
    for h,price in ((8,1),(8,0),(8,3),(6,2)):
        a=replay(h,price,('BAB','A'),('B','A'),True)
        print('Archive',h,price,a,flush=True)
        seen.append(a[:5])
    require(seen==[(3,123,89,97,2),(2,200,145,158,2),(0,77,56,61,2),(0,30,22,24,2)])
    for h,u,v,wanted in ((22,'B'*12,'B'*7+'A'+'B'*6,(3,103682,103626,33,4,2)),
        (22,'BAB','B',(1,103682,75025,81790,2,1)),(22,'','',(0,103682,0,0,2,1)),
        (128,'BAB','B',(3,1473646213395791149646646123,1066340417491710595814572169,
                        1162492272954729018283346737,2,1))):
        a=replay(h,1,(u,'A'),(v,'A'))
        require(a[:6]==wanted,(h,u,v,a))
        print('Long',h,a,flush=True)
    t0=0
    for h,price in ((4,1),(6,2),(8,2),(10,3),(11,0)):
        for front in parts(h):
            for i in range(2):
                t=('BAAB' if i else 'A','AB'[i])
                replay(h,price,(front,'BA'[i]),t)
                t0+=1
    print('Exact samples at both endpoints with varying second stream',t0)
    # A wrong tag can be a valid message with different outcomes.
    h,price=22,1
    _,_,k,_=plan(h,price)
    y=nearest(coord(('A'*(h-1),'B'),('','B')),divisions(k))
    decoded=[receive(h,price,a,y)[2] for a in range(4)]
    require(None not in decoded and len(set(decoded))==4)
    print('Four distinct outcomes at a common rounded point',decoded)
if __name__=='__main__':test()
