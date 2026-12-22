"""A pointed K(9,11,13), all signed letters, both readable sides.

Use actual permutations of the sixteen names throughout. No Pauli/Clifford
identities are used to propagate the answers. The walk count includes
intermediate marker visits and all direct 11 <-> 13 traversals.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product, combinations
import math


def need(ok, msg):
    if not ok:
        raise AssertionError(msg)


AXES = range(4)
PAIRS = tuple(combinations(AXES, 2))
LETTERS = tuple(product(AXES, (-1, 1)))
Q = (1, 3, 4, 2)  # roles A,C,D,B = 1,j,k,i
OCTET = tuple(u*s for u in Q for s in (1, -1))
NAMES = tuple(product(range(2), OCTET))
I = tuple(range(16))


def mul(g, h):
    if g < 0:
        return -mul(-g, h)
    if h < 0:
        return -mul(g, -h)
    if g == 1:
        return h
    if h == 1:
        return g
    if g == h:
        return -1
    return (9-g-h)*(1 if (h-g) % 3 == 1 else -1)


def act(i, s, a, g, profile):
    m = ("A", *profile)[i]
    b = a ^ int(m in ("A", "X"))
    signed = s*Q[i]*(-1 if a == 1 and m in ("A", "Z") else 1)
    return b, mul(signed, g)


def matrix(profile):
    return {(i, s): tuple(NAMES.index(act(i, s, a, g, profile)) for a, g in NAMES)
            for i, s in LETTERS}


def comp(u, v):
    return tuple(u[i] for i in v)


def trace(u):
    return sum(i == j for i, j in enumerate(u))


def exchange(U, w, i, j, state=I):
    # Hold the field payload fixed while exchanging the old end labels.
    b = comp(U[j, -1], comp(w, U[i, 1]))
    c = comp(U[i, -1], comp(w, U[j, 1]))
    return sum(int(b[k] == k)-int(c[k] == k) for k in state)


def profile_check():
    center = tuple(NAMES.index((a, -g)) for a, g in NAMES)
    keep = []
    for profile in product("IXZ", repeat=3):
        U = matrix(profile)
        for i in AXES:
            u, v = U[i, 1], U[i, -1]
            need(sorted(u) == list(I) and comp(u, v) == I, "star")
            need(comp(center, u) == comp(u, center) == v, "opposite name")
            need(comp(u, u) == center, "square")
        differs = []
        for i, j in PAIRS:
            f = comp(U[i, 1], U[j, 1])
            g = comp(U[j, 1], U[i, 1])
            need(g in (f, comp(center, f)), "only an actual central difference")
            differs.append(f != g)
            need(exchange(U, f, i, j) == 16*int(f != g), "paid trace on a pair")
        if len(set(differs[:3])) == len(set(differs[3:])) == 1:
            keep.append("".join(profile))
    need(keep == ["III", "XXX", "ZZZ"], "cyclic equality of the two order tests")
    return keep


def graph():
    # Quotient only the two exterior zones. Independent integral loops;
    # the last generator is the direct crossing with no signed visit.
    letters = OCTET+(0,)
    nodes = letters+("B", "C")
    edges = [(q, e) for q in letters for e in "BC"]+[("B", "C")]
    tree = [(q, "B") for q in letters]+[(0, "C")]
    chord = [e for e in edges if e not in tree]
    need(len(nodes) == 11 and len(chord) == len(edges)-len(nodes)+1 == 9, "free rank")
    for q in OCTET+("B",):
        cycle = [0, "B", q, "C", 0] if q != "B" else [0, "B", "C", 0]
        coeff = [0]*len(chord)
        for a, b in zip(cycle, cycle[1:]):
            e = (a, b) if (a, b) in edges else (b, a)
            need(e in edges, "edge")
            if e not in tree:
                coeff[chord.index(e)] += 1 if e == (a, b) else -1
        need(coeff == [int(e == (q, "C")) for e in chord], "primitive generator")
    # Every letter is represented by one visit with opposite external zones.
    for gauge in product("BC", repeat=4):
        for i, s in LETTERS:
            for a, b in product("BC", repeat=2):
                edge_sum = s*((b == gauge[i])-(a == gauge[i]))*(1 if gauge[i] == "C" else -1)
                need(edge_sum == s*((b == "C")-(a == "C")), "signed visit")


def extend(v, i, s):
    # Word count, first moments, then ordered second moments.
    w = list(v)
    w[1+i] += s*v[0]
    for r in AXES:
        w[5+4*r+i] += s*v[1+r]
    return w


def add(v, w):
    for t, x in enumerate(w):
        v[t] += x


def moments(kind, horizon=16):
    U = matrix(kind)
    acc = {I: [1]+[0]*20}
    answers = []
    for n in range(horizon+1):
        need(sum(v[0] for v in acc.values()) == 8**n, "every signed word")
        out = {ij: [0]*21 for ij in PAIRS}
        for w, v in acc.items():
            for i, j in PAIRS:
                m = exchange(U, w, i, j)
                need(m == 8*exchange(U, w, i, j, (0, 8)), "right memory symmetry")
                add(out[i, j], [m*x for x in v])
        answers.append(out)
        for i, j in PAIRS:
            target = [0]*21
            if n == 1 and kind == "III" and i != 0:
                k = 6-i-j
                target[1+k] = 32*(1 if mul(Q[i], Q[j]) == Q[k] else -1)
            if n == 2 and (kind != "III" or i != 0):
                target[5+4*i+j], target[5+4*j+i] = 64, -64
            need(out[i, j] == target, (n, kind, i, j, tuple(out[i, j]), tuple(target)))
        nxt = defaultdict(lambda: [0]*21)
        for w, v in acc.items():
            for (i, s), u in U.items():
                add(nxt[comp(w, u)], extend(v, i, s))
        acc = nxt
    print(kind, "permutations", len(acc), "orders n=0..", horizon,
          "signed moments", [answers[1][1, 2][4]//16, answers[2][0, 1][6]//16,
                             answers[2][1, 2][11]//16])
    return answers

def classification():
    # Right equivariance leaves the image of each blank. Retain the role
    # on both sides, the literal sign on the first. No side rule assumed.
    for i in AXES:
        permitted = set()
        for a, b, s in product(range(2), range(2), (1, -1)):
            f = tuple(NAMES.index(((a, b)[c], mul((1, s)[c]*Q[i], g))) for c, g in NAMES)
            if all(NAMES[f[f[j]]] == (c, -g) for j, (c, g) in enumerate(NAMES)):
                permitted.add(f)
        described = {matrix(k*3)[i, 1] for k in "IXZ"}
        need(permitted == described and len(permitted) == (1 if i == 0 else 3),
             "exhaust all reversible blank maps")


@lru_cache(None)
def routes(horizon):
    """Counts for each fixed sequence of true signed letters.

    B,C are same-zone turns, still carrying a sum over eight inner names.
    The multiplicity contains *only* the choices of the exterior vertices.
    """
    size = dict(O=1, R=1, B=11, C=13)
    zone = dict(O=9, R=9, B=11, C=13)
    current = {("", "O", ""): 1}
    result = Counter()
    for m in range(horizon+1):
        nxt = Counter()
        for (prev, pos, word), number in current.items():
            if pos == "O":
                result[m, word] += number
            for dest in size:
                if zone[pos] == zone[dest]:
                    continue
                symbol = (dest if prev == dest else "+") if pos == "R" else ""
                nxt[pos, dest, word+symbol] += number*size[dest]
        current = nxt
    return result


def raw_walks(horizon):
    # No word quotient. The 33 actual vertices with every directed edge.
    zone = [9]*9+[11]*11+[13]*13
    adj = [[j for j in range(33) if zone[i] != zone[j]] for i in range(33)]
    need(sum(map(len, adj)) == 718, "359 undirected edges")
    state = [1]+[0]*32
    counts = []
    for _ in range(horizon+1):
        counts.append(state[0])
        state = [sum(state[y] for y in nb) for nb in adj]
    return counts


def scaled_weights(horizon, p, c0, gauge="C"):
    # Six complementary bits choose an edge. Another bit tests whether to
    # stop at the current length. Divide out the turn factors at the flat
    # point. Only one of B,C requires a paid out-and-back for a common gauge.
    ans = defaultdict(float)
    for (m, word), count in routes(horizon).items():
        n = word.count("+")
        pairs = word.count(gauge)
        factor = (p**(10*m+2)*count*8**(len(word)-n)
                  *(c0**23)**(n+2*pairs))
        powers = tuple(t.count(gauge) for t in word.split("+"))
        ans[n, powers] += factor
    return dict(ans)


def count_check():
    horizon = 16
    histogram = Counter()
    for (m, word), count in routes(horizon).items():
        histogram[m, word.count("+")] += count*8**len(word)
    total = raw_walks(horizon)
    for m in range(horizon+1):
        need(sum(histogram[m, n] for n in range(m+1)) == total[m], "scene return count")
        need(all(n == 0 or m >= 2*n+2 for t, n in histogram if t == m and histogram[t, n]),
             "shortest history")
    need(histogram[4, 1] == 286*8 and histogram[6, 2] == 3432*64, "first two levels")
    print("K(9,11,13) through 10, 16", sum(total[:11]), sum(total))
    print("at 10 edges by transfers", [histogram[10, n] for n in range(5)])
    p = (math.sqrt(5)-1)/2
    c0 = math.cos(14*math.asin(p))**2
    need(24*p**9 < .316 and 24*p**10 < .196, "growing horizon")
    for gauge in "BC":
        by_length = defaultdict(float)
        for (n, _), weight in scaled_weights(10, p, c0, gauge).items():
            by_length[n] += weight
        need(by_length[2] >= 3432*p**62*c0**46*(1-1.e-13), "genuine lower bound")
        print(gauge, "one through four", [by_length[n] for n in range(1, 5)])


def compare_realizations():
    ux, uz = matrix("XXX"), matrix("ZZZ")
    # Exactly the same trace response for each word, not just the moments.
    # Generate the finite subgroup of joint permutations.
    reached, fresh = set(), {(I, I)}
    while fresh:
        x, z = fresh.pop()
        reached.add((x, z))
        for i, j in PAIRS:
            need(exchange(ux, x, i, j) == exchange(uz, z, i, j), "pointwise equivalence")
        for k in LETTERS:
            v = comp(x, ux[k]), comp(z, uz[k])
            if v not in reached:
                fresh.add(v)
    need(len(reached) == 32, "joint action")
    # Keep the full algebra; a single side would alias complementary pairs.
    w = comp(ux[2, 1], ux[3, 1])
    need(exchange(ux, w, 0, 1) == 0 and abs(exchange(ux, w, 0, 1, (0,))) == 1,
         "contamination if one origin is privileged")
    print("all lengths, joint states", len(reached))


def translated_letters(profile, u):
    V = matrix(profile)
    index = {s*q: (i, s) for i, q in enumerate(Q) for s in (1, -1)}
    return {(i, s): V[index[mul(u, s*Q[i])]] for i, s in LETTERS}


def larger_register():
    # Direct sum over an old signed origin, including its opposite. Each
    # summand has a missing set of three ordered contrasts; the trace sees
    # all six planes. No summand obeys the four anticommutations.
    blocks = [translated_letters("III", u) for u in OCTET]
    for i, j in PAIRS:
        for k in AXES:
            a = sum(exchange(U, U[k, 1], i, j) for U in blocks)
            need(a == 0, "no spurious signed cubic trace")
        for k, l in product(AXES, repeat=2):
            moment = sum(exchange(U, comp(U[k, 1], U[l, 1]), i, j) for U in blocks)
            value = int((i, j) == (k, l))-int((i, j) == (l, k))
            need(moment == 64*value, "half-strength isotropic matrix")
        need(sum(exchange(U, comp(U[i, 1], U[j, 1]), i, j) == 0 for U in blocks) == 4,
             "not a Clifford assignment")
    # Verify the first Bianchi sum for every one of the blank encodings.
    for profile in product("IXZ", repeat=3):
        U = matrix(profile)
        def entry(i, j, k, l):
            return exchange(U, comp(U[k, 1], U[l, 1]), i, j)
        need(entry(0, 1, 2, 3)+entry(0, 2, 3, 1)+entry(0, 3, 1, 2) == 0,
             "cyclic trace")
    print("larger register, mixed and spatial diagonals", "64/128", "64/128")

if __name__ == "__main__":
    graph()
    classification()
    keep = profile_check()
    for profile in keep:
        moments(profile)
    compare_realizations()
    larger_register()
    count_check()
