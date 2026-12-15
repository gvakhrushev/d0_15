"""Exact finite zero tests for a common CP insertion on a d-dimensional cut.

The nominal suffix rows need not be an orthogonal measurement. Each is a
separate all-ones test. Zeros hold for every Kraus operator individually,
since the observed mass is a sum of squared moduli. The field ranks below
also hold over C. No trace preservation or absolute output scale is inferred.
"""
from itertools import product

import sympy as sp
from sympy.polys.matrices import DomainMatrix as DM


def need(test, label):
    if not test:
        raise ArithmeticError(label)


field = sp.QQ.algebraic_field(sp.sqrt((sp.sqrt(5)-1)/2))
a = field.unit
p = a*a
G = DM([[a, -p], [p, a]], (2, 2), field)
I = DM.eye(2, field).to_dense()


def tensor(gates):
    out = [[field.one]]
    for gate in gates:
        out = [[u*v for u in row for v in local]
               for row in out for local in gate.to_list()]
    return DM(out, (len(out), len(out)), field)


def full(M):
    return all(t != field.zero for row in M.to_list() for t in row)


def diagonal(column):
    return DM.diag([r[0] for r in column.to_list()], field).to_dense()


def check(n):
    d = 2**n
    eye = DM.eye(d, field).to_dense()
    birth = tensor([G]*n)
    e = birth.transpose()*birth[:, 0]
    need((e-eye[:, 0]).is_zero_matrix, "undo the births")
    words = list(product((0, 1), repeat=n))
    preps = [tensor(G if b else I for b in S)*e for S in words]
    tests = [tensor(I if b else G.transpose() for b in S)[d-1, :] for S in words]
    X = preps[0].hstack(*preps[1:])
    R = tests[0].vstack(*tests[1:])
    diag = DM.diag([(-p)**(n-sum(S))*p**sum(S) for S in words], field).to_dense()
    shift = birth*birth
    need((shift.transpose()*shift-eye).is_zero_matrix, "unitary shift")

    # In each frame R X is nonsingular diagonal. Thus R K X diagonal
    # forces K = X diag(lambda) X^-1. This leaves d complex parameters.
    for U in (eye, shift):
        basis, rows = U*X, R*U.transpose()
        need((rows*basis-diag).is_zero_matrix and diag.rank() == d, "dual tests")
        shifted, suffix = shift*basis, rows*shift.transpose()
        need((suffix*shifted-diag).is_zero_matrix, "inverse-shift suffixes")
        need(full(rows*shifted) and full(suffix*basis), "cross-frame positivity")
        y = shifted[:, 0]
        coeff = basis.inv()*y
        need(full(coeff), "extra ray has no missing coordinate")

        # All shifted suffixes except S=empty must give zero on K y.
        # Equivalently undo the preparation of y and reject outside 0^n.
        # Each test family alone suffices. The equations below act on lambda.
        for reject in (suffix[1:, :], (shift*U).transpose()[1:, :]):
            equations = reject*basis*diagonal(coeff)
            need((reject*y).is_zero_matrix, "extra ray accepted")
            need(equations.rank() == d-1, "one remaining scalar")
            need((equations*DM.ones((d, 1), field)).is_zero_matrix, "identity line")
            need(equations[1:, :].rank() == d-2, "dropping a zero loses rigidity")

        # Hostile control without the extra zeros. Kraus operators
        # x_i r_i / d form a trace-nonincreasing CP map since each column
        # and row has unit norm. It passes the first frame and all positive
        # tests on y, yet produces a full-rank mixture from y.
        kraus = [(basis[:, i]*rows[i, :])*field.convert(sp.Rational(1, d))
                 for i in range(d)]
        for i, K in enumerate(kraus):
            mask = eye[:, i]*eye[i, :]
            expected = (diag*mask*diag)*field.convert(sp.Rational(1, d))
            need((rows*K*basis-expected).is_zero_matrix, "old zero pattern")
        images = [K*y for K in kraus]
        outputs = images[0].hstack(*images[1:])
        need((rows*outputs).rank() == d, "all old tests positive on y")
        need((suffix[1:, :]*outputs).rank() == d-1, "shifted zeros violated")
    print(f"n={n} d={d} both frames: Kraus dimensions {d*d} -> {d} -> 1")


if __name__ == "__main__":
    for size in (2, 3):
        check(size)
