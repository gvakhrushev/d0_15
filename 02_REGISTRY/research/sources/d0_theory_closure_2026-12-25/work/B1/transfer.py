"""Individual questions on one issued profile. See TRANSFER_RU.md and ONE_RECORD_RU.md.
Computation in integers/Fractions. Optional comparison to the older implementation.
"""
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
from math import isqrt
from itertools import product
import contextlib
import io
import sys

from probe import adj, clock, origin, shift


def record(n, index, half):
    """Only sample the constant portions of b and gamma in the same window."""
    M=n**6
    @lru_cache(None)
    def values(x):
        t,X,u,z=(Q(j,2*n) for j in x)
        X+=Q(index,n)
        z+=Q(3,128) if half==2 else Q(half,64)
        assert abs(z)>=Q(1,128) and half*z>0
        b=int(z>0)
        dz=z-Q(3,128)
        assert abs(dz)<=Q(1,512) or abs(dz)>=Q(1,256)
        gamma=int(abs(dz)<=Q(1,512))
        assert gamma==int(half==2)
        a=[0]*74
        a[0]=a[5]=a[10]=a[15]=1
        a[64]=1+2*u+Q(3,2)*t*X
        a[65]=1+Q(3,2)*t*X*(4+gamma*(96*dz**4-3))
        a[68]=b*a[64]*Q(1,2)
        a[72]=b*4*u
        assert all((M*v).denominator==1 for v in a)
        return tuple(int(M*v) for v in a)
    return values


def address(n,T,C):
    # q equal copies omitted. Signs of C refer to the centre-to-neighbour
    # orientation. Use a single polarity and fix the pairing before exposure.
    L=16*T
    D2=11*13*(11+13)
    g=288*D2*L**3*(n//16)**4
    mismatch=abs(C)*D2*(T//n**6)**3//2
    assert g*abs(C)==mismatch*(36*n**22)
    assert mismatch<=L*g
    rank=(L-1)*g-1
    failure=int(rank>=L*g-mismatch)
    # Keep the two versions in their preassigned order. Neither b nor either
    # permutation uses the truth flag theta. Test both possible centres.
    for keep0 in (0,1):
        keep=(keep0,keep0^failure)
        replies={(m,version):(m^(1-keep0))^(1-keep[version])
                 for m,version in product((0,1),repeat=2)}
        for theta in (0,1):
            out={m:set() for m in (0,1)}
            for m in (0,1):
                for version in (theta,1-theta):
                    out[m].add(replies[m,version])
                assert replies[m,0]==m
                assert (replies[m,1]!=m)==bool(failure)
            assert bool(out[0]&out[1])==bool(failure)
    return not failure


def recover(n,T,C,cal):
    # Integer-only bounds cover the entire interval of possible heat terms.
    # Here q=1, l=3 and j(1)=2^-20 are *lower bounds*, not a new clock.
    assert n>=64
    lower=Q(32*33*2*3432,2**20)*(T//n**6)**3
    assert lower>6*n**19*isqrt(n)
    B=36*n**22
    assert abs(C)<=16*T*B
    assert 2*(1+Q(16*T*B,cal))<lower-Q(1,cal)
    assert 2+Q(2*B+1,cal)<lower
    for dh,dc in product((-1,1),repeat=2):
        # |heat difference|<1 in both readings. Round to the nearest integer.
        num=C*lower+dh
        den=cal*lower+dc
        assert round(num/lower)==C
        assert round(num*cal/den)==C
        assert (abs(num)<(B+Q(1,2))*lower)==(abs(C)<=B)
        assert (abs(num)*cal<(B+Q(1,2))*den)==(abs(C)<=B)


def test_bounds(n):
    """Test the inequalities at the boundary, its neighbours, and extreme C."""
    r=isqrt(n)
    T=n**12*r
    I=36*n**22
    high=16*T*I
    # In the full 16M-bit version q is greater than 2^10 n^15.
    # Test the conservative lower bound rather than forming the actual q.
    assert 16*n**6>10+15*(n.bit_length()-1)
    assert 6*n**19*r*2**10*n**15-1>2*(1+high)
    for C in (0,I-1,I,I+1,high):
        for sign in (-1,1):
            assert address(n,T,sign*C)==(C<=I)
            for cal in (4*I,6*n**22*r):
                recover(n,T,sign*C,cal)
    # An outward heat residual at equality defeats the bare threshold
    # but leaves the decoder intact. This is an error model only.
    unit=6*n**19*r
    for sign in (-1,1):
        read=sign*(I*unit+Q(1,2))
        assert abs(read)>I*unit and round(read/unit)==sign*I


def transverse(n):
    """Direct calculation in D from the two sums on opposite spatial edges.
    Uses neither clock(), nor record(), nor any formula for the price gap.
    """
    r=isqrt(n)
    h=Q(1,n)
    X=Q(1,r)
    T=n**12*r
    M=n**6
    rho=Q(9,8*r)
    I=36*n**22
    for sector,side in product((0,15),(-1,1)):
        def length(t,x,u,dz):
            if sector==0:
                return 1+2*u+Q(3,2)*t*x
            return 1+Q(3,2)*t*x*(1+96*dz**4)
        p=Q(0)
        for axis in (1,2,3):
            part=Q(0)
            for spatial,time,order in product((-1,1),repeat=3):
                delta=spatial*h
                y=(X+delta*(axis==1),delta*(axis==2),delta*(axis==3))
                low=length(0,X,0,0)+length(0,*y)
                high=length(time*h,X,0,0)+length(time*h,*y)
                assert (low*M).denominator==(high*M).denominator==1
                disp=order*spatial*h*(low-high)/2
                assert (disp*side*T/M).denominator==1
                part-=order*spatial*time*disp/(32*h*h)
            assert part==rho/3*(1+(48*h**4 if sector==15 and axis==3 else 0))
            p+=part
        old=side*p
        new=old if not sector else old*(1-3*Q(64,3*(n**4+16))/4)
        assert new==side*rho
        assert (p<=rho)==(sector==0)
        assert I*(p/rho-1)==(0 if not sector else 576*n**18)


def interaction(left,right,E):
    """Exact polynomial pieces only. Fail instead of sampling a transition."""
    def factors(x):
        if abs(x)<=Q(1,1024):
            return 0,x
        if Q(11,16)<=abs(x)<=Q(13,16):
            return x,0
        raise AssertionError(x)
    f,g=factors(left/E)
    h,k=factors(right/E)
    return E*(f*k+g*h)


def data(n,m,T,loops,cell,index,half,ref=None):
    sample=record(n,index,half)
    # Count all loops at all possibly affected base sites, sector by sector.
    inc={x:[] for x in (origin,)+tuple(shift(origin,i,1) for i in range(4))}
    before={}
    by_start={}
    scale=Q(n*n,32*T*m**3)
    for x in product((-2,0,2),repeat=4):
        if x.count(0)<2:
            continue
        initial=[0,0]
        for w in loops(x):
            touched=set(pt for step in w[0] for pt in step[:2])
            before[w]=[cell(w,a,sample) for a in range(2)]
            for a in range(2):
                initial[a]+=before[w][a]
            for site in touched.intersection(inc):
                inc[site].append((x,w))
        by_start[x]=tuple(scale*v for v in initial)
        assert by_start[x]==(Q(-3,4) if half>0 else 0,0)
    reference=None
    if ref:
        c,markers=ref
        reference=c.issued_differences(n,sample,markers,widths=(m,T),separate=True)
    table={}
    rho=Q(9,8*isqrt(n))
    I=36*n**22
    for i,side in product(range(74),(-1,1)):
        pos=origin if not 16<=i<64 else shift(origin,((i-16)//6)%4,1)
        new=list(sample(pos))
        new[i]+=side
        def after(x):
            return tuple(new) if x==pos else sample(x)
        changes={}
        for x,w in inc[pos]:
            y=changes.setdefault(x,[0,0])
            for a in range(2):
                y[a]+=cell(w,a,after)-before[w][a]
        delta=[sum(x[a] for x in changes.values()) for a in range(2)]
        if ref:
            expected=reference[i][int(side>0)]
            assert all(int(expected[a])==2*(2*T//m)**3*delta[a] for a in range(2))
        extra=Q(0)
        metric={}
        for x,dc in changes.items():
            args=after(x)
            _,det=adj(tuple(args[j:j+4] for j in range(0,16,4)))
            E=Q(det,m**4)
            l,r=(by_start[x][a]+scale*dc[a] for a in range(2))
            assert E>0
            extra+=interaction(l,r,E)
            if half>0 and i==5 and any(dc):
                metric[x]=tuple(scale*m*q/side for q in dc)
        if half>0 and i==5:
            assert metric.pop(origin)==(Q(-1,2),0)
            for h,k in product((-2,0,2),(-1,1)):
                den=2 if h else 1
                assert metric.pop((0,h,2*k,0))==(Q(k*n,32*den),Q(1,4*den))
            assert not metric
        C=-sum(delta)
        price=side*m*scale*C
        mixed=price-side*m*extra
        assert side*price/rho==Q(C,I)
        assert (abs(C)<=I)==(abs(price)<=rho)==address(n,T,C)
        recover(n,T,C,4*I)
        recover(n,T,C,6*n**22*isqrt(n))
        if half<0:
            assert mixed==price
        # A width-dependent perturbation with identical limiting variation.
        small=price+(mixed-price)*Q(64,3*(n**4+16))
        assert abs(small-price)<=abs(mixed-price)
        if half<0:
            assert small==price
        table[i,side]=(price,mixed,C,small)
    return table


def run(n,ref=None):
    r=isqrt(n)
    def test(n,m,T,loops,cell):
        rho=Q(9,8*r)
        A=data(n,m,T,loops,cell,r,-1,ref)
        B=data(n,m,T,loops,cell,r,1,ref)
        C=data(n,m,T,loops,cell,r//4,-1,ref)
        D=data(n,m,T,loops,cell,r,2,ref)
        assert len(A)==len(B)==len(C)==len(D)==148
        for side in (-1,1):
            for q in (A[66,side],B[66,side],C[70,side]):
                assert q[:2]==(rho,rho)
            assert A[70,side][:2]==(4*rho,4*rho)
            assert B[70,side][:2]==(4*rho,rho)
            assert B[5,side][:2]==(Q(-1,2),Q(1,4))
            assert D[66,side][0]==D[66,side][3]==rho
            assert D[70,side][0]==rho*(1+Q(16,n**4))
            assert D[70,side][3]==C[70,side][3]==rho
            assert D[5,side][3]==Q(-1,2)+Q(16,n**4+16)
            assert address(n,T,D[66,side][2])
            assert not address(n,T,D[70,side][2])
            for shift_index in (-1,1):
                j=r+shift_index
                base=record(n,j,-1)
                def changed(x):
                    vals=list(base(x))
                    if x==origin:
                        vals[66]+=side
                    return tuple(vals)
                difference=sum(cell(w,0,changed)-cell(w,0,base) for w in loops(origin))
                assert -side*difference*r==36*n**22*j
                assert address(n,T,-difference)==(shift_index<0)
        print(f'n={n} old and recovered: 4x148=592 signed questions; '
              f'row 66 at {r-1},{r},{r+1}: YES YES NO')
        print('A all 148 increments unchanged; B rows 66 and 70: '
              'old 1 and 4 thresholds, mixed 1 and 1; C row 70: 1 and 1')
        print('D rows 66 and 70: old 1 and 1+16/n^4 thresholds, '
              'vanishing perturbation 1 and 1')
        print('B metric row 5, raw price / signed unit: -1/2 and 1/4; '
              'all assertions hold on both sides',flush=True)
    clock(n,(),experiment=test)


if __name__=='__main__':
    ref=None
    if '--compare' in sys.argv:
        here=Path(__file__).resolve().parents[3]
        sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
        import check_gr_execution as c
        with contextlib.redirect_stdout(io.StringIO()):
            ref=c,c.literal_retention()
    # Outside the two cores smooth cutoffs need only these uniform bounds.
    assert 29*Q(1,256)<1 and Q(7,8)<1
    assert (2*Q(7,8)/256+Q(7,8)*29/256+Q(7,8)/64
            < Q(1,8) < Q(5,8)-Q(1,64))
    for j in range(3,13):
        test_bounds(4**j)
    for j in range(6,18):
        transverse(4**j)
    print('D opposite-edge calculation: 12 widths 4^6 through 4^17, both signs')
    for n in (4096,65536,1048576):
        run(n,ref)
