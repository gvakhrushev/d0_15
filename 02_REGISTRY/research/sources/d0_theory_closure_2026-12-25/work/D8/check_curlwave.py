"""Косинус 1/3. Раскрытие исходных 48 слов до второго порядка."""

from check_negative_second import (
    J,
    E,
    id,
    Z,
    wedge,
    axes,
    ints,
    Q,
    np,
    combinations,
    permutations,
    product,
    lru_cache,
)

n = np.array([1, 1, 1, 1], dtype=object)
v = np.array([3, -1, -1, -1], dtype=object)
G = np.array(
    [[4, -2, -2, -2], [-2, -26, 1, 1], [-2, 1, -26, 1], [-2, 1, 1, -26]], dtype=object
) / Q(12)
H = np.array([[24, -2, -2, -2], [-2, -4, 0, 0], [-2, 0, -4, 0], [-2, 0, 0, -4]], dtype=object) / Q(
    9
)
assert np.array_equal(G @ H, E)
L = wedge(v, E[0]) @ G * Q(-1, 18)
Y = H @ n
N = [wedge(E[i], Y) @ G for i in axes]
scale = 2**5 * 3**10


@lru_cache(None)
def phase(m):
    # sin(mk)/a
    if m < 0:
        c, s = phase(-m)
        return c, -s
    if m == 0:
        return Q(1), Q(0)
    c, s = phase(m - 1)
    return c / 3 - 8 * s / 9, c + s / 3


def expo(A, B):
    return J(E, ints(scale * A), ints(scale * scale * (A @ A / Q(2) + B)))


def basis(m, A, b, correct=True):
    gamma2 = b * b * Q(1, 81)
    zero = np.zeros_like(E)

    @lru_cache(None)
    def frame(j):
        C, S = phase(m + j)
        e = J(E, ints(scale * j * A * E), ints(scale * scale * j * j * (A * A + gamma2 / 2) * E))
        psi = b * C / Q(36)
        assert (scale * psi).denominator == 1 and (scale * scale * psi * psi / 2).denominator == 1
        o = J(1, int(scale * psi), int(scale * scale * psi * psi / 2))
        y = (Y * Q(8, 9) * b * S)[:, None]
        z = J(np.zeros((4, 1), dtype=object), ints(scale * y), ints(-2 * scale * scale * j * A * y))
        if correct:
            B, P, W = coeff(m + j, A, b)
            e = e + J(zero, zero, ints(scale * scale * B))
            z = z + J((zero[:, 0])[:, None], None, ints(scale * scale * W[:, None]))
        return e, e.times(o), z, e.det()

    @lru_cache(None)
    def rot(j, i, sign):
        if sign < 0:
            return rot(j - 1, i, 1).inv()
        extra = coeff(m + j, A, b)[1][i] if correct else zero
        return (
            expo(-b * phase(m + j)[0] * L, zero)
            @ expo(A * N[i], j * (A * A + gamma2) * N[i] + extra)
            @ expo(b * phase(m + j + 1)[0] * L, zero)
        )

    return frame, rot


def run(frame, rot, n=n, G=G, H=H):
    ev, ph, y, K = Z(), J(Q(0)), J(np.zeros((4, 1), dtype=object)), [Z() for i in axes]
    for i, j in permutations(axes, 2):
        D = wedge(E[i], E[j])
        L = J(D)
        for a, b in product((-1, 1), repeat=2):
            edges = ((i, a), (j, b), (i, -a), (j, -b))
            delta = (
                [np.zeros((4, 1), dtype=object)]
                + [(s * E[r])[:, None] for r, s in edges]
                + [np.zeros((4, 1), dtype=object)]
            )
            ds = [delta[r] + delta[r + 1] for r in range(5)]
            layers = [0]
            for r, s in edges:
                layers.append(layers[-1] + n[r] * s)
            for base in set(-q for q in layers):
                e, theta, z, mass = frame(base)
                mass = mass * (a * b)
                ei = e.inv()
                ti = theta.inv()
                q = L @ z
                pref = [id]
                for r, (axis, sgn) in enumerate(edges):
                    pref.append(pref[-1] @ rot(base + layers[r], axis, sgn))
                W = (ei @ (pref[-1] - id) @ H) @ ei.t
                vs = J(np.zeros((4, 1), dtype=object))
                suffix = [None] * 5
                for r in range(4, -1, -1):
                    th = frame(base + layers[r])[1]
                    u = th @ ds[r]
                    vs = vs + pref[r] @ u
                    if base + layers[r] == 0:
                        B = ti @ pref[r] @ th
                        P = (B.t @ q) @ ds[r].T
                        ev = ev + P.times(mass)
                        ph = ph + P.tr() * mass
                    if r == 4:
                        suffix[r] = u
                    else:
                        suffix[r] = u + rot(base + layers[r], *edges[r]) @ suffix[r + 1]
                vv = ti @ vs
                if base == 0:
                    y = y - (L @ vv).times(mass)
                    A = (L.t @ W).tr() * 2 + (q.t @ vv).tr()
                    ev = ev + (id.times(A) - ((L @ W.t) + (L.t @ W)) * 2 - q @ vv.t).times(mass)
                    ph = ph - (q.t @ vv).tr() * mass
                tail = id
                angular = J(H) @ ei.t @ L.t @ ei
                for r in range(3, -1, -1):
                    axis, sgn = edges[r]
                    R = rot(base + layers[r], axis, sgn)
                    if sgn == 1 and base + layers[r] == 0:
                        K[axis] = K[axis] + (
                            (R @ tail @ angular @ pref[r]) * 2
                            + R @ suffix[r + 1] @ q.t @ ti @ pref[r]
                        ).times(mass)
                    if sgn == -1 and base + layers[r + 1] == 0:
                        K[axis] = K[axis] - (
                            (tail @ angular @ pref[r + 1]) * 2
                            + suffix[r + 1] @ q.t @ ti @ pref[r + 1]
                        ).times(mass)
                    tail = R @ tail
    out = []
    for i in axes:
        for a, b in combinations(axes, 2):
            out.append((K[i] @ (wedge(E[a], E[b]) @ G)).tr().val)
    return ev.val, ph.val, y.val, np.array(out).T


def coeff(m, A, b):
    C, S = phase(m)
    D, T = phase(2 * m)
    w = E[0]
    q = n - w
    B = b * b * ((-Q(5, 864) * D + Q(7, 162) * T) * E + Q(155, 1728) * D * np.outer(Y / Q(2), w))
    W = (A * b * Q(37, 3) * C + b * b * Q(7, 108) * D) * Y
    h0 = -(A * A + b * b / Q(81)) / Q(3) + A * b * (Q(5, 54) * C - Q(5, 81) * S)
    d = b * b * Q(7, 648) * D
    K = [(h0 + 7 * d) * wedge(w, q)]
    for i in [1, 2, 3]:
        K.append(
            (3 * h0 - 3 * d) * wedge(w, E[i]) + 8 * d * wedge(w, q) + (h0 - d) * wedge(E[i], q)
        )
    return B, [X @ G for X in K], W


def pair(q):
    m, A, b = q
    ee = []
    for h in (b, -b):
        e, p, y, k = run(*basis(m, A, h))
        assert all(not np.any(x[:2]) for x in (p, y, k))
        assert p[2] == 0 and not np.any(k[2]), (q, p[2], k[2] / Q(scale * scale))
        ee.append(e)
    assert not np.any(ee[0] + ee[1]), (q, (ee[0] + ee[1])[2] / Q(scale * scale))
    return q


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    x, y = phase(2)
    a, b = phase(4)
    assert (x - 1) * b != (a - 1) * y and phase(1)[1] != 0
    with ProcessPoolExecutor(3) as pool:
        print(
            list(pool.map(pair, [(m, 0, 1) for m in (0, 1, 2)] + [(0, 1, 0), (0, 1, 1), (1, 1, 1)]))
        )
    print("OK. Two independent sectors and common 16 frame rows, all 48 words, order two.")
