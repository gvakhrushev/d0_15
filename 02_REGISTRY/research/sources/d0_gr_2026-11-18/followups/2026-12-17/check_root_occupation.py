"""Count actual 10 transitions before the first root return. One passive Spin copy."""
from check_history_deadline import (
    I, O, W, H, X, P, check, monodromy, combine, scale, add, mul, basis,
)
from check_forward_price import schedule, price, live, cut


def trace(x):
    return add(O, *(u.get(i, O) for i, u in enumerate(x)))


def diff(x, y):
    return combine((I, x), (scale(-1, I), y))


def channel(x, op):
    # x -> op x op^*, columns for a real linear operator.
    m = [op(basis(i)) for i in range(len(x))]
    n = [op(u) for u in x]
    return [combine(*((v.get(i, O), w) for v, w in zip(m, n))) for i in range(len(x))]


def law(pairs, cuts, expected, turns, dark=False):
    _, wrap, _ = monodromy(pairs)
    if dark:
        wrap = lambda v: v
    size, length = 2*pairs, len(cuts)
    eye = [basis(i) for i in range(size)]
    rho = channel(eye, cuts[0])
    check(trace(rho) == I and rho[0] == W, "one root per spin")
    visits = [[{} for _ in eye] for _ in cuts]
    time, count, direct = O, O, O
    for k in range(length * turns):
        t, u = k % length, (k+1) % length

        def step(v):
            return wrap(v) if u == 0 else v

        def miss(v):
            w = step(cuts[t](v))
            return diff(w, cuts[u](w))

        if k < length:
            direct = add(direct, trace(channel(eye, miss)))
        count = add(count, trace(channel(rho, miss)))
        time = add(time, trace(rho))
        visits[t] = [combine((I, v), (I, w)) for v, w in zip(visits[t], rho)]
        y = channel(rho, step)
        # Dephase at next position, and remove only the return to H.
        fail = channel(y, lambda v: diff(v, cuts[u](v)))
        if u:
            ok = channel(y, cuts[u])
            rho = [combine((I, v), (I, w)) for v, w in zip(ok, fail)]
        else:
            rho = fail
    check(direct == expected, "independent full trace")
    rem, rest = O, O
    for t, reached in enumerate(visits):
        tail = [diff(u, v) for u, v in zip(eye, reached)]
        rem = add(rem, trace(tail))

        def missed(v):
            w = cuts[t](v)
            if t+1 == length:
                w = wrap(w)
            return diff(w, cuts[(t+1) % length](w))

        rest = add(rest, trace(channel(tail, missed)))
    check(add(time, rem) == scale(size * length, I), "mean time deficit")
    check(add(count, rest) == expected, "missing 10 charge")
    return count, rem, rest


def main():
    q = mul(P, P)
    core = add(I, q)
    for hidden in (False, True):
        cuts = [cut(H), cut(H + ([X] if hidden else [])), cut([live]), cut([])]
        predicted = add(core, I if hidden else O)
        count, rem, rest = law(2, cuts, predicted, 1)
        check(count == I, "only one closing 10 in the first revolution")
        check(rest == add(predicted, scale(-1, I)), "additional unobserved crossings")
        count, rem, rest = law(2, cuts, predicted, 8)
        check(rest != O and rem != O, "do not discard survival tail")
    a, b = schedule(False), schedule(True)
    va, vb = price(a)[1], price(b)[1]
    check(va == vb and price(a)[2] != price(b)[2], "same trace, different prices")
    check(law(8, a, va, 6) == law(8, b, vb, 6), "identical measured counts")
    # Identity monodromy. An independent direction closes out of reach.
    cuts = [cut(H), cut(H+[X]), cut([])]
    for n in (1, 9):
        check(law(2, cuts, scale(2, I), n, dark=True) ==
              (I, scale(9, I), I), "permanent deficit outside the root orbit")
    print("Compulsory root counts, delayed crossings and finite remainder verified.")


if __name__ == "__main__":
    main()
