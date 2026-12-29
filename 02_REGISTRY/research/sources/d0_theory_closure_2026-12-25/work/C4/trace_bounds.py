"""C4. Точные проверки для TRACE_RU, без вызовов прежних расчётов.

Пример с чередованием смещений v проверяет только тождества и оценки.
В качестве решения волновой строки он не используется.
"""
from fractions import Fraction as F
from functools import lru_cache

AXES = ((1, 0), (0, 1))
EDGES = AXES + ((-1, 0), (0, -1))
INTERVALS = ((F(-7, 16), F(-1, 4)), (F(1, 16), F(1, 4)))


def move(s, e):
    return s[0]+e[0], s[1]+e[1]


def sigma(i):
    return (1, 1, -1, -1)[i % 4]


def D(f, s, r):
    return (f(move(s, AXES[r]))-f(move(s, EDGES[r+2])))*F(1, 2)


def letter(n, s):
    h = F(1, n)
    x, y = h*s[0], h*s[1]
    return 3*x*x+2*x*y+y**3+h*h*sigma(s[0])*sigma(s[1])


def test(n):
    h = F(1, n)
    m = n//2
    nodes = [(i, j) for i in range(-m, m+1) for j in range(-m, m+1)]

    @lru_cache(None)
    def u(s):
        x, y = h*s[0], h*s[1]
        return -x-2*y+(x*y+x*x-y*y)/64

    @lru_cache(None)
    def v(s):
        x, y = h*s[0], h*s[1]
        # Центральный наклон смещения нулевой. Обычный шаг меняет знак.
        return y-x/4+(2*x*y-x*x+y*y)/64+F(3, 4)*h*(-1 if s[1] % 2 else 1)

    @lru_cache(None)
    def beta(s):
        return letter(n, s)

    @lru_cache(None)
    def fine(s):
        return letter(2*n, s)

    @lru_cache(None)
    def slope(f, s, r):
        return D(f, s, r)/h

    def error(s):
        return h*sigma(s[0])

    def defect(s):
        return h*h*sigma(s[0])*sigma(s[1])

    def curl(f, b, s):
        return (D(lambda t: h*slope(f, t, 1)*b(t), s, 0)
                - D(lambda t: h*slope(f, t, 0)*b(t), s, 1))

    data = {}
    mismatch = gap = reversals = d2 = 0
    for s in nodes:
        p, q, w = [(slope(f, s, 0), slope(f, s, 1)) for f in (u, v, beta)]
        J = q[0]*p[1]-q[1]*p[0]
        assert 1 < J < 2 and q[1] > 0 and p[1] < 0
        reversals += int(v(move(s, AXES[1])) < v(s))
        vol = h*h*J
        xm = -curl(v, beta, s)/vol
        xp = curl(u, beta, s)/vol
        ym = (q[0]*w[1]-q[1]*w[0])/J
        yp = (p[1]*w[0]-p[0]*w[1])/J
        R = max(abs(beta(move(s, e))-beta(s))/h for e in EDGES)
        mix = max(abs(slope(f, move(s, e), 1-r % 2)/slope(f, s, 1-r % 2)-1)
                  for r, e in enumerate(EDGES) for f in (u, v))
        assert 0 < mix < F(1, 4)
        assert abs(xm-ym)*J <= mix*R*(abs(q[0])+abs(q[1]))
        assert abs(xp-yp)*J <= mix*R*(abs(p[0])+abs(p[1]))
        mismatch = max(mismatch, abs(xm-ym), abs(xp-yp))
        for r in range(2):
            assert w[r] == p[r]*ym+q[r]*yp
            assert abs(w[r]-p[r]*xm-q[r]*xp) <= 10*mix*R
        # Точная формула с одним из двух соседей, для обеих ориентаций.
        d, sign = sigma(s[0]+1), sigma(s[0])
        neighbor = move(s, (-d*sign, 0))
        a = -curl(v, error, s)/vol
        b = curl(u, error, s)/vol
        assert -J*a == d*slope(v, neighbor, 1)
        assert J*b == d*slope(u, neighbor, 1)
        center = (2*s[0], 2*s[1])
        assert abs(fine(center)-beta(s)) <= 5*h*h/4
        # THRESHOLD (3)–(5). Все веса проверяем в квадрате.
        stretch = max(1, *map(abs, p+q))
        local = stretch*((beta(s)-fine(center))/h)**2
        assert stretch*(defect(s)/h)**2 <= 8*local
        d2 = max(d2, local)
        em, ep = (curl(f, defect, s)**2/vol for f in (v, u))
        data[s] = (q[1], vol*a*a, em), (-p[1], vol*b*b, ep)
        for e in EDGES:
            t = move(center, e)
            edge = (beta(move(s, e))-beta(s))/h
            finer = (fine(move(t, e))-fine(center))/h
            assert abs(edge-finer) <= 5*h/2
            gap = max(gap, abs(edge-finer))
    assert reversals and mismatch and gap

    def strips(f, k):
        selected = []
        for lo, hi in INTERVALS:
            for i in range(-m, m+1):
                for parity in (0, 1):
                    col = [(i, j) for j in range(-m, m+1) if j % 2 == parity]
                    row = [s for s in col if lo <= f(s) <= hi]
                    if not row:
                        continue
                    assert all(t[1] == s[1]+2 for s, t in zip(row, row[1:]))
                    for s in row:
                        assert h*data[s][k][0] <= hi-lo
                        assert all(abs(f(move(s, e))-f(s)) <= hi-lo for e in EDGES)
                    assert sum(h*data[s][k][0] for s in row) <= 2*(hi-lo)
                    selected.extend(row)
        assert len(set(selected)) == len(selected)
        r = sum(hi-lo for lo, hi in INTERVALS)
        mass, W, fourth = [sum(h*h*data[s][k][0]**a for s in selected)
                           for a in (1, 2, 4)]
        energy = sum(data[s][k][1] for s in selected)
        assert mass <= 4*(n+1)*h*r
        assert W**3 <= mass**2*fourth
        assert W <= max(data[s][k][0] for s in selected)*mass
        assert W/8 < energy < 4*W
        local_energy = sum(data[s][k][2] for s in selected)
        assert 0 < local_energy <= 16*d2*r
        return energy/W, local_energy/(d2*r)

    ratios, weighted = zip(strips(v, 0), strips(u, 1))
    print(f'{n:3} {reversals:8} {float(mismatch):14.8f} {str(gap):>11}',
          ' '.join(f'{float(t):12.8f}' for t in (*ratios, *weighted)))


def wave_control(n):
    # Тот же знак при линейных именах, eta=h. Вычисляем полную строку.
    h = F(1, n)
    u = lambda s: -h*(s[0]+2*s[1])
    v = lambda s: h*(s[1]-F(1, 4)*s[0])
    beta = lambda s: h*h*sigma(s[0])

    def curl(f, s):
        return (D(lambda t: D(f, t, 1)*beta(t), s, 0)
                - D(lambda t: D(f, t, 0)*beta(t), s, 1))

    def wedge(f, g, s):
        return D(f, s, 1)*D(g, s, 0)-D(f, s, 0)*D(g, s, 1)

    xm = lambda s: -curl(v, s)/wedge(u, v, s)
    xp = lambda s: curl(u, s)/wedge(u, v, s)
    for s in [(i, 0) for i in range(4)]:
        rho = wedge(v, xp, s)-wedge(u, xm, s)
        assert rho/h**2 == F(8, 3)*sigma(s[0])


if __name__ == '__main__':
    print('  N reversed    max |X-Y|     edge gap   E-/W(v)      E+/W(u)     defect E-    defect E+')
    for size in (16, 32, 64):
        test(size)
        wave_control(size)
    print('defect energies are divided by d_j^2 times total strip width')
    print('sign control at eta=h: |rho|/h^2 = 8/3. Condition 4 fails.')
