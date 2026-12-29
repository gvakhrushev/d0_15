"""Independent exact checks for (342), (362), (368), (374) and the moving tube.

Evaluate the normals of two-surfaces in a flat metric in nonlinear coordinates
via their ambient vectors. No Einstein evolution or numerical inference.
"""

from fractions import Fraction as Q
from itertools import product
from random import Random

import sympy as s


class Jet:
    """Two-jet at zero, represented by value and ordinary partial derivatives."""

    def __init__(self, value, d=None, h=None):
        self.v = Q(value)
        self.d = tuple(d) if d is not None else (0,)*4
        self.h = tuple(h) if h is not None else (0,)*16

    @staticmethod
    def jet(b):
        return b if isinstance(b, Jet) else Jet(b)

    def diff(self, i):
        return Jet(self.d[i], self.h[4*i:4*i+4])

    def __add__(self, b):
        b = self.jet(b)
        return Jet(self.v+b.v, (i+j for i, j in zip(self.d, b.d)),
                   (i+j for i, j in zip(self.h, b.h)))

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.v, (-i for i in self.d), (-i for i in self.h))

    def __sub__(self, b):
        return self+(-b)

    def __rsub__(self, b):
        return b+(-self)

    def __mul__(self, b):
        b = self.jet(b)
        return Jet(self.v*b.v, (i*b.v+j*self.v for i, j in zip(self.d, b.d)),
                   (self.h[4*i+j]*b.v+self.d[i]*b.d[j]+self.d[j]*b.d[i]+self.v*b.h[4*i+j]
                    for i, j in product(range(4), repeat=2)))

    __rmul__ = __mul__

    def __truediv__(self, b):
        b = self.jet(b)
        t = b-b.v
        return self*(1/b.v-t*(1/b.v**2)+t*t*(1/b.v**3))

    def sqrt_one(self):
        assert self.v == 1
        t = self-1
        return 1+t/2-t*t/8


def flat(seed):
    # A cubic coordinate change in Minkowski space with identity Jacobian at 0.
    # Symmetric second and third derivatives define a genuine local diffeomorphism.
    rng = Random(seed)
    all4, base, tang = range(4), range(2), range(2, 4)
    coeff = {}

    def d(axis, *indices):
        key = axis, tuple(sorted(indices))
        if key not in coeff:
            coeff[key] = Q(rng.randint(-6, 6), rng.randint(1, 4))
        return coeff[key]

    e = [[Jet(int(i == a), (d(a, i, j) for j in all4),
              (d(a, i, j, k) for j, k in product(all4, repeat=2))) for a in all4] for i in all4]

    def dot(u, w):
        return sum((1 if i else -1)*u[i]*w[i] for i in all4)

    gamma = {(i, j): dot(e[i], e[j]) for i, j in product(tang, repeat=2)}
    det = gamma[2, 2]*gamma[3, 3]-gamma[2, 3]*gamma[3, 2]
    inv = {(i, j): (1 if i == j else -1)*gamma[5-i, 5-j]/det for i, j in gamma}
    shift = {(a, i): sum(inv[i, j]*dot(e[a], e[j]) for j in tang) for a in base for i in tang}
    horiz = [[e[a][k]-sum(shift[a, i]*e[i][k] for i in tang) for k in all4] for a in base]
    g = {(a, b): dot(horiz[a], horiz[b]) for a, b in product(base, repeat=2)}
    determinant = (g[0, 1]*g[0, 1]-g[0, 0]*g[1, 1]).sqrt_one()
    P, B0 = g[1, 1]/(g[0, 1]+determinant), g[0, 0]/2
    A, B = (Jet(1), P), (B0, g[0, 1]-P*B0)
    lc = (B[1]/determinant, -B[0]/determinant)
    nc = (P/determinant, -Jet(1)/determinant)
    l, n = ([sum(c[a]*horiz[a][k] for a in base) for k in all4] for c in (lc, nc))
    for t, value in ((dot(l, l), 0), (dot(n, n), 0), (dot(l, n), -1)):
        assert t.v == value and not any(t.d) and not any(t.h)

    def xa(a, f):
        return f.diff(a)-sum(shift[a, i]*f.diff(i) for i in tang)

    def second(vec):
        return {(i, j): dot([t.diff(i) for t in vec], e[j]) for i, j in gamma}

    def trace(tensor):
        return sum(inv[ij]*value for ij, value in tensor.items())

    def divcov(covector):
        return sum(inv[i, j]*(covector[j].diff(i)-sum(ch[k, i, j]*covector[k] for k in tang))
                   for i, j in gamma)

    chi, chi_n = second(l), second(n)
    z, y = trace(chi), trace(chi_n)
    zeta = {i: -dot([t.diff(i) for t in l], n) for i in tang}
    ch = {(k, i, j): sum(inv[k, r]*dot([t.diff(i) for t in e[j]], e[r]) for r in tang)
          for i, j in gamma for k in tang}
    comm = {i: xa(1, shift[0, i])-xa(0, shift[1, i]) for i in tang}
    assert any(c.v for c in comm.values())
    for i in tang:
        geom = 2*sum(lc[a].diff(i)*A[a] for a in base)-sum(
            lc[a]*nc[b]*g[a, b].diff(i) for a in base for b in base)
        comm_term = sum(gamma[i, j]*comm[j] for j in tang)/determinant
        assert (2*zeta[i]+comm_term-geom).v == 0

    left, residual, wrong = [], [], []
    for a in base:
        kap = -dot([xa(a, t) for t in l], n)
        U = {(i, j): A[a]*chi[i, j]-B[a]*chi_n[i, j] for i, j in gamma}
        T = {(i, j): A[a]*chi[i, j]+B[a]*chi_n[i, j] for i, j in gamma}
        xi = {i: -B[a].diff(i)+B[a]*zeta[i] for i in tang}
        xi_n = {i: A[a].diff(i)+A[a]*zeta[i] for i in tang}
        for sc, second_form, vec, sign in ((z, chi, xi, 1), (y, chi_n, xi_n, -1)):
            # At this point gamma is the identity, all ambient curvature is zero.
            rhs = (sign*kap*sc+divcov(vec)-sign*sum(zeta[i]*vec[i] for i in tang)
                   -sum(second_form[i, j]*U[i, j] for i, j in gamma))
            assert (xa(a, sc)-rhs).v == 0
        for i in tang:
            div = sum(inv[j, k]*(T[k, i].diff(j)-sum(
                ch[r, j, k]*T[r, i]+ch[r, j, i]*T[k, r] for r in tang)) for j, k in gamma)
            lhs = (xa(a, zeta[i])-sum(zeta[j]*shift[a, j].diff(i) for j in tang)
                   +zeta[i]*trace(U))
            rhs = kap.diff(i)-div+A[a]*z.diff(i)+B[a]*y.diff(i)
            left.append(lhs.v)
            residual.append((lhs-rhs).v)
            wrong.append((lhs-rhs-zeta[i]*trace(U)).v)
    assert any(left) and not any(residual) and any(wrong)
    return len(residual), sum(bool(v) for v in wrong)


def spin():
    # An independent mixed-curvature check in the stationary l=1 sector.
    v, r, x, phi = s.symbols("v r x phi")
    m, j = s.symbols("m j")
    ux = s.Function("u")(r)
    f = 1-2*m/r
    # X_v = d_v - u*d_phi, X_r = d_r in advanced coordinates.
    # Terms linear in eps. The zeroth-order EF v,r block has inverse [[0,1],[1,f]].
    e = s.symbols("e")
    co = (v, r, x, phi)
    g = s.diag(-f, 0, r**2/(1-x*x), r**2*(1-x*x))
    g[0, 1] = g[1, 0] = 1
    ig = g.inv()
    g[0, 3] = g[3, 0] = e*g[3, 3]*ux
    ig[1, 3] = ig[3, 1] = -e*ux
    ind = range(4)
    ch = {(i, a, b): sum(ig[i, k]*(g[a, k].diff(co[b])+g[b, k].diff(co[a])
                                  -g[a, b].diff(co[k]))/2 for k in ind)
          for i, a, b in product(ind, repeat=3)}
    ric_rp = sum(ch[a, 1, 3].diff(co[a])-ch[a, 1, a].diff(phi)+sum(
        ch[a, a, b]*ch[b, 1, 3]-ch[a, 3, b]*ch[b, 1, a] for b in ind) for a in ind)
    test = s.cancel(ric_rp.diff(e).subs(e, 0))
    law = (1-x*x)*(r**4*ux.diff(r)).diff(r)/(2*r**2)
    assert s.cancel(test-law) == 0
    rotation = -2*j/r**3
    angular_zeta = -r**2*(1-x*x)*rotation.diff(r)/2
    moment = 2*s.pi*r**2*s.integrate(angular_zeta, (x, -1, 1))
    assert s.simplify(moment+8*s.pi*j) == 0
    print("dipole: 2r^2 Ric_rphi'/(1-x^2)=(r^4 u')'; u=-2j/r^3 gives J=-8*pi*j")


def edge():
    a, alpha, shear, v, eps, r = s.symbols("a alpha S v eps r", positive=True)
    result = 2*a*alpha**2-(2*a*alpha*shear-a*shear**2/2)
    assert s.expand(result-2*a*(alpha-shear/2)**2) == 0
    assert s.integrate(1/r**4, (v, 0, eps), (r, eps, 2*eps)) == 7/(24*eps**2)
    p, u, d, w = s.symbols("p u d w")
    ae = (p+eps*w*(u+eps*d))/(p+eps*w*u)
    assert s.cancel(ae-1-eps**2*w*d/(p+eps*w*u)) == 0
    print("rectangle: 7/(24 eps^2); moving tube: a-1 is quadratic, 2a*(alpha-S/2)^2")


if __name__ == "__main__":
    counts = [flat(seed) for seed in (3, 5, 11, 19)]
    print(f"four flat coordinate jets: {sum(n for n, _ in counts)} exact angular balances; "
          f"omitting area breaks {sum(k for _, k in counts)}")
    spin()
    edge()
