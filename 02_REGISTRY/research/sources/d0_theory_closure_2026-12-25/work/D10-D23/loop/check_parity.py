"""Д18. Обе ориентации при точности центра 2/M. Требуется исходный счётчик."""
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha1
from itertools import permutations, product
from math import comb, factorial, isqrt
from pathlib import Path
import sys

import mpmath as mp
import sympy as sp


def issuer():
    relative = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18")
    roots = [Path(sys.argv[1])] if len(sys.argv) > 1 else Path(__file__).resolve().parents
    for root in roots:
        path = root / relative / "check_gr_execution.py"
        if path.is_file():
            data = path.read_bytes()
            digest = sha1(b"blob %d\0" % len(data) + data).hexdigest()
            assert digest == "d29734a6bb7ee96a588e1e70fac14dd075c8d901"
            sys.path.insert(0, str(path.parent))
            import check_gr_execution
            return check_gr_execution
    raise FileNotFoundError("Передайте корень полного дерева первым аргументом")


def v2(x):
    return (x & -x).bit_length() - 1 if x else float("inf")


def advance(j, old, product_next, ys, ks):
    # old = (p_A r_A, d_A, k_A). Оба поперечных угла имеют одно значение.
    product_old, d, k = old
    delta = product_next - product_old
    dn = next(y for y in ys if v2(y * k * delta) != j)
    kn = next(x for x in ks if v2(d * x * delta) != j)
    return product_next, dn, kn


def shift_numerator(m, a, b, long_k, transverse_b, sign):
    # 2 n M² p_A * (tau_w)_l при продольной оси первой, поперечной со знаком +.
    lam = Q(2*m - sign*long_k, 2*m + sign*long_k)
    return 2*m*(b-a) - sign*transverse_b*(b + lam*a)


def conflict():
    # Алгебраический контроль, отдельно от проверок на полях.
    j, n = 2, 16
    m = n**6
    r = p = m+1
    a, b = p*r, (p+4)*r
    old = a, p, 2*m-1
    naive = shift_numerator(m, a, b, 1, 2*m+1, 1)
    # При k_A=2M-1, k_B=2M+1 продольное сопряжение даёт z=0.
    assert (p * naive / (2**(j+1)*a)).denominator == 2
    _, d, k = advance(j, old, b, (p, p+1), (2*m+1, 2*m))
    assert (d, k) == (p+1, 2*m)
    for x, y, D, K, s in ((a, b, p, k, 1), (b, a, d, old[2], -1)):
        value = D * shift_numerator(m, x, y, 1, K, s) / (2**(j+1)*x)
        assert v2(value.denominator) != 1
    print("Conflict: the first candidates hit a half-integer. Both directions repaired.")


iv = mp.iv
iv.dps = 82


def legendre_rule():
    # Изолируем 32 корня производной порядка 32 от (x²-1)^32.
    # Веса получаем интегрированием кардинальных многочленов.
    n, unit = 32, 2**215
    coeff = [0]*(n+1)
    for k in range(n//2, n+1):
        coeff[2*k-n] = (-1)**(n-k)*comb(n, k)*factorial(2*k)//factorial(2*k-n)

    def poly(x):
        return sum(c * x**i * unit**(n-i) for i, c in enumerate(coeff))

    with mp.workdps(95):
        guesses = [int(mp.nint(x*unit)) for x in mp.gauss_quadrature(n, "legendre")[0]]
    last = -unit
    for a in guesses:
        assert last < a-1 and a+1 < unit and poly(a-1)*poly(a+1) < 0
        last = a+1
        x = iv.mpf([a-1, a+1])/unit
        q = [iv.mpf(coeff[-1])]
        for c in reversed(coeff[1:-1]):
            q.append(x*q[-1]+c)
        denom = iv.mpf(0)
        for c in q:
            denom = denom*x+c
        w = sum(2*c/(i+1) for i, c in enumerate(reversed(q)) if i%2 == 0)/denom
        assert w > 0
        yield x, w


def b_pair(t, mode):
    # t=128u-1. mode=1 на переходе, 2 там, где функцию включения берём равной 1.
    x = iv.mpf(3)/4
    if mode == 1:
        x /= 1+iv.exp(1/t-1/(1-t))
    y = x*iv.sin((t-3)/8)
    den = 16*(1+x*x)*(1+y*y)
    return ((1-x*x)*(1-y*y)-4*x*y)/den, 2*(x+y)*(1-x*y)/den


@lru_cache(None)
def rule():
    return tuple(legendre_rule())


def integral(a, b, count, mode):
    # Интеграл пары по u, концы и длины в t двоичные.
    s, t = iv.mpf(0), iv.mpf(0)
    half = (b-a)/(2*count)
    for i in range(count):
        mid = a+(2*i+1)*half
        for x, weight in rule():
            u, v = b_pair(mid+x*half, mode)
            s += weight*u
            t += weight*v
    return s*half/128, t*half/128


def primitive():
    # Переход GAPS при r=1, lambda=1. Два концевых отрезка заменены плато.
    one = iv.mpf(1)
    p = [(1+one/128)/(16*128), iv.mpf(0)]
    panels = [(one/4, 3*one/4, 32, 1), (127*one/128, 3*one, 16, 2)]
    for i in range(3, 8):
        a = one/2**i
        panels.extend(((a, 2*a, 16, 1), (1-2*a, 1-a, 16, 1)))
    for panel in panels:
        for i, x in enumerate(integral(*panel)):
            p[i] += x
    return p


def candidates(x):
    # x уже умножено на M. Сначала рациональное приближение, затем две чётности.
    a = int((16*x).a)
    assert abs(16*x-a) < 2
    pair = (2*(a//32)+1, 2*((a+16)//32))
    assert all(abs(x-b) <= iv.mpf(9)/8 for b in pair)
    return pair


def profile(j, height):
    n = 4**j
    m = n**6
    gamma = iv.sqrt(iv.mpf(3)/2)/16
    base = primitive() if height else None
    data = {}
    # x — номер полушага от u*=1/32. В обоих направлениях есть запас.
    for x in range(-8, 7):
        u = iv.mpf(1)/32 + iv.mpf(x)/(2*n)
        t = 128*u-1
        if height:
            slope = b_pair(t, 2)
            phi = [z+v+iv.mpf([-1, 1])/2**125
                   for z, v in zip(base, integral(iv.mpf(3), t, 1, 2))]
        else:
            slope, phi = (iv.mpf(1)/16, iv.mpf(0)), (u/16, iv.mpf(0))
        exp = iv.exp(gamma*u)
        frame = 2*exp/(1+exp*exp)
        q = -gamma*(exp*exp-1)/(exp*exp+1)
        r = candidates(m*frame)[0]
        fields = []
        for a in range(2):
            p = candidates(m*iv.exp(phi[a]))[0]
            ys = candidates(4*m*slope[a]/frame)
            ks = candidates(m*(q+slope[a])/n)
            fields.append((p, ys, ks))
        data[x] = r, fields
    tables = {}
    for a in range(2):
        variants = []
        # Проверяем все варианты предшественника, результат на пробе от них не зависит.
        r, fields = data[-8]
        p, ys, ks = fields[a]
        for d, k in product(ys, ks):
            old, rows = (p*r, d, k), {}
            for x in range(-6, 7, 2):
                r, fields = data[x]
                p, ys_new, ks_new = fields[a]
                old = advance(j, old, p*r, ys_new, ks_new)
                rows[x] = old[1:]
            variants.append(rows)
        for x in range(-4, 5, 2):
            assert all(rows[x] == variants[0][x] for rows in variants)
            tables[x, a] = variants[0][x]

    def read(point):
        x = point[0]+point[1]
        assert -4 <= x <= 4
        r, fields = data[x]
        result = [0]*74
        result[0:16:5] = [r]*4
        for a, (p, ys, ks) in enumerate(fields):
            d, k = tables[x, a] if x%2 == 0 else (ys[0], ks[0])
            result[64+a] = p
            result[66+4*a:68+4*a] = d, -d
            for pos in (0, 6):
                result[16+24*a+pos] = ks[0]
            for pos in (13, 15, 20, 22):
                result[16+24*a+pos] = k
        return tuple(result)

    return read


def center(recorder, n, read, markers, a):
    # Прямое произведение матриц (Ск21–23), без сокращения по слоям.
    m, scale = n**6, n**12*isqrt(n)
    eye, eta = sp.eye(4), sp.diag(1, -1, -1, -1)
    gen = [sp.Matrix(t.astype(int).tolist()) for t in recorder.scene.old.bases]

    def node(t):
        return read((t, 0, 0, 0))

    r, p = node(0)[0], node(0)[64+a]
    refs = sp.Matrix(node(0)[66+4*a:70+4*a])

    @lru_cache(None)
    def edge(t, i, sign):
        b = sign*int(i < 2)
        end = t+2*b
        k = 16+24*a+6*i
        raw = sum((v*g for v, g in zip(node(t+b)[k:k+6], gen)), sp.zeros(4))
        R = (2*m*eye-sign*raw).inv()*(2*m*eye+sign*raw)
        B = R*sp.Rational(node(end)[64+a], node(t)[64+a])
        shift = sign*(node(t)[0]*eye+node(end)[0]*B)[:, i]/(2*n*m)
        return end, B, shift

    mixed, words, even = {}, [], 0
    for i, j in permutations(range(4), 2):
        for s, t in product((-1, 1), repeat=2):
            x, P, y = 0, eye, sp.zeros(4, 1)
            for axis, sign in ((i, s), (j, t), (i, -s), (j, -t)):
                x, B, v = edge(x, axis, sign)
                P, y = P*B, y+P*v
            assert x == 0
            V = scale*(m*P*eta+y*refs.T)/r
            assert markers[(i, s), (j, t), i] == (j, s*t)
            assert markers[(i, s), (j, t), j] == (i, -s*t)
            w = s*t*(sp.floor(V[i, j]+sp.S.Half)-sp.floor(V[j, i]+sp.S.Half))
            words.append(w)
            if (i < 2) == (j < 2):
                assert w == 0 and V[i, j].q%2 and V[j, i].q%2
                continue
            mu, l, sigma, tau, order = (i, j, s, t, 1) if i < 2 else (j, i, t, s, -1)
            b = node(2*sigma)
            phi_b = b[0]*b[64+a]
            k = node(sigma)[16+24*a+6*mu]
            z = b[16+24*a+6*l+l-1]
            exact = shift_numerator(m, r*p, phi_b, k, z, sigma)
            assert 2*n*m*m*p*y[l] == tau*order*exact
            eps = 1-2*mu
            residue = -eps*sigma*tau*order*refs[0]*z*(phi_b-r*p)/(2*isqrt(n)*r*p)
            assert (V[l, mu]-residue).q%2 and V[mu, l].q%2
            assert v2(int(V[l, mu].q)) != 1
            even += int(V[l, mu].q%2 == 0)
            mixed[l, sigma, tau, order, mu] = w, V[l, mu], V[mu, l]
    assert len(mixed) == 32 and len(words) == 48 and sum(words) == 0 and any(words)
    for coord in product((2, 3), (-1, 1), (-1, 1), (-1, 1)):
        assert all(x == -y for x, y in zip(mixed[coord+(0,)], mixed[coord+(1,)]))
    return even


def main():
    conflict()
    recorder = issuer()
    markers = recorder.late_marker_table()
    j = 8
    n = 4**j
    scale = n**12*isqrt(n)
    bound = 16*192*3*(16*scale)**3*(n//16)**4
    assert Q(bound, 32*(2*scale)**4//n**8) == Q(9, 8*isqrt(n))
    pairs = []
    for height in (0, 1):
        read = profile(j, height)
        d = read((0, 0, 0, 0))[66]
        unit = 2*isqrt(n)
        gap = min(d % unit, (-d) % unit)
        assert gap-Q(9, 8) > 2
        print(f"height={height}: distance of the new d to the old sublattice is {gap} units.")
        even = sum(center(recorder, n, read, markers, a) for a in (0, 1))
        assert even > 0
        rows = recorder.issued_differences(n, read, markers, widths=(n**6, scale))
        assert len(rows) == 74 and all(len(row) == 2 for row in rows)
        assert max(abs(x) for row in rows for x in row) < bound
        pairs.append(rows)
        print(f"n={n}, height={height}: centers within 9/(8M), 2 x 48 words sum to 0.")
        print(f"64 mixed words, {even} even denominators, no half-integers. 148 sides pass.")
    assert pairs[0] != pairs[1]
    print("Signed increments differ. The two central totals and all decisions agree.")


if __name__ == "__main__":
    main()
