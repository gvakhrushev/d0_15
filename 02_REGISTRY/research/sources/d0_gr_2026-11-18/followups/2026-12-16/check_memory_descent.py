"""Exact finite KJ6/KJ8 checks on two letters. No choice of physical input."""
from fractions import Fraction as Q
from itertools import product
from math import comb


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


# Bits X,Y,XX,XY,YX,YY represent the nonconstant part of a unit over F_2.
def mul(a, b, degree=2):
    cross = ((b & 3) << 2 if a & 1 else 0) ^ ((b & 3) << 4 if a & 2 else 0)
    return (a ^ b ^ cross) & (0, 3, 63)[degree]


def generated(degree):
    seen, queue = {0}, [0]
    for g in queue:
        for a in (1, 2):
            h = mul(a, g, degree)
            if h not in seen:
                seen.add(h)
                queue.append(h)
    return tuple(queue)


# Coordinates u(g) mean ket amplitudes u(g)/sqrt(|G|). In these coordinates
# the normalized fiber sum |ker|^(-1/2) sum is the arithmetic mean.
def down(u, degree):
    base = groups[degree]
    total = dict.fromkeys(base, 0)
    for g, x in u.items():
        total[mul(g, 0, degree)] += x
    return {h: Q(s*len(base), len(u)) for h, s in total.items()}


def up(v, degree, target):
    return {g: v[mul(g, 0, degree)] for g in groups[target]}


def dot(u, v):
    return Q(sum(u[x]*v[x] for x in u), len(u))


def check_refinement():
    need(tuple(map(len, groups)) == (1, 4, 32), "generated subgroups")
    need(mul(1, 2) != mul(2, 1), "order collapsed")
    for low, high in ((0, 1), (1, 2), (0, 2)):
        small, big = groups[low], groups[high]
        fibers = {y: [x for x in big if mul(x, 0, low) == y] for y in small}
        need(all(len(f)*len(small) == len(big) for f in fibers.values()), "fibers")
        u = {x: x*x-2*x for x in big}
        v = {y: 2*y-1 for y in small}
        lift = up(v, low, high)
        need(down(lift, low) == v and dot(lift, lift) == dot(v, v), "isometry")
        need(dot(u, lift) == dot(down(u, low), v), "normalized adjoint")
        for a in big:
            # Full basis test: both L_a and its transpose permute whole fibers.
            inverse = next(b for b in big if mul(a, b, high) == 0)
            need(mul(inverse, a, high) == 0, "two-sided inverse")
            for b in (a, inverse):
                for y, fiber in fibers.items():
                    image = {mul(b, x, high) for x in fiber}
                    need(image == set(fibers[mul(b, y, low)]), "shift or adjoint")
    u = {x: 3*x-1 for x in groups[2]}
    v = {0: 5}
    need(down(down(u, 1), 0) == down(u, 0), "composed sum")
    need(up(up(v, 0, 1), 1, 2) == up(v, 0, 2), "composed lift")


# Q8 is encoded by +/-1, +/-2, +/-3, +/-4 for +/-1, +/-i, +/-j, +/-k.
def quat(a, b):
    table = ((1, 2, 3, 4), (2, -1, 4, -3), (3, -4, -1, 2), (4, 3, -2, -1))
    return (1 if a*b > 0 else -1)*table[abs(a)-1][abs(b)-1]


def shift(q, a, state):
    return {(quat(q, b), mul(a, g)): x for (b, g), x in state.items()}


def chi(g):
    return -1 if g & 1 else 1


def twist(state):
    return {(chi(g)*q, g): x for (q, g), x in state.items()}


def check_signs():
    group = groups[2]
    need(all(chi(mul(a, b)) == chi(a)*chi(b) for a, b in product(group, repeat=2)),
         "not a character")
    need(quat(2, 3) == -quat(3, 2) == 4, "central sign")
    # Odd Q8 ket. Ratios below divide by its actual squared norm.
    omega = {(q, g): q for q, g in product((-1, 1), group)}
    ket = {(q, 0): q for q in (-1, 1)}
    marked = twist(omega)
    need(marked != omega and {k: x*x for k, x in marked.items()} ==
         {k: x*x for k, x in omega.items()}, "identical diagonal probabilities")
    for q, a in ((2, 1), (-2, 2), (3, 1), (-3, 2)):
        need(twist(shift(q, a, omega)) == shift(chi(a)*q, a, marked), "KJ8")
    # KR5 sign leaves p and p^2. Powers represented as integer pairs in Z[p].
    powers = [(1, 0)]
    for _ in range(6):
        a, b = powers[-1]
        powers.append((b, a-b))
    for state, overlap, norm, paid in ((omega, -1, 0, powers[6]),
                                       (ket, 0, 2, (3, -4)), (marked, 1, 4, powers[0])):
        x, y = shift(2, 1, state), shift(-2, 2, state)
        keys = x.keys() | y.keys()
        mass = sum(t*t for t in state.values())
        cross = sum(x.get(k, 0)*y.get(k, 0) for k in keys)
        total = sum((x.get(k, 0)+y.get(k, 0))**2 for k in keys)
        need(Q(cross, mass) == overlap and Q(total, mass) == norm, "coherent sum")
        response = tuple(powers[2][j]+2*Q(cross, mass)*powers[3][j]+powers[4][j]
                         for j in (0, 1))
        need(response == paid, "weighted sign leaves")
    # Fraction of norm retained by the projector on the constant memory mode.
    for state, expected in ((omega, 1), (ket, Q(1, len(group))), (marked, 0)):
        u = {g: state.get((1, g), 0) for g in group}
        v = down(u, 0)
        need(dot(v, v)/dot(u, u) == expected, "constant projection")


def move(g, bits, degree, copies):
    """Regular permutation of wire positions, not of input kets."""
    layers = groups[degree]
    width = len(layers)
    return sum(((bits >> (j*width+i)) & 1) << (j*width+layers.index(mul(g, h, degree)))
               for j in range(copies) for i, h in enumerate(layers))


def check_golden():
    # Use 1..3 copies of the four coordinates
    # of the first truncation. All ket addresses, including fixed ones.
    G = groups[1]
    for copies in (1, 2, 3):
        n = copies*len(G)
        leftovers = set(range(2**n))
        free, exceptional = 0, 0
        while leftovers:
            x = min(leftovers)
            orbit = {g: move(g, x, 1, copies) for g in G}
            need(all(bin(y).count("1") == bin(x).count("1") for y in orbit.values()), "raw R2 mass")
            for g, h in product(G, repeat=2):
                need(move(g, orbit[h], 1, copies) == orbit[mul(g, h, 1)], "composition")
            leftovers.difference_update(orbit.values())
            if len(set(orbit.values())) < len(G):
                exceptional += len(set(orbit.values()))
                continue
            free += len(G)
            color = {y: chi(g) for g, y in orbit.items()}
            for g, y in orbit.items():
                for h in G:
                    need(color[move(h, y, 1, copies)] == chi(h)*color[y], "global twist")
        need(free+exceptional == 2**n and free >= len(G)*copies, "lost words")
        need(2 <= exceptional <= (len(G)-1)*2**(n//2), "exceptional heat dimension")
        need(exceptional == 3*2**(n//2)-2*2**copies, "independent fixed-point count")
        print("R2 bits", n, "free", free, "exceptional", exceptional)

    # All new shifts, all old and new one-hot words. Verify the left
    # quotient action and a genuinely noncommuting embedded algebra.
    for g in groups[2]:
        for i, h in enumerate(groups[2]):
            before = mul(h, 0, 1)
            after = mul(mul(g, h), 0, 1)
            need(after == mul(mul(g, 0, 1), before, 1), "quotient")
            y = move(g, 1 << i, 2, 1)
            need(y == 1 << groups[2].index(mul(g, h)), "one-hot regular block")
    need(len({move(g, 1, 2, 1) for g in groups[2]}) == 32, "algebra rank")
    need(move(1, move(2, 1, 2, 1), 2, 1) != move(2, move(1, 1, 2, 1), 2, 1),
         "lost ordered products")
    # A nontrivial shift has fixed basis words; on the odd sector a
    # negative twist reverses its strictly positive trace.
    need(sum(move(1, x, 1, 1) == x for x in range(16)) == 4, "trace obstruction")


def check_packing():
    # Equal-weight words, sorted by integer, split into regular orbits.
    # Compare without assuming a fixed trace on the residual words.
    group = groups[2]
    b = len(group)
    for n in range(7, 15):
        rows = [[] for _ in range(n+1)]
        for x in range(1 << n):
            rows[bin(x).count("1")].append(x)
        rest, orbit_count = 0, 0
        for k, row in enumerate(rows):
            need(len(row) == comb(n, k), "multiplicity")
            m, tail = divmod(len(row), b)
            rest += tail
            for i in range(m):
                base = dict(zip(group, row[b*i:b*(i+1)]))
                orbit_count += 1
                for g in (1, 2):
                    image = {base[mul(g, h)] for h in group}
                    need(image == set(base.values()), "permutation")
                    need(all(bin(x).count("1") == k for x in image), "changed R2 weight")
                    need(all(chi(mul(g, h)) == chi(g)*chi(h) for h in group), "phase")
        need(orbit_count > 0 and b*orbit_count + rest == 1 << n, "full input")
        need(2 <= rest <= (n+1)*(b-1), "residual dimension")
    print("packed order-32 representation, full golden layers 7..14")


def check_tower():
    # Free subgroup via two shears and finite reductions. Distinct
    # reduced words include inverses and repeated letters.
    def multiply(x, y, modulus):
        a, b, c, d = x
        u, v, w, t = y
        return tuple(r % modulus for r in (a*u+b*w, a*v+b*t, c*u+d*w, c*v+d*t))

    def letter(i, modulus):
        t, sign = abs(i), (1 if i > 0 else -1)
        return tuple(r % modulus for r in
                     (1+4*t*sign, -8*t*t*sign, 2*sign, 1-4*t*sign))

    one = (1, 0, 0, 1)
    for count, depth in ((2, 5), (3, 4), (4, 3)):
        bound = 3*(1+2*count)**2
        modulus = 1 << (2*bound**depth).bit_length()
        seen, level = {one}, [(0, one)]
        letters = [i for i in range(-count, count+1) if i]
        for i in letters:
            need(multiply(letter(i, modulus), letter(-i, modulus), modulus) == one, "inverse")
        for _ in range(depth):
            nxt = []
            for previous, x in level:
                for i in letters:
                    if i == -previous:
                        continue
                    y = multiply(x, letter(i, modulus), modulus)
                    need(y not in seen, "reduced-word collision")
                    need(tuple(r % 32 for r in y) == multiply(x, letter(i, 32), 32),
                         "congruence reduction")
                    seen.add(y)
                    nxt.append((i, y))
            level = nxt
        need(len(seen) == 1+sum(2*count*(2*count-1)**j for j in range(depth)),
             "incomplete tree")
    print("reduced words and finite congruence projections")


if __name__ == "__main__":
    groups = tuple(generated(d) for d in range(3))
    check_refinement()
    check_signs()
    check_golden()
    check_packing()
    check_tower()
    print("KJ6 subgroup sizes 1,4,32; normalized descent, shifts, adjoints and KJ8")
    print("constant, identity ket, character: interference 0,2,4; retained 1,1/32,0")
