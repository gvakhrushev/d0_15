"""Grid receiver, exact timing and a single adversarial common measurement.
Usage examples are at the end of the file.
"""
from fractions import Fraction as F
from check_reader import *
from check_corner import plane,rear

def divisions(k):
    a,b=2,1
    for _ in range(k):a,b=b,a+b
    return a+k%2
def schedule(h):
    n=(h-2)//2
    return n,divisions(h+1-n)

def counterexample(h,n):
    require(h>=4 and 2*n<=h+2)
    same=cluster(h,n)
    base=same[0][1]
    # The past is realizable for all q in [r-1,r] by the Lean splice theorem.
    left=n%2==1
    s=(("AA" if left else "B")+"A"*(h-4)+"B","A")
    q=(r if left else r-1)+(-1)**n*r**(h+2-2*n)
    require(r-1<=q<=r)
    y=cat(plane(front(s),q),n)
    diff=r**(h+1-n)
    require(torus(y)==torus(tuple(x+diff for x in base)))
    common=torus(tuple(x+diff*F(1,2) for x in base))
    five=same+[(cut(h,show(s,h)),y)]
    require(len({word for word,_ in five})==5)
    for _,v in five:require(distance(v,common)==diff*F(1,2))
    return common,[w for w,_ in five]
def test():
    worst=(F(0),0)
    count=0
    for h in range(4,201):
        n,N=schedule(h)
        k=h+1-n
        require(phi**k<N and quad(N-1)<phi**k)
        ratio=F(4*N*N,counts(h))
        worst=max(worst,(ratio,h))
        require(1<=ratio<=F(576,13))
        require(13*4*N*N<=576*counts(h))
        require((4*N*N-1).bit_length()<=(counts(h)-1).bit_length()+6)
        if h<=32:
            for j in range((h+2)//2+1):
                counterexample(h,j)
                count+=1
        if h<=12:
            for u in parts(h):
                for tail,old in (("A","B"),("B","A")):
                    pos=coord((u,tail),("AB",old))
                    y=cat(pos,n)
                    t=nearest(y,N)
                    require(distance(y,t)*2*N<=1)
                    recovered=read_at(h,n,label(h,u),t)
                    require(recovered==u,(h,n,N,u,t,recovered))
        if h in (4,5,10,20,50,100,200):
            print("h =",h,"sample at",n,"N =",N,"slots",4*N*N,"minimum",counts(h),flush=True)
    require(worst==(F(576,13),5))
    print("Coincident five-way reports",count,"worst ratio",worst)
    print("Conflicting profiles at h=20, tick 9:",counterexample(20,9)[1])

def example(word):
    h=20
    n,N=schedule(h)
    t=nearest(cat(coord((word,"A"),("AA","B")),n),N)
    tag=label(h,word)
    got=read_at(h,n,tag,t)
    require(got==cut(h,word))
    print("20 ticks, 2 tag bits, two indices among",N,":",tag,tuple(int(v*N) for v in t),"->",got)

if __name__=="__main__":
    test()
    example("ABBAABBAABBAABBAABBA")
