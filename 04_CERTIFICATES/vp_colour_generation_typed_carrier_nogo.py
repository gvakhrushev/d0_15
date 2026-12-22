#!/usr/bin/env python3
"""D0-COLOUR-GENERATION-TYPED-CARRIER-NOGO-001. Two finite commutants."""
from sympy import Matrix, diag, eye, kronecker_product

from vp_omega8_center_collapse import Q8, qmul


def commutant_dim(mats):
    """Exact nullity of X M − M X in row-major coordinates.

    Integer matrices have the same rank over the rationals and the complex
    numbers. No numerical rank tolerance is needed.
    """
    n = mats[0].rows
    identity = eye(n)
    equations = Matrix.vstack(*(
        kronecker_product(identity, m.T) - kronecker_product(m, identity)
        for m in mats
    ))
    return n*n - equations.to_DM().rank()


def q8_left_regular():
    return [Matrix(8, 8, lambda i, j: int(Q8[i] == qmul(g, Q8[j]))) for g in Q8]


def main():
    frames = [eye(3), diag(24, 22, 20), diag(24, 24, 20)]
    dims = [commutant_dim([d]) for d in frames]
    if dims != [9, 3, 5]:
        raise ValueError(("scalar, simple and repeated degree frames", dims))
    left = q8_left_regular()
    if len(set(Q8)) != 8 or any(m.T*m != eye(8) for m in left):
        raise ValueError("left translations must be permutations")
    if any(left[i]*left[j] != left[Q8.index(qmul(a, b))]
           for i, a in enumerate(Q8) for j, b in enumerate(Q8)):
        raise ValueError("left action")
    dim = commutant_dim(left)
    if dim != 8 or dim >= dims[0]:
        raise ValueError(("left regular commutant", dim))
    # A simple diagonal forces X diagonal. A connected path then equates all entries.
    path = Matrix(8, 8, lambda i, j: int(abs(int(i) - int(j)) <= 1))
    if commutant_dim([diag(*range(1, 9)), path]) != 1:
        raise ValueError("scalar control")
    print("Zone degrees give dimensions 9, 3, 5. The Q8 commutant has dimension 8.")
    print("These two carriers alone do not supply a commuting copy of M3(C).")
    print("PASS_COLOUR_GENERATION_TYPED_CARRIER_NOGO")


if __name__ == "__main__":
    main()
