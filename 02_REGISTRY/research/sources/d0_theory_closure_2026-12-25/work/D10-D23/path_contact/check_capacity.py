"""Д18. Разряд после общего стыка и цена одного шага."""
from fractions import Fraction
from itertools import product

def g(i, x):
    shift = 2 * (i % 2)
    if ((x >> shift) & 3) in (1, 2):
        return x ^ (3 << shift)
    return x

for a in (0, 1):
    labels = set()
    for z in product(range(16), repeat=3):
        if (z[1] & 1) != a:
            continue
        start = tuple(g(i, z[(i+1) % 3]) for i in range(3))
        finish = tuple(g((i-1) % 3, start[i-1]) for i in range(3))
        assert finish == z
        u = z[0] & 7
        v = (z[0] >> 3, z[1] >> 1, z[2])
        labels.add((u, v))
    assert len(labels) == 16**3 // 2 == 8 * 256
    assert len({v for _, v in labels}) == 256
    print("bit", a, len(labels), len(labels)**2)

for j in (3, 4, 5):
    n, T = 4**j, 2**(25*j)
    B, q = T//n, n//32
    assert q*T == B * 2**(4*j-5)
    for r, t, b in product(range(q), range(n), (0, B-1)):
        k = 8*T + t*B + b
        assert 8*T <= k < 9*T
        assert divmod(r*T + k - 8*T, B) == (r*n+t, b)
    sheet = (n//16)**2 * 16*T
    ratio = Fraction(q**3 * (q*T-B), sheet)
    assert ratio == Fraction(n*n-32, 65536)
    print("grid", n, q*T//B, ratio)
