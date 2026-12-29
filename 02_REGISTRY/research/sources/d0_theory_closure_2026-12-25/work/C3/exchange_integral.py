"""C3. Exact slices, resolvents, and the final-time boundary in (1540)."""

from fractions import Fraction as Q
import sympy as sp


def short_loops():
    # R^2 times circle length p. At r>=p/2 the lifted ball has overlapping sheets.
    def volume(p, r):
        d = min(r, p/2)
        return 2*d*(r**2-d**2/3)  # divided by pi

    for power in (6, 10, 18):
        p = Q(1, 2**power)
        r = 4*p
        v = volume(p, r)/r**3
        unit = volume(p, Q(1))
        assert Q(9, 10) < r*v/unit < 1
        assert volume(p, p/4)/(p/4)**3 == Q(4, 3)
        print("1549  period", p, "V(r)/r^3 / pi", v,
              "r*ratio vs unit", f"{float(r*v/unit):.8f}")


def throat():
    # m=2, r isotropic. Work from warped metric dl^2+R^2 dOmega^2.
    r = sp.Symbol("r", positive=True)
    f = 1+1/r
    n = 1/f
    R = f**2*r
    diff = lambda u: sp.factor(sp.diff(u, r)/f**2)
    H = lambda u: sp.diag(diff(diff(u)), *[sp.factor(diff(u)*diff(R)/R)]*2)
    radial = -diff(diff(R))/R
    tangential = (1-diff(R)**2)/R**2
    P = sp.diag(2*radial, *[radial+tangential]*2).applyfunc(sp.factor)
    assert sp.factor(P.trace()) == 0 and sp.factor(H(n).trace()) == 0
    b = sp.log(n)
    z = diff(b)**2
    h = H(b)
    h0 = h-sp.eye(3)*h.trace()/3
    integral = lambda x: sp.integrate(sp.factor(x*R**2*f**2), (r, 0, sp.oo))
    A2 = integral(z**2)
    assert A2 == Q(1, 5)
    assert integral(h[0, 0]*z) == A2/2
    assert integral(h0[0, 0]*z) == Q(5, 6)*A2
    assert integral((h0*h0).trace()) == Q(2, 3)*A2-integral(P[0, 0]*z)
    kdot = H(n)-n*P
    assert sp.factor(kdot.trace()) == 0
    zdot = integral((P*kdot).trace())
    assert zdot == -integral(n*(P*P).trace()) < 0
    print("1557/1558  units 4*pi, A^2", A2, "H0(db,db)", integral(h0[0, 0]*z),
          "P(db,db)", integral(P[0, 0]*z))
    print("1562  K=0, integral P^2", integral((P*P).trace()), "Z'(0)", zdot)


def resolvent():
    # Exactly noncommuting weight and positive square root.
    b = [1, 3, 7]
    B = sp.diag(*b)
    L = B*B
    a = sp.Matrix([[3, 1, 0], [1, 4, -1], [0, -1, 2]])/7
    u = sp.Matrix([1, -2, 3])
    I = sp.eye(3)
    assert a.is_positive_definite and (I-a).is_positive_definite
    comm = L*a-a*L
    assert not comm.is_zero_matrix
    l = sp.Symbol("l", nonnegative=True)
    R = (L+l**2*I).inv()
    kern = sp.Matrix(3, 3, lambda i, j: sp.factor(
        2/sp.pi*sp.integrate(l*l*R[i, i]*R[j, j], (l, 0, sp.oo))))
    assert all(kern[i, j] == Q(1, b[i]+b[j]) for i in range(3) for j in range(3))
    corr = kern.multiply_elementwise(comm)*u
    assert corr == B*a*u-a*B*u and corr.norm() != 0
    # Directly vary a positive root, compare to differentiated inverse.
    g = sp.Matrix([[1, 3, 1], [3, -2, 2], [1, 2, 1]])
    t = sp.Symbol("t")
    BB = B+t*g
    Ldot = (BB*BB).diff(t).subs(t, 0)
    direct = u.dot(BB*u).diff(t)
    assert direct == u.dot(kern.multiply_elementwise(Ldot)*u) != 0
    assert direct != u.dot(B.inv()*Ldot*u)/2  # scalar derivative is wrong
    print("1571/1575  commutator", *corr, "metric derivative", direct,
          "scalar shortcut", u.dot(B.inv()*Ldot*u)/2)


def powers():
    # lambda^2 included. Above A^2 the upper bound is integrated to infinity.
    for i, (alpha, beta, target) in enumerate([
            (Q(3, 2), -Q(5, 4), 1), (Q(1, 2), -Q(3, 4), 1),
            (Q(1, 2), -Q(3, 4), 1), (Q(3, 2), -Q(5, 4), 1),
            (Q(5, 2), -Q(5, 4), 2), (Q(0), Q(0), 2)]):
        assert (beta < -1) == (i in (0, 3, 4))
        assert alpha+2*(beta+1) == target
    print("1572-1578  six integrated exponents", 1, 1, 1, 1, 2, 2)


def last_slice():
    # Noncommuting positive matrices on three consecutive intervals.
    rot = sp.Matrix([[3, -4], [4, 3]])/5
    blocks = [sp.diag(3, 8), rot*sp.diag(4, 7)*rot.T, sp.diag(4, 6)]
    basis = [sp.eye(2), rot, sp.eye(2)]
    assert blocks[1]*blocks[0] != blocks[0]*blocks[1]
    v = sp.Matrix([2, -1])
    end = v.dot(blocks[-1]*v)
    change = 0
    cost = 0
    for j in (2, 1):
        # Each interval has omega * length = log 2, so exact exponentials.
        Qj = basis[j]
        bj = Qj.T*blocks[j]*Qj
        w = Qj.T*v
        dec = sp.diag(*(sp.Rational(1, 2)**x for x in bj.diagonal()))
        y = Qj*dec*w
        step = sum(bj[i, i]*w[i]**2*(1-dec[i, i]**2) for i in range(2))
        assert v.dot(blocks[j]*v)-y.dot(blocks[j]*y) == step
        assert (blocks[j]*y).norm() < (blocks[j]*v).norm()
        change += y.dot((blocks[j]-blocks[j-1])*y)
        cost += step
        v = y
    assert change != 0 and end-v.dot(blocks[0]*v) == cost+change
    print("1583/1584  end", end, "frozen decay", cost, "moving correction", change)


if __name__ == "__main__":
    short_loops()
    throat()
    resolvent()
    powers()
    last_slice()
