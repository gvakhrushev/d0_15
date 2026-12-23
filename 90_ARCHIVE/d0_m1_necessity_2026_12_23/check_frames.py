"""One expanding solution, the same physical test in three Lorentz frames.

The second scalar is constant. All numbers fed to the 74-direction kernel
are integers. Irrational preparation data are rounded at two precisions.
Rational bounds on roots, logarithms and exponentials then certify all
entries. Decimal approximations only propose candidates for rounding.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import isqrt, factorial
from pathlib import Path
import argparse
import contextlib
import io
import json
import sys
from check_wave import KERNEL, require

pairs = list(combinations(range(4),2))


def frame(t, name):
    r = {"rest":Q(1), "fixed":Q(2), "moving":2*t}[name]
    a,b=(r+1/r)/2,(r-1/r)/2
    require(a*a-b*b == 1,"exact Lorentz boost")
    return a,b


def root_ok(z,numer):
    return Q(2*z-1,2)**3 < numer < Q(2*z+1,2)**3


UNIT = 10**55
SQ = isqrt(2*UNIT**2)
ALPHAS = (Q(SQ,3*UNIT),Q(SQ+1,3*UNIT))


def exact_round(k,values):
    return all(Q(2*k-1,2) < v < Q(2*k+1,2) for v in values)


@lru_cache(None)
def scalar_bounds(t):
    # log(t)=2 atanh((t-1)/(t+1)). The omitted series is dominated
    # in absolute value by a geometric series. Outward snap before exp.
    z=(t-1)/(t+1)
    count=24
    log=sum(2*z**j/j for j in range(1,2*count,2))
    tail=2*abs(z)**(2*count+1)/((2*count+1)*(1-z*z))
    prod=[u*v for u in ALPHAS for v in (log-tail,log+tail)]
    lo=Q((min(prod)*UNIT)//1,UNIT)
    hi=Q((max(prod)*UNIT)//1+1,UNIT)
    def exp_bound(x,sg):
        require(abs(x)<1,"exponential interval")
        partial=sum(x**j/factorial(j) for j in range(count))
        return partial+sg*3*abs(x)**count/factorial(count)
    return exp_bound(lo,-1),exp_bound(hi,1)


def inputs(n,name):
    M=n**6
    @lru_cache(None)
    def read(x):
        t = 1+Q(x[0],2*n)
        a,b=frame(t,name)
        rate=1/t if name=="moving" else 0
        def values(prec):
            with localcontext() as ctx:
                ctx.prec=prec
                def real(w):
                    return Decimal(w.numerator)/w.denominator
                scale=real(t)**(Decimal(1)/3)
                r=[0]*74
                r[0]=round(M*a)
                r[8]=round(M*b)
                for pos,w in ((2,b),(5,1),(10,a),(15,1)):
                    r[pos]=round(M*scale*real(w))
                    require(root_ok(r[pos],(M*w)**3*t),"exact frame rounding")
                for sector,alpha in enumerate((Decimal(2).sqrt()/3,Decimal(0))):
                    start=16+24*sector
                    # -dL L^{-1} on time edges, conjugate B_{0j} on space edges.
                    r[start+1]=round(-(M//n)*rate)
                    for j,k,w in ((1,0,a),(1,3,b),(2,1,1),(3,2,a),(3,5,-b)):
                        index=start+6*j+k
                        r[index]=round((M//n)*(Decimal(1)/3+alpha)*real(w)*scale/real(t))
                        if sector==1:
                            require(root_ok(r[index],(Q(M,3*n)*w)**3/(t*t)),
                                    "exact link rounding")
                        else:
                            for u in ALPHAS:
                                require(root_ok(r[index],((M//n)*(Q(1,3)+u)*w)**3/(t*t)),
                                        "certified active connection")
                    r[64+sector]=round(M*real(t)**alpha)
                    r[66+4*sector]=round(4*alpha*M*real(a)/real(t))
                    r[68+4*sector]=round(4*alpha*M*real(b)/real(t))
                require(exact_round(r[64],(M*q for q in scalar_bounds(t))),"active clock")
                for j,w in ((66,a),(68,b)):
                    require(exact_round(r[j],(4*u*M*w/t for u in ALPHAS)),"active shift")
                require(r[65]==M and not any(r[70:]),"inactive sector")
                return tuple(r)
        result=values(78)
        require(result==values(130),"stable preparation of the active scalar")
        return result
    return read


def geometry():
    import sympy as s
    t=s.symbols("t",positive=True)
    a=t**s.Rational(1,3)
    w=s.sqrt(2)/(3*t)
    require(s.simplify(-3*a.diff(t,2)/a-3*w*w)==0,"time Ricci component")
    require(s.simplify(a*a.diff(t,2)+2*a.diff(t)**2)==0,"spatial Ricci components")
    require(s.simplify((a**3*w).diff(t))==0,"massless scalar")
    eta=s.diag(1,-1,-1,-1)
    generators=[]
    for i,j in pairs:
        B=s.zeros(4)
        B[j,i],B[i,j]=1,-eta[i,i]*eta[j,j]
        generators.append(B)
    for i in range(3):
        require(generators[i]**2-generators[5-i]**2==s.eye(4),"complementary planes")
    L=s.eye(4)
    r=s.symbols("r",positive=True)
    L[0,0]=L[2,2]=(r+1/r)/2
    L[0,2]=L[2,0]=(r-1/r)/2
    inv=eta*L.T*eta
    require(s.simplify(inv*L)==s.eye(4),"inverse")
    c,d=L[0,0],L[0,2]
    for j,comb in enumerate([c*generators[0]+d*generators[3],generators[1],
                             c*generators[2]-d*generators[5]]):
        require((L*generators[j]*inv-comb).applyfunc(s.simplify)==s.zeros(4),
                "conjugated link components")
    dynamic=L.subs(r,2*t)
    require((dynamic.diff(t)*inv.subs(r,2*t)-generators[1]/t).applyfunc(s.simplify)
            ==s.zeros(4),"time connection under a local change of frame")
    def limit(J):
        P=inv*J**2*L
        return s.simplify(sum((P*F+F*P)[0,i] for i,F in enumerate(generators[:3],1))/9)
    rows=[limit(J) for J in generators]
    targets=[s.Rational(2,9)*(1+L[0,0]**2-L[i,0]**2) for i in range(1,4)]
    for i in range(3):
        require(s.simplify(rows[i]-targets[i])==0,"boost in the time direction")
        require(s.simplify(rows[i]-rows[5-i]-s.Rational(2,3))==0,"diagonal Ricci")
    return {name:[str(s.simplify(z.subs(r,p))) for z in rows]
            for name,p in (("rest",1),("fixed",2),("moving",2))}


def run(d0,markers,n,name,exact):
    M=n**6
    s=82*M
    T=s*n**12
    U=32*(2*T)**4//n**8
    G=192*3*(16*T)**3*(n//8)**4
    require(Q(16*G,U)==Q(18,s),"same signed budget")
    rows=d0.issued_differences(n,inputs(n,name),markers,widths=(M,T))
    require(len(rows)==74 and all(len(x)==2 for x in rows),"all independent rows")
    require(all(type(v) is int and v%16==0 for x in rows for v in x),"integer paths")
    vals=[Q(M*(l+r),U) for l,r in rows[40:46]]
    limits=list(map(Q,exact[name]))
    require(max(abs(a-b) for a,b in zip(vals,limits)) <= Q(6,n),"frame estimate")
    paired=[vals[j]-vals[5-j] for j in range(3)]
    require(max(abs(z-Q(2,3)) for z in paired) <= Q(6,n),"complementary response")
    require(max(map(abs,rows[40]))>16*G,"at least one failed B01 probe")
    require(abs(vals[0])>Q(36,82),"infeasibility after cancellation of first variation")
    return {"n":n,"frame":name,"ratio_s_over_M":82,
            "six":[str(z) for z in vals],"pairs":[str(z) for z in paired],
            "sum_pairs":str(sum(paired)),
            "refused_40":[sg for sg,z in zip((-1,1),rows[40]) if abs(z)>16*G]}


def replay(root):
    path=(root/KERNEL).resolve()
    sys.path.insert(0,str(path.parent))
    import check_gr_execution as d0
    require(Path(d0.__file__).resolve()==path,"counting program")
    with contextlib.redirect_stdout(io.StringIO()):
        markers=d0.literal_retention()
    targets=geometry()
    cases=[run(d0,markers,n,name,targets)
           for n in (64,256,1024,4096) for name in targets]
    return {"limits":targets,"checks":cases}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[2])
    args=parser.parse_args()
    print(json.dumps(replay(args.repo.resolve()),sort_keys=True,indent=2))
