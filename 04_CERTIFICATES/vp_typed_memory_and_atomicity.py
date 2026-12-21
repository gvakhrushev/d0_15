"""Book 01 §§01.8.3 and 01.22a. Writes, snapshots and exchange orbits."""
from fractions import Fraction
from itertools import combinations, product
from math import comb

from comparison_statistics import require

MISSING = -1


def partials(q, r):
    return tuple(product(range(MISSING, q), repeat=r))


def read(state):
    return None if MISSING in state else state


def write(state, i, value):
    return state[:i] + (value,) + state[i + 1:]


def atomic_projection(state):
    return (MISSING,) * len(state) if MISSING in state else state


def normalize(signatures):
    labels = {}
    return {s: labels.setdefault(sig, len(labels)) for s, sig in signatures.items()}


def minimize(q, r):
    states = partials(q, r)
    commands = tuple(product(range(r), range(q)))
    partition = normalize({s: read(s) for s in states})
    sizes = [len(set(partition.values()))]
    while True:
        refined = normalize({
            s: (partition[s], tuple(partition[write(s, i, b)] for i, b in commands))
            for s in states
        })
        count = len(set(refined.values()))
        if count == sizes[-1]:
            return count, sizes
        partition = refined
        sizes.append(count)


def check_partial_memory(q, r):
    states = partials(q, r)
    reached = {(MISSING,) * r}
    frontier = set(reached)
    while frontier:
        nxt = {write(s, i, b) for s in frontier for i in range(r) for b in range(q)}
        frontier = nxt - reached
        reached |= frontier
    require(reached == set(states), "reachable states")
    # Constructively distinguish every pair by at most r-1 writes and one read.
    for a, b in combinations(states, 2):
        i = next(i for i in range(r) if a[i] != b[i])
        aa, bb = a, b
        for j in range(r):
            if j != i:
                aa, bb = write(aa, j, 0), write(bb, j, 0)
        require(read(aa) != read(bb), "distinguishing suffix")
    count, rounds_ = minimize(q, r)
    require(count == (q + 1) ** r, "minimal memory")
    expected = [1] if r == 0 else [
        1 + sum(comb(r, m) * q ** (r - m) for m in range(k + 1))
        for k in range(r)
    ]
    require(rounds_ == expected, "refinement rounds")
    atomic = {atomic_projection(s) for s in states}
    require(len(atomic) == (1 if r == 0 else 1 + q ** r), "atomic snapshots")
    require(len({read(s) for s in states}) == len(atomic), "readout")
    return rounds_


def swap_mask(mask):
    return ((mask & 1) << 1) | ((mask & 2) >> 1)


def support_inventory(live, q, r):
    states = []
    for mask in range(2**r):
        states.extend((mask, "live", j) for j in live)
        archives = {(MISSING,) * r}
        support = tuple(i for i in range(r) if mask & (1 << i))
        for values in product(range(q), repeat=len(support)):
            state = [MISSING] * r
            for i, v in zip(support, values):
                state[i] = v
            archives.add(tuple(state))
        states.extend((mask, "archive", s) for s in sorted(archives))
    return tuple(states)


def exact_support_inventory(b, q=2):
    return support_inventory(range(b), q, 2)


def check_orbits(b, transpositions):
    inv = list(range(b))
    for j in range(transpositions):
        inv[2 * j], inv[2 * j + 1] = 2 * j + 1, 2 * j

    def swap(t):
        mask, mode, state = t
        return (swap_mask(mask), mode, inv[state] if mode == "live" else state[::-1])

    inventory = exact_support_inventory(b)
    require(len(inventory) == 4 * (b + 3), "inventory count")
    require(all(swap(swap(t)) == t for t in inventory), "swap squared")
    fixed = sum(swap(t) == t for t in inventory)
    orbits = {frozenset((t, swap(t))) for t in inventory}
    f = b - 2 * transpositions
    require(fixed == 2 * f + 4, "fixed under swap")
    require(len(orbits) == 2 * b + 8 + f, "orbits")
    require(len(orbits) < 3 * b + 9, "mask count vs orbits")
    # An explicitly retained two-valued frame makes the diagonal action free.
    framed = [(t, frame) for t in inventory for frame in (0, 1)]
    framed_orbits = {frozenset(((t, frame), (swap(t), 1 - frame))) for t, frame in framed}
    require(len(framed_orbits) == len(inventory), "framed orbits")
    return f, len(orbits)


def main():
    checked = []
    for q in (2, 3):
        for r in range(5):
            rounds_ = check_partial_memory(q, r)
            checked.append((q, r, rounds_))

    # Snapshot equivalence is not a congruence for independent writes.
    s, t = (-1, -1), (0, -1)
    require(atomic_projection(s) == atomic_projection(t), "partial records collapsed")
    require(atomic_projection(write(s, 1, 0)) != atomic_projection(write(t, 1, 0)), "write splits the snapshots")

    # Eight nonempty partial records and Role x Orient have different swap characters.
    nonempty = [s for s in partials(2, 2) if s != (-1, -1)]
    role_orient = list(product(range(2), repeat=3))
    partial_fixed = sum(s == s[::-1] for s in nonempty)
    product_fixed = sum((a, b, o) == (b, a, o) for a, b, o in role_orient)
    require(len(nonempty) == len(role_orient) == 8, "live and partial counts")
    require((partial_fixed, product_fixed) == (2, 4), "different swap characters")

    # A fixed parity question sees two classes, while future coordinate writes force four.
    full = tuple(product(range(2), repeat=2))
    require(len({a ^ b for a, b in full}) == 2, "parity")
    for s, t in combinations(full, 2):
        i = next(i for i in range(2) if s[i] != t[i])
        ss, tt = write(s, 1 - i, 0), write(t, 1 - i, 0)
        require((ss[0] ^ ss[1]) != (tt[0] ^ tt[1]), "future parity")

    require([8 + len({atomic_projection(s) for s in partials(2, r)}) for r in range(3)] == [9, 11, 13], "atomic capacities")
    require([8 + len(partials(2, r)) for r in range(3)] == [9, 11, 17], "asynchronous capacities")
    require(Fraction(9 ** 2 + 11 ** 2 + 13 ** 2, 33 ** 2) == Fraction(371, 1089), "atomic pair rate")
    require(Fraction(9 ** 2 + 11 ** 2 + 17 ** 2, 37 ** 2) == Fraction(491, 1369), "asynchronous pair rate")

    orbit_counts = [check_orbits(8, t) for t in range(5)]
    for b in range(1, 21):
        x, y, z = b + 1, b + 3, b + 5
        m = b + 3
        require(x + y + z == 3 * m, "total")
        require(x * x + y * y + z * z == 3 * m * m + 8, "squares")
        require(3 * m * m - (x * y + x * z + y * z) == 4, "edge deficit")
        require(m ** 3 - x * y * z == 4 * m == len(exact_support_inventory(b)), "triangle deficit")
        check_orbits(b, b // 2)
    for q in range(2, 20):
        require(((q + 1) - 1 == (q * q + 1) - (q + 1)) == (q == 2), "binary centring")

    require(orbit_counts[2] == (4, 28), "signed complete action")
    print(f"PASS {len(checked)} memory minimizations, distinguishing suffixes and snapshot control")
    print("PASS 44 entries, 33 mask representatives, 28 state orbits for the signed swap")


if __name__ == "__main__":
    main()
