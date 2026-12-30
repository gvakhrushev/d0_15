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


def ring_transfer():
    # A periodic chain with one delivery edge. Test local incidence, stored
    # energy and invertibility at each step, including the nonuniform front.
    M, cap = 5, 3
    edges = [(i, (i+1) % M) for i in range(M)] + [(0, M)]

    def hop(n, b, sign):
        if abs(n+sign) > cap:
            return None
        return n+sign, b-2*sign*n-1

    assert hop(cap, 0, 1) is None and hop(-cap, 0, -1) is None
    for n0 in (-1, 0, 1):
        for direction in (1, -1):
            n = [n0]*M + [0]
            b = [cap**2-x*x for x in n]
            start = sum(b)
            pos = 0
            order = range(M) if direction == 1 else reversed(range(M))
            for j, e in enumerate(list(order)+[M], 1):
                sign = direction if e != M else 1
                src, dst = edges[e] if sign == 1 else edges[e][::-1]
                assert pos == src
                pos = dst
                old = n[e], b[e]
                n[e], b[e] = hop(*old, sign)
                assert hop(n[e], b[e], -sign) == old
                assert b[e] >= 0 and n[e]**2+b[e] == cap**2
                boundary = [0]*(M+1)
                for value, (u, v) in zip(n, edges):
                    boundary[v] += value
                    boundary[u] -= value
                assert boundary == [int(i == pos)-int(i == 0) for i in range(M+1)]
                x = min(j/M, 1)
                close(sum(a*a for a in n[:M]), M*((n0+direction*x)**2+x*(1-x)))
            assert sum(n[:M]) == M*(n0+direction)
            assert start-sum(b) == M*(1+2*n0*direction)+1
    print("Actual forward and reverse transfers, Gauss law and local energy checked")


def coherent_meter():
    # Use the path basis |+>, Y|+> and the ordinary ancilla basis.
    step = 1e-5
    for s in (-1, -0.3, 0, 0.8, 1):
        def read(angle):
            a, b = cos(angle/2), sin(angle/2)
            x, y, z = a, b*sqrt(1-s*s), b*s
            close(x*x+y*y+z*z, 1)
            # Y on path, X on ancilla. Costs 2 and 5 ticks.
            return 2*x*z, 3.5+1.5*(2*x*y)
        left, right = read(-step), read(step)
        phase, price_slope = [(v-u)/(2*step) for u, v in zip(left, right)]
        close(phase, s)
        close(phase**2 + (price_slope/1.5)**2, 1, 1e-9)

    # Opposite internal rotations must produce opposite bias signs.
    gamma = asin(p)
    def nearest(target, stride):
        return min(range(0, 90000, stride),
                   key=lambda k: abs(cexp(1j*(k*gamma-target))-1))

    def rot(k, x, y):
        a, b = cos(k*gamma), sin(k*gamma)
        return a*x-b*y, b*x+a*y

    m = nearest(pi/4, 1)
    for beta in (0.13, 0.01):
        k = nearest(beta/2, 2)
        for sign in (-1, 0, 1):
            angle = -0.45
            x, y = rot(-m, 1, cexp(1j*angle))
            x, y = rot(sign*k, x, -1j*y)
            x, y = rot(m, x, 1j*y)
            close((x.conjugate()*y).imag, sin(angle+sign*beta), 0.001)
    print("Coherent receipt tradeoff and detector bias orientation checked")


def correlated_cost():
    # Whole law of three words, a fresh hidden field for each sample.
    L = 2
    kappa = w*(1-r**L)/h
    choices = [(p, (0.53, -0.41, 0.7)), (p*p, (0.25, 0.39, -0.62))]

    def mixture(scale, offsets):
        joint = {}
        for weight, angles in choices:
            laws = [labels(L, scale*t+u) for t, u in zip(angles, offsets)]
            for a, b, c in product(*laws):
                prob = weight*laws[0][a]*laws[1][b]*laws[2][c]
                joint[a+b+c] = joint.get(a+b+c, 0) + prob
        close(fsum(joint.values()), 1)
        return bill(joint)

    null = mixture(1, [0]*3)
    component_bill = fsum(weight*sum(bill(labels(L, a)) for a in angles)
                          for weight, angles in choices)
    assert component_bill-null > 0.01
    for scale in (1, 0.2, 0.02):
        beta = 0.11*scale
        mean = scale*fsum(m*sum(a) for m, a in choices)
        second = scale**2*fsum(m*sum(t*t for t in a) for m, a in choices)
        for sign in (-1, 1):
            diff = mixture(scale, [sign*beta]*3)-mixture(scale, [0]*3)
            target = kappa*(sign*beta*mean + 1.5*beta**2)
            assert abs(diff-target) <= 12*kappa*beta*(second+3*beta**2)
    # A 2pi sheet is invisible to every setting.
    for u in (-0.35, 0, 0.35):
        close(bill(labels(L, u)), bill(labels(L, u+2*pi)))
    print("Joint cost with hidden correlations and invisible sheet checked")


def mixed(c):
    response = fsum(j*(c[j, 1]-c[j, -1]) for j in (1, -1))/4
    control = fsum(c[j, 1]+c[j, -1]-2*c[j, 0] for j in (1, -1))/2
    return response, control


def charge_price():
    # Box of length 2, transverse area 3, holding time 3. Equal oriented
    # cells are grouped exactly. Use the limiting success probability w.
    kappa = w/h
    length, area, time = 2, 3, 3
    K = length*time/area
    answers = []
    for eta in (1/r, 1/r+2*pi):
        Z = eta*kappa
        for n0 in (-1, 0, 2):
            for n in (4, 8, 16, 64):
                count = length*time*area*n**4
                beta = 1/(n*n*area)
                close(count*beta**2, K)
                def price_at(q, s):
                    return count*kappa*area_cost((q/Z+s)*beta)
                c = {(j, s): price_at(n0+j, s)+7+2*j
                     for j, s in product((-1, 1), (-1, 0, 1))}
                R, B = mixed(c)
                tol = 3*beta**2 + 1e-10
                close(R, K/eta, tol)
                close(B, kappa*K, tol)
                close(R/(4*pi*B), 1/(4*pi*Z), tol)
                close(price_at(n0+1, 0)+price_at(n0-1, 0)-2*price_at(n0, 0),
                      R*R/B, tol)
                # An orientation-dependent price of settings cannot be ignored.
                R1, B1 = mixed({(j, s): v+0.3*j*s for (j, s), v in c.items()})
                close(R1-R, 0.3)
                close(B1, B)
        answers.append((cexp(1j*eta), R, B))
    close(answers[0][0], answers[1][0])
    assert abs(answers[0][1]-answers[1][1]) > 0.1
    close(answers[0][2], answers[1][2], 1e-8)
    print("Same tick phases, different transfer responses", *(a[1] for a in answers))


def concentration():
    # Unit box, n^2 longitudinal-time positions. The treatment of the
    # maximum |sin t|=1 uses the continuous endpoint value for the price.
    def J(t):
        return log(2) if abs(sin(t)) == 1 else area_cost(t)

    def f(t):
        return 0. if abs(sin(t)) == 1 else cos(t)*log_ratio(sin(t))/2

    for u in (0.87, pi/2, 2*pi):
        assert abs(f(u)) < u
        for n in (8, 16, 32, 64):
            beta = 1/n**2
            for m in (1, n, n*n):
                x = u/m
                c = {(d, s): n*n*(m*J(d*x+s*beta)+(n*n-m)*J(s*beta))
                     for d, s in product((-1, 1), repeat=2)}
                for d in (-1, 1):
                    c[d, 0] = n*n*m*J(d*x)
                R, B = mixed(c)
                close(R, m*f(x), 4*m*beta**2 + 1e-8)
                if n == 64:
                    close(B, 1, 0.003)
                    if m == n*n:
                        close(R/B, u, 1e-5)
                    if m == 1:
                        close(R/B, f(u), 0.002)
    print("Localized, spread and full-turn flux controls checked")


# Each generator below is a*I+b*X+c*Z. Direct exponentiation in two
# dimensions tests the visibility identity without time discretization.
def compose2(u, v):
    return tuple(sum(u[2*i+k]*v[2*k+j] for k in range(2))
                 for i in range(2) for j in range(2))


def adj2(u):
    return tuple(u[i].conjugate() for i in (0, 2, 1, 3))


def wait2(H, n, t0):
    a, b, c = H(n)
    radius = sqrt(b*b+c*c)
    x = cos(t0*radius)
    y = -1j*sin(t0*radius)/radius if radius else 0
    return tuple(cexp(-1j*a*t0)*v for v in (x+y*c, y*b, y*b, x-y*c))


def compare_histories(H, n, t0):
    first = compose2(wait2(H, n-1, t0), wait2(H, n+1, t0))
    second = wait2(H, n, 2*t0)
    return compose2(adj2(second), first)


def visibility(H, t0, sectors):
    matrices = [compare_histories(H, n, t0) for n in sectors]
    phase = sum(m[0]+m[3] for m in matrices)/(2*len(matrices))
    unit = phase/abs(phase)
    defect = fsum(abs(x-y)**2 for m in matrices
                  for x, y in zip(m, (unit, 0, 0, unit)))/(2*len(matrices))
    close(defect, 2*(1-abs(phase)))
    return phase, defect/2


def history_controls():
    ns = tuple(range(-3, 4))
    def central(n):
        return 3+0.3*n+0.4*n*n, 0, 0.17+0.08*n

    def noncommuting(n):
        return 2+n*n, n, 1

    def nonquadratic(n):
        return n**4, 0, 0

    def missed(n):
        return n*n+max(n-1, 0), 0, 0

    for t0 in (0.019, 0.04, 0.13):
        z, loss = visibility(central, t0, ns)
        close(z, cexp(-0.8j*t0))
        assert loss < 1e-25
        assert visibility(missed, t0, ns)[1] > 1e-6
        assert visibility(missed, t0, tuple(k for k in ns if k != 1))[1] < 1e-25
        for n in ns:
            relative = compose2(adj2(wait2(central, n-1, t0)), wait2(central, n+1, t0))
            for i, sign in ((0, 1), (3, -1)):
                close(relative[i], cexp(-2j*t0*(0.3+0.08*sign+0.8*n)))
    for H, degree, dt in [(nonquadratic, 2, 0.001), (noncommuting, 4, 0.008)]:
        loss = visibility(H, dt, ns)[1]
        half = visibility(H, dt/2, ns)[1]
        assert half > 0
        close(loss/half, 2**degree, 0.003)
    for period in range(1, 9):
        profiles = {tuple((i+j) % period for j in range(period)) for i in range(32)}
        assert len(profiles) == period
    print("Full contrast, missing sectors and second/fourth order losses checked")


def drive_controls():
    # Two arms, the same four transfers. Both reservoir and flux return.
    def branch(wait_after, bias, scale, n0, t0):
        n, battery, phase, top = n0, 50, 1+0j, 100
        for j, shift in enumerate((1, -1, -1, 1), 1):
            battery -= 2*n*shift+1
            n += shift
            assert battery+n*n == 50+n0*n0 and 0 <= battery <= top
            if j in wait_after:
                energy = scale*(n*n+battery)
                if bias:
                    energy += scale*(top-battery)
                phase *= cexp(-1j*t0*energy)
        assert (battery, n) == (50, n0)
        return phase

    kappa = w/h
    for eta in (1/r, 1/r+2*pi, 2*pi/3):
        a = eta/(eta+2*pi)
        c = 1/(eta*kappa)
        for factor in (a, 1):
            curv = factor*c
            bill2 = kappa*curv**2
            close((eta/factor)*bill2, curv)
            for n in range(-4, 5):
                for bias in (False, True):
                    args = (bias, curv/2, n, 0.09)
                    phase = branch((1, 3), *args)/branch((2, 4), *args)
                    close(phase, cexp(-0.09j*curv) if bias else 1)

    # A common ladder, eta1=delta, eta2=4 delta in units hbar=1.
    delta = 2*pi/3
    length = 1/(2*kappa*4*delta**2)
    area = length**2
    close(length/(2*kappa*area), 4*delta**2)
    for m in (1, 4):
        close(length/(2*kappa*area*m*delta), (4//m)*delta)
    for n, j in product(range(-9, 10), repeat=2):
        assert ((4-1)*n*n*j) % 3 == 0
        close(cexp(-1j*j*4*delta*n*n), cexp(-1j*j*delta*n*n))
    assert abs(cexp(-0.5j*delta)-cexp(-2j*delta)) > 1.9
    print("Full reservoir cancellation, selective hold, scaled price and resonance checked")


def charge_history_cost():
    # Scalar shifts with a hidden two-state background. Compute the whole
    # law by grouping records by the number of successes and positive signs.
    # Conditional on these counts, the remaining labels are field independent.
    from math import lgamma
    def H(n):
        return 3+0.3*n+0.4*n*n, 0, 0.17+0.08*n

    kappa = w/h
    for side in (2, 3, 4, 5):
        cells = side**4
        beta = 1/(side*side)
        lf = [lgamma(k+1) for k in range(cells+1)]
        # Each pair of log ratios comes from a real holding experiment.
        def cost(n):
            m0 = compose2(adj2(wait2(H, n-1, beta/2)), wait2(H, n+1, beta/2))
            x, y = -m0[0].imag, -m0[3].imag
            lx, ly = log1p(-x), log1p(-y)
            dx, dy = log_ratio(x), log_ratio(y)
            entries = []
            for k in range(cells+1):
                base = (lf[cells]-lf[cells-k] + k*log(w/2)
                        + (cells-k)*log1p(-w))
                for j in range(k+1):
                    px, py = k*lx+j*dx, k*ly+j*dy
                    logmix = max(px, py)+log1p(exp(-abs(px-py)))-log(2)
                    entries.append(exp(base-lf[j]-lf[k-j]+logmix)*logmix)
            return fsum(entries)/h

        balance = cost(1)+cost(-1)-2*cost(0)
        z, _ = visibility(H, 0.1, (-1, 0, 1))
        c = -asin(z.imag)/0.1
        close(c, 0.8)
        close(balance, kappa*c*c, 2*beta**2)
        close(balance/c, kappa*c, 3*beta**2)
    print("Two hidden levels, charged histories to actual joint price", balance)


if __name__ == "__main__":
    gates()
    comparisons()
    fluctuation()
    transfer()
    source()
    boundary()
    lifts()
    ring_transfer()
    coherent_meter()
    correlated_cost()
    charge_price()
    concentration()
    history_controls()
    drive_controls()
    charge_history_cost()
