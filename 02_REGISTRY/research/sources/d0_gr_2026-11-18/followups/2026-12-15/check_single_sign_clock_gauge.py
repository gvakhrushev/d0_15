"""Single clock copy. Exact RC1 on a short measured NPS2 run.

Physical bits e,h,t,ell. The extra ell is a paid wire prepared by G^19 v;
it is neither initialized freely at |+> nor inverted. Z denotes the
diagonal endpoint of SourceI^2 on its port. Spin factors out at these
endpoints. The arithmetic decomposition of T is not another execution,
and does not derive a physical price or prescribe a normalization law.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import product


def need(test, why):
    if not test:
        raise ArithmeticError(why)


# Z[a], a^2=p, p^2=1-p. Low coefficients first.
zero = (0, 0, 0, 0)
one = (1, 0, 0, 0)
a = (0, 1, 0, 0)
p = (0, 0, 1, 0)


def add(x, y):
    return tuple(u+v for u, v in zip(x, y))


def neg(x):
    return tuple(-u for u in x)


def sigma(x):
    return x[0], -x[1], x[2], -x[3]


@lru_cache(None)
def mul(x, y):
    z = [0]*7
    for i, u in enumerate(x):
        for j, v in enumerate(y):
            z[i+j] += u*v
    for j in (6, 5, 4):
        z[j-4] += z[j]
        z[j-2] -= z[j]
    return tuple(z[:4])


def power(x, n):
    u = one
    for _ in range(n):
        u = mul(u, x)
    return u


def total(xs):
    u = zero
    for x in xs:
        u = add(u, x)
    return u


v = a, p
perp = neg(p), a
p3 = power(p, 3)
minus = neg(one)


def scatter(out, i, x):
    z = add(out.get(i, zero), x)
    if z != zero:
        out[i] = z
    else:
        out.pop(i, None)


def spin(i, j, x, inverse):
    # Column of G on an ordered pair, not a new Spin operation.
    s = neg(p) if inverse else p
    return {i: a, j: s} if x == i else {i: neg(s), j: a}


@lru_cache(None)
def block(g, reverse=False):
    # 000,001,010,011,10,11 have weights p^3,p^4,p^4,p^5,p^3,p^4.
    # Both short leaves split once, so each wire sees three decisions.
    rows = defaultdict(list)
    for i, j, k in product(range(2), repeat=3):
        w = power(p, 3+i+j+k)
        if g is None:
            rows[0, 0].append(neg(w) if not i and (j or k) else w)
        elif i and j:
            rows[0, 1].append(w if reverse else neg(w))
            rows[1, 0].append(neg(w) if reverse else w)
        else:
            for bit in (0, 1):
                flip = (i == 1) or ((i, j, k) == (0, 1, 0) and bit == g)
                rows[bit, bit].append(neg(w) if flip else w)
    return {ij: total(values) for ij, values in rows.items()}


def leaves():
    weights = [(i, power(p, 3+i+j+k)) for i, j, k in product(range(2), repeat=3)]
    need(total(w for _, w in weights) == one, "all eight decisions")
    need(block(None) == {(0, 0): p3}, "signed permutation multiplier")
    s = [one, power(a, 3)]
    for g in range(2):
        need(total(neg(w) if g*i else w for i, w in weights) == mul(s[g], s[g]),
             "right S squared with same number of decisions")
        for inv in (False, True):
            b = block(g, inv)
            for i, j in product(range(2), repeat=2):
                lhs = mul(b[i, j], s[g ^ j])
                rhs = mul(p3, mul(s[g ^ i ^ 1], spin(0, 1, j, inv)[i]))
                need(lhs == rhs, "six signed permutations for p^3 S_out G S_in^-1")
    return s


E, H, TAIL, ELL = 1, 2, 4, 8  # bit masks, birth order
width = 16


def label(x):
    return 0 if not x & H else 1+int(bool(x & TAIL))


def parity(x):
    return bin(x).count("1") % 2


def word(paired):
    gates = [("G", ELL)]*19+[("G", E)]*8+[("CX", E, H)]
    if paired:
        gates.append(("CX", E, ELL))
    # Z then G^-8 via Z G^8 Z, retaining both Z's.
    gates += [("Z", E)]*2+[("G", E)]*8+[("Z", E)]
    for part in ((("CX", H, TAIL), ("CX", H, ELL)), (("G", TAIL),),
                 (("CX", H, TAIL), ("CX", H, ELL))):
        gates.extend(part)
    return gates


def gate(g, x):
    kind, t, *rest = g
    if kind == "G":
        return spin(x & ~t, x | t, x, False)
    if kind == "Z":
        return {x: minus if x & t else one}
    return {x ^ (rest[0] if x & t else 0): one}


def forward(gates, state):
    for g in gates:
        result = {}
        for x, u in state.items():
            for y, z in gate(g, x).items():
                scatter(result, y, mul(z, u))
        state = result
    return state


def prepared(x):
    u = one
    for t in (E, H, TAIL, ELL):
        u = mul(u, v[int(bool(x & t))])
    return u


def measured(gates):
    out = forward(gates, {i: prepared(i) for i in range(width)})
    mass = [total(mul(u, u) for i, u in out.items() if label(i) == b) for b in range(3)]
    need(mass[2] == zero and total(mass) == one, "exhaustive 0/10/11")
    q = forward([("G", E)]*8, {0: a, E: p})[E]
    need(mass[1] == add(mul(p, p), mul(p3, mul(q, q))), "NPS2 frequency")
    need(all(sigma(x) == x for x in mass), "measured masses")
    return total(mul(prepared(x), u) for x, u in out.items())


def sectors(gates):
    # At the end of each pair the added wire is diagonal in the X basis.
    # Check the whole body as a map on all 8 old basis states. On the
    # negative branch the 17 original G's contribute a common minus sign.
    body = gates[19:]
    old = [g for g in body if g[-1] != ELL]
    for i in range(ELL):
        plain = forward(old, {i: one})
        for sign in (one, minus):
            actual = forward(body, {i: one, i+ELL: sign})
            for j in range(ELL):
                amp = plain.get(j, zero)
                if sign == minus:
                    amp = mul(sigma(amp), one if parity(i ^ j) else minus)
                need(actual.get(j, zero) == amp and actual.get(j+ELL, zero) == mul(sign, amp),
                     "both X sectors, even for dirty inputs")

    # Bound the actual leakage, with a separate exact comparison in Q(a)
    # for the passive amplitude. The auxiliary does not rotate back.
    u, w = (forward(gates[:19], {0: a, ELL: p})[i] for i in (0, ELL))
    small = mul(add(u, neg(w)), add(u, neg(w)))
    def positive(x):
        def sign(t, z):
            # Twice t+zp is (2t-z)+z sqrt(5).
            k = 2*t-z
            large = k if k*k > 5*z*z else z
            return (large > 0)-(large < 0)
        ev, odd = (x[0], 0, x[2], 0), (x[1], 0, x[3], 0)
        left, right = sign(*ev[::2]), sign(*odd[::2])
        if left*right >= 0:
            return left+right > 0
        diff = add(mul(ev, ev), neg(mul(p, mul(odd, odd))))
        return left*sign(*diff[::2]) > 0

    scaled = mul(small, (500000, 0, 0, 0))
    need(positive(add(scaled, (-727, 0, 0, 0))) and
         positive(add(neg(scaled), (729, 0, 0, 0))), "negative-sector mass")
    # Multiply both overlaps by 2 to avoid half-integers.
    plain = forward(old, {i: prepared(i) for i in range(ELL)})
    # prepared(i) includes a at ell=0. Contracting twice contributes p.
    full = forward(gates, {i: prepared(i) for i in range(width)})
    for b in range(3):
        def overlap(state):
            return total(mul(prepared(i), z) for i, z in state.items() if label(i) == b)

        def mass(state):
            return total(mul(z, z) for i, z in state.items() if label(i) == b)

        c, m = overlap(plain), mass(plain)
        twice = mul(add(a, p), mul(add(u, w), c))
        twice = add(twice, neg(mul(add(a, neg(p)), mul(add(u, neg(w)), sigma(c)))))
        need(mul(add(p, p), overlap(full)) == twice, "measured passive overlaps")
        mixed = add(mul(add(add(one, one), neg(small)), m), mul(small, sigma(m)))
        need(mul(add(p, p), mass(full)) == mixed, "actual masses in both sectors")


def clock(gates, s):
    # Full stage addresses. The measured split retains all three complete
    # child spaces, each with a real helper birth and two cancelling CX.
    addr, marks = [], {}

    def stage(name, size, grade):
        indices = []
        for x in range(size):
            i = len(addr)
            indices.append(i)
            addr.append((name, x))
            marks[i] = grade(x)
        return indices

    births = [stage(("birth", j), 1 << j,
                    lambda x: (j+parity(x)) % 2) for j in range(4)]
    layers = []
    mask, bit = width-1, 0
    for k, g in enumerate(gates):
        layers.append(stage(("body", k), width, lambda x: bit ^ parity(x & mask)))
        if g[0] == "G":
            need(mask & g[1], "Z is present on G")
            bit ^= 1
        if g[0] == "CX" and mask & g[2]:
            mask ^= g[1]
    need((mask, bit) == (width-1, 0), "return grade before measurement")
    layers.append(stage(("split",), width, parity))
    slots = births+layers
    children, helps, last = [], [], []

    def cx(x):
        return x ^ (width if x & E else 0)

    for b in range(3):
        children.append(stage(("child", b), width, parity))
        helps.append(stage(("helper", b), 2*width, lambda x: 1 ^ parity(x)))
        last.append(stage(("last", b), 2*width, lambda x: 1 ^ parity(cx(x))))
    size = len(addr)

    # Independent RC1 calculation by direct columns of the passive R.
    target = [{} for _ in addr]
    for j, indices in enumerate(births):
        for x, i in enumerate(indices):
            target[i] = {slots[j+1][x+(t << j)]: v[t] for t in range(2)}
    for k, g in enumerate(gates):
        for x, i in enumerate(layers[k]):
            target[i] = {layers[k+1][y]: u for y, u in gate(g, x).items()}
    for x, i in enumerate(layers[-1]):
        target[i] = {children[label(x)][x]: one}
    for b in range(3):
        for x, i in enumerate(children[b]):
            target[i] = {helps[b][x+width*t]: v[t] for t in range(2)}
        for x, i in enumerate(helps[b]):
            target[i] = {last[b][cx(x)]: one}
        for i in last[b]:
            y = cx(addr[i][1])
            t, x = divmod(y, width)
            for u in range(2):
                target[i][helps[b][x+width*u]] = mul(perp[u], perp[t])
            mass = v[t]
            if b != label(x):
                target[i][children[b][x]] = mass
                continue
            for j in reversed(range(4)):
                t, x = divmod(x, 1 << j)
                for u in range(2):
                    target[i][slots[j+1][x+(u << j)]] = mul(mass, mul(perp[t], perp[u]))
                mass = mul(mass, v[t])
            target[i][0] = mass

    # Independently check T^* T on every column, including defects.
    rows = defaultdict(dict)
    for i, col in enumerate(target):
        for j, u in col.items():
            rows[j][i] = u
    for i, col in enumerate(target):
        gram = {}
        for j, u in col.items():
            for k, z in rows[j].items():
                scatter(gram, k, mul(u, z))
        need(gram == {i: one}, "RC1 unitary")

    # Factor the same T on the whole direct sum. Each factor below is
    # a permutation with signs plus disjoint two-dimensional rotations.
    factors = []

    def factor():
        f = [{i: one} for i in range(size)]
        factors.append(f)
        return f

    def rotate(f, i, j, inv=False):
        f[i], f[j] = spin(i, j, i, inv), spin(i, j, j, inv)

    first = factor()
    for k, g in enumerate(gates):
        for x, i in enumerate(layers[k]):
            first[i] = {layers[k][y]: u for y, u in gate(g, x).items()}
    for b in range(3):
        for ids in (helps[b], last[b]):
            for x, i in enumerate(ids):
                first[i] = {ids[cx(x)]: one}
    remove = factor()
    for ids in last:
        for x in range(width):
            rotate(remove, ids[x], ids[x+width], True)
    active = [last[label(x)][x] for x in range(width)]
    for j in reversed(range(4)):
        remove = factor()
        for x in range(1 << j):
            rotate(remove, active[x], active[x+(1 << j)], True)
    route = factor()
    for j, ids in enumerate(slots[:-1]):
        for x, i in enumerate(ids):
            route[i] = {slots[j+1][x]: one}
    for x, i in enumerate(layers[-1]):
        route[i] = {children[label(x)][x]: one}
    for b in range(3):
        for x in range(width):
            route[children[b][x]] = {helps[b][x]: one}
            route[last[b][x+width]] = {helps[b][x+width]: one}
            if b != label(x):
                route[last[b][x]] = {children[b][x]: one}
        for x, i in enumerate(helps[b]):
            route[i] = {last[b][x]: one}
    route[active[0]] = {0: one}
    for j in range(4):
        for x in range(1 << j):
            t = x+(1 << j)
            route[active[t]] = {slots[j+1][t]: one}
    create = factor()
    for j in range(4):
        for x in range(1 << j):
            rotate(create, slots[j+1][x], slots[j+1][x+(1 << j)])
    for ids in helps:
        for x in range(width):
            rotate(create, ids[x], ids[x+width])

    # Propagate every grade and multiply the signed leaf sums as sparse
    # column matrices. The S^2 factor on the right is already included.
    grade = dict(marks)
    raw = [{i: mul(s[grade[i]], s[grade[i]])} for i in range(size)]
    for f in factors:
        new, columns = {}, []
        for i, column in enumerate(f):
            block_sum = {}
            for j, u in column.items():
                g = grade[i] ^ int(u == a)
                need(new.setdefault(j, g) == g, "grade consistency on each output")
                if len(column) == 1:
                    block_sum[j] = mul(p3, u)
                else:
                    lo = min(column)
                    inv = (column[max(column)] if i == lo else neg(column[lo])) == neg(p)
                    block_sum[j] = block(grade[lo], inv)[int(j != lo), int(i != lo)]
            columns.append(block_sum)
        need(len(new) == size, "onto")
        grade = new
        for i, col in enumerate(raw):
            result = {}
            for k, mass in col.items():
                for j, z in columns[k].items():
                    scatter(result, j, mul(mass, z))
            raw[i] = result
    need(grade == marks, "grade on all birth and child defects")
    scale = power(p3, len(factors))
    for i, col in enumerate(target):
        expected = {j: mul(scale, mul(s[marks[j]], mul(u, s[marks[i]]))) for j, u in col.items()}
        need(raw[i] == expected, "all columns A=p^(3L) S T S")
        for j, u in col.items():
            need(sigma(u) == (neg(u) if marks[i] ^ marks[j] else u), "sigma(T)=D T D")
            need(sigma(raw[i][j]) == raw[i][j], "unextended field")
    print("RC1 dimension", size, "factors", len(factors), "uniform choices",
          3*(len(factors)+1), "metric exponents", 3*len(factors), 3*len(factors)+3)
    return target, raw, marks, scale


if __name__ == "__main__":
    roots = leaves()
    good, broken = word(True), word(False)
    sectors(good)
    c = measured(good)
    need(sigma(c) == c, "passive return in Q(p)")
    wrong = measured(broken)
    need(sigma(mul(wrong, wrong)) != mul(wrong, wrong), "missing companion CX breaks IF14")
    clock(good, roots)
