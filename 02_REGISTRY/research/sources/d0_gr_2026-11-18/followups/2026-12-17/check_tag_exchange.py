"""Swap only the matching class of two independently accepted payloads.

All states and decisions are exact over Z[a], p=a^2, p+p^2=1.
The displayed decimal approximations are not used to decide any test.
"""
from fractions import Fraction

from check_tag_journal import (
    apply as state_step, bracket, density_step, higher, merge, neg, total,
)
from check_tag_selection import (
    A, D, H, H2, I, ID, P, Z, add, adjoint, apply, check, combine,
    complement, cut_data, inner, mul, paid_clock, parity, product, scale, trace,
)
from check_tag_weights import power, sq


def readable(x):
    return f"{float(bracket(x)[1]):.10g}"


def accepted_visits(layers, cuts, N):
    """No external input after launch, even after a failed admission."""
    seen = [{} for _ in layers]
    state = yes = {(0, 0): I}
    ops = []
    for i, op in enumerate(layers):
        q = cuts[(i+1) % len(layers)]
        ops.append([density_step(product(c, op)) for c in (q, complement(q))])
    for j in range(N):
        t = j % len(layers)
        seen[t] = merge(seen[t], yes)
        yes, no = (state_step(g, state) for g in ops[t])
        check(total(state) == add(total(yes), total(no)), "no untracked loss")
        if t+1 == len(layers):
            yes = {}
        state = merge(yes, no)
    return seen


def transport(x, frame):
    return state_step(density_step(adjoint(frame)), x)


def mask(x, allowed):
    return {ij: v for ij, v in x.items() if all(allowed(k) for k in ij)}


def impure(x):
    tr2 = add(Z, *(mul(t, x.get((j, i), Z)) for (i, j), t in x.items()))
    return add(sq(total(x)), neg(tr2))


def blocks(x, k):
    """Header 0 shares the first label with both inactive sectors."""
    first = mask(x, lambda i: i >= k or i == 0)
    second = mask(x, lambda i: i >= k)
    return first, second


def error(x, k):
    f, g = blocks(x, k)
    w = add(mul(sq(P), impure(f)), mul(power(P, 4), impure(g)),
            scale(2, mul(H, mul(total(f), total(g)))))
    check(not higher(Z, impure(f)) and not higher(Z, impure(g)), "positive minors")
    return scale(2, mul(H, w))


def flags(x, s):
    return {s*D+i: v for i, v in x.items()}


def marked(i, k):
    s, b = divmod(i, D)
    return b >= k or (b == 0 and s == 0)


def swapped(i, j, k):
    return (j, i) if marked(i, k) and marked(j, k) else (i, j)


def exchange_word(k):
    # This permutation acts on the two whole released records only.
    # The two independent reference copies are not swapped.
    changed = 0
    for i in range(2*D):
        for j in range(2*D):
            y = swapped(i, j, k)
            check(swapped(*y, k) == (i, j), "involution")
            check((parity(i) ^ parity(j)) == (parity(y[0]) ^ parity(y[1])), "integer work")
            changed += int(y != (i, j))
    g = 2*(D-k)+int(k > 0)
    check(changed == g*(g-1), "controlled transpositions with all columns")
    return changed//2


def pair(x, y, k):
    left = {(i, j): mul(u, v) for i, u in x.items() for j, v in y.items()}
    right = {swapped(i, j, k): z for (i, j), z in left.items()}
    # Orthogonal readout for input v and then for v_perp.
    ab = mul(A, P)
    wrong = combine((ab, left), (neg(ab), right))
    reverse = combine((neg(ab), left), (ab, right))
    good = combine((P, left), (sq(P), right))
    e = inner(wrong, wrong)
    check(e == inner(reverse, reverse), "same error for both old messages")
    check(add(e, inner(good, good)) == mul(inner(x, x), inner(y, y)), "complete record")
    return e


def physical(q, k, weighted):
    # No common source variable for the two draws. For the uniform
    # control first use the counting measure and divide by d^2 later.
    w = [power(P, 4+bin(i).count("1")) if weighted else I for i in range(D)]
    if weighted:
        check(add(*w) == I, "four literal independent golden choices")
    rho = {(i, i): prob for i, prob in enumerate(w)}
    x = state_step(density_step(q), rho)
    terms = [(flags(col, s), mul(u, v)) for col, u in zip(q, w)
             if col for s, v in enumerate((P, sq(P)))]
    direct = add(Z, *(mul(mul(a, b), pair(i, j, k))
                      for i, a in terms for j, b in terms))
    check(direct == error(x, k), "both tag paths agree with the trace formula")
    if not weighted:
        check(total(x) == trace(q), "uniform input counts the whole support")
    dist = add(Z, *(q[i].get(i, Z) for i in range(k, D)))
    low = scale(4, mul(mul(H2, sq(w[-1])), dist))
    check(not higher(low, direct), "rank and inclination lower bound")
    return direct


def clock_examples():
    layers, _ = paid_clock()
    N = len(layers)*D
    common = add(scale(8, H2), scale(4, power(P, 5)))
    for extra, late, expected in ((0, False, Z), (4, False, scale(2, common)),
                                  (8, False, scale(2, common)), (0, True, scale(4, H2))):
        frames, _, live, cuts = cut_data(layers, extra, late)
        journal = accepted_visits(layers, cuts, N)
        first = accepted_visits(layers, cuts, len(layers))
        whole = short = uniform = weighted = Z
        for t, (cut, support) in enumerate(zip(cuts, live)):
            k = int(t < len(frames))
            frame = frames[t] if k else ID
            check(trace(support) == scale(k, I), "old columns")
            q = product(adjoint(frame), product(cut, frame))
            whole = add(whole, error(transport(journal[t], frame), k))
            short = add(short, error(transport(first[t], frame), k))
            uniform = add(uniform, physical(q, k, False))
            weighted = add(weighted, physical(q, k, True))
        check(short == Z, "one pass fails even with the exchange")
        check(uniform == expected, "closed form on the uniform source")
        for value in (whole, weighted, uniform):
            check(value == Z if expected == Z else higher(value, Z), "exact selection")
        lo, hi = bracket(uniform)
        print("extra", extra, "late", late, "N", N,
              "uniform", f"{float(hi/(D**2)):.10g}", "gold", readable(weighted),
              "unnormalized visits", readable(whole))
        check((lo >= 0 and hi > 0) if expected != Z else uniform == Z, "strict enclosure")


def controls():
    # Test a noncommuting filter with only one live axis.
    ray = {0: A, 4: P}
    q = [combine((ray.get(i, Z), ray)) for i in range(D)]
    check(trace(q) == I and product(q, q) == q, "tilt")
    e = physical(q, 1, False)
    check(e == scale(4, mul(H2, sq(P))), "the linear bound is attained")
    # One label alone cannot see a tilted pure ray. A common header
    # drawn once for both trials also fails on this ray.
    check(impure({(i, j): mul(a, b) for i, a in ray.items() for j, b in ray.items()}) == Z,
          "unknown pure ray")
    for s in (0, 1):
        x = flags(ray, s)
        check(pair(x, x, 1) == Z, "correlated preparation gives a false zero")
    hidden = [{} for _ in range(D)]
    hidden[0] = {0: I}
    hidden[4] = {4: I}
    bad = physical(hidden, 1, False)
    check(higher(bad, Z), "visible second axis")
    # A lossy public record can reset both inputs to the same payload.
    # Retaining the reset environment in the exchange prevents this.
    erased = {(0, 0): scale(2, I)}
    honest = {(0, 0): I, (1, 1): I}
    check(impure(erased) == Z and impure(honest) == scale(2, I), "reset control")
    # The common tag and both private preparations count once each.
    for rank in range(D+1):
        for old in (1, 2):
            check(old*(D**2-rank**2)+old*rank**2 == old*D**2, "full release and archive")
    print("rotation saturates the bound, common seed and discarded record give false zeros")


if __name__ == "__main__":
    print("controlled transpositions", {k: exchange_word(k) for k in (0, 1, 2, 8, D)})
    clock_examples()
    controls()
