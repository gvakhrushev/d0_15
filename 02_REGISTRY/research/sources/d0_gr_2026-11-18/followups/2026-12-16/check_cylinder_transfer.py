"""KQ. Positive leaf sums and exact transport in Z[a], also on reverse tests."""
from functools import lru_cache
from itertools import product

from check_complete_path_codes import a, add, f, mul, need, neg, one, p, total, zero
from check_coherent_copy import program, test_record, transport

length = [3 + sum(w) for w in product((0, 1), repeat=3)]
packet = [f.ap(L) for L in length]


@lru_cache(None)
def column(r, L, binary):
    """Every bit in a tuple is a choice of 0 or 10, including refinements."""
    mass = zero
    signed = {}
    for path in product((0, 1), repeat=3 + r):
        k = (2 - path[0]) if binary else 0
        s = (r - L - 3*k) % 6
        price = sum(2 + bit for bit in path) - (3 + r)
        w = f.ap(2*price)
        mass = add(mass, w)
        # The extra sign is needed precisely on a carry across the cycle.
        carry = (L + (0, -3, 0)[k] - r + 5)//6
        need(carry in (0, 1), "at most one sign")
        value = neg(w) if carry and path[int(binary)] else w
        f.scatter(signed, (k, s), value)
    need(mass == one, "all paths")
    out = {}
    for (k, s), weight in signed.items():
        need(weight == f.ap(k + L + s - r), "signed amplitude before framing")
        V = mul(weight, f.ap(r - s))
        need(V == f.ap(L + k), "KQ4")
        out[k] = (s, V)
    need(sorted(out) == ([1, 2] if binary else [0]), "support")
    return out


def local(binary, swapped=-1):
    """The complete block over the 8 x 6 microinputs per logical basis vector."""
    size = 2 if binary else 1
    cols = []
    for x, w, r in product(range(size), range(8), range(6)):
        col = {}
        for k, (s, z) in column(r, length[w], binary).items():
            if swapped == w:
                s = (r - length[w] + k) % 6
            y = x ^ int(k == 2)
            col[6*y + s] = neg(z) if x and k == 2 else z
        cols.append(col)
    return f.plain(cols, 6*size)


def basis(n, consume):
    # Both sides omit the SAME 1/sqrt(6) in the constant counter state.
    return f.plain([{i*(48 if consume else 6)+u: v
                     for u, v in enumerate([c for c in packet for _ in range(6)]
                                           if consume else [one]*6)}
                    for i in range(n)], n*(48 if consume else 6))


def all_inputs():
    need(total(mul(u, u) for u in packet) == one, "R2")
    for binary in (False, True):
        W = local(binary)
        U = f.golden(2, 1)[0] if binary else f.eye(1)
        n = len(U.src)
        E, F = basis(n, True), basis(n, False)
        need(f.join(W, E) == f.join(F, U), "KQ8 forward")
        need(f.join(W.adj(), F) == f.join(E, U.adj()), "KQ8 adjoint")
        need(f.join(W, W.adj()) == f.eye(6*n), "coisometry on full block")
        if binary:
            for w in range(8):
                alt = local(True, w)
                gram = f.join(alt, alt.adj())
                need(f.join(alt, E) == f.join(F, U), "same logical marks")
                need(f.join(alt.adj(), F) == f.join(E, U.adj()), "same reverse")
                need(all(col.get(j) == one for j, col in enumerate(gram.cols)) and
                     gram != f.eye(12), "nonzero traceless Hermitian excess")
        else:
            sharp = f.plain([{6*w: v for w,v in enumerate(packet)}], 48)
            y = f.join(W, sharp)
            need(f.join(y.adj(), y) != f.eye(1), "point counter loses norm")
    for L in range(7):
        need((1 + L + (5-L-3) % 6 - 5 < 0) == (L < 3), "three-letter threshold")


@lru_cache(None)
def induced(k):
    z = [zero]*6
    for w, r in product(range(8), range(6)):
        s, v = column(r, length[w], k != 0)[k]
        z[s] = add(z[s], mul(v, packet[w]))
    need(len(set(z)) == 1, "counter returns")
    return z[0]


def no_register(word):
    issue, d = transport(word, 0)
    need(issue is None, "KH7")
    seen = set()
    for j, U in enumerate(word):
        for x, col in enumerate(U.cols):
            for y, value in col.items():
                k = 0 if len(col) == 1 else 1 if y == x else 2
                t = d[j][x], d[j+1][y], k
                if t in seen:
                    continue
                seen.add(t)
                for tail, w in product(range(6), range(8)):
                    L = length[w]
                    r = (3*t[0]+L+tail) % 6
                    s, v = column(r, L, k != 0)[k]
                    need(s == (3*t[1]+tail) % 6, "no register: exact address")
                    need(v == mul(f.ap(k), packet[w]), "KQ13 on every tail")
    need({t[2] for t in seen} == {0, 1, 2}, "all types")
    raw = []
    for r in (3, 0):
        s, v = column(r, 3, False)[0]
        raw.append(mul(v, f.ap(s-r)))
    need(raw == [one, f.ap(6)], "changed prices on longer raw words")


def execution():
    words = program(4)
    test_record(words)
    no_register(words[1])
    for word in words:
        ops = []
        for U in word:
            cols = []
            for j, col in enumerate(U.cols):
                out = {}
                for i, value in col.items():
                    # Only the address relation and the actual sign are read.
                    k = 0 if len(col) == 1 else 1 if i == j else 2
                    out[i] = neg(induced(k)) if value in (neg(one), neg(p)) else induced(k)
                cols.append(out)
            ops.append(f.plain(cols, len(U.dst)))
        need(ops == word, "word, including unused inputs")
        X = f.serial(ops)
        need(f.join(X.adj(), X) == f.eye(4), "absolute response")
        passive = f.serial(ops[:4])
        C = f.join(passive.adj(), X)
        need(C == f.join(passive.adj(), f.serial(word)), "passive return")
        need(f.join(C.adj(), C) != f.eye(4), "genuine leakage")
        test_record([ops])


if __name__ == "__main__":
    all_inputs()
    execution()
    print("KQ: complete positive trees, two intertwiners, wrong shift, KA word and return")
