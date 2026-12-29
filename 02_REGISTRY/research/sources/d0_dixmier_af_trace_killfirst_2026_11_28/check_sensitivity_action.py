"""Small independent checks for SENSITIVITY_ACTION_RU.md (stdlib only)."""
from cmath import exp as cexp
from itertools import product
from math import asin, ceil, exp, isclose, log, log1p, pi, sin, sqrt

if not __debug__:
    raise SystemExit("Run without -O or -OO: checks use assert.")

p = (sqrt(5) - 1) / 2
h = -log(p)
w = 2*p**3


def close(a, b, tol=3e-11):
    assert abs(a-b) <= tol * (1 + abs(b)), (a, b, tol)


# Z[t,i], t^4=1-t^2. Eight integer coefficients of 1,i,t,it,...,it^3.
class Ring:
    def __init__(self, coeffs):
        self.a = tuple(coeffs)
        assert len(self.a) == 8

    def __eq__(self, other):
        return self.a == other.a

    def __neg__(self):
        return Ring(-x for x in self.a)

    def __add__(self, other):
        return Ring(x+y for x, y in zip(self.a, other.a))

    def __mul__(self, other):
        coeff = [0]*14
        for j, x in enumerate(self.a):
            for k, y in enumerate(other.a):
                deg, imag = j//2 + k//2, j%2 + k%2
                coeff[2*deg + imag%2] += (-1 if imag == 2 else 1)*x*y
        for index in range(13, 7, -1):
            coeff[index-8] += coeff[index]
            coeff[index-4] -= coeff[index]
        return Ring(coeff[:8])

    def star(self):
        return Ring((-x if j%2 else x) for j, x in enumerate(self.a))

    def number(self):
        return sum(x * (1j if j%2 else 1) * sqrt(p)**(j//2)
                   for j, x in enumerate(self.a))


def unit(j):
    return Ring(int(k == j) for k in range(8))


O, I, t = unit(0), unit(1), unit(2)
Z = O + (-O)
P = t*t
G = [[t, -P], [P, t]]
X = [[O, Z], [Z, I]]
eye = [[O, Z], [Z, O]]


def adjoint(a):
    return [[x.star() for x in row] for row in zip(*a)]


def mul(a, b):
    assert len(a[0]) == len(b)
    return [[sum((x*y for x, y in zip(row, col)), Z) for col in zip(*b)]
            for row in a]


def program(word):
    a = eye
    for gate in word:
        a = mul(a, {"G": G, "X": X}[gate])
    return a


def gates():
    assert P + P*P == O and I*I == -O
    assert mul(adjoint(G), G) == eye
    assert program("GGXXGX") == program("GXXX")
    gamma = asin(p)
    scores = []
    for word, k in [("GGGXXX", 3), ("GGXXGX", 1)]:
        a = program(word)
        assert mul(adjoint(a), a) == eye
        x, y = a[0]
        assert (x+y).star()*(x+y) == O
        slope = ((x+y).star()*I*y).number().real
        close(2*slope, -sin(2*k*gamma))
        scores.append(w*4*slope**2)
        for ang in (-1.2, -0.4, 0, 0.4, 1.2):
            close(abs(x.number() + y.number()*cexp(1j*ang))**2,
                  1-sin(2*k*gamma)*sin(ang))
    assert min(scores) > 0 and not isclose(*scores)

    a = [[P, -I*P], [P, I*P], [P*t, Z], [Z, P*t]]
    assert mul(adjoint(a), a) == eye
    assert mul(adjoint(a[2:]), a[2:]) == [[P*P*P, Z], [Z, P*P*P]]
    for sign, row in zip((1, -1), a):
        b = I if sign > 0 else -I
        assert mul(adjoint([row]), [row]) == [
            [P*P, -b*P*P], [b*P*P, P*P]]
    b = mul(a, X)
    b[3] = [-I*x for x in b[3]]

    def rotate(j, k, gate):
        b[j-1], b[k-1] = mul(gate, [b[j-1], b[k-1]])

    rotate(1, 3, adjoint(G))
    rotate(1, 2, adjoint(G))
    assert b == [[O, Z], [Z, -t], [Z, -P*P], [Z, t*P]]
    rotate(4, 3, G)
    b[1] = [-x for x in b[1]]
    rotate(2, 4, adjoint(G))
    assert b == eye + [[Z, Z], [Z, Z]]
    print("Exact port identities and unequal sensitivities", *scores)


def price(word):
    return len(word)+word.count("B")


def labels(L, angle):
    # Each failed attempt is retained. The B in the suffix records j.
    result = {"A"*(L+3): p**2, "B"*(L+3): p**4}
    for j in range(L+1):
        for sign, name in [(1, "AB"), (-1, "BA")]:
            weight = p**2*(1+sign*sin(angle)) if j < L else 0.5
            result[name+"A"*j+"B"+"A"*(L-j)] = w*p**(3*j)*weight
    assert len(result) == 2*L+4
    assert {price(k) for k in result} == {L+3, L+5, 2*(L+3)}
    close(sum(result.values()), 1)
    return result


def kl(q, r):
    return sum(x*log(x/r[k]) for k, x in q.items())


def comparisons():
    for L in (1, 2, 4, 10, 20):
        null = labels(L, 0)
        ref = {k: p**price(k) for k in null}
        target = w*(1-p**(3*L))
        for t0 in (0.01, 0.45, 1.3, 2.4):
            a, b = labels(L, t0), labels(L, -t0)
            scores = {k: (a[k]-b[k])/(2*sin(t0)) for k in a}
            fi = sum(d*d/null[k] for k, d in scores.items())
            close(fi, target)
            win = sum(max(a[k], b[k]) for k in a)/2
            close(win, (1+target*sin(t0))/2)
            v = (win-0.5)*2/(w*sin(t0))
            assert w*v*v <= fi+1e-13 <= w+2e-13
            close(kl(a, ref)-kl(null, ref), kl(a, null))
            # Changing only the positive tariff defeats the subtraction.
            skew = {k: x*(p if k[:2] == "AB" else 1) for k, x in ref.items()}
            assert abs(kl(a, skew)-kl(null, skew)-kl(a, null)) > 1e-5
        delta = 0.0005
        close(2*kl(labels(L, delta), null)/delta**2, target, 4e-8)
    assert w*w < w
    close(1-p**3, 2*p*p)
    print("Full records, sector loss, stopping tails and paired charges checked")


def tail(cut):
    # Aggregate every path to the stopping frontier by its cost.
    mass = [1.] + [0.]*(cut+1)
    for j in range(cut):
        mass[j+1] += p*mass[j]
        mass[j+2] += p*p*mass[j]
    close(sum(mass[cut:]), 1)
    return [(cut, mass[cut]), (cut+1, mass[cut+1])]


def clock(q, m, early):
    K = len(next(iter(q)))*m
    H = 2*K
    beta = p**H
    coin = beta/2 if early else 0.
    # With this early branch, buy two extra ticks of safety otherwise.
    threshold = H + (2 if early else 0)
    delta = 2*K*2**(K-1)*beta
    ref = {k: p**price(k) for k in q}
    total = time = residual = mgf = extra = worst = 0.
    for record in product(q, repeat=m):
        prob = 1.
        for k in record:
            prob *= q[k]
        length = price("".join(record))
        info = sum(log(q[k]/ref[k])/h for k in record)
        bound = max(prob, p**length)
        cut = max(0, ceil(threshold + log(bound)/h - 1e-12))
        risk = coin + (1-coin)*prob*p**cut
        worst = max(worst, risk)
        # T=0 on the coin branch, completion J reads all K.
        paths = [(coin, 0, length)]
        paths += [((1-coin)*mass, length+j, 0) for j, mass in tail(cut)]
        for conditional, T, J in paths:
            mass = prob*conditional
            R = T-H-info
            total += mass
            time += mass*T
            extra += mass*J
            residual += mass*abs(R)
            mgf += mass*exp(-h*(R+J))
    close(total, 1)
    assert worst <= beta*(1+1e-11)
    assert mgf <= 1+1e-11 and extra <= delta+1e-13
    assert residual <= time-H-m*kl(q, ref)/h+2*delta+2/h+1e-10
    if not early:
        assert worst > beta*p
        assert time-H-m*kl(q, ref)/h <= log(2)/h+2+1e-10


def fluctuation():
    for angle in (-0.4, 0, 0.6):
        for m in (1, 2, 3, 4):
            for early in (False, True):
                clock(labels(1, angle), m, early)
    print("Actual stopping costs, adversarial risks and residuals checked")


def log_ratio(x):
    return log1p(x)-log1p(-x)


def area_cost(theta):
    x = sin(theta)
    return ((1+x)*log1p(x)+(1-x)*log1p(-x))/2


def transfer():
    # Constant flux density in one plane. All identical cells are summed.
    field = -0.71
    for L in (1, 3, 8):
        coeff = w*(1-p**(3*L))/h
        for n in (4, 8, 32, 128):
            def energy(f):
                return coeff*n**4*area_cost(f/n**2)
            step = 1e-4
            variation = (energy(field+step)-energy(field-step))/(2*step)
            close(energy(field), coeff*field**2/2, 0.1/n**4)
            close(variation, coeff*field, 0.2/n**4 + 1e-8)
    for angle in (0.1, -0.05, 0.01, -0.005):
        a = labels(3, angle)
        b = labels(3, 0)
        charge = {k: log(a[k]/b[k])/h for k in a}
        phase = h*(charge["ABBAAA"]-charge["BABAAA"])/2
        close(phase, log_ratio(sin(angle))/2)
        close((phase-angle)/angle**3, 1/6, angle**2/10)
        assert abs(cexp(1j*phase)-cexp(1j*angle)) > 1e-9
    for k in range(-100, 101):
        close(cexp(1j*h*k), cexp(1j*(h+2*pi)*k))
    close(cexp(1j*h/2), -cexp(1j*(h+2*pi)/2))
    assert 4*pi*p**3 < 2*pi*sqrt(w) < 2*pi
    print("Local action transfer", h/2, "inverse coupling", 4*pi*p**3)
    step = 16*pi*pi*p**3/h
    print("Smallest next term at first cutoff", step*(2+p*p)*(1-p**3))
    for sign in (1, -1):
        print("Clock orientation", sign, "first positive terms",
              [step*(k+sign*p*p) for k in range(4) if k+sign*p*p > 0])


if __name__ == "__main__":
    gates()
    comparisons()
    fluctuation()
    transfer()
