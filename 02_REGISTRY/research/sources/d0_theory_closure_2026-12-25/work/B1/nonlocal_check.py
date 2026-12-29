"""A remote change and one fixed reception question. See NONLOCAL_RU.md.
All threshold decisions use rational interval bounds, not floating point.
"""
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path
import contextlib
import io
import sys

from probe import clock, origin
from variational import history

volume=Q(1,16**4)


def near(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)


def odd(x):
    return near(x)-near(-x)


def remote(n,index,amp):
    # amp is the bump value divided by four. The cell uses y only at its base.
    old=history(n,index)
    M=n**6
    def prepare(x):
        values=list(old(x))
        ell=1+Q(4*(2*index+x[0]),n)
        assert (ell*M).denominator==1
        values[65]=int(ell*M)
        values[70]=round(amp*ell*M)
        return tuple(values)
    return prepare


def density(n,T,M,index,amp):
    row=remote(n,index,amp)(origin)
    X=Q(8*T*row[70],n*n*row[65])
    return -12*odd(X)*M**3


def row_66(n,T,M,index,side):
    # Independent sum of the two temporal ratios of ell0. Half-ties
    # are handled by taking the odd part of the threshold response.
    a=history(n,index)
    center=a(origin)[64]
    def shifted(s):
        edge=a((2*s,0,0,0))[64]
        return Q(T*side*(edge-center),n*M*center)
    q=-6*(odd(shifted(1))-odd(shifted(-1)))
    return -side*Q(n*n*M*q,32*T)


def check(n,ref):
    def experiment(n,M,T,loops,cell):
        def total(get,b=1):
            return sum(cell(w,b,get) for w in loops(origin))
        # Left endpoint, half-rise, peak, half-fall, right endpoint.
        for k,u in enumerate([0,1,2,1,0]):
            j=(-6+k)*n//256
            amp=Q(u,8)
            get=remote(n,j,amp)
            assert total(get)==density(n,T,M,j,amp)
            assert total(get,0)==0
        rho=Q(9,8*isqrt(n))
        index=round(n*rho*(1-Q(1,isqrt(isqrt(n)))))
        assert 0<index<n//32
        get=remote(n,index,Q(0))
        raw={}
        if ref is not None:
            from readout import literal
            raw=literal(n,get,ref)
        fractions=[]
        for side in (-1,1):
            p=row_66(n,T,M,index,side)
            assert 0<p<rho
            def moved(x):
                vals=list(get(x))
                if x==origin:
                    vals[66]+=side
                return tuple(vals)
            assert total(get,0)==0
            assert p==-side*Q(n*n*total(moved,0),32*T*M**2)
            if raw:
                assert raw[66,side]==p
            delta=-side*p/(volume*n**4*M)
            assert p*(1+delta**2)<rho
            # By pairing the bump samples, the true old mean lies in
            # [mu-eps,mu+eps]. This includes rounding on the input grid.
            mu=Q(-3,16)
            eps=Q(4,M)+Q(3*n*n,8*T)
            center=1+3*mu**2
            radius=3*eps*(2*abs(mu)+eps)+3*(abs(mu)+eps)*abs(delta)+delta**2
            low,high=(p*(center+s*radius)/rho for s in (-1,1))
            assert (low>1)==(n>4096)
            assert high<1 or low>1
            assert high-low<Q(1,10**18)
            fractions.append((round(float(p/rho),10),round(float(low),10),
                              'NO' if low>1 else 'YES'))
        assert fractions[0]==fractions[1]
        a,b,answer=fractions[0]
        print(f'n={n} index={index} both signs, reference {a:.10f} YES, '
              f'cubic before YES, cubic after {b:.10f} {answer}')
    clock(n,(),experiment=experiment)


if __name__=='__main__':
    ref=None
    if '--compare' in sys.argv:
        here=Path(__file__).resolve().parents[3]
        sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
        import check_gr_execution as c
        with contextlib.redirect_stdout(io.StringIO()):
            ref=c,c.literal_retention()
    for n in (4096,65536,1048576):
        check(n,ref)
