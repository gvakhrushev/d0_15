"""Independent D13-D17 identities. Exact arithmetic, no imported research scripts."""
from itertools import permutations, product

from sympy import Matrix, Rational as rat, diag, eye, floor, trace, zeros

I, eta = eye(4), diag(1, -1, -1, -1)
r = [I[:, i] for i in range(4)]
E = lambda i, j: r[i] * r[j].T
axes = range(4)
words = [(i, l, s, t) for i, l in permutations(axes, 2)
         for s, t in product((-1, 1), repeat=2)]
sym0 = ([E(i, i) - E(3, 3) for i in range(3)]
        + [E(i, j) + E(j, i) for i in axes for j in range(i)])
dot = lambda a, b: trace(a.T * b)
comm = lambda a, b: a * b - b * a
round_to = lambda u, T: floor(u * T + rat(1, 2)) / T
cayley = lambda K: (I - K / 2).inv() * (I + K / 2)


def check_tariff(j, parity):
    # Include both orders and four signs of every square at the centre.
    n, h = 4**j, rat(1, 4**j)
    M, T = n**6, n**12 * 2**j
    b = round_to(h / j, M)
    R = cayley(parity * b * (E(0, 2) + E(2, 0)))
    moves = {1: R, -1: R.inv()}
    k = r[0] + r[1]
    f = rat(5, 4) + (0 if parity == 1 else h / 8)
    data = []
    for a in (0, 15):
        for i, l, s, t in words:
            A, pos, shift = I, zeros(4, 1), zeros(4, 1)
            for step, (d, sign) in enumerate(((i, s), (l, t), (i, -s), (l, -t))):
                rot = moves[(-1)**step] if a == 0 and d == 2 else I
                w = sign * r[d]
                f1 = f + h * dot(k, pos) / 8
                pos = pos + w
                f2 = f + h * dot(k, pos) / 8
                shift += h * A * (f1 * I + f2 * rot) * w / (2 * f)
                A = A * rot
            assert pos == zeros(4, 1)
            plane = int({i, l} == {0, 2}) - int({i, l} == {1, 2})
            weight = plane * (1 if a == 0 else -1) * int(s == t == 1)
            V = A * eta
            assert max(map(abs, V)) < 2 and max(map(abs, shift)) < 1
            data.append((a, i, l, s * t, weight, shift, V[i, l], V[l, i]))

    def price(a0, p, change):
        cost = rectangle = linear = 0
        for a, i, l, st, weight, shift, v, u in data:
            dv = shift[i] * change * int(a == a0 and l == p)
            du = shift[l] * change * int(a == a0 and i == p)
            term = st * (round_to(v + dv, T) - round_to(u + du, T))
            cost += term
            rectangle += weight * term
            linear += st * (dv - du)
        return cost / 32, rectangle / 32, linear / 32

    base, D0, _ = price(0, 0, 0)
    assert base == 0 and b / 5 < parity * D0 < b / 3
    limit = rat(9, 8 * 2**j)
    old_fails, new_fails = set(), set()
    for a, p, sign in product((0, 15), axes, (-1, 1)):
        v, rectangle, linear = price(a, p, rat(sign, M))
        assert abs(rectangle) > b / 5
        z = floor(-linear * M**2 / rectangle + rat(1, 2))
        assert abs(linear / rectangle) < j**2 * h**7
        assert abs(z) < M**2
        assert 2 * M**2 == (M**2 + z) + (M**2 - z)
        for answer, failed in [(v, old_fails), (v + z * rectangle / M**2, new_fails)]:
            if abs(answer - base) > h**8 * limit:
                failed.add((a, p, sign))
    assert old_fails == set(product((0, 15), (0, 1), (-1, 1)))
    assert not new_fails


def check_one_column():
    e = Matrix([[1, rat(1, 2), 0, 0], [1, rat(-1, 2), 0, 0],
                [0, 0, 0, 1], [0, 0, 1, 0]])
    D, g = e.inv(), e.T * eta * e
    assert g.inv()[1:, 1:].det() == 0 and e.det() > 0
    A = cayley((E(0, 2) + E(2, 0) + E(1, 3) - E(3, 1)) / 3)
    b = Matrix([2, -1, 3, 1]) / 41
    y = Matrix([1, -2, 1, 3]) / 7
    V, z = (A * eta + b * y.T) * D.T, D * y
    Q, h, M = D * A * e, rat(1, 4), 4**6
    assert e.T * eta * (V - b * z.T) == Q.inv().T
    i, j = 0, 2
    p = max(axes, key=lambda t: abs(D[j, t]))
    for sigma, k in product((-1, 1), (0, 1, 3)):
        readings = []
        for t in (rat(1, M), rat(-1, M)):
            et = e + t * E(p, k)
            bt = b + sigma * int(k == i) * h * t * r[p] / 2
            observed = (A * eta + bt * y.T) * et.inv().T * r[j]
            d = et.det() / e.det()
            readings.append(d * observed - (bt - b) * (d * z[j] - t * D[j, p] * z[k]))
        assert (readings[0] + readings[1]) / 2 == V[:, j]
        assert ((M + D[k, p]) * V[:, j] - M * readings[0]) / D[j, p] == V[:, k]
        if k == i:
            assert d * observed != readings[1]


def probes(g):
    t = trace(g)
    A = g - t * I / 4
    B = dot(A, A) * I + (1 + t**2) * A
    Q = [dot(g, B) * X - dot(g, X) * B for X in sym0]
    assert all(dot(g, q) == 0 for q in Q)
    assert Matrix.hstack(*[q.reshape(16, 1) for q in Q + [g.inv()]]).rank() == 10
    return Q


def ricci(L, x, shifted=True):
    P = zeros(4)
    for i, j in permutations(axes, 2):
        y, z = (x + r[i], x + r[j]) if shifted else (x, x)
        P[j, :] += (L(i, x) * L(j, y) - L(j, x) * L(i, z))[i, :]
    return P


def signed_shift(L, Z, x, J):
    # Differentiate the affine product in reading order.
    value = 0
    for i, l, s, t in words:
        pos, derivative, shift = x, zeros(4), zeros(4, 1)
        for d, sign in ((i, s), (l, t), (i, -s), (l, -t)):
            w = sign * r[d]
            U = sign * L(d, pos if sign == 1 else pos + w)
            change = comm(U, J)
            shift += (derivative + change / 2) * w
            derivative += change
            pos = pos + w
        value += s * t * (shift[i] * Z[l] - shift[l] * Z[i])
    return value / 32


def check_covector():
    x = zeros(4, 1)
    e = Matrix([[1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 0, 2]])
    g, rho = e.T * eta * e, e.det()
    v = Matrix([1, 3, -2, 1]) / 5
    L = lambda i, _: r[i] * v.T - g.inv() * v * r[i].T * g
    P = ricci(L, x)
    assert P == 2 * (v * v.T - dot(v, g.inv() * v) * g)
    Z = 4 * rho * g.inv() * v
    for q in probes(g):
        assert signed_shift(L, Z, x, -q * g / 2) + rho * dot(P, q) == 0

    # DOUBLE. At each residue P vanishes and only the shift is left.
    b, a = rat(4, 5), rat(2, 7)
    g = E(0, 1) + E(1, 0) - b**2 * (E(2, 2) + E(3, 3))
    w = lambda t: a * (1, 1, -1, -1)[int(t) % 4]
    L = lambda i, x: (-2 * int(i == 0) * (w(x[0] + 1) - w(x[0]))
                      * diag(1, -1, 0, 0))
    Q = probes(g)
    for t in axes:
        x = t * r[0]
        Z = -2 * b**2 * (w(t + 1) - w(t - 1)) * r[1]
        assert ricci(L, x) == zeros(4)
        values = [signed_shift(L, Z, x, -q * g / 2) for q in Q]
        assert any(values)
        assert values == [-2 * b**2 * a**2 * q[0, 0] for q in Q]

    # A periodic gradient distinguishes the displaced product from the pointwise one.
    W = lambda x: (E(0, 2) + E(2, 0), E(1, 2) - E(2, 1), zeros(4))[int(x[0] - x[1]) % 3]
    L = lambda i, x: W(x + r[i]) - W(x)
    shifted, naive = [sum((ricci(L, t * r[0], flag) for t in range(3)), zeros(4))
                      for flag in (True, False)]
    assert shifted == zeros(4)
    assert any(dot(naive, q) != 0 for q in probes(eta))


def check_thresholds():
    # One jump, a small jump and a near-identity edge at each scale.
    for j in (20, 48, 80):
        h = rat(1, 4**j)
        D = [rat(1, 2**k) for k in range((j + 3) // 4, j // 2 + 1)]
        for s in (rat(2), rat(1, 8), D[0], D[-1], h):
            lhs = sum(d*d for d in D if s > d)
            assert lhs <= rat(4, 3) * min(1, s)**2
            for u in (h, s / 2, s):
                cost = [u * (int(bool(u <= d)) - int(bool(s <= d))) for d in D]
                assert sum(c*c for c in cost) <= lhs
        # A fixed jump on volume h^2 may carry energy O(1).
        assert h**2 * (rat(1, 8) / h)**2 == rat(1, 64)
        assert max(D) < rat(1, 8)
        # The true logarithmic secant remains regular at t = 2/M.
        step = h**6
        t = 2 * step
        F = lambda x: 5 + x + h * t / x
        Dp, Dm = [(F(t + s) - F(t)) / s for s in (step, -step)]
        assert ((t + step) * Dp + (t - step) * Dm) / 2 == t - h


if __name__ == "__main__":
    for j in (5, 8, 12):
        for parity in (-1, 1):
            check_tariff(j, parity)
    print("D14: both parities, j=5,8,12. Of 16 y sides: 8 rejected before, 0 after.")
    check_one_column()
    print("D15-D16: both orientations, half-step and null hyperplane verified.")
    check_thresholds()
    print("D9: dyadic bound, jump and small-unit logarithmic secant verified.")
    check_covector()
    print("D17: nine polynomial probes verified on sheared and null metrics.")
    print("DOUBLE: all four phases give -2 rho a^2 q00. Unshifted control rejected.")
