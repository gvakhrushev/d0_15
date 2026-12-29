"""Д19. Проверка передачи на плоскости и двух контролей."""
from fractions import Fraction as Q
from itertools import product

sgn = list(product((-1, 1), repeat=2))
b, c, t, u = Q(3, 5), Q(5, 13), Q(4, 5), Q(12, 13)
x, y = b*b, c*c
for z, J in [(1, 0), (0, 1), (1, 1)]:
    d = {(i, j): ((1+i/b+j/c)*z+i*j*J)/4 for i, j in sgn}
    diff = sum((2/(1+i*b)+2/(1+j*c))*d[i,j]**2 for i,j in sgn)
    diff -= (1/x+1/y)*z*z
    assert diff == (J-b*z/c)**2/(2*(1-x))+(J-c*z/b)**2/(2*(1-y))
L = {(i,j): (1+i*b+j*c+i*j*c/b)/2 for i,j in sgn}
for w in [lambda i: 1, lambda i: i*b]:
    assert sum(w(i)*j*u*L[i,j] for i,j in sgn) == 2*c*u
    assert sum(w(i)*i*t*L[i,j] for i,j in sgn) == 2*b*t
assert sum((t*t+u*u)*z*z for z in L.values())-4*(x*t*t+y*u*u) == (
    (2-x-y)*(x+y)*(1-x)/x + 2*(x-y)**2)

def wedge(x, y):
    return [[a*d-b*c for c,d in zip(x,y)] for a,b in zip(x,y)]

e, v, n = (1,0,0,0), (0,1,-1,0), (0,0,0,1)
O = wedge(e,e)
for mode in [0,1]:
    G = [a+mode*b for a,b in zip(n,v)]
    g = [[G[i]*G[j]-(1+mode*v[i]**2)*(i==j and i<3)
          for j in range(4)] for i in range(4)]
    B, R = wedge(v,n), wedge(e,v)
    W = [B,O,O,R] if mode else [R,O,O,B]
    def H(j,i,l):
        return sum(W[j][i][a]*g[a][l] for a in range(4))
    s = (0,1,1,0)
    for j,a in product(range(4), repeat=2):
        assert sum(s[j]*W[l][a][l]+s[l]*W[j][l][a] for l in range(4)) == 0
    assert all(H(j,i,3)==H(3,i,j) for j,i in product(range(3),repeat=2))
    assert all(H(3,i,i)==0 for i in range(3))
    assert sum(g[i][3]*W[3][i][3] for i in range(3)) == 0
    assert H(3,0,3)==2*mode
print("OK")
