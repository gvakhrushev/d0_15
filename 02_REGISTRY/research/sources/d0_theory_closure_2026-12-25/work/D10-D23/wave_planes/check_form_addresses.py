"""Д19. Конечные тождества для гладких решений с заданными первыми производными."""
from itertools import product

import sympy as S


def vanishes(matrix):
    return all(S.cancel(entry) == 0 for entry in matrix)


def aligned(spatial, beta, rho):
    return (spatial / rho).row_join(S.zeros(3, 1)).col_join(
        rho * beta.T.row_join(S.ones(1))
    )


def chart():
    # Активная часть Q с перекрёстными коэффициентами, сдвиг произволен.
    H = S.Matrix([[2, 1, 0], [1, 2, 1], [0, 1, 3]])
    Ht = S.Matrix([[3, 0, 1], [0, 2, 0], [1, 0, 2]])
    beta, bt = S.Matrix(S.symbols("b:3")), S.Matrix(S.symbols("c:3"))
    rho = S.Symbol("rho", positive=True)
    eta = S.diag(-1, -1, -1, 1)
    E, Et = aligned(H, beta, rho), aligned(Ht, bt, rho)
    g, gt = E.T * eta * E, Et.T * eta * Et
    Q = H.T * H
    O = S.eye(3)[:, [1, 2, 0]]
    J = Et.inv() * S.diag(O, 1) * E
    assert vanishes(J.T * gt * J - g)
    assert J[:, 3] == S.eye(4)[:, 3]
    assert not vanishes((Et * J).T * eta * (Et * J) - gt)

    # Величина угла записана через tan(угол/2).
    a = S.Symbol("a")
    C = S.Matrix([[1 - a**2, -2*a, 0], [2*a, 1 - a**2, 0],
                  [0, 0, 1 + a**2]]) / (1 + a**2)
    U = H.inv() * C * H
    D = U.row_join(S.zeros(3, 1)).col_join(
        (beta.T * (S.eye(3) - U)).row_join(S.ones(1))
    )
    assert vanishes(U.T * Q * U - Q)
    assert vanishes(D.T * g * D - g)
    assert vanishes(D.subs(a, -a) * D - S.eye(4))
    naive = S.diag(U, 1)
    assert not vanishes(naive.T * g * naive - g)
    # Радиальная производная вносит матрицу ранга один.
    u = S.Matrix(S.symbols("u:3"))
    w = (D.diff(a) * u.col_join(S.zeros(1, 1)))[:3, :]
    assert vanishes(u.T * Q * U.inv() * w)
    print("jet/time/shift/radial derivative OK")


def transfer():
    # (7) в движущейся рамке, оставлены точные знаменатели Кэли.
    P = S.eye(4)[:, [2, 0, 1, 3]]
    L = S.Matrix([[0, 2, -1, 0], [-2, 0, 3, 0],
                  [1, -3, 0, 0], [0, 0, 0, 0]])
    W = S.Matrix([[0, 1, 0, 3], [-1, 0, 1, 1],
                  [0, -1, 0, 2], [3, 1, 2, 0]])
    I = S.eye(4)
    eta = S.diag(-1, -1, -1, 1)
    h, l = S.symbols("h l")
    assert W.T * eta + eta * W == S.zeros(4)
    dP = L * P
    Wp = P * W * P.T - dP * P.T

    def cayley(X):
        return (I - h * X / 2).inv() * (I + h * X / 2)

    Pz = cayley(L) * P
    Rp = cayley(Wp)
    R = P.T * Rp * Pz
    assert R.subs(h, 0) == I
    assert R.diff(h).subs(h, 0) == W
    assert (P.T * Rp * P).diff(h).subs(h, 0) != W

    e = S.Matrix(S.symbols("e:4"))
    f = S.Matrix(S.symbols("f:4"))

    def affine(B, x, z):
        return B.row_join(h * (x + B * z) / 2).col_join(S.eye(5)[4, :])

    Bp = (1 + l * h) * Rp
    Dp = affine(Bp, P * e, Pz * (e + h * f))
    D = S.diag(P.T, 1) * Dp * S.diag(Pz, 1)
    assert vanishes(D - affine((1 + l*h) * R, e, e + h*f))
    tangent = (W + l * I).row_join(e).col_join(S.zeros(1, 5))
    assert vanishes(D.diff(h).subs(h, 0) - tangent)
    print("gauge sign/Cayley/full affine step OK")


def loop():
    # (13) до правого умножения на обратный второй путь.
    h = S.Symbol("h")
    A, C, SC, TA = S.symbols("A C SC TA", commutative=False)
    first = (1 + h * A) * (1 + h * SC)
    second = (1 + h * C) * (1 + h * TA)
    difference = h * (SC - C - TA + A) + h**2 * (A*SC - C*TA)
    assert S.expand(first - second - difference) == 0
    assert S.expand(first - second - difference.subs(SC, C)) != 0
    # Некоммутирующие матрицы проверяют точный порядок обратных.
    I = S.eye(2)
    A = S.Matrix([[1, 2], [0, 0]])
    C = S.Matrix([[0, 0], [3, 1]])
    SC = S.Matrix([[4, 5], [6, 7]])
    TA = S.Matrix([[0, 2], [1, 0]])
    h = S.Rational(1, 13)
    first = (I + h*A) * (I + h*SC)
    second = (I + h*C) * (I + h*TA)
    numerator = (SC - C - TA + A) / h + A*SC - C*TA
    target = (first * second.inv() - I) / h**2
    assert numerator * (I + h*TA).inv() * (I + h*C).inv() == target
    assert numerator * (I + h*C).inv() * (I + h*TA).inv() != target
    print("ordered two-path numerator/inverses OK")


def lines():
    for n in range(1, 8):
        N = 2**n
        # Строим возраст точки прямым добавлением предыдущих сеток.
        birth = [0] * N
        for depth in range(1, n + 1):
            for i in range(0, N, 2**depth):
                birth[i] = depth
        for m in range(n):
            d = 2 ** (m + 1)
            # На прямой достаточно минимума возрастов двух поперечных координат.
            for age in set(min(x, y) for x, y in product(birth, repeat=2)):
                old = sum(min(age, z) > m for z in birth)
                assert old == (N // d if age > m else 0)
                assert old <= N // (2**m)
        assert all(birth[k] == 0 for k in range(1, N, 2))
        # Отклонение h на одной прямой. Квадрат объёмной нормы
        # после деления на h стремится к нулю, сумма на прямой равна 1.
        h = S.Rational(1, N)
        assert N * h**3 == h**2
        assert N * h == 1
    print("dyadic line counting/trace obstruction OK")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    chart()
    transfer()
    loop()
    lines()
