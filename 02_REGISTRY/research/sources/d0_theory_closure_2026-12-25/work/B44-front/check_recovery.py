"""Local inverse of received columns, with two adjacent levels and a one-level kernel."""
from functools import lru_cache
from itertools import combinations, product
from math import isqrt

import sympy as sp

from check_anti import I, PERM, R, SIGNS, keys
from check_twins import eta, experiment

Q = sp.Rational
p0 = sp.Matrix([1, 1, 1, 2])
labels = (1, 2, 3, 3)
m = [None, -I[:, 1], I[:, 2], I[:, 3]]
E0 = sp.Matrix.hstack(*(p0[i]*I[:, 0]+sum(
    (m[s] for s in range(1, 4) if s != labels[i]), sp.zeros(4, 1))/p0[i] for i in R))
D = [sp.diag(1, *(1 if j == a else -1 for j in range(1, 4))) for a in labels]
Z = sp.zeros(4, 1)


def old_versus_old(n):
    M = n**6
    blocks = []
    for u in range(3):
        frame = PERM**u
        rotations = [frame*d*(frame*PERM).T for d in D]
        assert all(r**3 == I and (I+r).det() == 4 for r in rotations)
        blocks.append(tuple(map(int, frame*E0*M))+tuple(z*M for z in keys(rotations)*2))

    def sample(b):
        @lru_cache(None)
        def read(x):
            k = sp.Matrix([i//2 for i in x])
            f = M*(1+b*p0.dot(k)/(n*8))
            assert f.is_integer
            return blocks[sum(k) % 3]+(M, int(f))+(0,)*8
        return read

    u, _, fail1, _ = experiment(n, sample(0))
    v, _, fail2, _ = experiment(n, sample(1))
    assert not fail1 and not fail2
    assert all(list(x) == list(y) == [0, 0] for a, b in zip(u, v) for x, y in zip(a, b))
    print("one level, n", n, "all 148 differences in both sectors equal to zero")


def stencil():
    for j in R:
        for s in SIGNS:
            yield 1, Z, (j-1) % 4, s, j, 1
        for k in (1, 3):
            B = k*I[:, j]
            for i, l in (combinations(R, 2) if j < 2 else [(j-1, j)]):
                for s, t in product(SIGNS, repeat=2):
                    yield 4, B, i, s, l, t


def tick(x, H):
    return Q(sp.sign(x)*sp.floor(abs(x)*H+Q(1, 2)), H)


def shifted(Qw, tau, e, j, n, rounded):
    """Only the two versions of one column and local e."""
    M, H = n**6, n**12*isqrt(n)
    row = e.inv()[j, :]
    p = max(R, key=lambda a: abs(row[a]))
    v = Qw*eta*row.T
    plus, minus = (v+s*tau*row[p]/M for s in (1, -1))
    if rounded:
        plus, minus = (x.applyfunc(lambda z: tick(z, H)) for x in (plus, minus))
    return M*(plus-minus)/(2*row[p])


def square(E, p, rot, n, B, i, s, j, sign):
    """The direct source gives tau. The inverse uses only rot, E and column readings."""
    a, b = s*I[:, i], sign*I[:, j]
    d = B+a+b
    x, P, y, u, A = d, I, Z, Z, sp.zeros(4)
    f = lambda v: 1+p.dot(v)/n
    for direction, k in ((-a, i), (-b, j), (a, i), (b, j)):
        # The rotations used for these tests are involutions.
        x2, P2 = x+direction, P*rot[k]
        y += (P*E*direction*f(x)+P2*E*direction*f(x2))/(2*n*f(d))
        for v, prefix in ((x, P), (x2, P2)):
            term = prefix*E*direction
            u += term
            A += term*(v-d).T
        x, P = x2, P2
        if x == B:
            via = P
    assert x == d and P == I
    rhs = rot[j]*E*(a+b)*a.T-rot[i]*E*(a+b)*b.T-E*(a-b)*(a+b).T
    assert A == via*rhs
    U = PERM**(sum(d) % 3)
    return U*A, U*u, U*y, U*E, j, n, f(d)


def greedy(A):
    orth = I
    rows = []
    for _ in R:
        squared = (A*orth).multiply_elementwise(A)*sp.ones(4, 1)
        i = max(range(A.rows), key=lambda k: squared[k])
        v = orth*A[i, :].T
        assert v.dot(v) == squared[i] > 0
        orth -= v*v.T/squared[i]
        rows.append(i)
    assert orth == sp.zeros(4)
    return rows


def test(E, p, n, label):
    data = [square(E, p, D if scale == 4 else [r**4 for r in D],
                   n*scale, B, i, s, j, sign)
            for scale, B, i, s, j, sign in stencil()]
    A = sp.Matrix.vstack(*(row[0] for row in data))
    assert A.shape == (480, 4) and (A.T*A).det() > 0
    sel = greedy(A)
    left = A[sel, :].inv()
    exact, received = [], []
    for k in sel:
        block, l = divmod(k, 4)
        _, u, y, e, j, nn, f = data[block]
        for rounded, target in ((False, exact), (True, received)):
            yc = shifted(I, y, e, j, nn, rounded)
            target.append(2*nn**2*yc[l]-nn*u[l])
        assert exact[-1]*f == A[k, :].dot(p)
        assert abs(received[-1]-exact[-1]) <= 8*nn**2*nn**6/(nn**12*isqrt(nn))
    estimate = left*sp.Matrix(received)
    error = max(map(abs, estimate-p))
    assert error < Q(1, n)
    if E == E0:
        single = [row for row in data if row[5] == 4*n]
        assert all(row[1] == row[2] == Z for row in single)
        first = sp.Matrix.vstack(*(row[0] for row in single))
        assert first*p == sp.zeros(first.rows, 1) and first.rank() == 3
    print(label, "n", n, "rows", *sel, "ceil(10^7 * error)", sp.ceiling(10**7*error))
    return error


if __name__ == "__main__":
    assert E0.det() == 3 and (p0.T*(E0.T*eta*E0).inv()*p0)[0] == 1
    assert all(r.T*eta*r == eta and r**2 == I and r != I for r in D)
    old_versus_old(64)
    F = I+I[:, 0]*I[:, 1].T
    p = F.T*(I[:, 0]+I[:, 1])/8
    g = F.T*eta*F
    assert g[1, 1] == 0 and (p.T*g.inv()*p)[0] == 0
    for E, v, name in ((E0, p0/8, "timelike"), (F, p, "null")):
        coarse, fine = (test(E, v, n, name) for n in (64, 256))
        assert 3*fine <= coarse
    print("single-level kernel dimension 1, two-level kernel dimension 0")
