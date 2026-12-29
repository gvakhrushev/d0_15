"""Independent rational tests for the two-meter argument in RESULT_RU.md.

The default run uses only the standard library. In the parity example even the independent
derivatives in *all* entries of each positive M are tested. Use --issued in a
full checkout for the separate replay with the original integer register.
"""
import sys
from fractions import Fraction as F
from itertools import combinations, permutations, product


N = range(4)
PAIRS = list(permutations(N, 2))
IJ = list(product(N, repeat=2))
SIGNS = list(product((1, -1), repeat=2))


def mat(fn):
    return tuple(tuple(fn(i, j) for j in N) for i in N)


def vec(fn):
    return tuple(map(fn, N))


def basis(i, j):
    return mat(lambda a, b: int(i == a and j == b))


I = mat(lambda i, j: int(i == j))
O = mat(lambda i, j: 0)
G = mat(lambda i, j: I[i][j] * (1 if i == 0 else -1))
BASIS = [basis(i, j) for i, j in IJ]


def add(a, b, scale=1):
    return mat(lambda i, j: a[i][j] + scale * b[i][j])


def mul(a, b):
    return mat(lambda i, j: sum(a[i][k] * b[k][j] for k in N))


def comm(a, b):
    return add(mul(a, b), mul(b, a), -1)


def mv(a, x):
    return vec(lambda i: sum(a[i][j] * x[j] for j in N))


def plus(x, y, scale=1):
    return vec(lambda i: x[i] + scale * y[i])


def word(i, l, s, t):
    return ((i, s), (l, t), (i, -s), (l, -t))


def cyclic(x, a, s):
    return (x + s) % 4 if a == 0 else x


def stencil(x, X, Z, move=cyclic):
    """First derivative by affine composition at I, left to right."""
    total = 0
    for i, l in PAIRS:
        for s, t in SIGNS:
            dM, shift, p = O, (0,) * 4, x
            for k, direction in word(i, l, s, t):
                q = move(p, k, direction)
                edge = X(p if direction == 1 else q, k)
                shift = vec(lambda r: shift[r] + direction * dM[r][k]
                            + F(edge[r][k], 2))
                dM = add(dM, edge, direction)
                p = q
            assert p == x
            total += s * t * (shift[i] * Z[l] - shift[l] * Z[i])
    return F(total, 32)


def shifts():
    # Identity (O) on independent formal edge entries, one oriented pair.
    # Only columns i,l and one output row enter, with arbitrary translates.
    def offset(x, i, s):
        return tuple(v + s * (i == j) for j, v in enumerate(x))

    def change(table, key, value):
        table[key] = table.get(key, F(0)) + value

    zero = (0, 0, 0, 0)
    for i, l in PAIRS:
        left, right = {}, {}
        for s, t in SIGNS:
            p = zero
            for k, sign in word(i, l, s, t):
                q = offset(p, k, sign)
                owner = p if sign == 1 else q
                # Suffix after the current step sums to -q.
                for column in (i, l):
                    coeff = F(sign * (column == k), 2) - q[column]
                    change(left, (owner, k, column), s*t*sign*coeff)
                p = q
        for r, u, orientation in ((i, l, 1), (l, i, -1)):
            for back, side in product((0, -1), (1, -1)):
                p = offset(offset(zero, r, back), u, side)
                change(right, (p, r, r), F(orientation*side*(1+2*back), 2))
                change(right, (p, r, u), orientation)
        assert all(left.get(e, 0) == right.get(e, 0) for e in set(left) | set(right))
    print("signed shifts       12 ordered pairs, all edge coefficients")


def double():
    # Units a=b=1 after factoring the common a² b². The oscillations
    # are read from the two P's and the centered differences of F.
    w = (1, 1, -1, -1)
    data = []
    for t in N:
        up, down = w[(t + 1) % 4], w[(t - 1) % 4]
        diff, centered = up - w[t], F(up - down, 2)
        L = mat(lambda i, j: -2 * diff * I[i][j] * (1, -1, 0, 0)[i])
        Z = (0, -4 * centered, 0, 0)
        data.append((L, Z))
    assert all(sum(L[i][j] for L, _ in data) == 0 for i, j in IJ)
    assert all(sum(Z[i] for _, Z in data) == 0 for i in N)
    out = []
    for J in BASIS:
        fields = [comm(L, J) for L, _ in data]
        values = [stencil(t, lambda p, i: fields[p] if i == 0 else O, data[t][1])
                  for t in N]
        assert values == [4 * J[0][1]] * 4, values
        out.append(sum(values) / 4)
    assert out[1] == 4 and sum(map(abs, out)) == 4
    print("DOUBLE / (a^2 b^2)   C(J)=4 J_01   16 matrices x 4 phases")
    lam, dlam, aa = F(3, 13), F(3, 13), F(3, 169)
    excess = 2 * (dlam - lam**2) - 6 * lam**2
    assert excess == 2 * aa and out[1] * aa == 2 * excess
    print(f"DOUBLE at u=0       G_00-T_00={excess}   C(E_01)={out[1]*aa}")


def polar():
    # Hessian of 1/2 sum_{i,l} ([B_i,B_l] G^{-1})_{il} at eta.
    skew = [mul(G, add(basis(i, j), basis(j, i), -1))
            for i, j in combinations(N, 2)]
    fields = [(r, M) for r in N for M in skew]
    a = [[F(comm(X, Y)[i][j] * G[j][j] - comm(X, Y)[j][i] * G[i][i], 2)
          for j, Y in fields] for i, X in fields]
    for k in range(24):
        pivot = next(i for i in range(k, 24) if a[i][k])
        a[k], a[pivot] = a[pivot], a[k]
        for i in range(k + 1, 24):
            ratio = a[i][k] / a[k][k]
            a[i] = [x - ratio * y for x, y in zip(a[i], a[k])]
    # 10 evaluations determine all coefficients of each quadratic polynomial.
    vectors = list(I) + [plus(I[b], I[d]) for b, d in combinations(N, 2)]
    count = 0
    for v in vectors:
        C = [mat(lambda r, k: I[i][r] * v[k] - G[r][r] * v[r] * G[i][k])
             for i in N]
        for b, d in IJ:
            for i, j in PAIRS:
                if i in (b, d) or j in (b, d):
                    continue
                minor = C[i][i][b] * C[j][j][d] - C[j][i][b] * C[i][j][d]
                assert minor == v[b] * v[d]
                count += 1
        for i, X in fields:
            DQ = sum(comm(X, C[j])[i][j] * G[j][j]
                     - comm(X, C[j])[j][i] * G[i][i] for j in N) / F(2)
            T = sum(X[i][l] * G[l][l] * v[l] for l in N)
            assert DQ == -2 * T
        # Ricci contraction of the ordered plaquette product in (P).
        # Both sides are polynomials of degree 2 in v and linear in J.
        ric = mat(lambda j, l: sum(comm(C[i], C[j])[i][l] for i in N))
        norm2 = sum(G[i][i] * v[i]**2 for i in N)
        assert ric == mat(lambda j, l: 2*(v[j]*v[l]-norm2*G[j][l]))
        z = vec(lambda i: 4*G[i][i]*v[i])
        for J in BASIS:
            trace = sum(J[i][i] for i in N)
            tf = add(J, I, -F(trace, 4))
            correction = 2*sum(ric[j][l]*tf[j][l]*G[l][l] for j, l in IJ)
            xs = [comm(C[i], J) for i in N]
            direct = F(sum((xs[i][i][l]-xs[l][i][i])*z[l] for i, l in IJ), 4)
            assert correction == direct
    print("local subtraction   10 quadratic directions x 16 matrix probes")
    print(f"polar rank=24       DQ(C(v))=-2 T.G^-1.v   minors={count}")


def cayley(h):
    # A_12=1, A_21=-1. S(h)=(I-hA/2)^(-1)(I+hA/2).
    a = h / F(2)
    c, s = (1 - a*a) / (1 + a*a), 2*a / (1 + a*a)
    return ((1, 0, 0, 0), (0, c, s, 0), (0, -s, c, 0), (0, 0, 0, 1))


def parity(h):
    # Signed derivatives of all loops with arbitrary per-edge dM.
    # Even and odd origins suffice by period translations. In the derivative
    # of the full price d(fH^-1),dZ disappear because Q=I and s=0.
    count = 0
    for meter in (0, 15):
        R = [I, I] if meter == 0 else [cayley(h), cayley(-h)]
        assert mul(*R) == I and mul(*R[::-1]) == I
        weights = {(p, i): [[0]*4 for _ in N] for p in range(2) for i in N}
        for x, (i, l), (s, t) in product(range(2), PAIRS, SIGNS):
            edges = word(i, l, s, t)
            z = (1 - 2*x, 0, 0, 0) if meter == 0 else (0,) * 4
            # Prefix transport to the start and suffix transport and shift.
            suffix, offset = [None] * 5, [None] * 5
            suffix[4], offset[4] = I, (0,) * 4
            for k in reversed(N):
                axis, sign = edges[k]
                A = R[(x+k) % 2]
                suffix[k] = mul(A, suffix[k+1])
                step = vec(lambda r: F(sign*(I[r][axis] + A[r][axis]), 2))
                offset[k] = plus(step, mv(A, offset[k+1]))
            assert suffix[0] == I and offset[0] == (0,) * 4
            prefix = I
            for k, (axis, sign) in enumerate(edges):
                p = (x+k) % 2
                owner = p if sign == 1 else 1-p
                # For a negative edge d(M^-1)=-M^-1 dM M^-1.
                left = prefix if sign == 1 else mul(prefix, R[p])
                right = suffix[k+1]
                v = plus(offset[k+1], I[axis], F(sign, 2))
                if sign == -1:
                    right, v = mul(R[p], right), mv(R[p], v)
                for a, b in IJ:
                    # Coefficient of dM_ab in [dQ G^-1 + h d(s/h) Z^t]^-.
                    def term(r, c):
                        return left[r][a] * (right[b][c]*G[c][c] + h*v[b]*z[c])
                    weights[owner, axis][a][b] += s*t*sign*(term(i, l)-term(l, i))
                prefix = mul(prefix, R[p])
        for rows in weights.values():
            assert all(x == 0 for row in rows for x in row)
            count += 16
    assert abs((cayley(h)[1][2] - cayley(-h)[1][2])/h) > 1
    print(f"parity h={h}       Q=I   s=0   zero derivative entries={count}")


def issued():
    """Extra check using the repository's original finite register."""
    from math import isqrt
    from pathlib import Path

    folder = Path(__file__).resolve().parents[4] / "d0_gr_2026-11-18"
    sys.path.insert(0, str(folder / "followups" / "2026-12-18"))
    import check_gr_execution as old

    assert old.scene.old.bases[3].astype(int).tolist() == [
        [0, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 0]]
    markers = old.late_marker_table()
    for n, parity0 in product((64, 256), (0, 1)):
        m, scale = n**6, n**12 * isqrt(n)

        def read(x):
            # Read nodes at even coordinates, positive K at half-steps.
            # floor(sum(x)/2) recovers the parity of the initial node.
            sign = (-1)**((parity0 + sum(x)//2) % 2)
            v = [0]*74
            for i in (0, 5, 10, 15, 64, 65):
                v[i] = m
            v[66] = sign*m
            for i in N:
                v[40+6*i+3] = -sign*(m//n)
            return tuple(v)

        out = old.issued_differences(n, read, markers, widths=(m, scale))
        slots = 16 * 192 * 3 * (16 * scale)**3 * (n//16)**4
        gain = 32 * (2 * scale)**4 // n**8
        assert F(slots, gain) == F(9, 8*isqrt(n))
        assert len(out) == 74 and all(len(pair) == 2 for pair in out)
        peaks = [max(abs(int(row[c])) for row in out) for c in (0, 1)]
        assert max(peaks) <= slots
        print(f"issued n={n} parity={parity0}  148 pass  "
              f"peak/slots=({F(peaks[0], slots)}, {F(peaks[1], slots)})")
        if parity0 == 0:
            def constant_start(x):
                v = list(read(x))
                v[66] = m
                return tuple(v)

            changed = old.issued_differences(n, constant_start, markers, widths=(m, scale))
            failures = [[i for i, row in enumerate(changed) if abs(int(row[c])) > slots]
                        for c in (0, 1)]
            assert failures == [[22, 29, 36]] * 2, failures
            print(f"issued n={n} constant y0  fail both signs {failures[0]}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run without -O")
    if sys.argv[1:] == ["--issued"]:
        issued()
        raise SystemExit(0)
    if len(sys.argv) > 1:
        raise SystemExit("usage: check_covariance.py [--issued]")
    polar()
    shifts()
    double()
    parity(F(1, 4))
    parity(F(1, 16))
