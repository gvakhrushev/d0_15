"""Exact independent controls for the joint code. No floating-point comparisons."""
from fractions import Fraction as F
from itertools import product
from check_timing import divisions,plane,rear,counterexample
from check_reader import r,phi,quad,coord,torus,front,twin,show,cut,distance,require,parts,counts

def edge(h):return h%3==1
def glue(b,a,c,A):
    if A:return (a!=c) if b else c
    return a==c
def plain(b,h,s):
    if h<=0:return False
    A=s[0]=='A'
    return glue(b,edge(h-1),plain(b,h-(1 if A else 2),s[1:]),A)
def flex(b,h,s,e):
    if h<=0:return e and s[0]=='B'
    a=e==edge(max(0,h-2))
    if s[0]=='A':return glue(b,a,flex(b,h-1,s[1:],a),True)
    return a==plain(b,h-2,s[1:])
def token(b,h,s):
    if edge(h) or s[0]=='A':return plain(b,h,s)
    e=edge(h-1)
    return e==flex(b,h-2,s[1:],e)
def region(b,s):return s[0]=='A' and ((s[1]=='A')!=b or s[2]=='A')
def plan(h,price):
    require(h>=4 and price>=0)
    l=max(0,h-price)
    k=max(h+1,l+3)
    if h+(1 if edge(h) else 2)<=k:return h,l,k,False
    m=max(4,l)
    if m+2+(1 if edge(m) else 2)<=k:return h,m,k,True
    return h,l,k+1,False  # conservative in the unresolved cases
def tag(cfg,s,t,twist=True):
    h,l,k,b=cfg
    if b:h,l,s,t=l,h,t,s
    a=token(b,h,s)
    j=plain(not b,l,t)
    if twist and not edge(l):j=j!=region(b,s)
    return 2*int(a)+int(j)
def interval(b,w):
    if not b:return tuple(r*front((w,c)) for c in 'AB')
    a=rear((w+'A','B'))+r*r
    c=rear((w,'B'))+r*r
    return min(a,c),max(a,c)
def fifth(h,price):
    l=h-price
    n=l-3
    d=-((-r)**n*r**6)
    four=[]
    for a,b in product((False,True),repeat=2):
        s=twin(a)
        t=('A'*n+('A' if b else 'B')+'A','B')
        pair=(cut(h,show(s,h)),cut(l,show(t,l)))
        four.append((pair,coord(s,t)))
    base=four[0][1]
    require(len(set(x for _,x in four))==1)
    old=('A'*(n+4),'B')
    p=1+(r-1)*d
    require(quad(0)<=r*p<=1)
    f=plane(p,rear(old))
    require(f==(base[0]+d,base[1]-d))
    require(len({pair for pair,_ in four})==4)
    require(all(cut(l,show(old,l))!=pair[1] for pair,_ in four))
    y=torus(tuple((a+b)*F(1,2) for a,b in zip(base,f)))
    require(all(distance(m,y)*2==r**(l+3) for m in (base,f)))
    return y
def corners(h,price,twist=True):
    cfg=plan(h,price)
    answers=set()
    labels=set()
    points=set()
    for left,side in product((True,False),repeat=2):
        u,a=twin(side)
        s=(('AA' if left else 'B')+'A'*(h-3)+u,a)
        t=('' if left else 'A','B')
        points.add(torus(coord(s,t)))
        x,y=show(s,h),show(t,h)
        answers.add((cut(h,x),cut(h-price,y)))
        labels.add(tag(cfg,x,y,twist))
    require(len(points)==1 and len(answers)==4)
    return len(labels)
def controls():
    N=0
    for h in range(1,14):
        for b in (False,True):
            cells=sorted((*interval(b,w),w) for w in parts(h))
            require(len(cells)==counts(h))
            last=quad(0)
            for i,(a,c,w) in enumerate(cells):
                require(last==a and c-a in (r**h,r**(h+1)))
                require(plain(b,h,w)==bool(i%2))
                last=c
                N+=1
            require(last==quad(1) and bool((len(cells)-1)%2)==edge(h))
    lost=[]
    n=0
    for h in range(4,29):
        counterexample(h,0)
        for price in range(h+2):
            _,l,k,b=cfg=plan(h,price)
            require(k>=max(h+1,h-price+3))
            if h>=6:require((k>max(h+1,h-price+3))==(price==2 and h%3==2))
            require(corners(h,price)==4)
            if corners(h,price,False)<4:lost.append((h,price))
            if price<=1:
                fifth(h,price)
                n+=1
    require(lost)
    require(plan(22,1)==(22,21,24,False) and divisions(24)==103682)
    require(quad(103681)<phi**24<103682)
    print('Cells',N,'five-way rear collisions',n,'lost without twist',len(lost),lost[:5])
    print('h=22, price=1, grid',divisions(24),'front x rear',counts(22)*counts(21))
if __name__=='__main__':controls()
