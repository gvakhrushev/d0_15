#!/usr/bin/env python3
"""Exact tests for the canonical Fiedler/visible coupling and one countermodel."""
from fractions import Fraction as F

N = 33
zones = [0] * 9 + [1] * 11 + [2] * 13
sizes = (9, 11, 13)

def mat(rows, cols, f):
    return [[F(f(i, j)) for j in range(cols)] for i in range(rows)]

def transpose(a):
    return [list(row) for row in zip(*a)]

def add(a, b, scale=F(1)):
    return [[x + scale*y for x, y in zip(ar, br)] for ar, br in zip(a, b)]

def multiply(a, b):
    rows, middle, cols = len(a), len(b), len(b[0])
    if not a or len(a[0]) != middle:
        raise ValueError('incompatible matrix dimensions')
    out = [[F(0) for _ in range(cols)] for _ in range(rows)]
    for i in range(rows):
        for k in range(middle):
            x = a[i][k]
            if x:
                for j in range(cols):
                    if b[k][j]:
                        out[i][j] += x*b[k][j]
    return out

def inverse(a):
    n = len(a)
    if any(len(row) != n for row in a):
        raise ValueError('not square')
    aug = [row[:] + [F(i == j) for j in range(n)] for i, row in enumerate(a)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if aug[i][j]), None)
        if pivot is None:
            raise ValueError('singular')
        aug[j], aug[pivot] = aug[pivot], aug[j]
        d = aug[j][j]
        aug[j] = [x/d for x in aug[j]]
        for i in range(n):
            if i == j or not aug[i][j]:
                continue
            z = aug[i][j]
            aug[i] = [a-z*b for a, b in zip(aug[i], aug[j])]
    return [row[n:] for row in aug]

def all_zero(a):
    return all(x == 0 for row in a for x in row)

def main():
    ident = mat(N, N, lambda i,j: i == j)
    Q = mat(N, N, lambda i,j: F(1, sizes[zones[i]]) if zones[i] == zones[j] else 0)
    PF = mat(N, N, lambda i,j: (F(12,13) if i == j else F(-1,13)) if i >= 20 and j >= 20 else 0)
    L = mat(N, N, lambda i,j: 33-sizes[zones[i]] if i == j else (-1 if zones[i] != zones[j] else 0))
    V = mat(N, N, lambda i,j: i == j == 20)
    # Twelve linearly independent differences span the Fiedler eigenspace.
    Fbasis = mat(N, 12, lambda i,j: (1 if i == 20+j else (-1 if i == 32 else 0)))
    Ft = transpose(Fbasis)
    if sum(Q[i][i] for i in range(N)) != 3 or sum(PF[i][i] for i in range(N)) != 12:
        raise ValueError('unexpected ranks/traces')
    if not all_zero(multiply(Q, PF)) or not all_zero(multiply(PF, Q)):
        raise ValueError('projectors are not orthogonal')
    if multiply(L, PF) != [[20*x for x in row] for row in PF]:
        raise ValueError('Fiedler eigenvalue relation failed')
    if not all_zero(multiply(multiply(Q, L), PF)):
        raise ValueError('canonical Q L Pi_F unexpectedly couples')
    if not all_zero(multiply(multiply(PF, L), Q)):
        raise ValueError('canonical Pi_F L Q unexpectedly couples')
    if multiply(multiply(Q, V), PF)[20][20] != F(12,169):
        raise ValueError('symmetry-breaking cross-entry changed')
    # The 18-dimensional remainder is invariant in this example, so restricting
    # to the 3+12 block is legitimate for this particular K, not an added input.
    remainder = add(add(ident, Q, -1), PF, -1)
    for operator in (L, V):
        for active in (Q, PF):
            if not all_zero(multiply(multiply(remainder, operator), active)):
                raise ValueError('example couples to an omitted archive sector')
    if V[20][20] != 1 or V[21][21] != 0:
        raise ValueError('chosen potential must distinguish two same-zone vertices')
    for q in (F(1), F(20), F(40)):
        K0 = add(mat(N, N, lambda i,j: q*(i == j)), L)
        base_B = multiply(multiply(Q, K0), Fbasis)
        if not all_zero(base_B):
            raise ValueError('unperturbed Schur cross-block unexpectedly nonzero')
        for epsilon in (F(1), F(2)):
            K = add(K0, V, epsilon)
            B = multiply(multiply(Q, K), Fbasis)
            C = multiply(multiply(Ft, K), Fbasis)
            Cinv = inverse(C)
            if multiply(C, Cinv) != mat(12,12,lambda i,j: i == j):
                raise ValueError('archive block inverse check failed')
            correction = multiply(multiply(B, Cinv), transpose(B))
            expected = 12*epsilon**2 / (169*(13*(q+20) + 12*epsilon))
            if correction[20][20] != expected or expected <= 0:
                raise ValueError('rank-one Schur correction mismatch')
            print(f'q={q}, epsilon={epsilon}: offdiag={(multiply(multiply(Q,K),PF))[20][20]}, '
                  f'positive Schur correction (20,20)={correction[20][20]}')
    print('PASS exact QPiF=PiFQ=0, L PiF=20 PiF, Q L PiF=PiF L Q=0')
    print('PASS perturbation creates cross-block; unperturbed Schur correction is zero')
    print('SCOPE: V is a chosen negative control, not a derived D0 operator or cosmological selection')

if __name__ == '__main__':
    main()
