"""C2. Независимая проверка ранга вне линий и 29 внутренних строк с меркой."""
import sympy as sp
from c2_symbol import compact, I, pairs

g = sp.symbols("g0:4")
s = sp.symbols("s0:3")+(sp.Integer(0),)
C = sp.symbols("C0:3")+(sp.Integer(1),)
t = sp.symbols("t0:3")+(sp.Integer(0),)
H = compact(sp.diag(*g), s, C, t)
T = (1, 2, 3)


def transverse():
    """Восемь направлений при W0=0. Столбцы в поляризации проверяются до сокращений."""
    Z = sp.Matrix([s[1]*s[2]*(C[1]-C[2]), s[0]*s[2]*(C[2]-C[0]),
                   s[0]*s[1]*(C[0]-C[1]), 0])
    V = sp.zeros(45, 8)
    for m, (i, j) in enumerate([(i, j) for i in T for j in T if i <= j] + [(-1, -1)]*2):
        B = sp.zeros(4)
        if i > 0:
            B[i, j] = B[j, i] = 1
        else:
            z = Z if m == 6 else sp.eye(4)[:, 3]
            V[41:, m] = z
            for a, b, d in [(1, 2, 3), (2, 3, 1), (3, 1, 2)]:
                B[b, d] = -C[a]*z[a]/(4*s[0])
                B[d, b] = -B[b, d]
        for r in T:
            for n, (a, b) in enumerate(pairs):
                V[17+6*r+n, m] = sum(sp.LeviCivita(a, b, u, v)*s[u]*B[r, v]
                                       for u in I for v in T)
    assert (H[:17, :]*V).applyfunc(sp.expand).is_zero_matrix
    Q = (V.T*H*V).applyfunc(sp.expand)
    D = Q[:6, :6]
    det = D.det(method='domain-ge').factor()
    base = sum(sp.prod(g[j] for j in I if i != j)*s[i]**2 for i in I)
    assert sp.cancel(det/(s[0]**8*base**2)) == -1024
    assert Q[:6, 6:].is_zero_matrix
    assert Q[6, 7] == 0 and Q[7, 7] == 3*g[3]/4
    scalar = sum(C[i]*(7*C[i]-4)*g[i]*Z[i]**2 for i in I)/4
    assert sp.expand(Q[6, 6]-scalar) == 0
    print("sum: 8 directions; det6/base = -1024; mixed = 0; Z and e3 exact")


def difference():
    L = H[17:41, 17:41]
    B = H[17:41, 41:]
    det = sp.factor(L.det(method="domain-ge"))
    assert det == 2**32*sp.prod(g)**6
    N = (-B.T*L.inv(method='DM')*B).applyfunc(sp.factor)
    assert N[:3, 3].is_zero_matrix and N[3, 3] == 3*g[3]/4
    print("difference: det24 =", det, "passive z =", N[3, 3])
    p = sp.symbols('p0:3')
    x = sp.symbols('x0:3')
    subst = {g[i]: 1/p[i] for i in range(3)}
    subst.update({C[i]: (1+x[i])/2 for i in range(3)})
    subst.update({t[i]: s[i]/(1+x[i]) for i in range(3)})
    for m in (1, 2, 3):
        R = range(m)
        zero = {x[i]: 1 for i in range(m, 3)}
        zero.update({s[i]: 0 for i in range(m, 3)})
        for i in range(m, 3):
            assert N[:, i].subs(subst).subs(zero) == 3*sp.eye(4)[:, i]/(4*p[i])
        D = sp.diag(*[p[i]*(1+x[i])/s[i] for i in R])
        def clean(a):
            return sp.factor(sp.cancel(a.subs(subst).subs(zero)).subs(
                {s[i]**2: 1-x[i]**2 for i in R}))
        M = (16*D*N[:m, :m]*D).applyfunc(clean)
        f = (-2*D*H[41:41+m, 16]).applyfunc(clean)
        for i in R:
            a = 12*p[i]*x[i]**2*(1+x[i])/(1-x[i])
            a -= sum(p[k]*(1-x[k]**2) for k in R if k != i)
            assert sp.cancel(M[i, i]-a) == 0
            for j in range(i):
                d = -2*sum(p[k]*x[k]*(1+x[k]) for k in (i, j))
                d += sum(p[k]*(1-x[k]**2) for k in R if k not in (i, j))
                assert sp.cancel(M[i, j]-d) == 0
            h = 4+sum(x[k] for k in range(3) if k != i)
            assert sp.cancel(f[i]-p[i]*(1+x[i])*h.subs(zero)) == 0
        A = M.row_join(f).col_join(sp.Matrix([[*f, 0]]))
        U = A.subs({p[0]: 1, p[2]: 0})
        V = U.subs(p[1], 0)
        if m < 3:
            d = sp.factor(V.det())
            assert d != 0
            print("active", m, "leading =", d)
            continue
        total = 0
        for i in range(4):
            T = V.copy()
            T[i, :] = U.diff(p[1])[i, :]
            total += T.det(method='berkowitz')
        a, b, c = x
        P = 8*a*(1-b)*(4+a+c)+(4+b+c)*(15*b*b-2*b-1)
        d = (a*a-1)*(4+b+c)*(1+a)**2*(1+b)/(b-1)
        assert sp.cancel(total-d*P) == 0
        assert sp.expand(P.subs({b: a, c: a})-2*(a+2)*(7*a-1)*(a+1)) == 0
        Q = sp.Poly(sp.expand(8*P.subs({r: r/2 for r in x})), *x, modulus=2)
        assert Q == sp.Poly((b+c)*b*b, *x, modulus=2)
        print("active 3: coefficient p0^3 p1 exact; 8P mod 2 =", Q.as_expr())


if __name__ == '__main__':
    transverse()
    difference()
