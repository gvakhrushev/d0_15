"""One accepted record and one refusal per width. See TWO_RU.md.

Whole-window implications are analytical. Finite checks read selected points
on the plateaus and on the transitions, with both actual signs of every row.
"""
import contextlib
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from functools import lru_cache
import io
from math import comb, isqrt
from pathlib import Path
import sys

from admission import C, inv, ct, constant, controls, sign_class
from calibration import Echelon, derivative, eta, family, generators, ij, multiply, tensor, variables, vec
from readout import coordinate, literal

group=tuple(i for i in range(48) if sign_class(i)==0)


def named(a,i,j,k):
    return 24*a+tensor.index((i,j,k))


def patches():
    rows=[]
    for a in (0,1):
        trace=tuple(named(a,0,i,i) for i in (1,2,3))
        u,v=named(a,1,2,3),named(a,2,3,1)
        for kind,base in [('trace',dict.fromkeys(trace,1)),('axial',{u:1,v:-1})]:
            for k in [None]+[i for i in group if i not in base]:
                entries=dict(base)
                if k is not None:
                    entries[k]=1
                rows.append((kind,a,tuple(entries.get(i,0) for i in range(48))))
    assert len(rows)==42
    return rows


def algebra():
    # The B block of a general invariant quadratic form. Verify the linear
    # implications of the saturated rows on all its coefficients.
    forms,free=family()
    cols=[t for t,k in enumerate(free) if variables[k][1]<48]
    sub=[{i:q for i,q in row.items() if i in cols} for row in forms]
    ref={t:derivative(vec((i,)),j) for t in cols for i,j in [variables[free[t]]]}
    span=Echelon()
    def add(i,x):
        z=multiply(inv,x)
        row={}
        for j,v in enumerate(z):
            if v:
                for k,w in sub[ij(i,j)].items():
                    row[k]=row.get(k,0)+v*w
        row={k:w for k,w in row.items() if w}
        assert sum(ref[k]*v for k,v in row.items())==x[i]
        return span.add(row)
    assert all((i in group)==(tensor[i%24][0]==0 and tensor[i%24][1]==tensor[i%24][2]
               or len(set(tensor[i%24]))==3 and 0 not in tensor[i%24]) for i in range(48))
    for a in (0,1):
        # Infinitesimal spatial rotation 13 on (12,1). The matrix is skew.
        j=named(a,1,2,1)
        g=generators[4]
        assert {i:-g[i][j] for i in range(48) if j in g[i]}=={
            named(a,1,2,3):1,named(a,2,3,1):-1}
    for kind,a,x in patches():
        if kind=='trace':
            assert ct(x)[4*a]==3
            for i in range(1,4):
                add(named(a,0,i,i),x)
    r0=span.rank()
    for a in (0,1):
        for i in range(1,4):
            x=[0]*48
            x[named(a,0,1,1)]=1
            add(named(a,0,i,i),x)
    r1=span.rank()
    for kind,a,x in patches():
        if kind=='axial':
            add(named(a,1,2,3),x)
            add(named(a,2,3,1),x)
    assert span.rank()==len(cols)
    print('connection coefficients',len(cols),
          'equalities after time traces, anisotropy and all distinct',r0,r1,span.rank())


def dec(u):
    return D(u.numerator)/D(u.denominator)


def shape(offset):
    z=D(4096)*abs(offset)
    if z<=1:
        return D(1)
    if z>=2:
        return D(0)
    t=z-1
    return sum(D(comb(13,k))*t**k*(1-t)**(13-k) for k in range(7))


def profile(n,index,T0=Q(0),x0=Q(0),dz=Q(0)):
    # Local coordinates of the indicated position in the full window.
    # Patch centers z=(index-21)/1024. -1 denotes the unchanged sector.
    d=D(1)/D(isqrt(isqrt(n)))
    rho=D(9)/(8*isqrt(n))
    rate=D(1)/(2*D(n)**D('0.125'))
    c=rate*(D(5)/3).sqrt()
    L=2**((n.bit_length()-1)//16)
    if index in range(42):
        mode,a,w=patches()[index]
    else:
        mode,a,w=('wave' if index==42 else 'baseline'),0,(0,)*48
    def f(t):
        return (t/2+L*t*t/(4*(1+(L*t)**2)))/2048
    @lru_cache(None)
    def read(r):
        t=dec(T0)+D(r[0])/(2*n)
        x=dec(x0)+D(r[1])/(2*n)
        mask=shape(dec(dz)+D(r[3])/(2*n)) if index>=0 else D(0)
        u=rate*t
        b=u.exp()
        z=(4*u).exp()
        g=(3*u/4+5*(z-1)/16).exp()
        N=g*b*b
        E=N*N
        length=(N,g,b,b)
        DX=[length[tensor[i%24][2]]*(1-d)*mask*val for i,val in enumerate(w)]
        Y=[D(0)]*8
        if mode=='trace':
            Y[4*a]=-mask*(1-d/n)
        # s_c and the actual v. On the scalar patch v retains the old value.
        v=[rho*eta[j%4]*(4*Y[j]-p/n)/(3*E) for j,p in enumerate(ct(DX))]
        v[0]-=c/N
        v[5]+=c/g
        P=[rho*sum(dec(q)*p for q,p in zip(row,DX) if q)/(n*E) for row in inv]
        B=[t-q for t,q in zip(P,multiply(C,v))]
        y=[0]*74
        y[0],y[5],y[10],y[15]=length
        y[64],y[65]=(c*t).exp(),(c*x).exp()
        if mode=='wave':
            y[64]*=1+mask*rho*f(t)
            y[65]*=1+mask*rho*f(x)
        for sector in (0,1):
            for i in range(4):
                y[66+4*sector+i]=-4*v[4*sector+i]
        for j,val in enumerate(B):
            _,i,q,k=coordinate(j)
            lc=D(0)
            if i==0 and q==k:
                lc=(g*(3+5*z)/4 if k==1 else b)*rate/N
            y[16+j]=(lc-eta[i]*eta[k]*length[k]*val)/n
        return tuple(round(p*n**6) for p in y)
    return read


def tests(n,ref,verbose=False):
    root=isqrt(isqrt(n))
    rho=Q(9,8*isqrt(n))
    assert root**4==n
    hmargin=Q(1,n*root)
    trials=0
    def check(kind,read,answer=True):
        nonlocal trials
        raw=literal(n,read,ref)
        trials+=1
        peak=max(map(abs,raw.values()))/rho
        assert (peak<=1)==answer,(kind,float(peak))
        if verbose:
            print(trials,kind,'%.12g'%float(peak))
        return raw,peak
    max_k=Q(0)
    max_y=Q(0)
    peak_l=Q(0)
    margin=Q(2)
    for index,(mode,a,x) in enumerate(patches()):
        raw,peak=check(mode,profile(n,index))
        for sign in (-1,1):
            peak_l=max(peak_l,*(abs(raw[i,sign])/rho for i in (64,65)))
            for j,z in enumerate(x):
                _,i,_,k=coordinate(j)
                wanted=eta[i]*eta[k]*(1-Q(1,root))*z
                max_k=max(max_k,abs(raw[16+j,sign]/rho-wanted))
            for i in range(8):
                wanted=hmargin-1 if mode=='trace' and i==4*a else 0
                error=abs(raw[66+i,sign]/rho-wanted)
                max_y=max(max_y,error)
        if mode=='trace':
            margin=min(margin,(1-peak)/hmargin)
    assert margin>Q(1,2)
    print('largest scalar fraction on first 42 samples %.10g'%float(peak_l))
    print('n=%d centers %d max K,y relative to threshold %.5g %.5g margin/target %.9g'%(
        n,trials,float(max_k),float(max_y),float(margin)))
    # Anisotropy in each sector, wave with independent gradients and one
    # old HX10 point. Check also the three types of transition.
    points=[(-1,0,0,0),(0,1,0,0),(21,1,0,0),(42,0,0,0),(42,0,1,0),(42,1,0,0),
            (0,1,1,1),(10,1,1,1),(42,1,1,1)]
    for index,u,v,ramp in points:
        raw,peak=check('outer region' if ramp else 'core',
                       profile(n,index,Q(u,64),Q(v,64),Q(3*ramp,8192)))
        if index in (0,21) and not ramp:
            assert 1-peak>hmargin/2
    item=next((x,y) for name,x,y,ok in controls(n) if name=='unit' and not ok)
    _,no=check('negative control',constant(n,*item),False)
    print('old and wave points, anisotropic plateaus, transitions and refusal:',
          trials,'local samples,',trials*148,'integer checks; refusal ratio %.10g'%float(no))


if __name__=='__main__':
    algebra()
    here=Path(__file__).resolve().parents[3]
    sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
    import check_gr_execution as c
    with contextlib.redirect_stdout(io.StringIO()):
        ref=c,c.literal_retention()
    with localcontext() as ctx:
        ctx.prec=140
        # The asymptotic estimate is not a finite-level guarantee: the
        # scalar row crosses the threshold on the coarser trial.
        n=2**24
        raw=literal(n,profile(n,0),ref)
        fraction=abs(raw[64,1])*8*isqrt(n)/9
        assert 1<fraction<1+Q(1,10**7)
        print('coarse control n=%d ell0/threshold %.12g rejected'%(n,float(fraction)))
        tests(2**28,ref,'--verbose' in sys.argv)
