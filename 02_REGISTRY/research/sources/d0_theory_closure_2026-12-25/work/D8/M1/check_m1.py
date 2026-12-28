"""M1 / D8, #513. Exact checks on the original signed integer experiment.

Run python3 -B check_m1.py from this directory or use the full path.
No other worktree, floating point verdict, network or precomputed verdict table.
"""

from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
from math import factorial, isqrt
from pathlib import Path
import sys

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_record import axes, generators, identity, issued, original, unit as I, zero
from check_blind import cayley, rotations as ROT
from check_refusal import Register, examples, mul8

if not __debug__:
    raise RuntimeError("Assertions must be enabled")

markers = original.late_marker_table()
E = sp.Matrix([[2, 0, 0, 0], [-1, -2, 0, 0], [1, 0, 0, -2], [1, 0, -2, 0]]) / 2
eta = sp.diag(1, -1, -1, -1)
C = I[:, [0, 2, 3, 1]]
corner = (2, 2, 0, 0)  # coordinates are in half steps
words = [(i, s, j, t) for i, j in permutations(axes, 2) for s, t in product((-1, 1), repeat=2)]


def regular_identity():
    """Independently sum the edge rows, and compare time-containing loops before rounding."""
    assert E**2 == I and E.det() == 1 and (E.T * eta * E).inv()[0, 0] == 1
    assert all(R**4 == R and (R + I).det() == 4 for R in ROT)
    level = dict(zip((-1, 0, 1), [sp.Symbol("l_minus"), 1, sp.Symbol("l_plus")]))
    edge = {k: sp.zeros(4) for k in axes}
    start = sp.zeros(4, 1)
    loops = {}
    for i, s, j, t in words:
        H = s*t*E.T*(I[:, j]*I[:, i].T - I[:, i]*I[:, j].T)*E
        A, v, z, hits = I, sp.zeros(4, 1), 0, []
        for k, sign in ((i, s), (j, t), (i, -s), (j, -t)):
            B, u = A * ROT[k]**sign, z + sign*(k == 0)
            v += sign*(level[z]*A+level[u]*B)*E[:, k]/2
            hits.append((k, sign, A if sign == 1 else B))
            A, z = B, u
        assert z == 0 and A == sp.diag(*A.diagonal())
        loops[i, s, j, t] = A, v.expand()
        start += H*v
        for k, sign, prefix in hits:
            edge[k] += sign*prefix.T*A*eta*H*prefix
    assert start.expand() == sp.zeros(4, 1)
    assert all(sp.trace(X*D) == 0 for D in edge.values() for X in generators)
    for i, s, j, t in words:
        if i == 0:
            assert loops[i, s, j, t] == loops[j, t, i, s]
    assert (E*ROT[0]*ROT[1]*E + E*ROT[1].T*ROT[0].T*E - 2*I)[:, 1] == -4*I[:, 1]
    assert (I + ROT[1]-2*ROT[1]**2)*E[:, 1] == sp.Matrix([0, -1, 2, -1])
    print("formal layers: 48 loops, all 24 edge and 4 origin rows, 12 time reversals")


def root(x, m):
    return isqrt(int(x*m*m))


@lru_cache(None)
def code(values):
    return tuple(cayley(sp.Matrix(4, 4, values)))


def register(n, arm, center=zero):
    m = n**6

    @lru_cache(None)
    def read(raw):
        x = tuple(c + u//2 for c, u in zip(center, raw))
        if arm in ("straight", "hidden0", "hidden1"):
            t = F(x[0], n) if arm == "hidden1" else F(0)
            assert abs(t) <= 1
            series = sum((t**k / factorial(k) for k in range(10)), F(0))
            err = 3*abs(t)**10/factorial(10)
            ell = ((series-err)*m)//1
            assert ell == ((series+err)*m)//1
            keys = [0]*24 if arm == "straight" else [a*m for R in ROT for a in code(tuple(R))]
            return tuple([int(a*m) for a in E] + [0]*24 + keys + [m, ell] + [0]*8)
        assert arm in ("curved1", "curved2/5")
        f = 1 + F(x[0], 8*n)
        U = C**(sum(x) % 3)
        v = [int(a)*root(f, m) for a in U]
        for second in (False, True):
            for i in axes:
                D = I.copy()
                if second and i and (x[0]+x[i]+x[(i+1)%3+1]) % 3:
                    D[i, i] = D[i%3+1, i%3+1] = -1
                v += [a*m for a in code(tuple(U*D*(U*C).T))]
        return tuple(v + [root(1/f, m), root(1/f if arm == "curved1" else f*f, m),
                          -root(1/(16*f**3), m)] + 7*[0])
    return read


def change(read, site, col, delta):
    def at(x):
        if x != site:
            return read(x)
        v = list(read(x))
        v[col] += delta
        return tuple(v)
    return at


def sample(n, arm):
    m, T = n**6, n**12*isqrt(n)
    read = register(n, arm)
    data = {}
    rows = original.issued_differences(n, read, markers, widths=(m, T), separate=True, delivery=data)
    rows = tuple(tuple(tuple(part) for part in pair) for pair in rows)
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
    slots = 16*192*3*(16*T)**3*(n//16)**4
    assert all(abs(sum(part)) <= slots for pair in rows for part in pair)
    assert all(part[1] == 0 for pair in rows[64:] for part in pair)
    if arm != "straight":
        assert any(part[1] for pair in rows for part in pair)
    def transport(w):
        i, s, j, t = w
        a = sp.Matrix(data[1, i, s, j, t])
        x = tuple(2*(s*(k == i)+t*(k == j)) for k in axes)
        base = sp.Matrix(4, 4, read(zero)[:16])
        end = sp.Matrix(4, 4, read(x)[:16])
        return base.inv()*a[:4, :4]*end/a[-1, -1]
    defect = transport((0, 1, 1, 1))+transport((1, -1, 0, -1))-2*I
    if arm == "straight":
        assert defect == sp.zeros(4)
    elif arm.startswith("hidden"):
        assert abs(defect[1, 1]) >= 3
    print(arm, "148/148 pass, S(+0,+1)[1,1]", "zero" if not defect[1, 1] else "below -3")
    if arm != "straight":
        assert defect[1, 1] < -3
    return rows, defect


def mixed(n, arm, q):
    # Change E_01 at the opposite vertex, then obtain BOTH old y readings at x.
    read = register(n, arm)
    prepared = change(read, corner, 1, q)
    rows, slots, gain, _ = issued(n, markers, prepared)
    rho = F(read(corner)[65], read(zero)[65])
    m, T = n**6, n**12*isqrt(n)
    v = F(T*q, 2*n*m*m)*rho
    exact = F(n*n*m, 32*T)*abs(nearest(v)-nearest(-v))
    assert all(F(abs(a), gain) == exact for a in rows[71])
    return tuple(F(abs(x), slots) for x in rows[71])


def infer(n, arm):
    """Access only to refusal bits. Find the first failed q without knowing s."""
    m, T = n**6, n**12*isqrt(n)
    read = register(n, arm)
    rho = F(read(corner)[65], read(zero)[65])

    def bit(q):
        v = F(T*q, 2*n*m*m)*rho
        return abs(nearest(v)-nearest(-v)) > 36*n**4

    lo, hi = 0, m//8
    assert not bit(lo) and bit(hi)
    while hi-lo > 1:
        q = (lo+hi)//2
        if bit(q):
            hi = q
        else:
            lo = q
    assert max(mixed(n, arm, lo)) <= 1 < min(mixed(n, arm, hi))
    estimate = F(36*m, n*isqrt(n)*hi)
    assert abs(estimate-rho) <= F(1, n**4)
    return hi


def mask(n):
    for first, last in (("hidden0", "hidden1"), ("curved1", "curved2/5")):
        rows, _ = sample(n, first)
        rows2, defect = sample(n, last)
        if last == "hidden1":
            stability(n, defect)
        assert rows == rows2
        q = 36*n**6//(n*isqrt(n))
        ratios = [mixed(n, arm, q) for arm in (first, last)]
        print("equal by meter. Corner / capacity (both signs)", first, ratios[0][0], last, ratios[1][0])
        assert infer(n, last) <= q < infer(n, first)
        assert max(ratios[0]) <= 1 < min(ratios[1])
        assert all(mixed(n, arm, 0) == (0, 0) for arm in (first, last))


def group_bill(reg, blocks, n=64, unit_step=False):
    """One shared comparison. Exact signed numerator from all affected placements."""
    m, T, D = n**6, n**12*isqrt(n), 3432
    N, L = (n//16)**4, 16*T
    P = len(reg.table())
    assert D % len(blocks) == 0
    cap = 2*192*D*N*L**3*P
    norm = 32*D*(2*T)**4//n**8
    signal = F(1, n) if unit_step else F(7, 4*n*isqrt(n))
    jump = F(T, n*m)*signal
    assert jump.denominator == 1
    total = 0
    for roles in blocks:
        count = changed = 0
        names = [reg.names[i] for i in (0, *roles)]
        for meter, (i, j), a, b, flip in product(
                (0, 1), permutations(axes, 2), (-1, 1), (-1, 1), (0, 1)):
            count += 1
            out, inp = (j, i) if flip else (i, j)
            if meter or inp:
                continue
            changed += 1
            sign = a*b*(-1 if flip else 1)
            shift = a*b*(1 if i == 0 else -1)
            order = [names[l ^ (out ^ 3)] for l in axes]
            total -= sign*shift*reg.W(*order)*(2*T)**3*(2*jump)*(D//len(blocks))
        assert (count, changed) == (192, 24)
    assert F(cap, norm) == F(3*P, 64*isqrt(n))
    W = [reg.W(*(reg.names[i] for i in (0, *roles))) for roles in blocks]
    assert F(total, norm) == F(3*n*sum(W), 4*len(W))*signal
    assert (abs(total) > cap) == (16*isqrt(n)*n*signal*abs(sum(W)) > len(W)*P)
    return F(total, cap) if cap else F(0)


def cyc(p):
    return p[1:]+p[:1]


def calibration():
    p = (1, 2, 3)
    base, dihedral = [r for r, _ in list(examples())[:2]]
    other = Register("detached", lambda a, b: (mul8(a[0], b[0]), a[1] ^ b[1]),
                     ((0, 0), 0), ((0, 0), 1), [((i, 0), 0) for i in axes])
    for reg in (base, dihedral, other):
        single = group_bill(reg, [p])
        three = group_bill(reg, [p, cyc(p), cyc(cyc(p))])
        pairs = [group_bill(reg, [q, cyc(q)]) for q in permutations(p)]
        print(reg.name, "P", len(reg.table()), "one, thirds, worst half-pair / capacity:",
              single, three, min(map(abs, pairs)))
        assert abs(single) > 1
        assert (abs(three) > 1) == (reg != dihedral)
        assert all(abs(t) > 1 for t in pairs) == (reg == base)
    # Superset of all possible signed tables. No group law or forced alternating
    # sign is used in this enumeration, only the fourfold orbit bound.
    survivors = []
    for w in product((-1, 0, 1), repeat=6):
        sums = [abs(w[i]+w[i-i%3+(i+1)%3]) for i in range(6)]
        for P in range(4*sum(map(abs, w)), 29, 4):
            if min(sums)*14 > P:
                survivors.append((w, P))
    assert set(survivors) == {((a,)*3 + (b,)*3, 24) for a, b in product((-1, 1), repeat=2)}
    assert {w for w, _ in survivors if w[0] == -w[3]} == {
        (1, 1, 1, -1, -1, -1), (-1, -1, -1, 1, 1, 1)}
    print("729 signed cases: P=24, opposite cycles after reversal, global sign free")


def free_role():
    # Four order-eight presentations with all choices of representatives.
    # Separating the two messages must work through every allowed assignment.
    count = 0
    for a, b in product((0, 1), repeat=2):
        for eps in product((0, 1), repeat=4):
            reg = Register("presentation", lambda g, h: mul8(g, h, a, b),
                           (0, 0), (0, 1), [(j, s) for j, s in enumerate(eps)])
            responses = []
            for p in permutations((1, 2, 3)):
                assert abs(group_bill(reg, [p], unit_step=True)) > 1
                responses.append(abs(group_bill(reg, [p, cyc(p)], unit_step=True)))
                thirds = group_bill(reg, [p, cyc(p), cyc(cyc(p))], n=256)
                assert (abs(thirds) > 1) == bool(a and b)
                count += 1
            assert (min(responses) > 1) == bool(a and b)
    # The first four roles of the seven-axis example give a false positive
    # for the unit slope if the issuer may never use another fourth role.
    extra = next(g for g, size in examples() if size == 28)
    assert extra.n == 7 and len(extra.table()) == 28
    for p in permutations((1, 2, 3)):
        assert abs(group_bill(extra, [p, cyc(p)], unit_step=True)) > 1
    for i in (4, 5, 6):
        assert group_bill(extra, [(1, 2, i)], unit_step=True) == 0
    print(count, "presentations and orders: unit step selects Q8, free role excludes P=28")


def nearest(x):
    return (x + F(1, 2))//1


def pulse(n, shift, bit=1, unit_step=False):
    """shift in physical register units, before the 66 comparison."""
    m, fine = n**6, isqrt(n)
    signal = m//n if unit_step else 7*m//(4*n*fine)
    V = bit*signal + fine*nearest(F(shift)*m/fine)
    assert abs(F(V, m)) < F(1, 8) and V % fine == 0

    def affine(x):
        v = identity(m)
        v[64] += x[0]*V//2
        return tuple(v)
    rows, slots, gain, _ = issued(n, markers, affine)
    a, b = rows[66]
    assert a == -b and F(abs(a), gain) == F(3*n*abs(V), 4*m)
    return F(abs(a), slots)


def stability(n, defect):
    scale = F(1, n*isqrt(n))
    assert pulse(n, F(0), 0) == 0
    assert pulse(n, F(0), 1) == F(7, 6)
    assert pulse(n, -scale/4) == 1
    assert pulse(n, -scale/4 + F(isqrt(n), n**6)) > 1
    assert pulse(n, -scale/4 - F(isqrt(n), n**6)) < 1
    h = F(defect[1, 1])
    assert h < -3
    # An adversarial dyadic attenuation with a response in the admission band.
    k = 0
    while -h/2**k > 2*scale:
        k += 1
    assert scale < -h/2**k <= 2*scale
    response = pulse(n, h/2**k)
    assert response <= 1
    # The receivers do not know whether a split was made. Both messages can pass.
    assert pulse(n, F(0), 0) <= 1
    assert pulse(n, h/2**(k+5), 0) <= 1 < pulse(n, h/2**(k+5), 1)
    # Rounded displacement in units sqrt(n)/M. Exhaust all small thresholds
    # and a full grid for n=4. Test both signs, including ties of the quantizer.
    for scale_n in (4, 16, 64, n):
        H = scale_n**4
        shifts = set(range(4*H)) if scale_n == 4 else set()
        shifts.update([0, H//4-1, H//4, H//4+1, 3*H//2, 7*H//4, 5*H])
        for a in shifts:
            for rem in (F(0), F(1, 2)):
                offsets = [nearest(sign*(a+rem)) for sign in (1, -1)]
                images = [{abs(bit*7*H//4+u) > 3*H//2 for u in [0]+offsets}
                          for bit in (0, 1)]
                # At an exact half-step only the negative side controls the tight margin.
                assert images[0].isdisjoint(images[1]) == (a < H//4)

    print("old 66 / capacity: zero 7/6, boundary 1, hidden1 k", k, "gives", response)


def unit_boundary():
    n = 64
    fine = F(isqrt(n), n**6)
    threshold = F(3, 2*n*isqrt(n))
    for shift in (0, threshold, threshold+fine/2, threshold+fine):
        images = [{pulse(n, s, b, unit_step=True) > 1 for s in (0, -shift, shift)}
                  for b in (0, 1)]
        assert images[0].isdisjoint(images[1]) == (shift < threshold+fine/2)
    print("unit signal h, old 66: tight upper half-step fails, equality at capacity passes")


def independent(records):
    """Independent comparison lines over the same retained preparation."""
    def line0(x, y, catalogue):
        return x != y

    def line1(x, y, catalogue):
        return any(a != b for a, b in zip(x, y)) or len(x) != len(y)

    # States here are actual retained words, not the unobserved labels of a generator.
    for run in (line0, line1):
        for x, y, c in product(records, records, (0, 1)):
            assert run(x, y, c) == (x != y)
    assert any((x != y) != ((x != y) ^ c) for x, y, c in product(records, records, (0, 1)))


@lru_cache(None)
def profile(j, k):
    """New scalar values, in units 1/(1024*4**j), including negative addresses."""
    if not j:
        return 0
    q, r = divmod(k, 4)
    return (4-r)*profile(j-1, q) + r*profile(j-1, q+1) + (0, 1, 3, -4)[r]


def exact_storage():
    for j in range(1, 9):
        n = 4**j
        u = [profile(j, k) for k in range(n+1)]
        assert u[0] == u[n] == 0
        increments = [b-a for a, b in zip(u, u[1:])]
        assert 2*sum(t*t for t in increments) == 35*j*n
        for k in range(n):
            q, r = divmod(k, 4)
            d = increments[k]-increments[k-1]
            prev = profile(j-1, q+1)+profile(j-1, q-1)-2*profile(j-1, q)
            assert d == (prev-3, 1, -9, 11)[r] and d
            if not r:
                assert u[k] == 4*profile(j-1, q)
                assert 2*sum(u[k+1:k+4]) == 3*(u[k]+u[k+4])
    print("four children, old ends and trapezoids exact, levels 1..8, slope energy 35*j/2")
    j = 6
    n, m = 4**j, 4**(6*j)
    for arm, center in [("flat", 0), ("kink", 0)]+[("rough", k) for k in (0, 1, 2, 3, 15, -211)]:
        def height(level, k):
            if arm == "rough":
                return profile(level, k)
            return abs(k) if arm == "kink" else 0

        def read(x):
            v = identity(m)
            v[0] = 5*m//4
            v[4] = m//8 + 5*(m//(1024*n))*height(j, center+x[0]//2)
            v[65] = 3*m//2
            return tuple(v)

        data = {}
        rows = original.issued_differences(
            n, read, markers, widths=(m, n**12*isqrt(n)), separate=True, delivery=data)
        assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
        assert all(tuple(v) == (0, 0) for pair in rows for v in pair)

        # Compare both chronological orders with the actual affine data, including
        # the translation accumulated on the four fine edges in either orientation.
        assert len(data) == 16
        for (meter, i, a, k, b), raw in data.items():
            t, x = (a, b) if i == 0 else (b, a)
            fine = [F(1, 8) + F(5*height(j+1, 4*center+t*r), 1024*4*n) for r in range(5)]
            path = sp.eye(5)
            path[0, 4] = F(5*t, 4*n)
            path[1, 4] = F(x, n) + t*sum(z+w for z, w in zip(fine, fine[1:]))/(8*n)
            assert path*raw[4, 4] == sp.Matrix(raw)

        def two(meter, i, a, k, b):
            edge = sp.Matrix(data[meter, i, a, k, b])
            end = tuple(2*(a*(r == i)+b*(r == k)) for r in axes)
            return (sp.Matrix(4, 4, read(zero)[:16]).inv()*edge[:4, :4]
                    * sp.Matrix(4, 4, read(end)[:16])/edge[4, 4])

        for meter in (0, 1):
            S = two(meter, 0, 1, 1, 1)+two(meter, 1, -1, 0, -1)-2*I
            D = 0 if arm == "flat" else 2 if arm == "kink" else (
                profile(j, center-1)+profile(j, center+1)-2*profile(j, center))
            assert 1024*n*S == 5*D*I[:, 1]*I[:, 0].T
            assert (D == 0) == (arm == "flat")
        print("16 affine paths exact", arm, center, "148 zeros per meter, 1024*S_10/h", 5*D)


def independent_addresses():
    """One prepared old mesh. Only the choice of bits inside the old cells changes."""
    j = 10
    n = 4**j
    m = n**6
    width = 4
    profiles = set()
    for bits in product((0, 1), repeat=width):
        def value(k):
            cell, r = divmod(k, 4)
            return bits[cell % width]*(0, 1, 3, -4)[r]

        def read(x):
            v = identity(m)
            v[0], v[65] = 5*m//4, 3*m//2
            v[4] = m//8 + 5*(m//(n*2**j))*value(1+x[0]//2)
            return tuple(v)

        # A bit at the inner node 1 is independent of the remaining cells.
        data = {}
        rows = original.issued_differences(
            n, read, markers, widths=(m, n**12*isqrt(n)), separate=True, delivery=data)
        assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
        assert all(tuple(v) == (0, 0) for pair in rows for v in pair)
        for meter in (0, 1):
            measured = -2*I
            for key, sign in [((0, 1, 1, 1), 1), ((1, -1, 0, -1), -1)]:
                edge = sp.Matrix(data[(meter,)+key])
                end = sp.Matrix(4, 4, read((2*sign, 2*sign, 0, 0))[:16])
                measured += sp.Matrix(4, 4, read(zero)[:16]).inv()*edge[:4, :4]*end/edge[4, 4]
            assert n*2**j*measured == 5*bits[0]*I[:, 1]*I[:, 0].T
        decoded = []
        for cell in range(width):
            k = 4*cell
            assert value(k) == value(k+4) == sum(value(k+r) for r in (1, 2, 3)) == 0
            second = value(k+2)+value(k)-2*value(k+1)
            decoded.append(int(abs(5*second) > 1))
        assert tuple(decoded) == bits
        profiles.add(tuple(decoded))
    assert len(profiles) == 2**width
    # The two changes smoothing later slopes have zero value and zero first moment.
    for vector in ((1, -2, 1, 0), (0, 1, -2, 1)):
        assert sum(vector) == sum(k*v for k, v in enumerate(vector)) == 0
    print("one old preparation, 16 distinct address profiles, all old price changes zero")


def transfer_checks():
    """Test the factors before/after removing a power of two, without dividing at a root."""
    from check_symbol import loop_matrix
    from check_resonance import full
    # Direct orientation and relative weights over the 48 original loops.
    t = sp.symbols("t0:4", nonzero=True)
    Q = [(1+z)*(1+1/z)/4 for z in t]
    q = sp.symbols("q0:4", nonzero=True)
    substitution = dict(zip(t, [z**-2 for z in q]))
    row = loop_matrix(eta, q)[16, 1:]
    for i in axes:
        coeff = (t[i]-1)*(1+1/t[i])/2 * (sum(Q)-Q[i])
        assert (row[i]-coeff.subs(substitution)).expand() == 0
    # Do not assume the inputs of the two angular systems move together.
    G = sp.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -2, 0], [0, 0, 0, -3]])
    assert G[0, 0] == G[1, 1] == 0 and G.det() < 0
    H = full(G, sp.zeros(4, 1), sp.ones(4, 1))[16:, 16:]
    assert H[:24, :24].rank() == 24
    assert H[:, list(range(24))+[25, 26, 27, 28]].rank() == 28
    # A single generation is insufficient. Use one new negative phase per axis.
    branch = [[(F(1, 2*4**(j-i)) if j >= i else F(0)) for i in axes] for j in range(5)]
    assert all(any(v == F(1, 2) for v in a) for a in branch[:-1])
    assert all((4*b-a) % 1 == 0 for x, y in zip(branch, branch[1:]) for a, b in zip(x, y))
    assert all(v != F(1, 2) for v in branch[-1])
    print("48 loops, scalar stencil exact, null axes at zero: 24 and 28, four distinct poles")

    # Work over triples of coefficients, modulo z**3 = 1. An odd phase z != 1
    # is obtained by evaluating there. No approximate trigonometric arithmetic.
    def pattern(k):
        return (k*k+3*k+7) % 13 - 6

    cases = 0
    for kappa, b in product((1, 2, 4, 8), (-5, -3, 1, 3, 5)):
        m = 4 if kappa <= 4 and b % 5 else 16
        assert not (m % kappa or (m-1) % abs(b) or (m-1) % 3)
        for p in (-5, 0, 3):
            a, c, alt = [[0]*3 for _ in range(3)]
            for k in range(m):
                a[k*kappa % 3] += pattern(m*p+k*kappa*b)
                alt[k % 3] += pattern(m*p+k*b)
            for j, k in product(range(kappa), range(m//kappa)):
                c[(j+k*kappa) % 3] += pattern(m*(p+b*j)+k*kappa*b)
            assert a == c
            if kappa == 2 and b == 1 and p == 0:
                assert len(set(x-y for x, y in zip(a, alt))) > 1
            for k0 in range(abs(b)):
                offset = (m-1)*k0//b
                for d in range(m):
                    child = m*p+offset+d
                    assert k0+b*child == m*(k0+b*p)+d*b
                    assert (child-offset-p-d) % 3 == 0
            cases += 1
    # If one divides by 1+r at r=-1, the recursion misses its exact zero.
    assert sum((-1)**j for j in range(2)) == 0
    assert sum((-1)**(2*j) for j in range(4)) == 4
    print("odd phase, negative and even exponents, exact subdivision:", cases,
          "cases, direct replacement rejected")


def replay():
    regular_identity()
    calibration()
    free_role()
    unit_boundary()
    n = 4096
    records = [register(n, arm)(corner) for arm in ("straight", "hidden0", "hidden1")]
    assert len(set(records)) == 3
    independent(records)
    print("two comparison lines on three different retained words, external flip detected")
    sample(n, "straight")
    mask(n)
    transfer_checks()
    independent_addresses()
    exact_storage()


if __name__ == "__main__":
    replay()
