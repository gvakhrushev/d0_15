"""Exact old reports versus a compatible nonconstant response.

Two on-shell fields in the prescribed frame. Compare the row linear in
the auxiliary shift directly with (i) the rational Cayley formula on
the recorded averages, (ii) the limiting Taylor coefficient, and
(iii) both signed integer counts of the original clock. No fitted rates.
"""
import contextlib
from fractions import Fraction as Q
import io
import json

import sympy as s

from means import clock, need, reading, scaled


def rational_boost(k):
    d = 1-k*k/4
    return (1+k*k/4)/d, k/d


def analytic():
    # Time-space plaquette, signs (+,+); reflection of the time step
    # changes U to -U. The opposite order gives the inverse loop.
    k, l, u, a, b = s.symbols("k l U a b")

    def step(q):
        c, d = rational_boost(q)
        return s.Matrix([[c, d], [d, c]])

    e, i = s.eye(2).col(0), s.eye(2).col(1)
    I = s.eye(2)
    R = step(l)*step(-k)
    t = (I-step(l))*(u*e)+(I+step(l))*i*b/2-R*(I+step(k))*i*a/2
    v = ((I+step(k)*step(-l))*t)[1]
    target = 2*(1-k*l/4)*(b-a-u*l)/((1-k*k/4)*(1-l*l/4))
    need(s.cancel(v-target) == 0, "inverse order and both translations")

    # Tents average a power with relative h²/t² coefficient x(x-1)/12.
    p, g = s.symbols("p g")
    A = lambda x: x*(x-1)/12
    d = p+g
    q3 = d*(d-1)*(d-2)/6+(A(p)+A(g))*(d-2)
    k3 = d*((p-1)*(p-2)/2+A(p-1)+g*(p-1)/2+g*(g-1)/4+A(g))
    P = g**3+3*g*g*p-g*g+6*g*p*p-17*g*p+8*g+4*p**3-12*p*p+8*p
    need(s.expand(-12*(q3-k3)-P) == 0, "general scalar coefficient")
    C = [s.simplify(P.subs({p: s.Rational(1, 3), g: x})/16)
         for x in (-4*s.sqrt(2)/15, s.sqrt(2)/5)]
    need(C == [s.Rational(5, 54)-707*s.sqrt(2)/13500,
               s.Rational(5, 54)+77*s.sqrt(2)/2000] and all(c > 0 for c in C),
         "two independent nonzero rows")
    return C


def node(read, n, i, j):
    return Q(scaled(read, i, None)[j], n**6)


def exact_line(read, n, i, j):
    def centre(t):
        A = node(read, n, t, 5)
        L = node(read, n, t, 64+j)
        k = Q(scaled(read, t, 1)[22+24*j], n**6)
        return A, L, k

    a, L, k = centre(i)
    out = Q(0)
    for side in (-1, 1):
        b, R, l = centre(i+side)
        w = (1-k*l/4)/((1-k*k/4)*(1-l*l/4))
        out += w*(side*(R*b-L*a)-l*(L+R)/2)
    return -3*a*a*n*out/(8*L)


def exact_flat(read, n, i):
    out = Q(0)
    for side in (-1, 1):
        k = Q(side*scaled(read, i+min(side, 0), 0)[16], n**6)
        c, d = rational_boost(k)
        out += side*(c*node(read, n, i+side, 5)+d*node(read, n, i+side, 1))
    return -n*out/8


def probe(kind, n, i, marker, replace):
    read = reading(kind, n, 86)
    other = reading(kind, n, 114)

    def setup(x):
        y = (x[0]+2*i, *x[1:])
        row = read(y)
        need(row == other(y), "same rounding at two precisions")
        if not replace or any(v % 2 for v in y):
            return row
        # Large and rapidly changing shifts at every node.
        phase = sum((2*j+1)*v for j, v in enumerate(y))
        return row[:66]+tuple(n**6*((phase+3*j) % 5-2) for j in range(8))

    M, T = n**6, n**12
    data = clock.issued_differences(n, setup, marker, widths=(M, T))
    need(len(data) == 74 and all(len(pair) == 2 for pair in data), "all probes retained")
    out = []
    for j in (0, 1):
        target = exact_line(read, n, i, j) if kind == "line" else exact_flat(read, n, i)
        for sign, integer in zip((-1, 1), data[66+4*j]):
            value = Q(sign*int(integer)*n**8, 32*(2*T)**4)
            need(abs(value-target) < Q(5, n**4) and value > 0,
                 "Cayley row and actual signed price")
            out.append(n*n*value)
    return out


def report():
    with contextlib.redirect_stdout(io.StringIO()):
        marker = clock.literal_retention()
    C = analytic()
    result = {"line_C": [str(q) for q in C]}
    for kind in ("boost", "line"):
        data = {}
        for n in (32, 128, 512, 2048):
            centre = []
            worst = 0
            for i in (-n//32, 0, n//32):
                t = Q(n+i, n)
                targets = ([Q(t*t+3, 96*t**4)]*2 if kind == "boost"
                           else [q/t**2 for q in C])
                for replace in (False, True):
                    actual = probe(kind, n, i, marker, replace)
                    for q, a, b in zip(targets, actual[::2], actual[1::2]):
                        worst = max(worst, abs(float(a)-float(q)), abs(float(b)-float(q)))
                    if not replace and i == 0:
                        centre = [float(q) for q in actual[::2]]
            need(worst < 5/n**2, "scaled signed errors")
            data[n] = centre + [worst]
        result[kind] = data
    return result


if __name__ == "__main__":
    print(json.dumps(report()))
