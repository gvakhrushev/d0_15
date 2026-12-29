"""Д18. Расписание без обхода всех предыдущих выпусков."""
from fractions import Fraction as F
from itertools import product


def base(m):
    return 1 << (1 << m)


def chosen(m):
    j, length = base(m), 1 << m
    target = j*j-j
    yield from range(j, j+length+1)
    d = length
    while d < target:
        old = d
        d = min(target, d+max(1, d//4))
        assert old < d <= old+1+old//4
        if old >= 8 and d < target:
            assert 8*d >= 9*old
        yield j+d


def test_gaps():
    small = list(chosen(2))
    assert [v-16 for v in small[:15]] == [*range(9), 10, 12, 15, 18, 22, 27]
    assert small[-1] == 256
    count = 0
    end = 0
    last = None
    for m in range(1, 12):
        j = base(m)
        assert last is None or j == last
        for pos, v in enumerate(chosen(m)):
            if pos <= (1 << m):
                assert v == j+pos
            if last is not None and v > last:
                # Worst inequality in the entire interval [last,v) at u=last.
                l, r = last-j, v-last
                assert 4*r <= 4+l
                # Exponents for s=1 and s=2, multiplied by four.
                for beta in (3, 1):
                    assert -4*l+4*beta*r <= 12-l
            count += max(0, v+2-max(v-1, end))
            end = v+2
            assert count <= 110*v.bit_length()
            last = v
        assert last == base(m+1)
        if m in (2, 4, 6, 9, 11):
            print("log2 of end", last.bit_length()-1,
                  "distinct checks through end+2", count)
    # Direct summation through all the skipped numbers in the first two blocks.
    H = sorted(set(chosen(1)) | set(chosen(2)))
    G = {v+i for v in H for i in range(3)}
    for j in (4, 16):
        for u in range(j, 256):
            v = next(w for w in H if w > u)
            assert all(v+i in G for i in range(3))
            assert 4*(v-u) <= 4+u-j
    # 4^(-1/4) <= 3/4, so the geometric series is <=4.
    assert F(3, 4)**4 >= F(1, 4)
    print("Storage cost: both moments and block boundaries")


def test_switch():
    for u in range(1, 21):
        for v in (2*u, 2*u+1, 3*u+7):
            # Fraction of sites on v-1 which still belonged to u.
            old = F(4**(4*u), 4**(4*(v-1)))
            bound = F(1, 4**(v-1))
            assert (old <= bound**2) == (v > 2*u)
    # Check inclusions at every site on a tiny four-dimensional torus.
    k = 0
    for x in product(range(16), repeat=4):
        belongs = all(i % 4 == 0 for i in x)
        k += belongs
        if belongs:
            assert tuple(i//4 for i in x) in product(range(4), repeat=4)
    assert F(k, 16**4) == F(1, 16**2)
    print("Switch on v=2u+1 allowed in L2 storage, on v=2u forbidden")


def test_capacity_and_return():
    for j in (1, 2, 5, 12):
        n = 4**j
        T = n**12*2**j
        B0 = T//n
        # Full list on each line of a unit cube, both meters and four axes.
        B = B0*8*n**3
        M = 8*n**4*T
        A = F(8*n**4, n*n)
        assert M == n*n*B and A == 8*n*n
        for bias in (F(1, 2), F(1, 4), F(1, 8), F(1, n)):
            D = 4*bias**2*F(M, B)
            assert 1+A <= 9*D/(4*bias**2)
        # Exact forward / backward pair on a constant positive component.
        h = F(1, n)
        P = 1+h
        C = P+1/P-2
        assert C == h*h/P
        assert 8*n*n*C <= 8 and 8*n*n*(C+C) <= 16
    print("Late answer and exact inverse pair: scaling on four grids")


if __name__ == "__main__":
    test_gaps()
    test_switch()
    test_capacity_and_return()
