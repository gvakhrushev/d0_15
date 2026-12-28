"""Старые варианты, цена двух проходов и границы повторений. Стандартная библиотека."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product
from math import isqrt

AXES = range(4)
ANGLES = list(combinations(AXES, 2))
UNITS = list(product(AXES, repeat=2))
E = tuple(tuple(int(i == j) for j in AXES) for i in AXES)
O = (0,) * 4


def diag(d):
    return tuple(tuple(d[i] * E[i][j] for j in AXES) for i in AXES)


def tr(a):
    return tuple(zip(*a))


def mul(a, b):
    return tuple(tuple(sum(x*y for x, y in zip(row, col)) for col in tr(b)) for row in a)


@lru_cache(None)
def dot(a, b):
    return mul(a, b)


def add(a, b, s=1):
    return tuple(tuple(x+s*y for x, y in zip(r, t)) for r, t in zip(a, b))


def scale(a, q):
    return tuple(tuple(q*x for x in r) for r in a)


def elementary(u, v):
    return tuple(tuple(E[u][i]*E[v][j] for j in AXES) for i in AXES)


def wedge(i, j):
    return add(elementary(j, i), elementary(i, j), -1)


def trace(a, b):
    return sum(a[i][j]*b[j][i] for i, j in UNITS if a[i][j])


def inverse(a):
    rows = [list(map(Q, ai+ei)) for ai, ei in zip(a, E)]
    for i in AXES:
        k = next(k for k in range(i, 4) if rows[k][i])
        rows[i], rows[k] = rows[k], rows[i]
        rows[i] = [y/rows[i][i] for y in rows[i]]
        for j in AXES:
            if i != j and rows[j][i]:
                rows[j] = [x-rows[j][i]*y for x, y in zip(rows[j], rows[i])]
    return tuple(tuple(r[4:]) for r in rows)


def cayley(k):
    return mul(inverse(add(scale(E, 2), k, -1)), add(scale(E, 2), k))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def height(x):
    return x[1]+x[2]+x[3]


ETA = diag((1, -1, -1, -1))
C = (E[0], E[3], E[1], E[2])
D = tuple(diag((1,)+tuple(1 if i == j else -1 for j in range(1, 4))) for i in AXES)
ROT = (E,) + tuple(dot(dot(d, C), d) for d in D[1:])
K = tuple(scale(add(r, tr(r), -1), 2) for r in ROT)
B = tuple(dot(wedge(j, i), ETA) for i, j in ANGLES)
for r, k in zip(ROT, K):
    assert cayley(k) == r and dot(dot(r, r), r) == E


def words(rot):
    for i, j in permutations(AXES, 2):
        for p, q in product((-1, 1), repeat=2):
            x = O
            pts, steps, pref = [x], [], [E]
            for k, s in ((i, p), (j, q), (i, -p), (j, -q)):
                m = rot[k] if s == 1 else tr(rot[k])
                y = tuple(b+s*e for b, e in zip(x, E[k]))
                steps.append((k, s, m, x if s == 1 else y))
                x = y
                pts.append(y)
                pref.append(dot(pref[-1], m))
            assert x == O and diag(tuple(pref[-1][v][v] for v in AXES)) == pref[-1]
            yield i, j, p*q, pts, steps, pref


@lru_cache(None)
def derivatives(m, sign):
    # Числители с множителями 4 и 8.
    a = add(E, m)
    u = tuple(dot(dot(a, b), a) for b in B)
    return (tuple(scale(z, sign) for z in u),
            tuple(tuple(add(dot(dot(x, c), a), dot(dot(y, b), a))
                        for y, c in zip(u, B)) for x, b in zip(u, B)))


def first_order():
    angle, shift = Counter(), Counter()
    for i, j, sign, points, steps, pref in words(ROT):
        J = wedge(i, j)
        for t, (k, s, m, pos) in enumerate(steps):
            suffix = dot(dot(tr(pref[t+1]), pref[-1]), ETA)
            for l, dm in enumerate(derivatives(m, s)[0]):
                # h_ij постоянно по 0j, зависит только от слоя по ij, i,j > 0.
                level = -height(pos) if i*j else None
                angle[k, l, level] += sign*trace(J, dot(dot(pref[t], dm), suffix))
            for v in (t, t+1):
                for a in AXES:
                    shift[a, int(k != 0), int(i*j != 0), height(points[v])] += (
                        sign*s*dot(J, pref[v])[a][k])
    assert not any(angle.values())
    nz = {k: v for k, v in shift.items() if v}
    assert nz == {(a, b, b, s*(1+b)): s*(-8 if not b else 2)
                  for a in (1, 2, 3) for b in (0, 1) for s in (-1, 1)}
    print("first", len(list(words(ROT))), "angular residual", max(map(abs, angle.values())),
          "y spatial layers", sorted((k[1:], v) for k, v in nz.items() if k[0] == 1))


def hessian(rot, d, den):
    """Репер diag(d)/den. Храним матрицу умноженной на 32*16*den**2."""
    h = Counter()
    for i, j, sign, pts, steps, pref in words(rot):
        l, t = sorted(set(AXES)-{i, j})
        H = scale(wedge(i, j), d[l]*d[t])
        dH = {}
        for u, v in UNITS:
            U = elementary(u, v)
            a = add(scale(H, int(u == v)), add(dot(tr(U), H), dot(H, U)), -1)
            if any(any(row) for row in a):
                assert all(x % d[v] == 0 for row in a for x in row)
                dH[u, v] = tuple(tuple(x//d[v] for x in row) for row in a)
        tail = [dot(dot(tr(pre), pref[-1]), ETA) for pre in pref]
        for x, (k, s, m, u) in enumerate(steps):
            dm, ddm = derivatives(m, s)
            for a, A in enumerate(dm):
                left = dot(pref[x], A)
                part = dot(left, tail[x+1])
                for col, dh in dH.items():
                    z = sign*4*den*trace(dh, part)
                    if z:
                        for side in (0, 1):
                            row = side, k, a
                            h[col, row, u] += z
                            h[row, col, sub(O, u)] += z
                for y in range(x, 4):
                    r, eps, n, v = steps[y]
                    middle = dot(tr(pref[x+1]), pref[y])
                    for b, J in enumerate(derivatives(n, eps)[0]):
                        if x == y:
                            p = dot(dot(pref[x], ddm[a][b]), tail[x+1])
                            z = sign*2*trace(H, p)
                        else:
                            p = dot(dot(left, middle), dot(J, tail[y+1]))
                            z = sign*trace(H, p)
                        if z:
                            for side in (0, 1):
                                c1, c2 = (side, k, a), (side, r, b)
                                h[c1, c2, sub(v, u)] += z
                                if x != y:
                                    h[c2, c1, sub(u, v)] += z
    denom = 512*den*den
    out = {k: Q(v, denom) for k, v in h.items() if v}
    assert all(out[j, i, sub(O, x)] == v for (i, j, x), v in out.items())
    rows = Counter()
    for (i, _, _), v in out.items():
        rows[i] += abs(v)
    peak = max(map(abs, out.values()))
    print("H", d, den, "peak", peak, "e", max(rows[i] for i in rows if len(i) == 2),
          "K", max(rows[i] for i in rows if len(i) == 3))
    return out, peak, max(rows.values())


def bounds():
    for a, c in [(9, 107), (11, 113)]:
        _, peak, row = hessian(ROT, (a, 10, 10, 10), 40)
        assert 32*peak == 1 and 80*row == c
    flat, peak, row = hessian((E,)*4, (1,)*4, 1)
    assert 8*peak == 1 and row == 6
    e = 0, 0
    l = ANGLES.index((1, 2))
    assert flat[e, (0, 2, l), E[1]] == Q(1, 8)
    assert not flat.get((e, e, O)) and not flat.get(((0, 2, l), (0, 2, l), O))
    v = [abs(t) for (i, j, _), t in flat.items() if i == e]
    assert v == [Q(1, 8)]*48
    print("flat e00", len(v), "coefficients", v[0], "sum", sum(v))

def round_cell(x, width):
    return Q((x*width + Q(1, 2))//1, width)


def direct(n, base):
    """Секущие на настоящих порогах в узле base*r_1, без применения гессиана."""
    h, m, t = Q(1, n), n**6, n**12*isqrt(n)
    tau = Q(9, 8*isqrt(n))
    g_unit = 288*(16*t)**3*(n//16)**4  # g/(q D_2)
    data = {}
    for b in range(-2, 3):
        f = 1+(base+b)*h/4
        ell = Q(((f**-2+7*(h/4)**2*f**-4)*m)//1, m)
        e = f/4, Q(1, 4), Q(1, 4), Q(1, 4)
        assert all((z*m).denominator == 1 for z in e)
        data[b] = e, ell, f/256
    d, ell, det = data[0]
    signed = (-1, 1)
    changes = {}
    result = Counter()
    for s in signed:
        for k, b, eps in product(AXES, range(6), signed):
            changes[s, k, b, eps] = cayley(scale(add(K[k], B[b], Q(s, m)), eps))
        for a in (0, 1):
            for u in AXES:
                result['y', a, u, s] = 0
            for k in AXES:
                for b in range(6):
                    result['K', a, (k, b), s] = 0
            result['ell', a, (), s] = 0
        for u, v in UNITS:
            result['e', None, (u, v), s] = 0

    def cross(P, i, j, b):
        e, _, vol = data[b]
        return vol*(round_cell(P[i][j]*ETA[j][j]/e[j], t)/e[i]
                    - round_cell(P[j][i]*ETA[i][i]/e[i], t)/e[j])

    for i, j, sign, pts, steps, pref in words(ROT):
        P = pref[-1]
        assert cross(P, i, j, 0) == 0
        # e изменяет лишь начальную точку при y=0. Матрица P диагональна.
        for s, (u, v) in product(signed, UNITS):
            if (u, v) not in ((i, j), (j, i)):
                continue
            inv = add(diag(tuple(1/z for z in d)), elementary(u, v), -Q(s, m)/d[u]/d[v])

            def entry(a, b):
                return sum(inv[a][z]*round_cell(P[z][z]*ETA[z][z]*inv[b][z], t)
                           for z in AXES)
            result['e', None, (u, v), s] += 2*det*sign*(entry(i, j)-entry(j, i))

        shift = [0]*4
        for x, (k, eps, _, u) in enumerate(steps):
            for z in (x, x+1):
                e, unit, _ = data[height(pts[z])]
                for v in AXES:
                    shift[v] += eps*h*unit*e[k]*pref[z][v][k]/(2*ell)
            for s, b in product(signed, range(6)):
                suffix = dot(tr(pref[x+1]), P)
                turn = mul(mul(pref[x], changes[s, k, b, eps]), suffix)
                val = sign*cross(turn, i, j, -height(u))
                for a in (0, 1):
                    result['K', a, (k, b), s] += val
        for s in signed:
            for a in (0, 1):
                result['y', a, j, s] += sign*det*round_cell(s*shift[i]/m/d[j], t)/d[i]
                result['y', a, i, s] -= sign*det*round_cell(s*shift[j]/m/d[i], t)/d[j]

    assert len(result) == 148
    steps = [Q(z)*m*n*n/(32*tau) for z in result.values()]
    assert all((x*g_unit).denominator == 1 for x in steps)
    peak = max(map(abs, steps))
    assert 0 < peak < Q(1, 2)
    print("integer", n, base, len(steps), "max |A-Lg/2|/g", peak)


def pressure(n):
    # Одна повторно изменённая K_{2,12}(x+h r1), секущая по e_00 в x у плоской записи.
    m, t = n**6, n**12*isqrt(n)
    tau = Q(9, 8*isqrt(n))
    for a in (8, 10):
        k = Q(a*n**3*isqrt(n), m)
        z = round_cell(k/(1+k*k/4), t)
        v = n*n*z/8/tau
        assert (v > 1) == (a > 9)
        print("flat pressure", n, a, "passes" if v < 1 else "fails", v)


def blind_pressure():
    n = 256
    m, t = n**6, n**12*isqrt(n)
    tau = Q(9, 8*isqrt(n))
    for a in (4, 5):
        # Два числа получают по r повторов, на двух заявках знак e00 разный.
        r = a*isqrt(isqrt(n**7))//2
        k = Q(r, m)
        z = round_cell(k/(1+k*k/4), t)
        spread = 2*n*n*r*z/8/tau
        assert (spread > 1) == (a > 4)
        print("same b", n, a, "passes" if spread < 1 else "fails", spread)


if __name__ == "__main__":
    first_order()
    bounds()
    for n in (64, 256):
        direct(n, 0)
        direct(n, n//32)
        pressure(n)

    blind_pressure()
