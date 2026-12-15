"""JT. One paid selector, hidden ports, and the literal eight SC6 products.

The ideal seven bits are supplied BEFORE encoding. The apparatus gets
neither keys nor side information about the input or SC6 address. Its
classical output law is unconditional, including failures. A sealed copy
of the input in the address basis, traced out, gives this interface even
for a joint quantum apparatus with a fixed initial environment. This is
not an admission, reset, price or postselection theorem.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from math import comb

from mpmath import mp

from check_exchange_controls import terms, visibility
from check_exchange_span import reference, slots
from check_masked_full42 import (Fh, base, chart, epsilon, h, moments, need,
                                 p, ready, report, rf, rho, rq)


ports = range(7)
currents = (2, 6, 3)  # f, q, 0
cycle = [tuple(currents[(currents.index(i)+s) % 3] if i in currents else i
               for i in ports) for s in range(3)]
affine = [tuple((u*i+v) % 7 for i in ports) for u in range(1, 7) for v in ports]
pairs = tuple(permutations(ports, 2))
bits = tuple(product((0, 1), repeat=2))
words = range(128)
sc = [(t["sign"], *t["call_indices"]) for t in terms]


def xi(r):
    return (r[0]-r[1])*(r[2]-r[3])+(r[4]-r[5])*(r[6]-r[3])


def selector(n, ones, count):
    # Each used RAW word has probability p^(n+ones). Feed seven actual
    # zeros directly to SC6 on every unused word, including all other weights.
    need(count <= comb(n, ones), "enough equal-mass addresses")
    active = count*p**(n+ones)
    unused = sum((comb(n, j)-count*(j == ones))*p**(n+j) for j in range(n+1))
    need(abs(active+unused-1) < mp.mpf("1e-110"), "all selector addresses")
    return active, unused


def mean_tables(group, table):
    # Average only after the port relabelling has been undone. No products
    # of independently averaged marginals.
    return {(i, j): tuple(sum(table[g[i], g[j]][k] for g in group)*F(1, len(group))
                          for k in range(4)) for _, i, j in sc}


def check_table(group, table, scale):
    averaged = mean_tables(group, table)
    # The multilinear law on ideal independent bits is fixed by all corners.
    for r in product((0, 1), repeat=7):
        signal = sum(s*averaged[i, j][2*r[i]+r[j]] for s, i, j in sc)
        need(signal == scale*xi(r), "exact SC6 polynomial")
    return averaged


def independent(a, b):
    return {(i, j): tuple((a[i]*x+b[i])*(a[j]*y+b[j]) for x, y in bits)
            for i, j in pairs}


def detectors():
    need(all(Counter((g[i], g[j]) for g in affine) == Counter(pairs)
             for i, j in pairs), "sharp double transitivity")
    need(all(Counter(g[i] for g in cycle) == Counter(currents)
             for i in currents), "three current slots")
    # Every constant and every first-order coefficient of an averaged
    # pair table drops out, even if the two linear coefficients differ.
    need(all(sum(s for s, i, j in sc if (i, j)[side] == k) == 0
             for side in (0, 1) for k in ports), "zero incidence sums")
    a = [F(7+i, 20) for i in ports]
    b = [F(8-i, 32) for i in ports]
    for group, chosen in ((cycle, currents), (affine, ports)):
        # In the three-port case the four references are untouched.
        A = [a[i] if i in chosen else F(1) for i in ports]
        B = [b[i] if i in chosen else F(0) for i in ports]
        scale = (sum(A[i] for i in currents)/3 if group is cycle else
                 sum(A[i]*A[j] for i, j in pairs)/42)
        check_table(group, independent(A, B), scale)
        for i in chosen:
            # Exact independent differences (affine in each port parameter).
            da = F(1, 128)
            derivative = (F(1, 3) if group is cycle else
                          sum(A[j] for j in ports if i != j)/21)
            for arg, slope in ((A, derivative), (B, 0)):
                arg[i] += da
                check_table(group, independent(A, B), scale+da*slope)
                arg[i] -= da
        print(len(group), "assignments, independent scale", scale)
    # One environment coin is shared by the seven ports. Positive pair
    # effects are not products of the separate marginal responses.
    alt = [u/2 for u in a]
    worlds = independent(a, b), independent(alt, [F(1, 4)]*7)
    table = {ij: tuple((x+2*y)/3 for x, y in zip(worlds[0][ij], worlds[1][ij]))
             for ij in pairs}
    scale = sum(a[i]*a[j]+2*alt[i]*alt[j] for i, j in pairs)/126
    need(scale != sum((a[i]+2*alt[i])*(a[j]+2*alt[j]) for i, j in pairs)/378,
         "common noise affects gain")
    check_table(affine, table, scale)
    print("correlated pair scale", scale)


def bit(x, i):
    return (x >> i) & 1


def flips():
    # All input bits may affect any output. For every x and e the map
    # mask -> x XOR mask is bijective, so the following histogram is
    # independent of x for ANY stochastic table, entry by entry.
    def channel(x):
        return ((x, 5), ((x*x+11) % 128, 2), (x ^ (1 << (x % 7)), 1))

    def histogram(x):
        law = Counter()
        need({x ^ mask for mask in words} == set(words), "mask bijection")
        for mask in words:
            for y, w in channel(x ^ mask):
                law[x ^ y ^ mask] += w
        return law

    law = histogram(0)
    need(all(histogram(x) == law for x in words), "nonlocal apparatus")
    mass = sum(law.values())
    need(mass == 8*128, "no success conditioning")
    # Pointwise in both the role word and the physical error. Even the
    # ideal input bits need not be independent for this identity.
    values = [xi(tuple(bit(x, i) for i in ports)) for x in words]
    signs = [(7-2*bin(e).count("1"))**2-7 for e in words]
    for e in words:
        masks = [sum(bit(e, g[i]) << i for i in ports) for g in affine]
        need(all(sum(values[x ^ m] for m in masks) == signs[e]*values[x]
                 for x in words), "pointwise signed pullback")
    scale = F(sum(signs[e]*w for e, w in law.items()), 42*mass)
    need(scale > 0 and min(signs) == -6 and sum(signs) == 0,
         "positive fixture, negative and blind controls")
    table = {(i, j): tuple(F(sum(w*(x ^ bit(e, i))*(y ^ bit(e, j))
                                 for e, w in law.items()), mass)
                            for x, y in bits) for i, j in pairs}
    print("masked joint scale", scale, "range [-1/7,1]")
    return check_table(affine, table, scale), scale


def quantum_control():
    # On all matrix units of an arbitrary input (also with a spectator)
    # tracing out the copied address multiplies |u><v| by <v|u>. A hidden
    # independent Z mask gives the same factor by character orthogonality.
    # Thus any fixed CPTP apparatus followed by a joint bit readout induces
    # K(y|x) = Tr(E_y Phi(|x><x|)) on the remaining diagonal.
    for diff in words:
        character = sum((-1)**bin(mask & diff).count("1") for mask in words)
        need(character == 128*(diff == 0), "dephasing on every address difference")
    # Without the sealed copy, Rx(pi/2) commutes with both masks. The two
    # coherent inputs have identical addresses in law but opposite outputs.
    # A copy makes |x><x'| vanish under partial trace unless x == x'.
    for sign in (-1, 1):
        a, b = 1, sign*1j
        for mask in (0, 1):
            u, v = (b, a) if mask else (a, b)
            left, right = u-1j*v, v-1j*u
            prob = abs((left, right)[1-mask])**2/4
            need(prob == (1-sign)/2, "unsealed interference survives XOR")
            need((abs(u)**2+abs(v)**2)/4 == .5, "sealed law")
    # Tensor seven such inputs. Permutations also commute with identical
    # rotations, so the unsealed apparatus can produce a nonzero null signal.
    need(xi([.5]*7) == 0 and xi([1, 0, 1, 0, 0, 0, 0]) == 1, "coherent defect")


def fixture(tables, scale):
    active, unused = selector(15, 7, 42*128)
    y = epsilon*Fh/(128*16**2)
    x, span = reference(y)
    # P in the JQ fixture already includes a common READY. Use the
    # underlying raw probabilities here, then apply the test apparatus once.
    yp, ym, c, xp, xm = (v/ready for v in slots(x, y))
    span /= ready
    K = mp.mpf(scale.numerator)/scale.denominator
    table = {ij: [mp.mpf(u.numerator)/u.denominator for u in row]
             for ij, row in tables.items()}
    gain = p**3*visibility*active*K*span*epsilon*rf/ready
    need(gain > 0, "measured q gain at the current origin")

    def laws(f, m):
        a = report(epsilon*f/rho, 0)[0]/ready
        b = report(0, -epsilon*m/rho)[0]/ready
        r = yp, ym, a, c, xp, xm, b
        total = 0
        for s, i, j in sc:
            pair = sum(w*(r[i] if u else 1-r[i])*(r[j] if v else 1-r[j])
                       for w, (u, v) in zip(table[i, j], bits))
            total += active*(pair if s > 0 else 1-pair)+unused*(s < 0)
        reduced = 4+active*K*span*(a+b-2*c)
        need(abs(total-reduced) < mp.mpf("1e-108"), "unconditional SC6")
        return tuple(p*p+p**3*visibility*t for t in (total, reduced))

    dt = mp.mpf("1e-28")
    for df, dm in ((1, 0), (0, 1)):
        q = laws(1j*dt*df, 1j*dt*dm)[0]
        need(abs(rho*mp.im(q)/dt/gain-(df-rq/rf*dm)) < mp.mpf("1e-82"),
             "independent current axes")
    point = [mp.mpf(i % 7-3)/10000 for i in range(42)]
    errors = []
    for i in range(42):
        trial = point.copy()
        trial[i] += 1j*dt
        nodes = chart.fields(trial, h, base)
        raw, short = 0, 0
        for j in range(2):
            f, m, _ = moments(nodes, j)
            actual, reduced = laws(f, m)
            raw += h**4*rho*actual
            short += h**4*rho*reduced
        need(abs(mp.im(raw)/dt/gain) > mp.mpf("1e-16"), "active off-shell row")
        errors.append(abs(mp.im(raw-short)/dt/gain))
    need(max(errors) < mp.mpf("1e-100"), "normalized off-shell derivatives")
    print("active", mp.nstr(active, 12), "q gain", mp.nstr(gain, 12),
          "42-row max error", mp.nstr(max(errors), 6))


if __name__ == "__main__":
    need(len({t["selector"] for t in terms}) == len(sc) == 8 and
         all(len(t["selector"]) == 5 and t["selector"].count("1") == 2 for t in terms)
         and sum(s for s, _, _ in sc) == 0, "literal SC6 visibility and baseline")
    selector(3, 1, 3)
    selector(8, 3, 42)
    detectors()
    quantum_control()
    fixture(*flips())
    print("JT conditional port laws. GR_closed=false")
