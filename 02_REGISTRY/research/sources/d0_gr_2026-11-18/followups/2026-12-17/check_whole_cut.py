"""Exact finite controls for stationary cuts of an open, nonmerging KT tree.

All entries use Fraction. One Spin copy is computed in a local real frame.
Tensor every map with I_4 for the Spin test. Thus diagonal-copy gradients
are exactly the gradients below, all cross-copy and imaginary gradients
vanish, and determinant ratios are raised to the fourth power.

In the orthonormal output frame (v, v_perp), v=(sqrt(p),p),
v_perp=(-p,sqrt(p)), p+p^2=1, a true R2 is [I;0]. The frame is used
also at the next input. The square test maps are isometries, without
a claim that their rotation angles are exact native gate words.
"""
from fractions import Fraction as Q
from math import prod


def need(condition, label):
    if not condition:
        raise ArithmeticError(label)


def tr(A):
    return list(zip(*A))


def mul(*args):
    A = args[0]
    for B in args[1:]:
        cols = tr(B)
        A = [[sum(a*b for a, b in zip(row, col)) for col in cols] for row in A]
    return A


def add(A, B, k=1):
    return [[a+k*b for a, b in zip(x, y)] for x, y in zip(A, B)]


def zero(A):
    return not any(any(row) for row in A)


def vec(n, *pairs):
    v = [Q(0)]*n
    for i, a in pairs:
        v[i] = Q(a)
    return v


def axis(n, i):
    return vec(n, (i, 1))


def eye(n):
    return [axis(n, i) for i in range(n)]


def block(A, i, n):
    return [row[i:i+n] for row in A[i:i+n]]


def diagonal(parts):
    n = sum(map(len, parts))
    A = [[Q(0)]*n for _ in range(n)]
    k = 0
    for B in parts:
        for j, row in enumerate(B):
            A[k+j][k:k+len(B)] = row
        k += len(B)
    return A


def det_inverse(A):
    # Positive definite on the selected columns. No row pivots needed.
    n = len(A)
    rows = [list(x)+y for x, y in zip(A, eye(n))]
    det = Q(1)
    for i in range(n):
        pivot = rows[i][i]
        need(pivot > 0, "positive pivot")
        det *= pivot
        rows[i] = [v/pivot for v in rows[i]]
        for j in range(n):
            if j != i:
                rows[j] = [v-rows[j][i]*w for v, w in zip(rows[j], rows[i])]
    inv = [row[n:] for row in rows]
    need(mul(A, inv) == eye(n), "inverse")
    return det, inv


def angle(t):
    return (1-t*t)/(1+t*t), 2*t/(1+t*t)


def birth(n):
    return eye(n)+[[Q(0)]*n for _ in range(n)]


def fork(n, cs, order):
    # Output order is live first half, then live or terminal second half.
    c, s = cs
    h = n//2
    X = [vec(n, (0, c), (h, s))]
    X.extend(axis(n, i) for i in order)
    X.append(vec(n, (0, -s), (h, c)))
    return tr(X)


def cut(n, *extra):
    # Columns of X span P. The first column spans E. Each input is used
    # once. The discarded complement can be tested by projecting with I-P.
    return tr([axis(n, 0)]+[axis(n, i) if isinstance(i, int) else i for i in extra])


def schur(B, X, z, go, ratio):
    # One reached column. Eliminate it exactly before varying D.
    n, d = len(X)-1, len(X[0])-1
    if not d:
        need(ratio == 1, "no extra price")
        return
    a = 1-z
    D = [row[1:] for row in X[1:]]
    Pi = mul(D, tr(D))
    b = [[row[0]] for row in B[1:]]
    H = add(block(B, 1, n), mul(b, tr(b)), -z/(a+z*B[0][0]))
    M = add([[a*x for x in row] for row in eye(d)], mul(tr(D), H, D), z)
    det, inv = det_inverse(M)
    need(det == ratio, "Schur determinant")
    need(mul(add(eye(n), Pi, -1), H, D, inv) == go[1:], "Schur gradient")
    need(zero(go) == (mul(H, Pi) == mul(Pi, H)), "Schur stationarity")
    if mul(B, B) == B:
        # Spectrum of H is contained in {0,1,eta}. The intermediate
        # eigenspace, when present, is exactly the premature split.
        q = 1-B[0][0]
        eta = q*a/(1-z*q)
        need(mul(H, b) == [[eta*x] for x, in b], "intermediate eigenvalue")
        need(zero(mul(H, add(H, eye(n), -1), add(H, eye(n), -eta))), "spectrum")


def check(tree, z):
    # A vertex is (input frame, V, ordered working children). Any remaining
    # output rows go to the archive. Different child labels never mix.
    a, incoming = 1-z, {}
    ratios, ranks, bad_birth, bad_second, residuals, terms = {}, {}, [], [], {}, {}
    for name, (X, V, children) in tree.items():
        n, d = len(X), len(X[0])
        need(mul(tr(X), X) == eye(d) and mul(tr(V), V) == eye(n), (name, "isometry"))
        child = [tree[w][0] for w in children]
        end = len(V)-sum(map(len, child))
        need(end >= 0, "orthogonal outputs")
        stopped = [[Q(0)]*end for _ in range(end)]
        blocks = [mul(Y, tr(Y)) for Y in child]
        live = diagonal(blocks+[stopped])
        if len(V) > n:
            image = mul(V, tr(V))
            if mul(image, live) != mul(live, image):
                bad_birth.append(name)
        # Every reached living output is held, with no new address.
        old = diagonal([mul(cut(len(Y)), tr(cut(len(Y)))) for Y in child]+[stopped])
        need(zero(mul(add(live, old, -1), V, cut(n))), (name, "D U E"))
        B = mul(tr(V), live, V)
        K = mul(tr(X), B, X)
        M = add([[a*x for x in row] for row in eye(d)], K, z)
        det, R = det_inverse(M)
        ratios[name] = det / M[0][0]  # exp(-(J(P)-J(E))) for one copy
        if any(K[0][1:]):
            bad_second.append(name)
        if d > 1:
            Fd = add(eye(d-1), block(K, 1, d-1), -1)
            if mul(Fd, Fd) == Fd:
                ranks[name] = sum(Fd[i][i] for i in range(d-1))
        else:
            ranks[name] = Q(0)
        # Full first variation for a rotation of any D vector towards any
        # discarded vector. The same X also changes its parent's retention.
        # Divide both terms by -2z. Operators are real in this frame.
        out = mul(B, X, R)
        prev = mul(incoming[name], X) if name in incoming else [[Q(0)]*d for _ in range(n)]
        outside = add(eye(n), mul(X, tr(X)), -1)
        def tangent(A):
            return [row[1:] for row in mul(outside, A)]
        go, gi = tangent(out), tangent(prev)
        schur(B, X, z, go, ratios[name])
        terms[name] = (go, gi)
        if not zero(add(go, gi)):
            residuals[name] = add(go, gi)
        S = mul(V, X)
        H = mul(S, R, tr(S))
        k = 0
        for w, Y in zip(children, child):
            need(w not in incoming, "no mergers")
            incoming[w] = block(H, k, len(Y))
            k += len(Y)
    need(set(incoming) == set(tree)-{next(iter(tree))}, "rooted tree")
    return prod(ratios.values()), ranks, bad_birth, bad_second, residuals, terms


def adjacent(t, mode="base"):
    # Active subtree starting at s=2, before report 3, deadline 5.
    # The preceding reached step may be attached with D=0. It adds no
    # derivative. Two live children lead to a live/live and a mixed fork.
    cs = angle(t)
    D = (1, 3, 4) if mode == "jump" else (1, 2, 4)
    c, s = angle(Q(1, 3))
    A = vec(4, (1, c), (2, s)) if mode == "turn" else 1
    Z = 3 if mode == "early" else 2
    if mode == "tilt":
        Z = vec(4, (2, c), (3, s))
    return {
        "root": (cut(1), birth(1), ["r1"]),
        "r1": (cut(2, 1), birth(2), ["r2"]),
        "r2": (cut(4, 1, 3), birth(4), ["split"]),
        "split": (cut(8, *D), fork(8, cs, [1, 2, 3, 5, 6, 7]), ["A", "B"]),
        "A": (cut(4, A), fork(4, cs, [1, 3]), ["A0", "A10"]),
        "B": (cut(4, 1, Z), fork(4, cs, [1, 3]), ["B0"]),
        "A0": (cut(2, 1), eye(2), []),
        "A10": (cut(2), eye(2), []),
        "B0": (cut(2, 1), eye(2), []),
    }


def hostile(t):
    # At the second birth rows are e,a,u,b. The two plane rotations
    # act on (e,u) and (a,b) with sin(theta/2)=s, cos(theta/2)=c.
    c, s = angle(t)
    C, S = c*c-s*s, 2*c*s
    need(Q(2, 5) < S*S < Q(43, 100), "KT probability interval")
    V = [[C, 0, -S, 0], [0, C, 0, -S], [S, 0, C, 0], [0, S, 0, C]]
    d = vec(4, (1, c), (3, -s))
    return {
        "root": (cut(1), birth(1), ["r1"]),
        "r1": (cut(2, 1), birth(2), ["mixed"]),
        "mixed": (cut(4, d), V, ["W"]),
        "W": (cut(2, 1), eye(2), []),
    }, s*s, S


def main():
    for z in (Q(1, 64), Q(1, 2), Q(19, 20)):
        a = 1-z
        for t in (Q(4, 11), Q(7, 19)):
            for mode, expected in (("base", 5), ("jump", 4)):
                ratio, ranks, births, cross, resid, terms = check(adjacent(t, mode), z)
                need(not (births or cross or resid), "compatibility, KU20, stationarity")
                need(all(zero(g) for pair in terms.values() for g in pair), "no cancellation")
                need(len(ranks) == 9 and sum(ranks.values()) == expected, "integer leakage")
                need(ratio**4 == a**(4*expected), "whole tree determinant")
            ratio, _, births, cross, resid, _ = check(adjacent(t, "early"), z)
            need(not births and not resid and cross == ["B"], "missing KU9")
            need(ratio not in {a**i for i in range(17)}, "noninteger early cut")
            _, _, births, cross, resid, _ = check(adjacent(t, "turn"), z)
            need(not births and not cross and "A" in resid, "rotational defect")
            _, _, births, cross, resid, _ = check(adjacent(t, "tilt"), z)
            need(not births and cross == ["B"] and "B" in resid, "tilted mixed cut")
        prices = []
        for t in (Q(4, 23), Q(3, 17)):
            tree, f, sine = hostile(t)
            ratio, ranks, births, cross, resid, terms = check(tree, z)
            need(births == ["r1"] and not cross and not resid, "hostile stationarity")
            need(set(ranks) == {"root", "W"}, "two nonprojective local leaks")
            go, gi = terms["mixed"]
            need(not zero(go) and not zero(gi) and zero(add(go, gi)), "exact cancellation")
            need(ratio == a*(1-z*f)**2, "j(1)+2j(sin^2(theta/2))")
            # d/dtheta of the extra price in a single copy. The cut may
            # move with theta because its complete derivative vanishes.
            need(z*sine/(1-z*f) > 0, "strict extra source")
            prices.append(ratio)
        need(prices[1] < prices[0], "strict finite extra price difference")
    print("Stationary tree: N=5 or 4 per copy at fixed ranks; KU20 and determinants verified.")
    print("Controls: premature separation, free rotation, incompatible R2, exact torque cancellation.")


if __name__ == "__main__":
    main()
