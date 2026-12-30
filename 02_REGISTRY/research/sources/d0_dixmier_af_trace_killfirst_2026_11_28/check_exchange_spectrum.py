"""Exact finite controls for EXCHANGE_SPECTRUM_RU.md, §§2–6.

The optional comparison is separate from the model. No measured input
participates in the spectrum, the two battery laws, or the phase checks.
"""
import argparse
from fractions import Fraction as F
from itertools import product
from math import ceil, floor, gcd, isqrt
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE.")

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "04_CERTIFICATES"))
from golden_arithmetic import add, mul, positive, scale

# Coordinates here use the repository basis (1, phi), so p = phi - 1.
ZERO, ONE, P, PHI = (0, 0), (1, 0), (-1, 1), (0, 1)


def sub(a, b):
    return add(a, scale(-1, b))


def pair_spectrum():
    # Charge-neutral edge profiles, including signed counts and nonzero drift.
    edges = range(-2, 3)
    c = F(17, 13)

    def energy(d, n):
        return F(3, 7) + d * n + c * n * n / 2

    def measured(d, counts):
        return sum(k * (energy(d, n+1) - energy(d, n))
                   for n, k in zip(edges, counts))

    balanced = 0
    for counts in product(range(-2, 3), repeat=len(edges)):
        q = measured(F(5, 11), counts)
        alternative = measured(F(-4, 3), counts)
        assert (q == alternative) == (sum(counts) == 0)
        if sum(counts) == 0:
            assert q == c * sum(n*k for n, k in zip(edges, counts))
            balanced += 1
    for n in range(-16, 17):
        for d in (F(0), F(3, 11), F(-4, 3)):
            q = energy(d, n+1) + energy(d, n-1) - 2*energy(d, n)
            assert q == c
            # One returned ring, as distinct from two released rings.
            path = [n, n+1, n, n-1, n]
            changes = [energy(d, j)-energy(d, i) for i, j in zip(path, path[1:])]
            assert sum(changes) == 0 and changes[0]+changes[2] == q
        # Opposite charges with differing internal slopes do not cancel.
        assert energy(1, n+1) - energy(1, n) + energy(0, n-1) - energy(0, n) == c+1
    print("Balanced profiles checked:", balanced, "of", 5**len(edges))


def ledger(u, v, state):
    b, packets, n = state
    return add(b, add(scale(packets, u), scale(n*n, v)))


def transfer(u, v, state, dn, dp):
    b, packets, n = state
    debit = add(scale(dp, u), scale(2*n*dn + dn*dn, v))
    result = sub(b, debit), packets+dp, n+dn
    if result[1] < 0 or positive(scale(-1, result[0])):
        return state, False
    return result, True


def common_receiver():
    # Energies in units of 2*pi*hbar/tau, phases in turns.
    assert sub(PHI, P) == ONE and mul(PHI, P) == ONE
    assert mul(P, P) == sub(ONE, P)
    assert positive(P) and positive(sub(PHI, P))
    # Both generator matrices are unimodular, so their groups are identical.
    for u, v in ((P, PHI), (PHI, P)):
        assert abs(u[0]*v[1]-u[1]*v[0]) == 1
        x = scale(2, mul(v, v))  # (48) at K/kappa = 8*pi^2
        assert mul(x, u) == scale(2, v) and x[1] != 0
        for j, n in product(range(-10, 11), repeat=2):
            assert scale(j, sub(u, v))[1] == 0
            assert scale(j*n*n, sub(v, u))[1] == 0
            assert sub(scale(2*j, v), scale(2*j, u))[1] == 0  # y = z^2
        assert sub(v, u)[0] % 2 == 1  # half a hold resolves the first level
        accepted = refused = 0
        for a, d, count, n in product(range(-3, 5), range(-3, 5),
                                       range(3), range(-4, 5)):
            b = (a, d)
            if positive(scale(-1, b)):
                continue
            state = b, count, n
            for dn, dp in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                out, ok = transfer(u, v, state, dn, dp)
                assert ledger(u, v, out) == ledger(u, v, state)
                if not ok:
                    assert out == state
                    refused += 1
                    continue
                accepted += 1
                assert transfer(u, v, out, -dn, -dp) == (state, True)
        assert accepted and refused
        # Omitting the difference when interchanging the two debits fails.
        broken = (sub(scale(4, ONE), u), 0, 1)
        assert ledger(u, v, broken) != scale(4, ONE)
        carry, packets, seen = ZERO, 0, {ZERO}
        for j in range(1, 1025):
            carry = add(carry, scale(2, v))
            while not positive(sub(u, carry)):
                carry = sub(carry, u)
                packets += 1
            assert positive(carry) and positive(sub(u, carry))
            assert add(carry, scale(packets, u)) == scale(2*j, v)
            assert carry not in seen
            seen.add(carry)
        print("Packet", u, "accepted", accepted, "refused", refused,
              "distinct carries", len(seen))


def finite_return():
    for q in range(1, 50):
        for a in range(1, 2*q+1):
            if gcd(a, q) != 1:
                continue
            packets = carry = 0
            seen = set()
            for j in range(q):
                assert carry not in seen
                seen.add(carry)
                issued, carry = divmod(carry+a, q)
                packets += issued
                assert packets*q + carry == (j+1)*a
            assert len(seen) == q and carry == 0 and packets == a
    # The phase product x*(eta/2pi)^2 is fixed by the geometry.
    t = add(PHI, scale(2, ONE))
    assert sub(t, PHI) == scale(2, ONE)
    assert mul(t, t) == scale(5, mul(PHI, PHI))  # same z, two integer x
    roots = [(F(1, 3), F(8)), (F(4, 3), F(1, 2))]
    assert len({(r % 1, (r*x) % 1, x*r*r) for r, x in roots}) == 1
    # Search possible second lifts on the same geometry. Check that
    # preserving the product and clock phase can still change y.
    prices = {F(a, q) for a in range(1, 7) for q in range(1, 6)}
    collisions = 0
    for k, x, other_x in product(range(1, 5), prices, prices):
        r = PHI
        other = add(r, scale(k, ONE))
        if scale(x, mul(r, r)) != scale(other_x, mul(other, other)):
            continue
        collisions += 1
        diff = sub(scale(x, r), scale(other_x, other))
        assert diff[1] != 0
    assert collisions > 0
    print("Exact rational return cycles through denominator 49 checked")


def atan_bounds(d, terms=16):
    z = F(1, d)
    s = sum((-1)**j * z**(2*j+1)/(2*j+1) for j in range(terms))
    other = s + (-1)**terms * z**(2*terms+1)/(2*terms+1)
    return min(s, other), max(s, other)


def log_phi_bounds():
    # z=(phi-1)/(phi+1)=sqrt(5)-2, log(phi)=2*atanh(z).
    den = 10**23
    z0 = F(isqrt(5*den*den), den)-2
    z1 = z0 + F(1, den)
    assert 0 < z0 < z1 < 1 and (z0+2)**2 < 5 < (z1+2)**2
    n = 18

    def partial(z):
        return 2*sum(z**(2*j+1)/(2*j+1) for j in range(n))

    rem = 2*z1**(2*n+1)/((2*n+1)*(1-z1*z1))
    return z0, z1, partial(z0), partial(z1)+rem


def model_bounds():
    # Machin identity, alternating remainders, no floating point.
    a, b = atan_bounds(5)
    c, d = atan_bounds(239)
    pi0, pi1 = 16*a - 4*d, 16*b - 4*c
    z0, z1, h0, h1 = log_phi_bounds()
    # p^3 = sqrt(5)-2. Bound 16*pi^2*kappa for K=1.
    low, high = 32*pi0*pi0*z0/h1, 32*pi1*pi1*z1/h0
    assert F("12.447302")**2 < low < high < F("12.447303")**2
    print("Single-state bound on inverse coupling at K=1: < 12.447303")
    return low, high


def compare_interval(bounds, center, uncertainty, width):
    if width <= 0 or uncertainty <= 0 or center <= width*uncertainty:
        raise ValueError("Need a positive interval and width.")
    low = bounds[0]/(center+width*uncertainty)**2
    high = bounds[1]/(center-width*uncertainty)**2
    # Stern-Brocot bracketing by exact integer arithmetic. Endpoints
    # enclose the entire supplied interval. No fraction is used as a fit.
    a, b = floor(low), 1
    c, d = a+1, 1
    if low == a or high >= c:
        print("Interval includes an integer. No nontrivial exclusion.")
        return
    while True:
        probe = F(a+c, b+d)
        if probe < low:
            steps = ceil((b*low-a)/(c-d*low))-1
            a, b = a+steps*c, b+steps*d
        elif probe > high:
            steps = ceil((c-d*high)/(b*high-a))-1
            c, d = c+steps*a, d+steps*b
        else:
            break
    assert b*c-a*d == 1 and F(a, b) < low <= high < F(c, d)
    den = 10**13
    left, right = floor(low*den), ceil(high*den)
    print("Outward x bounds:", left, right, "in units of 1e-13")
    print("Strict neighbors:", F(a, b), F(c, d))
    print("Distinct residual states required >=", b+d,
          "fixed-width bits >=", (b+d-1).bit_length())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", type=F, nargs=3,
                        metavar=("INVERSE_ALPHA", "STD", "WIDTH"))
    args = parser.parse_args()
    pair_spectrum()
    common_receiver()
    finite_return()
    bounds = model_bounds()
    if args.compare:
        compare_interval(bounds, *args.compare)
