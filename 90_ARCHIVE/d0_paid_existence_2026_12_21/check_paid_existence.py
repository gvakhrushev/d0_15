"""A check of the paid event argument. No external data or modifications.
Degrees, inventory, weight ratios, controls, and coverage of the two clocks
are tested exactly in Q(sqrt(5)). Inputs: Sk11, G12, §§42 and 59 at 5a738dd9.
"""
from collections import Counter
import sympy as sp

from d0_price_relations_check import sequence

if not __debug__:
    raise SystemExit("Run with assertions enabled")

p=(sp.sqrt(5)-1)/2
A,B=sp.Integer(25),sp.Integer(21)

def clean(v):
    return sp.cancel(sp.expand(sp.radsimp(v)))

def equal(u,v):
    z=clean(u-v)
    if z!=0:
        raise AssertionError(z)

def f(d1,g):
    return g/(d1+g)

def deviation(k,avg):
    return (k+1)**2/k*(avg-f(k,sp.Integer(1)))

def gap(avg1,avg2):
    return clean(deviation(A,avg1)-deviation(B,avg2))

def scene():
    zones=[0]*9+[1]*11+[2]*13
    edges=[(i,j) for i,r in enumerate(zones) for j,s in enumerate(zones) if i<j and r!=s]
    degree=Counter(k for pair in edges for k in pair)
    assert len(edges)==359
    assert Counter(degree.values())=={24:9,22:11,20:13}
    assert (A,B)==(degree[0]+1,degree[32]+1)
    # Orthogonal rows of d_T for a single time input, before normalization:
    # one difference incidence on each incident edge, one old time row,
    # one changed time row with squared norm g. No gate probability assumed.
    for k in (A,B):
        for g in (p**2,p**(-2),sp.Integer(1)):
            space=(k-1)/(k+1)
            old=1/(k+1)
            new=g/(k+1)
            equal(new/(old+new+space),f(k,g))
            equal(new/old,g)
    print("K(9,11,13): 359 edges, degrees 24,22,20. Moved readings at g=1: 1/26, 1/22")

def hostile():
    one=sp.Integer(1)
    lo=sp.Rational(1,2)
    # One degree alone: two different positive strengths can have the same mean.
    y=2*f(A,one)-f(A,lo)
    hi=clean(A*y/(1-y))
    assert hi>1
    av=lambda k: (f(k,lo)+f(k,hi))/2
    equal(av(A),f(A,one))
    assert av(B)!=f(B,one) and gap(av(A),av(B))>0
    # Raw pooling forgets the dispersion before the two normalizations.
    hi=sp.Rational(3,2)
    equal(gap(f(A,(lo+hi)/2),f(B,(lo+hi)/2)),0)
    assert gap(av(A),av(B))>0
    # Even a mean of normalized readings fails if the incoming weights differ.
    def changed(k):
        t=clean((f(k,hi)-f(k,one))/(f(k,hi)-f(k,lo)))
        assert 0<t<1
        equal(t*f(k,lo)+(1-t)*f(k,hi),f(k,one))
        return t
    assert changed(A)!=changed(B)
    # Testing only a mixture can also hide a nonisometric action.
    # g=1 on the diagonal mixture of (1/2,3/2), not on either old name.
    equal((lo+hi)/2,1)
    print("Controls: one degree, raw pooling, different priors and one mixed input can miss a change")

def literal76(u,mixed):
    # Restore the 8-gate insertion in place of the 6 CX's of the 74-tick check.
    base=sequence(u,False)
    assert len(base)==74
    def word(s):
        return [(letter,2,0) for letter in s]
    C=[("C",2,1)]
    insert=word("XGGX")+C+(word("GG")+C if mixed else C+word("GG"))
    return base[:-12]+insert+base[-6:]

def transitions(op,i):
    kind,bit,ctrl=op
    step=bit if kind=="X" or (kind=="C" and i&ctrl) else 0
    work=[(i^step,0)] if kind!="G" else [(i,1),(i^bit,2)]
    return [(j^flip,k+cost) for j,k in work for flip,cost in ((0,1),(16,2))]

def invoices(word,u):
    L=len(word)
    assert L==76
    double=[g=="G" for g,b,a in word]
    reserve=[int(double[t-1] and double[t]) for t in range(L)]
    m=[reserve[(t+1)%L]-reserve[t] for t in range(L)]
    counts=Counter(m)
    n=2*u+2
    assert counts[1]==counts[-1]==n and sum(m)==0
    colour=origin=[bin(i).count("1")%2 for i in range(32)]
    gross=altered=edges=0
    for t,op in enumerate(word):
        new=[None]*32
        for i in range(32):
            trans=transitions(op,i)
            # Every column is normalized before applying the reserve multiplier.
            assert sorted(k for j,k in trans)==([2,3,3,4] if double[t] else [1,2])
            for j,k in trans:
                col=colour[i]^(k&1)
                assert new[j] in (None,col)
                new[j]=col
                left,right=2+colour[i],2+col
                bill=(k+left+right)//2
                paid=bill+m[t]
                assert paid>0 and 2*bill-left-right==k
                assert 2*paid-left-right==k+2*m[t]
                assert colour[i]+2*reserve[t]+2*(paid-left)-k==col+2*reserve[(t+1)%L]
                gross+=bill
                altered+=paid
                edges+=1
        colour=new
    assert colour==origin and edges==6912 and gross==altered==25536
    # A common multiplier for a fixed stage interval disappears from any
    # normalized conditional branch odds. The complete lap multiplier is one.
    assert sum(m)==0
    equal(p+p**2,1)
    equal(p**2+p**(-2),3)
    ga={j:clean(p**(2*j)) for j in counts}
    def observed(A):
        return clean(sum(c*f(A,ga[j]) for j,c in counts.items())/L)
    M,N=observed(A),observed(B)
    for k,avg in ((A,M),(B,N)):
        exact=sp.Rational(n,L)*k*(k-1)/((k+1)*(k*k+3*k+1))
        equal(avg-f(k,sp.Integer(1)),exact)
    D=gap(M,N)
    equal(D,sum(counts[j]*(A-B)*(v-1)**2/((A+v)*(B+v)) for j,v in ga.items())/L)
    assert D>0
    return n,M,N,D

def cover(word):
    # This is a *different* experiment: incoming old names are resolved
    # and can serve as next inputs. Reachability need not hold on a coherent lap.
    seen={0}
    for step in range(len(word)):
        seen={j for i in seen for j,k in transitions(word[step],i)}
        if len(seen)==32:
            return step+1
    raise AssertionError("incomplete support")

def same_norm_different_destination(u):
    first=sequence(u,False)
    second=sequence(u,True)
    assert cover(first)<65 and cover(second)<65
    for t,(op,other) in enumerate(zip(first,second)):
        for i in range(32):
            a,b=transitions(op,i),transitions(other,i)
            if t!=64:
                assert a==b
            assert sorted(k for j,k in a)==sorted(k for j,k in b)
    # On incoming r=1, b=0, s=0, m=0, the copy has a different address.
    before=2
    left=transitions(first[64],before)
    right=transitions(second[64],before)
    assert left==[(10,1),(26,2)] and right==[(3,1),(19,2)]
    assert {j for j,k in left}.isdisjoint(j for j,k in right)
    print("74 ticks, u=%d: 32 names by step %d in resolved test. Step 65 from name 2: {10,26} vs {3,19}."%
          (u,cover(first)))

# A pair of genuine zero tests does not distinguish signs without a reference.
# In the temporal row I-T the old amplitude can supply one *if* it is coherent.
def signed_control():
    a=sp.sqrt(p)
    for amp in [a,-a,p,-p,sp.Integer(0)]:
        plus=(a+p*amp)**2
        minus=(a-p*amp)**2
        equal((plus-minus)/(4*a*p),amp)
        equal(amp**2,(-amp)**2)
    print("Signed readout: (plus-minus)/(4ap) recovers an individual real amplitude on a coherent pair")

def full_price_derivative():
    """The source of §58 on three stages. A zero-mean scale is only a
    first-order null direction. We retain both H and the full cut resolvent."""
    import numpy as np
    from d0_price_relations_check import G,mm
    p0=float(p)
    z,beta=2.**-20,2*p0**2
    sizes=[9,11,13]
    groups=np.repeat(np.arange(3),sizes)
    adj=(groups[:,None]!=groups[None,:]).astype(float)
    rate=1/(adj.sum(axis=1)+2.)
    spatial=np.sqrt(np.outer(rate,rate))*(np.diag(adj.sum(axis=1))-adj)
    n,L=4,3
    D=L*n
    U=np.zeros((D,D))
    for t,h in enumerate([.3,.55,-.15]):
        r=np.array([[np.cos(h),-np.sin(h)],[np.sin(h),np.cos(h)]])
        j=n*((t+1)%L)
        U[j:j+n,n*t:n*t+n]=np.kron(G,r)
    eye=np.eye(D)
    P=np.diag([1.,1.,0.,0.]*L)
    Q=eye-P
    H=eye-U
    lap=np.kron(spatial,eye)+np.kron(np.diag(rate),mm(H.T,H))
    spec,V=np.linalg.eigh(lap)
    exp=np.exp(-beta*spec)
    part=359*D+2*exp.sum()
    base=mm(Q,U,P)
    F=mm(base.T,base)
    np.testing.assert_allclose(F,p0**2*P,rtol=1.e-13,atol=1.e-14)
    inv=np.linalg.inv(eye-z*F)
    def heat(X):
        diagonal=np.einsum("ji,jk,ki->i",V,np.kron(np.diag(rate),X),V,optimize=False)
        return -2*np.sum(exp*diagonal)/part
    KH=heat(eye-(U+U.T)/2)
    KJ=z*(D//2)*p0**2/(1-z*p0**2)
    assert KH<0 and KJ>0
    # A genuine nonzero scale, a balanced perturbation, and unequal scales.
    for rates in ([1.,0.,0.],[1.,-1.,0.],[-.6,.8,.1]):
        du=mm(U,np.diag(np.repeat(rates,n)))/2
        dh=heat(-mm(du.T,H)-mm(H.T,du))
        leak=mm(Q,du,P)
        dj=z*np.trace(mm(inv,mm(leak.T,base)+mm(base.T,leak)))
        # Compute the derivative of normalized counts in one degree by
        # complex continuation of g=1+s*rate, independently of H,J.
        g=1+1.e-20j*np.array(rates)
        deriv=np.mean(g/(25+g)).imag/1.e-20
        scale=26**2/25*deriv
        np.testing.assert_allclose([dh,dj],scale*np.array([KH,KJ]),atol=1.e-15,rtol=1.e-11)
        print("3-stage field-independent scale check",rates,"dH=%.9g dJ=%.9g recovered mean=%.9g"%
              (dh,dj,scale))
    print("All 425 x 12 modes, H and J checked separately. No identification of real tariffs assumed.")

if __name__=="__main__":
    scene()
    hostile()
    for u in (3,6):
        r=invoices(literal76(u,False),u)
        assert r==invoices(literal76(u,True),u)
        n,x,y,d=r
        print(f"76 ticks, u={u}, both words: 6912 arrows, gross 25536, shifts +/-{n} pairs")
        print(f"  moved averages {x}, {y}; discrepancy {d} = {float(d):.12g}")
        same_norm_different_destination(u)
    signed_control()
    full_price_derivative()
    print("Conditional event access only. GR_closed=false.")
