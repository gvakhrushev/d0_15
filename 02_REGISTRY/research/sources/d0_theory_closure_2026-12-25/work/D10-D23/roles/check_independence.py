"""Exact controls for two cuts of one cyclic record."""
from itertools import product
from sympy import Matrix, Rational as Q, diag, eye, kronecker_product, ones, zeros


def unit(s, a, b):
    x = zeros(s)
    x[a, b] = 1
    return x


def covariance(p, x, y):
    m = p.trace()
    return ((p*x*p*y).trace()/m - (p*x).trace()*(p*y).trace()/m**2)


def score(p):
    s = p.rows
    return sum(covariance(p, unit(s, a, b), unit(s, b, a))
               for a, b in product(range(s), repeat=2))


def check_splits():
    gaps = []
    count = 0
    for s in range(2, 7):
        for r in range(1, s):
            t = eye(s)
            for j, k in product(range(r), range(r, s)):
                t[j, k] = Q((j+1)*(k+2), 3)
            for j, k in product(range(r), range(r, s)):
                t[k, :] += Q(1, 2+j+k)*t[j, :]
            for base in (eye(s), t):
                total = 0
                for start, rk in ((0, r), (r, s-r)):
                    def mark(size):
                        d = diag(*[int(start <= j < start+size) for j in range(s)])
                        return base*d*base.inv()
                    p = mark(rk)
                    assert p**2 == p and p.rank() == rk
                    ans = score(p)
                    assert ans == rk-Q(1, rk)
                    total += ans
                    if rk == 1:
                        for a, b in product(range(s), repeat=2):
                            x = unit(s, a, b)
                            assert p*x*p == (p*x).trace()*p
                    else:
                        sub = mark(rk//2)
                        assert p*sub == sub*p == sub == sub**2
                        assert covariance(p, sub, sub) >= Q(2, 9)
                assert (total == 0) == (s == 2)
                if total:
                    gaps.append(total)
                count += 1
    assert min(gaps) == Q(3, 2)
    threshold = Q(3, 4)
    err = Q(749, 1000)
    assert min(gaps)-threshold == threshold
    assert err < threshold < min(gaps)-err
    print("splits checked:", count, "first nonzero sum:", min(gaps))
    print("error 749/1000:", err, "<", threshold, "<", min(gaps)-err,
          "tie at error", threshold)


def check_roles():
    p, b, c, q = (unit(2, i, j) for i, j in product(range(2), repeat=2))
    X, Y, J = p-q, b+c, b-c
    axes = (p+q, X, Y, J)
    gram = Matrix([[(x*y).trace() for y in axes] for x in axes])
    assert gram == 2*diag(1, 1, 1, -1)
    assert b*c == p and c*b == q and X*Y == J and Y*X == -J
    source = eye(2)+J/2
    order = (source*(X*Y-Y*X)).trace()
    assert order == -2
    print("Gram diagonal:", *gram.diagonal(), "order:", order)

    for x, y, mark in product((p, q), repeat=3):
        assert covariance(mark, x, y) == 0 and x*y == y*x

    a, u, v = unit(3, 0, 0), unit(3, 0, 1), unit(3, 1, 0)
    x, extra = unit(3, 1, 1), unit(3, 2, 2)
    assert ((a*u*v).trace(), (a*v*u).trace()) == (1, 0)
    assert ((a+x)*extra).trace() == 0 != extra.trace()
    assert covariance(eye(3)-a, x, x) == Q(1, 4)
    print("three names: orders 1 0, missed mark 1, covariance", covariance(eye(3)-a, x, x))

    # All products of the two latches lie in M_2 tensor I_2.
    def lift(w):
        return kronecker_product(w, eye(2))

    latch = lift(ones(2)/2)
    assert latch**2 == latch
    grid = [lift(w) for w in (p, b, c, q)]
    for x, y in product(grid, repeat=2):
        for mark in (lift(p), lift(q)):
            assert covariance(mark, x, y) == 0
    assert (lift(source)*(lift(p)*latch-latch*lift(p))).trace() != 0
    extra = kronecker_product(p, p)
    assert covariance(lift(p), extra, extra) == Q(1, 4)
    print("four names: covariance on latch words 0, outside",
          covariance(lift(p), extra, extra))


if __name__ == "__main__":
    check_roles()
    check_splits()
