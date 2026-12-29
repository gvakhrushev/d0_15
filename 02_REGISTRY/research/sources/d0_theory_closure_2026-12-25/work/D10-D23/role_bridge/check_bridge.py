"""Д10. Сверки на прежнем контакте и на 12 именах B49."""
from fractions import Fraction as F
from itertools import product

import sympy as sp


def contact():
    # Прямой подсчёт при l=2, обе местные команды единичны.
    X = list(product((0, 1), repeat=2))
    pairs = list(product(X, repeat=2))
    U = lambda z: (z[0][::-1], z[1])
    for flag, expected in [(True, F(1, 4)), (False, F(7, 12))]:
        S = [z for z in pairs if (z[0] == z[1]) == flag]
        t = F(sum(U(z) == z for z in S), len(S))
        both = F(sum(U(z) in S for z in S), len(S))
        assert both - t*t == expected
    print("two slots, C_yes = 1/4, C_no = 7/12")

    # Вторая проверка обязательна для маски, меняющейся на каждом шаге.
    def move(x):
        return (x[2] ^ 1, x[0], x[1])

    def bit(x):
        return sum(x) % 2

    for flag in (0, 1):
        # Второй список неизменен, его кратность сокращается в обеих долях.
        part = [x for x in product(range(4), repeat=3) if bit(x) == flag]
        for turn, expected in ((move, 0), (lambda x: move(move(x)), F(255, 256))):
            t = F(sum(turn(x) == x for x in part), len(part))
            both = F(sum(bit(turn(x)) == flag for x in part), len(part))
            assert both - t*t == expected
    print("alternating mask, C(1) = 0, C(2) = 255/256")

    # Недиагональный H=(I+F)/2. F меняет младший разряд в первом
    # месте, а V циклически передвигает пять мест. След считаем по
    # неподвижным словам без построения матрицы на двух списках.
    X5 = list(product(range(4), repeat=5))

    def flip(x):
        return (x[0] ^ 1, *x[1:])

    for j in range(1, 5):
        def shift(x, n=j):
            return x[n:] + x[:n]

        # tr(H V^j)/tr(H), tr(H V^j H V^-j)/tr(H).
        one = F(sum((shift(x) == x) + (flip(shift(x)) == x) for x in X5), len(X5))
        two = F(sum(1 + (flip(x) == x) + (shift(flip(x)) == shift(x))
                    + (flip(shift(flip(x))) == shift(x)) for x in X5), 2*len(X5))
        assert two - one*one == F(32767, 65536)
    print("coherent mask, C(1..4) = 32767/65536")

    # Полный тур paid_local_program, строки 931–942. Считаем 128
    # правильных слов и все неизменные неправильные форматы.
    n = (4**7)**2760
    counts = []
    for tau in (0, 1):
        fixed = 4**7 - 2**7
        for w in product((0, 1), repeat=7):
            end = list(w)
            end[0] ^= tau ^ w[4]
            end[5] ^= w[4]
            fixed += tuple(end) == w
        counts.append(fixed)
        k = F(fixed, n)
        assert 0 < k*(1-k) <= F(1, 4)
        assert F(n*n-2*n+fixed, n*(n-1)) - k*k >= F(7, 12)
    cost = 33 * (2*2760-4) * (counts[0]-counts[1])
    assert counts == [16320, 16256] and cost == 11649792
    print("paid contact, K =", *counts, "delta / j(1) =", cost)


def golden():
    t = (sp.sqrt(5)-1)/2
    G = sp.Matrix([[sp.sqrt(t), -t], [t, sp.sqrt(t)]])
    P = sp.diag(1, 0)
    Q = G * P * G.T
    assert sp.simplify(Q*Q-Q) == sp.zeros(2)
    assert sp.simplify(sp.trace(P*Q)-t) == 0 and P*Q != Q*P
    # Сумма двух ошибок аффинна. Минимум среди четырёх вершин.
    errors = [(1-t*u-t**2*v, t**2*u+t*v) for u, v in product([0, 1], repeat=2)]
    assert all(sp.simplify(a+b-2*t**2) >= 0 for a, b in errors)
    assert all(sp.simplify(a-t**2) == 0 for a in errors[2])
    print("retained early bit, optimal worst error = (3-sqrt(5))/2")


def names():
    I = sp.eye(3)
    R = sp.Matrix([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
    D = [I] + [2*I[:, i]*I[:, i].T - I for i in range(3)]
    group = [d*R**j for j in range(3) for d in D]
    read = lambda x: sp.trace(x) / 3
    a = D[3]*R
    p, q = (I+D[1])/2, (I+R+R**2)/3
    S = sp.Matrix([[1, 0, 0], [0, 0, 1], [0, 1, 0]])
    assert p*p == p and q*q == q and S*p == p*S and S*q == q*S
    assert S*R*S == R**2 and S*S == I
    assert all(S*g*S in group for g in group)
    assert read(p*q)/read(p) == F(1, 3)
    assert (read(a*p*q), read(a*q*p)) == (F(1, 9), -F(1, 9))
    x, y = a.T*R, a.T*R**2
    assert x in group and y in group and S*a*x*S == a*y
    assert (read(a*x*R), read(a*y*R)) == (0, 1)
    print("two positive means, order = 1/9 -1/9, old suffix = 0 1")

    v = sp.Matrix([1, 2, 3])
    Q = v*v.T/14
    assert Q == sum((v[i]*v[j]*R**(-i)*(I+D[1])*R**j
                     for i in range(3) for j in range(3)), sp.zeros(3))/28
    assert Q*Q == Q and p*Q*p == p/14 and Q*p*Q == Q/14
    assert read(a*(p*Q-Q*p)) == F(5, 42)
    profile = lambda g: tuple(read(g*w) for w in (I, p, Q, p*Q, Q*p))
    assert len({profile(a*g) for g in group}) == 12
    X, Y = (R+D[2]*R)/2, (R**2+D[3]*R**2)/2
    assert profile(X) == profile(Y)
    assert (read(X*R), read(Y*R)) == (0, F(1, 3))
    print("weighted lists, singletons = 12/12, two-item means tie, old suffix = 0 1/3")


if __name__ == "__main__":
    contact()
    golden()
    names()
