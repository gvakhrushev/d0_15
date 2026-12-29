"""Curvature-only refusal. See SCALE_RU.md."""
import contextlib
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from functools import lru_cache
import io
from math import isqrt
from pathlib import Path
import sys
from readout import literal


def setting(n):
    """Spatially flat slicing with constant expansion rate."""
    root=isqrt(isqrt(n))
    assert root**4==n
    rate=(D(3)/(8*isqrt(n))*(1+1/D(root))).sqrt()
    @lru_cache(None)
    def read(p):
        t=D(p[0])/(2*n)
        a=(t*rate).exp()
        out=[0]*74
        out[0]=out[64]=out[65]=1
        for i in range(1,4):
            out[5*i]=a
            for sector in (0,1):
                out[15+24*sector+7*i]=a*rate/n
        return tuple(round(u*n**6) for u in out)
    return read


def run(n,ref):
    rho=Q(9,8*isqrt(n))
    d=Q(1,isqrt(isqrt(n)))
    data=literal(n,setting(n),ref)
    rejected={(i,s) for (i,s),x in data.items() if abs(x)>rho}
    assert rejected=={(j,s) for j in (0,5,10,15) for s in (-1,1)}
    err=max(abs(x/rho-1-d) for (i,s),x in data.items() if i in (0,5,10,15))
    assert err<d/4
    print('n=%d old e00/threshold %.12g target %.12g max metric ratio error %.5g rejected %d'%(
          n,float(data[0,1]/rho),float(1+d),float(err),len(rejected)))


if __name__=='__main__':
    here=Path(__file__).resolve().parents[3]
    sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
    import check_gr_execution as c
    with contextlib.redirect_stdout(io.StringIO()):
        ref=c,c.literal_retention()
    with localcontext() as ctx:
        ctx.prec=140
        for n in (2**8,2**12,2**16,2**20,2**24,2**28):
            run(n,ref)
