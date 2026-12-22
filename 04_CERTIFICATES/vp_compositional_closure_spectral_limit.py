"""Exact character and orbit calculations for Book 01 §01.8.4.

Use the diagonal action on tensor powers of the 33-vertex permutation
representation. The trace and level weights of the limit must be specified
separately. For the chosen level weights the script checks the rational
generating function including its tail.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial, prod

ZONES = (9, 11, 13)


# The scene metric checker also loads this file directly by path.
def require(condition, reason):
    if not condition:
        raise ArithmeticError(reason)


@lru_cache(None)
def cycle_counts(n):
    """Number of permutations with f fixed points and t two-cycles."""
    if not n:
        return {(0, 0): 1}
    out = Counter()
    for k in range(1, n+1):
        # Cycle of the first letter has length k. Order its other k-1 members.
        ways = factorial(n-1) // factorial(n-k)
        for (f, t), count in cycle_counts(n-k).items():
            out[f + (k == 1), t + (k == 2)] += ways * count
    require(sum(out.values()) == factorial(n), "cycle distribution")
    return out


def characters(cycles):
    # For each zone W is the permutation representation minus one.
    # The two other virtual characters are Sym²W - 1 - W and exterior²W.
    # Test their norms, dimensions and multiplicities rather than guessing
    # a decomposition from the commutant dimension alone.
    w = [f-1 for f, _ in cycles]
    symmetric = [f*(f-3)//2 + t for f, t in cycles]
    exterior = [(f-1)*(f-2)//2 - t for f, t in cycles]
    return [1] + w + symmetric + exterior + [a*b for a, b in combinations(w, 2)]


def compute_fixed_counts(zones=ZONES):
    """Count permutations by total fixed points, also for the AF heat calculation."""
    zones = tuple(zones)
    counts = {0: 1}
    for n in zones:
        extended = Counter()
        for (f, _), multiplicity in cycle_counts(n).items():
            for k, count in counts.items():
                extended[f + k] += multiplicity * count
        counts = extended
    order = prod(map(factorial, zones))
    require(sum(counts.values()) == order, "group order")
    return counts, order


def commutant():
    counts, order = compute_fixed_counts()
    dims = characters([(n, 0) for n in ZONES])
    require(min(dims) > 0, "virtual character sign")
    gram = [[0]*len(dims) for _ in dims]
    coeff = [0]*len(dims)
    for entry in product(*(cycle_counts(n).items() for n in ZONES)):
        cycles, weights = zip(*entry)
        count = prod(weights)
        f = sum(k for k, _ in cycles)
        values = characters(cycles)
        for i, x in enumerate(values):
            coeff[i] += count*x*f**2
            for j in range(i+1):
                gram[i][j] += count*x*values[j]
    for i in range(len(dims)):
        for j in range(i+1):
            require(gram[i][j] == order*(i == j), ("character inner product", i, j))
    blocks = [12] + [7]*3 + [1]*6 + [2]*3
    require(coeff == [order*b for b in blocks], "wrong multiplicities")
    require(sum(a*b for a, b in zip(dims, blocks)) == 33**2, "missing constituents")
    return counts, order, sum(b*b for b in blocks)


def orbit_count(m, fixed_counts, group_order):
    q, r = divmod(sum(c*f**m for f, c in fixed_counts.items()), group_order)
    require(not r, "nonintegral Burnside average")
    return q


def stirling_table(max_m=20):
    s = [[0]*(max_m+1) for _ in range(max_m+1)]
    s[0][0] = 1
    for n in range(1, max_m+1):
        for k in range(1, n+1):
            s[n][k] = s[n-1][k-1] + k*s[n-1][k]
    return s


def orbit_count_by_partitions(m, stirling):
    # Each block has a zone colour and each colour has bounded capacity.
    return sum(comb(m, i)*comb(m-i, j)*prod(sum(stirling[u][:z+1])
               for u, z in zip((i, j, m-i-j), ZONES))
               for i in range(m+1) for j in range(m-i+1))


def main():
    counts, order, dimension = commutant()

    def orbits(m):
        return orbit_count(m, counts, order)

    stirling = stirling_table()
    for m in range(21):
        require(orbits(m) == orbit_count_by_partitions(m, stirling), ("partition count", m))
    require(orbits(4) == dimension == 309 > orbits(2)**2 == 144, "commutant")
    require((counts[33], counts[32], counts[31], counts[30]) == (1, 0, 169, 1070),
            "top fixed-point counts")
    # For a labelled tuple fixing k_i distinct points in zone i leaves S_(n_i-k_i).
    frames = [ks for ks in product(*(range(n+1) for n in ZONES))
              if prod(factorial(n-k) for n, k in zip(ZONES, ks)) == 1]
    require(min(map(sum, frames)) == 30 and (8, 10, 12) in frames, "pointwise frame")

    x = Fraction(1, 2000)
    series = tail = 0
    for f, c in counts.items():
        term = Fraction(c, order) * (f*f-1)*x / (1-f*f*x)
        series += term
        tail += term * (f*f*x)**80
    partial = sum((orbits(2*k)-orbits(2*k-2))*x**k for k in range(1, 81))
    require(series - partial == tail and 0 < tail < Fraction(1, 10**40), "series tail")
    print("PASS 13 orthogonal characters, multiplicities 12, 7x3, 1x6, 2x3")
    print("PASS 309 vs 144, pointwise frame 30, exact 80-level remainder")


if __name__ == "__main__":
    main()
