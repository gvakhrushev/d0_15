"""Д18. Сопоставление строк C2 с Д8 для свободных коэффициентов."""
from itertools import combinations, product
from sympy import Matrix, diag, expand, eye, symbols, zeros

I = range(4)
pairs = list(combinations(I, 2))
r = eye(4).columnspace()


def wedge(u, v):
    return u*v.T - v*u.T


def zero(M):
    assert all(expand(t) == 0 for t in M)


def dot(u, v):
    return (u.T*v)[0]


def vec(name):
    return Matrix(symbols(name+"0:4"))


def skew(i):
    return sum((q*wedge(r[l], r[m]) for q, (l, m) in
                zip(symbols(f"X{i}_0:6"), pairs)), zeros(4))


def main():
    G = Matrix(4, 4, lambda i, j: symbols(f"G{min(i,j)}{max(i,j)}"))
    s, z, a, c = map(vec, ("s", "z", "a", "c"))
    C = diag(*c)
    D = (eye(4)+C)/2
    p = diag(*(a[i]*s[i] for i in I))
    lam = symbols("lambda")
    R = dot(s, z)
    X = [skew(i) for i in I]
    P = sum((X[j][:, j] for j in I), zeros(4, 1))
    tau = -2*G*P
    beta = G*z
    x = G*C*z
    u = x-4*lam*s
    H = C*G-G*C
    J = [z[i]*s-R*r[i] for i in I]
    Q = [wedge(r[i], u)-z[i]*H+a[i]*wedge(J[i], G[:, i]) for i in I]
    # C2 §1. Строка репера и отдельная строка мерки.
    E = Matrix(4, 4, lambda l, m:
               2*(s[l]*P[m]+dot(s, X[l][:, m])-int(l == m)*dot(s, P))
               + D[m, m]*(s[l]*z[m]-int(l == m)*R))
    phi = dot(s, D*z)-D.trace()*R
    zero(E*s-(s*dot(s, D*z)-D*s*R))
    zero([E.trace()+4*dot(s, P)-phi])
    print("C2 frame and unit: E*s and trace checked")

    # Каждая строка на независимой косой пробе. A=-lambda I, p=lambda.
    rows = [zeros(4) for _ in I]
    for i, (l, m) in product(I, pairs):
        B = wedge(r[l], r[m])
        L = B*G
        val = 4*lam*dot(s, B[:, i])
        for j in I:
            val += 2*(L*X[j]-X[j]*G*B)[i, j]
            val += c[j]*(L[i, j]*z[j]-L[j, j]*z[i])
            val -= a[i]*s[j]*(L[i, i]*z[j]-L[j, i]*z[i])
        rows[i][l, m] = expand(val)
        rows[i][m, l] = -rows[i][l, m]
    V = [2*G*X[i]*G for i in I]
    for i in I:
        mapped = sum((G[i, j]*(Q[j]-rows[j]) for j in I), zeros(4))
        for j, k in pairs:
            zero([mapped[j, k]-V[j][k, i]-V[k][i, j]-G[i, j]*tau[k]+G[i, k]*tau[j]])
    print("24 C2 angular rows: tensor equation (6) checked")

    # При наличии общего масштаба след источника содержит добавку u-x.
    diagG = diag(*(G[i, i] for i in I))
    f = C*beta+G*p*z-R*G*a-s*dot(z, diagG*a)+R*diagG*a
    trQ = sum((Q[i][i, :].T for i in I), zeros(4, 1))
    zero(trQ-2*u-f-(u-x))
    zero((trQ-2*u-f).subs(lam, 0))
    print("trace source: correction (u-x) = -4 lambda s, zero at lambda=0")

    # Обратная подстановка в (6) без делений на элементы метрики.
    t = trQ/2
    for i in I:
        V[i] = (wedge(G[:, i], t-u) + wedge(beta, (c[i]*eye(4)-C)*G[:, i])/2
                + beta[i]*H/2
                - sum((G[i, l]*a[l]*wedge(J[l], G[:, l]) for l in I), zeros(4)))
    for i in I:
        N = sum((G[i, j]*Q[j] for j in I), zeros(4))
        for j, k in pairs:
            zero([V[j][k, i]+V[k][i, j]+G[i, j]*t[k]-G[i, k]*t[j]-N[j, k]])
    print("24 algebraic inverse identities: arbitrary symmetric G, lambda, s, c, a, z")


if __name__ == "__main__":
    main()
