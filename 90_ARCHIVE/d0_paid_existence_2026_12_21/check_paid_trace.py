"""D0 #461. Registered bills, the first working address and the price differential.

Run from the repository root with Python -B.  --fields also applies the new
readout to the unmodified 74-row calculation in #334.  The comparison of
two classical old names is conditional, not a replacement of a pure input.
"""
from fractions import Fraction
from pathlib import Path
import hashlib
import math
import sys

import numpy as np
from scipy.linalg import block_diag
from check_paid_existence import literal76
import d0_price_relations_check as exact

if not __debug__:
    raise SystemExit("Run without -O")
root = Path(__file__).resolve().parents[2]
source = root / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py"
data = source.read_bytes()
if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != "4eb786f5523d33964099763f8dac1ef77fd9862a":
    raise RuntimeError("Unexpected revision of #334 check_gr_execution.py")
sys.path.insert(0, str(source.parent))
import check_gr_execution as c

mm, p, step = c.product, c.p, 1.e-20
E, Z, A, P = exact.E, exact.Z, exact.A, exact.P
add, mul, times = exact.add, exact.mul, exact.times

def close(x, y, label, tol=3.e-11):
    if not np.allclose(x, y, atol=tol, rtol=tol):
        raise ArithmeticError((label, np.max(abs(np.asarray(x)-y))))

def normsq(x):
    return add(*(mul(t, t) for t in x))

def first_address(word, u):
    # G acts on the working status b at stages 1 and 55. The medium
    # is separate. The original pure working input is |00> v v.
    assert [(i+1,b) for i,(g,b,_) in enumerate(word) if g=="G" and b==8]==[(1,8),(55,8)]
    assert len(word)==76 and word[0]==("G",8,0)
    mats, charges, _ = exact.run(word)
    assert sum(charges.values())==6912
    assert sum(k*n for k,n in charges.items())==25536
    start = [P,mul(A,P),mul(A,P),mul(P,P)]+[Z]*12
    assert normsq(start)==E
    def act(U,v):
        return [add(*(mul(a,b) for a,b in zip(row,v))) for row in U]
    whole=act(mats[-1],start)
    assert normsq(whole)==E
    # The two physical end copies read the complement of b.
    assert all(z==Z for i,z in enumerate(whole) if (i&3)!=(0 if i&8 else 3))
    first=act(mats[0],start)
    # Undo only the first matrix algebraically to obtain the suffix.
    undo=list(zip(*mats[0]))
    parts=[]
    for b in (0,1):
        one=[z if i//8==b else Z for i,z in enumerate(first)]
        part=act(mats[-1],act(undo,one))
        assert normsq(part)==(P,mul(P,P))[b]
        parts.append(part)
    assert [add(x,y) for x,y in zip(*parts)]==whole
    p3=mul(P,mul(P,P))
    assert all(normsq(row[8:])==p3 for row in parts)
    marked=add(*(normsq(row[8:]) for row in parts))
    old=normsq(whole[8:])
    assert marked==times(2,p3) and marked!=old
    x,y=E,Z
    for _ in range(4*u):
        x,y=add(mul(A,x),times(-1,mul(P,y))),add(mul(P,x),mul(A,y))
    assert x!=Z and old==mul(marked,add(E,times(-1,x)))
    # Exact witness on zero-based working names 0100 and 1000.
    M=mats[-1]
    skew=add(M[4][8],times(-1,M[8][4]))
    assert exact.gt(mul(skew,skew),Fraction(1,256))
    W=np.array([[float(exact.value(z)) for z in row] for row in M])
    return W, float(exact.value(old)), float(exact.value(marked)), float(exact.value(skew))

def prefix_payment(word):
    # #458 §59. At a fixed prefix all branch amplitudes have the same
    # extra factor p^r. A genuine balance comparison can detect it.
    double=[g=="G" for g,_,_ in word]
    r=[int(double[t-1] and double[t]) for t in range(len(word))]
    r.append(r[0])
    assert r[:5]==[0,0,0,1,0] and r[-1]==0
    delta=np.diff(r)
    assert sum(delta)==0 and np.array_equal(np.cumsum(delta),r[1:])
    # Suppose balances can be checked one unit at a time without feedback.
    # A common gross budget of 5*76 suffices for the unshifted paths.
    # Check the threshold for every reachable (name, gross) at the first seam.
    from check_paid_existence import transitions
    current={(0,0,0)}
    for t,op in enumerate(word[:3]):
        out=set()
        for i,b,d in current:
            for j,k in transitions(op,i):
                e=d^(k&1)
                toll=(4+k+d+e)//2
                assert 2*toll==4+k+d+e
                out.add((j,b+toll,e))
        current=out
    for _,b,_ in current:
        unit=5*len(word)-b
        assert 0 < unit and unit-sum(delta[:3]) < unit
    return sum(delta==1)

def names(n):
    # Primary code A -> 0, B -> 10. Equal depth, sorted by encoded length
    # then lexicographically. One yes/no comparison, including ties.
    d=n.bit_length()-1
    assert 2**d==n
    code=[format(i,"0%db"%d).replace("1","10") for i in range(n)]
    order=sorted(range(n),key=lambda i:(len(code[i]),code[i]))
    mu=p**np.array(list(map(len,code)))
    close(mu.sum(),1,"complete source")
    joint=np.outer(mu,mu)
    take=np.array([[(len(a),a)<=(len(b),b) for b in code] for a in code])
    w=(joint*take).sum(axis=1)
    ordered=mu[order]
    close(w[order],ordered*np.cumsum(ordered[::-1])[::-1],"right tail")
    assert np.min(-np.diff(w[order])) >= mu.min()**2*(1-1.e-11)
    assert len(np.unique(w))==n and 0.5<w.sum()<1
    # Marginals alone cannot justify factorization of the two old inputs.
    close((np.diag(mu)*take).sum(axis=1),mu,"perfectly correlated copies")
    return mu,w

def observed(work,archive,rho,u,v,kind):
    # No selection of intermediate medium histories. K adds DENSITIES,
    # G adds amplitudes. The final port has its actual (unnormalized) mass.
    def channel(M):
        return mm(M,rho,M.T)
    x,y=mm(work,work),mm(archive,work)
    if kind=="K":
        return u*channel(work),u*u*channel(x)+v*v*channel(y)
    return channel(u*work),channel(u*u*x-v*v*y)

class Readout:
    """OLD fixed calibrated centre. Price and gain are never differentiated
       after imposing a variable normalization."""
    def __init__(self,W,L,coef):
        n=len(W)
        self.n,self.W,self.L,self.coef=n,W,L,coef
        close(mm(W.T,W),np.eye(n),"central transfer")
        self.W2=mm(W,W)
        self.mu,self.w=names(n)
        self.rho=np.diag(self.w)
        self.gaps=self.w[None,:]-self.w[:,None]
        self.heat=c.thermal_sum(W,coef,L)
        self.angle=L*c.ALPHA
        jW=np.eye(n)
        N=np.zeros_like(W)
        for j,k in enumerate(range(L,len(coef),L),1):
            jW=mm(jW,W)
            N+=j*coef[k]*math.cos(k*c.ALPHA)*jW
        self.N=N
        self.H=np.divide(N.T-N,2*self.gaps,out=np.zeros_like(N),where=self.gaps!=0)
        close(self.H/coef[L],self.H.T/coef[L],"symmetric return question")
        self.factor=4*L/(c.BETA*self.heat)
        self.rotation=np.array([[math.cos(self.angle),-math.sin(self.angle)],
                                [math.sin(self.angle),math.cos(self.angle)]])
        self.split=.5*(1-(p-p*p)**L)

    def direct(self,work,archive):
        # Complex-step derivative of the full log Z. The determinant
        # is constant for this fixed splitter and fixed stage ranks.
        C=mm(np.kron(self.rotation,np.eye(self.n)),block_diag(work,archive))
        power=np.eye(2*self.n)
        value=(359+2*self.coef[0])*self.L*2*self.n
        for k in range(self.L,len(self.coef),self.L):
            power=mm(power,C)
            value+=4*self.L*self.coef[k]*np.trace(power)
        close(value.real,self.heat,"central partition function")
        return np.log(value).imag/(c.BETA*step)

    def data(self,work,archive,kind,rho=None):
        if kind=="K":
            u,v,eps=1-self.split,self.split,1
            b1=b2=1.
        else:
            u,v,eps=self.rotation[0,0],self.rotation[1,0],-1
            b1,b2=u,u*u-v*v
        first,second=observed(work,archive,self.rho if rho is None else rho,u,v,kind)
        X1=mm(self.W.T,first.imag/step,self.W)/b1
        X2=mm(self.W2.T,second.imag/step,self.W2)/b2
        return X1,X2,(X2-2*u*X1)/(eps*v*v)

    def price(self,work,archive,kind):
        _,_,Y=self.data(work,archive,kind)
        # Only the two contractions against H are needed. As a separate
        # control recover the skew entries from the two density changes.
        estimate=self.factor*np.sum(self.H*Y)
        gen=np.divide(Y,self.gaps,out=np.zeros_like(Y),where=self.gaps!=0)
        close(gen+gen.T,0,"skew in the central frame",2.e-9)
        close(np.trace(mm(self.N,gen))/self.coef[self.L],
              np.sum(self.H*Y)/self.coef[self.L],"matrix vs scalar",1.e-10)
        return estimate

def clocks():
    # Carry the #334 calibrated trace through the coefficient at 76.
    # The strict nonzero claim below uses an analytic bound on the
    # remaining harmonics, not a subtraction of close floating point logs.
    from contextlib import redirect_stdout
    from io import StringIO
    L=76
    with redirect_stdout(StringIO()):
        a0,aL=exact.thermal(L)
    coef=np.zeros(L+1)
    coef[0],coef[L]=float(a0),float(aL)
    r=Fraction(1,27*L)**L
    tail=2*r*(2-r)/(1-r)**2
    assert tail*32*3**L < Fraction(1,10**190)
    print("76 stages. Work status b on the original |00> v v. Names 4 and 8, zero-based.")
    print("a76 %.12g. Derivative tail / first harmonic < 1e-190 for this generator."%coef[L])
    for u in (3,6):
        for mixed in (False,True):
            word=literal76(u,mixed)
            W,before,marked,skew=first_address(word,u)
            shifts=prefix_payment(word)
            assert shifts==2*u+2
            R=Readout(W,L,coef)
            J=np.zeros_like(W)
            J[4,8],J[8,4]=1.,-1.
            phi=np.zeros(16)
            phi[:4]=np.kron([c.a,p],[c.a,p])
            pure=np.outer(phi,phi)
            mu=np.diag(R.mu)
            assert R.mu[4]==R.mu[8] and R.w[4]!=R.w[8]
            close(mm(J,phi[:,None]),0,"old pure input")
            close(mm(mu,J),mm(J,mu),"equal golden masses")
            B=mm(R.W2,J,W.T)
            close(mm(W.T,B)+mm(B.T,W),0,"archive variation")
            close(np.trace(B),-skew,"trace sensitivity")
            U,V=W,W+1j*step*B
            direct=R.direct(U,V)
            assert direct!=0
            for kind in ("K","G"):
                for old in (mu,pure):
                    first,second,_=R.data(U,V,kind,old)
                    close(first,0,"unchanged first return")
                    close(second,0,"unresolved second return")
                _,_,Y=R.data(U,V,kind)
                close(Y,mm(J,R.rho)-mm(R.rho,J),"detected pair")
                close(R.price(U,V,kind)/direct,1,"source from ordered returns")
                # Test an exact orthogonal rotation of the archive as well.
                z=.37
                moved=np.eye(16)+math.sin(z)*J+(1-math.cos(z))*mm(J,J)
                varied=mm(R.W2,moved,R.W.T)
                a,b=(1-R.split,R.split) if kind=="K" else (R.rotation[0,0],R.rotation[1,0])
                orig=observed(W,W,pure,a,b,kind)
                now=observed(W,varied,pure,a,b,kind)
                close(orig,now,"pure input at finite variation")
            print("u=%d insertion=%s b=1 %.12f tagged %.12f shifts=%d delta48=%+.10f dB=%.9g"%
                  (u,"II" if mixed else "I",before,marked,shifts,skew,direct))
    print("K and G: pure input and unsorted golden masses blind at first order.")
    print("Order bit and two returned densities recover the nonzero slope.")

def fields():
    """Apply the two scalar readings on the previous calibrated field map."""
    s=c.scene
    coeff=c.thermal_coefficients()[0]
    weights=c.scaled_weights(s.HORIZON,p,s.c0)
    info=s.lattice()
    state,gradient=s.fixture()
    time=1.21
    assert s.independent_euler(time)<1.e-12
    def off(x):
        return state+mm(x,gradient)
    def solution(x):
        return s.field(time+np.einsum("ni,i->n",x,s.P[0]))
    captured=[]
    def observer(frame,event,arg):
        if frame.f_code is c.calibrated_source.__code__ and event=="return":
            d=frame.f_locals
            captured.append((d["q"],d["vectors"].copy(),d["gamma"],d["slope"]))
    for label,sample in (("off",off),("solution",solution)):
        for width in (128,256,512):
            h=1/width
            prev=sys.getprofile()
            try:
                sys.setprofile(observer)
                original=c.source(h,sample,info,weights,coeff,inspect=False)
            finally:
                sys.setprofile(prev)
            assert len(captured)==1
            q,vectors,gain,slope=captured.pop()
            W=c.second_word(q)[0]
            T=c.second_word(q+1j*step)[0].imag/step
            R=Readout(W,c.PERIOD,coeff)
            assert R.n==32 and len(vectors)==74 and gain>0
            if width==128 and label=="off":
                print("Field test L=%d n=%d harmonics=%d joint mass=%.12g min gap=%.12g"%
                      (R.L,R.n,(len(coeff)-1)//R.L,R.w.sum(),min(np.diff(np.sort(R.w)))))
            rng=np.random.default_rng(7418)
            values=[]
            for dq in vectors:
                Q=rng.normal(size=W.shape)
                opposite=mm(W,Q-Q.T)
                work=W+1j*step*(T-opposite)
                archive=W+1j*step*(T+opposite)
                direct=R.direct(work,archive)
                split=R.price(work,archive,"K")
                coherent=R.price(work,archive,"G")
                close(np.array([direct,split,coherent])/slope,1,"actual slope",2.e-10)
                values.append(np.array([direct,split,coherent])*dq*np.sign(slope)/(gain*h**4))
            error=np.max(abs(np.array(values)-original[:,None]),axis=0)
            assert np.max(error)<1.e-10
            print("%-8s h=1/%d gamma=%.7g max abs over 74: direct %.4g K %.4g G %.4g"%
                  (label,width,gain,*error),flush=True)

if __name__=="__main__":
    clocks()
    if "--fields" in sys.argv:
        fields()
    print("Conditional classical comparison only. No physical admission. GR_closed=false.")
