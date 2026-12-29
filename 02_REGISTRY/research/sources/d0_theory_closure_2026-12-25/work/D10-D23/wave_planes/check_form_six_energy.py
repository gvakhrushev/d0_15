"""Д19. Энергия по шестому моменту без поточечной степени. Точная проверка §9."""
import sympy as s

def skew(name, n):
    return s.Matrix(n, n, lambda i, j: 0 if i == j else
        (1 if i < j else -1)*s.Symbol(name+str(min(i,j))+str(max(i,j))))

def col(a, b):
    return a.row_join(b).col_join((-b.T).row_join(s.zeros(1)))

I = range(3)
A = s.Matrix(3, 3, lambda i,j: s.Symbol("a"+str(min(i,j))+str(max(i,j))))
beta = s.Matrix(s.symbols("b0:3"))
g = (-A+beta*beta.T).row_join(beta).col_join(beta.T.row_join(s.eye(1)))
X = skew("x", 4)
b = X[:3,3]+X[:3,:3]*beta
D = s.Matrix(3, 3, s.symbols("D0:9"))
R = -X[:3,:3]*A+b*beta.T+D
W = []
for i in I:
    P = skew("p"+str(i), 3)
    W.append(col(P, R[:,i]-P*beta))
W.append(X)
Z = s.Matrix(s.symbols("Z0:3"))
u = s.Symbol("u")
z = Z.col_join(s.Matrix([u-Z.dot(beta)]))
e = s.eye(4)
c = sum((W[i]*e[:,i] for i in range(4)), s.zeros(4,1))
y = s.Matrix([sum((B*g)[j,i] for j,B in enumerate(W)) for i in range(4)])

def H(r,i,j):
    B = e[:,i]*e[:,j].T-e[:,j]*e[:,i].T
    return (B*g*z)[r]+2*sum((B*g*Y-Y*g*B)[r,k] for k,Y in enumerate(W))

ten = s.Matrix([H(i,j,3) for i in I for j in I]+[y[3]]).expand()
assert abs(ten.jacobian(list(D)+[u]).det()) == 768
assert ten == s.Matrix(list(2*D+(u-2*s.trace(D))*s.eye(3))+[s.trace(D)])
V = s.Matrix([(sum(H(j,i,j) for j in I)-H(3,i,3))/4 for i in I])
L = s.Matrix([-y[i]+H(3,i,3)/2 for i in I])
assert (V-A*(b+Z/4)-D.T*beta+beta*u/4).expand().is_zero_matrix
assert (V+L-3*(A*Z-beta*u)/4).expand().is_zero_matrix
f = s.Matrix([*s.symbols("f0:3"),0])
N = 2*(-f.dot(c)*e+f*c.T+s.Matrix.vstack(*(f.T*Y for Y in W)))
N += f*z.T-f.dot(z)*e
a = s.diag(1,1,1,-1)
a[3,:3] = -2*beta.T
assert (s.trace(a.T*N)+4*f[:3,0].dot(b+Z/4)).expand() == 0
lor = s.diag(-1,-1,-1,1)
T = s.diag(1,1,1,-1)
assert T.T*lor+lor*T-s.trace(T)*lor == s.diag(0,0,0,-4)
x = s.Symbol("x")
def F(v):
    return v/2-s.Rational(3,4)
axis = F(2*x*x-1)-x*F(x)*(1-1/(2*x))/2+x*F(-x)*(1+1/(2*x))/2
assert (axis+(13-4*x*x)/8).expand() == 0
print("det=768, flux=-4, time=-4, axis=(4x^2-13)/8")
