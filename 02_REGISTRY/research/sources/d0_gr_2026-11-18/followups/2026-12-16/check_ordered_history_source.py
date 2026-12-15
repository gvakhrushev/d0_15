"""KJ. Four responses, finite ordered memory and heat estimates."""
from fractions import Fraction as F
from itertools import product
from math import cos, exp, factorial, fsum, pi, sqrt

from check_complete_path_codes import need


def quartet():
    # Multiply by ||b_tilde||. Work on a rational diagonal. For even
    # words, sqrt(Q_w) and all four partials are rational here.
    for q in (F(2, 5), F(49, 100), F(1, 2)):
        for delta in (F(0), F(1, 10), F(1, 10000)):
            value = F(0)
            gradient = [F(0)]*4
            for w in product((0, 1), repeat=4):
                k = sum(w)
                if k % 2:
                    continue
                c = F(1, 3) if k == 2 else F(1)
                c += delta*((w == (1, 1, 0, 0))-(w == (0, 0, 1, 1)))
                term = c*q**(k//2)*(1-q)**(2-k//2)
                value += term
                for j in range(4):
                    gradient[j] += term/2*(w[j]/q-(1-w[j])/(1-q))
            need(value == 1, "KJ2 diagonal")
            need(gradient == [delta/2]*2+[-delta/2]*2, "KJ3 independent derivatives")
            need(sum(gradient) == 0 and sum(map(abs, gradient)) == 2*delta,
                 "distinguish common and signed lifts")

    # Restore odd levels, the actual tail factors and row normalization.
    p = (sqrt(5)-1)/2
    a = sqrt(p)
    words = list(product((0, 1), repeat=4))
    for q in (p*p, .415, .5):
        for delta in (.01, .001, .0001):
            row = {}
            for w in words:
                k = sum(w)
                c = (delta**2 if k % 2 else 1/3 if k == 2 else 1)
                c += delta*((w == (1, 1, 0, 0))-(w == (0, 0, 1, 1)))
                row[w] = c/a**k
            norm = sqrt(fsum(x*x for x in row.values()))
            def response(qs):
                terms = []
                for w in words:
                    term = row[w]/norm
                    for bit, x in zip(w, qs):
                        term *= a*sqrt(x) if bit else sqrt(1-x)
                    terms.append(term)
                return fsum(terms)
            h, centre = 1e-5, [q]*4
            f = response(centre)
            for j, sign in enumerate((-1, -1, 1, 1)):
                l, r = list(centre), list(centre)
                l[j] -= h
                r[j] += h
                est = (response(l)-response(r))/(2*h*f)
                need(abs(est-sign*delta/2) <= 10*delta**2, "KJ3 positive row")


# F_2 coefficients stored as the set of monomials with coefficient one.
unit = frozenset({()})


def mul(x, y, depth):
    z = set()
    for u in x:
        for v in y:
            if len(u)+len(v) <= depth:
                z.symmetric_difference_update({u+v})
    return frozenset(z)


def letter(k, depth):
    return (unit | {(k,)} if k > 0 else
            frozenset((-k,)*j for j in range(depth+1)))


def read(word, depth):
    out = unit
    for k in word:
        out = mul(out, letter(k, depth), depth)
    return out


def memory():
    m = 3
    depth = 2*m
    words = [()]
    for _ in range(m):
        words += [w+(x,) for w in words if len(w) == _
                  for x in (-2, -1, 1, 2) if not w or x != -w[-1]]
    seen = set()
    for w in words:
        g = read(w, depth)
        need(g not in seen, "KJ6 injective on reduced words")
        seen.add(g)
        need(mul(g, read([-x for x in reversed(w)], depth), depth) == unit,
             "adjoint")
        newer = read(w+(3,)+w, depth+2)
        project = frozenset(t for t in newer if 3 not in t and len(t) <= depth)
        need(project == mul(g, g, depth), "tower quotient")
        # Central sign, including a permutation of generators.
        def phi(s, x):
            return s ^ ((1,) in x), frozenset(tuple(3-i for i in v) for v in x)
        for k in (1, -1, 2, -2):
            b = letter(k, depth)
            sx, xx = phi(1, g)
            sy, yy = phi(0, b)
            need(phi(1, mul(g, b, depth)) == (sx ^ sy, mul(xx, yy, depth)),
                 "KJ8 conjugacy")
    need(len(seen) == 53, "all words")
    need(read((1, 2), 1) == read((2, 1), 1) and
         read((1, 2), 2) != read((2, 1), 2), "detect premature truncation")
    return len(seen)


def heat():
    # Noncommuting two-vertex test of the Fourier estimate. Each trace
    # uses both eigenvalues. The 33-vertex bound is proved in the text.
    beta = 2*((sqrt(5)-1)/2)**2
    def trace(t, theta):
        z = 1-t*t+2*t*cos(theta)
        a, d, b = 1-z/22, 1-z/29, 0.23
        u, r = (a+d)/2, sqrt(((a-d)/2)**2+b*b)
        return exp(-beta*(u+r))+exp(-beta*(u-r))
    def coeffs(t):
        angles = [2*pi*k/128 for k in range(128)]
        return [fsum(trace(t, y)*cos(n*y) for y in angles)/128 for n in range(6)]
    ref = coeffs(1)
    for t in (0, .125, .5, .8, 1):
        for n, c in enumerate(coeffs(t)):
            if n:
                bound = t**n*exp(beta*(1-t*t)/22)*ref[n]
                need(-1e-15 < c < bound+1e-15 and bound <= ref[n]+1e-15, "KJ10")
    for L in (2, 3, 4, 5):
        def diff(t):
            return fsum(trace(t, 2*pi*k/L)-trace(t, 2*pi*(k+.5)/L)
                        for k in range(L))
        x = 2/55
        bound = 4*L*2*x**L/(factorial(L)*(1-x*x)*(1-x/L))
        need(0 < diff(1)-diff(.5) < bound, "KJ11 opposite cyclic signs")


if __name__ == "__main__":
    quartet()
    count = memory()
    heat()
    print("KJ: joint and independent derivatives,",
          count, "ordered words, refinement, central signs and heat")
