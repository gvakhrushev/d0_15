"""Д18. Сверка четырёх узлов, 27 и 24 столбцов, особых частот."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import factorial, isqrt, prod

AX = range(4)
SIGN = (-1, 1)
UNIT = tuple(tuple(int(i == j) for j in AX) for i in AX)
ZERO = (0,)*4
# Слова задаются в нумерации ±1,...,±4. Пропущенные столбцы — от нуля.
WORDS = ((-1, 4), (-1, -4), (-2, 4), (-2, -4), (-3, 4), (-3, -4),
         (1, 2), (2, 3), (3, 1))
OLD = (3, 0, 1, 1, 2, 2, 2, 3, 0)
NEW = (0, 1, 1, 2, 3, 3, None, 0, 2)


def rnd(x):
    return (2*x.numerator + x.denominator)//(2*x.denominator)


def path_shifts(q):
    """Сдвиг при К=0, ℓ=1 в единицах 1/(2nM) по каждому квадрату."""
    def column(x, j):
        if j in (1, 3):
            for b in SIGN:
                if x == tuple(b*t for t in UNIT[j-1]):
                    return tuple(b*t for t in q)
        return ZERO

    for i, j in permutations(AX, 2):
        for s, t in product(SIGN, repeat=2):
            pos = ZERO
            change = [0]*4
            for ax, b in ((i, s), (j, t), (i, -s), (j, -t)):
                end = tuple(pos[k]+b*UNIT[ax][k] for k in AX)
                u, v = column(pos, ax), column(end, ax)
                for k in AX:
                    change[k] += b*(u[k]+v[k])
                pos = end
            assert pos == ZERO
            if {i, j} in ({0, 1}, {2, 3}):
                assert change == [s*t*(1 if i < j else -1)*a for a in q]
            else:
                assert not any(change)
            yield i, j, s*t, change


def answer(n, c, k=5):
    root = isqrt(n)
    M, T = n**6, n**12*root
    q = tuple(rnd(Q(a*M, 2**k)) for a in c)
    assert max(map(abs, q)) <= M//8
    loops = list(path_shifts(q))
    assert len(loops) == 48
    cutoff = 16*192*3*(16*T)**3*(n//16)**4
    result = {}
    for meter, p, b in product((0, 15), AX, SIGN):
        delta = 0
        for i, j, orient, shift in loops:
            di = rnd(Q(T*b*shift[i], 2*n*M*M)) if p == j else 0
            dj = rnd(Q(T*b*shift[j], 2*n*M*M)) if p == i else 0
            delta += orient*(di-dj)
        z = Q(b*q[p ^ 1], 2*root)
        assert delta == 4*(-1)**(p+1)*(rnd(z)-rnd(-z))
        d = Q(b*n*n*M*delta, 32*T)
        ok = abs(16*T**3*delta) <= cutoff
        assert ok == (abs(d) <= Q(9, 8*root))
        assert ok == (abs(q[p ^ 1]) < root*(9*n**4+1))
        result[meter, p, b] = d
    assert all(result[a, p, b] == result[0, p, 1] for a, p, b in result)
    return result


def thresholds():
    for n in (64, 256, 1024):
        root = isqrt(n)
        for j in AX:
            for b in SIGN:
                # При первом округлении половины идут вверх также в минусе.
                boundary = 32*root*(9*n**4+1)-16+(b < 0)
                for m in (boundary-1, boundary):
                    c = tuple(Q(b*m*x, n**6) for x in UNIT[j])
                    r = answer(n, c)
                    assert (abs(r[0, j ^ 1, 1]) <= Q(9, 8*root)) == (m < boundary)
        print(f"n={n}: |q| < {root*(9*n**4+1)}. Проверены оба соседних входа, 4 оси, 2 знака.")
    for c, expected in ((Q(1, 2), -Q(1, 8)), (Q(3, 4), -Q(3, 16))):
        d = answer(64, (0, c, 0, 0))[0, 0, 1]
        assert d == expected
        print(f"n=64, c={c} r1, D0={d}, проход={abs(d)<=Q(9,64)}")
    assert abs(answer(64, (0, 0, 0, -4))[0, 2, 1]) == 1
    n = 64
    t9 = 2835*n**17*isqrt(n)
    assert Q(9*8*factorial(9)*8**8*(n//16)**9*n**8, 2*t9) == Q(9,64)
    assert 2*(9**2+2*9*36+2+18) == 1498
    print("Девять направлений. 1498 знаков и тот же допуск 9/64, другая шкала T.")


def direction(w):
    return [sum((x == i+1)-(x == -i-1) for x in w) for i in AX]


def det4(a):
    return sum((-1)**sum(p[i] > p[j] for i, j in combinations(AX, 2))
               * prod(a[i][p[i]] for i in AX) for p in permutations(AX))


def grams():
    for cols in (OLD, NEW):
        ntests = 3*sum(p is not None for p in cols)
        for i, j in combinations(AX, 2):
            ids = [u for u, p in enumerate(cols) if p not in (i, j, None)]
            bases = [(idx, det4([direction(WORDS[a]) for a in idx]))
                     for idx in combinations(ids, 4)]
            good = [(group, d) for group, d in bases if abs(d) == 2]
            assert good
            idx, d = good[0]
            names = ''.join("abcdefuvw"[r] for r in idx)
            if cols == NEW:
                assert len(ids) == 4
            print(f"{ntests}: H{i}{j} {names}, det={d}")


def rank_mod(rows, prime=31):
    a = [row[:] for row in rows]
    d = 0
    for j in AX:
        pivot = next((i for i in range(d, len(a)) if a[i][j] % prime), None)
        if pivot is None:
            continue
        a[d], a[pivot] = a[pivot], a[d]
        inv = pow(a[d][j], -1, prime)
        for i in range(d+1, len(a)):
            scale = a[i][j]*inv
            a[i] = [(x-scale*y) % prime for x, y in zip(a[i], a[d])]
        d += 1
    return d


def phase_patterns():
    # Представители всех совпадений фаз и обратных на 4 осях.
    # Частота 0 и компонента π исключены. Это контроль, классификация дана в тексте.
    z = {k: pow(3, k, 31) for k in range(-4, 5)}
    assert len(set(z.values())) == 9 and 30 not in z.values()
    count = single = split = both = 0
    for t in product(range(-4, 5), repeat=4):
        if not any(t):
            continue
        count += 1
        rows = []
        for x, y in WORDS:
            a, b = abs(x)-1, abs(y)-1
            # Для слов (-i,+j), (-i,-j), (+i,+j) активная строка даёт P_{-x}=P_y.
            if (-1 if x < 0 else 1)*t[a]+(-1 if y < 0 else 1)*t[b] == 0:
                rows.append([0]*4)
                continue
            r = [0]*4
            r[a] = 1 if x < 0 else -z[-t[a]]
            r[b] = -1 if y > 0 else z[-t[b]]
            rows.append(r)
        assert rank_mod(rows) == 4
        defects = 0
        for missing in (6, 7):
            i, j = (v-1 for v in WORDS[missing])
            other = 3-i-j
            sub = rows[:missing]+rows[missing+1:]
            one = sum(x != 0 for x in t) == 1 and (t[i] != 0 or t[j] != 0)
            equal = bool(t[3] and t[i] == t[j] == -t[other] and abs(t[i]) == abs(t[3]))
            assert rank_mod(sub) == 4-int(one or equal)
            if one or equal:
                defects += 1
                if one:
                    single += 1
                    vector = UNIT[i if t[j] else j]
                else:
                    split += 1
                    vector = [-z[-x] if x == t[3] else 1 for x in t[:3]]+[1]
                assert all(sum(x*y for x, y in zip(row, vector)) % 31 == 0 for row in sub), (t, missing, vector, sub)
        if defects == 2:
            both += 1
            assert t[1] and t[0] == t[2] == t[3] == 0
    print(f"Фазовых наборов {count}, на обеих мерках вместе случаев одной оси {single},"
          f" двух фаз {split}, одновременных дефектов {both}.")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Требуется режим Python с проверками assert")
    thresholds()
    grams()
    phase_patterns()
