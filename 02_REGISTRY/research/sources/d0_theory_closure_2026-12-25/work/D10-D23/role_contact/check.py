"""Один вызов и прежний контакт. Точность через целые и рациональные интервалы."""
from fractions import Fraction as Q
from itertools import combinations


# Арифметика в Z[t], t^4+t^2=1, t=sqrt(p).
ZERO = (0, 0, 0, 0)
ONE = (1, 0, 0, 0)
T = (0, 1, 0, 0)


def scale(n, a):
    return tuple(n*x for x in a)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def mul(a, b):
    w = [0]*7
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            w[i+j] += x*y
    for i in range(6, 3, -1):
        w[i-4] += w[i]
        w[i-2] -= w[i]
    return tuple(w[:4])


def power(a, n):
    y = ONE
    for _ in range(n):
        y = mul(a, y)
    return y


P = mul(T, T)
U = scale(-2, power(P, 3))
V = scale(3, power(P, 3))
C = add(ONE, scale(-1, power(P, 6)))


def dot(x, y):
    out = ZERO
    for a, b in zip(x, y):
        out = add(out, mul(a, b))
    return out


def psi():
    w = [scale(2, power(T, 7)), ZERO, ZERO, ZERO]
    for j, k in ((0, 1), (0, 2), (2, 3)):
        for _ in range(4):
            a, b = w[j], w[k]
            w[j] = add(mul(T, a), scale(-1, mul(P, b)))
            w[k] = add(mul(P, a), mul(T, b))
    first = [scale((-1)**i, z) for z in w for i in (0, 1)]
    v = first + [U, V] + [ZERO]*6
    assert dot(first, first) == scale(8, power(P, 7))
    assert dot(v, v) == ONE
    assert sum(a != ZERO for a in v) == 10
    j = add(ONE, scale(-8, power(P, 3)))
    assert mul(v[0], v[0]) == scale(4, mul(power(P, 7), power(j, 4)))
    return v


# Нижний бит знака, далее две оси, в расширении ещё один бит.
def product(q, g):
    x, y = q >> 1, g >> 1
    return q ^ g ^ ((x*y+(x >> 1)*y+(x >> 1)*(y >> 1)) & 1)


def rule(q, n, flip):
    out = []
    for x in range(2*n):
        i, g = divmod(x, n)
        cross = 1 if q < 2 else flip
        shift = 1 if q < 2 else 1-flip
        if n == 16:
            # U(q,1) использует z q^{-1}.
            shift = int(product(q, q) == 0)
        out.append((i ^ cross)*n+product(q ^ (shift*i), g))
    assert sorted(out) == list(range(2*n))
    return out


def image(f, x):
    ans = [None]*len(x)
    for j, y in enumerate(f):
        ans[y] = x[j]
    return ans


def old(flip):
    v = psi()
    ids = range(16)
    permutations = [rule(q, 8, flip) for q in range(8)] + [list(ids)]
    waves = [image(f, v) for f in permutations]
    assert all(dot(waves[8], w) == ZERO for w in waves[:8])
    for a, b in combinations(range(8), 2):
        same = (a ^ b) == 1
        assert dot(waves[a], waves[b]) == (scale(-1, C) if same else ZERO)
    assert all([waves[q][j ^ 1] for j in ids] == waves[q ^ 1] for q in range(8))
    old14 = [(8, i) for i in range(8)] + [(0, i) for i in range(2, 8)]
    order = [2, 4, 6, 3, 5, 7]
    old19 = old14+list(zip(order, order[1:]))
    for tasks in (old14, old19):
        collisions = set()
        for a, b in tasks:
            f, g = permutations[a], permutations[b]
            collisions.update(tuple(sorted((j, g.index(f[j])))) for j in ids)
        target = {(x, y) for x, y in combinations(ids, 2) if (x ^ y) != 1}
        assert collisions == target and len(collisions) == 112
    # Одна тяжёлая ячейка, два знака одного класса, ещё три одиночных.
    # Вероятности в единицах дельты. Достаточно дельта=1/100,
    # поскольку при конфликте всегда сохраняем ответ тяжёлой ячейки.
    support = [0, 2, 3, 4, 8, 12]
    mixture = [0]*16
    for j in support:
        mixture[j] = 1
    mixture[0] = 95
    classes = [sum(mixture[j:j+2]) for j in range(0, 16, 2)]
    assert sum(classes)-max(classes) == 5
    seen = set()
    for a, b in old19:
        f, g = permutations[a], permutations[b]
        relative = [f.index(t) for t in g]
        delta = relative[0] >> 1
        assert delta != 0
        assert all((relative[t] >> 1) == ((t >> 1) ^ delta)
                   and relative[relative[t]] == (t ^ 1) for t in ids)
        seen.add(delta)
        left, right = image(f, mixture), image(g, mixture)
        joint = [(x, y) for x, y in zip(left, right) if x and y]
        assert len(joint) == 2
        assert min(max(joint[i][0], joint[1-i][1]) for i in (0, 1)) == 1
    assert seen == set(range(1, 8))
    print("flip", flip, "outside largest signed pair: 5 delta attainable for all 19 tasks")
    print("flip", flip, "Gram opposite = -c, all other pairs 0, collision edges 112 at 14 and 19")


def extra():
    old_words = [rule(q, 8, 1) for q in range(8)]
    wide = [rule(q, 16, 1) for q in range(16)] + [list(range(32))]
    def embed(x):
        return 16*(x//8)+x%8
    for q, f in enumerate(old_words):
        assert all(wide[q][embed(t)] == embed(f[t]) for t in range(16))
    for t in range(0, 32, 2):
        for a, b in combinations(range(17), 2):
            if (a ^ b) != 1:
                assert not set(wide[a][t:t+2]).intersection(wide[b][t:t+2])
    assert product(2, 4) != product(4, 2) and product(8, 8) == 0
    print("8 classes: every one-pair classical support passes, original subgroup unchanged")


def bounds():
    t = Q(7861513777574232860695585858429589295231220578, 10**46)
    r = t+Q(1, 10**46)
    assert t**4+t**2 < 1 < r**4+r**2
    def enclosure(a):
        return (sum(c*(t if c > 0 else r)**j for j, c in enumerate(a)),
                sum(c*(r if c > 0 else t)**j for j, c in enumerate(a)))
    lo, hi = enclosure(C)
    s0, s1 = Q(329166462426749, 10**15), Q(329166462426750, 10**15)
    assert 0 < s0**2 < 1-hi**2 < 1-lo**2 < s1**2
    assert Q(96675063, 10**9)**2 < (lo+s0-1)**2/8
    assert (hi+s1-1)**2/8 < Q(96675064, 10**9)**2
    assert (lo+s0-1)**2/128 > Q(584129, 10**9)
    assert (lo+s0-1)**2/8 > 32*Q(4, 10**12)
    assert 32*Q(4, 10**12) < Q(1, 16)
    print("joint operator error in (0.096675063,0.096675064), basis error > 0.000584129")
    v = psi()
    mass = [enclosure(mul(x, x)) for x in v]
    assert all(lo > Q(189, 10000)**2 for lo, hi in mass if hi)
    assert mass[0][1] < min(mass[8][0], mass[9][0])
    assert 2*mass[0][0] > Q(171748, 10**6)
    print("classical I vs U1 error > 0.171748, even with rearrangement error > 0.000714")


def switching():
    # Формула (1) с проверкой двух наибольших весов.
    from math import isqrt
    n = 10**30
    a = isqrt(5*n*n)
    lo, hi = Q(a-n, 2*n), Q(a+1-n, 2*n)
    assert 0 < lo**2+lo < 1 < hi**2+hi
    def err(m):
        return (1-m)/(1+14*m)
    assert err(13*hi**6) > Q(247282498, 10**10)
    assert err(13*lo**6) < Q(247282499, 10**10)
    assert Q(189, 10**4)**2 / 15 > Q(238, 10**7)
    v = psi()
    assert add(mul(v[8],v[8]),mul(v[9],v[9])) == scale(13,power(P,6))
    assert all(v[i] == scale(-1,v[i+1]) for i in (0,2,4,6))
    assert 4*hi**7 < 4*lo**6
    assert 3*lo**2 + lo**3 > 1
    assert hi+2*hi**4+hi**8 < 1+lo**7
    assert lo**4 > hi**7
    for code in (("A","BAA","BB"), ("A",)):
        assert all(not a.startswith(b) for a in code for b in code if a != b)
    assert [len(w)+w.count("B") for w in ("A","BAA","BB","A")] == [1,4,4,1]
    # U*U=I, credits d,d+7, relative gross lengths c-d.
    cols = ((P,T), (scale(-1,T),P))
    for i,x in enumerate(cols):
        for j,y in enumerate(cols):
            assert dot(x,y) == (ONE if i==j else ZERO)
            cost = ((1,4),(4,8))[i][j]
            assert mul(x[j],x[j]) == power(P,2*cost-7*i-7*j)
    print("one switched effect: error > 0.0247282498 (two names), > 0.0000238 (nine)")
    print("whole-code bound passes the two mixed arrows, literal address bound fails")


if __name__ == "__main__":
    old(0)
    old(1)
    extra()
    bounds()
    switching()
