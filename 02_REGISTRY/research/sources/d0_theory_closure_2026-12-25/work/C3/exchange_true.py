"""Independent initial and algebraic checks for (839)–(858)."""
from itertools import product

import numpy as np
import sympy as s


def algebra():
    I, j = s.eye(2), s.I
    P = [s.Matrix([[0,1],[1,0]]),s.Matrix([[0,-j],[j,0]]),s.diag(1,-1)]
    b = s.Matrix(s.symbols("b:3",real=True))
    c = s.Matrix(s.symbols("c:3",real=True))
    x = s.Matrix(s.symbols("x:3",real=True))
    t = s.symbols("t",real=True)

    def mat(v):
        return sum((p*a for p,a in zip(P,v)),s.zeros(2))

    A, V = mat(b-j*c)/2, t*I+mat(x)
    assert s.expand(2*s.trace(A.H*A)-b.dot(b)-c.dot(c)) == 0
    assert (A*V+V*A.H-b.dot(x)*I-mat(t*b+c.cross(x))).applyfunc(s.expand) == s.zeros(2)
    B = s.Matrix(2,2,lambda a,k:s.Symbol(f"z{a}{k}")+j*s.Symbol(f"w{a}{k}"))
    assert s.expand((B*V*B.H).det()-B.det()*s.conjugate(B.det())*V.det()) == 0
    # In the singular directions the matrix inverse bound has sharp factor two.
    a1,a2 = s.symbols("a1 a2",positive=True)
    w = 2*(a1*a2)**2/(a1*a1+a2*a2)
    assert s.simplify(2-w/a2**2-2*a2**2/(a1**2+a2**2)) == 0
    print("847-852: Pauli action, Lorentz signs, determinant, inverse bound exact")
    # On one chiral block products c_i c_j act by -sigma_i sigma_j.
    f = s.Symbol("f",positive=True)
    C = [j*p for p in P]
    conn, dpsi = [], []
    for a in range(3):
        conn.append(-sum((b[k]*C[a]*C[k] for k in range(3) if k!=a),s.zeros(2))/f)
        dpsi.append(-2*b[a]*I/f**3+conn[-1]/f**2)
    assert sum((p*u for p,u in zip(C,dpsi)),s.zeros(2)).applyfunc(s.expand)==s.zeros(2)
    energy = f**2*sum((u.H*u for u in dpsi),s.zeros(2))
    assert (energy-6*b.dot(b)*I/f**4).applyfunc(s.expand)==s.zeros(2)
    conn_norm = sum(2*s.trace(Ci.H*Ci) for Ci in conn)*f**2
    assert s.expand(conn_norm-8*b.dot(b)) == 0
    print("854: Dirac zero, single-column coefficient 6, six-pair coefficient 8")
    r,m,F = s.symbols("r m F", positive=True)
    u = F+m/(2*r)
    flow = -8*s.pi*r**2*u.diff(r)/u**3
    assert s.simplify(flow - 4*s.pi*m/u**3) == 0
    assert s.simplify(flow.diff(r)-4*s.pi*r**2*6*u.diff(r)**2/u**4)==0
    assert s.limit(flow,r,0)==0 and s.limit(flow,r,s.oo)==4*s.pi*m/F**3
    print("857: one pole with constant background, full flux 4*pi*alpha/F^3")
    tau = s.Symbol("p",positive=True)
    boost = s.diag(tau,1/tau)
    L = s.trace(boost*boost.T)/2
    q = (tau**4-1)/(tau**4+1)
    assert s.simplify(1/L**2-(1-q**2))==0
    print("858: unit determinant, w^2=1-q^2, exact")


def grid(n,order=8,show=True):
    # Exact B19 sum at every quadrature point, including all other poles.
    h = 1./n
    grid = np.indices([2*n-1]*3).reshape(3,-1).T-(n-1)
    grid = grid[np.sum(grid**2,axis=1)<n*n]
    sites = grid*h
    alphas = h**3 * .1*(1.-np.sum(sites**2,axis=1))**8
    p = np.array([.25,0,0])
    idx = np.flatnonzero(np.all(sites==p,axis=1))
    assert len(idx)==1
    pole = int(idx[0])
    dist = np.linalg.norm(sites-p,axis=1)
    dist[pole]=np.inf
    reg = 1.+np.sum(alphas/(2*dist))
    mass = alphas[pole]*reg
    target = 4*np.pi*mass/reg**4
    radius = .25*h**1.5
    z, weights = np.polynomial.legendre.leggauss(order)
    phi = np.arange(2*order)*np.pi/order
    directions = np.array([[np.sqrt(1-t*t)*np.cos(a),np.sqrt(1-t*t)*np.sin(a),t]
                           for t,a in product(z,phi)])
    weights = np.repeat(weights,2*order)*np.pi/order
    flux = 0.
    for start in range(0,len(weights),8):
        N = directions[start:start+8]
        d = (p-sites)[None,:,:]+radius*N[:,None,:]
        dsq = np.einsum('ijk,ijk->ij',d,d)
        c = .5*alphas[None,:]/np.sqrt(dsq)
        field = 1.+c.sum(axis=1)
        normal = -(c/dsq*np.einsum("ijk,ik->ij",d,N)).sum(axis=1)
        flux += np.sum(weights[start:start+8]*(-2*radius**2*normal/field**3))
    err = abs(flux/target-1)
    assert err < h**1.5
    if show:
        print(f"n={n:2d} holes={len(sites):5d} ADM={alphas.sum():.8f} "
              f"flux/target={flux/target:.7f} relative_error/h^1.5={err/h**1.5:.6f}")
    return err


if __name__ == "__main__":
    algebra()
    errors = [grid(n) for n in (4,8,12,16)]
    assert all(a>b for a,b in zip(errors,errors[1:]))
    assert all(abs(grid(n,12,False)-e)<1e-12 for n,e in zip((4,8,12,16),errors))
    print("two sphere quadratures, change of ratios below 1e-12")
