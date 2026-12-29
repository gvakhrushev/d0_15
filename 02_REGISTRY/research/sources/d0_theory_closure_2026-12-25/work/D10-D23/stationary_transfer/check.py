"""Д19. Независимые конечные проверки. Стандартный Python и SymPy."""
from itertools import permutations, product

import sympy as s


I4 = s.eye(4)
eta = s.diag(-1, -1, -1, 1)
flat = s.diag(1, 1, 1, 0)
A = range(3)
I = range(4)


def zero(expr):
    if isinstance(expr, s.MatrixBase):
        for x in expr:
            zero(x)
        return
    assert s.cancel(s.expand(expr)) == 0, expr


def skew4(i, j):
    return I4[:, i] * I4[j, :] - I4[:, j] * I4[i, :]


def bracket(w, D):
    return s.expand(sum(
        (w[i] * D * w[j] - w[j] * D * w[i])[i, j]
        for i in range(len(w)) for j in range(len(w))
    ))


def mix(w, z, D, r, sine, tangent):
    val = s.S.Zero
    for i in I:
        h = w[i] * D
        for j in I:
            val += r[j] * (h[i, j] * z[j] - h[j, j] * z[i])
            val -= tangent[i] * sine[j] * (h[i, i] * z[j] - h[j, i] * z[i]) / 2
    return s.expand(val)


def frame_and_gauge():
    a, b, c, d, e, f = s.symbols("a b c d e f")
    S = s.Matrix([[a, b, c], [b, d, e], [c, e, f]])
    V = [s.Matrix([[0, r, -q], [-r, 0, p], [q, -p, 0]])
         for p, q, r in S.tolist()]
    D = s.Matrix(3, 3, lambda i, j: s.Symbol("d%d%d" % (min(i, j), max(i, j))))
    zero(bracket(V, D) + 2 * s.trace(D * S.cofactor_matrix()))
    # Проба 1, буст в плоскости 23. Отсутствующее ребро 2.
    lam = s.symbols("lam")
    T = S.subs({b: lam * c, d: lam ** 2 * f, e: lam * f})
    zero(T[:, 1] - lam * T[:, 2])
    zero(T[1, 1] - T[2, 2] - (lam ** 2 - 1) * f)
    zero(T.subs({f: 0}).cofactor_matrix() +
         c ** 2 * s.Matrix([0, 1, -lam]) * s.Matrix([[0, 1, -lam]]))

    # Длинные моды, произвольный поворот на первом ребре и произвольная B.
    u, v, p, q, z1, z2, L = s.symbols("u v p q z1 z2 L")
    w0 = u * skew4(0, 1) + v * skew4(0, 2) + s.Symbol("w") * skew4(1, 2)
    w = [w0,
         f * skew4(2, 3) + (q + z2 / 2) * skew4(1, 2),
         -f * skew4(1, 3) - (p + z1 / 2) * skew4(1, 2),
         q * skew4(2, 3) + p * skew4(1, 3) + f * skew4(1, 2)]
    z = [0, z1, z2, 0]
    Q = bracket(w, s.diag(D, -L)) + mix(
        w, z, s.diag(D, -L), [1] * 4, [0] * 4, [0] * 4)
    b = s.Matrix([0, p, q])
    y = s.Matrix(z[:3])
    target = 2 * f ** 2 * (L - D[1, 1] - D[2, 2]) + (
        2 * (b.T * D * b)[0] + (b.T * D * y)[0] + (y.T * D * y)[0] / 2)
    zero(Q - target)
    # При δK=L_A(K) поляризация в двух разных местах меняет g на D.
    x = skew4(0, 2) + 2 * skew4(1, 3) - skew4(2, 3)
    y = skew4(0, 1) + 5 * skew4(1, 2) + skew4(0, 3)
    B = s.Matrix(4, 4, lambda i, j: s.Symbol(f"A{i}{j}"))
    h = B.T * eta + eta * B - s.trace(B) * eta
    def law(U):
        return B * U + U * B.T - s.trace(B) * U
    zero(law(x) * eta * y + x * eta * law(y) - law(x * eta * y) - x * h * y)
    zero(law(x) * eta + x * eta * B - B * x * eta - x * h)
    print("S, cofactor, regular cone, variation of distinct factors: exact")


def corner():
    # i=2. J={0,1}. Внутренние и координатные индексы раздельны.
    a, b, c, d, x, y, t, m, r, v = s.symbols("a b c d x y t m r v")
    alpha, beta = s.Matrix([a, b]), s.Matrix([c, d])
    lam = s.Matrix([x, y, t, 1])
    W = [s.zeros(4) for _ in I]
    W[3] = m * skew4(2, 3)
    W[2] = t * m * skew4(2, 3)
    for j in [0, 1]:
        W[3] += alpha[j] * skew4(2, j) + beta[j] * skew4(j, 3)
        W[2] += beta[j] * skew4(2, j)
        W[2] += (2 * t * beta[j] - (t * t - r) * alpha[j]) * skew4(j, 3)
    q = beta - t * alpha
    zero(bracket(W, flat) / 2 - (q.dot(q) - r * alpha.dot(alpha)))
    hh = lam[:2, :].dot(alpha)
    zero(bracket(W, lam * lam.T) / 2 -
         (lam[:2, :].dot(q) ** 2 - r * (m + hh) * hh))
    # Знак дополнения Шура. Решаем три равенства на сокращениях.
    u0, u1, u2 = s.symbols("u0 u1 u2")
    zero((u0 ** 2 - r * u1) + r * (u1 - 2 * u2 * u0 + r * u2 ** 2)
         - (u0 - r * u2) ** 2)
    print("double corner: both contractions and Schur identity exact")


def principal(w, z, sine, cosine, g):
    """Сами первые 17 строк, все ненулевые пробы бустов и проба y3."""
    cosine = list(map(s.sympify, cosine))
    C = [(1 + r) / 2 for r in cosine]
    T = s.Matrix([sum(w[j][a, j] for j in I) for a in I])
    L = sum(sine[i] * T[i] for i in I)
    d = sum(sine[i] * z[i] for i in I)
    for i, a in product(I, repeat=2):
        zero(2 * (-int(i == a) * L + sine[i] * T[a]
                  + sum(sine[j] * w[i][j, a] for j in I))
             + sine[i] * C[a] * z[a] - int(i == a) * C[i] * d)
    zero(sum((C[i] - sum(C)) * sine[i] * z[i] for i in I))
    tangent = [sine[i] / (1 + cosine[i]) if cosine[i] != -1 else 0 for i in I]
    for i, m in product(A, repeat=2):
        B = skew4(m, 3)
        U = [s.zeros(4) for _ in I]
        U[i] = B
        if cosine[i] == -1:
            # В этом тесте при π имеем z=0. У t_i c'_i может не быть нуля.
            assert all(v == 0 for v in z)
            continue
        zero(2 * sum((B * g * w[j] - w[j] * g * B)[i, j] for j in I)
             + mix(U, z, g, cosine, sine, tangent))
    zero(mix(w, [0, 0, 0, 1], g, cosine, sine, tangent))


def signed_controls():
    # Один угол с двумя π и совместный подъём по двум ветвям.
    g = eta.copy()
    g[0, 2] = g[2, 0] = -s.Rational(1, 2)
    w3 = skew4(0, 3) - skew4(1, 3) - 6 * skew4(2, 3)
    w2 = skew4(2, 0) - skew4(2, 1)
    w0 = -3 * skew4(0, 2) + 3 * skew4(1, 2)
    parent = [s.zeros(4), s.zeros(4), w2, w3]
    principal(parent, [0] * 4, [0] * 4, [-1, -1, 1, 1], g)
    back = [s.zeros(4) for _ in I]
    for f in [-1, 1]:
        child = [w / 2 for w in (w0, -w0, w2, w3)]
        principal(child, [0] * 4, [f, f, 0, 0], [0, 0, 1, 1], g)
        for i in I:
            back[i] += ([0, 0, 1, 1][i]) * child[i]
    assert back == parent
    tau = I4[:, 3] * I4[3, :]
    old = bracket(parent, -g - 2 * tau)
    new = bracket(parent, flat - 10 * tau)
    assert (old, new) == (-2, 4)
    print(f"two true preimages, Q_space={old}, Q_test={new}")

    # Все уровни, k и -k, старые y и пассивная связь совпадают буквально.
    z = [1, -1, 0, 0]
    passive = -(skew4(0, 3) - skew4(1, 3)) / 8
    w = [s.zeros(4), s.zeros(4), s.zeros(4), passive]
    cosine = [-s.Rational(1, 2)] * 3 + [1]
    sine = [s.sqrt(3) / 2] * 3 + [0]
    tangent = [s.sqrt(3)] * 3 + [0]
    principal(w, z, sine, cosine, eta)
    principal(w, z, [-x for x in sine], cosine, eta)
    test = flat - 10 * tau
    Q = bracket(w, test) + mix(w, z, test, cosine, sine, tangent)
    fail = mix(w, [1, 0, 0, 0], eta, cosine, sine, tangent)
    assert Q == -s.Rational(1, 8) and fail == s.Rational(1, 16)
    vals = [1, -s.Rational(1, 2), -s.Rational(1, 2)]
    assert all(vals[p] == vals[(2*p) % 3] for p in A)
    avg = sum(vals[p]**2 for p in A) / 3
    grad = sum((vals[(p+1) % 3] - vals[p])**2 for p in A) / 3
    assert (avg, grad) == (s.Rational(1, 2), s.Rational(3, 2))
    print(f"period 3, reduced tree: Q_test={Q}, mean={Q*avg}, "
          f"mean squared difference={grad}, missing y0 row={fail}")


def loop_check():
    # Независимая сумма упорядоченных петель. Временная частота нулевая.
    # Все амплитуды относятся к началу положительного ребра.
    D = s.Matrix([[1,2,-1,3],[2,-2,4,1],[-1,4,7,-2],[3,1,-2,-5]])
    X = [sum((((i+1)*(a+2) - (b+i+1)*s.I) * skew4(a, b)
              for a in I for b in range(a+1,4)), s.zeros(4)) for i in I]
    z = s.Matrix([2-3*s.I, -3+s.I, 1+5*s.I, 4+s.I])
    for phase in [(s.I,-1,1,1), (-1,-1,-1,1),
                  ((3+4*s.I)/5,(5-12*s.I)/13,-s.I,1), (1,1,1,1)]:
        r = [s.re(x) for x in phase]
        sine = [s.im(x) for x in phase]
        W = [(1 + phase[i].conjugate()) * X[i] / 2 for i in I]
        T = [(1 - phase[i].conjugate()) * X[i] / (2*s.I) for i in I]
        target = 0
        for i, j in product(I, repeat=2):
            target += (W[i] * D * W[j].conjugate()
                       - W[j].conjugate() * D * W[i])[i,j]
            v, t = W[i] * D, T[i] * D
            target += r[j] * (v[i,j] * s.conjugate(z[j]) - v[j,j] * s.conjugate(z[i]))
            target -= sine[j] * (t[i,i] * s.conjugate(z[j]) - t[j,i] * s.conjugate(z[i])) / 2
        raw = 0
        for i, j in permutations(I, 2):
            for si, sj in product((-1, 1), repeat=2):
                p, shift, arms = s.zeros(4,1), s.S.One, []
                for l, sign in [(i, si), (j, sj), (i, -si), (j, -sj)]:
                    nxt = s.expand(shift * (phase[l] if sign == 1 else s.conjugate(phase[l])))
                    U = X[l] * (shift if sign == 1 else -nxt)
                    mid = p + sign * I4[:,l] / 2
                    block = -U * D * mid * z.conjugate().T
                    for V in arms:
                        block += V * D * U.conjugate()
                    raw += si * sj * (block[i,j] - block[j,i])
                    arms.append(U)
                    p += sign * I4[:,l]
                    shift = nxt
                assert shift == 1 and p == s.zeros(4,1)
        zero(s.re(s.expand(raw / 8 - target)))
    print("ordered loops versus Fourier form: exact, pi retained")


def null_coordinate():

    # Ещё один точный подъём. Нулевая диагональ g22, z=0 на обоих уровнях.
    g = eta.copy()
    g[2, 2] = 0
    g[2, 3] = g[3, 2] = 1
    t = 1 / s.sqrt(2)
    back = [s.zeros(4) for _ in I]
    for h in (-1, 1):
        x3 = (skew4(1, 2) + skew4(2, 0)) / 2 - h*t*skew4(0, 1)
        child = [sum((-x3[a, i]*skew4(a, 3) for a in A), s.zeros(4))
                 for i in [0, 1]] + [s.zeros(4), x3]
        cosine = [-t, -t, 0, 1]
        principal(child, [0]*4, [-t, -t, h, 0], cosine, g)
        for i in I:
            back[i] += cosine[i] * child[i]
    assert back == [t*skew4(2, 3), -t*skew4(2, 3), s.zeros(4),
                    skew4(1, 2) + skew4(2, 0)]
    principal(back, [0]*4, [1, 1, 0, 0], [0, 0, -1, 1], g)
    q_null = bracket(back, flat - 10*g[:, 3]*g[3, :])
    assert q_null == -18*s.sqrt(2)
    print(f"null coordinate, z=0 on both levels, Q_test={q_null}")


if __name__ == "__main__":
    frame_and_gauge()
    corner()
    signed_controls()
    loop_check()
    null_coordinate()
