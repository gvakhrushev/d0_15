"""KV. Stopped archive, noncommuting effects, empty segments and order."""
from fractions import Fraction as Q

from check_complete_path_codes import a, add, f, ge, mul, need, neg, one, p, total, zero
from check_first_hit_action import gram, minus
from check_deadline_source import scale
from check_absorbing_record import embed, leakage, clock
from check_active_cut_selection import times


def sub(x, y):
    return add(x, neg(y))


def det2(A):
    c, d = A.cols
    return sub(mul(c.get(0, zero), d.get(1, zero)),
               mul(d.get(0, zero), c.get(1, zero)))


def plus(A, B):
    return minus(A, times(neg(one), B))


def reconstruction():
    # Root splits to a terminal and a working child Y. Next split
    # has a rank-one live channel C and one terminal row B.
    diag = f.plain([{0: a}, {1: p}], 2)
    early = f.plain([{0: p}, {1: a}], 2)
    rot = f.plain([{0: a, 1: p}, {0: neg(p), 1: a}], 2)
    Y = f.join(diag, rot)
    A = f.join(early, rot)
    B, C = [f.join(embed(2, i).adj(), rot) for i in range(2)]
    N, L = [gram(f.join(U, Y)) for U in (B, C)]
    M = gram(Y)
    need(plus(N, L) == M and plus(M, gram(A)) == f.eye(2), "KV2 all leaves")
    need(f.join(M, N) != f.join(N, M), "noncommuting input forms")
    need(det2(L) == zero and any(L.cols), "rank drops on last child")
    # Independent computation on actual stage and via leaf determinants.
    P = embed(3, 0, 1)
    # Use separate terminal destinations for the two live stages.
    W = f.plain([{3: a, 2: p}, {3: neg(p), 2: a}, {4: one},
                 {3: one}, {4: one}], 5)
    E = embed(5, 0, 1, 2)
    F = leakage(W, E)
    need(f.join(P.adj(), f.join(F, P)) == gram(B) and F.cols[2] == {2: one},
         "block at mixed exit and rank-one deadline")
    for T in (f.eye(2), f.plain([{0: p, 1: a}, {1: p}], 2)):
        def pull(G):
            return f.join(T.adj(), f.join(G, T))
        for z in (p, scale(Q(1, 2**20), one)):
            lhs = det2(pull(minus(M, times(z, N))))
            rhs = mul(det2(pull(M)), det2(minus(f.eye(2), times(z, gram(B)))))
            need(lhs == rhs, "KV4 including moving nonunitary frame")
            need(sub(one, z) != zero, "rank-one determinant on support")


def empty_segments():
    # U has order x, four y, four t.
    def diagonal(w):
        return f.plain([{i: v} for i, v in enumerate(w)], len(w))
    d = (0, 1, 1, 2)
    D = [f.ap(-2*k) for k in d]
    H = diagonal([one] + 2*[f.ap(k) for k in d])
    A = f.plain([dict.fromkeys(range(1, 5), p)] + 2*[{i+5: c} for i,c in enumerate(D)], 9)
    U = f.serial([H, A, H])
    live = embed(9, *range(5))
    need(gram(f.join(U, live)) == f.eye(5), "KS6 compression")
    L = diagonal([one] + [p]*4 + [f.ap(2*k) for k in d])
    joint = f.serial([H, A, L, A, H])
    for V, expected in ((f.join(U, U), (2,3,3,4)), (joint, (4,3,3,2))):
        law = [mul(V.cols[0][i], V.cols[0][i]) for i in range(5,9)]
        need(total(law) == one and law == [f.ap(2*k) for k in expected], "KV10")
    empty = f.serial([H, diagonal([one]+[f.ap(-2)]*4+D), H])
    need([empty.cols[i][i] for i in range(1, 5)] ==
         [f.ap(2*(k-1)) for k in d], "KV8 fails for free degree")
    good = f.serial([H, H])
    need(f.serial([H, A, good, A, H]) == f.join(U, U), "induced gluing")
    # A positive empty map can preserve one squared norm on a subspace.
    x = f.plain([{0: a, 1: p}], 2)
    K = diagonal([a, f.ap(-1)])
    need(gram(f.join(K, x)) == gram(x) and gram(f.serial([x, K, K])) != gram(x),
         "one norm check is insufficient")


def order(q):
    # KT clock() builds two native writer calls. The second fixture
    # uses a distinct pre-sign probability to separate the two orders.
    x, y = add(f.ap(4), f.ap(14)), q
    need(ge(y, x) and x != y and ge(scale(Q(1,2), one), y), "strict interval")
    def law(t):
        return sub(one, t), t
    leaves = {(i,j): mul(u, v) for i,u in enumerate(law(x))
              for j,v in enumerate(law(y))}
    need(total(leaves.values()) == one, "same four complete effects")
    def determinant(first, z):
        value = mul(sub(one, z), sub(one, z))
        for b in range(2):
            mass = total(w for k,w in leaves.items() if k[first] == b)
            stopped = total(w for k,w in leaves.items() if k[first] == b and k[0] != k[1])
            t = law((y, x)[first])[1-b]
            need(stopped == mul(t, mass), "conditional exit")
            value = mul(value, sub(one, mul(z, t)))
        return value
    for z in (p, scale(Q(1, 2**20), one)):
        A, B = determinant(0, z), determinant(1, z)
        need(A != B and ge(A, B), "KV11 unchanged ages and ranks")


if __name__ == "__main__":
    reconstruction()
    empty_segments()
    order(clock())
    print("KV: exact archive, rank loss, joint frames, gluing and registration order")
