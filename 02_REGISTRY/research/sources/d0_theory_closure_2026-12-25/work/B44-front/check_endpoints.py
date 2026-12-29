"""Two endpoint responses of one signed edge. Exact algebra and rounded scalar replay."""
from functools import lru_cache
from math import isqrt

import sympy as sp

from check_anti import issue, sums
from check_corner_price import PAIRS, SKEW, act, cay, scalar
from check_versions import E, GEN, I, Q, R, ZERO, axis, eta, norm

NULL = sp.Matrix([[1, 1, 1, 1], [-1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
assert NULL.det() > 0 and not any((NULL.T*eta*NULL).diagonal())
MATS = [a*b.T for a in axis for b in axis]
TRI = [(i, j) for i in R for j in R if i <= j]
O = sp.zeros(4)


def action(i, c, y, a, v):
    f = 2*sp.trace(a)*y + act(-2*a+v*c.T, y)
    return [f[i, j] for j in R if j != i]


def solve_column(i, g, a, v):
    dg = g*a+a.T*g
    return sp.Matrix([*[dg[p, q] for p, q in TRI],
                      *[row for y in SKEW for row in action(i, g[:, i], y, a, v)]])


def symbol(i, g):
    return sp.Matrix.hstack(*[solve_column(i, g, a, ZERO) for a in MATS],
                            *[solve_column(i, g, O, v) for v in axis])


def rank(m):
    return m.to_DM().rank()


def algebra():
    for label, e in [('diagonal', I), ('one null', E), ('four null', NULL),
                     ('four dual null', NULL.inv().T)]:
        g = e.T*eta*e
        ranks = []
        for i in R:
            h = symbol(i, g)
            nuisance = rank(h[:, 16:])
            assert rank(h) == 16+nuisance
            assert rank(h[10:, :16]) == 12
            for v in axis:
                assert solve_column(i, g, v*axis[i].T, ZERO)[10:, :] == sp.zeros(18, 1)
            ranks.append(nuisance)
        # Exact Gram information from the six contracted area rows.
        def compound(m):
            return sp.Matrix([[m[i, k]*m[j, l]-m[i, l]*m[j, k]
                               for k, l in PAIRS] for i, j in PAIRS])
        b = e.det()*compound(e.inv())
        assert b*compound(eta)*b.T == e.det()**2*compound(g.inv())
        assert b.det() == e.det()**3
        print(label, "transport ranks 16/16 with metric, 12/16 in angular transport block, nuisance", ranks)


def rational_edge():
    x = E*(I+axis[2]*axis[3].T/5)
    z = NULL*(I+axis[1]*axis[3].T/4)
    k = GEN[1]/2+GEN[3]-GEN[5]/4
    n = x.inv()*cay(k)*z
    l = x.inv()*(I-k/2).inv()
    r = z.inv()*(I+k/2).inv()
    assert l == n*r and x.det()*n.det() == z.det()
    for y in SKEW:
        assert r*y*r.T == n.inv()*l*y*l.T*n.inv().T
    print("regular edge, noncommuting frame changes: exact endpoint congruence, 6 generators")


def alternating(n, coefficient):
    """Flat gauge change. Either persistent or vanishing across neighbors."""
    w = ((axis[0]+axis[1])*axis[2].T-axis[2]*(axis[0]+axis[1]).T)*eta
    assert w**3 == O
    m, t = n**6, n**12*isqrt(n)
    width = Q(1, m)
    r = cay(-coefficient*w)
    assert r.T*eta*r == eta and r*cay(coefficient*w) == I
    print(f"n={n}, tilt={coefficient}", end="")
    for phase in (0, 1):
        @lru_cache(None)
        def read(x):
            b = (phase+x[0]//2) % 2
            f = cay(b*coefficient*w)
            k = (2*b-1)*coefficient*w
            a = [sp.trace(k.T*g)/2 for g in GEN]
            assert sum((v*g for v, g in zip(a, GEN)), O) == k
            turns = a+[0]*18
            raw = list(f)+turns*2+[1, 1]+[0]*8
            digits = [sp.sympify(z)*m for z in raw]
            assert len(digits) == 74 and all(z.is_integer and abs(z) < 8*m for z in digits)
            return tuple(map(int, digits))
        rows, delivered = issue(n, read)
        assert max(abs(z) for pair in rows for z in pair) < Q(9, 8*isqrt(n))
        for a in (0, 1):
            assert all(b == O for b in sums(n, read, delivered, a).values())
    # From even index: forward 0, forward 1, reverse 0, reverse 1.
    # Compare the derivative on each of the first two edges in its traversal.
    def first(k):
        return cay(-coefficient*w+k)*r.inv()

    def second(k):
        return r*cay(k)*r.inv()

    def secant(fun, gen):
        def cost(s):
            return scalar(0, 1, I, fun(s*width*gen), ZERO, ZERO, t)
        return (cost(1)-cost(-1))/(2*width)
    gap = max(abs(secant(first, x)-secant(second, x)) for x in GEN)
    print(f", both parities: 148 pass, S=0, angular gap={float(gap):.9g}")
    assert abs(gap-coefficient) < Q(100*m, t)


def sample(n, i, level_sign):
    """One edge and the old words on both ends. The registration oscillates by n^(-1/4)."""
    h, delta, width = Q(1, n), Q(1, n**6), n**12*isqrt(n)
    tau = Q(1, isqrt(isqrt(n)))
    assert tau**4 == h
    k0 = (axis[0]+axis[1])*axis[2].T-axis[2]*(axis[0]+axis[1]).T
    w = k0*eta
    assert w**3 == O
    coeff = [Q(1, 2), Q(-1, 4), Q(3, 4), Q(-1, 2)]
    slow = [(axis[(p+1) % 4]+axis[p])*axis[(p+2) % 4].T/4 for p in R]

    def osc(x):
        return (-1)**int(sum(x))*tau

    def e(x):
        base = NULL*(I+h*sum((x[j]*slow[j] for j in R), O))
        return level_sign*cay(osc(x)*w)*base

    def gen(x, d):
        return (osc(x)-osc(x+d)+h*d.dot(sp.Matrix(coeff)))*w

    def probe(sign, j):
        u, v = sign*axis[i], axis[j]
        p = ZERO if sign > 0 else axis[i]
        steps = u, v, -u, -v
        orig = p, p+u, p+u+v, p+v, p
        frames = list(map(e, orig))
        x = frames[0]
        rho = sp.Matrix([Q(1, 2), Q(sign, 4), Q(-3, 8), Q(1, 4)])
        y = x*rho
        angles = [gen(z, d) for z, d in zip(orig, steps)]
        assert all((a/delta).is_integer and abs(a) < 8 for m in (*frames, *angles, y) for a in m)
        tail = ZERO
        suffix = I
        for b in range(1, 4):
            r = cay(angles[b])
            tail += suffix*(frames[b]+r*frames[b+1])*steps[b]*h/2
            suffix = suffix*r
        tail += frames[1]*u*h/2
        assert cay(angles[0])*suffix == I
        out = []
        for a in SKEW:
            def cost(t):
                first = cay(angles[0]+t*a*eta)
                return scalar(i, j, x, first*suffix, x*u*h/2+first*tail, y, width)
            out.append((cost(delta)-cost(-delta))/(2*delta))
        return sp.Matrix(out), rho, angles[0]

    dp = sp.zeros(6, 3)
    dq = sp.zeros(6, 3)
    for b, j in enumerate(p for p in R if p != i):
        dp[:, b], rp, k = probe(1, j)
        dq[:, b], rq, back = probe(-1, j)
        assert k == -back
    f, z = e(ZERO), e(axis[i])
    g = f.T*eta*f
    dg = (z.T*eta*z-g)/h
    target = slow[i]+coeff[i]*NULL.inv()*w*NULL
    inv = f.inv()*(I-k/2).inv()
    actual = f.inv()*cay(k)*z
    assert norm(actual-I-h*target) < 4*h**2
    linear = sp.Matrix([action(i, g[:, i], f.det()*inv*x*inv.T, target, (rp+rq)/2)
                        for x in SKEW])
    assert norm((dq-dp)/h-linear) < 128*h
    return dp, dq, g, dg, target


def paired(n, phase):
    data = [sample(n, i, phase) for i in R]
    basis = []
    for b in range(6):
        y = sp.zeros(4)
        for i, j in PAIRS:
            y[i, j] = data[i][0][b, j-1]/2
        basis.append(y-y.T)
    maximum = 0
    for i, (dp, dq, g, dg, target) in enumerate(data):
        # Use the observed area map, never the oscillating frame in the inverse.
        matching = sp.Matrix([[y[k, l] for k, l in PAIRS] for y in basis])
        requested = sp.Matrix([[y[k, l] for k, l in PAIRS] for y in SKEW])
        rebased = requested*matching.inv()*(n*(dq-dp))
        op = symbol(i, g)
        rhs = sp.Matrix([*[dg[l, r] for l, r in TRI], *list(rebased)])
        chosen = op.T.to_DM().rref()[1]
        assert len(chosen) == 20
        picked = list(chosen)
        answer = op[picked, :].inv()*rhs[picked, :]
        err = norm(sp.Matrix(4, 4, answer[:16])-target)
        maximum = max(err, maximum)
    print(f"n={n} sign={phase:+d} rounded derivatives={6*2*12}, max error/h={float(n*maximum):.6f}")
    assert maximum < Q(256, n)
    return data


if __name__ == "__main__":
    algebra()
    rational_edge()
    for n, tilt in ((256, Q(1, 4)), (4096, Q(1, 4)), (4096, Q(1, 8))):
        alternating(n, tilt)
    left = paired(4096, 1)
    right = paired(4096, -1)
    for i in R:
        assert left[i][0] == right[i][0] and left[i][1] == right[i][1]
    paired(65536, -1)
