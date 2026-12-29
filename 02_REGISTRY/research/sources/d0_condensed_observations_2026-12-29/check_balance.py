#!/usr/bin/env python3
"""Finite controls for LOCAL_BALANCE_RU.md. Rational arithmetic in Q[p]."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

from check_precision_cost import G, ONE, P, ZERO, absolute, length, require, scale, square, total, words


def power(x, n):
    if n == 0:
        return ONE
    y = power(x, n // 2)
    return square(y) * (x if n % 2 else ONE)


@lru_cache(maxsize=None)
def nodes(R):
    return tuple(sorted(u for j in range(R) for u in words(j) if length(u) == j))


def gold(w):
    return scale(length(w))


@lru_cache(maxsize=None)
def mixture(w):
    # Fixed hidden source per draw, not resampled per letter.
    a = w.count("A")
    b = len(w) - a
    return G(F(5, 9) * F(1, 2)**len(w) + F(4, 9) * F(3, 4)**a * F(1, 4)**b)


def biased(w):
    if not w:
        return ONE
    return (gold(w[0]) + G(F(1 if w[0] == "A" else -1, 100))) * gold(w[1:])


def gap(mu, u):
    return mu(u+"B") - mu(u+"AA")


def b(mu, u):
    return mu(u+"A") - P * mu(u)


def z(u, w):
    return int(w.startswith(u+"B")) - int(w.startswith(u+"AA"))


def paired(R=6):
    leaves = words(R+1)
    U = nodes(R)
    mat = {(x, y): sum(z(u, x) * z(u, y) for u in U)
           for x, y in product(leaves, repeat=2)}
    require(min(mat.values()) == -1 and max(mat.values()) == R, "raw score range")
    for mu in (gold, mixture, biased):
        require(total(mu(w) for w in leaves) == ONE, "cut normalization")
        for u in U:
            require(mu(u) == mu(u+"A")+mu(u+"B"), "projection")
            mean = total(G(z(u, w))*mu(w) for w in leaves)
            require(mean == gap(mu, u), "read from W")
            require(b(mu, u) == -P*(b(mu, u+"A")+mean), "recurrence")
        d = total(mu(x)*mu(y)*G(val) for (x, y), val in mat.items())
        require(d == total(square(gap(mu, u)) for u in U), "independent pair")
        require((d == ZERO) == (mu is gold), "detection")
    require(mixture("A") == G(F(11, 18)) and gap(mixture, "") == ZERO, "mixture")
    require(gap(mixture, "A") == -G(F(5, 144)) == -gap(mixture, "B"), "cancellation")
    for k in range(R):
        require(total(gap(mixture, "".join(w)) for w in product("AB", repeat=k)) == ZERO,
                "averaging away a prefix hides the failure")
    # Nonproduct law on two records. Marginals agree, first letter fair.
    half = G(F(1, 2))
    def joint(x, y):
        mass = scale(3) if x[0] == y[0] else half - scale(3)
        return mass * gold(x[1:]) * gold(y[1:])
    for x in leaves:
        require(total(joint(x, y) for y in leaves) == half*gold(x[1:]), "joint marginal")
    require(half - P*half > ZERO, "true marginal imbalance")
    for u in U:
        require(total(joint(x, y)*G(z(u, x)*z(u, y)) for x, y in mat) == ZERO,
                "shared inputs can spoof an independent score")
        require(gap(gold, u)*gap(biased, u) == ZERO, "different preparations")
    return len(mat)


def exchange():
    # Positive one-tick marker; all packets of <=11 slots tested by endpoint ratios.
    rho_num = biased("A")*gold("B")
    rho_den = biased("B")*gold("A")
    for m in range(1, 13):
        require((P * power(rho_num, m) < power(rho_den, m)) == (m <= 11),
                ("ratio threshold", m))
    expensive, cheap = ["AA"]*11+["AB"], ["B"]*12
    def weight(xs):
        p = ONE
        for x in xs:
            require(x in words(2), "packet slot")
            p = p*biased(x)
        return p
    require(sum(map(length, expensive)) - sum(map(length, cheap)) == 1, "one tick")
    require(weight(expensive) > weight(cheap), "exchange activated")
    # Same demonstration using ordered counts rather than an extremal bound.
    for m in range(1, 13):
        by_cost = {}
        for k in range(m+1):
            for j in range(m+1-k):
                w = power(biased("AA"), k)*power(biased("AB"), j)*power(biased("B"), m-k-j)
                by_cost.setdefault(2*m+j, []).append(w)
        passive = all(min(by_cost[i]) >= max(by_cost[i+1]) for i in range(2*m, 3*m))
        require(passive == (m <= 11), ("all W2 packets", m))


def cold_counter(d, w):
    m, j = ONE, 0
    for letter in w:
        m = m * (G(F(1, 2)) if j == d-1 else gold(letter))
        if letter == "B":
            j = min(d-1, j+1)
    return m


def horizon(max_rank=7):
    for d in range(1, max_rank+1):
        h = 2*(d-1)
        witnesses = [u for u in nodes(h+1) if gap(lambda w: cold_counter(d, w), u) != ZERO]
        require(witnesses == ["B"*(d-1)], ("sharp rank cutoff", d))
        # A^n-ray equality also detects the no-release atom at infinity.
        for j in range(15):
            require(scale(j)-scale(j+1) == scale(j+2), "wait hazard")
            require((scale(j)+ONE)-(scale(j+1)+ONE) != scale(j+2)+ONE, "never-release mass")


def reconstructed(mass, data, R):
    """Finite unweighted defects, then a golden tail. Signed masses allowed."""
    @lru_cache(maxsize=None)
    def fn(w):
        if not w:
            return mass
        u = w[:-1]
        t = total(scale(n+1)*G((-1)**(n+1))*data.get(u+"A"*n, ZERO)
                  for n in range(R-length(u)))
        if w[-1] == "A":
            return P*fn(u)+t
        return square(P)*fn(u)-t
    return fn


def inverse(R=9):
    # A measure pruned at a cut is not generally balanced at the preceding tick.
    data = {u: G((-2 + (u.count("A")+length(u)) % 5)) for u in nodes(R)}
    fn = reconstructed(G(3), data, R)
    for u in nodes(R+2):
        require(gap(fn, u) == data.get(u, ZERO), "finite signed lift")
        require(fn(u) == fn(u+"A")+fn(u+"B"), "signed compatibility")
    for n in range(10):
        for k in (-2, -1, 0):
            # t = p^(-k); at the transition k=-1 even norm-bounded
            # coordinatewise-null probes have nonvanishing reconstructed b.
            single = reconstructed(ZERO, {"A"*n: scale(k*n)}, n+1)
            expected = G((-1)**(n+1))*scale(1+(1+k)*n)
            require(b(single, "") == expected, "inverse row")
            require((absolute(expected) == P) == (n == 0 or k == -1), "critical case")
    for mu in (mixture, biased, gold):
        partial = {u: gap(mu, u) for u in nodes(R)}
        cut = reconstructed(ONE, partial, R)
        for h in range(1, R+1):
            norm = total(absolute(cut(w)-mu(w)) for w in words(h))
            require(norm <= G(2)*scale(R-h)*(ONE-scale(h)), ("tail", h))
            # Direct TV control, before the final Cauchy-Schwarz step.
            variation = total(absolute(mu(w)-gold(w)) for w in words(h))
            require(variation <= G(2)*total(absolute(b(mu, u)) for u in nodes(h)),
                    ("variation", h))
    return len(data)


def clipped(mass, R, v, t_exp):
    """Finite support in weighted coordinates, weight t=p**t_exp."""
    def clip(x, lo, hi):
        return min(hi, max(lo, x))

    def b_hat(u):
        x = ZERO
        for j in range(R-length(u)-1, -1, -1):
            w = u+"A"*j
            e = scale(-t_exp*length(w))*v.get(w, ZERO)
            x = clip(-P*(e+x), -P, P)
        return x

    @lru_cache(maxsize=None)
    def read(w):
        if not w:
            return mass
        u = w[:-1]
        a = read(u)
        left = clip(P*a+b_hat(u), ZERO, a)
        return left if w[-1] == "A" else a-left
    return read


def sharp(n_max=10):
    for n in range(n_max+1):
        # Finite support lift of a single imbalance followed by golden tails.
        fn = reconstructed(ZERO, {"A"*n: P}, n+1)
        leaves = words(n+1)
        half_tv = total(max(fn(w), ZERO) for w in leaves)
        require(half_tv <= ONE and total(fn(w) for w in leaves) == ZERO, "bounded lift")
        probs = []
        for sign in (ONE, -ONE):
            # Make both marginals honest laws before applying the inverse.
            table = {w: max(sign*fn(w), ZERO)+(ONE-half_tv)*gold(w) for w in leaves}
            for u in reversed(nodes(n+1)):
                table[u] = table[u+"A"]+table[u+"B"]
            def continuous(w):
                if w not in table:
                    return continuous(w[:-1])*gold(w[-1])
                return table[w]
            require(continuous("") == ONE, "normalized probability")
            probs.append({w: continuous(w) for w in nodes(n+3)})
        for d in (1, 2):
            features = []
            for table in probs:
                v = {u: scale(d*length(u))*gap(table.__getitem__, u) for u in nodes(n+1)}
                features.append(v)
                read = clipped(ONE, n+1, v, d)
                for w in leaves:
                    require(read(w) == table[w], ("probability inverse", n, d))
            delta = total(absolute(features[0][u]-features[1][u]) for u in features[0])
            root = absolute(probs[0]["A"]-probs[1]["A"])
            require(delta == scale(1+n*d) and root == scale(n+2), "sharp pairs")
            require((root == P*delta) == (d == 1 or n == 0), "Lipschitz transition")
    # Hostile non-measure input: force both clippings, still a probability.
    coarse = clipped(ONE, 7, {u: G(100*(-1)**len(u)) for u in nodes(7)}, 2)
    for h in range(1, 9):
        vals = [coarse(w) for w in words(h)]
        require(total(vals) == ONE and min(vals) >= ZERO, "clipped domain")


if __name__ == "__main__":
    pairs = paired()
    exchange()
    horizon()
    size = inverse()
    sharp()
    print(f"OK independent score: {pairs} pairs, mixture and shared-input controls")
    print("OK no exchange through 11 slots, saving at 12, sharp rank cuts d=1..7")
    print("OK nonlinear inverse and sharp probability pairs n=0..10 at t=p,p^2")
    print(f"OK signed lift: {size} coordinates, inverse row and variation bounds")
