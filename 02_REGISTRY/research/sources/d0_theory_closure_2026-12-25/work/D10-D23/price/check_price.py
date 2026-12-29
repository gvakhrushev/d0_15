"""D13–14. Прямой целочисленный расчёт замкнутых путей и 148 секущих."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import gcd, isqrt

AX = range(4)
ETA = (1, -1, -1, -1)
PAIRS = tuple(combinations(AX, 2))
SIGNS = (-1, 1)
ZERO = (0,) * 4
IDENT = tuple(tuple(int(i == j) for j in AX) for i in AX)
WRONG = {0, 1, 4, 5}  # e00, e01, e10, e11


def mul(x, y):
    cols = tuple(zip(*y))
    return tuple(tuple(sum(u * v for u, v in zip(row, col))
                       for col in cols) for row in x)


def minor3(x):
    (a, b, c), (d, e, f), (g, h, i) = x
    return a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)


@lru_cache(None)
def cofactor(x):
    adj = tuple(tuple((-1)**(r+c) * minor3(
        [[x[i][j] for j in AX if j != r] for i in AX if i != c])
        for c in AX) for r in AX)
    det = sum(x[0][j] * adj[j][0] for j in AX)
    assert det > 0 and mul(x, adj) == tuple(tuple(det * t for t in r) for r in IDENT)
    return adj, det


def reduce_mat(x):
    d = gcd(*(el for row in x for el in row))
    return tuple(tuple(v//d for v in row) for row in x)


def step(pos, i, s):
    return tuple(pos[k] + s*(i == k) for k in AX)


def neg(pos):
    return tuple(-v for v in pos)


def path(i, j, s, t):
    return ((i, s), (j, t), (i, -s), (j, -t))


def incidence():
    """Индекс слова, его начала и изменяемой буквы. Без симметрий по знакам."""
    touched = [set() for _ in range(74)]
    for a, i, j, s, t in product(range(2), AX, AX, SIGNS, SIGNS):
        if i == j:
            continue
        word = (a, i, j, s, t)
        for r in AX:
            touched[66+4*a+r].add((word, ZERO))
        pos = ZERO
        for axis, sign in path(i, j, s, t):
            nxt = step(pos, axis, sign)
            for k in (*range(16), 64+a):
                touched[k].add((word, neg(pos)))
            low = pos if sign > 0 else nxt
            for p in range(6):
                touched[16+24*a+6*axis+p].add((word, neg(low)))
            pos = nxt
        assert pos == ZERO
    assert list(map(len, touched)) == [384]*16 + [48]*48 + [192]*2 + [48]*8
    return tuple(tuple(sorted(words)) for words in touched)


AFFECTED = incidence()


def rnd(x):
    return (2*x.numerator + x.denominator) // (2*x.denominator)


def threshold_test():
    """Две границы при монотонности и их недостаточность для произвольной маски."""
    length = 16
    for b, observed, g in product(range(length+1), range(length+1), range(4)):
        good = (b-1-g < observed and b+g >= observed)
        assert good == (abs(observed-b) <= g)
    mask = [k < 8 for k in range(length)]
    mask[12] = True
    assert mask[7] and not mask[8] and sum(mask) != 8


def check(mode, n, z0):
    """z0 = n(x⁰+x¹). Соседи заданы целыми смещениями от этой точки."""
    m = n**6
    T = n**12 * isqrt(n)
    L = F(9, 8*isqrt(n))
    assert isqrt(n)**2 == n and T % n**8 == 0
    q, slopes, alpha = {
        "column": (0, (1, 1), F(1, 2)),
        "parity": (0, (0, 0), F(0)),
        "tariff": (4, (2, 4), F(1, 8)),
        "paired": (4, (2, 4), F(1, 8)),
        "regular": (5, (2, 4), F(1, 8)),
        "reverse": (5, (2, 4), F(1, 8)),
    }[mode]
    null = (1, 1, 0, 0)

    def f(z2):
        return 1 + alpha*F(z2, 2*n)

    @lru_cache(None)
    def vertex(z, a, key, sign):
        val = f(2*z)
        E, ell = rnd(m*val**q), rnd(m*val**slopes[a])
        y = rnd(4*m*slopes[a]*alpha/val**(q+1)) if q else 0
        raw = tuple(tuple(E*int(i == j)+sign*(4*i+j == key)
                          for j in AX) for i in AX)
        Y = tuple(y*null[r]*ETA[r]+sign*(key == 66+4*a+r) for r in AX)
        return raw, ell+sign*(key == 64+a), Y

    @lru_cache(None)
    def cayley(z2, a, axis, direction, key, sign):
        coeff = rnd(m*(q+slopes[a])*alpha/(n*f(z2))) if q else 0
        K = [[coeff*((axis == i)*null[j] - ETA[i]*null[i]*(axis == j)*ETA[j])
              for j in AX] for i in AX]
        if 16 <= key < 64:
            assert (key-16)//6 == 4*a+axis
            i, j = PAIRS[(key-16) % 6]
            K[i][j] += sign
            K[j][i] -= sign*ETA[i]*ETA[j]

        def mat(pm):
            return tuple(tuple(2*m*int(i == j)+pm*direction*K[i][j]
                               for j in AX) for i in AX)
        adj, det = cofactor(mat(-1))
        return mul(adj, mat(1)), det

    @lru_cache(None)
    def edge(z, a, axis, direction, c0, c1, ck):
        end = z + direction*null[axis]
        e0, l0, _ = vertex(z, a, *c0)
        e1, l1, _ = vertex(end, a, *c1)
        R, d = cayley(z+end, a, axis, direction, *ck)
        B = tuple(tuple(v*l1 for v in row) for row in R)
        den = d*l0
        rows = []
        for r in AX:
            offset = direction * (den*e0[r][axis] + sum(B[r][k]*e1[k][axis] for k in AX))
            rows.append(tuple(2*n*m*v for v in B[r])+(offset,))
        return reduce_mat(tuple(rows)+(ZERO+(2*n*m*den,),))

    none = (-1, 0)

    @lru_cache(512)
    def issued(H, e, y):
        # Проверяются все 16 выходов. Числа хранятся в единицах 1/T.
        adj, det = cofactor(e)
        den = H[4][4]*det
        ans = []
        for col in AX:
            tail = sum(adj[col][k]*y[k] for k in AX)
            out = []
            for p in AX:
                v = m*sum(H[p][k]*ETA[k]*adj[col][k] for k in AX)+H[p][4]*tail
                assert abs(v) < 8*den
                old = (2*T*v+den)//(2*den)
                new = old
                if mode == "column":
                    tmp = max(0, 2*(n**8*abs(v)-den))
                    num = min(n**8*abs(v), tmp) * (1 if v >= 0 else -1)
                    new = (2*T*num+n**8*den)//(2*n**8*den)
                    assert abs(old-new) <= T//n**8
                assert max(abs(old), abs(new)) + n**4 < 8*T
                out.append((old, new))
            ans.append(tuple(out))
        return tuple(ans)

    @lru_cache(None)
    def loop(word, start, key=-1, sign=0):
        a, i, j, s, t = word
        pos = start
        H = None
        for axis, direction in path(i, j, s, t):
            nxt = step(pos, axis, direction)
            low = pos if direction > 0 else nxt
            cv = (key, sign) if 0 <= key < 16 or key == 64+a else none
            ck = (key, sign) if low == ZERO and (key-16)//6 == 4*a+axis else none
            A = edge(z0+pos[0]+pos[1], a, axis, direction,
                     cv if pos == ZERO else none, cv if nxt == ZERO else none, ck)
            H = A if H is None else mul(H, A)
            pos = nxt
        assert pos == start
        ch = (key, sign) if start == ZERO else none
        e, _, y = vertex(z0+start[0]+start[1], a, *ch)
        adj, _ = cofactor(e)
        data = issued(H, e, y)
        if mode == "column" and key == -1:
            assert all(x == y0 for column in data for x, y0 in column)
        total = alt = 0
        for row, col, orient in ((i, j, s*t), (j, i, -s*t)):
            for p in AX:
                old, new = data[col][p]
                if mode == "parity" and p == row:
                    # V - h^(17/2) (-1)^(M e00) J
                    new += orient * (-1)**e[0][0] * n**4
                total += orient*adj[row][p]*old
                alt += orient*adj[row][p]*new
        return total, alt

    @lru_cache(None)
    def contrast(key, sign):
        ans = 0
        for plane, direction in (((0, 2), 1), ((1, 2), -1)):
            for (i, j), s, t in product((plane, plane[::-1]), SIGNS, SIGNS):
                ans += direction * loop((0, i, j, s, t), ZERO, key, sign)[0]
                if mode == "paired":
                    ans -= direction * loop((1, i, j, s, t), ZERO, key, sign)[0]
        return ans

    def eps(key, sign):
        e, _, y = vertex(z0, 0, key, sign)
        b = e[0][0]-e[0][1]+e[1][0]-e[1][1]
        gate = min(1, max(0, F(4*y[0], m)-1))
        if not gate or not b:
            return F(0)
        if mode == "paired":
            # Two margins fixed at the same time. Each group has m^2 old slots.
            ideal = gate * F(2*b, 1+b*b) * F(2, 3) / max(F(e[0][0], m), F(1, 2)) / m
            units = m*m
            z = rnd(units*ideal)
            table = ((units+z, units-z), (units-z, units+z))
            assert all(min(t) > 0 and sum(t) == 2*units for t in table)
            assert all(sum(t) == 2*units for t in zip(*table))
            assert 2*abs(z-units*ideal) <= 1
            return F(z, units)
        c = (-F(10, 21) / max(F(e[0][0], m), F(1, 2)) if mode == "tariff"
             else F(2, isqrt(n)))
        return gate * c * F(2*b, 1+b*b) / m

    res = {}
    for sign, key in product(SIGNS, range(74)):
        dx = dy = 0
        for word, start in AFFECTED[key]:
            base = loop(word, start)
            end = loop(word, start, key, sign)
            dx += end[0]-base[0]
            dy += end[1]-base[1]
        scale = F(n*n, 32*sign*m*m*T)
        if mode in ("tariff", "reverse", "paired"):
            assert eps(-1, 0) == 0 and bool(eps(key, sign)) == (key in WRONG)
            if key in WRONG:
                dy += eps(key, sign)*contrast(key, sign)
        res[key, sign] = (scale*dx, scale*dy)
    assert len(res) == 148

    def rejected(which, sign):
        return {k for k in range(74) if abs(res[k, sign][which]) > L}

    old_bad, new_bad = {
        "column": ({66, 67, 70, 71}, set()),
        "parity": (set(), {0}),
        "tariff": (WRONG, set()),
        "paired": (WRONG, set()),
        "regular": (set(), set()),
        "reverse": (set(), WRONG),
    }[mode]
    for sign in SIGNS:
        assert rejected(0, sign) == old_bad, (mode, n, z0, sign, rejected(0, sign))
        assert rejected(1, sign) == new_bad, (mode, n, z0, sign, rejected(1, sign))

    val = f(2*z0)
    if mode == "column":
        assert all(new == 0 for _, new in res.values())
        for k, s in product(old_bad, SIGNS):
            assert abs(res[k, s][0] + 3*alpha/(4*val)) <= F(n**8, T)
    if mode == "parity":
        for s in SIGNS:
            assert res[0, s] == (0, -F(12*s, isqrt(n)) - F(9, 2*m*isqrt(n)))
    if mode in ("tariff", "paired"):
        d = contrast(-1, 0) * F(n*n, 32*m**3*T)
        assert abs(d - (42 if mode == "tariff" else -30)*val**8*(alpha/val)**2) < F(1, n)
        for key, s in product(WRONG, SIGNS):
            assert abs(res[key, s][0] - 20*val**4*(alpha/val)**2*ETA[key % 4]) < F(1, n)
            assert abs(res[key, s][1]) < F(1, n)
    if mode == "reverse":
        for key, s in product(WRONG, SIGNS):
            d = res[key, s][1]-res[key, s][0]
            assert abs(isqrt(n)*d - F(7, 4)*ETA[key % 4]) < F(2, n)
    largest = max(abs(new) for _, new in res.values())
    print(f"{mode:7} n={n:4} u={str(F(z0,n)):>5}  отказов из 148"
          f" {2*len(old_bad)} -> {2*len(new_bad)}  "
          f"10^8 max|D'| ≈ {rnd(10**8*largest)}  10^8 L ≈ {rnd(10**8*L)}")
    cofactor.cache_clear()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("checks require assertions")
    threshold_test()
    for grid in (64, 256, 1024):
        for test in ("column", "parity", "tariff", "regular", "reverse"):
            check(test, grid, 0)
        check("tariff", grid, grid//16)
        check("paired", grid, 0)
        check("paired", grid, grid//16)
