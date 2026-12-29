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


@lru_cache(None)
def placement(reg, roles):
    """Signed coefficient before multiplying by the digit step of a given block."""
    count = changed = coeff = 0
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
        coeff -= sign*shift*reg.W(*order)
    assert (count, changed) == (192, 24)
    assert coeff == 24*reg.W(*names)
    return coeff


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
        total += placement(reg, tuple(roles))*(2*T)**3*(2*jump)*(D//len(blocks))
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


@lru_cache(None)
def active_rows(reg):
    return len(reg.table())


@lru_cache(None)
def signed_row(n, digits):
    """Independent original 74-row calculation for one non-neutral control setting."""
    m = n**6
    assert digits % 2 == 0

    def read(x):
        v = identity(m)
        v[64] += x[0]*digits//2
        return tuple(v)

    rows, slots, gain, _ = issued(n, markers, read)
    assert rows[66][0] == -rows[66][1]
    assert F(rows[66][0], gain) == F(3*n*digits, 4*m)
    return rows[66], slots


def joint(reg, roles, n, a=1, b=4, data=(0, 0, 0), copy=True, engine=False,
          swap=True, prices=False):
    """One setting, four independent replays, order ++,+-,-+,--.
    data = D_old(x), D_new(x), D_new(x+h c). The last two are separate addresses.
    """
    root, m, blocks = isqrt(n), n**6, 3432
    assert root**2 == n and a >= 0 and b >= 0 and a + b <= blocks
    T, N, P = m**2*root, (n//16)**4, active_rows(reg)
    cap = 2*192*blocks*N*(16*T)**3*P
    other = (roles[0], roles[2], roles[1]) if swap else roles
    wo = reg.W(*(reg.names[i] for i in (0, *roles)))
    wf = reg.W(*(reg.names[i] for i in (0, *other)))
    gain = root if copy else 1
    out = []
    for s, t in product((1, -1), repeat=2):
        total = formula = 0
        raw = [0, 0]
        for count, setting, w, value, mark in (
                (a, roles, wo, data[0], F(s, n)),
                (b, other, wf, data[1 if s == 1 else 2], F(t, 4*n))):
            # Saturate the datum only, before adding the independent mark.
            ceiling = F(1, 16*root)
            limited = max(-ceiling, min(ceiling, value))
            units = nearest((limited+mark)*m*gain/root)
            digits = units*root
            assert 8*abs(digits) < m
            jump = F(T*digits, n*m*m)
            assert jump.denominator == 1
            total += count*placement(reg, setting)*(2*T)**3*(2*jump)
            formula += count*w*F(digits, m)
            if engine:
                pair, slots = signed_row(n, digits)
                assert slots*blocks*P == 24*cap
                for col in (0, 1):
                    raw[col] += count*w*pair[col]
        assert (abs(total) > cap) == (16*n*root*abs(formula) > blocks*P)
        if engine:
            assert raw == [total, -total]
        # Return the *same* integer charge used by the original verdict.
        # Unit here is the whole contribution of one copied input mark h.
        whole = 24*(2*T)**3*2*(m//n)
        assert total.denominator == 1
        if copy:
            assert F(abs(total), whole) == n*abs(formula)/root
            assert F(cap, whole) == F(blocks*P, 16*n)
        out.append((abs(int(total)), cap, whole) if prices else int(abs(total) > cap))
    return tuple(out)


def two_holders():
    good, dual = (0, 1, 1, 0), (1, 0, 0, 1)
    bits = list(product((0, 1), repeat=4))
    one_way = {b for b in bits if b[0] != b[1] and b[2] != b[3]}
    assert len(one_way) == 4
    assert {b for b in one_way if b[0] != b[2] and b[1] != b[3]} == {good, dual}
    n = 4**8
    p = (1, 2, 3)
    pivots = [p, (2, 1, 3), (3, 1, 2)]
    base, dihedral = [r for r, _ in list(examples())[:2]]
    for k, l in product((0, 1), repeat=2):
        for signs in product((0, 1), repeat=4):
            reg = Register("square", lambda g, h: mul8(g, h, k, l),
                           (0, 0), (0, 1), [(i, v) for i, v in enumerate(signs)])
            answers = {joint(reg, role, n) for role in pivots}
            assert answers == ({good} if k and l else {good, dual})
            assert {joint(reg, role, n, swap=False) for role in pivots} == {dual}
    assert {joint(dihedral, role, n) for role in pivots[:2]} == {dual}
    extra = next(r for r, size in examples() if size == 28)
    assert {joint(extra, role, n) for role in pivots} == {good}
    assert joint(extra, (1, 2, 4), n) not in one_way
    detached = Register("detached", lambda a, b: (mul8(a[0], b[0]), a[1] ^ b[1]),
                        ((0, 0), 0), ((0, 0), 1), [((i, 0), 0) for i in axes])
    assert joint(detached, p, n) not in one_way
    # The three reversed orders alone force an active old input at pivot 3.
    for reg, _ in examples():
        for i, j, k in permutations(range(1, reg.n), 3):
            tests = [(i, j, k), (j, i, k), (k, i, j)]
            if all(placement(reg, (x, z, y)) for x, y, z in tests):
                assert placement(reg, tests[2])
                assert abs(reg.unit(reg.names[k], reg.names[k])) == 1
    # A single nonzero address can be read directly with a=0. A second entry
    # of the same anchored matrix already fails on the flat standard frame.
    child = F(1, 4*n)
    bypass = joint(base, p, n, a=0, data=(0, child, child))
    assert bypass in one_way - {good, dual}
    assert joint(base, p, n, a=0) not in one_way
    assert joint(base, p, n, b=0) not in one_way
    # For each allowed one-way reading, cancel the common child in (29).
    # Test coefficients without any bound on the numerical field itself.
    for signs in product((1, -1), repeat=3):
        compatible = set()
        for pattern in one_way:
            tp, tm = (1-2*pattern[i] for i in (0, 2))
            if all(8+4*sign*(tp-tm) == 0 for sign in signs):
                compatible.add(pattern)
        assert compatible == ({good} if signs == (-1,)*3 else
                              {dual} if signs == (1,)*3 else set())
    print("one-way: 4/16 tables, 2 after common-child cancellation;"
          " 64 signed presentations, 3 pivots; a=0 fails at anchor")
    print("D8 survives two pivots; P=28 survives a fixed fourth place")
    # On the flat word the gap for a wrong integer ratio is at least h/4.
    assert n > 4*5148
    pairs = [(a, 4*a) for a in range(1, 3433) if a + 4*a <= 3432]
    assert pairs[0] == (1, 4) and pairs[-1] == (686, 2744)
    assert all(joint(base, p, n, a, b) == good for a, b in pairs)
    assert all(joint(base, p, n, a, b) not in (good, dual)
               for a, b in [(1, 1), (1, 3), (1, 5), (686, 2746)])
    assert joint(base, p, n, engine=True) == good
    # A finite valid pulse even for arbitrarily large old and new data.
    assert joint(base, p, n, data=(10**30,)*3, engine=True) == (1,)*4
    # At the capacity itself the unrefused pair must still be readable.
    edge = F(5148, n**2)
    half = F(1, 2*n**6)
    assert joint(base, p, n, data=(edge, 0, 0), engine=True) == good
    assert joint(base, p, n, data=(edge+half, 0, 0), engine=True) == (1,)*4
    assert joint(base, p, n, data=(-edge-half, 0, 0)) == good
    print("flat at n =", n, ": sharp counts", pairs[0], pairs[-1],
          "out of 3432; capacity and both half ties checked")
    joint_controls(base, p, good)


def joint_controls(base, p, good):
    j = 12  # c(j) = time
    n, h = 4**j, F(1, 4**j)
    # Read the lower off-diagonal entry from the two actual one-step matrices.
    def shear(u):
        e = sp.eye(4)
        e[0, 0], e[1, 0] = sp.Rational(5, 4), sp.Rational(1, 8) + 5*u
        return e

    def entry(u, v):
        m = shear(u).inv()*shear(v)
        assert m - I == 5*(v-u)*I[:, 1]*I[:, 0].T
        return F(m[1, 0])

    def address(fn, k):
        return (entry(fn(n, k), fn(n, k+1)),
                entry(fn(4*n, 4*k), fn(4*n, 4*k+1)),
                entry(fn(4*n, 4*k+4), fn(4*n, 4*k+5)))

    # Physical large-angle data from Section 2. No rejection at the input.
    hidden = next(F(v) for v in E*ROT[0]*E-I if v)
    assert joint(base, p, n, data=(hidden,)*3, engine=True) == (1,)*4
    # A change of frames leaves M exactly fixed; raw Cayley digits do move.
    K = next(v for v in cayley(C.inv()) if v)
    assert all((C**k).inv()*C.inv()*C**(k+1) == I for k in range(3))
    assert joint(base, p, n, data=(K,)*3) == (1,)*4
    # Both sides of the cap are clipped before marking. A child read at its
    # parent's endpoint cannot stay clipped after a successful comparison.
    for level in (8, 12, 16):
        m = 4**level
        cap = F(1, 16*isqrt(m))
        assert cap/4 + F(5148, 4*m**2) + F(5, 8*m**6) < cap/2
    kink = address(lambda m, k: F(abs(k), 1024*m), -1)
    assert kink[0] - 4*kink[2] == -10*h/1024
    assert joint(base, p, n, data=kink, engine=True) == (0, 1, 1, 1)
    assert joint(base, p, n, data=kink[:2]+kink[1:2]) == good
    rough = address(lambda m, k: F(profile(j + (m != n), k), 1024*m), 0)
    assert joint(base, p, n, data=rough) not in (good, (1, 0, 0, 1))
    # Saturate the exponent of the weaker physical-unit comparison.
    def ripple(m, k):
        return F((0, 1, 3, -4)[k % 4], m*isqrt(m))

    for k in range(4):
        sample = address(ripple, k)
        assert joint(base, p, n, data=sample, copy=False) == good
    n = 4**16
    sample = address(ripple, 2)
    assert joint(base, p, n, data=sample, copy=False) == good
    assert joint(base, p, n, data=sample, copy=True) != good
    # C^{1,1} fails C^2 at zero. The original engine sees both sides of all 74.
    def bend(m, k):
        return F(max(k, 0)**2, 1024*m**2)

    n = 4**8
    for k in (-2, -1, 0, 1, 2, n//2):
        assert joint(base, p, n, data=address(bend, k)) == good

        def read(x):
            v = identity(n**6)
            u = bend(n, k+x[0]//2)
            assert (u*n**6).denominator == 1
            v[0], v[4], v[65] = 5*n**6//4, n**6//8+5*int(n**6*u), 3*n**6//2
            return tuple(v)

        rows, _, _, missed = issued(n, markers, read)
        assert missed == [[], []] and all(pair[0] == pair[1] == 0 for pair in rows)
    print("saturation accepts large inputs; hidden rotation fails at output;"
          " pure gauge has M=I but fails on raw K")
    print("same-end kink passes, routed kink and rough word fail;"
          " digit copy detects ripple, C1,1 bend passes (148 sides at 6 centres)")


def price_bit(q, step):
    """Parity of the nearest price in units of two marks. All inputs are integers."""
    return ((q + step)//(2*step)) % 2


def sign_and_refusal(records):
    """Compute the *minimum* number of price letters, not the cost of a chosen code.
    A record is (first sign, second sign, price magnitude, refusal).
    The sign reader has the first sign; the independent refusal reader has none.
    """
    def legal(table, both):
        seen = {}
        for s, t, q, y in records:
            letter = table[q]
            for test, value in [((s, letter), t)] + ([((0, letter), y)] if both else []):
                if seen.setdefault(test, value) != value:
                    return False
        return True

    alphabet = sorted({q for _, _, q, _ in records})
    assert len(alphabet) <= 12
    opt = []
    for both in (False, True):
        for size in range(1, 4):
            # Every labelling can be renamed to give the first price letter zero.
            count = sum(legal(dict(zip(alphabet, (0,)+code)), both)
                        for code in product(range(size), repeat=len(alphabet)-1))
            if count:
                opt.append((size, count))
                break
    assert len(opt) == 2 and opt[0] == (2, 1)
    sizes = [max(len({t for a, t, _, z in records if a == s and y == z})
                 for s in (-1, 1)) for y in (0, 1)]
    assert sum(sizes) == opt[1][0]
    return opt[0][0], opt[1][0]


def full_addresses(n, arm, k):
    """Read all entries of (34) and the absolute anchor from actual finite words.
    Coordinates in register() are in half steps. Only time affects these words.
    """
    level = (n.bit_length()-1)//2
    assert 4**level == n
    t = k
    c = level % 4

    def values(m, centre):
        old = register(m, arm, (centre, 0, 0, 0))
        start = old(zero)
        e = sp.Matrix(4, 4, start[:16])/m**6
        out = {}
        for i in axes:
            end = old(tuple(2*(d == i) for d in axes))
            ep = sp.Matrix(4, 4, end[:16])/m**6
            for a in (0, 1):
                l = 16+24*a+6*i
                K = sum((sp.Rational(v, m**6)*u
                         for v, u in zip(start[l:l+6], generators)), sp.zeros(4))
                R = (I-K/2).inv()*(I+K/2)
                rho = F(end[64+a], start[64+a])
                U = rho*e.inv()*R*ep-I
                for d, v in enumerate(U):
                    out["M", a, i, d] = F(v)
                if a == 0:
                    out["unit", i] = rho - 1
        for a in (0, 1):
            y = e.inv()*sp.Matrix(start[66+4*a:70+4*a])/m**7
            for d, v in enumerate(y):
                out["start", a, d] = F(v)
            out["absolute", a] = F(m**5, start[64+a])
        for d, v in enumerate((e.T*eta*e).inv()):
            out["inverse", d] = F(v)/m
        return out

    coarse = values(n, t)
    fine = values(4*n, 4*t)
    other = values(4*n, 4*t+4) if c == 0 else fine
    assert len(coarse) == 128 + 4 + 8 + 2 + 16
    return {name: (v, fine[name], other[name]) for name, v in coarse.items()}


def price_memory():
    reg = next(examples())[0]
    role = (1, 2, 3)
    roles = [role, (2, 1, 3), (3, 1, 2)]
    signs = list(product((1, -1), repeat=2))
    n = 4**16
    flat = []
    for level in (16, 17, 18, 19):
        m = 4**level
        for arm in ("straight", "hidden0", "hidden1"):
            data = full_addresses(m, arm, 0)
            for values in set(data.values()):
                for p in roles:
                    for (s, t), (q, limit, step) in zip(
                            signs, joint(reg, p, m, data=values, prices=True)):
                        target = int(s != t)
                        assert price_bit(q, step) == target
                        # The same reading survives a displacement by the full reserve.
                        assert step > limit
                        assert abs(q - 2*step*nearest(F(q, 2*step))) + limit < step
                        if arm == "straight":
                            assert (q > limit) == target
    for arm in ("straight", "hidden0"):
        data = full_addresses(n, arm, 2)
        for key in [("M", 0, 0, 5), ("M", 1, 0, 5)]:
            raw = joint(reg, role, n, data=data[key], prices=True, engine=True)
            for (s, t), (q, limit, step) in zip(signs, raw):
                flat.append((s, t, q, int(q > limit)))
        assert sign_and_refusal(flat) == (2, 2 if arm == "straight" else 3)
    assert len({q for _, _, q, _ in flat}) == 5
    assert [q//step for _, _, q, _ in flat[-4:]] == [12288, 12290, 12286, 12288]
    print("same integer price, 158 addresses, 3 assignments, 4 directions,"
          " straight/hidden0/hidden1: one price digit decodes every sign")
    print("hidden0 M11 price in marks: 12288 12290 12286 12288;"
          " capacity 1111, digit 0110; minimum letters sign/joint: flat 2/2, union 2/3")
    # If capacity never changes then two letters need not certify (V).
    constant = []
    for d in (F(0), F(1, 4), -F(1, 4), F(1, 2)):
        v = (d/n, d/(4*n), d/(4*n))
        for (s, t), (q, limit, step) in zip(
                signs, joint(reg, role, n, a=2, b=3, data=v, prices=True)):
            value = F(16*q, step)
            assert value.denominator == 1 and (value % 5 != 0) == (s != t)
            assert q > limit
            constant.append((s, t, q, 1))
    assert sign_and_refusal(constant) == (2, 2)
    # Every unequal pair first requires at least two states. With the three
    # independent continuations, concatenation reads any indexed component.
    classes = {(t, y) for s, t, q, y in flat if s == 1}
    assert len(classes) == 3
    words3 = list(product(sorted(classes), repeat=4))
    assert len({tuple(u[i][j] for i, j in product(axes, (0, 1))) for u in words3}) == 81
    # Even an arbitrary function of the absolute charge fails on the dihedral
    # table at a single neutral address, if the three assignments are hidden.
    bad = list(examples())[1][0]
    seen = {s: {t: set() for t in (-1, 1)} for s in (-1, 1)}
    for role_id in roles:
        for (s, t), (q, _, _) in zip(signs, joint(bad, role_id, n, prices=True)):
            seen[s][t].add(q)
    assert all(values[-1] & values[1] for values in seen.values())
    # A hidden address fixed for the entire batch costs only one header bit.
    # With fresh addresses every pair of sign/feasibility words can occur
    # subject to the single-letter constraint, even at fixed s=+.
    fresh = set()
    shared = set()
    for addresses in product((0, 1), repeat=4):
        for us in product((0, 1), repeat=4):
            ys = tuple(u | a for u, a in zip(us, addresses))
            word = tuple(zip(us, ys))
            fresh.add(word)
            if len(set(addresses)) == 1:
                shared.add(word)
    assert (len(fresh), len(shared)) == (3**4, 2**5-1)
    # No threshold (any orientation) can realise the digit at prices 0,2,12288.
    for cutoff in {-1} | {q for s, t, q, y in flat}:
        for invert in (False, True):
            assert any(((q > cutoff) ^ invert) != (s != t) for s, t, q, y in flat)
    print("constant refusal, 2+3 blocks: joint minimum 2 despite a useless refusal;"
          " 4 late queries, fresh/shared address: 81/31 states")
    shear_controls(reg, role)


def shear_controls(reg, role):
    """Two different failures. Use the original full variations at each centre."""
    j = 16
    n = 4**j
    for mode in ("volume", "address", "monotone"):
        A = F(5, 4) if mode == "volume" else F(1)
        def lower(level, k):
            m = 4**level
            if mode == "volume":
                return F(1, 8) + F(20*profile(level-6, k), m)
            slope = F(-2) if mode == "address" else F(-1, 4)
            return F(1, 8) + slope*max(k, 0)/m + F(1, m**2)

        def matrix(level, k):
            e = sp.eye(4)
            e[0, 0], e[1, 0] = A, lower(level, k)
            return e

        def datum(level, k):
            return F((matrix(level, k).inv()*matrix(level, k+1))[1, 0])

        for k in (-1, 0, 1, 2, 3, 7):
            v = (datum(j, k), datum(j+1, 4*k), datum(j+1, 4*k+4))
            assert max(map(abs, v)) < F(1, 16*isqrt(n))
            raw = joint(reg, role, n, data=v, prices=True, engine=(k == -1))
            bits = tuple(int(q > cap) for q, cap, _ in raw)
            assert tuple(price_bit(q, step) for q, cap, step in raw) == (
                (0, 1, 0, 1) if mode == "address" and k == -1 else (0, 1, 1, 0))
            if mode == "address":
                assert bits == ((0, 1, 0, 1) if k == -1 else (0, 1, 1, 0))
            if mode == "monotone":
                assert tuple(int(q > step) for q, cap, step in raw) == (0, 1, 1, 0)
                if k == -1:
                    assert bits == (0, 1, 1, 1)
            if mode == "volume":
                assert bits[:2] == (1, 1)
                assert [F(q, step) for q, cap, step in raw[:2]] == [20, 18]

            def read(x):
                word = identity(n**6)
                q = lower(j, k+x[0]//2)*n**6
                assert q.denominator == 1
                word[0], word[4], word[65] = int(A*n**6), int(q), 3*n**6//2
                return tuple(word)

            paths = {}
            rows = original.issued_differences(
                n, read, markers, widths=(n**6, n**12*isqrt(n)), separate=True, delivery=paths)
            assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
            assert all(tuple(vv) == (0, 0) for pair in rows for vv in pair)
            # Recompute the defect from the actual two delivered paths, both meters.
            for a in (0, 1):
                def linear(i, first, l, last):
                    raw_edge = sp.Matrix(paths[a, i, first, l, last])
                    end = k + (first if not i else last)
                    return matrix(j, k).inv()*raw_edge[:4, :4]*matrix(j, end)/raw_edge[4, 4]
                defect = linear(0, 1, 1, 1)+linear(1, -1, 0, -1)-2*I
                assert F(defect[1, 0]) == v[0]-datum(j, k-1)
                if mode == "volume":
                    assert abs(n*defect[1, 0]) >= 20
                elif not k:
                    assert F(n*defect[1, 0]) == (F(-2) if mode == "address" else F(-1, 4))
        print("shear", mode, ": 6 centres, affine defects from both meters,"
              " 148 exact zeros each; alternative reading verified")


def shear_extend(values, level, flags=None):
    d = (0, 1, 3, -4, 0)
    size = 4**level
    out = [values[0]]
    for k, (left, right) in enumerate(zip(values, values[1:])):
        base = [((4-r)*left+r*right)/4 for r in range(5)]
        if flags is not None:
            options = [-F(2*flags[k], size)]
        else:
            options = [F(c, size**2) for c in range(4)]
        for amount in options:
            row = [v+amount*shift for v, shift in zip(base, d)]
            if all(v.numerator % 5 for v in row):
                break
        else:
            raise AssertionError("no internal refinement")
        assert all((size**2*v).denominator == 1 for v in row)
        assert row[0] == left and row[-1] == right
        assert sum(a+b for a, b in zip(row, row[1:])) == 4*(left+right)
        out.extend(row[1:])
    return out


def check_shear_original(values, level, centre):
    size = 4**level
    m = size**6
    assert values[0] == values[-1]

    def at(k):
        return values[k] if 0 <= k < len(values) else values[0]

    def read(x):
        word = identity(m)
        val = at(centre+x[0]//2)*m
        assert val.denominator == 1
        word[0], word[4], word[65] = 5*m//4, int(val), 3*m//2
        return tuple(word)

    rows = original.issued_differences(
        size, read, markers, widths=(m, size**12*isqrt(size)), separate=True)
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
    assert all(tuple(v) == (0, 0) for pair in rows for v in pair)


def identical_bills():
    """All original words identical up to j. Different sign histories after j
    give exactly the same two marked pulse trains, even before applying W.
    """
    j = 16
    n = 4**j
    width = 4
    flat = [F(1, 8)]*(width+1)
    reg = next(examples())[0]
    p = (1, 2, 3)

    pulse_traces, profiles, price_traces, controls = set(), set(), set(), 0
    for flags in product((0, 1), repeat=width):
        values = shear_extend(flat, j+1, flags)
        pulse_trace = []
        prices = []
        signs = []
        for k, flag in enumerate(flags):
            delta = values[4*k+1]-values[4*k]
            tau = 2*flag-1
            fresh = nearest(delta*n**6) + tau*(n**5//4)
            assert delta == -F(2*flag, 4*n) and fresh == -n**5//4
            marks = (n**5*isqrt(n), fresh*isqrt(n))
            pulse_trace.append(marks)
            assert F(marks[1], n**6*isqrt(n))-delta == tau*F(1, 4*n)
            signs.append(tau)
            first, second = (signed_row(n, mark)[0] for mark in marks)
            signed = tuple(x-4*y for x, y in zip(first, second))
            q, cap, step = joint(reg, p, n, data=(0, delta, 0),
                                 prices=True)[1-flag]
            assert abs(signed[0]) == abs(signed[1]) == q == 2*step > cap
            prices.append(signed)
        pulse_traces.add(tuple(pulse_trace))
        price_traces.add(tuple(prices))
        profiles.add(tuple(signs))
        for level in range(j+1, j+6):
            if flags == (0, 1, 1, 0) and level <= j+2:
                for centre in (0, 1, 4, 5, 6, 7, 8, 9, 12, 13):
                    check_shear_original(values, level, centre)
                    controls += 1
            if level < j+5:
                values = shear_extend(values, level+1)
    assert (len(profiles), len(pulse_traces), len(price_traces)) == (16, 1, 1)
    print("4 old intervals: 16 sign profiles, 1 input trace, 1 signed bill trace;"
          " common ends and trapezoids to j+5;", controls, "original 148-side controls")


def four_profiles():
    """One flat history, arbitrary concatenations of actual four-child refinements."""
    j, width = 14, 3
    n, p = 4**j, F(1, 4**(j+1))
    m = (4*n)**6
    flat = F(1, 8)
    reg = next(examples())[0]
    # Both physical endpoints have the same time because c(j) = 2.
    assert j % 4 == 2 and (4*n) % 5 == 4
    roles = (1, 2, 3)
    rows, selected, controls = {}, {}, 0
    for i, t in product(range(3), (-1, 1)):
        row = [flat+p*d for d in (0, -2*i, t, 2*i-t, 0)]
        assert row[0] == row[4] == flat
        assert sum(a+b for a, b in zip(row, row[1:])) == 8*flat
        assert all(x.numerator % 5 and (x*m).denominator == 1 for x in row)
        for centre in range(4):
            check_shear_original(row, j+1, centre)
            controls += 1
        delta = row[1]-row[0]
        bills = joint(reg, roles, n, data=(0, delta, delta), prices=True, engine=True)
        for (s, tau), (q, cap, step) in zip(product((1, -1), repeat=2), bills):
            assert q == abs(2*i+s-tau)*step and F(cap, step) == F(5148, n)
        q, cap, step = bills[2+(t == -1)]
        y = int(q > cap)
        assert y == (row[3] != flat+p)
        rows[i, t] = row, y
        if i != (1+t)//2+y:
            continue
        assert row[3] == flat+(1+2*y)*p and q == 2*y*step
        assert delta+t*p == -(1+2*y)*p
        # Real positive runs in the two new 16m lists. Read two distinct
        # occupied positions per answer to test erasure of any one position.
        bits = []
        for r, cut in ((2, flat), (3, flat+2*p)):
            end, pivot = (8+row[r])*m, (8+cut)*m
            assert end.denominator == pivot.denominator == 1
            assert abs(end-pivot) == m*p > 1 and 0 < pivot < 16*m-1
            bits.extend(int(pivot+offset < end) for offset in (0, 1))
        assert bits == [(1+t)//2]*2+[y]*2
        selected[i, t] = tuple(bits)
    assert len(selected) == 4
    profiles, diagonals, words = set(), set(), {}
    for history in product(rows, repeat=width):
        values = [flat]
        for key in history:
            values.extend(rows[key][0][1:])
        assert values[::4] == [flat]*(width+1)
        assert shear_extend(values, j+2)[::4] == values
        answers = tuple((key[1], rows[key][1]) for key in history)
        profiles.add(answers)
        if len(set(history)) == 1:
            diagonals.add(answers)
        if all(key in selected for key in history):
            words[answers] = sum((selected[key] for key in history), ())
    assert set(words) == profiles == set(product(product((-1, 1), (0, 1)), repeat=width))
    assert len(diagonals) == 4
    for omitted in range(4*width):
        projected = {word[:omitted]+word[omitted+1:] for word in words.values()}
        assert len(projected) == 4**width
    print("3 intervals, 216 joint refinements, 64 answer profiles vs 4 for one repeated"
          " choice; 64 survive any single raw erasure;", controls, "original 148-side controls")
    return tuple(selected.values())


def paid_returns(words):
    """Central coordinates of one active name, with four projected positions.
    Both copies carry the same table. Extra coordinates match here. A mismatch
    on extra coordinates can only disable the flip. No full U simulation.
    """
    assert len(words) == 4 and all(len(w) == 4 for w in words)
    tables = [sum(v << k for k, v in enumerate(w)) for w in words]
    size = 1 << 4

    def v(x, theta, test, mask, b):
        a, c, h, z, old = x
        initial = not (z & mask)
        if initial and ((h >> old) & 1):
            a, c = c, a
        # F has undone the rank encoding at the turn. B is the actual bit.
        z ^= theta ^ test
        if not (z & mask):
            h ^= 1 << (1-b)
        z ^= theta ^ test
        if initial and ((h >> old) & 1):
            a, c = c, a
        return a, c, h, z, old

    names, supports = 0, set()
    for omitted in range(4):
        mask = size-1-(1 << omitted)
        for test in range(size):
            for x in product(range(2), range(2), range(4), range(size), range(2)):
                names += 1
                a, c, h, z, old = x
                hits = []
                for theta in tables:
                    # On a correct unomitted part B=old for either submission.
                    # Else try *both* possible B, even for wrong versions.
                    wrong = (theta ^ test) & mask
                    active = not ((z ^ theta ^ test) & mask)
                    for b in ((0, 1) if wrong else (old,)):
                        out = v(x, theta, test, mask, b)
                        assert out[:2] == (a, c) and out[3:] == (z, old)
                        assert (out != x) == active
                        assert v(out, theta, test, mask, b) == x
                    if active:
                        hits.append(theta)
                assert len(hits) <= 1
                if hits:
                    supports.add(hits[0])
        # A fixed input with the offered candidate distinguishes it from
        # all others using the first return, with either last submission.
        for theta in tables:
            for s in (0, 1):
                test = (theta & mask) | (s << omitted)
                x = (0, 1, 0, 0, 1)
                got = {u for u in tables if v(x, u, test, mask, 1) != x}
                assert got == {theta}
                # A live mismatch on a matching assignment would move a.
                assert v(x, theta, test, mask, 0)[:2] == (1, 0)
                same = (0, 0, 0, 0, 1)
                assert v(same, theta, test, mask, 0)[:2] == (0, 0)
        # In the enlarged coherent experiment take four antisymmetric
        # combinations on distinct candidates. Integer Gram matrix on
        # their orthonormal span, before the common factor 1/2.
        signs = []
        for theta in tables:
            row = []
            for test in tables:
                left, right = (0, 1, 0, 0, 1), (0, 1, 1, 0, 1)
                pair = tuple(v(u, theta, test, mask, 1) for u in (left, right))
                assert pair in ((left, right), (right, left))
                row.append(1 if pair[0] == left else -1)
            signs.append(row)
        matrix = sp.Matrix(signs)
        assert matrix*matrix.T == 4*sp.eye(4)
    assert supports == set(tables)
    print("paid return projection:", names, "known names incl. omissions and versions;"
          " at most 1 of 4 tables changes each name, old a fixed, second return exact;"
          " enlarged coherent test Gram = I_4")


def paired_intervals():
    """Keep both command words free. Correlate only the physical refinements."""
    j, width, flat = 16, 3, F(1, 16)
    n, p = 4**j, F(1, 4**(j+1))
    m = (4*n)**6
    assert j % 4 == 0 and 4*n % 5 == 4
    reg = next(examples())[0]
    events, controls, matching = {}, 0, {s: set() for s in (-1, 1)}
    for e, t in product((0, 1), (-1, 1)):
        values = [flat]
        for side in (1, -1):
            d = (0, 2*side*e, 5*t, -2*side*e-5*t, 0)
            row = [flat+p*v for v in d]
            assert sum(a+b for a, b in zip(row, row[1:])) == 8*flat
            assert all(v.numerator % 5 and (v*m).denominator == 1 for v in row)
            assert max(abs(u-v) for u, v in zip(d, d[1:])) <= 12
            assert ((8+flat)*m < (8+row[2])*m) == (t == 1)
            assert ((8+flat+side*p)*m < (8+row[1])*m) == (e == (side == 1))
            values.extend(row[1:])
        assert values[::4] == [flat]*3
        assert shear_extend(values, j+2)[::4] == values
        for centre in range(8):
            check_shear_original(values, j+1, centre)
            controls += 1
        data = (0, values[1]-flat, values[5]-flat)
        bills = joint(reg, (1, 2, 3), n, data=data, prices=True, engine=True)
        for (s, tau), (q, cap, step) in zip(product((1, -1), repeat=2), bills):
            y = int(q > cap)
            assert q == 2*y*step and y == (tau != (1-2*e)*s)
            assert tau == s*(-1)**(y+e)
            if not y:
                matching[s].add(data[1 if s == 1 else 2]+tau*p)
            if t == tau:
                events[e, s, tau] = y
    assert all(matching[s] == {s*p} for s in matching)
    patterns = list(product((0, 1), repeat=width))
    commands = list(product((1, -1), repeat=width))
    # All nonempty restrictions on e at width 3. Neither command is restricted.
    for subset in range(1, 1 << len(patterns)):
        allowed = [e for k, e in enumerate(patterns) if subset & (1 << k)]
        codes = set()
        for signs in commands:
            profiles = set()
            for e, tau in product(allowed, commands):
                y = tuple(events[a, b, c] for a, b, c in zip(e, signs, tau))
                profiles.add((tau, y))
                codes.add((e, y))
                assert tau == tuple(s*(-1)**(u+v) for s, u, v in zip(signs, e, y))
            assert len(profiles) == len(allowed)*2**width
        assert len(codes) == len(allowed)*2**width
    assert 2**(width+1) < 3**width < 4**width
    print("3 paired sites, all 255 nonempty pattern sets, both command words free;"
          " exact K_min = 8 times pattern count, shared 16 < 27 < independent 64;",
          controls, "original 148-side controls")


def overlap_surface():
    """Route to a future vertex. Sharp binary upper sets for the scalar interface."""
    for start, length in product(range(4), range(4, 21)):
        strides = [4**(length-1-k) for k in range(length)]
        for axis in range(4):
            used = [v for k, v in enumerate(strides) if (start+k) % 4 == axis]
            assert sum(used) < 2*strides[0]
            # In finest tested units, target is on the grid of the first of
            # the last four levels. Finish on the last occurrence of this axis.
            for endpoint in (2*strides[0], 2*strides[0]+4**3, 5*strides[0]):
                extra = endpoint-sum(used)
                assert extra >= 0 and extra % used[-1] == 0

    j, side, rank = 13, 3, 4
    n = 4**j
    c = j % 4
    points = list(product(range(side), repeat=4))
    front = [x for x in points if sum(x) == rank and x[c] > 0]
    assert len(front) == 13
    reg = next(examples())[0]
    for left, right in ((0, 0), (0, 1), (1, 1)):
        response = joint(reg, (1, 2, 3), n,
                         data=(-F(2*left, n), -F(left, 2*n), -F(right, 2*n)),
                         engine=True)
        assert response == ((0, 1, 0, 1) if left < right else (0, 1, 1, 0))

    def shift(x, by):
        return x[:c]+(x[c]+by,)+x[c+1:]

    starts = [shift(x, -1) for x in front]
    masks = set()
    for word in product((0, 1), repeat=len(front)):
        on = {v for v, bit in zip(front, word) if bit}

        def mark(x):
            return int(sum(x) > rank or x in on)

        changes = tuple(mark(shift(x, 1))-mark(x) for x in points)
        assert set(changes) <= {0, 1}
        assert tuple(mark(shift(x, 1))-mark(x) for x in starts) == word
        masks.add(changes)
    assert len(masks) == 8192
    print("overlap: exact routes for all phases over 4-20 levels;"
          " 8192 scalar masks on 81 sites with 13 independent choices")


def old_cell_rigidity():
    """Integer identities for the scalar theorem, independent of any shear data."""
    C0, H = 10300, F(1, 4**12)
    assert C0*H < F(1, 512)
    for B in (4, 16, 64, 256):
        weights = [a*(B-a) for a in range(B+1)]
        assert min(weights[1:-1]) == B-1 and sum(weights) == B*(B*B-1)//6
        # Coefficients after summing adjacent drops by parts.
        assert [weights[k+1]-weights[k] for k in range(B)] == [
            B-1-2*k for k in range(B)]
        assert C0*(H/B)*sum(weights) < 2*min(weights[1:-1])
        assert 3*C0*H < 2-C0*H
    # w_d averaged on one residue class mod b, d = b * r.
    a, b, r, k = sp.symbols('a b r k', integer=True, positive=True)
    w = lambda num, den: num*(den-num)/den**2
    mu = lambda den: (1-den**-2)/6
    identity0 = sp.summation(w(a+k*b, b*r), (k, 0, r-1))/r
    assert sp.simplify(identity0-mu(b*r)-(w(a, b)-mu(b))/r**2) == 0
    assert F(32, 5)**2*F(17, 240) < 4
    # Size 4^6, exact second moment with no limiting argument.
    length, m = 6, 4**6
    numerators = [0]*m
    for l in range(1, length+1):
        d = 4**l
        for i in range(m):
            u = i % d
            numerators[i] += u*(d-u)*(m//d)**2
    average = F(sum(numerators), m**3)
    variance = F(sum(v*v for v in numerators), m**5)-average**2
    assert average >= F(5*length, 32) and variance <= F(17*length, 240)
    print("old cell: exact moment coefficients for 4/16/64/256, periodic average identity,"
          " variance bound on 4096 sites")


def rotation_ties(n, b):
    """Integer difference of the skew part, including a simultaneous half-integer."""
    m, T = n**6, n**12*isqrt(n)
    N, c = n**6*isqrt(n), isqrt(n)//2
    assert (n*b).denominator == 1 and F(1, 4) <= b <= F(1, 2)
    d = F(4*m*m-1, 4*m*m+1)
    s = F(4*m, 4*m*m+1)
    assert 0 < T*d-(T-c) == (N-T*s)/(2*m)
    assert 2*(N-T*s) < F(1, 2*n)
    tied = ((T-c)*b) % 1 == F(1, 2)

    def skew(sign):
        def column(u, v):
            return (nearest(-T*(d*u+sign*s*v)), nearest(-T*(d*v-sign*s*u)))
        x, y = column(1, 1)
        return sum(column(b, b+1)) - b*x - (b+1)*y

    assert skew(1)-skew(-1) == -4*N
    return tied


def old_knot_centres(knots, j, centres):
    """Exact original signed controls in the spatial block 12."""
    n, m = 4**j, 4**(6*j)
    assert all((n*u).denominator == 1 for u in knots)

    def b(k):
        return F(1, 4)+2*sum(max(0, F(k, n)-u) for u in knots)

    def matrix(k):
        x = b(k)
        e = sp.eye(4)
        e[1, 1], e[1, 2], e[2, 1] = 1+x, -1, -x
        return e

    tied = 0
    for centre in centres:
        tied += rotation_ties(n, b(centre))

        def read(x):
            word = identity(m)
            value = b(centre+x[1]//2)*m
            assert value.denominator == 1
            word[5], word[6], word[9], word[65] = m+int(value), -m, -int(value), 3*m//2
            return tuple(word)

        paths = {}
        rows = original.issued_differences(
            n, read, markers, widths=(m, n**12*isqrt(n)), separate=True, delivery=paths)
        assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
        assert all(tuple(v) == (0, 0) for pair in rows for v in pair)
        for meter in (0, 1):
            def path(sign):
                raw = sp.Matrix(paths[meter, 0, sign, 1, sign])
                return matrix(centre).inv()*raw[:4, :4]*matrix(centre+sign)/raw[4, 4]
            defect = path(1)+path(-1)-2*I
            assert defect == (-F(2, n)*int(F(centre, n) in knots))*(I[:, 2]*I[:, 1].T)
    return tied


def retained_knots():
    """One or three retained bits. All neighbouring starts still transmit tau."""
    width, pitch, j = 3, F(1, 4**6), 13
    n = 4**j
    assert j % 4 == 1
    locations = ((1, 2, 6), (0, 4, 5))
    assert [[sum(u**k for u in row) for k in range(3)] for row in locations] == [
        [3, 9, 41], [3, 9, 41]]
    bases = [(1+8*k)*pitch for k in range(width)]
    reg = next(examples())[0]
    roles = (1, 2, 3)
    outer, all_bills, archived, messages, shared = set(), set(), set(), set(), set()
    tied, controls = 0, 0

    @lru_cache(None)
    def table(level, values):
        return joint(reg, roles, 4**level, data=values, engine=True)

    for pattern in product((0, 1), repeat=width):
        knots = tuple(base+pitch*i for base, e in zip(bases, pattern) for i in locations[e])

        def b(u):
            return F(1, 4)+2*sum(max(0, u-r) for r in knots)

        def area(u):
            return u/4+sum(max(0, u-r)**2 for r in knots)

        def z(u, step):
            return b(u)-b(u+step)

        def check_site(level, u):
            h = F(1, 4**level)
            other = u+h if level % 4 == 1 else u
            values = (z(u, h), z(u, h/4), z(other, h/4))
            signals = table(level, values)
            changed = int(level % 4 == 1 and u+h in knots)
            assert signals == ((0, 1, 0, 1) if changed else (0, 1, 1, 0))
            for (s, t), y in zip(product((1, -1), repeat=2), signals):
                assert s*(-1)**(y+changed*(s == -1)) == t

        outside = []
        for base in bases:
            for u in (base-pitch, base, base+7*pitch):
                outside.extend((b(u), area(u)))
        outer.add(tuple(outside))
        for level in (j, j+1, j+2, j+3, j+4):
            h = F(1, 4**level)
            # Representatives of every slope, both sides of every kink,
            # and the old interval ending there. Check the actual shift too.
            for knot in knots:
                for u in (knot-2*h, knot-h, knot, knot+h):
                    check_site(level, u)
                    assert area(u+h)-area(u) == h*(b(u)+b(u+h))/2
                    fine = [b(u+i*h/4) for i in range(5)]
                    assert sum(a+c for a, c in zip(fine, fine[1:])) == 4*(fine[0]+fine[4])
        old_signs, bills = [], []
        h, m = F(1, n), n**6
        for k, (base, e) in enumerate(zip(bases, pattern)):
            old = z(base-h, h)
            fresh = z(base, h/4)
            assert old == -6*k*h and fresh == -(6*k+2*e)*h/4
            pivot = m*(9+b(base)+(6*k+1)*h)
            assert pivot.denominator == 1
            old_signs.append(int(pivot < m*(9+b(base+h))))
            tau = 2*e-1
            bills.append((old-h, fresh+tau*h/4))
            assert table(j, (old, z(base-h, h/4), fresh))[2+(tau == -1)] == 0
        assert tuple(old_signs) == pattern
        all_bills.add(tuple(bills))
        archived.add(tuple(old_signs))
        for tau in product((-1, 1), repeat=width):
            y = tuple(int(t != 2*e-1) for e, t in zip(pattern, tau))
            messages.add((y, tau))
            if len(set(pattern)) == 1:
                shared.add((y, tau))
        if pattern in ((0, 1, 0), (1, 0, 1)):
            centres = {int(n*u) for u in knots} | {int(n*u)-1 for u in bases}
            first = int(n*knots[0])
            centres |= {first+2**(j-1)+i for i in (-1, 0, 1)}
            tied += old_knot_centres(knots, j, sorted(centres))
            controls += len(centres)
    assert tied == 2 and len(archived) == 2**width
    assert len(outer) == len(all_bills) == 1
    assert len(messages) == 4**width and len(shared) == 2**(width+1)
    assert (0, 1, 1, 1) == table(j, (0, 0, F(-1, 4*n)))  # half of the required jump
    print("3 old bits: same outer transports and marked inputs, 8 archives, 64 vs 16"
          " profiles; neighbouring starts through j+4;", controls,
          "original 148-side controls incl.", tied, "simultaneous ties")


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
    two_holders()
    price_memory()
    identical_bills()
    paid_returns(four_profiles())
    paired_intervals()
    overlap_surface()
    old_cell_rigidity()
    retained_knots()
    from check_jump_profile import jump_profile
    jump_profile()
    from check_paid_lift import paid_lift
    paid_lift()


if __name__ == "__main__":
    replay()
