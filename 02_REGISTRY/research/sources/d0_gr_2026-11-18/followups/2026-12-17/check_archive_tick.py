"""Exact coherent test on the original 11 stages, without intermediate P/Q readings.

All amplitudes are in Z[a] with a^4+a^2=1, p=a^2.  The modular rank test
only proves nonvanishing, using a -> 27 (mod 101). Probabilities, masks and
prices are NOT compared modulo a prime.
"""
from math import comb
from check_tag_selection import (
    A, P, H, H2, I, Z, D, ID, ROOT, ZERO, check, paid_clock, cut_data, apply,
    scale, inner, combine, mul, add, proj, trace, linear, complement, product,
    adjoint, hs2, parity,
)


def power(v, n):
    check(n >= 0, "natural exponent")
    out = I
    for _ in range(n):
        out = mul(out, v)
    return out


def minus(x, y):
    return add(x, scale(-1, y))


def sub(x, y):
    return combine((I, x), (scale(-1, I), y))


def rank_mod(columns):
    prime, a = 101, 27
    check((a**4+a*a-1) % prime == 0, "ring map")
    piv = {}
    for col in columns:
        v = [sum(c*a**j for j, c in enumerate(col.get(i, Z))) % prime
             for i in range(D)]
        for i in range(D):
            if not v[i]:
                continue
            if i not in piv:
                piv[i] = [x*pow(v[i], -1, prime) % prime for x in v]
                break
            v = [(x-v[i]*y) % prime for x, y in zip(v, piv[i])]
    return len(piv)


def register(n, phi):
    # The shift alternative has orthogonal time positions and needs no
    # addressed splitter in the body. Padding outside the orbit is idle.
    if not phi:
        return [{(i+1) % (n+1): I} for i in range(n+1)]
    return [{0: P, 1: A}] + [{j+1: I} for j in range(1, n)] + [
        {0: scale(-1, A), 1: P}]


def dual(n, phi):
    # Use p^2 times the first moment to synchronize parity with the vacuum.
    apa = mul(A, P)
    l = [I] + [apa if phi else I]*n
    r = [Z] + [mul(apa, add(I, scale(i-1, mul(P, P)))) if phi else scale(i, I)
               for i in range(1, n+1)]
    return l, r


def probe(n, phi):
    u = register(n, phi)
    ident = [{j: I} for j in range(n+1)]
    check(product(adjoint(u), u) == ident, "pointer unitarity")
    l, r = dual(n, phi)
    col = ROOT
    for j in range(n+1):
        check(col.get(0, Z) == (power(P, j) if phi else I if not j else Z),
              "stored overlap")
        check(add(*(mul(l[i], x) for i, x in col.items())) == I, "dual value")
        check(add(*(mul(r[i], x) for i, x in col.items())) ==
              scale(j, mul(P, P) if phi else I), "dual derivative")
        col = apply(u, col)
    check(col.get(0, Z) != (power(P, n+1) if phi else Z),
          "the finite dilation has a deadline")


def questions(layers, extra, immediate):
    _, _, _, ps = cut_data(layers, extra)
    ns = [ZERO]*len(ps)
    ns[-1] = proj(adjoint(layers[-1])[0])
    if extra:
        ns[0] = proj(ID[4])
    if extra == 8:
        ns[1] = proj(layers[0][8])
    qs, cost, count = [], Z, 0
    for t, (u, pt, nt) in enumerate(zip(layers, ps, ns)):
        qt = complement(pt)
        out = complement(ps[(t+1) % len(ps)])
        b = product(out, product(u, qt))
        g = product(out, product(u, pt))
        cost = add(cost, hs2(g))
        check(product(pt, nt) == ZERO and product(b, nt) == ZERO, "immediate exit")
        check(trace(pt) == scale(rank_mod(pt), I), "paid rank")
        nu = rank_mod(nt)
        check(trace(nt) == scale(nu, I) and
              nu+rank_mod(pt)+rank_mod(b) == D, "complete kernel")
        count += nu
        qs.append(linear((I, qt), (scale(-int(immediate), I), nt)))
    k = {0: 0, 4: 1, 8: 2}[extra]
    check(count == 1+k and cost == add(mul(P, P), scale(1+k, I)), "flux and exits")
    return qs


def propagate(u, qs, n):
    xi, w, w1 = ROOT, ROOT, {}
    h, deriv, cols = [I], [Z], []
    for i in range(n):
        t = i % len(u)
        cols.append(xi)
        xi = apply(u[t], combine((I, xi), (minus(P, I), apply(qs[t], xi))))
        w1 = apply(u[t], combine((I, w1), (I, apply(qs[t], w))))
        w = apply(u[t], w)
        h.append(inner(xi, xi))
        deriv.append(inner(w, w1))
    check(all(rank_mod(cols[t:176:11]) == D for t in range(11)),
          "full reach from the damped root")
    return h, deriv


def with_pointer(u, qs, n, phi):
    # State indexed by the ACTUAL final memory axis, not formal delay.
    v = register(n, phi)
    state = {0: ROOT}
    for j in range(n):
        t = j % len(u)
        out = {}
        for k, x in state.items():
            y = apply(qs[t], x)
            out[k] = combine((I, sub(x, y)), (I, out.get(k, {})))
            for i, c in v[k].items():
                out[i] = combine((c, y), (I, out.get(i, {})))
        state = {k: apply(u[t], y) for k, y in out.items() if y}
    check(add(*(inner(x, x) for x in state.values())) == I, "no lost mass")
    l, r = dual(n, phi)
    y = combine(*((l[k], x) for k, x in state.items()))
    dy = combine(*((r[k], x) for k, x in state.items()))
    check(inner(y, y) == I, "recovered unweighted state")
    return inner(state.get(0, {}), state.get(0, {})), inner(y, dy)


def grouped(t, b):
    group = 2*b*b
    win, lose = Z, Z
    for k in range(t+1):
        size = comb(t, k)
        wt = power(P, t+k)
        win = add(win, scale(size-size % group, wt))
        lose = add(lose, scale(size % group, wt))
    check(add(win, lose) == I, "matched and unmatched words")
    return win


def check_readout(n, phi):
    # Exhaust the label tuple (c,v,u) after grouping t-bit words
    # by Hamming weight. Common labels of the same weight are counted,
    # since each has exactly the same G^* coefficient. u is SWAPPED.
    b = 1 << n.bit_length()
    t = 8*n.bit_length()+16
    g = grouped(t, b)
    g2 = mul(g, g)
    check(2*(t+1)*2*b*b*3**t <= 4**t, "discarded probability bound")
    rows = []
    for request in (0, 1, 2):
        row = []
        for k in range(n+1):
            blocks = []
            for side in (0, 1):
                for v in range(b):
                    if request == 1+side or (side == 1 and v >= k):
                        continue
                    # request 0 = both, 1 = right only, 2 = left only.
                    word = 0
                    if phi:
                        if k:
                            word ^= 7
                        if side and v:
                            word ^= 120
                        check(parity(word) == int(k != 0), "reader parity")
                    amp = power(A, (7 if phi else 0)+bin(word).count("1"))
                    blocks.append(amp)
            row.append(add(Z, *blocks))
        rows.append(row)
    l, r = dual(n, phi)
    factor = power(A, 7 if phi else 0)
    for i in range(n+1):
        check(rows[0][i] == add(rows[1][i], rows[2][i]) and
              rows[1][i] == mul(factor, r[i]) and
              rows[2][i] == scale(b, mul(factor, l[i])), "actual accepted cells")
        for j in range(i+1):
            cross = minus(mul(rows[0][i], rows[0][j]),
                          add(mul(rows[1][i], rows[1][j]), mul(rows[2][i], rows[2][j])))
            # Includes the reverse grouping amplitudes on both sides.
            check(mul(g2, cross) == scale(b, mul(mul(g2, mul(factor, factor)),
                                               add(mul(l[i], r[j]), mul(l[j], r[i])))),
                  "one binary acceptance law")


def example():
    layers, _ = paid_clock()
    p2 = mul(P, P)
    for phi in (False, True):
        probe(176, phi)
        for n in (1, 2, 25, 176):
            check_readout(n, phi)
    for immediate in (False, True):
        hist, op = [], []
        for extra in (0, 4, 8):
            qs = questions(layers, extra, immediate)
            h, d = propagate(layers, qs, 264)
            hist.append(h)
            op.append(d)
            for phi in (False, True):
                h0, cross = with_pointer(layers, qs, 25, phi)
                check(cross == mul(d[25], p2 if phi else I), "unweighted moment")
                if phi:
                    check(h0 == h[25], "physical return to origin")
            # LB253 multiplied by its common denominator. Full Spin factors
            # cancel between normalized root preparation and trace.
            middle = minus(d[176], d[88])
            last = minus(d[264], d[176])
            denom = scale(2, minus(I, H2))
            w1num = minus(scale(2, denom), scale(2, I))
            total = add(d[88], mul(w1num, middle), last)
            rank = sum(rank_mod(q) for q in qs)
            check(total == scale(rank, denom), "three exposures recover archive rank")
        first = 23 if immediate else 24
        gap = power(P, 38 if immediate else 40)
        check(hist[0][:first] == hist[1][:first] == hist[2][:first],
              "no earlier difference")
        check(minus(hist[1][first], hist[0][first]) == gap, "first contrast")
        check(hist[1][:25] == hist[2][:25] and
              minus(hist[1][25], hist[2][25]) == gap, "second contrast")
        expected = add(power(P, 40), power(P, 42)) if immediate else power(P, 42)
        check(minus(hist[2][25], hist[0][25]) == expected, "single duration")
        # Sharp lower / upper frame bounds at the *unweighted* orbit length.
        for j in (1, 2):
            y = minus(op[0][176], op[j][176])
            s = 2+int(immediate)*j
            check(y == scale(4*s, mul(H, add(I, scale(4, H2)))), "two frames")
            check(minus(op[0][25], op[j][25]) == scale(4*(3-j+int(immediate)), H),
                  "one terminal probability")
        print("immediate", immediate, "rank expectations at 176",
              [minus(op[0][176], v[176]) for v in op],
              "h25 gap", expected, "plus", gap)
    print("PASS exact: two coherent counters, full reach, return, late bit, LB253")


if __name__ == "__main__":
    example()
