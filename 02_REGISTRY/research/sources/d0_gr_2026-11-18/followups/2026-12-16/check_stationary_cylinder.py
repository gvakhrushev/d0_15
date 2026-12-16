"""KR. Six-bit transfer from the root, stationary control and tree selection. Exact arithmetic in Z[a]."""
from functools import lru_cache
from itertools import product

from check_complete_path_codes import a, add, f, ge, mul, need, one, p, total, zero
from check_cylinder_transfer import column


block = 6
bits = (0, 1)
step = ((a, p), (one, zero))
initial = (one, p)  # Stationary amplitudes, omitting the common 1/sqrt(1+p^2).


@lru_cache(None)
def paths(n):
    # Coordinates include the state immediately before the first coded bit.
    if not n:
        return {(i,): one for i in bits}
    return {w+(b,): mul(z, step[w[-1]][b])
            for w, z in paths(n-1).items() for b in bits if not (w[-1] and b)}


def square(x):
    return mul(x, x)


def check_paths():
    law = paths(block)
    need(len(law) == 34, "complete six-transition support")
    for i in bits:
        need(total(square(z) for w, z in law.items() if w[0] == i) == one,
             "forward conditional mass")
        need(total(square(law[w[::-1]]) for w in law if w[-1] == i) == one,
             "backward conditional mass")
    for w, z in law.items():
        alpha, beta = w[0], w[-1]
        L = block+alpha-beta
        rev = law[w[::-1]]
        need(z == f.ap(block+beta-alpha) and rev == f.ap(L), "two path lengths")
        need(mul(initial[alpha], z) == mul(initial[beta], rev), "path balance")
        for d, binary in product(bits, (False, True)):
            r = 3*d+alpha
            for k, (s, v) in column(r, L, binary).items():
                need(s == 3*((d+k) % 2)+beta, "KH7 on the retained boundary")
                need(v == mul(f.ap(k), rev), "framed positive tree")


def packet(n, size, root=initial):
    law = paths(n)
    row = {j: mul(root[w[0]], z) for j, (w, z) in enumerate(law.items())
           if root[w[0]] != zero}
    return f.plain([{x*len(law)+j: v for j, v in row.items()} for x in range(size)],
                   size*len(law))


def extend(n, extra, size):
    """Append a right tail conditional on the last bit, including a pending zero."""
    old = paths(n)
    ix = {w: j for j, w in enumerate(old)}
    whole = paths(n+extra)
    cols = [{} for _ in range(size*len(old))]
    for j, w in enumerate(whole):
        for x in range(size):
            cols[x*len(old)+ix[w[:n+1]]][x*len(whole)+j] = paths(extra)[w[n:]]
    J = f.plain(cols, size*len(whole))
    need(f.join(J.adj(), J) == f.eye(len(cols)), "right extension isometric")
    need(f.join(J, packet(n, size)) == packet(n+extra, size), "same preparation")
    return J


def consume(U, n, d):
    """Take six transitions from the left. Route by actual logical signs and KQ3."""
    ix = {tail: j for j, tail in enumerate(paths(n-block))}
    boundary = [set() for _ in U.dst]
    cols = []
    for x, col in enumerate(U.cols):
        binary = len(col) == 2
        for w in paths(n):
            r = 3*d[x]+w[0]
            choices = column(r, block+w[0]-w[block], binary)
            out = {}
            for y, z in col.items():
                k = 0 if not binary else 1 if y == x else 2
                s, v = choices[k]
                boundary[y].add(s//3)
                need(s % 3 == w[block] and z in (f.ap(k), f.neg(f.ap(k))),
                     "logical support and pending bit")
                out[y*len(ix)+ix[w[block:]]] = v if z == f.ap(k) else f.neg(v)
            cols.append(out)
    need(all(len(ds) == 1 for ds in boundary), "one outgoing KH7 bit per address")
    return f.plain(cols, len(U.dst)*len(ix))


def check_transfer(U, d):
    left, right = len(U.src), len(U.dst)
    W = consume(U, block, d)
    for extra in (0, 1, block):
        Y = consume(U, block+extra, d)
        E, F = packet(block+extra, left), packet(extra, right)
        need(f.join(Y, E) == f.join(F, U), "forward stationary intertwiner")
        need(f.join(Y.adj(), F) == f.join(E, U.adj()), "adjoint stationary intertwiner")
        if left == right:
            need(f.join(Y, Y.adj()) == f.eye(len(Y.dst)), "full coisometry")
        if extra:
            J, H = extend(block, extra, left), extend(0, extra, right)
            need(f.join(Y, J) == f.join(H, W), "same tick after right extension")
            need(f.join(Y.adj(), H) == f.join(J, W.adj()), "same reverse test")


def rooted_control():
    root = one, zero
    W = consume(f.eye(1), block, [0])
    E, F = packet(block, 1, root), packet(0, 1, root)
    image = f.join(W, E)
    need(image != F and f.join(W.adj(), F) != E, "root is not stationary")
    need(f.join(image.adj(), image) != f.eye(1), "root loses absolute mass")

    # Multiply probabilities by D to compare to pi without dividing in Z[a].
    q = square(p)
    D = add(one, q)
    law = root
    for m in range(25):
        err = add(mul(D, law[1]), f.neg(q))
        tv = f.ap(4*(m+1))
        need(err == (tv if m % 2 else f.neg(tv)), "D times signed warmup error")
        delta = [add(mul(D, law[i]), f.neg(square(initial[i]))) for i in bits]
        need(delta[0] == f.neg(delta[1]), "opposite boundary errors")
        # The retained initial bit keeps the two six-bit path fibres disjoint.
        need(total(mul(delta[w[0]], square(z)) for w, z in paths(block).items()
                   if w[0] == m % 2) == tv, "D times joint path TV")
        law = tuple(total(mul(law[i], square(step[i][j])) for i in bits) for j in bits)


def select():
    # Exhaust every tree with at most two decisions. A shorter leaf can
    # always be split with both children assigned its original signed target.
    weights = [f.ap(2*(2 + i + j)) for i, j in product(bits, repeat=2)]
    pairs, single = set(), set()
    for labels in product(range(4), repeat=4):
        x, y = [total(w if key == k else f.neg(w) if key == k+2 else zero
                      for w, key in zip(weights, labels)) for k in bits]
        if x == zero or not ge(x, zero):
            continue
        if y == zero and all(k in (0, 2) for k in labels):
            single.add(x)
        if ge(y, zero) and y != zero:
            pairs.add((x, y))
    need(len(pairs) == 20, "all two-level signed columns")
    need(single == {one, f.ap(6), f.ap(12), (3, 0, -4, 0), (-3, 0, 6, 0)},
         "all one-output columns")
    need(all(ge(x, f.ap(12)) for x in single), "no larger period")
    slots = [h for h in range(1, 13) if f.ap(h) in single]
    need(slots == [6, 12], "monomial and bounded credits")
    sols = set()
    for h, (u, v), (w, t) in product(slots, pairs, pairs):
        z, q = mul(u, w), mul(v, t)
        if v == t and add(z, q) == f.ap(2*h):
            sols.add((h, u, v, w, t))
            need(z == f.ap(2*h+2) and q == f.ap(2*h+4), "angle selected")
    need(sols == {(6, f.ap(2*u), f.ap(8), f.ap(2*(7-u)), f.ap(8))
                  for u in (2, 5)}, "KR11 up to renaming")

    # Repeatability of the whole block gives a unit determinant separately
    # for each pair. This part of the check has no bound on h.
    def norm(z):
        b, odd, c, tail = z
        need(odd == tail == 0, "integer ring")
        return b*b-b*c-c*c

    repeatable = {(u,v,w) for (u,v),(w,t) in product(pairs, repeat=2)
                  if v == t and abs(norm(add(mul(u,w), square(v)))) == 1}
    need(repeatable == {(f.ap(2*i), f.ap(2*j), f.ap(2*k))
                        for i,j,k in [(2,4,5), (5,4,2), (1,2,4), (4,2,1)]},
         "only two orientations per unit")
    need(norm((3,0,-2,0)) == 11, "one-time change cannot repeat")

    # Derive the local KH7 bits, allowing both output orders at first.
    need(not any(y == f.ap(14) for x, y in pairs), "no canonical birth at h=12")
    births = {x for x, y in pairs if y == f.ap(8)}
    extra = (-1, 0, 3, 0)
    need(births == {f.ap(4), f.ap(10), extra}, "all possible type ratios")
    for x in births:
        r = mul(square(x), f.ap(-14))
        R = one, r, square(r)
        found = set()
        for i, j, o, e in product(bits, repeat=4):
            for (u, v), (w, t) in product(pairs, repeat=2):
                c = mul(square(u), R[i+e])
                s = mul(square(v), R[i+o])
                if c != mul(square(w), R[j+o]) or s != mul(square(t), R[j+e]):
                    continue
                if add(c, s) != mul(f.ap(12), R[o+e]):
                    continue
                need(i != j and o != e, "two different prices")
                need(c == mul(f.ap(14 if o == j else 16), R[o+e]), "orientation")
                found.add((i, j, o, e, u, v, w, t))
        need(len(found) == (0 if x == extra else 4), "all assignments")
    u, v, w = f.ap(8), f.ap(10), p
    need((u, v) in pairs and (w, v) in pairs, "one exceptional table")
    changed = add(mul(u, w), square(v))
    need(u == mul(w, f.ap(6)) and changed == mul(f.ap(12), (3, 0, -2, 0))
         and square(v) != mul(changed, square(p)), "one-time drift and wrong angle")


def rooted_transfer():
    # m(j,i) = count(i) p^(6j+i), S^2 = count(i) p^(6j+3d).
    # In each KR4 row b(w) = count(alpha)/next_count(beta).
    counts = [1, 0]
    law = paths(block)
    for j in range(18):
        after = [sum(counts[w[0]] for w in law if w[-1] == b) for b in bits]
        if j == 0:
            need(after == [13, 8], "first root split")
        mass = [mul((n,0,0,0), f.ap(2*(block*j+i))) for i,n in enumerate(counts)]
        need(total(mass) == one, "all prefixes from actual root")
        for w, forward in law.items():
            i, b = w[0], w[-1]
            if counts[i] == 0:
                continue
            new = mul((after[b],0,0,0), f.ap(2*(block*(j+1)+b)))
            need(mul(mul(mass[i], square(forward)), (after[b],0,0,0))
                 == mul(new, (counts[i],0,0,0)), "KR2 two conditional factors")
            for d, binary in product(bits, repeat=2):
                r = 3*d+i
                for k, (s, amt) in column(r, block+i-b, binary).items():
                    out = (d+k) % 2
                    raw = mul(amt, f.ap(s-r))
                    need(raw == f.ap(2*(3, 5-3*d, 4)[k]), "KR5")
                    left = mul((counts[i],0,0,0), f.ap(2*(block*j+3*d)))
                    right = mul((after[b],0,0,0), f.ap(2*(block*(j+1)+3*out)))
                    need(mul(mul(square(raw), left), (after[b],0,0,0))
                         == mul(mul(f.ap(2*k), right), (counts[i],0,0,0)),
                         "KR4 adjoint and KR7 on every microinput")
        # With the adjoint fixed, this row sum gives the direct intertwiner.
        for b in bits:
            need(sum(counts[w[0]] for w in law if w[-1] == b) == after[b],
                 "KR4 direct row")
        counts = after


if __name__ == "__main__":
    select()
    rooted_transfer()
    check_paths()
    check_transfer(f.eye(1), [0])
    check_transfer(f.birth(1)[0], [1])
    check_transfer(f.golden(2, 1)[0], [0, 1])
    rooted_control()
    print("KR: bounded credits, rooted transfer, both extensions, depth-two selection")
