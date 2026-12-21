#!/usr/bin/env python3
"""Direct checks of the paired-edge reduction in Book 02 §02.18.4.

D0.Integration.V15.Feshbach.bartholdi proves the polynomial identity.
Here the two sides use independent determinants at the registered rational
and split-prime points. The 6-type and 3-zone quotient polynomials are
compared coefficient by coefficient for a free reversal weight.
"""
from fractions import Fraction as F
from itertools import product

import numpy as np
import sympy as sp

from scene_history import backtrack_R, check, endpoints, hashimoto, tripartite

try:
    from flint import nmod_mat
except ImportError:
    nmod_mat = None

SIZES = (9, 11, 13)
PRIMES = (1_000_000_007, 998_244_353, 1_000_000_009)
SPLIT_PRIMES = (1_000_000_009, 1_000_000_021, 1_000_000_181,
                1_000_000_241, 1_000_000_271, 1_000_000_289)


def det_mod(matrix, q):
    """Compute the full determinant. Products of residues here fit int64."""
    a = np.asarray(matrix, dtype=np.int64) % q
    if nmod_mat is not None:
        return int(nmod_mat(a.tolist(), q).det())
    # Portable elimination for a minimal NumPy/SymPy installation.
    d = 1
    for i in range(len(a)):
        rows = np.flatnonzero(a[i:, i]) + i
        if not len(rows):
            return 0
        j = rows[0]
        if j != i:
            a[[i, j]] = a[[j, i]]
            d = -d
        pivot = int(a[i, i])
        d = d * pivot % q
        rows = np.flatnonzero(a[i+1:, i]) + i+1
        factors = a[rows, i] * pow(pivot, -1, q) % q
        a[rows, i+1:] = (a[rows, i+1:] - np.outer(factors, a[i, i+1:])) % q
    return d


def residue(x, q):
    return int(x.numerator) * pow(int(x.denominator), -1, q) % q


def edge_det(B, J, u, t, q):
    # Also evaluates the full walk convention by sending (B+J, t-1).
    matrix = (B + residue(t, q) * J) % q
    return det_mod(np.eye(len(B), dtype=np.int64) - residue(u, q) * matrix, q)


def vertex_det(A, D, u, h, q):
    u, h = residue(u, q), residue(h, q)
    I = np.eye(len(A), dtype=np.int64)
    return det_mod(I - u*A + (h*u*u % q) * ((D - h*I) % q), q)


def rhs(A, D, u, h, q, exponent):
    factor = 1 - (residue(h, q) * residue(u, q))**2
    return pow(factor, exponent, q) * vertex_det(A, D, u, h, q) % q


def quotient(matrix, labels):
    """Intertwining test on every row, separately for each coefficient."""
    names = sorted(set(labels))
    lift = np.eye(len(names), dtype=np.int64)[[names.index(x) for x in labels]]
    sums = matrix @ lift
    reduced = sums[[labels.index(x) for x in names]]
    check(np.array_equal(sums, lift @ reduced), "partition is not equitable")
    return sp.Matrix(reduced)


def quotients(A, D, zone, arcs, B, J):
    u, t, phi = sp.symbols("u t phi")
    h = 1-t
    a, d = quotient(A, zone), quotient(D, zone)
    check(a.charpoly().all_coeffs() == [1, 0, -359, -2574], "adjacency cubic")
    check(list(d.diagonal()) == [24, 22, 20], "zone degrees")
    types = [(zone[v], zone[w]) for v, w in arcs]
    q6 = quotient(B, types) + t*quotient(J, types)
    zone_matrix = sp.eye(3) - u*a + h*u**2*(d - h*sp.eye(3))
    vertex = sp.Poly(zone_matrix.det(), u, t)
    edge = sp.Poly.from_list(list(reversed(q6.charpoly().all_coeffs())), u, domain=sp.ZZ[t])
    check(edge.as_expr().expand() == vertex.as_expr(), "free-weight 6-type reduction")
    check(vertex.coeff_monomial(u**3) == -2574, "triangle coefficient")

    # Work in Z[phi,u] modulo phi²−phi−1. Each zero-sum zone contributes
    # its diagonal factor once per dimension, also at the golden weight.
    modulus = sp.Poly(phi**2 - phi - 1, phi, u)

    def reduce(expr):
        return sp.Poly(expr, phi, u).rem(modulus)

    p = phi - 1
    check(all(reduce(x).is_zero for x in (1-p-p**2, phi*p-1, p**4-(1-p)**2)),
          "golden identities")
    print("PASS_GOLDEN_CLOSURE_1_MINUS_t_EQUALS_t_SQUARED_EXACT")
    poly = reduce(vertex.as_expr().subs(t, p))
    print("Golden det(I−u Q₆) =", sp.collect(poly.as_expr(), u))
    for n, value in zip(SIZES, d.diagonal()):
        factor = reduce(1 + p**2*(value - p**2)*u**2)
        poly = (poly * factor**(n-1)).rem(modulus)
    check(poly.degree(u) == 66 and poly.degree(phi) <= 1, "golden vertex degree")
    print("Golden P coefficients at 0,2,3,4:", [poly.as_expr().coeff(u, i) for i in (0, 2, 3, 4)])
    return poly


def rational_checks(A, D, B, J, full, exponent):
    dictionary = [(F(1, 3), 0), (F(1, 5), F(2, 7)), (F(-2, 5), 1), (F(2, 9), F(3, 5))]
    for (u, t), q in product(dictionary, PRIMES):
        check(edge_det(full, J, u, t-1, q) == edge_det(B, J, u, t, q), (u, t, q))
    print("PASS_SOURCING_DICTIONARY_PUBLISHED_EQUALS_BRIEF")

    ihara = [F(1, 3), F(1, 7), F(-2, 5), F(2, 9), F(3, 11)]
    walks = [F(1, 5), F(-2, 7), F(3, 8)]
    interior = [(F(1, 4), F(3, 5)), (F(-1, 6), F(2, 7)), (F(2, 11), F(4, 9))]
    fake = F(3, 5)
    check(1 - fake != fake**2, "3/5 passed the golden condition")
    # The last two cases give singular flip blocks, where division is invalid.
    points = ([(u, 0) for u in ihara] + [(u, 1) for u in walks] + interior
              + [(F(1, 6), fake), (F(-2, 7), fake), (2, F(1, 2)), (-2, F(1, 2))])
    I = np.eye(len(A), dtype=np.int64)
    for (u, t), q in product(points, PRIMES):
        value = edge_det(B, J, u, t, q)
        check(value == rhs(A, D, u, 1-t, q, exponent), (u, t, q))
        x = residue(u, q)
        if t == 0:
            small = det_mod(I - x*A + (x*x % q)*(D-I), q)
            check(value == pow(1-x*x, exponent, q)*small % q, ("Ihara", u, q))
        if t == 1:
            check(value == det_mod(I-x*A, q), ("all walks", u, q))
    print("PASS_BARTHOLDI_TWO_VARIABLE_IDENTITY_EXACT_MODULAR")
    print("PASS_T0_LEG_REPRODUCES_W1_IHARA_BASS")
    print("PASS_T1_DEGENERATION_TO_DET_I_MINUS_uA")
    print("FAIL_NONGOLDEN_STRUCTURE_WHILE_GENERIC_PASSES")


def golden_checks(A, D, B, J, exponent, poly):
    for q in SPLIT_PRIMES:
        roots = sp.sqrt_mod(5, q, all_roots=True)
        check(len(roots) == 2, ("split prime", q))
        for root in roots:
            phi = (1+int(root))*pow(2, -1, q) % q
            p = phi-1
            h = p*p % q
            check((phi*phi-phi-1) % q == 0 and h == (1-p) % q, ("embedding", phi, q))
            for u in (F(1, 4), F(1, 6), F(-2, 7), F(3, 10)):
                check(edge_det(B, J, u, p, q) == rhs(A, D, u, h, q, exponent), (u, phi, q))
            for u in (F(1, 4), F(2, 7), F(-3, 5)):
                value = sum(int(c)*phi**a*pow(residue(u, q), b, q) for (a, b), c in poly.terms())
                check(value % q == vertex_det(A, D, u, h, q), ("compression", u, phi, q))
    print("PASS_GOLDEN_SPECIALIZATION_EXACT_QPHI_SPLIT_PRIME")


def controls(A, D, B, J, exponent):
    wrong = J.copy()
    wrong[[0, 1]] = wrong[[1, 0]]
    for u, t in ((F(1, 4), F(3, 5)), (F(1, 5), F(2, 7))):
        for q in PRIMES:
            check(edge_det(B, wrong, u, t, q) != rhs(A, D, u, 1-t, q, exponent),
                  ("accepted a corrupted reversal", u, t, q))
    print("FAIL_CORRUPTED_R_BREAKS_IDENTITY")
    u, t = F(1, 4), F(3, 5)
    for q in PRIMES:
        value = edge_det(B, J, u, t, q)
        for bad in (exponent-1, exponent+1):
            check(value != rhs(A, D, u, 1-t, q, bad), ("wrong exponent", bad, q))
    print("FAIL_WRONG_EXPONENT_BREAKS_IDENTITY")

    a, degree, _, arcs = tripartite((9, 11, 15))
    a, d = np.asarray(a), np.diag(degree)
    m = len(arcs)//2
    check((m, sum(degree), sum(x*x for x in degree), len(arcs)) != (359, 718, 15708, 718),
          "accepted a different scene")
    b, j = hashimoto(arcs), backtrack_R(arcs)
    u, t = F(1, 5), F(2, 7)
    for q in PRIMES:
        value = edge_det(b, j, u, t, q)
        check(value == rhs(a, d, u, 1-t, q, m-len(a)), ("changed scene", q))
        check(value != rhs(a, d, u, 1-t, q, exponent), ("scene exponent", q))
    print("FAIL_K91115_INVARIANTS_AND_EXPONENT_DIFFER")


def main():
    check(all(sp.isprime(q) and q*q < 2**63 for q in PRIMES + SPLIT_PRIMES), "prime range")
    A, degree, zone, arcs = tripartite(SIZES)
    A, D = np.asarray(A), np.diag(degree)
    n, m = len(A), len(arcs)//2
    B, J, full = hashimoto(arcs), backtrack_R(arcs), hashimoto(arcs, backtracking=True)
    check((n, m, len(arcs), sum(x*x for x in degree)) == (33, 359, 718, 15708), "counts")
    check(sp.Matrix(A).rank() == 3 and B.shape == J.shape == (718, 718), "dimensions")
    check(np.array_equal(J, J.T) and (J.sum(axis=0) == 1).all() and not J.diagonal().any()
          and np.array_equal(J @ J, np.eye(2*m, dtype=int)), "paired reversal")
    forward = [i for i, (v, w) in enumerate(arcs) if v < w]
    check(len(forward) == m and not J[np.ix_(forward, forward)].any(), "orientation halves")
    S, T = endpoints(arcs, n)
    check(np.array_equal(S @ J, T) and np.array_equal(full, T.T @ S)
          and np.array_equal(B + J, full), "paired-edge hypotheses")
    check(np.array_equal(S @ T.T, A) and np.array_equal(T @ T.T, D), "vertex products")
    print("PASS_SCENE_INVARIANTS_AND_R_INVOLUTION")
    poly = quotients(A, D, zone, arcs, B, J)
    rational_checks(A, D, B, J, full, m-n)
    golden_checks(A, D, B, J, m-n, poly)
    controls(A, D, B, J, m-n)
    print("RESULT: PASS")


if __name__ == "__main__":
    main()
