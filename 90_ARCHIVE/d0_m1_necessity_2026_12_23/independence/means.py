"""Signed receipt, old labels, and the integer price of calibrated lifts.

The arithmetic of the differential statistic and every finite transport
is rational. Values of analytic cell averages are rounded at two
precisions before submitting integers to the actual clock.
"""
import contextlib
from fractions import Fraction as Q
from functools import lru_cache
import io
from itertools import product
import json

from check_access import clock, issued_base, need, paper
from check_price import SIGNS

mp = paper.mp


def statistic():
    z = [-11, -2, 0, 3, 5]
    M = 3
    a = Q(sum(x*x for x in z), len(z)*M*M)
    names = list(product(range(len(z)), [-1, 1]))
    count = lambda i, sign: (M + sign*z[i])**2
    total = sum(count(*p) for p in names)
    need(total == 2*len(z)*M*M*(1+a), "pair counts")
    for mask in range(1 << len(names)):
        event = [p for j, p in enumerate(names) if mask >> j & 1]
        diff = Q(sum(count(i, s)-count(i, -s) for i, s in event), total)
        need(diff == 2*Q(sum(s*z[i] for i, s in event), len(z)*M)/(1+a),
             "linear contrast including zero bins")
        need(abs(diff) <= 1 and diff*diff*a <= 4, "energy bound")
        # Different offsets. Prepare the next orientation on the one output.
        prob = {u: Q(sum(count(i, u*s) for i, s in event), total) for u in (-1, 1)}
        for p, q in [(Q(4, 7), Q(1, 4)), (Q(1, 3), Q(3, 5))]:
            prob = {u: t*prob[1]+(1-t)*prob[-1] for u, t in [(1, p), (-1, q)]}
            diff *= p-q
            need(diff == prob[1]-prob[-1], "actual biased cascade")
    return 1 << len(names)


def weight(a, b, d, link):
    """Coefficient of coarse label a at fine label b. d = fine/coarse."""
    if link:
        return Q(b//d == a)
    return max(Q(), 1-abs(Q(b, d)-a))


def rows(N, link):
    if link:
        return range(N)
    return range(1, N)


def test_axis(link):
    # Exact prolongation and restriction. Keep the extra right boundary
    # in the label channel. Test every interior row and every fine site.
    tests = 0
    for N, d, f in product([4, 8], [2, 4], [2, 4]):
        for x in range(N*d*f):
            need(sum(weight(r, x, d*f, link) for r in range(N+1)) == 1, "boundary")
            for r in range(N+1):
                direct = weight(r, x, d*f, link)
                composed = sum(weight(r, y, d, link)*weight(y, x, f, link)
                               for y in range(N*d+1))
                need(direct == composed, "multilevel label")
                tests += 1
        for r in rows(N, link):
            w = [weight(r, b, d, link)/d for b in range(N*d)]
            need(sum(w) == 1, "conditional coarse mean")
            shift = Q(1, 2) if link else 0
            need(sum(p*(b+shift) for b, p in enumerate(w)) == d*(r+shift),
                 "centre of mass")
    return tests


def transport(link):
    # One spatial factor, changing number of copies, exact discrete energy.
    def theta(n, x):
        return Q(1) if link else 1-abs(Q(2*x, n)-1)

    def array(n):
        p = {4: 3, 8: 1, 16: 5, 32: 2}[n]
        return [[Q((3*x**3+i*n-5*x+7*i+2) % 19-9, 4)
                 for i in range(p)] for x in range(n)]

    def mean(values):
        return sum(values)/len(values)

    def energy(values):
        return mean([theta(len(values), x)*mean([t*t for t in row])
                     for x, row in enumerate(values)])

    def prolong(n, m, x, fun):
        return sum(weight(r, x, m//n, link)*theta(n, r)*fun(r)
                   for r in rows(n, link))

    def old(n, m, x):
        a = array(n)
        return prolong(n, m, x, lambda r: mean(a[r]))

    def defect(n):
        a, b = array(n), array(n*2)
        gaps = []
        for r in range(n):
            v = sum(weight(r, y, 2, link)*mean(row)/2 for y, row in enumerate(b))
            gaps.append([x-v for x in a[r]])
        return energy(gaps)

    def cross(n, m):
        if n == m:
            return energy(array(n))
        return mean([old(n, m, x)*mean(row) for x, row in enumerate(array(m))])

    for n in (4, 8, 16):
        a = energy(array(n))
        m = n
        while m < 32:
            need((cross(n, m)-cross(n, 2*m))**2 <= a*defect(m), "one-step trace")
            m *= 2
            b = energy(array(m))
            err = []
            for x, row in enumerate(array(m)):
                t = theta(m, x)
                need(t == prolong(n, m, x, lambda _: 1), "same weight")
                w = old(n, m, x)
                need(t or not w, "empty boundary term")
                err.append(t*mean([(u-(w/t if t else 0))**2 for u in row]))
            need(mean(err) <= a+b-2*cross(n, m), "all individual copies")
    return test_axis(link)

def reading(kind, n, dps):
    # The t factor of the product test. Integrate powers with closed
    # primitives. Every other direction is spatially homogeneous.
    @lru_cache(None)
    def time(index, axis):
        with mp.workdps(dps):
            h, M = mp.mpf(1)/n, n**6
            t = 1+index*h
            row = [0]*74

            def quant(x):
                y = int(mp.floor(x*M + mp.mpf("0.5")))
                need(abs(y) < 8*M-1, "window")
                return y

            def tent(p):
                if p == -1:
                    def f(s):
                        return s*mp.log(s)
                else:
                    def f(s):
                        return s**(p+2)/((p+1)*(p+2))
                return (f(t+h)-2*f(t)+f(t-h))/h**2

            if kind == "boost":
                # Flat coframe under a boost with rapidity log t.
                # K_time integrates -dt/t on [t,t+h].
                if axis is None:
                    a = tent(-1)
                    row[0] = row[5] = quant((t+a)/2)
                    row[1] = row[4] = quant((t-a)/2)
                    row[10] = row[15] = row[64] = row[65] = M
                elif axis == 0:
                    for i in (0, 1):
                        row[16+24*i] = SIGNS[0]*quant(-mp.log1p(h/t))
                return tuple(row)

            c = mp.sqrt(2)/3
            if kind == "line":
                p, gamma, f = mp.mpf(1)/3, (-4*c/5, 3*c/5), (3*c/5, 4*c/5)
            else:
                need(kind == "extra", "profile")
                p, gamma, f = mp.mpf(3)/4, (-mp.mpf("0.5"),)*2, (0, 0)
            if axis is None:
                row[0] = M
                row[5] = row[10] = row[15] = quant(tent(p))
                for i in (0, 1):
                    row[64+i] = quant(mp.exp(f[i])*tent(gamma[i]))
                    row[66+4*i] = quant(4*gamma[i]/t)
            elif axis:
                for i in (0, 1):
                    index01 = paper.BASIS.index((0, axis))
                    k = 16+24*i+6*axis+index01
                    row[k] = SIGNS[index01]*quant(h*(p+gamma[i])*tent(p-1))
            return tuple(row)

    def read(x):
        odd = [j for j in range(4) if x[j] % 2]
        need(len(odd) <= 1, "base or midpoint")
        return time(x[0]//2, odd[0] if odd else None)
    return read


def scaled(read, index, axis):
    return read(tuple(2*index*(i == 0)+(i == axis) for i in range(4)))


def centre(kind, n, marker):
    r, s = reading(kind, n, 73), reading(kind, n, 103)

    def verified(point):
        x = r(point)
        need(x == s(point), "rounding at two precisions")
        return x

    T = n**12
    rows = clock.issued_differences(n, verified, marker, widths=(n**6, T))
    need(len(rows) == 74 and all(len(z) == 2 for z in rows), "74 independent rows")
    peak = Q(max(abs(int(v)) for row in rows for v in row)*n**8, 32*(2*T)**4)

    f = reading(kind, 2*n, 90)
    err = Q()
    for i, axis in product((-1, 0, 1), (None, 0, 1, 2, 3)):
        for j, z in enumerate(scaled(verified, i, axis)[:66]):
            if axis is None:
                if 16 <= j < 64:
                    continue
            elif not (16 <= j < 64 and (j-16)//6 % 4 == axis):
                continue
            block = [(0, Q(1, 2)), (1, Q(1, 2))] if axis == 0 else [
                (-1, Q(1, 4)), (0, Q(1, 2)), (1, Q(1, 4))]
            step = 6 if axis is None else 5
            p = sum(w*scaled(f, 2*i+b, axis)[j] for b, w in block)/(2**step)
            err = max(err, abs(z-p))
    need(err <= Q(33, 64), "compatibility in old units")
    if kind == "boost":
        # A longitudinal endpoint in place of the interval fails already
        # on a constant metric and introduces order h bias after scaling.
        m = abs(scaled(verified, 0, 0)[16])
        need(3*(n**5-m) > n**4, "endpoint must fail on the boost")
    else:
        direct = issued_base(kind, n)
        base = (0, 0, 0, 0)
        need(verified(base)[66:] == direct(base)[66:], "auxiliary input unchanged")
        need(abs(verified(base)[5]-direct(base)[5]) > 1, "nontrivial smoothing")
    return peak, err


def report():
    mp.dps = 90
    with contextlib.redirect_stdout(io.StringIO()):
        marker = clock.literal_retention()
    data = {"events": statistic(), "label_paths": [transport(j) for j in (False, True)]}
    for kind in ("line", "extra", "boost"):
        values = {n: centre(kind, n, marker) for n in (32, 256, 2048)}
        data[kind] = {n: [float(p), float(q)] for n, (p, q) in values.items()}
        if kind == "extra":
            need(values[2048][0] > 1, "wrong scalar branch")
        else:
            need(values[32][0] > values[256][0] > values[2048][0]
                 and values[2048][0] < Q(1, 500), "lift agrees with price")
    return data


if __name__ == "__main__":
    print(json.dumps(report()))
