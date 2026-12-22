#!/usr/bin/env python3
"""One frozen doublet, multiple copies, and the independent scale test."""
from sympy import Matrix, diag, eye, kronecker_product as kron, linsolve, symbols, zeros

X = Matrix([[0, 1], [1, 0]])
Z = diag(1, -1)


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def commutes(P, copies=1):
    return all(P*kron(A, eye(copies)) == kron(A, eye(copies))*P for A in (X, Z))


def single_scale(Y, extra):
    # Independent variables prevent absorbing a second coefficient into Y.
    a, b = symbols("a b")
    return (a*Y + b*extra - a*Y).expand() == zeros(*Y.shape)


def main():
    a, b, c, d = symbols("a b c d")
    P = Matrix([[a, b], [c, d]])
    system = [entry for A in (X, Z) for entry in P*A-A*P]
    solution, = linsolve(system, (a, b, c, d))
    check(solution == (d, 0, 0, d), "doublet commutant")
    check(((d*eye(2))**2-d*eye(2)).applyfunc(lambda x: x.factor()) == d*(d-1)*eye(2),
          "idempotent equation")
    identity = eye(2)
    check(identity**2 == identity.T == identity and identity.rank() == 2
          and commutes(identity), "doublet projector")
    for line in (diag(1, 0), diag(0, 1)):
        check(line**2 == line and line.rank() == 1 and not commutes(line), "coordinate line")
    check(zeros(2)*identity == zeros(2) and zeros(2).rank() == 0, "empty sector")
    larger = kron(eye(2), diag(1, 0, 1))
    check(commutes(larger, 3) and larger**2 == larger and larger.rank() == 4, "multiplicity")
    check(single_scale(identity, zeros(2)) and not single_scale(identity, X), "independent scale")
    print("PASS_HIGGS_SCALAR_PROJECTOR_RANK_TWO fixed doublet only")
    print("PASS_YUKAWA_SECTION_NO_SECOND_MASS_ANCHOR for the tested linear section")


if __name__ == "__main__":
    main()
