"""Точная подстановка на двух уровнях для RICCI_RU.md."""
from fractions import Fraction as F
from itertools import product

R = range(3)
L = range(4)
u = (1, -1, 1)
def make(v, b, kind):
    # kind = 3 for ordinary, 4 for triple, i for double
    x = tuple(v * a for a in b) + (0,)
    def W(i, a, j):
        if i == 3:
            return x[a] * (j == 3) - (a == 3) * x[j]
        if i == kind or kind == 3:
            return (i == a) * x[j] - x[a] * (i == j)
        return 0
    return W

def b(i, t):
    return tuple(u[a] * (t if a == i else 1) for a in R)
parent = [make(2, u, 3)] + [make(1, b(i, 2), i) for i in R]
children = [[make(1, u, 3)] + [make(1, b(i, F(5, 2)), i) for i in R]
            + [make(F(-7, 2), u, 4)]]
for i in R:
    l, r = [a for a in R if a != i]
    assert u[r] * b(i, 2)[l] == u[l] * b(i, 2)[r]
    children.append([make(F(1, 2), b(i, 2), 3) for _ in range(2)])
for j, (A, group) in enumerate(zip(parent, children)):
    for i, a, c in product(L, repeat=3):
        m = int(j == 0 or i == j - 1 or i == 3)
        assert A(i, a, c) == m * sum(B(i, a, c) for B in group)

def q(W, a, c):
    return sum(W(i, i, a) * W(j, c, j) - W(j, i, a) * W(i, c, j)
               for i, j in product(L, repeat=2))
for level in [parent, sum(children, [])]:
    for a, c in product(L, repeat=2):
        target = 0 if 3 in (a, c) else 2 * (7*u[a]*u[c] - (a == c))
        assert sum(q(W, a, c) + q(W, c, a) for W in level) == 2 * target
print("two levels, Q = 2 (7 u u^t - I) : D_sp")
