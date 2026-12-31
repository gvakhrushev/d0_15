"""Exact replay for 8 additional values, separate from the two answer bits."""
from itertools import combinations
from check_gauge import *
root=phi+r
coords=tuple((quad(F(x*s,1000)),quad(F(y*s,1000))) for s in (1,-1) for x,y in
             ((-885,-995),(-625,-345),(-225,425),(245,1195)))
half=quad(F(17,40))
def coverage():
    # Invert the two linear forms on the centred square. At fixed
    # height y the x-section ranges from lower(y) to -lower(-y).
    def lower(y):
        return max(-phi*y-phi**2*root*F(1,2),r*y-r*root*F(1,2))
    # Only two changes of slope, and every horizontal edge of a box.
    breaks={-phi,quad(-1),quad(1),phi}
    for x,y in coords:
        for z in (y-half,y+half):
            if -phi<z<phi:breaks.add(z)
    rows=sorted(breaks)
    for bottom,top in zip(rows,rows[1:]):
        # Same squares cover the entire closed strip. Bounding the
        # extrema at both endpoints suffices between consecutive slopes.
        left=min(lower(bottom),lower(top))
        right=max(-lower(-bottom),-lower(-top))
        active=sorted((x-half,x+half) for x,y in coords if y-half<=bottom and top<=y+half)
        edge=left
        for lo,hi in active:
            if lo<=edge:edge=max(edge,hi)
        require(right<=edge,(bottom,top))
    require(half*2*inv<r*r)
    return len(rows)-1
def eight(h,v):
    n=h+16
    a,b=take(n,v)
    x,y=mid(a[:h],b[:h])
    f=r**h*inv
    z,w=mid(a,b)
    i=next(i for i,(u,t) in enumerate(coords) if
        abs(z-x-f*u)<=f*half and abs(w-y-f*t)<=f*half)
    u,t=coords[i]
    N=2000*divisions(h)
    pix=nearest((x+f*u,y+f*t),N)
    margin=breadth(n,n)*F(1,2)+half*f+F(1,2*N)
    require(2*margin<r**(h+2))
    for u,t in product(interval(False,a),interval(True,b)):
        require(distance(plane(phi*u,t-r*r),pix)<=margin)
    tag2=tag(plan(h,1),a,b)
    out=receive(h,1,tag2,pix)[2]
    require(out==(cut(h,a),cut(h-1,b)))
    return (i,tag2,N,int(pix[0]*N),int(pix[1]*N))
def lower_bound(h):
    # Same complete lower integer. The long cells have lengths r^h.
    l,u=interval(True,'A'*h)
    require(u-l==r**h)
    points=[plane(phi*r**h*F(i,3),b-r*r) for i,b in product(range(4),(l,u))]
    distances=[distance(x,y) for x,y in combinations(points,2)]
    require(len(distances)==28 and r**(h+2)<=min(distances))
    return len(distances)
def test():
    print('Exact closed strips',coverage())
    print('Separated pairs',sum(lower_bound(h) for h in range(3,101)))
    seen=[]
    exact=[]
    for a,b in product(('AAAAAAAA','AABBAAAA','BAAAABBA','BBBBBBBB'),
                       ('ABBBBBBB','BBBBBBBB')):
        s,t='AAAA'+a,'AAAA'+b
        v=raw(43,s,t)
        require(residue(stage(4),v)==43)
        seen.append(eight(4,v))
        exact.append(coord((s,'A'),(t,'A')))
    require({u[0] for u in seen}==set(range(8)))
    require(seen==[(i,0,14000,x,y) for i,x,y in (
        (0,38,220),(7,623,38),(1,276,814),(6,1052,741),(2,641,1517),
        (5,1418,1444),(3,1071,2221),(4,1655,2038))])
    print('Finite preparations with lower integer 43',seen)
    require(all(r**6<=distance(x,y) for x,y in combinations(exact,2)))
    print('All 28 finite pairs are separated at full threshold. The proof also covers every h>=4.')
    x=709713147877409659981
    require(eight(22,x)==(1,1,79206000,57313652,62482179))
    require(eight(22,43)==(0,0,79206000,38,216))
    require(eight(128,x)==(1,3,1125765532249223239027447294000,
        814611591808161107664147907652,888065073219172666175946794179))
    print('All eleven executable Lean cases matched.')
if __name__=='__main__':test()
