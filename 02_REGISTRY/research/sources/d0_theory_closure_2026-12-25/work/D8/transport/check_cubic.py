"""Direct cubic coefficient of Gamma-Gamma and scalar energy in integer arithmetic."""
from functools import lru_cache
from itertools import permutations, product

axes = range(4)
eta = (1, -1, -1, -1)
zero = (0,) * 4
basis = tuple(tuple(int(i == j) for j in axes) for i in axes)


def outer(v, w):
    return tuple(tuple(v[i]*w[j] + w[i]*v[j] for j in axes) for i in axes)


def plus(i, j):
    return tuple(tuple(a - b for a, b in zip(x, y))
                 for x, y in zip(outer(basis[i], basis[i]), outer(basis[j], basis[j])))


def mode(n, m=None, a=(0, 0)):
    if m is None:
        m = outer(zero, zero)
    return n, m, a


def pure(n, l):
    return mode(n, outer(n, l))


@lru_cache(None)
def gamma(w):
    # 2 times linear Christoffel, with i removed from one derivative.
    n, m, _ = w
    return {(k, i, j): eta[k]*(n[i]*m[k][j]+n[j]*m[k][i]-n[k]*m[i][j])
            for k, i, j in product(axes, repeat=3)}


@lru_cache(None)
def dgamma(m, w):
    G = gamma(w)
    return {(k, i, j): -eta[k]*sum(m[k][a]*G[a, i, j] for a in axes)
            for k, i, j in product(axes, repeat=3)}


def pair(i, j, G, H):
    return sum(G[k, i, l]*H[l, j, k] - G[k, i, j]*H[l, k, l]
               for k, l in product(axes, repeat=2))


def coefficients(waves):
    assert all(sum(w[0][j] for w in waves) == 0 for j in axes)
    vol = inv = conn = scalar = 0
    for (_, m, _), v, w in permutations(waves):
        tr = sum(eta[i]*m[i][i] for i in axes)
        G, H = gamma(v), gamma(w)
        dG, dH = dgamma(m, v), dgamma(m, w)
        for i, j in product(axes, repeat=2):
            dv = tr * eta[i] * (i == j)
            di = -2 * eta[i] * eta[j] * m[i][j]
            if dv or di:
                p = pair(i, j, G, H)
                vol += dv*p
                inv += di*p
                scalar += (dv+di)*v[0][i]*w[0][j]*sum(a*b for a, b in zip(v[2], w[2]))
            if i == j:
                conn += 2 * eta[i] * (pair(i, j, dG, H) + pair(i, j, G, dH))
    # Gravity and scalar vertices vanish separately in the claimed cases.
    return vol, inv, conn, scalar


def check():
    p = (1, 1, 0, 0)
    q = (1, 0, 1, 0)
    r = tuple(-a-b for a, b in zip(p, q))

    def waves(n, i, j):
        return [mode(n, plus(i, j)), mode(n, outer(basis[i], basis[j])),
                mode(n, a=(2, -3))]

    lost = []
    for a, b, c in product(waves(p, 2, 3), waves(q, 1, 3), basis):
        vol, inv, conn, scalar = coefficients([a, b, pure(r, c)])
        assert vol + inv + conn == scalar == 0
        if vol:
            lost.append((vol, inv, conn))
    assert lost
    print("nonparallel null pair and gauge: 36 cancellations; first split", lost[0])
    third = tuple(-2*x for x in p)
    for triple in product(waves(p, 2, 3), waves(p, 2, 3), waves(third, 2, 3)):
        assert coefficients(triple) == (0, 0, 0, 0)
    print("parallel: 27 tensor/scalar tests vanish term by term")
    # Put one scalar wave off shell. Momentum is still conserved.
    bad = [mode(p, a=(1, 0)), mode(basis[0], a=(1, 0)),
           pure((-2, -1, 0, 0), basis[0])]
    fail = coefficients(bad)[3]
    assert fail != 0
    print("off-shell control: scalar coefficient", fail)


if __name__ == "__main__":
    check()
