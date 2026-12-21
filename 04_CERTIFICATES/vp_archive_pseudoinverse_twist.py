#!/usr/bin/env python3
"""Integer cross-products for the real oriented operator in Book 06.

P is spatial averaging on each of 16 labels. D+ is obtained independently
from scalar cycle projectors. At L=2,3 a direction has only one nonzero
eigenvalue. Do not extrapolate this construction to longer cycles.
"""

from functools import reduce
from itertools import product

import numpy as np
from scipy import sparse

from vp_archive_car_dirac_square import identity, operators, require, tensor
from vp_archive_car_relations import FOCK_DIM, ROLES, construct_annihilation_matrix


def inverse_numerator(side, hodge):
    lam = {2: 16, 3: 27}[side]
    # p/L is constant, q/L is mean free. k such factors give eigenvalue k*lam.
    p = sparse.csr_matrix(np.ones((side, side), dtype=np.int64))
    q = side * identity(side) - p
    sectors = product((p, q), repeat=len(ROLES))
    uniform = reduce(tensor, next(sectors))
    green = 0 * uniform
    for factors in sectors:
        k = sum(term is q for term in factors)
        green += (12 // k) * reduce(tensor, factors)
    denom = 12 * lam * uniform.shape[0]
    fibre = identity(FOCK_DIM)
    return tensor(uniform, fibre), tensor(green, fibre) @ hodge, denom


def diagonal(v):
    return sparse.diags(v, dtype=np.int64, format="csr")


def local_gradient(f, shifts, side):
    # Keep the evaluation site fixed even when differencing the observable.
    result = 0 * identity(len(f) * FOCK_DIM)
    for r, shift in zip(ROLES, shifts):
        c = sparse.csr_matrix(construct_annihilation_matrix(r), dtype=np.int64)
        result += tensor(diagonal(side * (shift @ f - f)), c.T)
        result += tensor(diagonal(side * (shift.T @ f - f)), c)
    return result


def square(v):
    return sum(int(z) ** 2 for z in v)


def check(side):
    sites, shifts, d, lap, hop, _, _ = operators(side)
    m = len(sites)
    p, dp, den = inverse_numerator(side, d)
    unit = identity(m * FOCK_DIM)
    target = den * unit - (den // m) * p
    require((d @ d - tensor(lap, identity(FOCK_DIM))).count_nonzero() == 0, "D²")
    require((p @ p - m * p).count_nonzero() == (p - p.T).count_nonzero() == 0, "P")
    require((d @ p).count_nonzero() == (dp @ p).count_nonzero() == 0, "zero modes")
    require((dp - dp.T).count_nonzero() == 0, "D+ adjoint")
    require((d @ dp - target).count_nonzero() == (dp @ d - target).count_nonzero() == 0, "D+")
    require((dp @ d - den * unit).count_nonzero() > 0, "lost P")
    require((hop @ p).count_nonzero() > 0, "wrong Dirac operator")

    f = np.array([int(x[0] == 0) for x in sites], dtype=np.int64)
    pi = tensor(diagonal(f), identity(FOCK_DIM))
    g = local_gradient(f, shifts, side)
    comm = d @ pi - pi @ d
    e = comm - g
    require(e.count_nonzero() and (comm @ p).count_nonzero(), "trivial test")
    require((e @ p).count_nonzero() == 0, "EP")
    correction = e @ dp
    rho = den * pi + correction
    require((den * (d @ pi - g) - rho @ d).count_nonzero() == 0, "twisted identity")

    # Lean supplies the all-input bound. Here test one vector and disprove
    # multiplicativity on an indicator. For these two levels den < 27000,
    # row sums abs(D) <= 24, abs(E) <= 6, abs(D+ numerator) <=
    # 24 * 15 * 12 * 4^4. Two applications fit in int64 for |u| <= 1.
    u = np.arange(unit.shape[0], dtype=np.int64) % 3 - 1
    K = max(int(abs(shift @ f - f).max()) * side for shift in shifts)
    require(side**2 * square(correction @ u) <= (2 * K * den)**2 * square(u), "bound")
    v = rho @ u
    require(np.any(rho @ v != den * v), "missing nonmultiplicativity witness")
    print(f"L={side}  dimension={unit.shape[0]}  denominator={den}  rho(f)^2 != rho(f)")


if __name__ == "__main__":
    for length in (2, 3):
        check(length)
    print("PASS")
