"""Д18. Только конечные тождества ORDER_DRIFT, без подмены предельных оценок."""
from fractions import Fraction as Q
from itertools import product

AXES = range(4)


def schedule():
    for j in range(8, 129):
        h = Q(1, 4**j)
        period = 2**(j-j//4)
        tags = set()
        total = 0
        for k in range(1, j//4+1):
            length, width = 2**(j+2*k), 2**(j-k)
            assert length % period == width % period == 0
            assert 2**k*width == 2**j and (length*h)**2 <= Q(1, 2**j)
            assert Q(1, length*width) == h/2**k
            for i, a, b in product(AXES, (0, 15), (0, 1)):
                other = int(i == 0)
                assert i != other and 0 in (i, other)
                tag = 16*(k-1)+4*i+2*(a == 15)+b
                assert tag not in tags and tag < period
                tags.add(tag)
                total += Q(1, length*width)
        assert len(tags) == 16*(j//4)
        assert total == 16*h*(1-Q(1, 2**(j//4)))
    print("j=8..128: disjoint starts, both ends aligned, density 16h(1-2^(-floor(j/4))).")


def potential(i, j):
    return (i*i*(j-3)+j*j*(i+2)+71*i*j % 53 - 7*(-1)**((i-j) % 2))


def mixed(x, y):
    # Центр первой диагонали смещён на (1,1) от нижнего угла.
    def central(s):
        return (potential(x+2, y+1+s)+potential(x, y+1-s)
                -2*potential(x+1, y+1))
    return central(1)-central(-1)


def telescoping():
    assert any(mixed(0, y) for y in range(12))
    for x, y, length, width in product((-11, 0, 6), (-13, 2), (2, 8, 32), (4, 16)):
        differences = [[mixed(x+i, y+l) for i in range(0, length, 2)]
                       for l in range(0, width, 2)]
        cost = sum(sum(map(abs, row)) for row in differences)
        error = 0
        start = potential(x+length, y)-potential(x, y)
        for l in range(0, width, 2):
            change = potential(x+length, y+l)-potential(x, y+l)-start
            assert change == sum(map(sum, differences[:l//2]))
            error += length*abs(change)
        assert error <= length*(width//2)*cost
    print("Two diagonal differences telescope on the even subgrid of 36 rectangles.")


def threshold(B, m, r):
    return Q(B*(2*r+1-m), m)


def encoded(B, m, value):
    return tuple(1 if value >= threshold(B, m, r) else -1 for r in range(m))


def comparison():
    for k in range(1, 10):
        m, B = 2**k, 2**(k//4)
        H = Q(1, 2**(4*k+1))
        assert Q(B*B, m)**2 <= Q(1, 2**k)
        for A, Z in product((2, 5, 23), (2, 6, 9)):
            s = (Z-A)/(2*H*(Z+A))
            code = encoded(B, m, s)
            for r, bit in enumerate(code):
                assert (bit == 1) == ((Z-A)*m*H.denominator >=
                                     2*(Z+A)*B*(2*r+1-m)*H.numerator)
        for t in [Q(-1000), Q(0), Q(1000), threshold(B, m, 0),
                  threshold(B, m, m//2), threshold(B, m, m-1), Q(7, 9)]:
            target = min(B, max(-B, t))
            assert abs(Q(B, m)*sum(encoded(B, m, t))-target) <= Q(B, m)
            for delta in (Q(1, m), Q(3, 7)):
                values = [t+Q((r*53+19) % 9-4, m) for r in range(m)]
                changed = sum(1 if val >= threshold(B, m, r) else -1
                              for r, val in enumerate(values))
                D = sum(abs(v-t) for v in values)/m
                assert abs(Q(B, m)*changed-target) <= 5*Q(B, m)+2*delta+2*B*D/delta
    print("Integer endpoint tests, ties, clipped tails and moving thresholds verified.")


def agreement():
    # 2 куба по 4 места, 2 мерки. Различные данные двух линий.
    B, m = 2, 16
    weights = Q(B, m)**2
    for a in range(2):
        data = []
        for b in range(2):
            stream = {}
            for x, i in product(range(8), AXES):
                t = (1-x//4+2*i-b)*Q(1, 4) + (-1)**(a+b+i+x)*(1+a)*Q(1, 2)
                for r, v in enumerate(encoded(B, m, t)):
                    stream[x, i, r] = v
            data.append(stream)
        left, right = data
        ref = (0, 0, 0)
        # Ровно |left|+|right|-1 сохранённых произведений по двум звёздам.
        e = {i: int(v == right[ref]) for i, v in left.items()}
        f = {i: int(v == left[ref]) for i, v in right.items() if i != ref}
        assert len(e)+len(f) == 2*8*4*m-1
        f[ref] = e[ref]
        A, D = {}, {}
        for x, i in product(range(8), AXES):
            A[x, i] = sum(2*e[x, i, r]-1 for r in range(m))
            D[x, i] = sum(2*f[x, i, r]-1 for r in range(m))*(2*e[ref]-1)
        for x, y, i, j in product(range(8), range(8), AXES, AXES):
            assert A[x, i]*D[y, j] == sum(left[x, i, r] for r in range(m))*sum(
                right[y, j, r] for r in range(m))
        nonzero = False
        for i, j in product(AXES, repeat=2):
            def same_shift(i, j):
                return weights*sum(Q(A[x, i], 8)*(D[x, j]-D[4*(x//4)+l, j])/4
                                   for x, l in product(range(8), range(4)))

            def centered(i, j):
                def mean(d, x, i):
                    return Q(sum(d[4*(x//4)+l, i] for l in range(4)), 4)
                return weights*sum((A[x, i]-mean(A, x, i))*(D[x, j]-mean(D, x, j))
                                   for x in range(8))/8
            assert same_shift(i, j) == centered(i, j)
            nonzero |= bool(i != j and centered(i, j)+centered(j, i))
        assert nonzero
    # Проверка знаменателя (9) на свету: скалярный след здесь бесполезен.
    for kappa in (Q(7, 5), Q(2), Q(9, 2)):
        n = (1, 0, Q(3, 5), Q(-4, 5))
        assert n[0]**2 == sum(v*v for v in n[1:])
        trace = sum(x*x for x in n)/kappa
        loss = sum(x*x for x in n)-trace
        assert 1+loss/trace == kappa
    print("Agreement tree recovers all pairs, signed cross-covariances and three null ratios.")


def once():
    for k in range(1, 10):
        m, B = 2**k, 2**(k//4)
        n = m//2
        marks = []
        for r in range(n):
            u = Q(B*(2*r+1), 2*n)
            marks.extend(((u, u+B), (-u-B, -u)))
        values = sorted(x for pair in marks for x in pair)
        assert all(b-a == Q(B, n) for a, b in zip(values, values[1:]))
        for t in (values[:2]+values[n:n+2]+values[-2:]+
                  [Q(i*B, 3) for i in range(-9, 10)]):
            target = max(0, min(abs(t), 2*B-abs(t)))*(1 if t > 0 else -1)
            for shift in (0, 1):
                answers, gap = 0, Q(0)
                for r, (lo, hi) in enumerate(marks):
                    x, y = t+Q(shift*(r % 5-2), m), t-Q(shift*(r % 3-1), m)
                    gap += abs(x-t)+abs(y-t)
                    d = (x >= lo) != (y >= hi)
                    assert d == ((x < lo) != (y < hi))  # Общая инверсия
                    answers += (-1)**r * d
                error = abs(Q(B, n)*answers-target)
                if not shift:
                    assert error <= Q(2*B, n)
                delta = Q(1, n)
                assert error <= 4*Q(B, n)+2*delta+4*B*gap/(2*m*delta)
    for k0 in (1, 7, 25):
        seen = {}
        for j in range(1024, 32769):
            power = (j & -j).bit_length()-1
            k = k0+power
            s = ((j//2**power-1)//2) % 8
            assert 1 <= k <= j//4
            if (k, s) in seen:
                assert j-seen[k, s] == 2**(power+4)
            seen[k, s] = j
        assert all((k0+k, s) in seen for k, s in product(range(10), range(8)))
    print("One comparison per pair: two threshold orders, both signs, all eight assignments.")

if __name__ == "__main__":
    schedule()
    telescoping()
    comparison()
    agreement()
    once()
