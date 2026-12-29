"""Д18. Одна петля, проверка S и восстановление положительного множителя."""
from collections import deque
from functools import lru_cache
from itertools import permutations, product
from math import isqrt

from sympy import Matrix, Rational as Q, expand, symbols, zeros

from check_loop import I, eta, axis, cayley, norm
from check_one_level import design, step, tile

O = (0,)*4
signed = tuple(range(1, 5))+tuple(range(-4, 0))
pairs = [(a, b) for a, b in permutations(signed, 2) if abs(a) != abs(b)]
assert len(pairs) == 48


def r(k):
    return (1 if k > 0 else -1)*I[:, abs(k)-1]


def Y(shift):
    total = zeros(4, 1)
    for a, b in pairs:
        u, v = r(a), r(b)
        J = v*u.T-u*v.T
        total -= J*shift(a, b)/16
    return total


def check_y():
    sites = sorted({O, *(step(O, a) for a in signed),
                    *(step(O, a, b) for a, b in pairs)})
    L = dict(zip(sites, symbols(f"l0:{len(sites)}")))
    def signal(a, b):
        u, v = r(a), r(b)
        return ((u-v)*L[O] + (u+v)*(L[step(O, a)]-L[step(O, b)])
                +(v-u)*L[step(O, a, b)])
    y = Y(signal)
    for j in range(1, 5):
        def trans(z):
            return sum(2*L[z]+L[step(z, i)]+L[step(z, -i)]
                       for i in range(1, 5) if i != j)/4
        z = (trans(step(O, j))-trans(step(O, -j)))/2
        assert expand(y[j-1]-z) == 0
    print("Y: exact signed sum on", len(sites), "independent scalar sites")


def frequencies():
    # Номер k означает exp(2πik/16). Проверяем все 65536 наборов.
    missing = []
    for x in product(range(16), repeat=4):
        enough = [any(j != i and
                      ((x[i]+x[j]) % 16 or (x[i]-x[j]) % 16)
                      for j in axis) for i in axis]
        if not all(enough):
            missing.append(x)
        t = tuple((4*i) % 16 for i in x)
        for i in axis:
            if t[i] != 0:
                assert x[i] not in (0, 8)
                if all(x[j] == 8 for j in axis if j != i):
                    # На втором переходе фазы осей j ненулевые и не π.
                    assert all(s not in (0, 8) for s in range(16) if 4*s % 16 == 8)
    assert missing == [O, (8,)*4]
    assert set(i*4 % 16 for i in missing[1]) == {0}
    print("two orders: only unit and common minus missed on order 16")


def paths():
    # Локальное перечисление всех квадратов с одной вершиной z.
    def neighbors(z):
        for a, b in pairs:
            origins = (z, step(z, -a), step(z, -a, -b), step(z, -b))
            for i, p in enumerate(origins):
                if design[tile(p)] != (a, b):
                    continue
                corner = (p, step(p, a), step(p, a, b), step(p, b))
                yield corner[(i+2) % 4], (p, i)
    words = {O: []}
    fifo = deque([O])
    want = {step(O, a, b) for a, b in pairs}
    while want:
        z = fifo.popleft()
        assert len(words[z]) < 8
        for v, hop in neighbors(z):
            if v not in words:
                words[v] = words[z]+[hop]
                want.discard(v)
                fifo.append(v)
    return {step(O, a, b): words[step(O, a, b)] for a, b in pairs}


def compute(n, kink, routes):
    h, M, T = Q(1, n), n**6, n**12*isqrt(n)
    p = Matrix([1, -1, 2, 1])/4 if not kink else zeros(4, 1)
    def L(z):
        if kink:
            return 1+h*abs(z[1])
        return 1+h*Matrix(z).dot(p)
    def unit(i):
        v = r(i)
        k = h*(v*p.T-eta*p*v.T*eta)
        assert k.T*eta+eta*k == zeros(4)
        return cayley(tuple(k), 1)
    D = {i: unit(i) for i in signed}
    assert all(D[i]*D[-i] == I and D[i].det() == 1 for i in signed)
    assert kink or D[1]*D[2] != D[2]*D[1]

    @lru_cache(None)
    def prefixes(a, b):
        items = [I]
        for s in (a, b, -a, -b):
            items.append(items[-1]*D[s])
        return items

    def signal(x, a, b, flat=False):
        u, v = r(a), r(b)
        _, A, B, C, H = prefixes(a, b)
        L1, L2, L3 = ((1, 1, 1) if flat else
                      tuple(L(z)/L(x) for z in
                            (step(x, a), step(x, a, b), step(x, b))))
        return (u-H*v + A*(u+v)*L1+B*(v-u)*L2-C*(u+v)*L3)

    @lru_cache(None)
    def measured(x):
        # Один центральный столбец и версия y; ρ=0, e=I.
        a, b = design[tile(x)]
        u, v = r(a), r(b)
        _, A, B, C, H = prefixes(a, b)
        base = H*eta*I[:, abs(b)-1]
        def rounded(v):
            assert norm(v) < 8
            return v.applyfunc(lambda q: Q((T*q+Q(1, 2))//1, T))
        right = base+h*signal(x, a, b)/(2*M)
        b_data = 2*M*(rounded(right)-rounded(base))/h
        assert norm(b_data-signal(x, a, b)) <= 2*M/(T*h)
        return b_data+(H-I)*v-(A-I)*(u+v)-(B-I)*(v-u)+(C-I)*(u+v)

    def diag(x, i):
        a, b = design[tile(x)]
        u, v = r(a), r(b)
        return (v-u, -u-v, u-v, u+v)[i].dot(measured(x))/2

    value = {x: 1+sum(diag(*hop) for hop in hops) for x, hops in routes.items()}
    errors = []
    for a, b in pairs:
        x, z = step(O, a, b), step(O, -b, -a)
        A, B = D[a]*D[b], D[-b]*D[-a]
        true = L(x)*A+L(z)*B-2*I
        obs = value[x]*A+value[z]*B-2*I
        errors.append(norm(obs-true))
        if kink:
            assert true == (2*h*I if 2 in (abs(a), abs(b)) else zeros(4))
        else:
            assert norm(true) <= 32*h*h
    assert max(errors) <= 64*h*h
    if kink:
        # У разных квадратов в (2) стоят разные истинные знаменатели L_x.
        assert 0 < max(errors) < h/4
        assert abs(value[(0, 1, 1, 0)]+value[(0, -1, -1, 0)]-2) > 3*h/2
        assert Y(lambda a,b: signal(step(O, 2), a, b)) == 3*h*r(2)/(1+h)
        assert all(D[i] == I for i in signed)
    else:
        assert norm(Y(lambda a,b: signal(O, a, b))) < 32*h*h
        assert norm(-Y(lambda a,b: signal(O, a, b, True))/3-h*p) < 32*h*h
    print("n", n, "kink" if kink else "smooth", len(errors), "S, used squares",
          measured.cache_info().currsize, "max error/h² rounded up",
          -((-max(errors)/h**2)//1))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("checks require assertions")
    check_y()
    frequencies()
    routes = paths()
    for n in (256, 1024):
        for kink in (False, True):
            compute(n, kink, routes)
