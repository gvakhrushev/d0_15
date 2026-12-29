from sympy import Matrix, Poly, degree, factor, factor_list, resultant, symbols

c, x, U, t = symbols("c x U t")
A = 2 * c * c * x + c * c - 2 * c + 12 * x + 11
B = (
    4 * c * c * x * x
    + 4 * c * c * x
    + c * c
    - 8 * c * x * x
    - 16 * c * x
    - 6 * c
    + 4 * x * x
    - 6 * x
    - 9
)
p = 2 * c * x + c + 4 * x + 3
q = -2 * c * x - c + 2 * x + 3
Q = Matrix([[-(2 * x + 1), -1, p, p], [-1, 1, q, q], [p, q, -A, A], [p, q, A, -A]]) / (2 * x + 2)
assert factor(Q.det() + A * B / (2 * (x + 1) ** 3)) == 0
R = resultant((4 * U - 3) * (16 * U**2 - 20 * U + 5), 2 * (x + 1) * (4 * U * U + 3) - 4 * U * U, U)
print(factor(R))
W = factor(resultant(A * B, R, x).subs(c, (t + 1 / t) / 2)).as_numer_denom()[0]
for a, b in factor_list(W)[1]:
    print("degree", degree(a, t))
    assert not Poly(a, t).monic().is_cyclotomic
