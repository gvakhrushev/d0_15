"""Д18/22. Проверка символа на границе ±1 и вещественных строк при x=1/3."""
from itertools import combinations, permutations, product
from sympy import I, Matrix, Rational, diag, expand, eye, sqrt, symbols, zeros

AXES = range(4)
PAIRS = list(combinations(AXES, 2))
r = eye(4).columnspace()
# Номера букв ±1,...,±4, номера столбцов 0,...,3.
WORDS = [(-1, 4), (-1, -4), (-2, 4), (-2, -4), (-3, 4), (-3, -4),
         (2, 3), (3, 1)]
SKIP = [0, 1, 1, 2, 3, 3, 0, 2]


def wedge(u, v):
    return u*v.T-v*u.T


L = wedge(r[2], r[3])


def loops(g, a, b, W):
    """Ск21–23, квадратичная часть C2 §1 с реальной фазой (-1)^x_a.

    Вход угла только по ребру b, проба произвольна. Угол на отрицательном
    шаге читается в начале соответствующего положительного ребра.
    """
    A = Matrix(4, 4, symbols("A0:16"))
    Z = Matrix(symbols("Z0:4"))
    B = [sum((x*wedge(r[i], r[j]) for x, (i, j) in
              zip(symbols(f"B{d}_0:6"), PAIRS)), zeros(4)) for d in AXES]
    total = 0
    for (i, j), (s, t) in product(permutations(AXES, 2), product((-1, 1), repeat=2)):
        p = zeros(4, 1)
        U, V, Q = zeros(4), zeros(4), zeros(4)
        shift = zeros(4, 1)
        for d, sign in ((i, s), (j, t), (i, -s), (j, -t)):
            end = p + sign*r[d]
            phase = (-1)**int((p if sign == 1 else end)[a] % 2)
            step = sign*phase*W if d == b else zeros(4)
            test = sign*phase*B[d]
            Q += U*g*test + V*g*step
            U += step
            V += test
            shift -= step*g*(p+end)/2
            p = end
        assert p.is_zero_matrix
        # У φ нет блока с углами. У Z во входе нуль.
        Q += A.trace()*U - A*U - U*A.T + shift*Z.T
        total += s*t*(Q[i, j]-Q[j, i])
    return expand(total/32)


def check_pi():
    e = diag(Matrix([[1, Rational(1, 2)], [-1, Rational(1, 2)]]), 1, 1)
    g = e.T*diag(1, -1, -1, -1)*e
    assert e.det() == 1 and g.det() == -1
    for a, b in [(0, 1), (1, 0)]:
        ranks = []
        for v in r[2:]:
            W = wedge(r[a], v)
            P = W*g
            assert (P.T*g + g*P).is_zero_matrix
            assert P*r[b] == -v and P*r[a] == zeros(4, 1)
            z, links = {}, {}
            for i in AXES:
                j = i+1
                z[j] = z[-j] = -1 if i == a else 1
                links[j] = P if i == b else zeros(4)
                links[-j] = -z[j]*links[j]

            def addition(pair):
                i, j = pair
                return links[i] + z[i]*links[j] + links[-j] + z[-j]*links[-i]

            assert all(addition(w).is_zero_matrix for w in WORDS)
            assert loops(g, a, b, W) == 0
            missing = addition((1, 2))
            assert missing == (-2 if a == 0 else 2)*P
            ranks.append(missing)
        assert loops(g, a, b, L) != 0
        dimensions = [Matrix.hstack(*(M[:, j] for M in ranks)).rank() for j in AXES]
        assert dimensions == ([0, 2, 1, 1] if a == 0 else [2, 0, 1, 1])
        print("pi axis", a, "free link", b,
              "48 loops zero on both modes, column ranks", dimensions)


def check_coverage():
    # Для ненулевой чётности с z3=1 все пары столбцов видны.
    for first in product((-1, 1), repeat=3):
        if first == (1, 1, 1):
            continue
        z = (*first, 1)
        active = {skip for (i, j), skip in zip(WORDS, SKIP)
                  if z[abs(i)-1] != z[abs(j)-1]}
        assert len(active) >= 3
    print("nonzero parities with z3=1, metric pairs covered")


def check_third():
    # Строки начала (3) на коэффициенте W=G L G. Реальные g и G=g^(-1).
    u, v, p, q, t = variables = symbols("u v p q t", real=True)
    G = Matrix([[0, 0, u, v], [0, 0, 0, 0], [u, 0, p, q], [v, 0, q, t]])
    x, y = Rational(1, 3), 2*sqrt(2)/3
    for sign in (1, -1):
        sigma = Matrix([sign, sign, -sign, 1])
        rho = Matrix([-x*sigma[j]+I*y for j in range(3)]+[1])
        s = y*sigma
        tangent = s/(1+x)
        F = G*L
        rows = zeros(4, 1)
        for i, j in product(AXES, repeat=2):
            rows[j] += rho[i]*(x*F[i, j] - tangent[i]*s[j]*F[i, i]/2)
            rows[i] -= rho[i]*(x*F[j, j] - tangent[i]*s[j]*F[j, i]/2)
        real = Matrix([c for z in rows for c in expand(z).as_real_imag()])
        M = real.jacobian(variables)
        # Неизвестные — суммы G_{ia}+G_{ib} и симметричный блок 23.
        assert M.rank() == 5
        print("x=1/3 sign", sign, "forced G22=G23=G33=0")


def check_smooth():
    # Независимые s и d. Для частот d_i=1/(1+x_i), x_i=1-d_i s_i².
    s = Matrix(symbols("s0:4"))
    d = symbols("d0:4")
    x = [1-d[i]*s[i]**2 for i in AXES]
    Z = Matrix(symbols("Z0:4"))
    R = (s.T*Z)[0]
    Q = s*Z.T-R*eye(4)
    for b, i, j in product((0, 1), (2, 3), (2, 3)):
        l = 5-j
        times_R = s[l]*Q[j, l]-s[j]*Q[l, l]
        rhs = d[j]*(s[j]*Q[j, i]+int(j == i)*times_R) - d[b]*s[b]*Q[b, i]
        assert expand(rhs-(x[b]-x[j])*Z[i]) == 0
    print("smooth elimination of Z_i (x_b-x_j), both axes")


if __name__ == "__main__":
    check_coverage()
    check_pi()
    check_third()
    check_smooth()
