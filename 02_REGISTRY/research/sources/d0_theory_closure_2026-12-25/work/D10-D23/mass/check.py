"""Д20–21. Точные ограничения, внешняя метрика и измеряемый след."""
from fractions import Fraction as Q
from itertools import product
import sympy as sp


def zero(expr):
    value = sp.factor(sp.cancel(sp.expand(expr)))
    assert value == 0, value


def geometry(g, coords):
    """Прямой расчёт Ric от метрики без сокращённых уравнений."""
    axes = range(len(coords))
    inv = g.inv()

    def derivative(i, j, k):
        return sp.diff(g[i, j], coords[k])

    connection = {}
    for k, i, j in product(axes, repeat=3):
        connection[k, i, j] = sp.simplify(sum(
            inv[k, a] * (derivative(i, a, j) + derivative(a, j, i) - derivative(i, j, a))
            for a in axes) / 2)

    def ric(i, j):
        result = sum(sp.diff(connection[k, i, j], coords[k])
                     - sp.diff(connection[k, i, k], coords[j]) for k in axes)
        result += sum(connection[k, i, j] * connection[l, k, l]
                      - connection[k, i, l] * connection[l, j, k]
                      for k, l in product(axes, repeat=2))
        return sp.simplify(result)

    return sp.Matrix(len(coords), len(coords), ric), connection


def constraints():
    r, theta, phi = sp.symbols("r theta phi", positive=True)
    A, B, J, k = [sp.Function(name)(r) for name in ("A", "B", "J", "k")]
    metric = sp.diag(B ** -2, r ** 2, r ** 2 * sp.sin(theta) ** 2)
    ric, christ = geometry(metric, (r, theta, phi))
    scalar = sp.trigsimp((metric.inv() * ric).trace())
    zero(scalar - 2 * (1 - B ** 2) / r ** 2 + 4 * B * B.diff(r) / r)
    # k = L_n γ / 2. У P смешанные индексы.
    form = sp.diag(k, A / r, A / r)
    P = form - sp.eye(3) * form.trace()
    for j in range(3):
        divergence = sum(sp.diff(P[i, j], x) for i, x in enumerate((r, theta, phi)))
        divergence += sum(christ[i, i, l] * P[l, j] - christ[l, i, j] * P[i, l]
                          for i, l in product(range(3), repeat=2))
        zero(divergence - (2 * (k - A.diff(r)) / r if j == 0 else 0))
    m = r * (1 + A ** 2 - B ** 2) / 2
    left = scalar + form.trace() ** 2 - (form ** 2).trace()
    zero(left.subs(k, A.diff(r) + 3 * r * J / (2 * B)) -
         (4 * m.diff(r) / r ** 2 + 6 * A * J / B))
    # Пара с одним источником и разными вторыми формами.
    a, beta = [sp.Function(name)(r) for name in ("a", "beta")]
    M = r * a ** 2 / 2
    X2 = 4 * M.diff(r) / (3 * r ** 2)
    flux = -beta * X2 / a - 2 * a * beta.diff(r) / (3 * r)
    energy = (1 - beta ** 2) * X2
    for sign in (-1, 1):
        v = a * (sign + beta)
        radial = v.diff(r) + 3 * r * flux / 2
        zero(4 * radial * v / r + 2 * v ** 2 / r ** 2 - 3 * energy)
        zero(2 * (radial - v.diff(r)) / r - 3 * flux)
        zero(r * v ** 2 / 2 - M * (1 + sign * beta) ** 2)
    d = Q(1, 64)
    margin = 1 - d ** 2 - 2 * Q(20, 3) * d
    assert margin > Q(3, 4)
    assert (1 + d) * Q(31, 32) == Q(2015, 2048) < 1
    assert (1 + d) ** 2 - (1 - d) ** 2 == Q(1, 16)
    print("constraints, radicand >=", margin, "mass gap / M0", 4 * d)


def outer_shell():
    lo = Q(3, 4) * 20 ** 2 * Q(1, 16) ** 2 * Q(3, 16) ** 2
    hi = Q(3, 4) * 24 ** 2 * 4 * Q(1, 16) ** 2 * (Q(1, 4) ** 2 + Q(1, 4) ** 4)
    assert 0 < lo < hi < Q(1, 2) and 2 * (4 + hi) < 20
    print("outside r=16, extra ADM in", lo, hi)


def spherical_readout():
    mass, r, eps, v, j, k = sp.symbols("M r e v j k", positive=True)
    L2 = 1 / (1 + v ** 2 - 2 * mass / r)
    linear = r * (L2 - 1) / (2 * eps)
    zero(mass / eps - linear - L2 * ((r + 2 * mass) * v ** 2 / (2 * eps) - 2 * mass ** 2 / (r * eps)))
    zero(mass / eps - linear / L2 - r * v ** 2 / (2 * eps))
    zero(linear.subs(v, sp.sqrt(2 * mass / r)))
    # Пространственная часть DG* для Z^{00}=α χ(r), ось направлена по x¹.
    # j = χ', k = χ''. Множитель объёма сферы / (8π) равен r²/2.
    h = sp.diag(-(L2 - 1) / eps, 0, 0)
    hess = sp.diag(k, j / r, j / r)
    zero((h.trace() * hess.trace() - (h * hess).trace()) * r ** 2 / 4 + j * linear)
    # Старая угловая связь восстанавливает A,B с обеими поправками y.
    eta = sp.diag(1, -1, -1, -1)
    A, B, p, q = sp.symbols("A B p q")
    X = sp.zeros(4)
    X[2, 0], X[0, 2], X[2, 1], X[1, 2] = A, A, B, -B
    col, W = sp.Matrix([0, 0, r, 0]), sp.Matrix([p, -q, 0, 0])
    omega = X + (col * W.T - W * col.T) * eta
    assert omega.T * eta + eta * omega == sp.zeros(4)
    zero(omega[2, 0] - r * p - A)
    zero(omega[2, 1] - r * q - B)
    print("one angular address; spherical calibration and flat-slice control")


def exterior():
    t, x, z, angle = sp.symbols("t x z angle", real=True)
    V, K, scalar = [sp.Function(name)(x, z) for name in ("V", "K", "Phi")]
    E = sp.exp
    metric = sp.diag(E(2 * V), -E(2 * K - 2 * V), -E(2 * K - 2 * V), -x ** 2 * E(-2 * V))
    ric, gamma = geometry(metric, (t, x, z, angle))
    def lap(f):
        return f.diff(x, 2) + f.diff(x) / x + f.diff(z, 2)

    inv = metric.inv()
    box = sum(inv[i, i] * (scalar.diff(c, 2) - gamma[1, i, i] * scalar.diff(x)
                           - gamma[2, i, i] * scalar.diff(z))
              for i, c in enumerate((t, x, z, angle)))
    zero(box + E(2 * V - 2 * K) * lap(scalar))
    common = lap(V) - K.diff(x, 2) - K.diff(z, 2)
    expected = sp.diag(E(4 * V - 2 * K) * lap(V),
                       common + K.diff(x) / x - 2 * V.diff(x) ** 2,
                       common - K.diff(x) / x - 2 * V.diff(z) ** 2,
                       x ** 2 * E(-2 * K) * lap(V))
    expected[1, 2] = expected[2, 1] = K.diff(z) / x - 2 * V.diff(x) * V.diff(z)
    for item in ric - expected:
        zero(item)
    # Независимый нестационарный контроль от t g, Φ + b log(t).
    ric2, gamma2 = geometry(t * metric, (t, x, z, angle))
    extra = sp.zeros(4)
    extra[0, 0] = 3 / (2 * t ** 2)
    for index, cvar in ((1, x), (2, z)):
        extra[0, index] = extra[index, 0] = V.diff(cvar) / t
    for item in ric2 - ric - extra:
        zero(item)
    field2 = scalar + sp.log(t) / 2
    box2 = sum(inv[i, i] * (field2.diff(c, 2) - gamma2[0, i, i] * field2.diff(t)
                            - gamma2[1, i, i] * field2.diff(x) - gamma2[2, i, i] * field2.diff(z))
               for i, c in enumerate((t, x, z, angle))) / t
    zero(t * box2 - box)
    tangent = sp.Matrix([1, 1]) / 2
    charge = sp.Matrix([3, 1]) / 6
    zero(3 * tangent.dot(tangent) - sp.Rational(3, 2))
    zero(3 * tangent.dot(charge) - 1)
    zero(sp.diff(sp.sqrt(t), t) / sp.sqrt(t) -
         sp.Rational(3, 2) * tangent.dot(charge) / t)
    # Тождество для произвольных гармонических потенциалов.
    f = scalar
    kr = x * (f.diff(x) ** 2 - f.diff(z) ** 2)
    kz = 2 * x * f.diff(x) * f.diff(z)
    zero(kr.diff(x) + kz.diff(z) - 2 * x * f.diff(x) * lap(f) +
         f.diff(x) ** 2 + f.diff(z) ** 2)

    R = sp.sqrt(x ** 2 + z ** 2)
    e, m, a, p, q, u, v = sp.symbols("e m a p q u v", real=True)
    def verify(potentials, k, sub):
        dx = dz = 0
        for weight, pot in potentials:
            zero(lap(pot))
            dx += weight * x * (pot.diff(x) ** 2 - pot.diff(z) ** 2)
            dz += 2 * weight * x * pot.diff(x) * pot.diff(z)
        zero((k.diff(x) - dx).subs(sub))
        zero((k.diff(z) - dz).subs(sub))

    c = sp.Rational(3, 2)
    k = -(a ** 2 + c * (p ** 2 + u ** 2)) * x ** 2 / 2
    k -= e ** 2 * (m ** 2 + c * (q ** 2 + v ** 2)) * x ** 2 / (2 * R ** 4)
    balance = {a: -c * (p * q + u * v) / m}
    verify([(1, a * z - e * m / R), (c, p * z - e * q / R), (c, u * z - e * v / R)],
           k, balance)
    # На линии U=∂t, a_z=−a. Q_b=−3q_b/2.
    zero((-m * a - c * (p * q + u * v)).subs(balance))
    # Замена o(r) на O(r) для выреза радиуса порядка √e.
    dip = e * (-m / R + z / R ** 3)
    dip_k = e ** 2 * x ** 2 * (-m ** 2 / (2 * R ** 4) + 2 * m * z / R ** 6
                                + (x ** 2 - 8 * z ** 2) / (4 * R ** 8))
    verify([(1, dip)], dip_k, {})
    zero(dip / e + m / R - sp.diff(-1 / R, z))
    print("exterior: 2 x 16 Ric components, both wave operators, force, mass change, vacuum dipole")


def trace_test():
    # Свобода первых производных в нормальных направлениях у одной кривой.
    # e_0=U, ∇_U V=v' U+v a. В этой рамке ∇^i = −∇_i.
    names = dict(zip(((i, j) for i in range(4) for j in range(i, 4)),
                     sp.symbols('z0:10')))
    Z = sp.Matrix(4, 4, lambda i, j: names[min(i, j), max(i, j)])
    acceleration = sp.Matrix(sp.symbols("a0:3"))
    v, weight, c = sp.symbols("v w c")
    grad = sp.zeros(4)
    grad[0, 0] = Z[0, 0] - c * weight
    grad[0, 1:] = v * acceleration.T
    grad[1:, 1:] = Z[1:, 1:]
    grad[1:, 0] = 2 * Z[1:, 0] - v * acceleration
    residual = Z - (grad + grad.T) / 2
    residual[0, 0] -= c * weight
    assert residual == sp.zeros(4)
    print("trace extension: all 10 components, arbitrary acceleration")


def dust():
    x = sp.symbols("theta")
    eta = sp.diag(1, -1, -1, -1)
    # Усреднение матрицы Д4 (13) по шести направлениям координатных осей
    # достаточно для двух первых моментов единичной сферы.
    avg = sp.zeros(4)
    for i, sign in product(range(3), (-1, 1)):
        N = sign * sp.eye(3)[:, i]
        block = sp.zeros(4)
        block[0, 0] = 1 - 2 * x
        block[0, 1:] = -2 * x * N.T
        block[1:, 0] = -2 * x * N
        block[1:, 1:] = 2 * sp.eye(3) - (3 + 2 * x) * N * N.T
        avg += block / 6
    mixed = eta * avg
    zero(mixed.trace() + 2)
    zero((eta * (avg - sp.eye(4))).trace())
    gap = mixed[0, 0] - mixed[1, 1]
    zero(gap - 2 + 8 * x / 3)
    assert gap.subs(x, sp.Rational(8, 15)) == sp.Rational(26, 45)
    print("dust: trace / (4 pi rho)", mixed.trace(), "minimum gap", gap.subs(x, sp.Rational(8, 15)))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    constraints()
    outer_shell()
    spherical_readout()
    trace_test()
    exterior()
    dust()
