"""Д8. Свёртка (10) ANGULAR_RESPONSE_RU.md без y, мерок и подбора амплитуд.

Первые проверки работают над рациональными числами, включая все угловые слова.
Последний контроль численный, на отрицательной волне §2 NEGATIVE с общей
гладкой весовой функцией от u. Отделение медленной части здесь по трём
соседям допустимо из-за известного периода именно этой волны.
"""

from fractions import Fraction as Q
from itertools import permutations, product
import numpy as np

axes = range(4)
eye = np.eye(4)
eta = np.diag([1.0, -1.0, -1.0, -1.0])
n = eye[0] + eye[1]
v = eye[0] - eye[1]


def tr(x):
    return np.swapaxes(x, -1, -2)


def wedge(a, b):
    t = np.asarray(a)[..., :, None] * np.asarray(b)[..., None, :]
    return t - tr(t)


def comm(a, b):
    return a @ b - b @ a


def scale(a, b):
    return np.asarray(a)[..., None, None] * b


def T(x, i, step=1):
    if x.ndim >= 6:
        return np.roll(x, -step, i)
    return np.roll(x, -step, 0) if i <= 1 else x


def at(x, pos):
    if x.ndim >= 6:
        return np.roll(x, tuple(-p for p in pos), tuple(axes))
    return np.roll(x, -sum(pos[:2]), 0)


def sides(i, j, p, q):
    b = [0] * 4
    for k, s in ((i, p), (j, q), (i, -p), (j, -q)):
        old = b[:]
        b[k] += s
        yield k, s, old if s == 1 else b[:], np.array(old) + np.array(b)


def word(A, i, j, p, q):
    linear, quad, zero = [np.zeros_like(A[i]) for _ in range(3)]
    aff = zero[..., 0]
    for k, s, b, twice in sides(i, j, p, q):
        V = at(A[k], b) * s
        quad += linear @ V
        if s < 0:
            quad += V @ V
        linear += V
        aff -= V @ twice
    return linear, quad, aff  # twice T_w


def wordpolar(F, V, i, j, p, q):
    f, v, c, d = [np.zeros_like(F[i]) for _ in range(4)]
    for k, s, b, _ in sides(i, j, p, q):
        A = at(F[k], b) * s
        B = at(V[k], b) * s
        c += f @ A
        d += v @ A + f @ B
        if s < 0:
            c += A @ A
            d += B @ A + A @ B
        f += A
        v += B
    return c, d


def angular32(F, V, W, dW, h, drop=False):
    a, b = 0, 0
    for i, j in permutations(axes, 2):

        def dif(x):
            y = x + T(x, j)
            return T(y, i) - T(y, i, -1)

        x = V[j] @ dif(W) + F[j] @ dif(dW)
        a -= 2 * (x[..., i, j] - x[..., j, i]).sum()
        for p, q in product((-1, 1), repeat=2):
            if drop and (i, j, p, q) == (0, 1, 1, -1):
                continue
            c, d = wordpolar(F, V, i, j, p, q)
            x = d @ W + c @ dW
            b += p * q * (x[..., i, j] - x[..., j, i]).sum()
    return a / h + b if not isinstance(h, Q) else Q(a * h.denominator, h.numerator) + b


def direct32(F, W, h):
    a, b = 0, 0
    for i, j in permutations(axes, 2):
        for p, q in product((-1, 1), repeat=2):
            z, c, _ = word(F, i, j, p, q)
            x = z @ W
            a += p * q * (x[..., i, j] - x[..., j, i]).sum()
            x = c @ W
            b += p * q * (x[..., i, j] - x[..., j, i]).sum()
    return a / h + b if not isinstance(h, Q) else Q(a * h.denominator, h.numerator) + b


def qmap(A):
    return np.stack([sum(A[i][..., i, j] - A[j][..., i, i] for i in axes) for j in axes], -1)


def rmap(A, inv):
    u = (inv @ qmap(A)[..., None])[..., 0]
    if A.dtype == object:
        r = np.stack([wedge(eye.astype(int)[i], u) for i in axes])
        assert not np.any(r % 3)
        return r // 3
    return np.stack([wedge(eye[i], u) / 3 for i in axes])


def aff16(A):
    tt = np.zeros_like(A[0])
    ans = tt[..., 0]
    for i, j in permutations(axes, 2):
        for p, q in product((-1, 1), repeat=2):
            _, _, a = word(A, i, j, p, q)
            ans[..., j] += p * q * a[..., i]
            ans[..., i] -= p * q * a[..., j]
    return ans


def affineK16(A, omit=False):
    ans = np.zeros_like(A[0])[..., 0]
    for i, j in permutations(axes, 2):
        x = A[j] + T(A[j], j, -1)
        c = 4 * (T(x, i) + T(x, i, -1))
        y = A[j] - T(A[j], j, -1)
        L = -2 * (T(y, i) - T(y, i, -1))
        if omit:
            L = 0 * L
        ans[..., i] += c[..., j, i] - L[..., j, j]
        ans[..., j] += L[..., i, j] - c[..., i, i]
    return ans


def exact():
    rand = np.random.default_rng(50673)
    for shape in [(3, 1, 2, 3), (1, 4, 3, 2), (2, 2, 2, 2)]:
        unit4 = np.eye(4, dtype=object)
        w = np.triu(rand.integers(-2, 3, (4, 4)), 1).astype(object)
        e = unit4 + w
        m = unit4 - w + w @ w - w @ w @ w
        g = e.T @ eta.astype(int) @ e
        inv = m @ eta.astype(int) @ m.T
        assert np.array_equal(g @ inv, unit4)

        def gen(*sz):
            return rand.integers(-5, 6, sz + shape + (4, 4)).astype(object)

        X, J, F, W = gen(4), 3 * gen(), gen(4), gen()
        X = X - tr(X)
        W = W + tr(W)
        dW = -J @ W - W @ tr(J)
        D = tr(J) @ g + g @ J
        D0 = W[(0, 0, 0, 0)]
        assert np.array_equal(aff16(X @ D0), affineK16(X @ D0))
        if 3 in shape:
            assert not np.array_equal(aff16(X @ D0), affineK16(X @ D0, True))
        h = Q(1, 11)
        grad = np.stack([(T(J, i) - J) * h.denominator for i in axes])
        B = grad + comm(F, J) - comm(X @ g, J)
        Z = J @ X + X @ tr(J) - rmap(B, inv)
        assert np.array_equal(Z, -tr(Z))
        assert not np.any(qmap(B - rmap(B, inv) @ g))
        V = X @ D + B - rmap(B, inv) @ g
        assert np.array_equal(V, grad + comm(F, J) + Z @ g)
        val = angular32(F, V, W, dW, h)

        def test(t):
            return direct32(F + t * V, W + t * dW, h)

        raw = Q(8 * (test(1) - test(-1)) - (test(2) - test(-2)), 12)
        assert type(raw) is Q and isinstance(val, (int, Q)) and val == raw, (val, raw)
        assert angular32(F, V, W, dW, h, True) != raw
        print("exact all words and right inverse", shape, "32A =", raw)


def angle_wave(N, c, extent=None):
    h = 1 / N
    if extent is None:
        extent = N // 4
    m = np.arange(-extent, extent + 1)
    u = h * m
    phase = m % 3
    ga = np.sqrt(27 / 128.0) * c
    R = 1 / np.cos(ga * u)
    alpha = ga * np.tan(ga * u)
    C = np.array([1, -0.5, -0.5])[phase]
    S = np.array([0.0, 1.0, -1.0])[phase]
    H = np.outer(n, n) / 2
    V = np.outer(v, v) / 2
    T = eye - H - V
    b = 1 + h * c * C / 4
    ev = b + h * h * (47 * c * c * C / 16 + 3 * alpha * c * S)
    et = 1 - 3 * h * c * C / 2 + h * h * (-129 * c * c * C / 32 - 4 * alpha * c * S)
    e = scale(R * R * b, H) + scale(ev, V) + scale(R * et, T)
    k = h / R * (alpha + 3 * c * S / 16 + h * (93 * c * c * S / 128 + 5 * alpha * c * C / 8))
    R_i = np.stack([np.broadcast_to(eye, e.shape).copy() for _ in axes])
    for i in (2, 3):
        K = scale(k, wedge(eye[i], v) @ eta)
        R_i[i] += K + (K @ K) / 2
    e_inv = np.linalg.inv(e)
    forward = np.stack([e_inv @ R_i[i] @ np.roll(e, -(i <= 1), axis=0) for i in axes])
    return u, R, e, forward


def polarization(e, N, h, J, mass=None):
    # Only e and N enter, no scale function or initial value.
    rho = np.linalg.det(e)
    f = np.sqrt(rho)
    g = tr(e) @ eta @ e
    inv = np.linalg.inv(g)
    W = scale(rho, inv)
    H = scale(1 / f, g)
    F = (scale(np.linalg.det(N) ** (-0.25), N) - eye) / h
    X = (F @ inv - inv @ tr(F)) / 2

    # Effective separation on this sample only: one period along u.
    def mean(x):
        if mass is not None:
            return scale(mass, x).sum(axis=0)
        return (x + T(x, 0) + T(x, 0, -1)) / 3

    L = scale(f / 2, inv) @ (H - mean(H))
    Xc = np.stack([x - mean(x) for x in X])
    Jp = J - comm(L, J)
    D = tr(J) @ g + g @ J
    dW = -Jp @ W - W @ tr(Jp)
    grad = np.stack([(T(Jp, i) - Jp) / h for i in axes])
    B = grad + comm(F, Jp) - comm(Xc @ g, J)
    V = Xc @ D + B - rmap(B, inv) @ g
    A = angular32(F, V, W, dW, h) / 32
    K = 0
    for i, j in permutations(axes, 2):
        a = Xc[i] + T(Xc[i], i, -1)
        b = Xc[j] + T(Xc[j], j, -1)
        K += np.sum(rho * (a @ D @ b - b @ D @ a)[..., i, j]) / 4
    # Two equal rods.
    return h * K, -4 * h * A


def wave():
    c = 1 / 8
    J0 = np.diag([1.0, -1.0, 0, 0])
    prev = None
    for k in [8, 10, 12, 14]:
        N = 2**k
        u, R, e, B = angle_wave(N, c)
        chi = np.maximum(0, 1 - (u / 0.18) ** 2) ** 3
        obs = polarization(e, B, 1 / N, scale(chi, J0))
        unit = -c * c / 32 * (n @ J0 @ v) * np.sum(chi * R * R) / N
        target = np.array([3.0, 24.0])
        got = np.asarray(obs) / unit
        err = np.max(abs(got - target))
        print(
            "negative branch n",
            N,
            "parts",
            f"{got[0]:.5f}",
            f"{got[1]:.5f}",
            "total",
            f"{got.sum():.5f}",
            "target 27",
        )
        if prev is not None:
            assert err < prev / 2
        prev = err
    assert err < 1.0e-3


def true_cell(N, r, c=1 / 8):
    """Настоящая четырёхмерная ячейка (9), вес через вложенные кубы."""
    J0 = np.diag([1.0, -1.0, 0, 0])
    M = N // (1 << r)
    k = M // (1 << r)
    assert M >= 2 * k and k > 0 and M == (k << r)
    u, R, e, B = angle_wave(N, c, M + 8)
    s = np.rint(N * u)
    # m_i in [-M/2,M/2), histogram for m_0+m_1.
    mass = np.maximum(0, M - np.abs(s + 1)) / M**2
    assert np.isclose(mass.sum(), 1.0)
    # Each layer has coordinates in [-M/2+t,M/2-t], inclusive.
    chi = 0.0
    for t in range(1, k + 1):
        L = M + 1 - 2 * t
        chi += np.maximum(0, L - np.abs(s)) * (L / M) ** 2 / (M * k)
    target = np.array([3.0, 24.0])
    obs = polarization(e, B, 1 / N, scale(chi, J0), mass)
    unit = -c * c / 32 * (n @ J0 @ v) * np.sum(chi * R * R) / N
    got = np.asarray(obs) / unit
    print(
        "cell r",
        r,
        "n",
        N,
        "vertices per axis",
        M,
        "parts",
        f"{got[0]:.5f}",
        f"{got[1]:.5f}",
        "total",
        f"{got.sum():.5f}",
    )
    return np.max(abs(got - target))


def two_phases():
    """D18, both sheets. Start from original Cayley letters, take the skew reading."""
    import sympy as s

    t, k, h = s.symbols("t k h", real=True)
    u = s.eye(4)
    sig = s.diag(1, -1, -1, -1)
    frame = s.Matrix(
        [[1, s.Rational(1, 2), 0, 0], [1, -s.Rational(1, 2), 0, 0], [0, 0, -1, 0], [0, 0, 0, 1]]
    )
    g = frame.T * sig * frame

    def E(i, j):
        return u[:, i] * u[j, :] - u[:, j] * u[i, :]

    U, V, J = E(0, 2) * g, E(0, 3) * g, E(2, 3) * g
    a = 1 + t * t
    G = g - (a - 1) * s.diag(0, 0, 1, 1)
    inv = G.inv()
    both = {}
    for sign in (1, -1):
        P = u + sign * t * J
        letters = [2 * sign * t * J, s.zeros(4), -sign * k * h * V, sign * k * h * U]
        assert (P.T * g * P - G).applyfunc(s.cancel).is_zero_matrix
        X = []
        for i, A in enumerate(letters):
            target = [u - sign * t * J, P + sign * h * k * J, P, P][i]
            R = (u - A / 2).inv() * (u + A / 2)
            N = (P.inv() * R * target).applyfunc(s.cancel)
            X.append(((N * inv - inv * N.T) / (2 * h)).applyfunc(s.cancel))
        both[sign] = X
    x = [((i - j) / 2).applyfunc(s.cancel) for i, j in zip(both[1], both[-1])]
    expected = [s.zeros(4), E(2, 3) * k / a**2, -E(0, 3) * k / a, E(0, 2) * k / a]
    assert all((a1 - a2).applyfunc(s.cancel).is_zero_matrix for a1, a2 in zip(x, expected))
    # In (3) of PRESSURE the averages along directions 1,2,3 preserve the sign.
    # The two copies remove the prefactor 1/2.
    for i in axes:
        for j in range(i, 4):
            D = u[:, i] * u[j, :]
            if i != j:
                D += D.T
            val = sum((x[q] * D * x[r] - x[r] * D * x[q])[q, r] for q, r in permutations(axes, 2))
            assert s.cancel(val + 2 * k * k * D[0, 0] / a**2) == 0
    z = s.symbols("z", real=True)
    radial = s.sqrt(1 + k * k * z * z)
    assert (
        s.simplify(-2 * s.diff(radial, z, 2) / radial + 2 * k * k / (1 + k * k * z * z) ** 2) == 0
    )
    print("D18: both Cayley phases, all 10 directions, exactly -2*k^2/(1+t^2)^2.")


if __name__ == "__main__":
    exact()
    two_phases()
    wave()
