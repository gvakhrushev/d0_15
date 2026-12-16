"""Exact scalar-target test for F1--6, SC1, T1--7 (5beef0e5f).

A single PF evaluation at x with four forward neighbours, not a one-vertex
periodic lattice. v_x=1/2, density=2, v_x*density=1. Flat identity links,
Lorentz coframe I, one varying material field, Psi_15=0. Lambda is a test
scale, not a norm certificate for the full Choi/CAR implementation.
Keep the full-bank readiness alpha_h>0 symbolic. Tables store exactly
    (Q_b - 4*kappa9*p^7)/(kappa9*p^7*alpha_h^2).
No compilation of the marked instrument, physical SAM controls, other
action terms or full stationary solution is claimed.
"""
from fractions import Fraction as R
from functools import total_ordering
from itertools import combinations, product
from math import comb


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


@total_ordering
class K:
    """x+y*p in Q(sqrt(5)), p=(sqrt(5)-1)/2. No floating comparisons."""
    def __init__(self, x, y=0):
        self.x, self.y = (x.x, x.y) if isinstance(x, K) else (R(x), R(y))

    def __neg__(self):
        return K(-self.x, -self.y)

    def __add__(self, b):
        b = K(b)
        return K(self.x+b.x, self.y+b.y)

    __radd__ = __add__

    def __sub__(self, b):
        return self + (-b)

    def __rsub__(self, b):
        return -self+b

    def __mul__(self, b):
        b = K(b)
        xy = self.y*b.y
        return K(self.x*b.x+xy, self.x*b.y+self.y*b.x-xy)

    __rmul__ = __mul__

    def __truediv__(self, b):
        b = K(b)
        n = b.x*b.x-b.x*b.y-b.y*b.y
        return self*K((b.x-b.y)/n, -b.y/n)

    def __pow__(self, n):
        out = K(1)
        for _ in range(n):
            out *= self
        return out

    def __eq__(self, other):
        b = K(other)
        return self.x == b.x and self.y == b.y

    def __lt__(self, other):
        b = K(other)-self
        x, y = 2*b.x-b.y, b.y
        if x >= 0 and y >= 0:
            return bool(x or y)
        if x <= 0 and y <= 0:
            return False
        return x*x > 5*y*y if x > 0 else x*x < 5*y*y


p = K(0, 1)
u = p**2
z = R(1, 2**20)
h, step, sref = R(1, 2), R(1, 32), 4
v, density, Lambda = R(1, 2), R(2), 2**12
eps = R(1, 64*Lambda)
bits = list(product(range(2), repeat=2))


def report(x, y):
    E, U = u*(1+x), p+u*y
    ell, B = 4*E*(1-E), 4*U**2*(1-U**2)
    A = ell+(1-ell)*B
    return z*(A+B)-z*z*A*B


def reference():
    # Differentiate SC1 directly, and cross-check PC3.
    l = 4*u*(1-u)
    A0 = l+(1-l)*l
    rx = z*(1-z*l)*(1-l)*4*u*(1-2*u)
    ry = z*((1-z*l)*(1-l)+1-z*A0)*8*p**3*(1-2*u)
    need(rx == 4*z*p**11*(1-4*z*p**3) > 0, "SC1 x derivative")
    need(ry == 8*z*p**6*(1-4*z*p**3*(1+p**6)+p**6*(1-4*z*p**3)) > 0,
         "SC1 y derivative")
    k0 = ry/rx
    t, w = h/2, h/20  # F2, chi_h=1
    ca, sa = (1+t*t)/(1-t*t), 2*t/(1-t*t)
    cb, sb = (1-w*w)/(1+w*w), 2*w/(1+w*w)
    F = sa*sb*(2+(ca-1)*(1-cb))/(2*h*h)
    need(ca**2-sa**2 == cb**2+sb**2 == 1 and 0 < F < R(1, 8), "F2--3")
    d = K(F)/(sref**2*k0)
    delta = eps*d
    need(k0 > 20 and k0*delta == eps*F/sref**2 > 0, "F4")
    amp2 = h*h*sref**2*d/4
    need(0 < amp2 < 1-p and 4*amp2/h**2 == sref**2*d, "F5--6 forward difference")
    return k0, delta, ry


k0, delta, ry = reference()
ref = report(k0*delta, 0)-report(-k0*delta, 0)


def comparator(q, ref_step=delta):
    # Seven genuine SC1 arguments at the SAME x. Factor alpha_h^2 out.
    d = ref_step
    args = [(0, d), (0, -d), (0, 0), (0, 0), (k0*d, 0), (-k0*d, 0),
            (0, -eps*q/density)]
    yp, ym, f, base, xp, xm, current = [report(x, y) for x, y in args]
    need(0 <= current <= 1 and f == base, "zero curvature")
    return v*density*((yp-ym)*(f-base)+(xp-xm)*(current-base))


def material(axis, i, j, s=step):
    # Actual F1 stencil: center x and the forward neighbour x+h*axis.
    center = s*(i-u)
    neighbours = [s*(j-u) if k == axis else K(0) for k in range(4)]
    need(all(t**2 < 1-p for t in [center]+neighbours), "material slack")
    return sum(sign*((t-center)/h)**2 for sign, t in zip((1,-1,-1,-1), neighbours))


def mix(A, x, y):
    return sum(A[i,j]*(x if i else 1-x)*(y if j else 1-y) for i, j in bits)


def contrast(A):
    return A[1,1]-A[1,0]-A[0,1]+A[0,0]


def corners(A, x, y, rho):
    need(rho < x < 1-rho and rho < y < 1-rho, "full sampling support")
    base = mix(A, x, y)
    diff = {(i,j): mix(A, x+i*rho, y+j*rho)-base for i, j in product((-1,1), repeat=2)}
    d = contrast(A)
    need(diff[1,1]+diff[-1,-1] == 2*rho*rho*d, "same shifts")
    need(diff[1,-1]+diff[-1,1] == -2*rho*rho*d, "opposite shifts")
    return diff


def test_scalar(axis, lam):
    sign = 1 if axis == 0 else -1
    matter = {b: material(axis, *b) for b in bits}
    need(contrast(matter) == -2*sign*(step/h)**2, "Lorentz center-neighbour coupling")
    A = {b: comparator(matter[b]) for b in bits}
    d = contrast(A)
    need(sign*d > 0, "actual T3 mixed difference after the minus in F1")
    need(contrast({b: comparator(matter[b], K(0)) for b in bits}) == 0, "no reference")
    # Pinning the neighbour to a single bit leaves a one-dimensional affine row.
    need(mix(A, u+step, 0)+mix(A, u-step, 0) == 2*mix(A, u, 0), "support lost")
    # Independent product SAM shifts, including samples close to p^2.
    for rho in (R(1, 2048), R(1, 64), R(3, 8)):
        gaps = corners(A, u, u, rho)
        need(any(g > 0 for g in gaps.values()) and any(g < 0 for g in gaps.values()),
             "both sides of the central Q")
    # At 3/8, using only common shifts misses one of the two signs.
    need(all(sign*i*j*g > 0 for (i,j), g in gaps.items()), "common-shift control")
    # T7 controls |Qhat_b-Q_b| by eta. Errors at BOTH endpoints count.
    need(all(lam*sign*i*j*g > R(2, 2**160) for (i,j), g in gaps.items()),
         "sufficient endpoint tolerance eta <= alpha_h^2 * 2^-160")
    # The central point need not be critical. Check an actual critical
    # product distribution in the same table as a separate test.
    x, y = (A[0,0]-A[0,1])/d, (A[0,0]-A[1,0])/d
    need((x,y) != (u,u), "do not assume central stationarity")
    need(mix(A, 1, y) == mix(A, 0, y) and mix(A, x, 1) == mix(A, x, 0),
         "stationary product point")
    rho = R(1, 32)
    for (i,j), g in corners(A, x, y, rho).items():
        need(g == i*j*rho*rho*d, "exact saddle at the critical product")
    print("axis", axis, "sign of mixed Q", sign, "central two-sided tests and saddle verified")


def test_hessian():
    # Zero material gradient at the unperturbed stencil. The order-s^2
    # SC1 coefficient is obtained from r_y(0,0) exactly. Use all ten
    # basis matrices of Sym(4), since the coefficient is linear in H.
    dirs = [[-1]*4]+[[int(i == j) for i in range(4)] for j in range(4)]
    # Recover the linear coefficient of comparator(t) from its actual
    # polynomial of degree <=8 via forward interpolation at 0,step,...,8*step.
    gain = sum((-1)**(k+1)*comb(8,k)*(comparator(k*step)-comparator(0))/(k*step)
               for k in range(1, 9))
    need(gain == -ref*ry*eps/density < 0, "nonzero quadratic coefficient")
    for i in range(4):
        for j in range(i, 4):
            H = [[int((k,l) in ((i,j),(j,i))) for l in range(4)] for k in range(4)]
            def form(y):
                return sum(H[k][l]*y[k]*y[l] for k in range(4) for l in range(4))
            W = {}
            for a, b in combinations(range(5), 2):
                values = {}
                for m, n in bits:
                    y = [((m-u)*r+(n-u)*t)/h for r, t in zip(dirs[a], dirs[b])]
                    values[m,n] = gain*form(y)
                W[a,b] = W[b,a] = contrast(values)*h**2/(2*gain)
            result = [[W[k+1,l+1] if k != l else
                       -W[0,k+1]-sum(W[k+1,t+1] for t in range(4) if t != k)
                       for l in range(4)] for k in range(4)]
            need(result == H, "all entries from ten off-diagonal contrasts")
    print("Quadratic order: ten independent symmetric matrices reconstructed exactly")


def main():
    kappa9 = u
    for _ in range(9):
        kappa9 = 4*kappa9*(1-kappa9)
    lam = kappa9*p**7
    need(R(9, 10) < kappa9 < 1 and R(1,50) < lam < R(1,25), "actual T3 prefactor")
    need(ref > 0 and v*density == 1, "nonzero reference and normalized PF site")
    for axis in range(4):
        test_scalar(axis, lam)
    test_hessian()


if __name__ == "__main__":
    main()
