"""Д19. Проверка FORM_TANGENT."""
from fractions import Fraction as F
from itertools import permutations, product

def shift(x, i, n=1):
    return tuple(a + (n if k == i else 0) for k, a in enumerate(x))

def coarse(x):
    i, j, k = x
    return F((11*i*i + 7*j + 13*k**3 + i*j*k + i*i*j**3) % 101)

def fine(x):
    base = tuple(a//2 for a in x)
    odds = [i for i in range(3) if x[i] % 2]
    if len(odds) != 1:
        return coarse(tuple(3*a+1 for a in x))
    i, = odds
    a, b = base[(i+1)%3], base[(i+2)%3]
    return (coarse(base) + coarse(shift(base, i)))/2 + (a**3 + a*b**2 + i)

def central(f, x, i):
    return (f(shift(x, i))-f(shift(x, i, -1)))/2

def stencil(f, x, i, j):
    return sum(f(shift(x, i, n))-f(shift(x, j, n)) for n in (-1, 1))

def mixed(f, x, i, j):
    return f(shift(shift(x, i), j)) - f(shift(x, i)) - f(shift(x, j)) + f(x)

def double(x):
    return tuple(2*a for a in x)

nonzero = False
for i, j, r in permutations(range(3)):
    def a(x, k):
        return central(coarse, x, k)
    def d(x):
        def sample(n):
            y = shift(shift(double(x), i, n), j, n)
            return 2*(central(fine, y, i)-central(fine, y, j))
        return sample(1)-sample(-1)
    def D(x):
        return stencil(coarse, x, i, j)
    def D2(x):
        return 2*stencil(fine, double(x), i, j)
    for x in product(range(-2,3), repeat=3):
        assert all(2*central(fine, double(x), k) == a(x,k) for k in range(3))
        c = mixed(D,x,i,j)
        assert c == mixed(D2,x,i,j) == mixed(d,x,i,j)
        nonzero |= bool(c)
        for k in (i,j,r):
            assert stencil(lambda z: a(z,k),x,i,j) == central(D,x,k)
            def v(z):
                return a(shift(z,i),k)-a(shift(z,j,-1),k)
            assert v(x)-v(shift(shift(x,i,-1),j)) == central(D,x,k)
    def atom(x):
        return F(int(not any(x)))
    def line(m):
        return shift(shift((0,0,0), i, -1-m), j, m)
    assert sum(central(atom,line(m),i) for m in range(-7,8)) == F(1,2)
assert nonzero
print("two meshes, mixed differences, diagonal factor and isolated atom OK")
