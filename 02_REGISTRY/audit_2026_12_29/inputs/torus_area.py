"""Exact cylinder widths for the two-sided golden code in Z[r], r^2=1-r.
The general measure argument is in refactor.md. No imports from D0."""
from collections import Counter
import json
if not __debug__:raise RuntimeError('No -O')
class Z(tuple):
    def __new__(cls,a,b=0):
        return tuple.__new__(cls,(a,b))
    def __add__(self,w):return Z(self[0]+w[0],self[1]+w[1])
    def __neg__(self):return Z(-self[0],-self[1])
    def __sub__(self,w):return self+(-w)
    def __mul__(self,w):
        a,b=self;u,v=w
        return Z(a*u+b*v,a*v+b*u-b*v)
    def __gt__(self,w):return w<self
    def __le__(self,w):return not w<self
    def __ge__(self,w):return not self<w
    def __lt__(self,w):
        a,b=self-w
        x=2*a-b
        return (x if x*x>=5*b*b else b)<0
z=Z(0);one=Z(1);r=Z(0,1);phi=one+r;root=phi+r
assert phi*r==one and r*r==one-r and root*root==Z(5)
def image(a,b,u,v):
    h=a+b*u;k=a+b*v
    return min(h,k),max(h,k)
# Future U starts at exponent 0 with ratio r. Past V starts at 0 with ratio -r.
def intervals(t):
    lo=z if t==r else -one
    hi=phi
    assert image(z,t,lo,hi)[0]==lo
    assert image(one,t*t,lo,hi)[1]==hi
    assert image(z,t,lo,hi)[1]==image(one,t*t,lo,hi)[0]
    current=[('',z,one)]
    sizes=[]
    for n in range(1,17):
        parts=[]
        new=[]
        distribution=Counter()
        for w,a,b in current:
            for bit in ('0','1'):
                if bit=='1' and w.endswith('1'):continue
                v=w+bit;offset=a+(b if bit=='1' else z)
                power=b*t
                new.append((v,offset,power))
                # a 1 forces the next bit to 0
                u,h=image(offset,power*t if bit=='1' else power,lo,hi)
                assert u<h
                parts.append((u,h))
                if t==r:
                    height=phi if v[0]=='0' else one
                    area=(h-u)*height
                    formula=phi if v[0]=='0' else r
                    for x,y in zip(v,v[1:]):
                        formula=formula*{('0','0'):r,('0','1'):r*r,('1','0'):one}[(x,y)]
                    assert area==formula
                    distribution[v[0]]=distribution[v[0]]+area if v[0] in distribution else area
        parts.sort()
        assert parts[0][0]==lo and parts[-1][1]==hi
        assert all(u[1]==v[0] for u,v in zip(parts,parts[1:]))
        if t==r:assert distribution['0']==phi and distribution['1']==r
        sizes.append(len(parts))
        current=new
    return sizes
a=intervals(r);b=intervals(-r)
assert a==b
assert phi*r+r==phi and phi*r*r==r
# A length-two periodic point has to be one of 00, 01, 10.
assert [x for x in ('00','01','10','11') if '11' not in x+x]==['00','01','10']
print(json.dumps(dict(depths=list(range(1,17)),future_cylinders=a,past_cylinders=b,
    exact_markov_areas=sum(a),root5_in_1_r=root,
    covered_closed_intervals=True,only_endpoint_intersections=True),indent=2))
