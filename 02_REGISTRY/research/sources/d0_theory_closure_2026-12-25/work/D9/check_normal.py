"""Exact checks of the diagonal pairing in FOUR, with and without its hypotheses."""

from sympy import Matrix, Rational, diag, eye, simplify, symbols, zeros

ETA = diag(1, -1, -1, -1)


def pair(u, v):
    return (u.T * ETA * v)[0]


def norm2(u):
    return u.dot(u)


def check_pairing():
    # n below is an unnormalised singular vector, 1 <= ||n||^2 <= 2.
    count = 0
    for j in (2, 5, 11, 20, 40, 80):
        h = Rational(1, 4**j)
        d = h**2
        n = Matrix([1, 1 - d, 0, 0])
        w = Matrix([d - 1, 1, 0, 0])
        rho = norm2(n)
        r2, r3 = eye(4)[:, 2], eye(4)[:, 3]
        b = Matrix.vstack(d * n.T / rho, w.T / rho, r2.T, -r3.T)
        e = ETA * b.T
        assert e.det() > 0 and e.T * ETA == b
        assert b.T * b * n == d**2 * n / rho
        assert b.T * b * w == w / rho
        assert b.T * b * r2 == r2 and b.T * b * r3 == r3
        t = Matrix([1, 1, 0, 0]) / d
        assert pair(t, t) == 0 and norm2(b * t) <= 5
        assert norm2(t) == 2 / d**2
        assert pair(n, t) == 1 and pair(w, t) == (d - 2) / d
        big = b.inv() - n * eye(4)[:, 0].T / d
        assert sum(a**2 for a in big) <= 4
        for c in (-2, -1, 0, 1, 2):
            s = n + c * d * w
            # Right side of FOUR (3) after combining the two terms as s times a row.
            rem = b.inv() - s * eye(4)[:, 0].T / d
            assert sum(a**2 for a in rem) <= 12
            assert pair(s, t) == 1 - c * (2 - d)
            assert pair(s, t) ** 2 <= 25 * norm2(s)
            count += 1

        # Removing the mixed product, Lorentz square or O(d) direction breaks the estimate.
        bad_mix = Matrix([1, -1, 0, 0]) / d
        assert pair(bad_mix, bad_mix) == 0 and abs(pair(n, bad_mix)) >= 1 / d
        assert norm2(b * bad_mix) >= 1 / (4 * d**2)
        time = eye(4)[:, 0]
        bad_q = time / d
        assert norm2(diag(d, 1, 1, 1) * bad_q) == 1 and pair(time, bad_q) == 1 / d
        assert pair(bad_q, bad_q) == 1 / d**2
        assert abs(pair(n + h * w, t)) >= 1 / h
    print(f"{count} exact diagonal pairings, h/d up to 2^160; all three negative controls grow")


def check_loops():
    s = Matrix(symbols("s0:4"))
    y = Matrix(symbols("y0:4"))
    a, b = ETA * (s - pair(s, s) * y / 2), ETA * y
    residual = eye(4) - s * y.T * ETA
    # D = A^{-1} residual for arbitrary Lorentz A.
    gram = ETA - residual.T * ETA * residual
    assert simplify(gram - a * b.T - b * a.T) == zeros(4)
    assert simplify(sum(q**2 for q in gram) - 2 * (norm2(a) * norm2(b) + a.dot(b) ** 2)) == 0
    f = Matrix(4, 4, symbols("f0:16"))
    c = Matrix(symbols("c0:4"))
    assert (
        simplify(pair(s, (f - s * y.T * ETA) * c) - pair(s, f * c) + pair(s, s) * pair(y, c)) == 0
    )
    p = Matrix(symbols("p0:4"))
    assert simplify(pair(s - p, s - p) + 2 * pair(s, p) - pair(p, p) - pair(s, s)) == 0
    print("reverse Gram, symmetric rank-one norm, last vertex and even/odd split exact")


if __name__ == "__main__":
    check_pairing()
    check_loops()
