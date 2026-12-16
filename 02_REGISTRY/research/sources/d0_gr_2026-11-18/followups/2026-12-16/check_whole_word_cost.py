"""Finite frontier checks for arbitrary finite signed binary decision trees."""
from dataclasses import dataclass
from itertools import product


def need(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


@dataclass(frozen=True)
class Z:
    a: int
    b: int = 0

    def __add__(x, y):
        return Z(x.a+y.a, x.b+y.b)

    def __sub__(x, y):
        return Z(x.a-y.a, x.b-y.b)

    def __mul__(x, y):
        return Z(x.a*y.a+x.b*y.b, x.a*y.b+x.b*y.a-x.b*y.b)

    def __lt__(x, y):
        # 2(y-x) = a + b sqrt(5)
        z = y-x
        a, b = 2*z.a-z.b, z.b
        if b > 0:
            return a >= 0 or a*a < 5*b*b
        return a > 0 and a*a > 5*b*b


zero, one, p = Z(0), Z(1), Z(0, 1)
P = [one]
for i in range(12):
    P.append(P[-1]*p)
A, B = one+P[2], one+p+P[3]


def labels(lengths):
    for signs in product((1, -1, 2, -2), repeat=len(lengths)):
        mass = {k: sum((P[i] for i, s in zip(lengths, signs) if s == k), zero)
                for k in (1, -1, 2, -2)}
        x, y = mass[1]-mass[-1], mass[2]-mass[-2]
        if zero < x and zero < y:
            yield x, y, mass[1]+mass[-1], signs


def frontier(leaves, cost, cap):
    # Start either below the geometric chain limit 1+p, or with p split.
    need(sum((P[i] for i in leaves), zero) == one, "total mass")
    length = sum((P[i] for i in leaves for _ in range(i)), zero)
    need(length == A*cost, "mean length")
    yield leaves, cost
    for j, i in enumerate(leaves):
        if not cap < cost+P[i]:
            new = leaves[:j]+(i+1, i+2)+leaves[j+1:]
            yield from frontier(new, cost+P[i], cap)


def norm(x):
    return x.a*x.a-x.a*x.b-x.b*x.b


def main():
    # Unbounded depth at cap B: D_n=(1-p^(2n))/(1-p^2) < 1+p.
    # An unsplit p forces a coordinate >= p-p^2, excluding the small column.
    need((one-P[2])*(one+p) == one and one+p < B and p-P[2] == P[3], "tail")
    cheap = dict(frontier((0,), zero, A))
    split = dict(frontier((2, 3, 2), one+p, B))
    need(cheap == {(0,): zero, (1, 2): one, (1, 3, 4): A}, "cheap frontier")
    need(split == {(2, 3, 2): one+p, (2, 4, 5, 2): B}, "split frontier")
    need(all(not v < P[3] for t, d in cheap.items() if d < A
             for _, v, _, _ in labels(t)), "large lower bound")
    small = [(w, v, d, r, s) for t, d in split.items()
             for w, v, r, s in labels(t) if max(w, v) < P[3]]
    # Signed labels +/-1 direct, +/-2 cross. Both p^2 leaves cancel on one axis.
    expected = set()
    for w, v, i in ((P[5], P[4], 2), (P[4], P[5], 1)):
        for k in (-2, -1, 1, 2):
            direct = one-v if abs(k) == 1 else w
            expected.add((w, v, B, direct, (k, i, 3-i, -k)))
    need(set(small) == expected and len(small) == 8, "small frontier")

    # v>p^6 forces h=1. With w fixed, uw+v^2 determines u uniquely.
    cheap_rows = list(labels((1, 3, 4)))
    other = P[2]-P[6]
    for u, w, v in ((P[2], P[5], P[4]), (other, P[4], P[5])):
        need(P[6] < v and w < u and u*w+v*v == P[6], "unique direct modulus")
        rows = [(r, s) for x, y, r, s in cheap_rows if (x, y) == (u, v)]
        canonical = u == P[2]
        need(rows == ([(one-v, (1, -1, 2))] if canonical else []), "sum optimum")
        # At cap B the unsplit p points along +direct. Equality forces all
        # remaining labels to be -direct or +cross, including on arbitrarily deep tails.
        need(v < P[3] and p-u+v == P[2], "unsigned unsplit column")
        extra = {r for t in split for x, y, r, _ in labels(t) if (x, y) == (u, v)}
        need(extra == ({P[2]} if canonical else set()), "split large masses")
        print("u,w,v =", u, w, v, "unsigned direct masses (large, small) =",
              sorted(extra | {one-v}), sorted({r for a, b, _, r, _ in small if a == w and b == v}))

    # Noncanonical tie for the maximum before requiring the R2 birth(s).
    need(A < A+P[4] < B and (other, P[5], one-P[5], (1, -1, 2, -1))
         in labels((1, 3, 5, 6)), "tie")
    tied = dict(frontier((0,), zero, A+P[4]))
    need(tied[(1, 3, 5, 6)] == A+P[4], "tie cost")
    # Required birth squares p^7 u/w and p^7 w/u have norms 5 and 1/5.
    need(norm(P[7]) == -1 and norm(other) == -5 and norm(P[4]) == 1, "norm")
    need(P[5]*P[2]*P[2] == P[7]*P[2] and P[2]*P[5]*P[5] == P[7]*P[5],
         "canonical births")
    print("minimum sum =", A+B, "minimum maximum =", B, "noncanonical norms 5, 1/5")


def bellman():
    # A noncanonical h=6 carrier with the same two birth types.
    u, w, v = P[3]+P[3], P[6]+P[6], P[6]
    need(u*w+v*v == P[6] and w == u*P[3], "noncanonical determinant")
    for weights, direct in zip(((1, 3, 5, 6), (2, 4, 6, 7, 2)), (u, w)):
        need(any(x == direct and y == v for x, y, _, _ in labels(weights)),
             "noncanonical full tree")
    r = one-P[4]
    gap = B-A
    need(gap == P[3]+P[3] and r-p == P[3] and r-P[2] == gap, "type gap")
    for x in (zero, gap):
        lo = (P[5]-P[4]*x, P[4]-P[3]*x, P[3]-gap*x, gap-r*x)
        need(not min(lo) < P[9], "Bellman penalty over whole interval")
    cost_l = cost_s = zero
    for _ in range(200):
        delta = cost_s-cost_l
        need(not delta < zero and not gap < delta, "invariant")
        prev_l = A+r*cost_s+P[4]*cost_l
        prev_s = B+r*cost_l+P[4]*cost_s
        need(prev_s-prev_l == gap-(r-P[4])*delta, "recurrence")
        cost_l, cost_s = prev_l, prev_s
    print("Bellman lower bound p^9, invariant and noncanonical activation checked")


if __name__ == "__main__":
    bellman()
    main()
