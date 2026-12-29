"""Д19. Точный расчёт переноса PAIRS, знаков обходов и бесконечного продолжения."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product


# t = 1, lambda = pi/6. Множитель 2/sqrt(3) внесён в epsilon,
# так что ненулевые значения A и b в узлах измеряются целыми.
A = (0, 1, 0, 0, 0, -1)
B = (0, 1, 0, 0, 0, -1, 0, -1, 0, 0, 0, 1)
D = (0, 1, 0, -1)  # значения 2D на шагах 1/2
m = (0, 1, -1, 0)
den = 64
axes = range(4)
blades = list(combinations(axes, 2))
signs = list(product((-1, 1), repeat=2))


def interpolate(row, t):
    i = int(t // 1)
    l, c, r = [row[(i + u) % len(row)] for u in (-1, 0, 1)]
    return c + (r - c) * (t - i), Q(r - l, 2) if t == i else Q(r - c)


def field(x, y, z):
    a, da = interpolate(A, x)
    d, dd = interpolate(D, 2 * (y + z))
    # Вне исходных узлов берём произвольное рациональное продолжение b(y).
    b, _ = interpolate(B, y)
    return da*d/2, a*dd + b, a*dd, Q(0)


def values(n, p):
    return field(*(Q(r, n) for r in p))


def check_site_and_angular(n):
    size = (6*n, 12*n, 2*n)
    scale = 32 * den

    @lru_cache(None)
    def step(x, i, k):
        if i == 3:
            return x
        y = list(x)
        y[i] = (y[i] + k) % size[i]
        return tuple(y)

    @lru_cache(None)
    def letters(x):
        a = [32*w for w in values(n, x)]
        assert all(w.denominator == 1 for w in a)
        return tuple(map(int, a))

    def minor(a, r, i, u, v):
        # Двойственный базис E_*. Линейная по a часть минора на лезвии uv.
        return ((a[1]-a[2]) * ((r == u)*(i == v) - (i == u)*(r == v))
                - m[r]*(a[u]*(i == v) - a[v]*(i == u))
                - m[i]*((r == u)*a[v] - (r == v)*a[u]))

    count = 0
    transported = 0
    for x in product(*(range(dim) for dim in size)):
        a = letters(x)
        d = scale + a[1] - a[2]
        assert 2*d > scale
        if all(k % 2 == 0 for k in x):
            par = tuple(k//2 for k in x)
            if n > 1:
                assert a == tuple(32*w for w in values(n//2, par))
            else:
                assert not any(a)
            transported += 1
        count += 1

        # K. Все рёбра и 6 компонент каждого минора.
        for i in axes:
            y = step(x, i, 1)
            diff = []
            for r in axes:
                p, q = letters(step(x, r, 1)), letters(step(x, r, -1))
                u, v = letters(step(y, r, 1)), letters(step(y, r, -1))
                diff.append(tuple(p[k]-q[k]+u[k]-v[k] for k in axes))
            for u, v in blades:
                assert sum(minor(diff[r], r, i, u, v) for r in axes) == 0

        # Y. Прямо суммируем 48 трапеций со знаками.
        # Минор основания, транспонированный и применённый к E_* m,
        # равен m_r b_*^i - m_i b_*^r.
        res = [0]*4
        for r, i in permutations(axes, 2):
            for s, u in signs:
                b = letters(step(x, r, s))
                w = letters(step(x, i, u))
                v = letters(step(step(x, r, s), i, u))
                amp = s*(a[r]+b[r]-w[r]-v[r]) + u*(b[i]+v[i]-a[i]-w[i])
                res[i] += s*u*amp*m[r]
                res[r] -= s*u*amp*m[i]
        assert not any(res)

        # (6). В корневом слое 2 delta_v A равно 2,-1,-1 на чётных v.
        c2 = (letters(step(x, 0, 1))[1]-letters(step(x, 0, -1))[1]
              -letters(step(x, 1, 1))[0]+letters(step(x, 1, -1))[0])
        target = (2, 0, -1, 0, -1, 0)[x[0] % 6]*(-1)**(x[1]+x[2])
        assert c2 == (32 * target if n == 1 else 0)

    print(f"s=1/{n}: nodes={count}, retained={transported}, K=Y=0")
    step.cache_clear()
    letters.cache_clear()


def check_contacts():
    # В точке 0 при v=0 сокращается синус, c=+/-1/den.
    def r01(y, z):
        return Q((-1)**((y+z) % 2), den+B[y % 12])

    shift1 = (r01(-1, 0) + r01(1, 0))/2
    shift2 = (r01(0, -1) + r01(0, 1))/2
    total = shift1 - shift2
    child = -(r01(0, 0) + r01(1, 0))/2
    assert total == Q(1, den*(den+1))
    assert child == -total/2
    print(f"I(chi1-chi2)r01={total}, M1 r02={child}")


def check_prolongation():
    # r=1, s=2. Проверяем все базисные таблицы F. Достаточно по линейности.
    size = 12
    grid = tuple(product(range(size), repeat=2))
    old = tuple(product(range(0, size, 2), repeat=2))

    def parity(j):
        return 1 - 2*(j % 2)

    def cosine(j):
        return (1, 0, -1, 0)[j % 4]

    def nearest(i):
        return i + (0, -1, 0, 1)[i % 4]

    def test(f, second, constant):
        def z(i, j):  # 4Z / r
            if second:
                return 2*cosine(j)*f(nearest(i), j)
            return (parity(i)+parity(j))*f(i, j)

        def p(i, j):  # 8 P
            return z(i+1, j)-z(i-1, j)

        def b(i, j):  # 8 B
            return z(i, j+1)-z(i, j-1)

        def c(i, j, step):  # 16 c
            return b(i+step, j)-b(i-step, j)-p(i, j+step)+p(i, j-step)

        for i, j in grid:
            assert c(i, j, 1) == 0
            if constant:
                dv = z(i+1, j)+z(i-1, j)-2*z(i, j)
                du = z(i, j+1)+z(i, j-1)-2*z(i, j)
                assert dv == (0 if second else -4*parity(i))
                assert du == -4*(cosine(j) if second else parity(j))
        raw = paid = 0
        for i, j in old:
            factor = parity(j//2)*(i//2 % 2)*int(second)
            assert b(i, j) == 0
            assert p(i, j) == 2*factor*(f(i+2, j)-f(i-2, j))
            if i % 4 == 0 and j % 4 == 0:
                assert p(i, j) == 0
            raw += int(c(i, j, 2) != 0)
            paid_value = c(i, j, 2)+c(i, j+2, 2)  # 32 M_u c
            paid += int(paid_value != 0)

            def delta(y):
                return f(i+2, y)-f(i-2, y)

            assert paid_value == -2*factor*(
                delta(j+4)-delta(j)-delta(j+2)+delta(j-2))
        return raw, paid

    for second in (False, True):
        assert test(lambda i, j: 1, second, True) == (0, 0)
        raw = paid = 0
        for v, u in grid:
            x, y = test(lambda i, j: int(i % size == v and j % size == u), second, False)
            raw += x
            paid += y
        assert bool(raw) == bool(paid) == second
        print(f"operation={1+int(second)}, basis={len(grid)}, raw={raw}, M_u={paid}")

    # Полином без периодизации. Вторая операция даёт ненулевой c, но нуль M_u c.
    raw, paid = test(lambda i, j: i*j, True, False)
    assert raw and not paid
    print(f"F(v,u)=v*u: raw={raw}, M_u={paid}")


def check_frequency():
    # Коэффициенты произведения по вычетам модуля 64.
    def trig(a, parity, k):
        return Q(sum(sign for shift, sign in ((0, 1), (32, parity))
                     for j in (-a, a) if (shift+j-k) % 64 == 0), 4)

    first = second = pair = Q(0)
    for i, l, z in product((0, 1), repeat=3):
        q0, q1, q2 = 2+32*i, 1+32*l, 32*z
        # До произведения с нечётной добавкой на q1 есть только 32.
        assert q1 != 32
        prod = trig(2, 1, q0)*trig(1, -1, q1)*int(q2 == 32)
        if (i, l, z) == (1, 0, 1):
            assert prod == Q(1, 16)
            print(f"selected child={prod}")
        if (i, l, z) in ((1, 0, 1), (0, 1, 0)):
            assert all((q0-2*q1+w*q2) % 64 == 0 for w in (-1, 1))
            pair += prod
        first += (-1)**l * prod
        second += (-1)**z * prod
    assert (first, second) == (Q(1, 4), 0)
    assert pair == Q(1, 16)
    print(f"selected pair={pair} (1 + cos(lambda))")
    print(f"eight children={first} cos(lambda) - {second}")

    # Частоты b_l в единицах полного оборота. Особые случаи перехода L_l -> 2 L_l.
    hits = set()
    for j in range(32, 131):
        phase = Q(1, 1 << (j-1).bit_length())
        for l in range(16, j):
            old_phase = Q(1, 1 << (l-1).bit_length())
            for shift in (-Q(1, 2), 0, Q(1, 2)):
                f = (shift+old_phase) / (1 << (j-l))
                assert abs(f) <= Q(3, 8)
                assert (f+Q(1, 2)-phase) % 1 and (f+Q(1, 2)+phase) % 1
                if abs(f) == phase:
                    hits.add(j)
    assert hits == {33, 65, 129}
    print(f"earlier terms at pi + lambda only: {sorted(hits)}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    for subdivisions in (1, 2, 4):
        check_site_and_angular(subdivisions)
    check_contacts()
    check_prolongation()
    check_frequency()
