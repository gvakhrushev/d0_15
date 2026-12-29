"""Точные проверки центральной суммы и сравнения двух реперов."""
from itertools import combinations

from sympy import I, Matrix, cancel, cos, expand, eye, pi, sin, symbols


def zero(matrix):
    assert all(cancel(a) == 0 for a in matrix)


def wedge(x, y):
    return x * y.T - y * x.T


Id = eye(4)
r = [Id[:, j] for j in range(4)]
coeff = {2: 1, -2: -1, 1: -2, -1: 2}
for order in (0, 1, 2):
    assert sum(c * m**order for m, c in coeff.items()) == 0
assert sum(c * m**3 for m, c in coeff.items()) == 12
t = symbols("t", nonzero=True)
s = (t - 1/t) / (2*I)
c = (t + 1/t) / 2
assert cancel(sum(a * (t**m - 1)/I for m, a in coeff.items()) + 4*(1-c)*s) == 0
print("Моменты 0, 1, 2 нулевые. Символ −4(1−cos k) sin k.")

# Остаток базового опыта при общей левой замене столбцов.
L = 2*Id + Matrix([[2, 1, -3, 1], [0, 1, 1, -2], [3, 0, 1, 1], [2, 0, -2, 2]])
B = 2*Id + Matrix([[1, 0, 1, 2], [2, 1, 3, 1], [1, -1, 2, 1], [0, 1, 0, 3]])
T = B + Matrix([[0, 1, 0, -3], [1, -1, 0, 1], [1, 0, 0, -1], [0, 0, 1, 1]])
assert (L*B - B*L).det() != 0 and min(A.det() for A in (B, L, T)) > 0
zero((L*B).inv()*(L*T) - B.inv()*T)
zero(B*(B.inv()*T)*T.inv() - Id)
w = Matrix(symbols("w0:4"))
q = Matrix(symbols("q0:4"))
d = Matrix(symbols("d0:4"))
F = wedge(w, q)
for i, j in combinations(range(4), 2):
    def minor(E):
        P = E.inv()
        return E.det() * wedge(P[i, :].T, P[j, :].T)
    a, b = minor(B), minor(L*B)
    transformed = L.det()*L.inv()*F*L.inv().T
    assert expand((b.T*F).trace() - (a.T*transformed).trace()) == 0
    zero((L*w).T*b*d - L.det()*w.T*a*L.inv()*d)
print("Левая замена проверена на шести минорах. Доставка постоянного фона сокращается.")


# Положение после снятия общей линейной смены рамки.
s = Matrix([*symbols("s0:3"), 0])
C = [*symbols("C0:3"), 1]
z = Matrix(symbols("z0:4"))
p, a = symbols("p a")
A = a*Id + z*s.T
U = A.trace()*s - A.T*s
zero(U - 3*a*s)
for j in range(4):
    zero(wedge(U, r[j]) - wedge(s, A[j, :].T) - 2*a*wedge(s, r[j]))
A = z*s.T
ss = z.dot(s)
Q = sum(C[i] * (A[i, i] + p) for i in range(4))
for i in range(4):
    assert expand(C[i]*(A.T*s)[i]+s[i]*(C[i]*p-Q) - s[i]*(C[i]*(ss+p)-Q)) == 0
v = Matrix([2*(1-C[i])*s[i] for i in range(4)])
D = s.dot(v)
Az = -p*v*s.T/D
zero((Az+p*Id)*v)
assert cancel(Az.trace()+p) == 0
positive = sum(v[i]*s[i]*sum(C[j] for j in range(4) if i != j) for i in range(3))
assert cancel(sum(C[i]*(Az[i, i] + p) for i in range(4)) * D - p*positive) == 0
print("После (5) коэффициент при p равен сумме весов с множителями ≥ 1.")

# Отрицательный контроль. Хотя (1) велико, точная геометрия плоская.
f, g, eps = symbols("f g eps")
u = Matrix(symbols("u0:4"))
N = u*r[0].T
zero((Id+eps*f*N)*(Id-eps*f*N/(1+eps*f*u[0]))-Id)
zero((Id-eps*f*N/(1+eps*f*u[0]))*(Id+eps*g*N) - Id - eps*(g-f)*N/(1+eps*f*u[0]))
for k, factor in [(pi, 0), (2*pi, 0), (pi/2, -4)]:
    assert sum(a*sin(m*k) for m, a in coeff.items()) == factor
assert all(sum(a*sin((m+l)*pi/2) for m, a in coeff.items()) == -4*cos(l*pi/2)
           for l in range(4))
print("Отказ (2) в любом пропущенном направлении. На шаге фазы π/2 множитель −4.")
