"""The length selected by the original comparisons. Exact arithmetic only."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt

from check_anti import MARKERS, R, SIGNS, WORDS
from check_null_front import compare, family, nearest, predicate, series, transport, unit, s

LAM = Q(1, 4)
CURVATURE = 3*LAM**2


def rounded_sqrt(q):
    assert q > 0
    a = isqrt(q.numerator // q.denominator)
    return a + int(4*q >= (2*a+1)**2)


def contrast(n, t):
    m = n**6
    x = Q(t, 2*n)
    a = term = Q(1)
    assert abs(x) <= Q(1, 2)
    for k in range(1, 80):
        term *= x/k
        a += term
        radius = 2*abs(term*x)/(k+1)
        values = [rounded_sqrt(m*m*(1-Q(3, 4)*(a+sign*radius))) for sign in SIGNS]
        if values[0] == values[1]:
            return values[0]
    raise AssertionError("increase enclosure precision")


def sample(n, center, parity, alternate):
    """Keep the first meter of the smooth null lift, set the second slope to zero."""
    m = n**6
    base = family(n, center, jump=0, source=CURVATURE)

    @lru_cache(None)
    def b(j):
        return series(m, -CURVATURE*Q(j*j, n*n), 2)

    @lru_cache(None)
    def read(x):
        raw = list(base(x))
        t = center+x[0]//2
        assert raw[15] == b(t)
        raw[40:64] = [0]*24
        val = Q(b(t+1)-b(t-1), 4)
        raw[60], raw[62] = nearest(val), nearest(-val)
        raw[70:74] = [0]*4
        phase = (parity+sum(z//2 for z in x)) % 2
        raw[65] = m+alternate*(-1)**phase*contrast(n, t)
        assert m//3 < raw[65] < 2*m and len(raw) == 74
        return tuple(raw)
    return read


def maxabs(A):
    return max(map(abs, A))


def control(n, t, parity):
    main = sample(n, t, parity, 1)
    flat = sample(n, t, parity, 0)
    answer = compare(n, MARKERS, main)
    baseline = compare(n, MARKERS, flat)
    assert predicate(n, answer) == predicate(n, baseline) == [set(), set()]
    assert answer[:70] == baseline[:70]
    assert max(abs(d) for row in answer for d in row) < Q(32, n)
    parent = transport(n, main)
    child = transport(4*n, sample(4*n, 4*t, 0, 1))
    bound = 0
    for sector in (0, 1):
        def rawN(x):
            z = list(main(x))
            z[64+sector] = n**6
            return tuple(z)
        readN = transport(n, rawN)
        F = [n*(readN(sector, ((i, 1),))-unit) for i in R]
        p = [(sum(F[i][i, j] for i in R)-F[j].trace())/3 for j in R]
        aim = LAM if not sector else 0
        assert max(abs(p[i]-(aim if i == 0 else 0)) for i in R) < Q(3, n)
        for i in R:
            f = ((i, 1),)
            rev = ((i, -1),)
            balance = readN(sector, f)+readN(sector, rev)-2*unit
            assert n**2*maxabs(balance) < 16
            store = maxabs(parent(sector, f)-child(sector, 4*f))
            if not sector:
                assert store < Q(8, n*n)
            else:
                assert store > Q(1, 3)
        for i, a, j, b in WORDS:
            pos = ((i, a), (j, b))
            neg = ((j, -b), (i, -a))
            H = parent(sector, pos)+parent(sector, neg)-2*unit
            Qloop = readN(sector, pos+((i, -a), (j, -b)))
            bound = max(bound, n**2*maxabs(H), n**2*maxabs(Qloop-unit))
    assert bound < 16
    return int(answer != baseline)


def signed_tests():
    # The endpoint coefficients, including the repeated prefix at each corner.
    c = s.Symbol("c")
    t = s.symbols("t:4", nonzero=True)
    X = [s.Matrix(4, 4, s.symbols(f"X{k}_:16")) for k in R]
    column, scalar = s.zeros(4, 1), s.zeros(4, 1)
    for i, a, j, b in WORDS:
        A, z = s.zeros(4), s.Integer(1)
        v, w = s.zeros(4, 1), s.zeros(4, 1)
        for k, (r, sign) in enumerate(((i, a), (j, b), (i, -a), (j, -b))):
            edge = sign*unit[:, r]
            for weight, after in (((1, c)[k % 2], False), ((c, 1)[k % 2], True)):
                if after:
                    A += sign*X[r]
                    z *= t[r]**sign
                v += weight*A*edge/2
                w += weight*(z-1)*edge/2
        assert A == s.zeros(4) and z == 1
        expected = ((c-1)*(X[i][:, i]-X[j][:, j])
                    +(c+1)*a*b*(X[i][:, j]-X[j][:, i]))/2
        assert (v-expected).applyfunc(s.expand) == s.zeros(4, 1)
        for r in (i, j):
            pos, sign = MARKERS[(i, a), (j, b), r]
            assert sign == (a*b if r == i else -a*b)
            column[pos] += sign*v[r]/32
            scalar[pos] += sign*w[r]/32
    for j in R:
        P = sum(X[i][i, j] for i in R)-X[j].trace()
        assert s.expand(column[j]-(1+c)*P/8) == 0
        chi = sum((t[i]+1/t[i])/2 for i in R if i != j)
        delta = (t[j]-1/t[j])/2
        assert s.expand(scalar[j]+(3*c+chi)*delta/8) == 0
        assert s.expand(scalar[j].subs(c, 1)+delta*(3+chi)/8) == 0
    print("48 ordered squares, 64 independent coefficients and scalar Laurent identity OK")


def mask_test():
    # Local coordinates of one pair of axes. k shifts a tested connection, t a length.
    ki, kl, ti, tl = s.symbols("k_i k_l t_i t_l", nonzero=True)
    ki_tuple = ki, kl
    ti_tuple = ti, tl
    vector = s.zeros(2, 1)

    def prefix(order):
        value = s.zeros(2, 1)
        p, k, t = 0, 1, 1
        for axis, sign in order:
            value[axis] += sign*t*p/2
            if not axis:
                p += sign*k*ki**((sign-1)//2)
            k *= ki_tuple[axis]**sign
            t *= ti_tuple[axis]**sign
            value[axis] += sign*t*p/2
        assert k == t == 1
        return value

    for a, b in product(SIGNS, repeat=2):
        left = prefix(((0, a), (1, b), (0, -a), (1, -b)))
        right = prefix(((1, b), (0, a), (1, -b), (0, -a)))
        A, B, c, d = ki**((a-1)//2), kl**b, ti**a, tl**b
        expected = (s.Integer(a)*A/2)*s.Matrix([a*((1+B)*c*(1-d)-(1-B)*(1+d)),
                                      b*((1+B)*c-(1-B))*(1+d)])
        assert (left-right-expected).applyfunc(s.expand) == s.zeros(2, 1)
        vector += a*b*(left-right)/8
    v = vector[1]
    assert s.expand(v.subs({ki: -1, kl: 1})-(ti-1/ti)*(2+tl+1/tl)/8) == 0
    assert s.expand(v.subs({ti: 1, tl: 1})-(1+1/ki)*(kl+1/kl)/4) == 0
    assert s.expand(v.subs(tl, -1)) == 0
    for si, sl in product(SIGNS, repeat=2):
        coeff = vector.subs({ki: 1, ti: si, kl: sl/tl})
        assert s.expand(coeff[0]) == 0
        assert s.expand(coeff[1]-(sl if si == 1 else -1)*(2+tl+1/tl)/4) == 0
    print("Mask (C), (D): ordered paths, four projected coefficients, parity factor OK")


def frozen_test():
    E = s.Matrix([[1, 2, 0, 0], [0, 1, 0, -1], [0, 0, 2, 1], [0, 0, 0, 1]])
    G = E.T*s.diag(1, -1, -1, -1)*E
    inverse = G.inv()
    basis = [unit[:, i]*unit[j, :]-unit[:, j]*unit[i, :]
             for i, j in permutations(R, 2) if i < j]
    columns = []
    for j, B in product(R, basis):
        H = B*G
        columns.append(s.Matrix([(V*G*H*inverse-H*V)[i, j] for i, V in product(R, basis)]))
    determinant = s.Matrix.hstack(*columns).det()
    assert determinant == 1048576
    print(f"Frozen 24 x 24 skew block, det = {determinant}")


if __name__ == "__main__":
    signed_tests()
    frozen_test()
    mask_test()
    for n in (256, 1024, 4096):
        count = sum(control(n, t, parity) for t, parity in
                    product((-n//16, 0, 1, n//16), range(2)))
        print(f"n={n}: 8 sites x 2 lifts x 148 signs pass, different raw rows at {count} sites")
    assert CURVATURE == 3*LAM**2 == Q(3, 16)
    print(f"G_uu = {CURVATURE}, kappa from P(F)/3 = 1, using weak raw logarithms = {Q(1, 2)}")
