"""Midpoint calculation and exact raw-data controls, using integers and Q(r)."""
from check_receiver import *
from check_port import slots,inside,stage,threshold,residue
inv=(1+2*r)*F(1,5)
def breadth(n,m):return (phi**2*r**n+r*r**m)*inv
def mid(a,b):
    u=sum(interval(False,a),quad(0))*F(1,2)
    v=sum(interval(True,b),quad(0))*F(1,2)
    return plane(phi*u,v-r*r)
def take(n,v):
    a=b=''
    for i in range(n):
        if v.bit_length()<=2**i:
            a+='A'*(n-i)
            b+='A'*(n-i)
            break
        x=residue(stage(i+1),v)
        y=residue(inside(i)+1,v)
        a+='A' if x<slots(threshold(i)) else 'B'
        b+='A' if y<slots(inside(i)) else 'B'
    return a,b
def packet(h,v):
    cfg=plan(h,1)
    k=h+2
    n=k+1
    a,b=take(n,v)
    N=10*divisions(k)
    t=nearest(mid(a,b),N)
    label=tag(cfg,a,b)
    eps=breadth(n,n)*F(1,2)+F(1,2*N)
    require(2*eps<r**k)
    for z,w in product(interval(False,a),interval(True,b)):
        require(distance(plane(phi*z,w-r*r),t)<=eps)
    expected=cut(h,a),cut(h-1,b)
    _,_,found=receive(h,1,label,t)
    require(expected==found)
    return (h,v.bit_length(),label,N,int(t[0]*N),int(t[1]*N))

def test():
    for n in range(201):
        for m in (n,n+1):
            w=breadth(n,m)
            a,b='A'*n,'A'*m
            points=[plane(phi*x,y-r*r) for x,y in product(interval(False,a),interval(True,b))]
            spans=[max(col)-min(col) for col in zip(*points)]
            require(spans[0]<=spans[1]==w and r**n<w)
            if n>=3:
                require(w<F(1,2))
                require(max(distance(p,mid(a,b)) for p in points)*2==w)
        require(breadth(n+1,n+1)<F(9,10)*r**n<r**n<breadth(n,n+1)<breadth(n,n))
    print('Alternating levels',402)
    for v in range(0,160000,79):require(take(6,v)==both(6,v))
    value=709713147877409659981
    high=raw(43,'B'*12+'AA','B'*7+'A'+'B'*6)
    got=[packet(h,v) for h,v in ((8,value),(22,value),(22,43),(22,high),(128,value))]
    require(got==[(8,70,3,1230,891,972),(22,70,1,1036820,750251,817901),
       (22,6,0,1036820,2,4),(22,106393,3,1036820,1036263,328),
       (128,70,3,14736462133957911496466461230,10663404174917105958145721691,
        11624922729547290182833467371)])
    print('Lean / Python',got)
    # Same low integer at stage 22. The streamed answers agree, but
    # rounding the representative does not measure this continuation.
    h=22
    a='A'*h
    v=43
    t=nearest(coord((a,'A'),(a,'A')),divisions(24))
    worst=coord((a,'B'),(a+'A','B'))
    require(r**24<2*distance(worst,t))
    require(take(h,v)==(a,a))
    require(receive(h,1,tag(plan(h,1),a,a),t)[2]==(a,a[:-1]))
    print('Representative passes replies, fails physical accuracy as expected.')
if __name__=='__main__':test()
