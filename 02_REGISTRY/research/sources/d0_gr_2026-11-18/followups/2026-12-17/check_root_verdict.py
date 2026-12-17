"""Stopped records, root verdict, and the rank created by a fresh name."""
from fractions import Fraction as R
from check_history_deadline import (
    I, O, H, W, V, X, P, S, basis, check, inner, combine, add, mul, scale,
)
from check_forward_price import cut, live
from check_root_occupation import channel, diff, law, trace

eye = [basis(i) for i in range(4)]


def mat(*cols):
    return channel(eye, cut(cols))


def minus(x, y):
    return [diff(a, b) for a, b in zip(x, y)]


def scaled(t, x):
    return [combine((t, v)) for v in x]


def difference(parent, current, output):
    # Instantaneous P, at its INPUT. Subtract only the first-turn contribution.
    other_active = minus(mat(*current), parent)
    return channel(other_active, cut(output))


def sharp(d):
    # For these matrices use the exact column representation for D^2.
    return d == [combine(*((a, d[i]) for i, a in v.items())) for v in d]


def single():
    q = mul(P, P)
    reached = mat(W)
    first = [W, X]
    active = [live, X]
    accepted = channel(reached, cut(active))
    check(accepted == scaled(P, mat(live)), "survival after the first answer")
    d = difference(reached, first, active)
    check(d == mat(X) and sharp(d), "the archived arrivals keep the mismatch sharp")
    d_copy = difference(reached, [W, V], active)
    check(d_copy == scaled(q, mat(live)) and not sharp(d_copy), "copied ready signal")
    wait = difference(accepted, active, active)
    check(minus(wait, mat(X)) == scaled(q, mat(live)) and not sharp(wait),
          "unavoidable opposite verdict on the same live ray")
    close = difference(accepted, active, [X])
    check(close == mat(X) and sharp(close), "deadline closes only the live ray")
    check(sharp(difference([{}]*4, [X], [])), "after closure")
    for wait_slot in (False, True):
        ops = [cut(H), cut(first), cut(active)] + [cut(active)]*wait_slot + [cut([X]), cut([])]
        # First hit q, live closure one, hidden loss one.
        count, tail, rest = law(2, ops, add(q, scale(2, I)), 6)
        check(add(count, rest) == add(q, scale(2, I)) and tail != O, "real clock")
    # A single nonzero error-free outcome misses the blind ray during waiting.
    check(trace(channel(wait, cut([X]))) == I, "average unambiguous success is insufficient")


def names():
    u, v = W, X
    new = combine((S, u), (P, v))
    other = combine((scale(-1, P), u), (S, v))
    out = [live, combine((P, X), (S, basis(3)))]
    target = difference(mat(new), [u, v], out)
    check(target == channel(mat(other), cut(out)), "orthogonal current on the other turn")
    check(not sharp(target), "coherent name growth obstructs the verdict")
    # Dephase the actual new name before transmitting. The compulsory
    # channels must account for this registration for both classes.
    named = [combine((I, a), (I, b)) for a, b in
             zip(channel(mat(new), cut([u])), channel(mat(new), cut([v])))]
    d = difference(named, [u, v], out)
    check(not sharp(d) and d != target, "sharp name also obstructs, by a different matrix")
    mean = add(mul(P, mul(P, P)), mul(mul(P, P), P))
    check(trace(channel(mat(new), cut(out))) == add(I, scale(-1, mean)), "root mean")
    # Actual old addresses have one incoming column each (different physical root).
    check(sharp(difference(mat(u, v), [u, v], out)), "pre-existing labels")
    pi = [R(1, 5), R(1, 3), R(7, 15)]
    for qs in ([R(2, 5)]*3, [R(1, 7), R(1, 5), R(4, 5)]):
        avg = sum(t*q for t, q in zip(pi, qs))
        var = sum(t*(q-avg)**2 for t, q in zip(pi, qs))
        check(var == sum(t*q*q for t, q in zip(pi, qs))-avg**2, "variance")
        check((var == 0) == (len(set(qs)) == 1), "equal probabilities on support")
    print("Immediate vs waiting, hidden copy, coherent vs registered fresh names checked.")


if __name__ == "__main__":
    single()
    names()
