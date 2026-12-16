"""KR5 positive leaves, KR6 terminal credit and KT6 stopping, d_initial = 0."""
from collections import Counter
from functools import lru_cache
from itertools import product
from check_whole_word_cost import Z, p, P, one, zero, need


@lru_cache(None)
def phi(n):
    # phi^(-1)=p. Compare prices by their exact positive exponentials.
    return one if n == 0 else (one+p)*phi(n-1) if n > 0 else p*phi(n+1)


@lru_cache(None)
def fib(n):
    return n if n < 2 else fib(n-1)+fib(n-2)


def boundary(j):
    # Count length-6j words from the free root. Both next letters are possible
    # at every command, independently of the chosen signed leaf.
    a, b = 1, 0
    for _ in range(j):
        a, b = 13*a+8*b, 8*a+5*b
    need((a, b) == (fib(6*j+1), fib(6*j)) and a > b > 0, "KR1 counts")
    need(Z(a)*phi(-6*j)+Z(b)*phi(-6*j-1) == one, "boundary law")
    return a, b


def leaves():
    # Direct choices are 10·0,10·10 at d=0, just 10 at d=1.
    # Cross choices are 0·0,0·10. A monomial has 0,10.
    for d in (0, 1):
        direct = (2,) if d else (3, 4)
        cross = (2, 3)
        need(min(direct) == 3-d and min(cross) == 2, "positive minima")
        need(sum((P[k] for k in direct+cross), zero) == one, "complete column")
        need(P[direct[0]]-(zero if d else P[4]) == P[5-3*d] and
             P[2]-P[3] == P[4] and p-P[2] == P[3], "KR5 signed powers")


def lengths(n, mono, head):
    # Enumerate positive leaves, retaining length multiplicities. A 1 in mask
    # means a direct choice, so mask=0 follows the all-cross path.
    out = {}
    for mask in range(1 << n):
        b, d = head(mask), 0
        count = Counter({0: 1})
        for i in range(n+mono+1-b):
            direct = i < n and bool(mask & (1 << i))
            costs = (1, 2) if i >= n else ((2,) if d else (3, 4)) if direct else (2, 3)
            nxt = Counter()
            for old, mult in count.items():
                for k in costs:
                    nxt[old+k] += mult
            count = nxt
            d ^= direct
        r = bin(mask).count("1")
        need(min(count) == 2*n+mono+(1-b)+(r+1)//2 and d == r % 2, "path formula")
        for alpha in (0, 1):
            key = (b, d, alpha)
            out[key] = min(out.get(key, min(count)), min(count))
    return out


def minima(table, j):
    # m_t(alpha)=F_(6t+1-alpha) p^(6t+alpha), so
    # phi^(L-I_t)=F_(6t+1-alpha) phi^(L-3d-6t). No clock step after stop.
    result = []
    for b in (0, 1):
        t = j+1-b
        words = boundary(t)
        rows = [(Z(words[a])*phi(table[b, d, a]-3*d-6*t), d, a)
                for d, a in product(range(2), repeat=2)]
        value, d, a = min(rows)
        need(a == 1 and sum(v == value for v, _, _ in rows) == 1, "unique tag and alpha")
        result.append((value, d))
    return result


def gap(n, mono, head, extra):
    rows = lengths(n, mono, head)
    j = n+mono
    (v0, d0), (v1, d1) = minima(rows, j)
    need(d0 == d1 == 1, "odd winning paths")
    # extra=0 if both heads have a one-direct path.
    need(v0*Z(fib(6*j))*phi(5-extra) == v1*Z(fib(6*j+6)), "terminal gap")
    need(phi(6)*Z(fib(6*j)) < Z(fib(6*j+6)), "strict Fibonacci correction")
    return v0, v1, [[rows[b, d, 0] for d in (0, 1)] for b in (0, 1)]


def helper():
    # Last fresh head: a direct birth writes 0; cross writes 1. U_d is the
    # least prefix price among incoming types. Compare L-3d after the birth.
    for delta in range(-6, 7):
        u = (10, 10+delta)
        b0 = min(u[d]+3-d-3*(1-d) for d in (0, 1))+1
        b1 = min(u[d]+2-3*d for d in (0, 1))
        need(b0-b1 == 1+min(0, delta+2)-min(2, delta-1), "prefix gap")
    # With no helper, d=0 is the sole input: b0 has L=4,d=1; b1 has L=2,d=0.
    v0, v1 = Z(fib(12))*phi(4-3-12), Z(fib(6))*phi(2-6)
    need(v0 < v1, "no helper reverses the base gap")
    # With one helper h, the winning final h for each b must obey h xor b=1.
    winners = {b: {h for h in (0, 1) if (b ^ h) == 1} for b in (0, 1)}
    need(winners[0] == {1} and winners[1] == {0}, "different winning backgrounds")


def check():
    helper()
    leaves()
    # Head is the low bit. Birth of the head and one live companion.
    v, w, rows = gap(2, 0, lambda x: 1 ^ (x & 1), 0)
    need(rows == [[6, 6], [4, 5]], "birth, both alpha")
    need(v*v*p > w*w*P[2], "full S: head one wins for (p,p²)")
    # A further forward rotation on the head: (p^6,4p^3) after interference.
    v, w, rows = gap(3, 0, lambda x: (x & 1) ^ (x >> 2), 0)
    need(rows == [[7, 8], [7, 7]], "rotation, both alpha")
    need(v*v*P[6] < w*w*Z(4)*P[3], "full S: head zero wins outside LC3")
    # Every nonempty proper influence mask, both all-cross heads.
    for n in range(2, 7):
        for mask in range(1, (1 << n)-1):
            for b0 in (0, 1):
                head = lambda x: b0 ^ (bin(mask & x).count("1") % 2)
                _, _, rows = gap(n, 1, head, 0)
                for b in (0, 1):
                    c = 2*n+1+(1-b)
                    need(rows[b] == [c+int(b != b0), c+1], "affine winner")
    # Outside the CX class: a parity-preserving nonlinear address permutation
    # before protecting the head. All four single-direct paths now give b=1.
    def changed(mask):
        x = 15 ^ mask
        return {14: 1, 1: 14}.get(x, x) & 1
    _, _, rows = gap(4, 1, changed, 1)
    need(rows == [[11, 12], [9, 10]], "both tags alone do not suffice")
    print("Both alpha. Birth lengths [[6,6],[4,5]], G lengths [[7,8],[7,7]].")
    print("Affine witnesses checked. Nonlinear swap adds one to the gap.")


if __name__ == "__main__":
    check()
