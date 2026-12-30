"""Small independent checks for SENSITIVITY_ACTION_RU.md (stdlib only)."""
from cmath import exp as cexp
from itertools import permutations, product
from math import asin, ceil, cos, exp, fsum, isclose, log, log1p, pi, sin, sqrt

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
    return time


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


# Source work. Test the physical code on complete records, independently
# of the formula for its gain. All words have their actual prefix price.
r = p**3
heads = ("AA", "AB", "BA", "BB")
costlier = ("AA", "AB", "BB", "BA")
reversed_order = ("AA", "BB", "AB", "BA")


def marked(rules, angle):
    L = len(rules)
    out = {}
    for name, prob in labels(L, angle).items():
        suffix = name[2:]
        if suffix.count("B") == 1 and suffix.index("B") < L:
            perm = rules[suffix.index("B")]
            assert sorted(perm) == list(heads)
            name = perm[heads.index(name[:2])] + suffix
        assert name not in out
        out[name] = prob
    close(sum(out.values()), 1)
    return out


def gain(rules):
    return (1-r)*fsum(r**(j+1)*(price(x[2])-price(x[1]))
                      for j, x in enumerate(rules))


def bill(q):
    return kl(q, {k: p**price(k) for k in q}) / h


def change(rules, angle):
    return bill(marked(rules, angle))-bill(marked(rules, 0))


def source():
    differences = set()
    for perm in permutations(heads):
        differences.add(price(perm[2])-price(perm[1]))
        rules = (perm, reversed_order, heads)
        for angle in (-0.6, 0.14, 0.62):
            inc = change(rules, angle)-change((heads,)*3, angle)
            close(inc, -gain(rules)*sin(angle))
    assert differences == set(range(-2, 3))
    for L in range(1, 10):
        gains = [gain(s) for s in product((costlier, reversed_order), repeat=L)
                 if s[0] == costlier]
        close(min(gains), r*(1-2*r+r**L))
        close(max(gains), r*(1-r**L))
        assert min(gains) > 0
        assert marked((costlier,)*L, 0) == marked(
            (costlier,)+(reversed_order,)*(L-1), 0)
    # Symmetric code has zero source. Marking can change the actual price.
    assert gain((heads,)) == 0 < gain((costlier,))
    assert marked((costlier,), 0) != marked((heads,), 0)
    for m in (1, 2, 3, 4, 5):
        def elapsed(rule):
            return (clock(marked((rule,), 0.8), m, False)
                    -clock(marked((rule,), 0), m, False))/m
        observed = elapsed(costlier)-elapsed(heads)
        expected = -gain((costlier,))*sin(0.8)
        assert abs(observed-expected) <= 2*(log(2)/h+2)/m + 1e-11
    print("All prefix permutations, finite paid series and sign schedules checked")
    print("Single-tick gap, limiting inverse bounds", 8*pi/h, 8*pi/(h*(1-2*r)))


# Exact line integrals along axis edges of A=(0,x(1+y^2+z),xy).
def edge(a, b):
    x, y, z = a
    u, v, t0 = b
    assert sum(s != t for s, t in zip(a, b)) == 1
    return x*((v-y)*(1+z)+(v**3-y**3)/3 + y*(t0-z))


def surface(n, walls):
    # The top face plus four outward walls has the same boundary as the
    # bottom with positive z normal. Ordered axes encode face orientation.
    planes = [(2, int(walls), 0, 1)]
    if walls:
        planes += [(0, 0, 2, 1), (0, 1, 1, 2),
                   (1, 0, 0, 2), (1, 1, 2, 0)]
    for fixed, value, first, second in planes:
        for j, k in product(range(n), repeat=2):
            vertices = []
            for dj, dk in ((0, 0), (1, 0), (1, 1), (0, 1)):
                vertex = [0.]*3
                vertex[fixed] = value
                vertex[first], vertex[second] = (j+dj)/n, (k+dk)/n
                vertices.append(vertex)
            yield fsum(edge(a, b) for a, b in zip(vertices, vertices[1:]+vertices[:1]))


def boundary():
    # A nonlinear angle law, the sum of the true edge fluxes, and its variation.
    for walls in (False, True):
        for n in (2, 4, 8, 16, 32):
            flux = list(surface(n, walls))
            close(fsum(flux), 4/3)
            a = -0.85
            angle = fsum(sin(a*x) for x in flux)
            slope = fsum(x*cos(a*x) for x in flux)
            third = fsum(abs(x)**3 for x in flux)
            assert abs(angle-4*a/3) <= abs(a)**3 * third/6 + 1e-12
            assert abs(slope-4/3) <= a*a * third/2 + 1e-12
            assert third*n**4 <= 5*3**3 + 1e-10
            if n == 4:
                # Sum the actual entropy differences on the two surfaces.
                selected = (costlier, reversed_order)
                paid = fsum(change(selected, a*x)-change((heads, heads), a*x)
                            for x in flux)
                close(paid, -gain(selected)*angle)
    print("Two spanning surfaces, nonlinear remainder and variation checked")


def registered(n, lam, angle):
    """Fresh golden register, retained alongside the full two-attempt record."""
    q, fraction = {}, 0.
    take = True
    for bits in product("AB", repeat=n):
        tag = "".join(bits)
        mass = p**price(tag)
        take = take and fraction+mass <= lam+1e-14
        if take:
            fraction += mass
        rules = ((costlier if take else reversed_order),)*2
        for name, prob in marked(rules, angle).items():
            q[tag+name] = mass*prob
    close(sum(q.values()), 1)
    assert -1e-12 < lam-fraction <= p**n + 1e-12
    return q, fraction


def compile_gain(g, L):
    # For test inputs in the interior. Nearest centers cover since 5r>1.
    x = g/r
    rules = []
    for _ in range(L):
        d = min(range(-2, 3), key=lambda a: abs(x-(1-r)*a))
        x = (x-(1-r)*d)/r
        assert abs(x) <= 2+1e-10
        perm = next(v for v in permutations(heads) if price(v[2])-price(v[1]) == d)
        rules.append(perm)
        assert abs(g-gain(rules)) <= 2*r**(len(rules)+1)+1e-14
    return rules


def lifts():
    lam = (1+1/(1+2*pi*r))/2
    for n in (2, 5, 8):
        a, f = registered(n, lam, 0.4)
        b, _ = registered(n, lam, 0)
        c, _ = registered(n, 1, 0)
        assert b == c
        source_term = bill(a)-bill(b)-change((heads, heads), 0.4)
        close(source_term, -r*(1-r**2)*(2*f-1)*sin(0.4))
    g1, g2 = r, r*(2*lam-1)
    close(1/g2-1/g1, 2*pi)
    for j in range(-10, 11):
        close(cexp(1j*j/g1), cexp(1j*j/g2))
    # A fixed real work separates the pair, each own matching work does not.
    for theta in (0.12, -0.32, 0.8):
        phase = cexp(-1j*theta)
        assert abs(cexp(-1j*g1*theta/g2)-phase) > 0.05
        for g in (g1, g2):
            close(cexp(-1j*g*theta/g), phase)
    assert 5*r > 1 and 12*p**5 > 1
    for g in (-1.4*r, 0, g1, g2):
        close(gain(compile_gain(g, 21)), g)
    for k in (0, 1, 2, 5, 13):
        coeff = 1/(2*pi*(k+p*p))
        rules = compile_gain(coeff, 22)
        value = gain(rules)
        assert 0 < value < 2*r
        close(cexp(1j/value), cexp(2j*pi*p*p), 2e-9)
        close(change(rules, -0.2)-change((heads,)*len(rules), -0.2),
              -value*sin(-0.2))
    print("Retained register, real work and bounded digit expansions checked")


if __name__ == "__main__":
    gates()
    comparisons()
    fluctuation()
    transfer()
    source()
    boundary()
    lifts()
