"""KE. Exact path and lattice tests plus real-variable controls for the limits."""
from fractions import Fraction
from itertools import product
from math import acos, asin, cos, fsum, pi, sin, sqrt

from check_cylinder_clock import ap
from check_return_selection import ge
from check_single_sign_clock_gauge import a, add, mul, need, neg, one, p, power, total, zero


def lattice():
    # After summing the other three coordinates, test the periodic v row.
    # A piecewise linear profile is sufficient for this finite identity.
    for size in (8, 16, 32, 64):
        h = Fraction(1, size)
        w = [(1 + h*min(j, size-j)/4)**2 for j in range(size)]
        def backward(f):
            return [(f[j]-f[j-1])/h for j in range(size)]
        def forward(f):
            return [(f[(j+1) % size]-f[j])/h for j in range(size)]
        xi = backward(w)
        lhs = -h*sum(b*d for b, d in zip(w, forward(xi)))
        rhs = h*sum(x*x for x in xi)
        need(lhs == rhs and rhs > 0, "KE3 positive material row")
        need(-h*sum(b*d for b, d in zip(w, backward(xi))) != rhs,
             "changing the difference direction must be detected")


def conjugate(z):
    u, v, w, t = z
    need(v == t == 0, "quadratic field")
    return (u-w, 0, -w, 0)


def rotate(angle, z):
    c, s = angle
    x, y = z
    return add(mul(c, x), neg(mul(s, y))), add(mul(c, y), mul(s, x))


def rot_power(angle, k):
    z = (one, zero)
    while k:
        if k % 2:
            z = rotate(angle, z)
        angle = rotate(angle, angle)
        k //= 2
    return z


def threshold():
    s512 = rot_power((a, p), 512)[1]
    target = add(power(p, 2), mul((4, 0, 0, 0), mul(power(p, 10), mul(s512, s512))))
    need(not ge(conjugate(target), zero), "KE7 negative conjugate")
    need(ge(target, power(p, 2)) and not ge(add(target, target), one), "true collar")
    for k in range(1, 21):
        c, s = rot_power((a, p), 4*k-1)
        m2, n2 = mul(c, c), mul(p, mul(s, s))
        need(not ge(conjugate(m2), zero) and not ge(conjugate(n2), zero),
             "both conjugate masses strictly negative")
        z = add(mul(target, add(m2, n2)), neg(n2))
        n = mul(z, conjugate(z))
        need(n[1:] == (0, 0, 0) and abs(n[0]) >= 1, "KE8 norm")
    return target


def step_products(k, swapped):
    n = 4*k-1
    z = (one, zero)
    for t in range(1, n+1):
        # R_1 Z R_2 Z ... R_n = R(sum (-1)^(t-1) angle_t).
        c, s = (p, a) if swapped and t % 2 else (a, p)
        z = rotate((c, s if t % 2 else neg(s)), z)
    return z


def code():
    for k in (1, 2, 3):
        n = 4*k-1
        for j in (0, 1):
            entries = [[], []]
            mass = 0
            for tail in product(range(2), repeat=n):
                path = (j,)+tail
                mask = tuple(((t+1)//2) % 2 for t in range(n+1))
                other = tuple(x ^ bit for x, bit in zip(path, mask))
                need(other[0] == j and other[-1] == tail[-1], "fixed boundaries")
                L = n + sum((x != y) ^ (t % 2 == 0)
                            for t, (x, y) in enumerate(zip(path, path[1:])))
                need(L == n+sum(x != y for x, y in zip(other, other[1:])), "bijection")
                L0 = n+sum(x != y for x, y in zip(path, path[1:]))
                need((L-L0) % 2 == 0, "same integer work residue")
                sign = (-1)**(sum(path[1:-1])+sum(x > y for x, y in zip(path, path[1:])))
                entries[path[-1]].append(ap(L) if sign == 1 else neg(ap(L)))
                mass += 2**(2*n-L)  # independent integer checksum at a different base
            need(mass == 3**n, "full tree length polynomial")
            c, s = step_products(k, True)
            need(tuple(map(total, entries)) == ((neg(s), c) if j else (c, s)),
                 "KE9 both columns")
            need(step_products(k, False) == (a, p), "original angle")
            need(add(mul(c, c), mul(s, s)) == one, "normalization")


def real_controls():
    P = (sqrt(5)-1)/2
    angle = acos(sqrt(P))
    q = P**2+4*P**10*sin(512*angle)**2
    D = 4*q*(1-q)
    # Find actual initial candidates numerically. The density proof,
    # not this finite search, establishes existence for every i.
    for i in (1, 2, 4):
        d = P**8/sqrt(i)
        for sign in (1, -1):
            for k in range(1, 250000):
                t = angle + k*(pi-4*angle)
                x, y = cos(t), sin(t)
                r = P*y*y/(x*x+P*y*y)
                if x > 0 and y > 0 and abs(r-q+sign*d) < .99*d*d:
                    break
            else:
                raise ArithmeticError("finite KE10 example")
            need(abs((x*x+y*y)-1) < 1e-12, "unit norm")
    def slope(x, r):
        return sin(asin(sqrt(x))-asin(sqrt(r))) / (
            2*sqrt(x*(1-x))*cos(asin(sqrt(x))-asin(sqrt(r))))
    for N in (0, 25):
        prior = None
        for n in (64, 1024, 16384):
            ds = [P**8/sqrt(i) for i in range(N+1, N+n+1)]
            H1, H2 = 2*fsum(ds), 2*fsum(d*d for d in ds)
            # Hostile same-sign second order displacement on both thresholds.
            thresholds = [q-sign*d+.9*d*d for d in ds for sign in (1, -1)]
            M, tau = 2*n, .01
            x = q+H1/(M*M)
            ls = [D*slope(x, r) for r in thresholds]
            U = fsum(map(abs, ls))
            need(abs(fsum(ls)-M*(x-q)) < 4*(H2+M*(x-q)**2), "KE12 signed")
            need(abs(U-H1) < 4*(H2+M*abs(x-q)), "KE12 absolute")
            signals = (abs(fsum(ls))/U, U/(M*tau), 1/U)
            if prior:
                need(all(new < old for new, old in zip(signals, prior)), "joint decrease")
            prior = signals
            # Positive and negative offsets must survive in the second scale.
            for field in (-.2, .2):
                x = q+tau*field
                dev = fsum(abs(D*slope(x, r)/tau-field) for r in thresholds)/M
                need(dev < 4*(H1/(M*tau)+tau*field**2), "KE14 independent sum")
            # A fixed nonsingular first coefficient does not tend to zero.
            need(D*slope(q, P**2/(1+P**2)) > .1, "canonical control")


if __name__ == "__main__":
    lattice()
    threshold()
    code()
    real_controls()
    print("KE: exact periodic row, conjugate barrier, full code and two scales passed")
