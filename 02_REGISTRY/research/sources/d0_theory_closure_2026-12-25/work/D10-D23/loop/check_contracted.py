"""Signed (Sk35) word totals on the actual integer counter, with no column output."""
import sympy as sp
from math import isqrt

from check_origin_row import J, M, N, T, O, I, R, norm, mixed_data, raw_words
from check_parity import profile, issuer

delta = R(1, M)


def trial(read, point, entry):
    def altered(x):
        row = list(read(x))
        if x == point:
            row[entry] += 1
        return tuple(row)
    return altered


def matrix(read, x):
    return sp.Matrix(4, 4, read(x)[:16])/M


def price(e, v, i, j, s, t):
    z = e.adjugate() * v
    return s*t*(z[i, j]-z[j, i])


def compare(rec, read, mark, i, s, j, t, actual):
    markers = rec.late_marker_table()
    e = matrix(read, O)
    y = sp.Matrix(read(O)[66+4*mark:70+4*mark])/M
    Y = e.inv()*y
    d = e.det()
    p = rec.move(O, i, 2*s)
    l = R(read(O)[64+mark], M)
    lp = R(read(p)[64+mark], M)
    middle = read(rec.move(O, i, s))
    k = 16+24*mark+6*i
    K = sp.zeros(4)
    for a, v in enumerate(rec.scene.old.bases):
        assert (v == v.astype(int)).all()
        K += R(middle[k+a], M)*sp.Matrix(v.astype(int).tolist())
    M1 = (lp/l)*e.inv()*(2*I-s*K).inv()*(2*I+s*K)*matrix(read, p)

    def word(r):
        total, table = raw_words(rec, r, mark, 0, markers, pivot=i)
        H, v, counts = table[j, s, t]
        current = matrix(r, O)
        exact = price(current, v, i, j, s, t)
        issued = price(current, counts, i, j, s, t)
        assert (issued*(2*T)**4).is_integer
        assert abs(issued-exact) < R(64, T)
        return total, exact, issued, H

    base, v0, w0, H = word(read)
    A, b = H[:4, :4], H[:4, 4]
    V0 = s*I[:, i]-t*e.inv()*A*e[:, j]-2*N*e.inv()*b
    V1 = M1*(s*I[:, i]+t*I[:, j])
    z, x = [], []
    steps = [(O, 64+mark), (p, 64+mark)]+[(O, 4*a+i) for a in range(4)]
    for u, (where, entry) in enumerate(steps):
        total, v, w, _ = word(trial(read, where, entry))
        if actual is not None and where == O:
            assert total-base == actual[entry][1][mark]
        v, w = (2*N*M)*(v-v0), (2*N*M)*(w-w0)
        assert abs(v-w) < R(256*N*M, T)
        if u < 2:
            coeff = (V0, V1)[u]
            assert v*(l+delta, lp)[u] == d*s*t*(coeff[i]*Y[j]-coeff[j]*Y[i])
            z.append(w)
        else:
            c = e.inv()[:, u-2]
            assert v == d*t*(c[i]*Y[j]-c[j]*Y[i])
            x.append(w)
    for a, w in enumerate(z):
        target = t*Y[j]+(1-2*a)*s*Y[i]
        assert abs(w*(l+delta, lp)[a]/d-target) <= (R(128, N)*max(1, norm(Y)))
    scale = max(map(abs, x))/(1+max(map(abs, z)))
    return z, x, [scale*w for w in z]


def flat(width, u, v):
    row = [int(c*M) for c in I]+48*[0]+[width, width]+[0, u*M, v*M, 0]*2
    assert len(row) == 74
    return lambda _x: tuple(row)


def main():
    rec = issuer()
    budget = 16*192*3*(16*T)**3*(N//16)**4
    assert T == N**12*isqrt(N)
    for label, read in (("mixed", mixed_data()), ("parity0", profile(J, 0)),
                        ("parity1", profile(J, 1))):
        rows = rec.issued_differences(N, read, rec.late_marker_table(),
                                      widths=(M, T), separate=True)
        assert len(rows) == 74 and all(len(r) == 2 for r in rows)
        assert max(abs(sum(v)) for r in rows for v in r) < budget
        results = []
        for mark in (0, 1):
            for i, s, j, t in ((0, -1, 1, 1), (1, 1, 2, 1),
                               (2, 1, 3, 1), (3, 1, 1, 1)):
                results.append(compare(rec, read, mark, i, s, j, t, rows))
        if label == "parity0":
            previous = results
        elif label == "parity1":
            assert all(previous[a][0] != results[a][0] for a in (0, 4))
        print(label, "148/148, two marks, four loops, six exact secant identities")
    # Standalone controls on the observation, not on the field equations.
    for width in (2, 17, M//2, M):
        for v in (-1, 0, 1):
            z, x, scaled = compare(rec, flat(width, 1, v), 0, 1, 1, 2, 1, None)
            assert max(map(abs, x)) == 1
            assert abs(scaled[0]) <= 1 and abs(scaled[1]) <= 1
            if v == -1:
                assert z[0] == 0 and abs(scaled[1]) >= R(1, 2)
            if v == 1:
                assert z[1] == 0 and abs(scaled[0]) >= R(1, 2)
    assert compare(rec, flat(2, 0, 0), 0, 1, 1, 2, 1, None)[2] == [0, 0]
    print("Calibration controls: opposite signs, cancellation, zero and 2/M to 1.")
    print("Retained differences = 16 per cell + 5 for the entire release.")


if __name__ == "__main__":
    main()
