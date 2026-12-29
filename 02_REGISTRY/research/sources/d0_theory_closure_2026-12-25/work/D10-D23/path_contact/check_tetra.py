"""Д18. Повороты тетраэдра, строки буста и совпадения на временны́х слоях."""
from itertools import product
from functools import reduce
from operator import matmul
import numpy as np

I = np.eye(3, dtype=int)
C = np.roll(I, 1, axis=0)
D = [I] + [2*np.diag(r)-I for r in I]
A = [I] + [d @ c for c in (C, C.T) for d in D]
sg = [0] + [1]*4 + [-1]*4
def lift(u):
    v = np.eye(4, dtype=int)
    v[1:, 1:] = u
    return v
eta = np.diag([1, -1, -1, -1])
def F(u, v):
    return 2*I + u@v.T + v@u.T + 2*(u+v)

def gradient(u, v, slot):
    word = list(map(lift, (u, I, v.T, I)))
    out = np.zeros_like(I)
    for j in range(3):
        X = np.zeros((4,4), dtype=int)
        X[0,j+1] = X[j+1,0] = 1
        t = word.copy()
        t[slot] = X @ t[slot] if slot < 2 else -t[slot] @ X
        rev = [eta @ m.T @ eta for m in t[::-1]]
        for sign, w in [(1,t), (-1,rev)]:
            for k in range(4):
                p = reduce(matmul, w[k:]+w[:k])
                out[j] += sign*(p[0,1:]+p[1:,0])
    return out

for u,v in product(A, repeat=2):
    assert np.array_equal(gradient(u,v,0), 4*(I+u@v.T+u+v))
    assert np.array_equal(gradient(u,v,3), -2*F(u,v))
    assert np.array_equal(gradient(u,v,1), 2*F(u.T,v.T))
assert all(np.any((I+u)[:,i] % 2) for u in A[1:] for i in range(3))
u,v,w = A[2:5]
P = (v.T-w.T) @ I.sum(axis=0)
Q = (v-w) @ I.sum(axis=0)
assert tuple(P) == (2,-2,0) and tuple(Q) == (0,2,-2)
assert not np.any(u @ P + Q)
R = range(9)
n = 0
for i in range(3):
    p = [u[i,:].sum() for u in A]
    q = [u[:,i].sum() for u in A]
    for x,y,a,b in product(R, repeat=4):
        if not np.array_equal(F(A[x],A[y])[:,i], F(A[a].T,A[b].T)[:,i]):
            continue
        n += 1
        assert (x==0)+(y==0) == (a==0)+(b==0)
        if 0 in (x,y):
            assert np.array_equal(A[x or y], A[a or b].T)
            continue
        assert sg[x]*sg[y] == sg[a]*sg[b]
        assert p[x]*p[y] == q[a]*q[b]
        assert q[x]*q[y] == p[a]*p[b]
        if sg[x] == sg[a]:
            if sg[x] == sg[y]:
                assert p[a] == -p[b]
            else:
                assert q[x] == p[b] and q[y] == p[a]
print("squares", len(A)**2, "matched oriented pairs", n)
