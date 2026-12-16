"""KU. Stationarity and rank selection on all four columns, exact Q[sqrt(p)]."""
from fractions import Fraction

from check_complete_path_codes import add, f, ge, mul, need, neg, one, p, zero
from check_first_hit_action import body, gram, minus, restrict, scalar
from check_clock_gain import inverse
from check_deadline_source import scale
from check_absorbing_record import embed, leakage


def times(c, X):
    if c == zero:
        return f.plain([{} for _ in X.src], len(X.dst))
    return f.plain([{k: mul(c, v) for k, v in col.items()} for col in X.cols],
                   len(X.dst))


def projector(X, mass=one):
    need(gram(X).cols == scalar(mass), "mass on all initial Spin columns")
    return times(inverse(mass), f.join(X, X.adj()))


def test_writer():
    word = [f.birth(m)[0] for m in (4, 8, 16)] + body(32, 8, 16)
    X, V = f.serial(word[:-1]), word[-1]
    Y = f.join(V, X)
    need(gram(X) == f.eye(4) and gram(V) == f.eye(32), "prepared and square")
    q = add(f.ap(4), f.ap(10))
    s, z = add(one, neg(q)), p
    C, T = restrict(Y, 8, False), restrict(Y, 8, True)
    need(gram(T).cols == scalar(q) and all(24 & i != 24 for c in Y.cols for i in c),
         "nonzero 10, 11 has no prepared amplitude")
    PC = projector(C, s)
    # Z0 = sqrt(qs) Z. Work without roots of conditional masses.
    Z0 = minus(f.join(V.adj(), C), times(s, X))
    b = mul(q, s)
    PX, PZ = projector(X), projector(Z0, b)
    B = f.join(V.adj(), embed(32, 24, 25, 26, 27))
    PB = projector(B)
    empty = times(zero, X)
    need(f.join(PX, Z0) == f.join(PX, B) == f.join(PZ, B) == empty,
         "unoccupied and orthogonal")
    need(f.join(PX, X) == X and f.join(PC, Y) == C, "actual live output")
    # A = Z0 + t B. Add the opposite edge using B alone.
    for t in (None, 0, Fraction(1, 8), Fraction(-1, 8), 1, -1, 4):
        if t is None:
            A, mass, lam = B, one, zero
        else:
            A = minus(Z0, times(scale(-t, one), B))
            mass = add(b, scale(t*t, one))
            lam = mul(b, inverse(mass))
        PA = projector(A, mass)
        need(f.join(PA, X) == empty and f.join(PA, PX) == times(zero, PX),
             "fixed actual preparation")
        M = times(inverse(b), f.join(Z0.adj(), f.join(PA, Z0)))
        need(M.cols == scalar(lam), "true overlap")
        stationary = f.join(PA, PZ) == f.join(PZ, PA)
        need(stationary == (t is None or t == 0), "KU6 on every rotation")
        # Compute actual leakage on the joined input, including cross terms.
        G = f.join(V, f.plain(X.cols + A.cols, 32))
        leak = minus(G, f.join(PC, G))
        F = gram(leak)
        for i in range(4):
            need(set(F.cols[i]) | set(F.cols[4+i]) <= {i, 4+i}, "Spin blocks")
            h = F.cols[i].get(i, zero)
            l = F.cols[4+i].get(4+i, zero)
            u = F.cols[i].get(4+i, zero)
            need(h == q and F.cols[4+i].get(i, zero) == u, "compression")
            # Y is not normalized. Insert the inverse Gram before squaring.
            moment = add(mul(h, h), mul(mul(u, u), inverse(mass)))
            need(moment == add(mul(q, q), mul(b, lam)), "KU20 second moment")
            # Generalized determinant divided by det(diag(1,mass)).
            det = add(mul(add(one, neg(mul(z, h))), add(mass, neg(mul(z, l)))),
                      neg(mul(mul(z, z), mul(u, u))))
            tau = mul(q, add(one, neg(lam)))
            target = mul(add(one, neg(z)), add(one, neg(mul(z, tau))))
            need(mul(det, inverse(mass)) == target, "KU4 determinant")
            need((tau == zero) == (t == 0) and (tau == q) == (t is None),
                 "KU5 both equality cases")
            need(ge(add(one, neg(mul(z, q))), target), "rank increase")
        if not stationary:
            need(u != zero and ge(lam, zero) and ge(one, lam), "genuine mixing")
            # Exact squared angular derivative and the gap bound of KU11.
            eta = add(one, neg(lam))
            v = mul(z, q)
            den = add(one, neg(mul(z, tau)))
            sq = mul(scale(4, mul(mul(v, v), mul(lam, eta))),
                     inverse(mul(den, den)))
            need(ge(sq, scale(4, mul(mul(z, z), mul(f.ap(8), mul(lam, eta))))),
                 "stationarity needs separation")
    need(PZ != PB, "different active directions at equal rank")


def chronology():
    # One issued column to a frozen archive. A second chain is never supplied.
    # 0 -> 1 -> 1,  2 -> 3 -> 4 -> 5 -> 5.
    U = embed(6, 1, 1, 3, 4, 5, 5)

    def count(*rows):
        P = embed(6, 0, *rows)
        F = leakage(U, P)
        need(f.join(F, F) == F, "sharp losses")
        return sum(bool(c) for c in F.cols)

    need([count(*range(j, 5)) for j in (2, 3, 4, 5)] == [2, 2, 2, 1],
         "chronological deletion crosses a plateau")
    need(count(2, 4) == 3, "out-of-order deletion can raise the price")
    # Clean unitary return versus allowing every archive direction.
    W = embed(4, 1, 2, 3, 0)
    E = embed(4, 0)
    need(leakage(W, E) == f.eye(1) and not any(leakage(W, f.eye(4)).cols),
         "KU18 returning into a new active input need not be harmless")


if __name__ == "__main__":
    test_writer()
    chronology()
    print("KU: four Spin columns, exact Gram and stationary branches, ordered deletion")
