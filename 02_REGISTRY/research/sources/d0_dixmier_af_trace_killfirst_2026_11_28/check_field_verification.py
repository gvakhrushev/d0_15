"""Finite checks of FIELD_VERIFICATION_RU.md, no measured constants as inputs."""
import cmath
from fractions import Fraction as F
from itertools import product
import math
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE.")

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "04_CERTIFICATES"))
from golden_arithmetic import add, positive, powphi, scale, value

p = value(powphi(-1))
h = -math.log(p)
phi = 1/p


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def near(x, y, tag, tol=2e-10):
    require(math.isfinite(abs(x-y)) and abs(x-y) < tol, f"{tag}: {x} vs {y}")


def signed(x, y):
    return add(x, scale(-1, y))


def check_prefix():
    # Biased binary commands and a golden tail. For a deterministic
    # cutoff each prerecorded row matches the prefix of exactly one leaf.
    for m in range(1, 6):
        H = 2*m
        rows = list(product((1, 2), repeat=m))
        for law in (F(1, 5), F(2, 3), F(4, 5)):
            expected = F(0)
            blind = F(0)
            excess = 0.
            full = 0.
            for row in rows:
                a = row.count(1)
                b = m-a
                mass = law**a*(1-law)**b
                top = F(a, m)**a*F(b, m)**b
                require(top >= mass and not positive(signed(powphi(-H), (top, 0))),
                        "incorrect envelope")
                expected += mass
                blind += top
                excess += float(mass)*(math.log(float(mass))/h+sum(row))

                def walk(extra):
                    if positive(signed(scale(top, powphi(-extra)), powphi(-H))):
                        return walk(extra+1)+walk(extra+2)
                    risk = scale(mass, powphi(-extra))
                    require(not positive(signed(risk, powphi(-H))), "uncovered leaf")
                    return value(risk)*(sum(row)+extra)

                full += walk(0)
            require(expected == 1 and blind <= m+1, "total mass / number of types")
            require(H+excess-1e-10 <= full <= H+excess+math.log(float(blind))/h+2,
                    "blind work interval")
    print("Causal stop: all leaves for m=1..5 and three sources, exact risk")


def tau(x):
    a = x % 1.
    return -phi**2*math.expm1(-h*a)-a


def clock_check():
    # Infinite-tail formula (236) vs the affine upper envelope at a finite cut.
    for u in (-0.01, 0.001, 0.05):
        q = p+u
        for a in (0., .01, .3, .5, .99):
            shift = envelope = 0.
            for m, ref in ((q, p), (1-q, p*p)):
                x = m/ref
                y = math.log(x)/h
                shift += m*(y+tau(a+y)-tau(a))
                envelope += ref*max((j+phi**2*p**a)*x-phi**(j+2-a)
                                    for j in range(-5, 6))
            near(shift, envelope, "clock representation")
            if a == 0:
                near(shift, abs(u), "total variation cusp")
            if a == .5:
                near(shift, 0., "interior plateau")
    # Repeated joint sample of binary commands: exact binomial multiplicities.
    q = p+.05
    true_d = (q*math.log(q/p)+(1-q)*math.log((1-q)/(p*p)))/h
    for m in (1, 4, 32, 256):
        for a in (0., .37, .5):
            prices = []
            for k in range(m+1):
                mass = math.comb(m, k)*q**k*(1-q)**(m-k)
                y = (k*math.log(q/p)+(m-k)*math.log((1-q)/(p*p)))/h
                prices.append(mass*(y+tau(y+a)-tau(a)))
            require(abs(math.fsum(prices)-m*true_d) < 1, "bounded clock term")
    print("Clock: envelope, TV cusp, plateau, joint repetitions through 256")


def gaussian_excess(a, sigma):
    # Integrate (9) by splitting on every clock interval. If Y is normal
    # with mean v/2 and variance v, exp(-Y) tilts the mean to -v/2.
    def interval(start, end, center):
        z = math.sqrt(2)*sigma
        if start >= center:
            return .5*(math.erfc((start-center)/z)-math.erfc((end-center)/z))
        return .5*(math.erfc((center-end)/z)-math.erfc((center-start)/z))

    v = sigma**2/2
    lo = math.floor(a+(v-12*sigma)/h)
    hi = math.floor(a+(v+12*sigma)/h)
    total = []
    for k in range(lo, hi+1):
        left = (k-a)*h
        mass = interval(left, left+h, v)
        tilted = interval(left, left+h, -v)
        total.append((k+phi**2*p**a)*mass-phi**(k+2-a)*tilted)
    return math.fsum(total)


def gaussian_check():
    for s in (.03, .1, .5, 1.):
        price = gaussian_excess(0, s)
        # Independent sum of hinge payoffs (slope jumps of Psi at phi^j).
        def tail(k, center):
            return .5*math.erfc((k*h-center)/(math.sqrt(2)*s))
        v = s*s/2
        hinges = sum(tail(k, v)-phi**k*tail(k, -v) for k in range(1, 45))
        hinges += sum(phi**(-k)*tail(k, v)-tail(k, -v) for k in range(45))
        near(hinges, price, "Gaussian hinge representation")
        require(0 < price and abs(price-v/h) < 1, "clock envelope")
    near(gaussian_excess(0, .001)/.001, 1/math.sqrt(2*math.pi),
         "Gaussian small-field slope", 3e-8)
    near(gaussian_excess(.5, .01), 0, "Gaussian off-grid flatness")
    print("Weak field: two evaluations of Gaussian clock price, slopes at 0 and 1/2")


def multiply(x, y):
    return tuple(tuple(x[i][0]*y[0][j]+x[i][1]*y[1][j] for j in range(2))
                 for i in range(2))


def star(x):
    return tuple(tuple(x[j][i].conjugate() for j in range(2)) for i in range(2))


def gate(v, theta):
    return multiply(multiply(v, ((cmath.exp(1j*theta), 0), (0, 1))), star(v))


def probability(v, theta):
    row = gate(v, theta)[0]
    return .5*abs(row[0]+row[1])**2


def grid(v, count, amplitude):
    # Only F12 is nonzero. Each x1 value is repeated count^3 times.
    def potential(i):
        return amplitude*math.sin(2*math.pi*i/count)/(2*math.pi)
    terms = []
    for i in range(count):
        theta = (potential(i+1)-potential(i))/count
        t = 2*probability(v, theta)-1
        # Relative entropy of (AA, AB, BA, BB) to the zero-field law.
        terms.append(p**3*(math.log1p(-t*t)+2*t*math.atanh(t))/h)
    return count**3*math.fsum(terms)


def signal_check():
    g = ((math.sqrt(p), -p), (p, math.sqrt(p)))
    x = ((1, 0), (0, 1j))
    v1 = multiply(x, multiply(g, g))
    v2 = multiply(g, multiply(x, g))
    values = []
    for j, (v, slope) in enumerate(((v1, 2*p**4.5), (v2, p**1.5)), 1):
        for theta in (-2.4, -1., 0., .02, math.pi):
            u = gate(v, theta)
            identity = multiply(star(u), u)
            for i, k in product(range(2), repeat=2):
                near(identity[i][k], int(i == k), "unitarity")
                if theta == 0:
                    near(u[i][k], int(i == k), "zero field operator")
            s = probability(v, theta)
            law = [p*p, 2*p**3*s, 2*p**3*(1-s), p**4]
            near(sum(law), 1., "all outcomes")
            for length in (2, 3, 4):
                total = sum(m for m, l in zip(law, (2, 3, 3, 4)) if length == l)
                near(total, (1, 2, 1)[length-2]*p**length, "same work law")
        step = 1.e-5
        observed = (probability(v, step)-probability(v, -step))/(2*step)
        near(observed, slope, "gate derivative")
        info = 8*p**3*observed**2
        near(info, 32*p**12 if j == 1 else 8*p**6, "Fisher coefficient")
        require(0 < info <= 2*p**3, "phase response bound")
        values.append(info)
        target = info/(4*h)
        previous = math.inf
        for size in (8, 16, 32, 64, 128):
            computed = grid(v, size, 1.)
            error = abs(computed-target)
            require(error < previous, "refinement did not improve")
            previous = error
        near(computed, target, "continuum price", 0.0003*target)
        deriv = (grid(v, size, 1.+step)-grid(v, size, 1.-step))/(2*step)
        near(deriv, 2*target, "continuum variation", 0.001*target)
        print(f"Gate {j}: I/h={info/h:.10f}, grid={computed:.10f}, limit={target:.10f}")
    near(values[0]/values[1], 4*p**6, "unequal price response")
    power = ((1., 0.), (0., 1.))
    gamma = math.atan2(p, math.sqrt(p))
    for k in range(1, 65):
        power = multiply(g, power)
        v = multiply(x, power)
        observed = (probability(v, step)-probability(v, -step))/(2*step)
        near(8*p**3*observed**2, 2*p**3*math.sin(2*k*gamma)**2,
             "power family")
    near(p**3*(1/p+1/p**2), 1., "unit Fisher example")
    require(4*math.pi/h < 27 and positive(signed(scale(54, powphi(-3)), (F(88, 7), 0))),
            "one-probe ceiling")
    print(f"One-probe 4pi/h={4*math.pi/h:.10f}")


if __name__ == "__main__":
    check_prefix()
    clock_check()
    gaussian_check()
    signal_check()
