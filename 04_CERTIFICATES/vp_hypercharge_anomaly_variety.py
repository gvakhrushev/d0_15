#!/usr/bin/env python3
"""D0-HYPERCHARGE-ANOMALY-VARIETY-2DIM-001.

Verify the rank and two independent solutions in Lean, then check the
mixed cubic terms separately over Q. This proves containment of a plane.
"""

from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("Run this certificate with assertions enabled")


def det3(M):
    """Exact determinant of a 3x3 matrix of Fractions (Sarrus)."""
    a, b, c = M[0]
    d, e, f = M[1]
    g, h, i = M[2]
    return (a * (e * i - f * h)
            - b * (d * i - f * g)
            + c * (d * h - e * g))


def rank_exact(rows):
    """Exact rank over Q of a list of row-vectors (Fraction entries), via Gaussian
    elimination with rational pivots. No floating point.
    """
    M = [list(r) for r in rows]
    nrows = len(M)
    ncols = len(M[0]) if nrows else 0
    rank = 0
    pivot_col = 0
    for col in range(ncols):
        piv = None
        for r in range(rank, nrows):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        pv = M[rank][col]
        M[rank] = [x / pv for x in M[rank]]
        for r in range(nrows):
            if r != rank and M[r][col] != 0:
                factor = M[r][col]
                M[r] = [x - factor * y for x, y in zip(M[r], M[rank])]
        rank += 1
        if rank == nrows:
            break
    return rank


def grav(row, mult):
    return sum(m * x for m, x in zip(mult, row))


def su2(row):
    # row [3,0,0,1,0,0] . X
    return 3 * row[0] + row[3]


def su3(row):
    # row [2,1,1,0,0,0] . X
    return 2 * row[0] + row[1] + row[2]


def cubic(row, mult):
    return sum(m * x ** 3 for m, x in zip(mult, row))


def main() -> int:
    # field multiplicities (colour x doublet)
    mult = [F(6), F(3), F(3), F(2), F(1), F(1)]

    # ---- (a) linear anomaly matrix has rank 3 => 3-dim solution space ------------
    A = [
        [F(6), F(3), F(3), F(2), F(1), F(1)],   # grav
        [F(3), F(0), F(0), F(1), F(0), F(0)],   # su2  (doublets: q x3 colour, l x1)
        [F(2), F(1), F(1), F(0), F(0), F(0)],   # su3  (triplets: q x2 doublet, u^c, d^c)
    ]
    rankA = rank_exact(A)
    assert rankA == 3, f"rank(A)={rankA} != 3"
    ncols = len(A[0])
    soln_dim = ncols - rankA
    assert soln_dim == 3, f"solution-space dim {soln_dim} != 3"

    # explicit invertible 3x3 minor on columns {0,1,4} (det = 3 != 0)
    cols = (0, 1, 4)
    minor = [[A[r][c] for c in cols] for r in range(3)]
    dmin = det3(minor)
    assert dmin == F(3), f"minor det on cols {cols} = {dmin} != 3"
    assert dmin != 0
    print(f"PASS_LINEAR_RANK3 rank(A)={rankA} (3x6 anomaly matrix; minor cols {cols} "
          f"det={dmin}!=0); linear solution space dim = 6-{rankA} = {soln_dim}.")

    # sanity: rank cannot exceed the number of rows
    assert rankA <= 3

    # ---- (b) two independent anomaly-free rows: Y and B-L ------------------------
    Y = [F(1, 6), F(-2, 3), F(1, 3), F(-1, 2), F(1), F(0)]
    BL = [F(1, 3), F(-1, 3), F(-1, 3), F(-1), F(1), F(1)]

    for name, row in (("Y", Y), ("B-L", BL)):
        g = grav(row, mult)
        s2 = su2(row)
        s3 = su3(row)
        cu = cubic(row, mult)
        assert g == 0, f"{name} grav={g} != 0"
        assert s2 == 0, f"{name} su2={s2} != 0"
        assert s3 == 0, f"{name} su3={s3} != 0"
        assert cu == 0, f"{name} cubic={cu} != 0"
    print("PASS_BOTH_ANOMALY_FREE Y and B-L each satisfy grav=su2=su3=0 (linear) AND "
          "cubic U(1)^3 = 0.")

    # independence of Y and B-L (exact)
    r2 = rank_exact([Y, BL])
    assert r2 == 2, f"Y and B-L not independent (rank {r2})"
    c_quark = Y[0] / BL[0]      # 1/2
    c_singlet = Y[4] / BL[4]    # 1
    assert c_quark != c_singlet, "Y is a scalar multiple of B-L (should not be)"
    print(f"PASS_TWO_INDEPENDENT Y and B-L are Q-linearly independent (rank {r2}); "
          f"c_quark={c_quark} != c_singlet={c_singlet}, so Y is not a multiple of B-L.")

    # ---- (c) joint anomaly-free set contains a 2-dim span -> row not forced ------
    # Vanishing on two vectors alone does not imply vanishing on their span.
    # The mixed coefficients of C(aY+bX) are 3 sum m_i Y_i^2 X_i and vice versa.
    def mixed(u, v):
        return 3 * sum(m * x**2 * y for m, x, y in zip(mult, u, v))

    assert mixed(Y, BL) == mixed(BL, Y) == 0
    assert BL[5] == 1 and Y[5] == 0, "neutrality is an extra condition"
    # Exchanging u^c and d^c preserves the individual anomalies but can spoil the span.
    swap = Y[:]
    swap[1], swap[2] = Y[2], Y[1]
    assert grav(swap, mult) == su2(swap) == su3(swap) == cubic(swap, mult) == 0
    assert mixed(Y, swap) != 0 and cubic([y+s for y, s in zip(Y, swap)], mult) != 0
    print("PASS_SPAN_IS_ANOMALY_FREE both mixed terms vanish for Y and B-L.")
    print("The swapped row is anomaly-free but its sum with Y fails the cubic.")
    print("PASS_VP_HYPERCHARGE_ANOMALY_VARIETY six-field non-uniqueness")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
