"""Finite identities in (4219)-(4260). No assertion of a vacuum continuation."""

import sympy as sp


def integ(f, var, start, end):
    p = sp.Poly(sp.expand(f), var).integrate().as_expr()
    return sp.expand(p.subs(var, end)-p.subs(var, start))


def kernel():
    # tau=1. A C^2 test kernel on [-1/5,1/5]. No discretization error.
    z, a, b, t, v = sp.symbols("z a b t v")
    r = sp.Rational(1, 5)
    k = (r**2-z**2)**3
    k /= integ(k, z, -r, r)
    assert integ(k, z, -r, r) == 1 and k.subs(z, -z) == k
    miss = integ(k, z, a, r)
    c = integ(miss, a, 0, r)
    assert c > 0 and miss.subs(a, 0) == sp.Rational(1, 2)
    assert (miss.diff(a)+k.subs(z, a)).expand() == 0
    # a is the distance to either edge, b that of the second time.
    rank = miss*miss.subs(a, b)/c
    assert rank.subs({a: b, b: a}, simultaneous=True) == rank
    assert (integ(k, z, -a, r)+integ(rank, b, 0, r)).expand() == 1
    assert integ(k, z, -a, r) != 1
    # Left edge, support [0,t+r], plus the correction on [0,r].
    def mean(f):
        return (integ(k.subs(z, t-v)*f, v, 0, t+r)
                + integ(rank.subs({a: t, b: v})*f, v, 0, r)).expand()
    assert mean(1) == 1
    f = 1+v+3*v**2+v**3
    at_edge = k.subs(z, t)+rank.subs({a: t, b: 0})
    diff = (mean(f.diff(v))-mean(f).diff(t)).expand()
    extra = (rank.diff(a)+rank.diff(b)).subs({a: t, b: v})
    assert (diff+at_edge*f.subs(v, 0)+integ(extra*f, v, 0, r)).expand() == 0
    assert diff != 0 and integ(extra*f, v, 0, r) != 0
    print("4221-4223/4238: kernel mass 1, both endpoints, missing rank term detected")


def tensor():
    t, v = sp.symbols("t v")
    # Two field components, two derivative indices. The symbol is
    # symmetric in the pairs but not separately in its two indices.
    def coeff(s):
        return sp.Matrix(4, 4, lambda i, j:
                         (1+i+j)**2+(2+i*j)*s+(i-j)**2*s**2)
    def d(s):
        return sp.Matrix([1+s, 3-s, s**3-3, s**2+s])
    def odd(C):
        return (t-v)**3*d(v).dot(C*d(t))
    Ct, Cv = coeff(t), coeff(v)
    assert Ct == Ct.T and Ct[0, 3] != Ct[2, 1]
    raw = odd(Ct)
    swap = lambda f: f.subs({t: v, v: t}, simultaneous=True)
    target = odd(Ct-Cv)
    assert (raw+swap(raw)-target).expand() == 0 and target.expand() != 0
    assert (odd(coeff(1))+swap(odd(coeff(1)))).expand() == 0
    broken = coeff(1)
    broken[0, 3] += 1
    assert (odd(broken)+swap(odd(broken))).expand() != 0
    print("4239: variable 4x4 symbol, constant part cancels, asymmetric control fails")


def stored():
    x, t = sp.symbols("x t")
    # Standing scalar wave, w(0)=0. Each transition of zeta has unit mass.
    g = x**3+3*x*t**2
    w, p = g.diff(t), g.diff(x)
    assert w.diff(t) == p.diff(x) and w.subs(t, 0) == 0
    zeta = (x-1)**2*(3-x)**2
    outer, inner = -zeta.diff(x), zeta.diff(x)
    assert integ(outer, x, 2, 3) == integ(inner, x, 1, 2) == 1
    flow = integ(outer*w*p, x, 2, 3)-integ(inner*w*p, x, 1, 2)
    energy = integ(zeta*(w*w+p*p)/2, x, 1, 3)
    change = (energy-energy.subs(t, 0)).expand()
    assert change == integ(flow, t, 0, t)
    assert change.subs(t, 1) > 0 and change != -integ(flow, t, 0, t)
    N = 1+2*t+t**2
    Q = 2+t-3*t**2+t**4
    # 16*pi scaled to 1. Lagrangian flux and the signed defect.
    F, main = -Q.diff(t), Q*(-N**2).diff(t)/(2*N**2)
    dr = F-main
    assert sp.cancel((Q/N).diff(t)+dr/N) == 0
    assert sp.cancel((Q/N).diff(t)+(F+main)/N) != 0
    print("4219/4249/4251: exact positive energy gain", change.subs(t, 1),
          "and lapse cancellation, reversed signs rejected")


def sizes():
    s, a, M, delta, L = sp.symbols("s a M delta L", positive=True)
    tau = L*s
    vol = delta**3*s**3/s**2
    assert sp.simplify(vol*(1+L/delta)/(delta*s)-delta**2-L*delta) == 0
    assert sp.simplify((a*s)**3/s**2*M*s/(a*s)**2-a*M) == 0
    assert sp.simplify((1/tau)**2*s**2-L**(-2)) == 0
    assert sp.simplify(sp.sqrt(tau)*s/tau-sp.sqrt(s/L)) == 0
    assert sp.limit((1/sp.sqrt(L)+L*delta+delta**2).subs(
        delta, L**(-2)), L, sp.oo) == 0
    for p in range(1, 101):
        eps = sp.Rational(1, 8*(p+1))
        assert 1-2*eps-4*p*eps > 0 and 1-2*eps-4*p*eps-1 < 0
    print("4226/4235/4243/4260: delta^2+L delta, a M, nested limits and 100 powers")


if __name__ == "__main__":
    kernel()
    tensor()
    stored()
    sizes()
