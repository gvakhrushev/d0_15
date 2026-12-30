"""Exact tests in Z[t,i], t^4+t^2=1 and t positive. No float decisions."""
from dataclasses import dataclass
from itertools import product


def require(ok, label):
    if not ok:
        raise ValueError(label)


def compare(left, right):
    return int(left > right) - int(left < right)


def signed_sum(x, y, gap):
    """Signs of two summands and of the difference of their squares."""
    if x == 0 or x == y:
        return y
    if y == 0:
        return x
    return x * gap


def sign_p(a, b):
    """Sign of 2(a+b*p) = (2a-b) + b sqrt(5)."""
    u = 2 * a - b
    return signed_sum(compare(u, 0), compare(b, 0), compare(u*u, 5*b*b))


@dataclass(frozen=True)
class Real:
    """Coefficients in the order 1, t, p, pt."""
    a: int = 0
    b: int = 0
    c: int = 0
    d: int = 0

    def coeff(self):
        return self.a, self.b, self.c, self.d

    def __add__(self, other):
        return Real(*(x + y for x, y in zip(self.coeff(), other.coeff())))

    def __neg__(self):
        return Real(*(-x for x in self.coeff()))

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        v = [0] * 7
        for j, x in enumerate(self.coeff()):
            for k, y in enumerate(other.coeff()):
                v[j+k] += x*y
        for k in (6, 5, 4):
            v[k-4] += v[k]
            v[k-2] -= v[k]
        return Real(*v[:4])

    def __rmul__(self, k):
        return Real(*(k*x for x in self.coeff()))

    def sq(self):
        return self * self

    def sigma(self):
        return Real(self.a, -self.b, self.c, -self.d)

    def sign(self):
        x, y = Real(self.a, 0, self.c), Real(self.b, 0, self.d)
        gap = x.sq() - P*y.sq()
        return signed_sum(sign_p(self.a, self.c), sign_p(self.b, self.d),
                          sign_p(gap.a, gap.c))


O, I, T, P = Real(), Real(1), Real(0, 1), Real(0, 0, 1)


@dataclass(frozen=True)
class Port:
    re: Real = O
    im: Real = O

    def __add__(self, other):
        return Port(self.re + other.re, self.im + other.im)

    def __neg__(self):
        return Port(-self.re, -self.im)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        return Port(self.re*other.re - self.im*other.im,
                    self.im*other.re + self.re*other.im)

    def j(self):
        return Port(-self.im, self.re)

    def sigma(self):
        return Port(self.re.sigma(), self.im.sigma())

    def weight(self):
        return self.re.sq() + self.im.sq()


EMPTY, UNIT, C, S = Port(), Port(I), Port(T), Port(P)


def gate(z, a, b, co=C, si=S):
    v = list(z)
    v[a], v[b] = co*z[a] - si*z[b], si*z[a] + co*z[b]
    return tuple(v)


def phase(z, a):
    v = list(z)
    v[a] = z[a].j()
    return tuple(v)


def flip(z, a):
    return phase(phase(z, a), a)


def inverse(z, a, b):
    return flip(gate(flip(z, b), a, b), b)


def weights(z):
    return tuple(x.weight() for x in z)


def conjugate(z):
    return tuple(x.sigma() for x in z)


def mix(z, k, n):
    """Integers k,n with lambda = k/n. Returns n times the probability."""
    return tuple((n-k)*v + k*w for v, w in zip(weights(z), weights(conjugate(z))))


def total(v):
    return sum(v, O)


def prepare(q):
    return gate(gate((q, EMPTY, EMPTY), 0, 1), 1, 2)


def probe(q=UNIT):
    """Precisely three splitters, even in every row of the joint test."""
    return gate(prepare(q), 0, 1)


def dark(n):
    """Realize the four blocks by exact powers, using Z G^r Z for G^-r."""
    z = (UNIT, EMPTY, EMPTY)

    def run(v, a, b, r):
        x, y = C, S
        while r:
            if r & 1:
                v = gate(v, a, b, x, y)
            x, y = x*x - y*y, x*y + y*x
            r //= 2
        return v

    z = run(z, 0, 1, 4*n)
    z = run(z, 1, 2, 2*n)
    z = flip(run(flip(z, 1), 0, 1, 4*n), 1)
    return flip(run(flip(z, 2), 0, 2, 2*n), 2)


def check_field():
    require(T*T == P and P + P*P == I, "wrong golden root")
    require(T*(T + T*P) == I, "nonunit")
    require((1000*T - 786*I).sign() == (787*I - 1000*T).sign() == 1, "t")
    require((1000*P - 618*I).sign() == (619*I - 1000*P).sign() == 1, "p")
    for args in product(range(-2, 3), repeat=4):
        x = Real(*args)
        require(x.sq().sign() == int(x != O), "positive square")
        require(x.sign() == -(-x).sign() and (x.sign() == 0) == (x == O), "sign")
        require(x.sigma().sigma() == x, "involution")
        require(x.sigma().sq() == x.sq().sigma(), "ring map")
    require((I - T).sign() == 1 and (T - I).sign() == -1, "sign flip")
    print("field: 625 integer tuples, inversion, order, conjugation")


def check_gates():
    # Exhaust a short two-wire set, including local phases and real swaps.
    pairs = {(UNIT, EMPTY)}
    for _ in range(6):
        pairs |= {f(v) for v in pairs for f in
                  (lambda w: gate(w, 0, 1), lambda w: phase(w, 0),
                   lambda w: phase(w, 1), lambda w: w[::-1])}
    for u in pairs:
        require(total(weights(u)) == I, "normalization")
        require(weights(u) == weights(conjugate(u)), "two ports")
        require(inverse(gate(u, 0, 1), 0, 1) == u, "inverse")
        x, y = u
        # Combination of two scaled copies implements addition, no free sum.
        r = gate((C*C*x, -C*y), 0, 1)
        require(r[0] == C*C*C*(x+y), "addressable sum")
        doubled = gate(gate((x, EMPTY, EMPTY), 0, 1), 0, 2)
        require(doubled[0] == doubled[1] == S*x, "equal daughters")
        require(total(weights(doubled)) == x.weight(), "parked branch")
    tie = gate(gate((UNIT, EMPTY, EMPTY), 0, 1), 0, 2)
    require(tie == (S, S, C*S), "equal first two components")
    middle = gate(tie, 2, 1)
    require(middle == (S, C, EMPTY), "second basis preparation")
    require(gate(middle, 0, 1) == (EMPTY, UNIT, EMPTY), "four positive splitters")
    print("two ports:", len(pairs), "distinct signal pairs, exact inverse and scaled sum")

    z = gate((UNIT, EMPTY, EMPTY), 0, 1)
    w = gate(z, 1, 2)
    require(z[0] == w[0] and weights(z)[0] == weights(w)[0], "old question")
    require(total(x.sq() for x in weights(z)) == P.sq() + P.sq().sq(), "fourth before")
    fourth_change = total(x.sq() for x in weights(z)) - total(x.sq() for x in weights(w))
    require(fourth_change == 2*P*P.sq()*P.sq().sq() and fourth_change.sign() == 1,
            "fourth power must change the spectator")
    # Local history can violate E. A classical tag takes the first nonempty
    # member of each pair when it was inside that pair, otherwise stays put.
    twin = gate(z, 0, 2)
    require(twin[0] == twin[1] != EMPTY, "indistinguishable channels")
    require(weights(twin)[0] == weights(twin)[1], "twin test")
    require(weights(twin)[0] != I, "history tag 1 would fail E")
    print("rejected: normalized fourth power by N, first surviving tag by E")


def check_probe():
    w = probe()
    v = gate(flip(prepare(UNIT), 1), 0, 1)
    after = flip(w, 1)
    require(after[0] == w[0] and after[1] == -w[1], "phase after")
    b, d = weights(w)[0], weights(v)[0]
    g = d - b
    require(w[0] == Port(P - P.sq()*T) and v[0] == Port(P + P.sq()*T), "phase")
    require(w[1] == Port(T*P + P.sq()) and w[2] == Port(P.sq()), "other outcomes")
    require(d == b.sigma() and d.sigma() == b, "opposite order")
    require(b + d == 4*P.sq()*P and g == 4*P.sq()*P*T, "contrast")
    require((I-2*b).sign() == (2*d-I).sign() == (I-b-d).sign() == 1, "one bit")
    require(any((b.b, b.d)) and any((d.b, d.d)), "finite-state field obstruction")
    # One single history-dependent rule need not preserve the contrast.
    before_input, after_input = flip(prepare(UNIT), 1), prepare(UNIT)
    require(weights(before_input) == weights(conjugate(before_input)) and
            weights(after_input) == weights(conjugate(after_input)), "no earlier separation")
    choose = lambda x: int(x[1].re.sign() < 0)
    require(mix(v, choose(before_input), 1)[0] == mix(after, choose(after_input), 1)[0],
            "contextual contrast")
    require((2*w[1].re - I).sign() == 1 and (I-w[1].re).sign() == 1, "coarse answer")
    require((64*weights(w)[1] - I).sign() == (I - 64*weights(conjugate(w))[1]).sign() == 1,
            "early second answer")
    require(all(y.b == y.d == 0 and y.a % 2 == y.c % 2 == 0 for y in mix(w, 1, 2)),
            "mixture in Z[p]")

    # The actual word in each row. No postselection or product-response input.
    grid = tuple(y for x in w for y in probe(x))
    require(grid == tuple(x*y for x in w for y in w), "coherent product")
    require(total(weights(grid)) == total(weights(conjugate(grid))) == I, "two norms")
    for k in range(9):
        n = 8
        cells = mix(grid, k, n)
        q = mix(w, k, n)[0]
        require(total(cells) == n*I, "one joint record")
        require(total(cells[:3]) == total(cells[::3]) == q, "marginals")
        require(q == n*b + k*g, "mixture inference")
        h = n*cells[0] - q.sq()
        require(h == (q-n*b)*(n*d-q) == (k*(n-k))*g.sq(), "covariance")
        require((h == O) == (k == 0 or k == n), "drop the joint test")
        require(((h == O) and (n*I - 2*q).sign() >= 0) == (k == 0), "purity and sign")
        # Build J, M and K of 00.3c directly by summing the binary table.
        joint = {(a, c): total(x for j, x in enumerate(cells)
                               if (j//3 == 0) == a and (j % 3 == 0) == c)
                 for a, c in product((True, False), repeat=2)}
        row = {a: joint[a, True] + joint[a, False] for a in (True, False)}
        col = {c: joint[True, c] + joint[False, c] for c in (True, False)}
        j2 = total(x.sq() for x in joint.values())
        m3 = total(x*row[a]*col[c] for (a, c), x in joint.items())
        k4 = total(x.sq() for x in row.values())*total(y.sq() for y in col.values())
        require(n*n*j2 - 2*n*m3 + k4 == 4*h.sq(), "observable defect")
    require(probe(UNIT.j().j().j().j()) == w, "same signal after four turns")
    require(mix(w, 1, 1)[0] != mix(w, 0, 1)[0], "command memory can break T")
    print("three ports: b < 1/2 < d, nine mixtures, four-copy equality test")


def check_dark():
    for n, inv_radius2, inv_click, inv_spill in ((10, 10**3, 10**5, 10**2),
                                                (524, 10**9, 10**16, 10**8)):
        w = dark(n)
        v = conjugate(w)
        require(total(weights(w)) == total(weights(v)) == I, "both norms")
        radius2 = (w[0]-UNIT).weight() + w[1].weight() + w[2].weight()
        require((I - inv_radius2*radius2).sign() == 1, "ordinary Euclidean ball")
        require((I - inv_click*w[2].weight()).sign() == 1, "near-empty port")
        require((I - inv_spill*(I - v[2].weight())).sign() == 1, "bright conjugate")
        require(w[2] != EMPTY and v[2] != EMPTY, "no false zero")
        # Mark a single port in a nondegenerate old word and undo only that word.
        u = gate(gate(gate((UNIT, EMPTY, EMPTY), 0, 1), 1, 2), 0, 1)
        acted = (u[0]*w[0], u[1], u[2], u[0]*w[1], u[0]*w[2])
        restored = inverse(inverse(inverse(acted, 0, 1), 1, 2), 0, 1)
        require(u[1].weight() != u[1].sigma().weight(), "retained anchor")
        require(restored[4] == acted[4] and restored[4] != EMPTY, "untouched question")
        dist2 = (restored[0] - UNIT).weight() + total(weights(restored[1:]))
        require(dist2 == u[0].weight()*radius2, "return to fiducial")
        for k in (0, 1, 3):
            require(mix(u, k, 3)[1] == mix(acted, k, 3)[1], "forced parameter")
            require(mix(acted, k, 3)[4] == mix(restored, k, 3)[4], "return N")
        print("n =", n, "G =", 12*n, "radius^2 <", "1/"+str(inv_radius2),
              "click < 1/"+str(inv_click), "conjugate > 1 - 1/"+str(inv_spill))


if __name__ == "__main__":
    check_field()
    check_gates()
    check_probe()
    check_dark()
