"""D4. Verify the spacetime equations directly from the metric (SymPy)."""
from itertools import product
import sympy as s

t,r,th,ph = x = s.symbols('t r theta phi', real=True)
D = range(4)


def clean(a):
    return s.factor(s.trigsimp(s.cancel(s.expand(a))))


def curvature(diagonal):
    # Ric_{ij}=d_k Gamma^k_ij - d_j Gamma^k_ik + Gamma^k_kl Gamma^l_ij - ...
    g = s.diag(*diagonal)
    G = {}
    for k,i,j in product(D,repeat=3):
        G[k,i,j] = clean((g[k,i].diff(x[j])+g[k,j].diff(x[i])
                          -g[i,j].diff(x[k]))/(2*g[k,k]))
    Ric = s.zeros(4)
    for i in D:
        for j in range(i,4):
            z = sum(G[k,i,j].diff(x[k])-G[k,i,k].diff(x[j]) for k in D)
            z += sum(G[k,k,l]*G[l,i,j]-G[k,j,l]*G[l,i,k] for k,l in product(D,repeat=2))
            Ric[j,i] = Ric[i,j] = clean(z)
    scalar = sum(Ric[i,i]/g[i,i] for i in D)
    return Ric, (Ric-g*scalar/2).applyfunc(clean)


def polar():
    A = s.Function('A')(t,r)
    B = s.Function('B')(t,r)
    _,G = curvature([B*B/A,-1/A,-r*r,-r*r*s.sin(th)**2])
    m = r*(1-A)/2
    delta_r = B.diff(r)/B-A.diff(r)/A
    assert clean(A*G[0,0]/B**2-2*m.diff(r)/r**2)==0
    assert clean(-A*G[1,1]-2*m.diff(r)/r**2+2*A*delta_r/r)==0
    assert clean(G[0,1]-2*m.diff(t)/(r**2*A))==0
    assert clean(G[3,3]-G[2,2]*s.sin(th)**2)==0
    assert all(G[i,j]==0 for i,j in product(D,repeat=2) if i!=j and max(i,j)>=2)
    print('unreduced polar Einstein tensor OK')


def homogeneous():
    # In these variables the conformal factor a^2/k has a constant k.
    # Simultaneous reversal of time and the scalar profiles is allowed.
    a2 = s.cos(2*t)
    Ric,_ = curvature([a2,-a2,-a2*s.sin(r)**2,-a2*s.sin(r)**2*s.sin(th)**2])
    v = (s.atanh(s.sin(2*t))/2).diff(t)
    assert (Ric-s.diag(6*v**2,0,0,0)).applyfunc(s.trigsimp)==s.zeros(4)
    assert clean((a2*v).diff(t))==0
    print('homogeneous core: all Ricci components and both wave equations OK')


if __name__ == '__main__':
    polar()
    homogeneous()
