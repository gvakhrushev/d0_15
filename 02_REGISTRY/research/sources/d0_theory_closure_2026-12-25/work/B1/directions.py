"""Recover a connection row from separate threshold decisions (DIRECTIONS_RU.md)."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt
from pathlib import Path
import sys
import contextlib
import io
from calibration import eta, tensor, pairs, multiply
from admission import A, inv, basis
from readout import literal

gain=Q(1,16)
position=tensor.index((0,1,1))
measured=16+tensor.index((0,1,2))
seed=16+position


def check_algebra():
    # The mixed Hessian links any two distinct generators sharing an index.
    links=[]
    for i,j in combinations(pairs,2):
        if len(set(i)&set(j))!=1:
            continue
        k,l=next(iter(set(i)-set(j))),next(iter(set(j)-set(i)))
        entry=A[tensor.index(i+(k,))][tensor.index(j+(l,))]
        assert abs(entry)==Q(1,2)
        links.append((i,j))
    connected={pairs[0]}
    for p in range(len(pairs)):
        for u,v in links:
            if u in connected: connected.add(v)
            if v in connected: connected.add(u)
    assert len(links)==12 and len(connected)==6
    print('mixed Hessian: 12 nonzero pairings, all six generators connected')


def rotated(n,slope,sector):
    # Raw direction 1 has response gain/h. The laboratory tests direction 2
    # after rotating a fresh preparation. Rotation is rational before rounding.
    rho=Q(9,8*isqrt(n))
    t=slope*rho/(2*gain*n)
    sine,cosine=2*t/(1+t*t),(1-t*t)/(1+t*t)
    rot=((1,0,0,0),(0,cosine,sine,0),(0,-sine,cosine,0),(0,0,0,1))
    assert all(sum(rot[k][i]*rot[k][j] for k in range(4))==int(i==j)
               for i,j in product(range(4),repeat=2))
    out=[Q(0)]*74
    out[:16]=[v for row in rot for v in row]
    out[64]=out[65]=1
    R=[-gain*q for q in multiply(inv,basis(position+24*sector,48))]
    for z in (0,1):
        for j,(i,l,k) in enumerate(tensor):
            b=sum(-eta[i]*eta[r]*rot[r][k]*R[24*z+tensor.index((i,l,r))]
                  for r in range(4))
            out[16+24*z+j]=b/n
    row=tuple(round(x*n**6) for x in out)
    return (lambda x:row),sine,cosine


def run(n,ref):
    rho=Q(9,8*isqrt(n))
    d=Q(1,isqrt(isqrt(n)))
    assert 1/d**4==n
    for sector in (0,1):
        decisions=[]
        worst=Q(0)
        for slope in (0,1-d,1+d,-1+d,-1-d):
            rd,s,c=rotated(n,slope,sector)
            raw=literal(n,rd,ref)
            signs=[]
            for side in (-1,1):
                active=raw[measured+24*sector,side]
                other=raw[seed+24*sector,side]
                assert abs(other)>rho
                signs.append(abs(active)<=rho)
                assert signs[-1]==(abs(slope)<1)
                for value,coeff in ((active,s),(other,c)):
                    err=abs(value-gain*n*coeff)/rho
                    worst=max(worst,err)
            decisions.append('Y' if all(signs) else 'N')
        assert ''.join(decisions)=='YYNYN'
        assert worst<d/5
        print('n=%d sector=%d selected signs %s all aggregate NO, max scaled error %.7g'%(
              n,15*sector,''.join(decisions),float(worst)))


if __name__=='__main__':
    check_algebra()
    here=Path(__file__).resolve().parents[3]
    sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
    import check_gr_execution as c
    with contextlib.redirect_stdout(io.StringIO()):
        ref=c,c.literal_retention()
    for n in (256,4096,65536):
        run(n,ref)
