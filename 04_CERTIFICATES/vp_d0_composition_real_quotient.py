#!/usr/bin/env python3
"""D0-COMPOSITION-REAL-QUOTIENT-EQUIVALENCE-001. Two-qubit identities.

Compare the real composition in https://arxiv.org/abs/2503.17307 with the
standard complex product. The dictionary from a physical D0 network to
these vector spaces remains a separate assumption.
"""

from itertools import product

from sympy import I, Matrix, diag, eye, im, kronecker_product as kron, re, zeros

from vp_frobenius_division_3d import qmul


def check(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def state(x):
    return re(x).col_join(im(x))


def operator(x):
    r, s = re(x), im(x)
    return r.row_join(-s).col_join(s.row_join(r))


def embedding():
    """Unnormalized map from (flag, a, b) to (flag A, a, flag B, b)."""
    e = zeros(16, 8)
    for a, b in product(range(2), repeat=2):
        for i, j in product(range(2), repeat=2):
            e[8*i + 4*a + 2*j + b, 4*(i ^ j) + 2*a + b] = -1 if i == j == 1 else 1
    return e


def unit_check():
    units = [tuple(row) for row in eye(4).tolist()]
    group = {tuple(sign*x for x in u) for sign in (1, -1) for u in units}
    center = {a for a in group if all(qmul(a, b) == qmul(b, a) for b in group)}
    minus_one = (-1, 0, 0, 0)
    check({qmul(a, b) for a, b in product(group, repeat=2)} == group, "closure of Q8")
    check(center == {units[0], minus_one}, "center of Q8")
    check(all(qmul(u, u) == minus_one for u in group - center), "central square")
    check(all(qmul(u, u) == units[0] for u in center), "the unit i is not central")


def main():
    unit_check()
    e = embedding()
    j = Matrix([[0, -1], [1, 0]])
    check(j*j == -eye(2) and diag(1, -1)**2 != -eye(2), "complex structure")
    local = kron(j, eye(2))
    jj = kron(local, local)
    check(e.T*e == 2*eye(8) and e*e.T == eye(16) - jj, "normalized projection")
    check(jj*e == -e and (jj+eye(16)).rank() == 8, "shared subspace")
    check(kron(local, eye(4))*e == kron(eye(4), local)*e, "two actions must agree")
    check(kron(local, eye(4)) != kron(eye(4), local), "agreement needs restriction")

    # Real bases of M_2(C) and C^4. The identities extend by multilinearity.
    ops = [s*eye(2)[:, i]*eye(2)[k, :] for s, i, k in product((1, I), range(2), range(2))]
    states = Matrix.hstack(*(s*eye(4)[:, i] for s in (1, I) for i in range(4)))
    check(state(states) == eye(8), "state basis")
    for a, b in product(ops, repeat=2):
        op = kron(a, b)
        shared = operator(op)
        check(kron(operator(a), operator(b))*e == e*shared, "intertwining")
        left, right = operator(kron(a, eye(2))), operator(kron(eye(2), b))
        check(left*right == right*left == shared, "commuting local actions")
        check(re(states.H*op*states) == shared, "real part of each matrix element")

    # On the Bell state divided by sqrt(2), the local Z means vanish and
    # their joint mean is one even though the two operators commute.
    psi = Matrix([1, 0, 0, 1])
    z = diag(1, -1)
    means = [(psi.H*u*psi)[0]/2 for u in (kron(z, eye(2)), kron(eye(2), z), kron(z, z))]
    check(means == [0, 0, 1], "commutation does not imply factorization")
    print("PASS_D0_COMPOSITION_REAL_QUOTIENT two qubits, 64 basis pairs, shared dimension 8")


if __name__ == "__main__":
    main()
