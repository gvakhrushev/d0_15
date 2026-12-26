"""C2. Поляризация 48 петель и компактная запись символа, шаг 1.

В столбцах E переменные A=i·δa, p=i·δΦ, W_r=c_r X_r, z=E⁻¹hδy.
Строки имеют тот же порядок, множитель 4/det E.
"""
from itertools import combinations, permutations, product
import sympy as sp

I = range(4)
pairs = list(combinations(I, 2))
axes = list(permutations(I, 2))
skew = []
for i, j in pairs:
    m = sp.zeros(4)
    m[i, j], m[j, i] = 1, -1
    skew.append(m)


def symmetrize(T):
    return T + T.T


def compact(g, s, C, t):
    """t_r=tan(k_r/2), C_r=cos²(k_r/2), s_r=sin(k_r)."""
    H = sp.zeros(45)
    S = sum(C)
    for r, j in axes:
        # Незамыкание от репера и мерки.
        H[41+j, 4*r+j] += s[r]*C[j]
        H[41+j, 4*r+r] -= s[j]*C[r]
    for j in I:
        H[41+j, 16] = -s[j]*(S-C[j])
    for n, B in enumerate(skew):
        M = B*g
        for j in I:
            m = 17+6*j+n
            for r in I:
                for a in I:
                    H[4*a+a, m] -= 2*s[r]*B[r, j]
                    H[4*r+a, m] += 2*s[r]*B[a, j]
                    H[4*j+a, m] += 2*s[r]*B[r, a]
                H[41+r, m] += (2*C[r]-1)*M[j, r] - t[j]*s[r]*M[j, j]/2
                H[41+j, m] -= (2*C[r]-1)*M[r, r] - t[j]*s[r]*M[r, j]/2
            for l, D in enumerate(skew):
                N = M*D-D*g*B
                for r in range(j+1, 4):
                    H[m, 17+6*r+l] += 2*N[j, r]
    return symmetrize(H)


def reduce_line(g, s, C):
    """k_0 не 0 или π, cos(k_r/2) ненулевые. Убраны W0 и продольные имена."""
    H = compact(g, s, C, [a/(2*b) for a, b in zip(s, C)])
    cols = [4*i+j for i in I for j in (1, 2, 3)] + list(range(23, 45))
    M = H[:, cols]
    J = sp.zeros(1, 34)
    for j in (1, 2, 3):
        J[cols.index(5*j)] = 1
    L = sp.zeros(45, 3)
    L[41:45, 0] = sp.Matrix(s)
    for j in (1, 2):
        M[41+j, :] -= s[j]*(C[j]-C[0])*J
        L[41+j, j] = 1
    return M.row_join(L)


def polarize(g, phase):
    """Прямое умножение петель Ск21–23 в квадратичной части Ск35.

    Сдвиги хранятся в полушагах. Аргументы пары могут иметь разные фазы.
    Вектор y имеет фазу начала петли. Здесь X ещё не умножен на c.
    """
    from collections import defaultdict
    zero = (0,)*4
    acc = defaultdict(int)

    def couple(i, x, j, y, v):
        if v:
            dx = tuple(b-a for a, b in zip(x, y))
            acc[i, j, dx] += v
            acc[j, i, tuple(-a for a in dx)] += v

    # Удваиваем все коэффициенты полиномов, включая полушаг.
    for r, t in axes:
        for sr, st in product((-1, 1), repeat=2):
            p, earlier = zero, []
            for d, step in [(r, sr), (t, st), (r, -sr), (t, -st)]:
                m = tuple(x + step*(i == d) for i, x in enumerate(p))
                q = tuple(2*u-v for u, v in zip(m, p))
                entries = [(i, j, 17+6*d+n, step*sign)
                           for n, (l, h) in enumerate(pairs)
                           for i, j, sign in [(l, h, 1), (h, l, -1)]]
                for a, b, sign in [(r, t, 1), (t, r, -1)]:
                    w = sr*st*sign
                    for pt, end in ((p, -1), (q, 1)):
                        couple(4*a+d, pt, 41+b, zero, w*step)
                        couple(16, pt, 41+b, zero, -w*m[a]*end)
                    for i, j, key, eps in entries:
                        v = eps*w
                        if i == a:
                            couple(key, m, 41+b, zero, -v*sum(g[j, h]*m[h] for h in I))
                        if (i, j) == (a, b):
                            for h in I:
                                couple(5*h, zero, key, m, 2*v)
                        if j == b:
                            couple(4*a+i, zero, key, m, -2*v)
                            for u, l, z, coef, pos in earlier:
                                if u == a:
                                    couple(z, pos, key, m, 2*v*coef*g[l, i])
                        if i == a:
                            couple(4*b+j, zero, key, m, -2*v)
                earlier.extend(v+(m,) for v in entries)
                p = q
            assert p == zero
    H = sp.zeros(45)
    for (i, j, shift), v in acc.items():
        factor = (sp.I if i < 17 else 1)*(-sp.I if j < 17 else 1)
        H[i, j] += v*factor*sp.prod(z**a for z, a in zip(phase, shift))/16
    return H.applyfunc(sp.expand)


def check():
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol('g%d%d' % (min(i, j), max(i, j))))
    u = [*sp.symbols('u0:3'), sp.Integer(1)]
    s = [(x**2-x**-2)/(2*sp.I) for x in u]
    c = [(x+x**-1)/2 for x in u]
    C = [a**2 for a in c]
    exact = polarize(g, u)
    # Домножение на c_r со стороны строки и столбца. В дробях t_r c_r = sin(k_r/2).
    t = sp.symbols('t0:4')
    links = sum(([x]*6 for x in c), [])
    D = sp.diag(*([1]*17 + links + [1]*4))
    reduced = D*compact(g, s, C, t)*D
    for r in I:
        for j in range(17+6*r, 23+6*r):
            for k in range(41, 45):
                term = sp.cancel(sp.expand(reduced[k, j]).coeff(t[r])/c[r])
                z = reduced[k, j].subs(t[r], 0) + term*(u[r]-1/u[r])/(2*sp.I)
                reduced[k, j] = reduced[j, k] = z
    residual = (exact-reduced).applyfunc(sp.expand)
    bad = [(i, j, v) for (i, j), v in residual.todok().items() if v != 0]
    assert not bad, (len(bad), bad[:2])
    print("48 loops, free g, k3=0: exact 45x45 =", len(exact),
          "nonzero =", len(exact.todok()), "difference block =", len(exact[16:, 16:]))
    for n, B in enumerate(skew):
        v = sp.zeros(45, 1)
        v[:16, 0] = sp.Matrix(list(B*g))
        for r in I:
            v[17+6*r+n] = -(u[r]-1/u[r])/sp.I
        assert (exact*v).applyfunc(sp.expand).is_zero_matrix
    print("6 frame rotations: zero")
    a = sp.Matrix(4, 4, sp.symbols('a0:16'))
    phi = sp.Symbol('p')
    sd = sp.Matrix(sp.symbols('s0:3')+(0,))
    cd = sp.Matrix(sp.symbols('C0:3')+(1,))
    x = sp.Matrix([*a, phi])
    y = compact(g, sd, cd, [0]*4)[17:, :17]*x
    ell = sum(cd[i]*a[i, i] for i in I)+sum(cd)*phi
    U = sp.trace(a)*sd-a.T*sd
    for r in I:
        for n, (i, j) in enumerate(pairs):
            expr = U[i]*int(j == r)-U[j]*int(i == r) - sd[i]*a[r, j]+sd[j]*a[r, i]
            assert sp.expand(y[6*r+n]+2*expr) == 0
        assert sp.expand(y[24+r]-cd[r]*(a.T*sd)[r]-sd[r]*(cd[r]*phi-ell)) == 0
    print("24 exterior identities + 4 scalar identities: exact")


if __name__ == '__main__':
    check()
