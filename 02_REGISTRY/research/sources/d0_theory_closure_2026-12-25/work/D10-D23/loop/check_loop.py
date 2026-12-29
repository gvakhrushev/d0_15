"""Д15–16. Точные полурёбра, чтение одного места и слепой квадрат."""

from functools import lru_cache
from itertools import combinations, permutations, product
from math import isqrt

from sympy import Matrix, Rational, diag, eye, zeros

n = 64
M = n**6
T = n**12 * isqrt(n)
h = Rational(1, n)
dt = Rational(1, M)
assert isqrt(n)**2 == n and T % M == 0
eta = diag(1, -1, -1, -1)
I = eye(4)
axis = range(4)
signs = (-1, 1)
planes = tuple(combinations(axis, 2))


def gen(i, j):
    """K eta skew, i < j."""
    a = I[:, i] * I[:, j].T
    return (a - a.T) * eta


def norm(A):
    return max(map(abs, A))


def squared(A):
    return sum(x*x for x in A)


def rounded(A):
    assert norm(A) < 8
    return A.applyfunc(lambda x: Rational((T*x+Rational(1, 2)) // 1, T))


@lru_cache(None)
def cayley(k, sign):
    a = Matrix(4, 4, k)
    assert a.T*eta + eta*a == zeros(4)
    r = (I-sign*a/2).inv() * (I+sign*a/2)
    assert r.T*eta*r == eta and r.det() == 1
    return r


def loop(E, K, L, y, i, j, sigma, tau):
    """0 start, 1 along i, 2 along j, 3 far. K follows positive axes."""
    def edge(a, b, u, sign, num):
        B = L[b]/L[a] * cayley(tuple(K[num]), sign)
        s = sign*h*(E[a][:, u] + B*E[b][:, u])/2
        return B.row_join(s).col_join(eye(5)[4, :])

    w = edge(0, 1, i, sigma, 0) * edge(1, 3, j, tau, 1)
    other = edge(0, 2, j, tau, 2) * edge(2, 3, i, sigma, 3)
    H = w * other.inv()
    D = E[0].inv()
    V = (H * eta.col_join(y.T) * D.T)[:4, :]
    Q = D*H[:4, :4]*E[0]
    return V, H[:4, :4], H[:4, 4], Q


def one_place(data, i, j, sigma, tau):
    E, K, L, y = data
    e = E[0]
    D = e.inv()
    z = D*y

    def read(a, v):
        return loop([a]+E[1:], K, L, v, i, j, sigma, tau)

    V, A, b, Q = read(e, y)
    p = max(axis, key=lambda k: abs(D[j, k]))
    col = {}
    columns = [i]+[k for k in axis if k not in (i, j)]
    for k, sign in [(i, -1)] + [(k, 1) for k in columns]:
        a = e + sign*dt*I[:, p]*I[:, k].T
        assert a.det() > 0
        Vt, At, bt, _ = read(a, y)
        assert At == A and bt == b + int(k == i)*sigma*h*sign*dt*I[:, p]/2
        col[k, sign] = Vt[:, j]
    yc = [read(e, y+t*dt*I[:, p])[0][:, j] for t in signs]

    def recover(measure, use_shift):
        c = {}
        for (k, sign), v in col.items():
            t = sign*dt
            d = 1+t*D[k, p]
            assert 0 < d < 2
            c[k, sign] = d*measure(v)
            if use_shift and k == i:
                c[k, sign] -= sigma*h*t*I[:, p]*(d*z[j]-t*D[j, p]*z[k])/2
        out = zeros(4)
        out[:, j] = (c[i, -1]+c[i, 1])/2
        for k in columns:
            out[:, k] = ((M+D[k, p])*out[:, j]-M*c[k, 1])/D[j, p]
        shift = M*(measure(yc[1])-measure(yc[0]))/(2*D[j, p])
        pure = out-shift*z.T
        return out, pure*e.T*eta, shift, e.T*eta*pure

    exact = (V, A, b, Q.inv().T)
    assert recover(lambda x: x, True) == exact
    assert norm(recover(lambda x: x, False)[0]-V) > h**2
    approx = recover(rounded, True)
    assert all(norm(a-b) < 32*M*Rational(1, T) for a, b in zip(approx, exact))
    for k in columns[1:]:
        v = V[:, j]
        for value in (rounded, lambda a: a):
            t = value(col[k, 1])
            out = (M+D[k, p])*(value(v)-t)/D[j, p]
            assert norm(out-V[:, k]) <= 4*M*Rational(1, T)
            if value is not rounded:
                assert out == V[:, k]
    return any(a != b for a, b in zip(approx, exact))


def regular():
    E = [I + Matrix(4, 4, lambda i, j: Rational(((a+2)*(i+1)+j) % 7-3, 64))
         for a in axis]
    K = [sum((Rational((a+b) % 7-3, 64)*gen(*pair)
              for b, pair in enumerate(planes)), zeros(4)) for a in axis]
    L = [1+Rational(a-1, 32) for a in axis]
    y = Matrix([3, -4, 5, -6])/8
    for a in axis:
        assert E[a].det() > 0 and L[a] > 0
        assert all((M*x).is_integer for x in (*E[a], *K[a], L[a], *y))
    count = sum(one_place((E, K, L, y), i, j, s, t)
                for (i, j), s, t in product(permutations(axis, 2), signs, signs))
    assert count == 48
    print("48 oriented squares: 4 e + 2 y readings, exact V A b Q^(-t)")
    print("48 nonzero rounding errors below 32M/T, 48 errors > h^2 without half-edge")


def support():
    """Lose every entry with a zero weight. Only the specified square."""
    def compare(E, K, L, y):
        D = E[0].inv()
        base = loop(E, K, L, y, 0, 1, 1, 1)
        alt = loop(E, [K[0]+2*gen(2, 3)]+K[1:], L, y, 0, 1, 1, 1)
        assert base[3] != alt[3]
        for i, j, p in product((0, 1), (0, 1), axis):
            if i != j and D[i, p]:
                assert base[0][p, j] == alt[0][p, j]
        return 1

    E = [I]*4
    K = [zeros(4)]*4
    L = [Rational(1)]*4
    y = zeros(4, 1)
    num = compare(E, K, L, y)
    for a, sign in product(axis, signs):
        for i, j in product(axis, repeat=2):
            e = E.copy()
            e[a] = I + sign*dt*I[:, i]*I[:, j].T
            num += compare(e, K, L, y)
        for i, j in planes:
            k = K.copy()
            k[a] = sign*dt*gen(i, j)
            num += compare(E, k, L, y)
        l = L.copy()
        l[a] += sign*dt
        num += compare(E, K, l, y)
        num += compare(E, K, L, y+sign*dt*I[:, a])
    assert num == 193
    print("one square, support only: 193 identical lists, different Q")


def third():
    """Complete three columns, even when the known span is a null hyperplane."""
    r = cayley(tuple((2*gen(0, 1)+gen(1, 3)-gen(2, 3))/8), 1)
    cases = [0, 0]
    for e in (I, I + I[:, 0]*I[:, 1].T, I + I[:, 2]*I[:, 0].T):
        B = (e.T*eta*e).inv()
        F = (e.inv()*r*e).inv().T
        assert F.T*B*F == B and F.det() == 1
        for m in axis:
            keep = [j for j in axis if j != m]
            P = F[:, keep]
            # Use only columns of P. The linear equations give a line.
            C = P.T*B
            v = C.T*(C*C.T).inv()*B[keep, m]
            u, = C.nullspace()

            def oriented(col):
                return P[:, :m].row_join(col).row_join(P[:, m:]).det()

            if oriented(u):
                w = v+u*((1-oriented(v))/oriented(u))
                cases[0] += 1
            else:
                assert oriented(v) == 1 and (u.T*B*u)[0] == 0
                w = v+u*((B[m, m]-(v.T*B*v)[0])/(2*(u.T*B*v)[0]))
                cases[1] += 1
            assert w == F[:, m]
    assert all(cases)
    print("three columns: %d nondegenerate and %d null hyperplanes" % tuple(cases))


def blind():
    """Independent computation in the coordinates of the retained increments."""
    codes = ((1, -4, -2, 3), (1, 3, 4, 2), (1, 4, -2, -3), (1, -4, 2, -3))
    swap = I[:, [0, 1, 3, 2]]
    # Any common nonzero factor in the spatial block commutes with all R.
    e = diag(1, -2, -2, -2)*swap
    R = [Matrix.vstack(*[(1 if q > 0 else -1)*I[abs(q)-1, :] for q in row])
         for row in codes]
    edge = [e.inv()*r*e for r in R]
    for a, r in zip(edge, R):
        assert a.T*a == I and a**4 == a
        assert cayley(tuple(2*(r-r.T)), 1) == r
    W = 2*sum(squared(a**s) for a, s in product(edge, signs))
    assert W == 64
    count = 0
    for (i, j), s, t in product(combinations(axis, 2), signs, signs):
        Q = edge[i]**s*edge[j]**t*edge[i]**(-s)*edge[j]**(-t)
        assert Q.is_diagonal() and squared(Q-I) == 8
        a = e*Q*e.inv()
        V = a*eta*e.inv().T
        assert e.T*eta*V-I == Q.inv().T-I
        count += 1
    print(f"BLIND: W={W}, each edge equals fourth power, {count} squared deviations = 8")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("checks require assertions")
    regular()
    support()
    third()
    blind()
