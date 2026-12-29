"""Д18. Точные полные приращения на световой записи. См. TOTAL_DRIFT_RU.md."""
from functools import lru_cache
from math import isqrt
from itertools import product

import sympy as sp

from check_parity import issuer, profile as parity

Q = sp.Rational
O = (0, 0, 0, 0)
I = sp.eye(4)
ETA = sp.diag(1, -1, -1, -1)


def direct(rec, n, read, mark):
    """Независимое дифференцирование произведения в Ск21 и целый счёт."""
    m, scale = n**6, n**12*isqrt(n)
    idx = 16 + 24*mark
    basis = [sp.Matrix(a.astype(int).tolist()) for a in rec.scene.old.bases]
    midpoint = rec.move(O, 0, 1)

    @lru_cache(None)
    def edge(x, i, sign, jump):
        z, y = rec.move(x, i, sign), rec.move(x, i, 2*sign)
        at = idx + 6*i
        target = z == midpoint
        coeff = list(read(z)[at:at+6])
        if target:
            assert i == 0
            coeff[0] += jump
        raw = sum((v*b for v, b in zip(coeff, basis)), sp.zeros(4))
        inv = (2*m*I-sign*raw).inv()
        rot = inv*(2*m*I+sign*raw)
        drot = sign*m*inv*basis[0]*(rot+I) if target else sp.zeros(4)
        ratio = Q(read(y)[64+mark], read(x)[64+mark])
        R, dR = rot*ratio, drot*ratio
        step, dstep = sp.eye(5), sp.zeros(5)
        step[:4, :4], dstep[:4, :4] = R, dR
        step[:4, 4] = sign*(read(x)[0]*I+read(y)[0]*R)[:, i]/(2*n*m)
        dstep[:4, 4] = sign*read(y)[0]*dR[:, i]/(2*n*m)
        return y, step, dstep

    slopes = []
    integers = {-1: 0, 0: 0, 1: 0}
    for l, side in product((1, 2, 3), (-1, 1)):
        path = [(0, 1), (l, side), (0, -1), (l, -side)]
        points = [O]
        for i, sign in path:
            points.append(rec.move(points[-1], i, 2*sign))
        assert points[-1] == O
        for start, direction in product(range(4), (-1, 1)):
            x0 = points[start]
            r = Q(read(x0)[0], m)
            y0 = sp.Matrix(read(x0)[66+4*mark:70+4*mark])/m
            inlet = ETA.col_join(y0.T)/r
            for jump in integers:
                x, word, tangent = x0, sp.eye(5), sp.zeros(5)
                for p in range(4):
                    i, sign = path[(start+direction*p-(direction < 0)) % 4]
                    x, g, dg = edge(x, i, sign*direction, jump)
                    if jump == 0:
                        tangent = tangent*g + word*dg
                    word = word*g
                assert x == x0
                val = word[:4, :]*inlet
                a, b = [int(sp.floor(scale*z+Q(1, 2))) for z in (val[0, l], val[l, 0])]
                integers[jump] += side*direction*r**3*(2*scale)**4*(a-b)/scale
                if jump == 0:
                    delta = tangent[:4, :]*inlet
                    slopes.append(side*direction*r**3*(delta[0, l]-delta[l, 0]))
    assert len(slopes) == 48
    return sum(slopes), [integers[z]-integers[0] for z in (-1, 1)]


def local(n, read, mark):
    """Только формула четырёх слоёв в (4)."""
    m = n**6
    row = lambda x: read((x, 0, 0, 0))
    R = lambda i: Q(row(2*i)[0], m)
    F = lambda i: R(i)*row(2*i)[64+mark]/m
    k = lambda i: Q(row(2*i+1)[16+mark*24], m)
    a = lambda i: (2-k(i))/(2+k(i))
    b = lambda i: Q(row(2*i)[66+mark*4], m)*R(i)/4
    d = lambda i: b(i)*R(i)**2
    t = lambda i: sum(Q(row(2*i)[16+mark*24+j], 2*m) for j in (13, 20))
    w = R(0)**2+R(-1)**2-R(1)**2-R(2)**2
    z = -(d(0)+d(1)+(1+2*F(1)/F(2)*a(1))*d(2)
          + (1+2*F(0)/F(-1)/a(-1))*d(-1))/n
    e = 4*(R(0)**2*a(0)*t(1)*(1-b(0)/n)+R(1)**2/a(0)*t(0)*(1+b(1)/n))
    return 4*(w+z+e)/(1-k(0)**2/4), 4*(w+z)/(1-k(0)**2/4)


def integer_test():
    rec = issuer()
    from check_gaps import profile as gaps
    markers = rec.late_marker_table()
    j = 8
    n = 4**j
    m, scale = n**6, n**12*isqrt(n)
    bound = 16*192*3*(16*scale)**3*(n//16)**4
    unit = Q(m*n**3, (2*scale)**4)
    assert bound*unit == 36*isqrt(n)
    assert unit*16*(scale//m)**3 == Q(1, n**21*isqrt(n))
    for name, make in (("GAPS", lambda d: gaps(n, d, 78)), ("PARITY", lambda d: parity(j, d))):
        cuts = []
        for height in (0, 1):
            read = make(height)
            rows = rec.issued_differences(n, read, markers, widths=(m, scale))
            assert len(rows) == 74 and all(len(z) == 2 for z in rows)
            assert max(abs(u) for z in rows for u in z) < bound
            values = []
            for mark in (0, 1):
                exact, steps = direct(rec, n, read, mark)
                test, omitted = local(n, read, mark)
                assert exact == test and exact != omitted
                assert steps == list(rows[16+24*mark])
                assert all(x % (16*(scale//m)**3) == 0 for x in steps)
                for side, z in zip((-1, 1), steps):
                    assert abs(side*z*unit-exact*n**3) < Q(1, n**2)
                values.append(steps[1]*unit)
            cuts.append(values)
            print(name, height, "148 OK, unit steps and 2 x 48 derivatives match;",
                  "D in unit bins", [int(sp.floor(z)) for z in values])
        assert all(abs(a-b) > 100 for a, b in zip(*cuts))
    assert Q(192)*3*Q(1, 16)**2*(1-Q(9, 25)) == Q(36, 25)


def moments():
    """h=x², независимые O(x) приращения. Сравниваем коэффициенты до x⁵."""
    x, r, q, u, b, k = sp.symbols("x r q q1 b k")
    h = x**2
    sites = [-1, 0, 1, 2]
    R = {i: r*(1+2*i*h*q+(u+2*q*q)*(i*h)**2) for i in sites}
    Q0 = {i: q+i*h*u for i in sites}
    B = {i: b+x*y for i, y in zip(sites, sp.symbols("d0:4"))}
    P = {i: q+b+x*y for i, y in zip(sites, sp.symbols("a0:3"))}
    p = {i: B[i]+Q0[i] for i in sites}
    d = {i: B[i]*R[i] for i in sites}
    a, ai = 1-h*(q+b+x*k), 1+h*(q+b+x*k)
    reg = R[-1]+R[0]-R[1]-R[2]
    longitudinal = d[0]+d[1]+(3-4*h*P[1])*d[2]+(3+4*h*P[-1])*d[-1]
    mixed = R[0]*a*p[1]*(1-h*B[0])+R[1]*ai*p[0]*(1+h*B[1])
    total = 4*(reg-h*longitudinal+4*h*mixed)

    def potential(i):
        return ((R[i]-R[i+1])/h*B[i] + P[i]*d[i+1] + P[i-1]*d[i-1] + Q0[i]*d[i])
    main = -12*h*(d[-1]+d[2]-d[0]-d[1])
    drift = 16*h**2*(potential(1)-potential(0))

    def coeff(poly):
        return [sp.expand(sum(t.as_coeff_exponent(x)[0] for t in terms))
                for terms in poly]
    groups = [[] for _ in range(6)]
    for term in (total-main-drift).expand().as_ordered_terms():
        degree = term.as_coeff_exponent(x)[1]
        assert degree >= 0
        if degree < 6:
            groups[degree].append(term)
    assert coeff(groups) == [0]*6
    assert drift.expand().coeff(x, 5) != 0 and main.expand().coeff(x, 3) != 0
    print("h=x^2: symbolic coefficients 0 through 5 cancel, both differences required")


def primitive():
    n = 23
    h = Q(1, n)
    d = [Q((i**3+3*i) % 11, 11) for i in range(n+2)]
    w = [Q((-1)**i*(i+4), n) for i in range(n+1)]
    g = [Q(n if i == 11 else (-1)**i) for i in range(n+1)]
    z = [0, 0]
    for i in range(1, n):
        raw = -12*(d[i-1]+d[i+2]-d[i]-d[i+1])/h**2 + 16*(w[i+1]-w[i])/h + g[i]
        z.append(2*z[-1]-z[-2]+h**2*raw)
    z = [v-i*h*z[n] for i, v in enumerate(z)]
    assert z[0] == z[-1] == 0
    rem = [z[i]+12*(d[i]+d[i+1]) for i in range(n+1)]
    flux = [(rem[i]-rem[i-1])/h-16*w[i] for i in range(1, n+1)]
    assert all((flux[i]-flux[i-1])/h == g[i] for i in range(1, n))
    print("Dirichlet inverse: both endpoints and bounded first difference OK")


if __name__ == "__main__":
    moments()
    primitive()
    integer_test()
