"""Recover the 43 coefficients from signed readings, not from a fitted field."""
import contextlib
from decimal import Decimal as D, getcontext
from fractions import Fraction as Q
from functools import lru_cache
import io
from math import isqrt
from pathlib import Path
import sys

from calibration import (certificate, family, eta, inverse, multiply, probes, rawindex,
                         settings, tensor, variables, ij, derivative, metric_system)
from probe import origin, clock, shift
from itertools import product

getcontext().prec=110
s=Q(1,16)
metric_rows=((0,0),(1,1),(2,2),(0,1))



def dot(x,y):
    return sum(u*v for u,v in zip(x,y))


def polar(free,params,forms):
    b=[sum(params[k]*v for k,v in row.items()) for row in forms]
    assert all(b[f]==params[i] for i,f in enumerate(free))
    return [[b[ij(i,j)] for j in range(64)] for i in range(64)]


def coordinate(i):
    a,j=divmod(i,24)
    u,v,k=tensor[j]
    return a,u,v,k


def calibration_data(n,num,restricted=False):
    x=settings()[num]
    m=n**6
    @lru_cache(None)
    def read(r):
        t,z=Q(r[0],2*n),Q(r[1],2*n)
        curved=(num==0 and not restricted)
        a=1+s*t+(s*t)**2/2 if curved else Q(1)
        adot=s+s*s*t if curved else 0
        L=(Q(1),a,a,a)
        y=[0]*74
        y[0],y[5],y[10],y[15]=L
        y[64],y[65]=(1+s*t,1-s*z) if curved else (Q(1),Q(1))
        for i in range(48):
            _,u,v,k=coordinate(i)
            lc=adot if u==0 and v==k else 0
            y[16+i]=(lc-eta[u]*eta[k]*s*x[i]*L[k])/n
        for i in range(8):
            y[66+i]=-4*s*x[48+i]
        assert all((v*m).denominator==1 for v in y)
        return tuple(int(v*m) for v in y)
    return read


def mixed(n,rate=D('0.5')):
    """HX10 with D=3, measured e, not the old CAR coordinates."""
    c=rate*(D(5)/3).sqrt()
    @lru_cache(None)
    def read(r):
        t,x=D(r[0])/(2*n),D(r[1])/(2*n)
        u=rate*t
        b=u.exp()
        z=(4*u).exp()
        a=(3*u/4+5*(z-1)/16).exp()
        N=a*b*b
        y=[0]*74
        y[0],y[5],y[10],y[15]=N,a,b,b
        y[64],y[65]=(c*t).exp(),(c*x).exp()
        y[66],y[71]=4*c/N,-4*c/a
        adot=a*rate*(3+5*z)/4
        for sector in (0,1):
            for i in (1,2,3):
                L=(a if i==1 else b)
                slope=(adot if i==1 else b*rate)
                y[15+24*sector+7*i]=(slope+(0 if sector else c*L))/(N*n)
        # C_e(dPhi_15) in the time boost and two spatial rotations.
        y[40]=N*c/(a*n)
        y[40+2*6+3]=b*c/(a*n)
        y[40+3*6+4]=b*c/(a*n)
        return tuple(round(q*n**6) for q in y)
    return read


def variation(x,a,b,mu):
    # At e=I, delta e = f E_ab e. mu=None means f=1, df=0.
    # mu in 0..3 means f=0 and df=e^mu.
    def F(i,j):
        return int(mu is None and i==a and j==b)
    def omega(k,i,j):
        return s if k and ((i==k and j==0) or (i==0 and j==k)) else Q(0)
    def cov(k,i,j):
        # First index lowered after taking frame covariant derivative.
        df=int(k==mu and i==a and j==b)
        return eta[i]*(df+sum(omega(k,i,z)*F(z,j)-F(i,z)*omega(k,z,j)
                              for z in range(4)))
    def tor(i,j,k):
        return cov(j,i,k)-cov(k,i,j)
    r=[]
    for offset in (0,24):
        for i,j,k in tensor:
            dlc=eta[i]*eta[j]*eta[k]*Q(tor(i,j,k)+tor(j,k,i)-tor(k,i,j),2)
            drift=sum(F(z,k)*eta[k]*eta[z]*x[offset+tensor.index((i,j,z))]
                      for z in range(4))
            r.append(-dlc-drift)
    r.extend([0]*8) # v in the Lorentz frame is -y/4.
    for offset in (56,60):
        for i in range(4):
            r.append(-sum(F(z,i)*eta[i]*eta[z]*x[offset+z] for z in range(4)))
    return r


@lru_cache(None)
def variation_data(a,b):
    x=tuple(s*v for v in settings()[0])
    return x,variation(x,a,b,None),[variation(x,a,b,k) for k in range(4)]


def contamination(B,a,b):
    # Contribution of the known quadratic terms to the signed raw e row.
    x,u,grad=variation_data(a,b)
    p=multiply(B,x)
    total=-int(a==b)*dot(p,x)/2-dot(p,u)
    for k in range(4):
        dx=[0]*64
        if k==0:
            dx[56],dx[61]=-s*s,-s*s
        elif k==1:
            dx[61]=s*s
        if k<2:
            dp=multiply(B,dx)
            total+=dot(dp,grad[k])
        if k==0:
            total+=3*s*dot(p,grad[k])
    return total


def literal(n,read,ref):
    # Compare an independent multiplication of all incident loops to the
    # repository checker, including every raw sign for the full 74 rows.
    def experiment(n,m,T,loops,cell):
        c,markers=ref
        raw=c.issued_differences(n,read,markers,widths=(m,T))
        starts=[x for x in product((-2,0,2),repeat=4) if x.count(0)>=2]
        inc={x:[] for x in (origin,)+tuple(shift(origin,i,1) for i in range(4))}
        initial={}
        for x in starts:
            for word in loops(x):
                used={z for step in word[0] for z in step[:2]}
                for site in used.intersection(inc):
                    inc[site].append(word)
                    if word not in initial:
                        initial[word]=sum(cell(word,r,read) for r in (0,1))
        result={}
        for i,row in enumerate(raw):
            for side,refval in zip((-1,1),row):
                pos=origin if not 16<=i<64 else shift(origin,((i-16)//6)%4,1)
                new=list(read(pos))
                new[i]+=side
                def get(x):
                    return tuple(new) if x==pos else read(x)
                total=sum(sum(cell(w,k,get) for k in (0,1))-initial[w] for w in inc[pos])
                assert int(refval)==2*(2*T//m)**3*total
                result[i,side]=-side*Q(n*n*total,32*T*m*m)
        assert len(result)==148
        return result
    return clock(n,(),experiment=experiment)


# The measured K row is centred at the midpoint of its *own* oriented
# edge. Both the calibration input and the conversion of the covector
# must be evaluated there; centre-of-cell replacement costs order h.
def location(n,setting,i):
    x=list(settings()[setting])
    if i>=48 or setting!=0:
        return x,Q(1)
    _,_,_,k=coordinate(i)
    t=Q(k==0,2*n)
    u=Q(k==1,2*n)
    a=1+s*t+(s*t)**2/2
    x[56]=1/(1+s*t)
    x[61]=1/(a*(1-s*u))
    return x,(a if k else Q(1))/a**3


def finite_inverse(n,B,cols,selected):
    matrix=[]
    for setting,i,_ in selected:
        x,_=location(n,setting,i)
        matrix.append([sum(val*B[ij(i,j)].get(c,0) for j,val in enumerate(x) if val)
                       for c in cols])
    return inverse(matrix)


def rescale(row,setting,i,side,n):
    q=row[rawindex(i),side]
    if i<48:
        _,a,b,k=coordinate(i)
        _,conversion=location(n,setting,i)
        return eta[a]*eta[k]*q*conversion/(n*s)
    return 4*q/s


def metric_block(forms,free,cols):
    # 4 x 39 map of internal parameters to the vierbein responses.
    block=[[] for _ in metric_rows]
    for col in cols:
        basis=[Q(i==col) for i in range(len(free))]
        M=polar(free,basis,forms)
        for row,(a,b) in zip(block,metric_rows):
            row.append(eta[a]*contamination(M,a,b)/(s*s))
    return block


def total_norm(block,inv):
    # Multiplication of the two triangular inverse blocks.
    mix=[[dot(row,col) for col in zip(*inv)] for row in block]
    tail=inverse(metric_system)
    full=[[-dot(row,col) for col in zip(*mix)]+row for row in tail]
    norm=max(sum(abs(x) for x in row) for row in inv+full)
    return norm


def check_metric_signs():
    # The reference has no pure-gradient term before elimination of U.
    # Test all three nonzero columns separately by direct metric variation.
    for col,(i,j) in enumerate(((0,0),(1,1),(0,1)),1):
        M=[[Q() for _ in range(64)] for _ in range(64)]
        for k in range(4):
            p,q=56+4*i+k,56+4*j+k
            M[p][q]=M[q][p]=-eta[k]
        got=[eta[a]*contamination(M,a,b)/(s*s) for a,b in metric_rows]
        assert got==[row[col] for row in metric_system]
    print('pure scalar signs before internal reduction: three independent columns checked')


def run():
    here=Path(__file__).resolve().parents[3]
    sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
    import check_gr_execution as c
    with contextlib.redirect_stdout(io.StringIO()):
        ref=c,c.literal_retention()
    inv,selected,cols,params=certificate()
    check_metric_signs()
    B,free=family()
    block=metric_block(B,free,cols)
    print('full limiting inverse norm',total_norm(block,inv))
    theory=polar(free,params,B)
    control=[contamination(theory,a,b) for a,b in metric_rows]
    print('known contribution to four raw e rows divided by s^2',list(map(str,[k/s**2 for k in control])))
    assert multiply(block,[params[i] for i in cols])==[
        e*eta[a]/(s*s) for e,(a,b) in zip(control,metric_rows)]
    sub=[t for t,k in enumerate(free) if variables[k][1]<56]
    assert len(sub)==27
    residual=[{t:z for t,z in form.items() if t in sub} for form in B]
    short=probes(residual,settings())
    small_inv=inverse([[row.get(t,0) for t in sub] for e,i,row in short])
    for n in (256,1024,4096):
        mixed_rows=literal(n,mixed(n),ref)
        mx=max(map(abs,mixed_rows.values()))
        print('HX10 n=%d max %.8g threshold %.8g'%(n,float(mx),9/(8*isqrt(n))))
        assert mx<Q(9,8*isqrt(n))
        actual=[literal(n,calibration_data(n,i),ref) for i in (0,1)]
        worst_raw,worst_coeff,worst_metric=Q(),Q(),Q()
        inv_h=finite_inverse(n,B,cols,selected)
        amp=max(sum(abs(t) for t in row) for row in inv_h)
        assert amp<18
        for side in (-1,1):
            for j in range(len(settings())):
                for i in range(56):
                    local,_=location(n,j,i)
                    err=abs(rescale(actual[j],j,i,side,n)-derivative(local,i))
                    worst_raw=max(worst_raw,err)
            rhs=[rescale(actual[j],j,i,side,n) for j,i,row in selected]
            recovered=multiply(inv_h,rhs)
            worst_coeff=max(worst_coeff,max(abs(v-params[t]) for t,v in zip(cols,recovered)))
            guessed=[Q() for _ in params]
            for t,q in zip(cols,recovered):
                guessed[t]=q
            fitted=polar(free,guessed,B)
            values=[]
            for a,b in metric_rows:
                base=actual[0][4*a+b,side]
                extra=contamination(fitted,a,b)
                values.append(eta[a]*(base-extra)/(s*s))
            final=multiply(inverse(metric_system),values)
            worst_metric=max(worst_metric,max(abs(v-q) for v,q in zip(final,(1,0,0,0))))
            assert worst_coeff<=amp*worst_raw
        print('midpoint inverse norm %.10f, total %.10f'%
              (float(amp),float(total_norm(block,inv_h))))
        print('n=%d max residuals: 112 input rows %.5g, 39 coefficients %.5g, 4 remaining %.5g' %
              (n,float(worst_raw),float(worst_coeff),float(worst_metric)))
        assert worst_raw<Q(30,n*n) and worst_metric<Q(100,n*n)
        # After HX10, constant scalars and the same two internal settings
        # suffice. Reuse B, which is already flat with constant scalars.
        reduced=[literal(n,calibration_data(n,0,restricted=True),ref),actual[1]]
        err=Q()
        for side in (-1,1):
            rhs=[rescale(reduced[j],1,i,side,n) for j,i,row in short]
            values=multiply(small_inv,rhs)
            err=max(err,max(abs(v-params[t]) for t,v in zip(sub,values)))
        assert err<Q(30,n*n)
        print('reduced 27 max error %.6g'%float(err))


if __name__=='__main__':
    run()
