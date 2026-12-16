"""Exact finite split, position shifts and signed merge on KR5--7.

The CXs are deterministic elementary permutations on *separate* leaf lanes.
They are not recursively expanded KR5 monomials. Conditional routing and
physical pricing of those lanes are assumptions. This is one logical step,
not a bound on the heat of a longer implementation.
"""
from itertools import product


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


class Z:
    """Integers a+b*p with p>0, p+p^2=1."""
    def __init__(self, a, b=0):
        self.a, self.b = a, b

    def __add__(self, t):
        return Z(self.a+t.a, self.b+t.b)

    def __sub__(self, t):
        return Z(self.a-t.a, self.b-t.b)

    def __mul__(self, t):
        if isinstance(t, int):
            return Z(self.a*t, self.b*t)
        return Z(self.a*t.a+self.b*t.b, self.a*t.b+self.b*(t.a-t.b))

    def __eq__(self, t):
        return (self.a, self.b) == (t.a, t.b)

    def __lt__(self, t):
        u = t-self
        a, b = 2*u.a-u.b, u.b
        if a >= 0 and b >= 0:
            return bool(a or b)
        if a <= 0 and b <= 0:
            return False
        return a*a > 5*b*b if a > 0 else a*a < 5*b*b

    def __repr__(self):
        return f"({self.a},{self.b})"


zero, one = Z(0), Z(1)
p = {0: one, 1: Z(0, 1)}
for k in range(1, 40):
    p[k+1] = p[k]*p[1]
    p[-k] = p[1-k]*Z(1, 1)


def memory(tag, i):
    # Translation by (1,tag) on Z/4 x F_2^8. All 238 possible leaf names
    # and their inverses are distinct on a one-step horizon.
    return (((i//256+1) % 4)*256) + ((i % 256) ^ tag)


def schedule(tag):
    for b in range(256):
        i = b
        for _ in range(3):
            i = memory(tag, i)
            yield b, i
            yield i, b
            yield b, i
        need(memory(tag, i) == b, "length-four cycle")


def check_memory():
    # The rows encode all 1024 input bits symbolically. Every intermediate
    # CX is its own inverse, although it need not preserve Hamming weight.
    basis = [1 << i for i in range(1024)]
    names = set()
    # Character (-1)^(tag mod 2), as a parity mask on odd-weight words.
    # The pulled mask at every prefix is transported by the actual CX.
    color = sum(basis[1::2])
    all_bits = sum(basis)
    for tag in range(7*34):
        rows, mask = basis.copy(), color
        gates = list(schedule(tag))
        need(len(gates) == 2304, "unequal gate count")
        for c, t in gates:
            rows[t] ^= rows[c]
            mask ^= ((mask >> t) & 1) << c
        need(mask == (color ^ (all_bits if tag % 2 else 0)), "endpoint color")
        need(all(rows[memory(tag, i)] == basis[i] for i in range(1024)),
             ("position shift", tag))
        names.update((memory(tag, 0), memory(tag, memory(tag, memory(tag, 0)))))
        # Last CX omitted: one input bit is now copied to two outputs.
        c, t = gates[-1]
        rows[t] ^= rows[c]
        need(rows[t] not in basis and rows[t] != 0, "missing CX undetected")
        rows[t] ^= rows[c]
        for c, t in reversed(gates):
            rows[t] ^= rows[c]
            mask ^= ((mask >> t) & 1) << c
        need(rows == basis and mask == color, "adjoint schedule")
    need(len(names) == 2*7*34 and 0 not in names, "indistinguishable names")
    # For raw Omega the missing final CX has overlap p+2*p^(7/2)<1.
    need(p[3]*4 < one, "CX leaves raw preparation unchanged")
    # The all-zero word stays fixed, so this is not a global heat bound.
    print("238 distinct shifts and inverses; 2304 CX per lane; omitted CX detected")


def leaves(kind, i, d):
    # Each tuple specifies the output, actual codeword and central Q8 sign
    # on the odd sector. The negative cross entry is in the second column.
    if kind == "mono":
        return [(0, "0", 1), (0, "10", -1)]
    sign = 1 if i == 0 else -1
    direct = [(i, "10", 1)] if d else [(i, "100", 1), (i, "1010", -1)]
    return direct + [(1-i, "00", sign), (1-i, "010", -sign)]


def frame(j):
    # Markov law at 6j computed without the closed formula.
    m = [one, zero]
    for _ in range(6*j):
        m = [m[0]*p[1]+m[1], m[0]*p[2]]
    return m


def windows(j):
    for w in product((0, 1), repeat=7):
        if j == 0 and w[0]:
            continue
        if not any(a and b for a, b in zip(w, w[1:])):
            yield w


def geometry(j, kind, d):
    start = (d, 1-d) if kind == "pair" else (d,)
    end = (d,) if kind == "mono" else (1-d, d)
    m, nxt = frame(j), frame(j+1)
    codes = [leaves(kind, i, bit) for i, bit in enumerate(start)]
    for i, row in enumerate(codes):
        need(sum((p[len(s)] for _, s, _ in row), zero) == one, "split isometry")
        for k, (_, s, _) in enumerate(row):
            need(all(not t.startswith(s) for h, (_, t, _) in enumerate(row)
                     if k != h), "prefix collision")
    all_windows = list(windows(j))
    need(len(all_windows) == (21 if j == 0 else 34), "cylinder support")
    # S_i^2=m(alpha) p^(3d_i-alpha), S_e^2=S_i^2 p^ell.
    # The incoming coordinate is x_i=p^(-3d_i/2) X_i. Store each split
    # amplitude as X_i times sqrt(unit); its square is in Z[p].
    lanes, diagonal = [], {}
    for w in all_windows:
        a, b = w[0], w[-1]
        mass = m[a]*p[6+b-a]
        for i, row in enumerate(codes):
            for v, name, sign in row:
                ell = len(name)
                unit = mass*p[ell-3*start[i]]
                se2 = m[a]*p[3*start[i]-a+ell]
                sj2 = nxt[b]*p[3*end[v]-b]
                # y_vb=Y_vb sqrt(m_next(b) p^(-3d_v)). Thus C* acts by
                # multiplier s below in the two scaled coordinate systems.
                s = p[3*(start[i]-end[v])-3]*sign
                need(s*s*unit*sj2 == se2*nxt[b]*p[-3*end[v]], "merge scale")
                # After the split the unit-weight CX lane keeps S_e fixed.
                # In C the actual coefficient is sign*S_e/S_j.
                lanes.append((i, v, b, unit, s))
                diagonal[v, b] = diagonal.get((v, b), zero)+se2
    need(len(lanes) <= 238, "missing memory labels")
    D = []
    for v, dv in enumerate(end):
        coef = zero
        for i, di in enumerate(start):
            mu = one if kind == "mono" else p[2 if i == v else 1]
            coef = coef + mu*p[3*(di-dv)-6]
        for b in (0, 1):
            need(diagonal[v, b] == coef*nxt[b]*p[3*dv-b], "full CC* row")
        need(not coef < p[-1], "uniform gain of merge adjoint")
        D.append(coef)
    return start, end, nxt, lanes, D


def check_command(j, kind, d):
    start, end, nxt, lanes, D = geometry(j, kind, d)
    probes = [(1,)] if len(start) == 1 else [(1, 0), (0, 1), (1, 1), (2, -1)]
    for X in probes:
        # Independent KR7 target: logical U = 1 or [[sqrt(p),-p],[p,sqrt(p)]].
        Y = []
        for v, dv in enumerate(end):
            y = zero
            for i, di in enumerate(start):
                k = 0 if kind == "mono" else (1 if i == v else 2)
                power = k+3*(dv-di)
                need(power % 2 == 0, "scaled logical exponent")
                y = y+p[power//2]*(X[i]*(-1 if i == 1 and v == 0 else 1))
            Y.append(y)
        initial = sum((p[-3*di]*(X[i]**2) for i, di in enumerate(start)), zero)
        split = zero
        output = {(v, b): zero for v in range(len(end)) for b in (0, 1)}
        for i, v, b, unit, s in lanes:
            split = split+unit*(X[i]**2)
            output[v, b] = output[v, b]+unit*s*X[i]
        need(split == initial, "norm after split")
        if (j, kind, d) == (0, "mono", 0):
            # First window 0000000, positive sign leaf 0. Dropping its
            # last CX changes Omega to CX Omega with overlap h=p+2p^(7/2).
            # The beta=0 amplitude becomes sqrt(m)[(1-r)Omega+r CX Omega].
            # Here r = part/m. Norm loss = 2*m*r*(1-r)*(1-h)>0.
            i, v, b, unit, s = lanes[0]
            part, m = unit*s, output[v, b]
            need((i, v, b) == (0, 0, 0) and part == p[4] and m == nxt[0],
                 "positive contribution on actual window")
            need(zero < part < m and p[3]*4 < one, "omission should lose norm")
        for (v, b), value in output.items():
            need(value == Y[v]*nxt[b]*p[-3*end[v]], "full KR7 product")
        outnorm = sum((Y[v]*value for (v, _), value in output.items()), zero)
        need(outnorm == initial, "norm after merge")

        # Compute the actual full C*Cx-x, including every leaf of a neighboring
        # input even when X_i=0. Its projection back onto reached inputs vanishes.
        gap = zero
        projection = [zero]*len(start)
        for i, v, b, unit, s in lanes:
            residual = s*Y[v]-Z(X[i])
            gap = gap+unit*residual*residual
            projection[i] = projection[i]+unit*residual
        predicted = sum(((D[v]-one)*p[-3*dv]*Y[v]*Y[v]
                         for v, dv in enumerate(end)), zero)
        need(gap == predicted and not gap < p[1]*initial, "full adjoint gap")
        need(all(a == zero for a in projection), "reached projection")
        if kind == "mono":
            need(gap == (p[-6]-one)*initial, "monomial gap")
    return D


if __name__ == "__main__":
    check_memory()
    for name, bit in product(("mono", "birth", "pair"), (0, 1)):
        a = check_command(0, name, bit)
        b = check_command(1, name, bit)
        need(a == b, "change of rooted marginal")
        print(name, bit, "CC* diagonal in Z[p]", a)
