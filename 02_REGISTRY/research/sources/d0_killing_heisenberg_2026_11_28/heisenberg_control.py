#!/usr/bin/env python3
"""Exact 3D Heisenberg counterexample to a semidefinite-Killing converse."""
from itertools import product

N = 3

def mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(N)) for j in range(N)] for i in range(N)]

def sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(N)] for i in range(N)]

def bracket(A, B):
    return sub(mul(A, B), mul(B, A))

def transpose(A):
    return [list(row) for row in zip(*A)]

def add(A, B):
    return [[A[i][j] + B[i][j] for j in range(N)] for i in range(N)]

def unit(i, j):
    return [[int((r, c) == (i, j)) for c in range(N)] for r in range(N)]

X, Y, Z = unit(0, 1), unit(1, 2), unit(0, 2)
ZERO = [[0] * N for _ in range(N)]
if bracket(X, Y) != Z or bracket(X, Z) != ZERO or bracket(Y, Z) != ZERO:
    raise RuntimeError("Heisenberg brackets not satisfied")

# Coordinates of ad_X, ad_Y, ad_Z in basis X,Y,Z.
adX, adY, adZ = unit(2, 1), sub(ZERO, unit(2, 0)), ZERO
ads = (adX, adY, adZ)
for i, j in product(range(N), repeat=2):
    trace = sum(mul(ads[i], ads[j])[k][k] for k in range(N))
    if trace != 0:
        raise RuntimeError("Killing form is not zero")

# Compute the (Y,Z) coefficient of ad_X^T G + G ad_X as a linear form
# on six independent entries of an arbitrary symmetric Gram matrix G.
labels = [(i, j) for i in range(N) for j in range(i, N)]
coefficients = {}
for i, j in labels:
    G = unit(i, j)
    if i != j:
        G = add(G, unit(j, i))
    invariant_equation = add(mul(transpose(adX), G), mul(G, adX))
    coefficients[(i, j)] = invariant_equation[1][2]
if coefficients != {key: int(key == (2, 2)) for key in labels}:
    raise RuntimeError("Unexpected ad-invariance equation")

print("PASS [X,Y]=Z with Z central")
print("PASS Killing form identically zero (nine exact traces)")
print("PASS ad-invariance at (Y,Z) forces G[Z,Z]=0")
print("PASS no positive-definite ad-invariant inner product")
