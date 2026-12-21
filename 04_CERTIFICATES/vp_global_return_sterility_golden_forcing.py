"""First two toral returns. Compare LefschetzZoneExclusion.unit_returns_iff."""
from itertools import product


def det_minus_i(tr, d):
    return 1 - tr + d


def det_plus_i(tr, d):
    return 1 + tr + d


def det_sq_minus_i(tr, d):
    return det_minus_i(tr, d) * det_plus_i(tr, d)


def main():
    # Both factors have absolute value one. Solve for trace and determinant
    # by sum and difference. This exhausts the integers without a trace bound.
    pairs = {((v-u)//2, (u+v)//2-1) for u, v in product((-1, 1), repeat=2)}
    if pairs != {(-1, -1), (1, -1), (0, 0), (0, -2)}:
        raise ArithmeticError(pairs)
    admissible = {(t, d) for t, d in pairs if abs(d) == 1}
    hits = {(t, d) for d in (-1, 1) for t in range(-10000, 10001)
            if abs(det_minus_i(t, d)) == abs(det_sq_minus_i(t, d)) == 1}
    if admissible != hits or hits != {(-1, -1), (1, -1)}:
        raise ArithmeticError("unimodular restriction")
    # Cat map, shear (singular return matrix), quarter-turn.
    for t, pair in ((3, (1, 5)), (2, (0, 0)), (0, (2, 4))):
        if (abs(det_minus_i(t, 1)), abs(det_sq_minus_i(t, 1))) != pair:
            raise ArithmeticError(t)
    print("PASS unimodular solutions (trace,det) = (+/-1,-1)")
    print("PASS dropping unimodularity admits (0,0) and (0,-2)")


if __name__ == "__main__":
    main()
