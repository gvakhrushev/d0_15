"""Extra readout for the D8/M1 §31 example. No change to the D0 tests.
Exact piecewise integration and zero-error decoding for an adversarial interval.
Run with unoptimized Python 3.11+. Writes a JSON trace to stdout.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from fractions import Fraction as Q
from itertools import product
from math import comb
from collections import Counter
from bisect import bisect_left, bisect_right
import json
D=((1,2,6),(0,4,5))
def moments(points):
    return [sum(d**r for d in points) for r in range(4)]
assert [moments(t) for t in D]==[[3,9,41,225],[3,9,41,189]]
def oneword(n,bits):
    """Coordinates in units of lambda. Tabulate b-1/4 in units of lambda.
    Exact quadrature for integral of b and u*b and old values at endpoints.
    """
    # Breakpoints are at integers. For q affine on [t,t+1], write q(t+s)=q(t)+a*s.
    kinks=Counter(1+8*k+d for k,b in enumerate(bits) for d in D[b])
    pred=0
    slope=0
    outer=[]
    area2=0
    weighted6=0
    for t in range(8*n+2):
        slope+=2*kinks[t]
        if t%8 in [0,1,7]: outer.append((t,pred,area2))
        if t%8==1:
            k=t//8
            if k<n:assert slope==6*k+2*bits[k]
        area2+=2*pred+slope
        weighted6+=6*t*pred+3*t*slope+3*pred+2*slope
        pred+=slope
    outer.append((8*n+2,pred,area2))
    return tuple(outer),Q(weighted6,6),pred
def allwords(n):
    lam=Q(1)
    while lam*256*n*n>=1:lam/=4
    same_outer=set()
    scores={}
    for bits in product(range(2),repeat=n):
        outer,score,top=oneword(n,bits)
        same_outer.add(outer)
        assert Q(1,4)+top*lam<=Q(1,2)
        scores[bits]=score*lam**3
    assert len(same_outer)==1
    A=scores[n*(0,)]
    q=6*lam**3
    assert all(A-W==2*q*sum(b) for b,W in scores.items())
    # Use error units q/2. The signs of the centered scores are reversed.
    words=sorted(scores,key=lambda w:A-scores[w])
    loc=[int(2*(A-scores[w])/q) for w in words]
    assert loc==[4*sum(w) for w in words]
    assert Counter(loc)=={4*k:comb(n,k) for k in range(n+1)}
    return lam,words,loc
def compare(n,words,loc,r):
    # Closed intervals. Their maximum overlap is attained at an endpoint.
    d=min(n,r//2)
    h=(n-d)//2
    M=sum(comb(n,k) for k in range(h,h+d+1))
    assert M==max(sum(comb(n,k) for k in range(i,i+d+1)) for i in range(n-d+1))
    box=sorted({z+a for z in loc for a in [-r,r]})
    width=0
    bad=False
    for x in box:
        a,b=bisect_left(loc,x-r),bisect_right(loc,x+r)
        width=max(width,b-a)
        assert b-a<=M
        # Encode ordinal modulo M without reading x. Check that every possible
        # first recipient can invert that residue in the indicated interval.
        for i in range(a,b):assert a+(i%M-a)%M==i
        if M>1 and b-a==M:bad |= (a% (M-1))==((b-1)%(M-1))
    assert M==width and (bad or M==1)
    if n<=4:
        # Full two-receiver check. A minus sign is bit 1. Eq.(72) and (77).
        kmin=M*(2**n)
        seen={}
        for i,w in enumerate(words):
            u=sum(bit<<k for k,bit in enumerate(w))
            for signs,y in product(range(2**n),repeat=2):
                tau=y^(signs & ~u)
                msg=M*y+i%M
                assert 0<=msg<kmin and msg//M==y
                for x in box:
                    if abs(x-loc[i])<=r:
                        assert seen.setdefault((x,msg,signs),tau)==tau
        assert len({t[1] for t in seen})==kmin
    return M*2**n
records=[]
for n in range(1,13):
    lam,words,loc=allwords(n)
    ks=[compare(n,words,loc,r) for r in range(2*n+2)]
    assert ks[::2]==ks[1::2] and ks[-1]==4**n
    assert ks[0]==(2**n)*comb(n,n//2)
    if n==3:assert ks[::2]==[24,48,56,64]
    records.append(dict(n=n,lambda_value=str(lam),words=len(words),
           threshold=str(6*lam**3),K_at_multiples_of_threshold=ks[::2]))
print(json.dumps(dict(knots=D,moments=[moments(p) for p in D],configurations=sum(x['words'] for x in records),
    scale='delta in multiples of 6 lambda^3, from 0 to N, inclusive',records=records),indent=2))
