"""Book 07. Recover a metric and the twelve limiting field equations.

Input at each stencil start = (signed squared displacements divided by h²,
ell_0, ell_15). No connection, internal vector, price or event density is
an input. Labels (i, j, s, d) mean (+d along i, +d*s along j). Use d=±1.
"""
from itertools import combinations, product

from sympy import Matrix as M, Rational as Q, zeros

D = range(4)
PAIRS = list(combinations(D, 2))
MINUS = {(0, 1), (0, 2), (1, 2), (0, 3)}
WORDS = [(i, j, s, d) for i, j in PAIRS for s in (1, -1)
         if s == 1 or (i, j) in MINUS for d in (-1, 1)]
CENTRE = (0, 0, 0, 0)


def shift(i, s, j=None, t=0):
    return tuple(s*(k == i)+t*(k == j) for k in D)


STARTS = [CENTRE]+[shift(i, s) for i in D for s in (-1, 1)]+[
    shift(i, s, j, t) for i, j in PAIRS for s, t in product((-1, 1), repeat=2)]


def recover_metric(words):
    def q(i, j, s):
        return (Q(words[i, j, s, 1])+Q(words[i, j, s, -1]))/2
    p = {(i, j): q(i, j, 1) for i, j in PAIRS}
    sums = {(i, j): (p[i, j]+q(i, j, -1))/2 for i, j in MINUS}
    g = zeros(4)
    g[0, 0] = (sums[0, 1]+sums[0, 2]-sums[1, 2])/2
    for i in range(1, 4):
        g[i, i] = sums[0, i]-g[0, 0]
    for i, j in PAIRS:
        g[i, j] = g[j, i] = (p[i, j]-g[i, i]-g[j, j])/2
    return g


def curve_response(scales, scalar, lambdas):
    """Three ordered pairs of positive scales. No duration or price.

    Estimate 3 Box(log ell) on a regular rank-one patch with E = lambda*g.
    Supply scalar curvature at the centre and lambda at each of the three
    events. The latter readings must resolve their change across the step.
    """
    left, centre, right = scales
    low, mid, high = map(Q, lambdas)
    if any(len(pair) != 2 or min(pair) <= 0 for pair in (left, centre, right)):
        raise ValueError("two positive scale readings required")

    def chord(pair):
        return M([2*(Q(x)-Q(c))/(Q(x)+Q(c)) for x, c in zip(pair, centre)])

    a, b = chord(left), chord(right)
    d, s = b-a, b+a
    den = -a.dot(b)
    if den <= 0:
        raise ValueError("need two nonzero chords on opposite sides")
    k = (s-d*(d.dot(s)/d.dot(d)))/den
    return (Q(scalar)+4*mid)*k-(high-low)*d/d.dot(d)


def wave_height(words):
    """Book 09. Three forward deliveries in the quadratic wave chart."""
    q = words[0, 1, 1, 1]
    w = M([words[0, k, 1, 1]-q+3 for k in (2, 3)])
    return (q-2-w.dot(w)/4)/2, w


def read(spacing, samples):
    """spacing = distance between stencil starts. All inputs are rational."""
    h = Q(spacing)
    if h <= 0:
        raise ValueError("positive stencil spacing required")
    f = {}
    for x in STARTS:
        words, a, b = samples[x]
        if min(a, b) <= 0:
            raise ValueError("positive scale readings required")
        f[x] = M([*recover_metric(words), Q(a), Q(b)])
    v = f[CENTRE]
    g = M(4, 4, v[:16])
    inv = g.inv()
    first, second = [], {}
    for i in D:
        plus, minus = [f[shift(i, s)] for s in (1, -1)]
        first.append((plus-minus)/(2*h))
        second[i, i] = (plus+minus-2*v)/h**2
    for i, j in PAIRS:
        mix = sum((s*t*f[shift(i, s, j, t)] for s, t in product((-1, 1), repeat=2)),
                  zeros(18, 1))
        second[i, j] = second[j, i] = mix/(4*h*h)

    gamma = {(i, j): M([(first[i][4*a+j]+first[j][4*a+i]-first[a][4*i+j])/2
                         for a in D]) for i, j in product(D, repeat=2)}
    up = {key: inv*value for key, value in gamma.items()}

    def riemann(a, b, c, d):
        linear = (second[b, c][4*a+d]+second[a, d][4*b+c]
                  -second[b, d][4*a+c]-second[a, c][4*b+d])/2
        return linear+gamma[a, d].dot(up[b, c])-gamma[a, c].dot(up[b, d])

    ric = M(4, 4, lambda b, d: sum(inv[a, c]*riemann(a, b, c, d)
                                    for a, c in product(D, repeat=2) if inv[a, c]))
    matter, wave = zeros(4), []
    for k in (16, 17):
        grad = M([x[k] for x in first])/v[k]
        matter += grad*grad.T
        hess = M(4, 4, lambda i, j: second[i, j][k]/v[k]-grad[i]*grad[j]-up[i, j].dot(grad))
        wave.append((inv*hess).trace())
    tensor = ric-3*matter
    trace = (inv*tensor).trace()
    return {"metric": g, "Ricci": ric, "wave": wave, "lambda": -trace/4,
            "E": tensor-g*trace/2, "curvature": M(6, 6, lambda i, j: riemann(*PAIRS[i], *PAIRS[j]))}
