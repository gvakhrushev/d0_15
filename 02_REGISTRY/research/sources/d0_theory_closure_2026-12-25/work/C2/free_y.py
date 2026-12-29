"""C2. Доказательство для Y при Φ₊ на входе без условия хранения y."""
import sympy as sp
from c2_symbol import I, pairs, compact


def check():
    # W=0, A_{*,3}=0, p=0. При c_r=0 для строки X_r используется c_r H_Wr.
    a, b, d, f, j, l, t = sp.symbols('a b d f j l t')
    g = sp.Matrix([[a, b, d, 0], [b, f, j, 0], [d, j, l, 0], [0, 0, 0, t]])
    s = sp.Matrix([*sp.symbols('s0:3'), 0])
    c = sp.Matrix([*sp.symbols('c0:3'), 1])
    h = sp.Matrix([*sp.symbols('b0:3'), 0])
    C = sp.Matrix([u**2 for u in c])
    x = 2*C-sp.ones(4, 1)
    z = sp.Matrix(sp.symbols('z0:4'))
    A = sp.Matrix(4, 3, sp.symbols('a0:12')).row_join(sp.zeros(4, 1))
    U = sp.trace(A)*s-A.T*s
    w = g*sp.diag(*x)*z
    V = sp.Matrix([*A, 0, *([0]*24), *z])
    H = compact(g, s, C, [r/q for r, q in zip(h, c)])
    rows = H*V

    def row(r, i, j):
        n = 17+6*r+pairs.index(tuple(sorted([i, j])))
        return sp.expand((1 if i < j else -1)*c[r]*rows[n])

    for i in I:
        for k in I:
            assert sp.expand(rows[4*i+k]-s[i]*C[k]*z[k]+int(i == k)*C[i]*s.dot(z)) == 0
    for r in range(3):
        assert sp.expand(row(3, r, 3)+2*U[r]+w[r]) == 0
        assert sp.expand(row(r, r, 3)-c[r]*t*z[3]) == 0
        for i in range(3):
            if r == i:
                continue
            R = s[r]*A[r, i]-s[i]*A[r, r]
            B = (c[r]*(x[r]-x[i])*g[r, i]-h[r]*(s[r]*g[i, r]-s[i]*g[r, r])/2)
            expr = 2*c[r]*R+c[r]*(2*U[i]+w[i])-B*z[r]-h[r]*g[i, r]*s.dot(z)/2
            assert sp.expand(row(r, r, i)-expr) == 0
    print("free y: A rows, passive and 6 active rotations, no division by c")

    # Получение U(2k) из равенств в точке k, без деления на синусы.
    sp2 = sp.diag(*[2*k for k in x])*s
    U2 = sp.trace(A)*sp2-A.T*sp2
    for i in I:
        R = sp.Matrix([s[r]*A[r, i]-s[i]*A[r, r] for r in I])
        assert sp.expand(sum(R)+U[i]) == 0
        # Строка z при p=0. Здесь U и c_r R_{ri} занулены только в конце.
        Q = sum(C[r]*A[r, r] for r in I)
        assert sp.expand(rows[41+i]-s[i]*(C[i]*sp.trace(A)-Q)+C[i]*U[i]) == 0
        expr = 4*rows[41+i]+(4*C[i]-2)*U[i]-4*C.dot(R)
        assert sp.expand(U2[i]-expr) == 0
    print("free y: 4 doubling identities exact")

    # Единственный невидимый вектор при (π,π,π) на этом фоне.
    for n in (1, 2, 3):
        yy = H[17:41, 41:]
        D = sp.diag(*[c[r] for r in I for _ in range(6)])
        sub = {c[i]: int(i >= n) for i in range(3)}
        sub.update({h[i]: int(i < n) for i in range(3)})
        sub.update({s[i]: 0 for i in range(3)})
        M = (D*yy).applyfunc(sp.expand).subs(sub)
        assert (M[[18+pairs.index((i, 3)) for i in range(3)], :3].det().factor()/g[:3, :3].det()).cancel() in (-1, 1)
        if n == 3:
            assert M[:, 3].is_zero_matrix
        else:
            assert M[6*n+pairs.index((n, 3)), 3] == t
    print("free y: z-only kernel dimensions for 1, 2, 3 pi = 0, 0, 1")


if __name__ == "__main__":
    check()
