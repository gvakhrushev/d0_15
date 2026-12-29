"""C6. Exact algebra of longitudinal oscillations on a periodic mesh."""
import sympy as S
from itertools import product
from random import Random

rng = Random(130)
n = 5
eta = S.diag(1,-1,-1,-1)
def mat():
    return S.Matrix(4,4,lambda i,j:rng.randrange(-4,5))
def lorentz():
    a=mat()
    return (a-a.T)*eta
def comm(a,b):
    return a*b-b*a
def lift(a,b):
    return (a*b*eta+b*eta*a.T-a.trace()*b*eta)*eta
def quad(x):
    return sum((p*p for p in x),S.zeros(4))/2+sum(
        (u*v for i,u in enumerate(x) for v in x[i+1:]),S.zeros(4))
def circ(x):
    return sum((comm(u,v) for u,v in zip(x,x[1:]+x[:1])),S.zeros(4))/2
def grad(x):
    return [v-u for u,v in zip(x,x[1:]+x[:1])]
def mix(f,x,y):
    return f([u+v for u,v in zip(x,y)])-f(x)-f(y)
a=mat()
points=list(product(range(n),repeat=2))
p={i:lorentz() for i in points}
q={i:lorentz() for i in points}
total=S.zeros(4)
largest=0
for i,j in points:
    square=[(i,j),((i+1)%n,j),((i+1)%n,(j+1)%n),(i,(j+1)%n)]
    x=[p[b] for b in square]
    y=[q[b] for b in square]
    ax=[lift(a,u) for u in x]
    assert quad(grad(x)) == circ(x)
    assert mix(quad,grad(x),grad(y)) == mix(circ,x,y)
    term=mix(quad,grad(x),grad(ax))-lift(a,quad(grad(x)))
    assert term == mix(circ,x,ax)-lift(a,circ(x))
    largest=max(largest,max(map(abs,term)))
    total+=term
assert largest and total==S.zeros(4)
print('25 cells: max local entry',largest,'sum zero, including lift')
# Test the prefix identity for the matter term in the original frame.
J=eta*a.T*eta+a-S.trace(a)*S.eye(4)
for v in p.values():
    assert lift(a,v)+v*a-a*v == v*J
print('matter prefix: exact')
