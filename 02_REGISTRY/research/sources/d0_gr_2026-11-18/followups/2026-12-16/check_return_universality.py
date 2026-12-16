"""Exact finite checks for contracted returns and the KX7 simultaneous comparisons.

No physical selection of weights or admission of alternative inputs is assumed.
Run with python3 -OB -W error check_return_universality.py.
"""

from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product
from math import prod


def need(test, message):
    if not test:
        raise ArithmeticError(message)


def transpose(a):
    return tuple(zip(*a))


def multiply(a, b):
    return tuple(tuple(sum(x*y for x, y in zip(row, col))
                       for col in transpose(b)) for row in a)


def trace(a):
    return sum(row[i] for i, row in enumerate(a))


def character(i, j):
    return (-1)**bin(i & j).count("1")


I = range(4)
H = tuple(tuple(character(i, j) for j in I) for i in I)
eye = tuple(tuple(int(i == j) for j in I) for i in I)
R = tuple(tuple((-1 if j == 1 else 1)*H[k][j] for j in I)
          for k in (2, 3, 1, 0))
singular = (0, 15, 16, 24)
spectrum = tuple(Q(d, 24)**2 for d in singular)
lo, hi = spectrum[1:3]
den = 96
# B = (H/2) diag(d/24) (R/2). Store its integer numerator.
B = tuple(tuple(sum(H[a][k]*singular[k]*R[k][i] for k in I)
                for i in I) for a in I)


def cycles(sigma, tau):
    """Match equal exit labels first, leaving sigma o tau^{-1}."""
    perm = dict(zip(tau, sigma))
    sizes = []
    while perm:
        i = next(iter(perm))
        count = 0
        while i in perm:
            i = perm.pop(i)
            count += 1
        sizes.append(count)
    return tuple(sorted(sizes))


def contraction(n, sigma, tau, paths=None):
    """Enumerate independent input and exit indices on the two sides.

    If paths are supplied, sum independent path names on all 2n factors.
    All factors are real in this fixture.
    """
    total = 0
    names = tuple(product(range(len(paths)), repeat=2*n)) if paths else ()
    for ix in product(I, repeat=n):
        for ax in product(I, repeat=n):
            edges = tuple(zip(ax, ix)) + tuple((ax[tau[k]], ix[sigma[k]])
                                               for k in range(n))
            if paths:
                for word in names:
                    total += prod(paths[p][a][i] for p, (a, i) in zip(word, edges))
            else:
                total += prod(B[a][i] for a, i in edges)
    return Q(total, ((2 if paths else 1)*den)**(2*n))


def check_contractions():
    for a in (H, R):
        need(multiply(a, transpose(a)) == tuple(tuple(4*x for x in row)
                                                 for row in eye), "frame")
    F = tuple(tuple(Q(x, den**2) for x in row)
              for row in multiply(transpose(B), B))
    need(any(F[i][j] for i in I for j in I if i != j), "diagonal Gram fixture")
    need(multiply(R, F) == tuple(tuple(s*x for x in row)
                                 for s, row in zip(spectrum, R)), "eigenbasis")
    powers, power = {}, eye
    for k in (1, 2, 3):
        power = multiply(power, F)
        powers[k] = trace(power)
        need(powers[k] == sum(x**k for x in spectrum), "trace power")

    # Paths (B +/- I/2)/2 are contractions. Their coherent sum is B.
    paths = tuple(tuple(tuple(B[a][i] + sign*(den//2)*eye[a][i] for i in I)
                        for a in I) for sign in (-1, 1))
    incoherent = Q(sum(x*x for mat in paths for row in mat for x in row),
                   (2*den)**2)
    need(incoherent != powers[1], "erasing interference was invisible")
    counts = Counter()
    for n in range(4):
        for sigma, tau in product(permutations(range(n)), repeat=2):
            pattern = cycles(sigma, tau)
            actual = contraction(n, sigma, tau)
            need(actual == prod(powers[k] for k in pattern),
                 ("index contraction", n, sigma, tau))
            if 0 < n <= 2:
                need(contraction(n, sigma, tau, paths) == actual,
                     ("coherent paths", n, sigma, tau))
            counts[n, pattern] += 1
    need(counts == {(0, ()): 1, (1, (1,)): 1, (2, (1, 1)): 2,
                    (2, (2,)): 2, (3, (1, 1, 1)): 6, (3, (1, 2)): 18,
                    (3, (3,)): 12}, "incomplete permutation coverage")
    need(powers[1]**2 != powers[2], "two different wirings confused")
    print("42 contractions including the empty pattern; five expanded path sums")
    print("Tr F =", powers[1], "versus incoherent path sum", incoherent)


M, rank, degree = 4, 2, 3
z = Q(1, 2**20)
mid = (lo + hi)/2
step = (hi - lo)/2


def orbit(word):
    """Rename addresses by first appearance, retaining order and all other tags."""
    names = {}
    return tuple((names.setdefault(i, len(names)), tag, copy)
                 for i, tag, copy in word)


def polynomials(words, signs):
    """One independent coefficient per orbit, retaining formal x^a y^b."""
    table = Counter()
    for word, key in words:
        a = sum(tag and signs[i] == 1 for i, tag, _ in word)
        b = sum(tag and signs[i] == -1 for i, tag, _ in word)
        table[key, a, b] += 1
    return table


def evaluate(table, x, y):
    return sum(count*x**a*y**b for (_, a, b), count in table.items())


def partition(t):
    return sum(t**k for k in range(degree + 1))


def same(q):
    return partition(z*rank*M*(1 + q))


def check_walsh():
    # Every address contributes r copies of q_i and r of 1 at fixed ranks.
    # Nonempty zero modes cannot contribute to the unmarked products.
    modes = tuple(product(range(M), (0, 1), range(rank)))
    lengths = [tuple((w, orbit(w)) for w in product(modes, repeat=k))
               for k in range(degree + 1)]
    orbits = sum(len({key for _, key in words}) for words in lengths)
    contrasts = []
    hostile = []
    for signs in H:
        plus = tuple(hi if s > 0 else lo for s in signs)
        minus = tuple(lo if s > 0 else hi for s in signs)
        zp = zm = 0
        for k, words in enumerate(lengths):
            table = polynomials(words, signs)
            swapped = Counter({(key, b, a): v for (key, a, b), v in table.items()})
            if sum(signs) == 0:
                need(table == swapped, ("broken orbit cancellation", k, signs))
            wp = evaluate(table, hi, lo)
            wm = evaluate(table, lo, hi)
            need(wp == (rank*(M + sum(plus)))**k, ("ordered +", k))
            need(wm == (rank*(M + sum(minus)))**k, ("ordered -", k))
            zp += z**k*wp
            zm += z**k*wm
        need(zp > 0 and zm > 0, "log domain")
        if sum(signs):
            need((zp, zm) == (same(hi), same(lo)) and zp > zm, "diagonal response")
        else:
            need(zp == zm, "balanced row")
        contrasts.append((zp-zm)/(2*step))
        # One address carries an extra ordered term, breaking exchangeability.
        hostile.append((zp-zm + z*(plus[0]-minus[0]))/(2*step))
    recovered = [sum(H[j][i]*contrasts[j] for j in I)/M for i in I]
    want = (same(hi) - same(lo))/(2*step*M)
    need(want > 0 and recovered == [want]*M, "Walsh inverse")
    shifted = [sum(H[j][i]*hostile[j] for j in I)/M for i in I]
    need(shifted == [want+z, want, want, want], "asymmetric address")
    need(all(hostile[j] != 0 for j in (1, 2, 3)), "asymmetry not detected")
    print(orbits, "ordered address orbits; exact cancellation on three balanced rows")
    print("positive common secant; asymmetric perturbation survives at address zero")


def check_cancellation():
    t = z*rank*M*(1 + mid)
    slope = z*rank*M*sum(k*t**(k-1) for k in range(1, degree+1))
    need(slope/partition(t) > 0, "zero ordinary log slope")
    need(slope/partition(t) != rank*M*z/(1-z*mid), "different response scales")
    # Equal first moment within the original KX7 band, unequal determinants.
    need(partition(z*rank*(M+2*(lo+hi))) == same(mid), "balanced first moment")
    need((1-z*lo)*(1-z*hi) < (1-z*mid)**2, "second-order splitting invisible")
    # A positive symmetric score can be stationary even when it orders the diagonal.
    # This signed polynomial is a control outside the nonnegative coefficient cone.
    def flat(q):
        return 1 + (z*rank*M*(q-mid))**3

    def secant(h):
        return (flat(mid+h)-flat(mid-h))/(2*h)

    need(0 < flat(lo) < flat(hi) and secant(step) == 4*secant(step/2),
         "strict ordering with vanishing first derivative")
    # A matched complementary bank has both q and 1-q, plus two terminal ones.
    # The complementary probability is outside the q<1/2 working interval.
    # This checks cancellation separately from invariance under address changes.
    def paired(q):
        return partition(z*rank*M*((1+q) + (1+(1-q))))

    def denominator(q):
        return ((1-z*q)*(1-z*(1-q))*(1-z)**2)**(rank*M)

    need(paired(hi) == paired(lo) == paired(mid), "matched trace cancellation")
    need(denominator(hi) > denominator(lo), "paired determinant secant vanished")
    response = rank*M*(z/(1-z*mid) - z/(1-z*(1-mid)))
    need(response < 0, "paired determinant derivative vanished")
    need(2*mid != 1 and lo < mid < hi < Q(1, 2), "unintended stationary point")
    print("matched q,1-q: ordered sum constant; paired log-det derivative", response)


def check_rotation():
    """A joint change of coordinates on P, Q and U preserves the whole cut."""
    active = tuple(tuple(int(i == j and i < 2) for j in I) for i in I)
    archive = tuple(tuple(int(i == j and i >= 2) for j in I) for i in I)
    u = tuple(tuple(Q(x, 29) for x in row) for row in
              ((21, 0, -20, 0), (0, 0, 0, -29),
               (20, 0, 21, 0), (0, 29, 0, 0)))
    v = tuple(tuple(Q(x, 5) for x in row) for row in
              ((3, 0, 0, -4), (0, 5, 0, 0),
               (0, 0, 5, 0), (4, 0, 0, 3)))
    for a in (u, v):
        need(multiply(transpose(a), a) == eye, "orthogonal rotation")

    def rotate(a):
        return multiply(multiply(v, a), transpose(v))

    def gram(p, q, unit):
        b = multiply(q, multiply(unit, p))
        return multiply(transpose(b), b)

    f = gram(active, archive, u)
    eigen = Q(400, 841)
    need(trace(f) == 1 + eigen and trace(multiply(f, f)) == 1 + eigen**2,
         "KX7 on the two-dimensional cut")
    moved = gram(rotate(active), rotate(archive), rotate(u))
    need(moved == rotate(f) and trace(moved) == trace(f), "joint rotation")
    need(trace(gram(active, archive, rotate(u))) != trace(f),
         "rotating the operator alone changed nothing")
    print("joint rotation of P, Q, U preserves F up to conjugation; moving U alone fails")


def balanced_design(size):
    """One full comparison and overlapping Walsh groups on real addresses."""
    m = 1 << (size.bit_length() - 1)
    h = m//2
    groups = []
    rows = [(1,)*size]
    if size == 1:
        return groups, rows
    anchors = tuple(range(h))
    for start in range(h, size, h):
        wing = tuple(range(start, min(start+h, size)))
        # The first wing is complete. Reuse its first entries only when needed.
        wing += tuple(range(h, h + (h-len(wing))))
        group = anchors + wing
        need(len(group) == len(set(group)) == m and max(group) < size,
             ("invalid address", size, group))
        groups.append(group)
        for k in range(1, m):
            row = [0]*size
            for j, i in enumerate(group):
                row[i] = character(k, j)
            need(row.count(1) == row.count(-1) == h, ("imbalance", size, group))
            rows.append(tuple(row))
    need(1 <= len(groups) <= 3 and set().union(*groups) == set(range(size)),
         ("wing coverage", size))
    need(len(rows) == 1 + len(groups)*(m-1), ("comparison count", size))
    return groups, rows


def balanced_inverse(size, groups, readings):
    """Use only signed readings, retaining the first estimate at every overlap."""
    if size == 1:
        return [readings[0]]
    selected = {}
    cursor = 1
    for group in groups:
        m = len(group)
        h = m//2
        samples = readings[cursor:cursor+m-1]
        cursor += m-1
        # The missing constant Walsh coefficient sets the group mean to zero.
        local = [Q(sum(character(k, j)*a for k, a in enumerate(samples, 1)), m)
                 for j in range(m)]
        anchor = sum(local[:h])/h
        for i, x in zip(group, local):
            selected.setdefault(i, x-anchor)
    need(cursor == len(readings) and len(selected) == size, ("reading layout", size))
    offset = Q(readings[0]-sum(selected.values()), size)
    return [selected[i]+offset for i in range(size)]


def check_balanced_sizes():
    comparisons = 0
    for size in range(1, 36):
        groups, rows = balanced_design(size)
        comparisons += len(rows)
        # All coordinate vectors test the entire left inverse. Also use unequal
        # signed rational values in one simultaneous measurement.
        data = [[int(i == j) for i in range(size)] for j in range(size)]
        data.append([Q((-1)**i*(3*i+5), i+2) for i in range(size)])
        for j, values in enumerate(data):
            readings = [sum(s*x for s, x in zip(row, values)) for row in rows]
            need(balanced_inverse(size, groups, readings) == values,
                 ("independent reconstruction", size, j))
        changes = []
        for k, row in enumerate(rows):
            plus = [mid + s*step for s in row]
            minus = [mid - s*step for s in row]
            # Equal multisets imply equal values for every symmetric price.
            need((sorted(plus) == sorted(minus)) == (k != 0),
                 ("symmetric orbit", size, k))
            zp = partition(z*rank*(size+sum(plus)))
            zm = partition(z*rank*(size+sum(minus)))
            need(zp > zm if k == 0 else zp == zm, ("ordered sum", size, k))
            changes.append((zp-zm)/(2*step))
        need(balanced_inverse(size, groups, changes) == [changes[0]/size]*size,
             ("symmetric recovery", size))
    print("M=1..35:", comparisons, "comparisons; left inverse and symmetric orbits")


if __name__ == "__main__":
    check_contractions()
    check_walsh()
    check_cancellation()
    check_rotation()
    check_balanced_sizes()
