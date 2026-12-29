"""Точные конечные проверки к NAME_BIT_RU.md, без внешних пакетов."""

from fractions import Fraction as F
from math import comb, isqrt, prod


def weight(x):
    return bin(x).count('1')


def multiply(a, b):
    return tuple(tuple(sum(x*y for x, y in zip(row, col))
                       for col in zip(*b)) for row in a)


def scale(c, a):
    return tuple(tuple(c*x for x in row) for row in a)


def add(*matrices):
    return tuple(tuple(map(sum, zip(*rows))) for rows in zip(*matrices))


def trace(a):
    return sum(row[i] for i, row in enumerate(a))


I = ((1, 0), (0, 1))
Z = ((1, 0), (0, -1))
X = ((0, 1), (1, 0))


def check_reading(states, inverse_sqrt, questions, multiplier=1):
    """Проверяет совместную таблицу и сравнение ошибок (3),(4)."""
    m = len(questions)
    size = len(states)
    assert size == 1 << m
    assert all(trace(a) == 1 and multiply(a, a) == a for a in states)
    assert all(multiply(q, q) == I for q in questions)
    weights = [scale(F(1, size), a) for a in states]
    effects = [scale(multiplier, multiply(inverse_sqrt, multiply(w, inverse_sqrt)))
               for w in weights]
    assert add(*effects) == I
    pairs = {(u, v): trace(multiply(a, b))
             for u, a in enumerate(weights) for v, b in enumerate(effects)}
    assert all(t == pairs[v, u] and t >= 0 for (u, v), t in pairs.items())
    assert all(sum(pairs[u, v] for v in range(size)) == F(1, size)
               for u in range(size))
    errors = []
    for i, q in enumerate(questions):
        signed = sum((-1)**((u >> i) & 1)*trace(multiply(a, q))
                     for u, a in enumerate(weights))
        error = (1-signed)/2
        errors.append(error)
        pgm_error = sum(t for (u, v), t in pairs.items() if ((u ^ v) >> i) & 1)
        assert pgm_error <= 2*error*(1-error)
    p = [sum(t for (u, v), t in pairs.items() if weight(u ^ v) == i)
         for i in range(m+1)]
    mean = sum(i*mass for i, mass in enumerate(p))
    e = sum(errors)/m
    assert mean <= 2*m*e*(1-e)
    for i in range(1, 17):
        s = F(i, 16)
        x = s/(1+s)
        moment = sum((-s)**k * mass for k, mass in enumerate(p))
        assert 0 <= moment <= p[0]-s*p[1]+s*s*(1-p[0]-p[1])
        assert p[0] >= x*(2-x-mean) >= x*(2-x-2*m*e*(1-e))
    return errors, p


def check_quantum():
    assert multiply(Z, X) != multiply(X, Z)
    states = [scale(F(1, 2), add(I, scale((-1)**(u & 1)*F(3, 5), Z),
                                 scale((-1)**(u >> 1)*F(4, 5), X)))
              for u in range(4)]
    # При rho=I/2 две иррациональные половины дают точный множитель 2.
    assert scale(F(1, 4), add(*states)) == scale(F(1, 2), I)
    diagonal = sum(trace(multiply(a, a))/8 for a in states)
    assert diagonal == F(1, 2)
    # E_u = rho_u/2. Для функции проверки выносим множитель за матрицу.
    errors, p = check_reading(states, I, (Z, X), multiplier=2)
    assert errors == [F(1, 5), F(1, 10)]
    assert p == [F(1, 2), F(1, 2), 0]
    assert p[0] < 1-sum(errors)
    # Вторая проверка имеет нецентральную среднюю матрицу.
    states = [scale(F(1, 25), ((16, s*12), (s*12, 9))) for s in [1, -1]]
    errors, p = check_reading(states, ((F(5, 4), 0), (0, F(5, 3))), (X,))
    assert errors == [F(1, 50)] and p[1] == F(1, 50) < F(49, 1250)
    print("При общем чтении p0=1/2 < 7/10, во втором примере 1/50 < 49/1250")


def check_radius_one():
    k, width = 4, 15
    centres = set()
    errors = 0
    for u in range(1 << width):
        syndrome = 0
        for i in range(width):
            if (u >> i) & 1:
                syndrome ^= i+1
        v = u ^ (1 << (syndrome-1)) if syndrome else u
        errors += weight(u ^ v)
        centres.add(v)
    assert len(centres) == 1 << (width-k)
    assert F(errors, 1 << width) == 1-F(1, 1 << k)
    print("При радиусе 1 получены 32768 имён, 2048 состояний, m e=15/16")


def volume(width, radius):
    return sum(comb(width, i) for i in range(radius+1))


def check_physical_counts():
    # Сравниваем H_2(1/q) с 4/27 посредством целых степеней.
    for divisor, higher in [(40, True), (64, False)]:
        left = divisor**(27*divisor)
        right = (divisor-1)**(27*(divisor-1)) << (4*divisor)
        assert (left > right if higher else left < right)
    for j in (24, 32, 64):
        n = 4**j
        threshold = 2**(25*j)
        budget = threshold//n
        width = 27*j-5
        count = (n//32)*threshold
        assert count == 2**width == budget*2**(4*j-5)
        assert budget*volume(width, width//40) > count*(width+1)
        q = n//32
        lines = 8*q**3
        d = 2*j
        k = isqrt(d)
        heavy = lines >> (d-k)
        assert heavy << (d-k) == lines and 32*budget <= threshold
        occupied = q*32*budget
        assert occupied == (1 << d)*budget
        total_names = occupied*heavy + budget*(lines-heavy)
        total_capacity = budget*((heavy << (d-k)) + lines-heavy)
        assert total_capacity <= 2*lines*budget
        assert total_names >= (1 << k)*lines*budget
    print("Для qT имён H(1/64) < 4/27 < H(1/40), покрытие при j=24,32,64")


def check_reversible():
    width = 8
    mask = (1 << width)-1
    images = [u ^ (mask if weight(u) & 1 else 0)
              for u in range(1 << width)]
    assert all(images[v] == u for u, v in enumerate(images))
    distance = min(weight(u)+weight(images[u]) for u in range(1, 1 << width))
    assert distance == 4 and 5*distance >= width
    assert 32*50**5 < 31*9**9
    e = F(1, 20)
    assert 1-20*e*(1-e) == F(1, 20)
    # В (9) при r=1/4, e=1/8 годится k=t=16.
    k, m = 16, 17
    assert 4**(4*k) < 3**(3*k)*2**(4*(k-3))
    independent = prod(2**m-2**i for i in range(k))
    assert (1 << (2*k*m))*volume(k*m, k*m//4)**k < independent**k
    assert (1-2*F(1, 8)*F(7, 8)/F(1, 4))/(1 << k) == F(1, 524288)
    print("У двух записей расстояние 4 из 16, оценка (9) при e=1/8 положительна")


if __name__ == "__main__":
    check_quantum()
    check_radius_one()
    check_physical_counts()
    check_reversible()
