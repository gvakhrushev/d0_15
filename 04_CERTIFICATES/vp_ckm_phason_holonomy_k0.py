#!/usr/bin/env python3
"""Check the finite transport in D0.Matter.CKMPhasonHolonomy.

The shell commutator and the rational orthogonal transport are separate inputs.
Neither the K-class nor a physical CP phase follows from these finite checks.
"""
import sympy as sp


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)


def run_certificate():
    adjacency = sp.Matrix([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
    a = sp.Symbol("a", real=True)
    radius = sp.diag(1, (1+a)/2, a)
    comm = adjacency*radius - radius*adjacency
    check(comm[0, 1] == (a-1)/2 and comm.T == -comm, "shell commutator")
    check(comm.subs(a, 1).is_zero_matrix, "equal radii should commute")

    # Preserve the old phase example as a domain check. eigh(i[A,D]) is invalid.
    phase = sp.diag(1, (1+sp.I)/sp.sqrt(2), sp.I)
    legacy = adjacency*phase - phase*adjacency
    check(legacy[0, 1] != 0 and legacy.trace() == 0, "trace loses the commutator")
    check((sp.I*legacy).is_hermitian is False, "legacy matrix should reject Hermitian diagonalization")

    # This matrix is the explicitly given phasonHolonomyAmplitude in the Lean file.
    U = sp.Matrix([[3, 4, 0], [-4, 3, 0], [0, 0, 5]]) / 5
    check(U*U.T == sp.eye(3) and U.det() == 1, "orthogonality")
    reverse = U.inv()
    check(reverse == U.T and reverse[0, 1] == -U[0, 1], "orientation reversal")
    response = U.multiply_elementwise(U)
    check(response[0, 0] == sp.Rational(9, 25) and response[0, 1] == sp.Rational(16, 25),
          "response needs two positive entries in row zero")
    check(response*sp.ones(3, 1) == sp.ones(3, 1), "row normalization")
    # The orientation sign does not give CP violation for a real matrix.
    quartet = U[0, 0]*U[1, 1]*sp.conjugate(U[0, 1]*U[1, 0])
    check(sp.im(quartet) == 0, "real transport has zero imaginary quartet")
    print("PASS finite shell commutator, oriented rotation and normalized non-permutation response")
    print("OPEN D0-CKM-K0-001. The finite check supplies no K-class or physical CP phase.")


if __name__ == "__main__":
    run_certificate()
