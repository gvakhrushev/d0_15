"""TRACE_RU, ROTATING_RU. Integer prices, exact filters, analytic enclosures."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import factorial, isqrt

import sympy as s

from check_anti import MARKERS, R, SIGNS, WORDS
from check_null_front import compare, nearest, predicate, series, transport, unit


def identities():
    t, u = s.symbols("t u", nonzero=True)
    assert s.Matrix([[1, t], [u, 1]]).det() == 1-t*u
    for a in product(SIGNS, repeat=4):
        mat = s.zeros(12, 4)
        for k, (i, j) in enumerate(permutations(R, 2)):
            mat[k, i] = a[i]*a[j]-1
            mat[k, j] = a[i]*mat[k, i]
        assert mat.rank() == (0 if len(set(a)) == 1 else 4)
    assert [sum(j**i for i in R) for j in (1, -1)] == [4, 0]
    phases = s.symbols("z:4")
    for i, j in permutations(R, 2):
        P = [(1+x)/2 for x in phases]
        lhs = (phases[i]-1)*s.prod(P)
        rhs = phases[i]*s.prod(P[k] for k in R if k not in (i, j))
        rhs *= (phases[i]-1/phases[i])*P[j]/2
        assert s.cancel(lhs-rhs) == 0
    print("16 corners, two zeros. Four children have sums 4 and 0 at the zeros.")
    print("D_i P_j to Delta_i P: all twelve exact filter identities.")
    D = s.Matrix(4, 4, lambda i, j: s.Symbol("d%d%d" % (min(i, j), max(i, j))))
    z, y = (s.Matrix(s.symbols(v+":4")) for v in ("z", "y"))
    X = [unit[:, j]*z.T-z*unit[j, :] for j in R]
    K = sum((X[i]*D*X[j]-X[j]*D*X[i])[i, j]
            +(X[j]*D)[j, i]*y[i]-(X[j]*D)[i, i]*y[j]
            for i, j in product(R, repeat=2))
    assert s.expand(K+6*z.dot(D*z)-3*z.dot(D*y)) == 0
    assert s.expand(K.subs(dict(zip(y, 4*z)))-6*z.dot(D*z)) == 0
    frame = s.Matrix([[1, 2, 0, 1], [0, 1, 0, 2], [0, 0, 1, 1], [0, 0, 0, 1]])
    g = frame.T*s.diag(1, -1, -1, -1)*frame
    G = g.inv()
    for i in R:
        gamma = s.Matrix(4, 4, lambda k, j:
                         sum(G[k, l]*(g[l, j]*z[i]+g[l, i]*z[j]-g[i, j]*z[l])/2
                             for l in R))
        assert (2*gamma-unit[:, i]*z.T+G*z*g[i, :]-z[i]*unit).expand().is_zero_matrix
    print("Volume cancels in U. Ten probes give -6 zDz + 3 zDy, hence +6 zDz for y=4z.")


def null_filter():
    # C2 §1(2–3) on the u-axis. W includes a half-angle cosine.
    b, c, W, T, Y = s.symbols("b c W T Y")
    g = s.diag(0, 0, -b**2, -b**2)
    g[0, 1] = g[1, 0] = 1
    X = [(W if j == 0 else T)*(unit[:, j]*unit[1, :]-unit[:, 1]*unit[j, :]) for j in R]
    y = 4*Y*unit[:, 1]
    rows = {}
    for i in R:
        for j in R:
            for l in range(j+1, 4):
                B = unit[:, j]*unit[l, :]-unit[:, l]*unit[j, :]
                M = B*g
                f = sum(2*(M*X[q]-X[q]*g*B)[i, q] for q in R if q != i)
                for q in R:
                    f += (2*c**2-1 if q == 0 else 1)*(M[i, q]*y[q]-M[q, q]*y[i])
                    if i == q == 0:
                        f -= (1-c**2)*(M[i, i]*y[q]-M[q, i]*y[i])
                rows[i, j, l] = s.expand(f)
    want = {(1, 0, 1): 4*(T-(2*c*c-1)*Y),
            (2, 0, 2): 2*(T+W-2*Y), (3, 0, 3): 2*(T+W-2*Y)}
    assert len(rows) == 24
    assert all(s.expand(expr-want.get(key, 0)) == 0 for key, expr in rows.items())
    r = 1-c*c
    filt = {T: (1-2*r)*Y, W: (1-r)*(1+3*r)*Y}
    assert [s.expand(a.subs(filt)) for a in want.values()] == [0]+[s.expand(-6*r**2*Y)]*2
    print("One meter, 24 angular slots: 21 zero and three filter residuals 0, -6r^2 Y, -6r^2 Y.")


A = Q(3, 4)
AMPL = Q(1, 4)
MEAN = Q(3, 5)
assert 1+A*A == (2/(1+MEAN))**2
ORDER = 192
PRECISION = 2**170


@lru_cache(None)
def middle_amplitude():
    # F=(sin x+sin 2x)/2. Coefficients of 16*(1-F^2).
    B = 2**240
    poly = [0]*9
    poly[4] = 16
    for i, j in product((-2, -1, 1, 2), repeat=2):
        poly[4+i+j] += 1 if i*j > 0 else -1
    assert sum(poly) == 16 and poly[4] == 12
    power, moments = [1], []
    for degree in range(513):
        m = power[4*degree]
        assert 0 <= m <= 16**degree
        moments.append((m*B) >> (4*degree))
        if degree == 512:
            break
        new = [0]*(len(power)+8)
        for j, b in enumerate(poly):
            if b:
                for i, x in enumerate(power):
                    new[i+j] += x*b
        power = new
    assert Q(9, 13)**513 + Q(3000, B) < Q(1, 2**225)

    def sign(a):
        t = a*a/(1+a*a)
        val = 0
        for c in reversed(moments):
            val = c+(val*t.numerator)//t.denominator
        low = (val*(t.denominator-t.numerator))//t.denominator
        # Compare E[1/(1+A^2 F^2)] to 4/5. Every rounding was downward.
        if 5*low > 4*B:
            return 1
        assert 5*(low+(B >> 225)) < 4*B
        return -1

    left, right = Q(1), Q(3, 2)
    assert sign(left) == 1 and sign(right) == -1
    for _ in range(192):
        mid = (left+right)/2
        if sign(mid) == 1:
            left = mid
        else:
            right = mid
    assert right-left < Q(1, 2**192)
    return (left+right)/2


@lru_cache(None)
def coefficients(middle):
    # Use z=4t. The sum of absolute coefficients of i*A*F(z/4) is <3/5.
    # All coefficients have phase i^k. Fixed-point rounding is downwards.
    scale = 2**240
    amp = middle_amplitude() if middle else A
    a = [scale]
    odd = {}
    for j in range(1, ORDER+1, 2):
        factor = Q(1+2**j, 2) if middle else Q(1)
        odd[j] = (scale*amp*factor)//(4**j*factorial(j))
    assert 5*sum(odd.values()) < 3*scale
    for k in range(1, ORDER+1):
        a.append(sum(odd[j]*a[k-j] for j in range(1, k+1, 2))//scale)
    return [Q(1)]+[Q(2*(-1)**(j//2)*a[j], scale) for j in range(1, ORDER+1)]


@lru_cache(None)
def wave(k, u, middle):
    t = 4*k*u
    assert abs(t) <= Q(1, 2) and k >= 1, (k, u)
    # Reciprocal norm <=5/2. Tail, amplitude, recurrence and projection
    # together give absolute error below 2^-168 for both outputs.
    value, integral = [Q(0), Q(0)], [Q(0), Q(0)]
    power = Q(1)
    for j, coeff in enumerate(coefficients(middle)):
        add = AMPL*power*coeff
        value[j % 2] += add
        integral[j % 2] += u*add/(j+1)
        power *= t

    def project(v):
        return tuple(Q(nearest(PRECISION*x), PRECISION) for x in v)
    return project(value), project(integral)


def issue(m, val):
    err = Q(1, 2**155)
    x = nearest(m*(val-err))
    assert x == nearest(m*(val+err))
    return x


def issue_exp(m, val):
    assert abs(val) <= Q(1, 4)
    approx = sum((val**i/factorial(i) for i in range(30)), Q(0))
    assert 2*abs(val)**30/factorial(30) < Q(1, 2**160)
    return issue(m, approx)


def reader(n, k, center, correct=True, middle=False):
    freq = k if middle else 2*k
    m = n**6

    @lru_cache(None)
    def slope(j):
        return wave(freq, Q(j, n), middle)[0]

    @lru_cache(None)
    def radius(j):
        return series(m, -3*AMPL**2*Q(j*j, 2*n*n), 2)

    @lru_cache(None)
    def read(x):
        j = center+x[0]//2
        data = [0]*74
        data[0:2] = m, m//2
        data[4:6] = -m, m//2
        data[10] = data[15] = radius(j)
        for a in (0, 1):
            lo = 16+24*a
            val = slope(j)[a]
            data[64+a] = issue_exp(m, wave(freq, Q(j, n), middle)[1][a])
            data[66+4*a:68+4*a] = (issue(m, 2*val),)*2
            def correction(r):
                return slope(r+1)[a]+slope(r-1)[a]-2*slope(r)[a]
            long = (val+slope(j+1)[a])/2
            trans = val
            if correct:
                long -= 3*(correction(j)+correction(j+1))/8
                trans += correction(j)/2
            data[lo] = issue(m, -long/n)
            value = (Q(radius(j+1)-radius(j-1), 2*m)+trans*Q(radius(j), m*n))/2
            for r in (2, 3):
                pos = lo+6*r+r-1
                data[pos], data[pos+2] = issue(m, value), issue(m, -value)
        assert all(type(z) is int and abs(z)+1 < 8*m for z in data)
        return tuple(data)
    return read



def check_level(n):
    k = isqrt(n)//8
    worst = s.S.Zero
    for middle in (False, True):
        for j in (0, n//(64*k)):
            read = reader(n, k, j, True, middle)
            rows = compare(n, MARKERS, read)
            assert predicate(n, rows) == [set(), set()]
            worst = max(worst, max(abs(v) for row in rows for v in row))
            first = transport(n, read)
            child = transport(4*n, reader(4*n, k, 4*j, True, middle))
            end = transport(4*n, reader(4*n, k, 4*j, True, False))
            for a in (0, 1):
                for i, u, l, v in WORDS:
                    diff = first(a, ((i, u), (l, v)))+first(a, ((l, -v), (i, -u)))-2*unit
                    assert n*n*max(map(abs, diff)) < 2*k
                for i in R:
                    path = ((i, 1),)
                    old = first(a, path)
                    assert n*n*max(map(abs, old-child(a, 4*path))) < 2*k
                    assert n*max(map(abs, old-end(a, 4*path))) < Q(1, 100)
    assert isqrt(n)*worst < Q(1, 100)
    print(f"n={n} k={k}: 4x148 sides < sqrt(h)/100, 4x96 S and 4x8 held M < 2k h^2.")
    if n > 256:
        bad = predicate(n, compare(n, MARKERS, reader(n, k, 0, False, False)))
        assert bad == [{22}, {22}]
        print("No adjustment: both signs reject at 22. Middle to end: |delta M| < h/100.")


if __name__ == "__main__":
    identities()
    null_filter()
    assert Q(1) < middle_amplitude() < Q(3, 2)
    assert AMPL**2*(1-MEAN**2) == Q(1, 25)
    print(f"Ric_uu={3*AMPL**2} T_uu={3*(AMPL*MEAN)**2} C_uu=1/25 kappa={1/MEAN**2}.")
    for count in (256, 4096, 65536):
        check_level(count)
