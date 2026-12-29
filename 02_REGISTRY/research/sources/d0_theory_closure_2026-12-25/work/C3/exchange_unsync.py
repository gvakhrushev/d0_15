"""Exact and finite checks of (3554)-(3592). No simulation of the GR flow."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import gcd, isqrt

import sympy as s


def prolate():
    D, x, d = s.symbols("D x d", positive=True)
    z = d*x/D
    half = (x*x-D*D/4)*(1-d*d/D**2)/2
    r, t = x+d/2, x-d/2
    assert s.expand((z+D/2)**2 + 2*half - r*r) == 0
    assert s.expand((z-D/2)**2 + 2*half - t*t) == 0
    jac = s.Matrix([z, half]).jacobian([x, d]).det()
    assert s.simplify(jac*D/(r*t)) == -1
    R, a, A, B, v = s.symbols("R a A B v", positive=True)
    phase = A*s.sqrt(R**2+a**2) + B*R*s.cos(v)
    assert s.simplify(phase.diff(R, 2)-A*a**2/(R**2+a**2)**s.Rational(3, 2)) == 0
    print("two distances exact, signed Jacobian/(r_j*r_k)=-1/D, radial phase derivative exact")


def source_ball():
    # A sudden unit jump supported on the unit ball in the variable a.
    # Center distance R > ell. Integrate the area of the spherical cap.
    R, t, ell, x = s.symbols("R t ell x", positive=True)
    cos0 = (R*R + t*t - ell*ell)/(2*t*R)
    cap = 2*s.pi*t*t*(1-cos0)
    value = s.simplify(ell*cap/(ell**3*t))
    profile = s.simplify(value.subs(t, R+ell*x))
    assert s.simplify(profile - s.pi*(1-x*x)/R) == 0
    energy = s.integrate(profile**2*ell, (x, -1, 1))
    assert s.simplify(energy*R**2/(s.pi**2*ell)) == s.Rational(16, 15)
    kernel = (t-R)/R
    assert s.simplify(kernel.diff(R) + t/R**2) == 0
    print("unit ball jump: integral/(pi^2*ell/R^2)=16/15, primitive derivative=-t/R^2")


def dot(a, b):
    return sum(u*v for u, v in zip(a, b))


def norm(a):
    return dot(a, a)


def diff(a, b):
    return tuple(i-j for i, j in zip(a, b))


def integer_planes():
    # Brute force all primitive normals in the cube and all affine offsets.
    m = 5
    box = [z for z in product(range(-m, m+1), repeat=3) if norm(z) <= m*m]
    planes = rays = zero_planes = 0
    for p in product(range(-3, 4), repeat=3):
        if gcd(*p) != 1:
            continue
        groups = {}
        for z in box:
            groups.setdefault(dot(p, z), []).append(z)
        w = min((z for z in groups[0] if norm(z)), key=norm)
        for row in groups.values():
            sides = {norm(w)*norm(v)-dot(v, w)**2 for v in (diff(z, row[0]) for z in row)}
            assert all(q % norm(p) == 0 and isqrt(q//norm(p))**2*norm(p) == q
                       for q in sides)
            per_line = 1+isqrt((4*m*m)//norm(w))
            lines = 1+isqrt((4*m*m*norm(w))//norm(p))
            assert len(row) <= per_line*lines
            planes += 1
        rays += sum(norm(p)*norm(z) == dot(p, z)**2 for z in box if norm(z))
        zero_planes += len(groups[0])-1
    assert rays > 0 and zero_planes > 0
    print("affine planes", planes, "parallel", rays, "perpendicular", zero_planes)


def clocks():
    # Eight lattice sites with clocks independently set to 0 or 1.
    # Exact cone incidences: the squared distance must equal the squared delay.
    nodes = list(product(range(2), repeat=3))
    indices = range(len(nodes))
    d2 = [[norm(diff(x, y)) for y in nodes] for x in nodes]
    maximum = 0
    for times in product(range(2), repeat=len(nodes)):
        preds = [{i for i in indices if times[i] < times[k] and
                  (times[k]-times[i])**2 == d2[i][k]} for k in indices]
        direct = sum(len(q)**2 for q in preds)
        via_pairs = sum(len(q) for q in preds)
        for i, j in combinations(indices, 2):
            common = [k for k in indices if i in preds[k] and j in preds[k]]
            for k in common:
                assert times[i] == times[j] and d2[k][i] == d2[k][j]
            via_pairs += 2*len(common)
        assert direct == via_pairs
        hits = sum(len(q) for q in preds)
        assert hits**2 <= len(nodes)*direct
        maximum = max(maximum, hits)
    assert maximum == 12
    print("clock assignments 256, max null pairs", maximum, "incidence identity exact")


def pulses():
    # Unit height pulses on one ray: compare an event sweep with the expansion
    # into self and cross terms. Individual emission times and weights differ.
    for n in (25, 64, 121):
        h, rho, ell = Q(1, n), Q(1, n*isqrt(n)), Q(1, n**3)
        obs = [k*h + 2*rho for k in range(9)]
        nodes = [k*h for k in range(9)]
        shifts = [abs(obs[3]-p) for p in nodes]
        for y in obs:
            start = [2-r+abs(y-p) for r, p in zip(shifts, nodes)]
            values = [Q(k+1, 9)/abs(y-p) for k, p in enumerate(nodes)]
            events = sorted((t+q*ell, (1-2*q)*v) for t, v in zip(start, values)
                            for q in (0, 1))
            value = sweep = Q(0)
            prev = events[0][0]
            for t, delta in events:
                sweep += (t-prev)*value**2
                value += delta
                prev = t
            pairs = sum(max(Q(0), ell-abs(t-s0))*v*w
                        for t, v in zip(start, values) for s0, w in zip(start, values))
            assert value == 0 and pairs == sweep
            if y == obs[3]:
                assert sweep == ell*sum(values)**2
    print("shifted pulses: 27 receiver tests with exact focusing, event and pair energies agree")


def exponents():
    p = Q(11, 10)
    assert Q(5, 9)+Q(10, 29) < 1/p
    cutoff = Q(-5, 11)
    assert cutoff+Q(1, 2) == -cutoff*(p-1) == Q(1, 22)
    assert 3 > 2*p
    print("Holder split exponent 1/22, 11/10 moment admissible")


if __name__ == "__main__":
    prolate()
    source_ball()
    integer_planes()
    clocks()
    pulses()
    exponents()
