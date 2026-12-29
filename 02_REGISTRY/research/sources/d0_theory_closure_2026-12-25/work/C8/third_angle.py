"""C8. A transverse angle on the original stationary grid."""
from itertools import product

import numpy as np
import sympy as sp

from check import ETA, site_rows, symbol
from oblique_angle import A, B, AMP, E, I, U, a, b, mu, Q, rot, rough, third, wave, stored

w0 = E[:, 2]
mat = np.outer(w0, I[3])


class Transverse:
    def __init__(self, j):
        self.j, self.h, self.n = j, 2.**-j, 2**j
        t = np.arange(self.n)*self.h
        self.F = wave(t, A, j)
        self.P = wave(t, B, j)
        self.BX = rough(t, j)

    def chi(self, i, x, k):
        z = (i+k) % self.n
        return np.pi/4+self.BX[x]+AMP*self.F[i]*self.P[z]

    def e(self, p):
        ix = np.rint(self.n*p[..., :3]).astype(int) % self.n
        i, j, k = np.moveaxis(ix, -1, 0)
        t = self.chi(i, (j-i) % self.n, k-i)
        u = -rot(t)@I[1] + w0/2
        return np.outer(w0, I[0])+u[..., None]*a+np.outer(I[2], b)+np.outer(I[0], I[3])

    def K(self, p, r, sector):
        beg = np.rint(self.n*(p-self.h*I[r]/2)).astype(int)
        i = beg[..., 0]
        k = beg[..., 2] % self.n
        t = ((r == 2)*AMP*self.F[i % self.n]*(self.P[k]-self.P[(k+1) % self.n])
             +(r == 3)*mu*self.h*np.cos(Q*(i % 3)))
        return (2*np.tan(t/2))[..., None, None]*U

    def phi(self, p, sector):
        return np.zeros(p.shape[:-1])

    def y(self, p, sector):
        return np.zeros_like(p)


def rows():
    print("Transverse angle: fixed K mean, joint C6 mean, joint cubic, origin at fixed K.")
    for j in (3, 4):
        g = Transverse(j)
        n, h = g.n, g.h
        p = h*np.array(list(product(range(3*n), range(n), range(n), [0])))
        raw, joint = [], []
        for z in np.array_split(p, (len(p)+127)//128):
            ge, gk, _, _ = site_rows(g, z, h, ETA, (0, 15))
            e = g.e(z)
            assert np.min(np.linalg.det(e)) > .3
            fixed = (ge*(mat@e)).sum(axis=(1, 2))
            k = np.stack([g.K(z+h*I[i]/2, i, 0) for i in range(4)], axis=1)
            raw.extend(fixed)
            joint.extend(fixed-.5*np.einsum("cmrij,mrij->m", gk, ETA@k))
        t = AMP*g.F[:, None]*(g.P-np.roll(g.P, -1))[None, :]
        theta = np.roll(t, -1, axis=0)-t
        v = np.roll(np.sin(t), -1, axis=0)-np.sin(t)
        assert abs(np.mean(raw)+np.mean(np.sin(theta))/(2*h*h)) < 3.e-12
        assert abs(np.mean(joint)+np.mean(np.sin(theta)-np.cos(theta)*v)/(2*h*h)) < 3.e-12
        cub = AMP**3*third(A, j)*third(B, j)/6
        assert abs(np.mean(joint)-cub) < .01*cub
        print(j, f"{np.mean(raw):.10e} {np.mean(joint):.10e} {cub:.10e} {raw[0]:.6f}")
    print(f"Joint cubic at 60 terms: {AMP**3*third(A, 60)*third(B, 60)/6:.10e}")


def mixed():
    print("j, max of the XY difference, fourth root of mean J_h^4 divided by h^1/4.")
    for j in (3, 5, 7, 9, 11):
        g = Transverse(j)
        i = np.arange(g.n)[:, None]
        k = np.arange(g.n)[None, :]
        x = g.n//4-1
        d = g.chi(i, x+1, k+1)-g.chi(i, x, k+1)-g.chi(i, x+1, k)+g.chi(i, x, k)
        w = g.chi((i+1) % g.n, x, k)-g.chi(i, x, k)
        norm = np.mean(w**4)**.25/g.h**.25
        assert abs(d).max() < 1.e-15 and norm > .03
        print(j, f"<1e-15 {norm:.8f}")

def lines():
    # r is the first derivative of the sine vector. Compare mixed and normal inputs.
    s, sig, lam, u, v, z = sp.symbols("s sig lam u v z")
    R = sp.eye(3)
    a0, b0 = sp.Matrix([-1, 1, 0]), sp.Matrix([-1, 0, 1])
    e = sp.Symbol('epsilon')
    V = sp.Matrix([-s+e*sig, s, e*lam])
    Z = sp.Matrix.hstack(*[R[:, i].cross(V) for i in range(3)])
    M = (-Z.T*(a0*b0.T+b0*a0.T)*Z).diff(e).subs(e, 0)
    assert (
        sp.expand(M[0, 0]-2*s*lam) == sp.expand(M[0, 2]-s*(lam-sig)) ==
        sp.expand(M[2, 2]+2*s*sig) == 0)
    f = 1-1/v
    assert sp.cancel(f*(1+z/(u*v))-(1-1/v**2)-(v-1)*(z-u)/(u*v**2)) == 0
    c = sp.symbols('c')
    d = 2*c*c-1
    assert sp.cancel((1-1/c)/(1-d/c)-(1-2*c)/(1+2*d)) == 0
    assert sp.factor(2*d*d-d-1-(2*d+1)*(d-1)) == 0
    print("Two inputs, oblique edge storage and the cosine transfer: exact.")


def terminal(sign):
    # Use C2 in the outgoing-edge convention, after changing to W on the two active axes.
    x, y, x1, l, m, n, o, p, q, G = sp.symbols("x y X l m n o P Q G")
    g = sp.Matrix([[x, y, l, n], [y, x1, m, o], [l, m, p, q], [n, o, q, G]])
    u, v, c, r, w, t = sp.symbols("u v c r w t")
    av = sp.Matrix(sp.symbols('a:4'))
    bv = sp.Matrix(sp.symbols('b:4'))
    a0 = sp.Matrix([-1, 1, 0, 0])
    h, k = sp.symbols('h k')
    tan = sign*sp.sqrt(3)
    H = symbol(g, [-tan, tan, 0, 0])
    # d sin k0/d angle = -1/2, d sin k2/d angle = 1.
    F0 = symbol(g, [(-tan+h)/(1+tan*h), tan, 0, 0])[:16, 1:].T*sp.Matrix(list(bv*a0.T))
    F2 = symbol(g, [-tan, tan, h, 0])[:16, 1:].T*sp.Matrix(list(av*a0.T))
    F = (F2/2-F0).diff(h).subs(h, 0)
    coeff = sp.Matrix([sp.Symbol("phi")]+[0]*12+[0, u, v, u, v, c]
                      +[0, r, -w/8-u, r, -w/8-u, t]+[w, w, -2*t, 2*c])
    T = sp.expand((H*coeff)[17:45, :]+F)
    K, Y = T[:24, :]/2, T[24:, :]
    S, S1, L, N = x+y, x1+y, l+m, n+o
    expect = {
        0: -av[2]+3*w*(x-x1)/8, 12: bv[2],
        1: av[1]-l*(u-3*w/4)-3*m*w/8-n*v,
        3: -av[0]-m*(u-3*w/4)-3*l*w/8-o*v,
        2: -l*r+n*u+(7*n-3*o)*w/8,
        4: -m*r+o*u+(7*o-3*n)*w/8,
        5: G*v-p*r+2*q*u+q*w/8,
        13: -bv[1]-c*n-3*l*t/2+S*(u+3*w/8),
        15: bv[0]-c*o-3*m*t/2+S1*(u+3*w/8),
        14: r*S-5*n*t/2, 16: r*S1-5*o*t/2,
        17: G*c-q*t+L*r-N*(u+3*w/8)
    }
    assert all(sp.expand(K[i]-expr) == 0 for i, expr in expect.items())
    assert sp.expand(Y[0]+Y[1]+(S+S1)*w/16-(bv[1]-bv[0])/2+N*c/2-L*t/2) == 0
    assert sp.expand(Y[2]+p*t-q*c-(av[0]-av[1])/4-L*(3*u/2+w/8)-3*N*v/2) == 0
    assert sp.expand(Y[3]-G*c+q*t-3*L*r/2+N*(3*u/2+w/16)) == 0
    # Cancellation of the possibly unbounded transverse components in a limiting branch.
    Hk = symbol(g, [-k, k, 0, 0])
    Yk = (Hk*coeff.subs(t, 0))[17:45, :]
    d = (1-k*k)/(1+k*k)
    r0 = (1-2*d)**2/8
    assert sp.cancel(Yk[27]+(d-1)*Yk[17]/2-G*c*d-r0*N*w) == 0
    assert sp.cancel(Yk[24]+Yk[25]-d*((S+S1)*w/8+c*N)) == 0
    print(f"Terminal {sign:+}: actual active K and readouts including the limit identities.")


def signs():
    beta, S, L = sp.symbols('beta S L')
    w, t = 1, beta
    u = -sp.Rational(3, 8)-3*t/2
    f = t*L*(u-3*w/sp.Integer(8))-(t+w)*(2*S*(u+3*w/sp.Integer(8))-3*L*t/2)
    assert sp.expand(f-3*t*(w*L+4*S*(w+t))/4) == 0
    l0 = -4*(1+beta)*S
    p0 = -l0*(1/(4*beta)+sp.Rational(15, 8))
    z = 8*beta**2-4*beta-1
    assert sp.expand(-(1+12*beta)*S-2*l0*beta-S*z) == 0
    assert sp.cancel(p0-l0**2/(2*S)+sp.Rational(9, 2)*S*(1+beta)
                     +S*(1+beta)*z/beta) == 0
    print("Schur complement has the wrong strict sign for either root: exact.")


def projection():
    # Polynomial contraction of the metric tests in the X,Y,Z basis.
    X, Y, Z, ac, b0, c0 = sp.symbols('X Y Z a b c')
    xi = sp.Matrix([X, Y, Z])
    R = sp.eye(3)
    H = sp.Matrix([[sp.Symbol('h00'), ac, b0], [ac, sp.Symbol('h11'), c0], [b0, c0, 0]])
    B = R[:, 0].cross(xi).dot(H*R[:, 1].cross(xi))
    assert sp.expand(B-Z*(c0*X+b0*Y-ac*Z)) == 0
    s, m0, m1, m2 = sp.symbols('s m0 m1 m2')
    tests = sp.Matrix([[0, 0, -2*s], [0, m2, -m1], [m2, 0, -m0]])
    assert sp.expand(tests.det()-2*s*m2**2) == 0
    print("Three fluxes in the oblique basis: coefficient determinant 2*s*m2^2.")


if __name__ == "__main__":
    lines()
    terminal(1)
    terminal(-1)
    signs()
    projection()
    mixed()
    stored(Transverse)
    rows()
