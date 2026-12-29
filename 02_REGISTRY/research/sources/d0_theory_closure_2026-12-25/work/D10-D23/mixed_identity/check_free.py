"""Проверка углового исключения и глубины для FREE_RU.md."""

from itertools import combinations, product

from sympy import Matrix, Rational as Q, diag, expand, eye, symbols, zeros


def zero(expr):
    for x in expr if isinstance(expr, Matrix) else (expr,):
        assert expand(x) == 0, x


def wedge(a, b):
    return a*b.T-b*a.T


def frame():
    mat = zeros(4)
    for i in range(4):
        for j in range(i, 4):
            mat[i, j] = mat[j, i] = symbols(f"g{i}{j}")
    return mat


def raw(g, s, x, t, b, r, X, z):
    # C2 SYMBOL, блоки 2 и 3. Убрана фаза полуребра и cos(k_r/2).
    value = 2*(b*g*X-X*g*b)[r, 3]
    a = b*g
    for j in range(4):
        value += x[j]*(a[r, j]*z[j]-a[j, j]*z[r])
        value -= t[r]*s[j]*(a[r, r]*z[j]-a[j, r]*z[r])/2
    return value



def check_units():
    # (Ск35) на постоянном репере, поляризация угла с пассивным углом и y.
    # Фаза положительного ребра стоит в начале. Вместо точек окружности
    # берём рациональные значения переменных Лорана.
    g = Matrix([[-2, 1, -1, 2], [1, -2, 1, 0],
                [-1, 1, -3, -1], [2, 0, -1, 3]])
    X = Matrix([[0, 3, -1, 5], [-3, 0, 2, -7], [1, -2, 0, 1], [-5, 7, -1, 0]])
    z = Matrix([3, -2, 1, 4])
    v = [Q(3, 2), Q(2, 5), Q(-4, 3), Q(1)]
    chi = [(a+1/a)/2 for a in v]
    C = [(1+x)/2 for x in chi]
    E = eye(4)

    def loops(r, B):
        total = 0
        # r = 4 означает скалярную пробу Phi.
        for i, j in product(range(4), repeat=2):
            if i == j or (r < 4 and r not in (i, j)):
                continue
            for u, w in product((-1, 1), repeat=2):
                x, a = zeros(4, 1), Q(1)
                test, pas = zeros(4), zeros(4)
                mixed, shift = zeros(4), zeros(4, 1)
                for k, e in ((i, u), (j, w), (i, -u), (j, -w)):
                    xp, ap = x+e*E[:, k], a*v[k]**e
                    phase = a if e == 1 else ap
                    A = (e/phase)*B if r == k else zeros(4)
                    Y = e*phase*X if k == 3 else zeros(4)
                    mixed += test*g*Y + pas*g*A
                    test += A
                    pas += Y
                    shift -= (A*g if r < 4 else (1/ap-1/a)*E)*(x+xp)/2
                    x, a = xp, ap
                assert a == 1 and not any(x)
                value = mixed + shift*z.T
                total += u*w*(value[i, j]-value[j, i])/8
        return total

    for r in range(4):
        for i, j in combinations(range(4), 2):
            B = wedge(E[:, i], E[:, j])
            T = B*g
            pred = (1+v[r])*(T*X-X*g*B)[r, 3]
            for q in range(4):
                pred += (1+v[r])*chi[q]*(T[r, q]*z[q]-T[q, q]*z[r])/2
                pred += (v[r]-1)*(v[q]-1/v[q])*(T[r, r]*z[q]-T[q, r]*z[r])/8
            zero(loops(r, B)-pred)
    phi = sum((C[q]-sum(C))*(v[q]-1/v[q])*z[q]/2 for q in range(4))
    zero(loops(4, zeros(4))+phi)
    print("Sk35: direct loop polarization, 24 edge-start probes and one scale row")


def check_angular():
    g = frame()
    gram, d, G = g[:3, :3], g[:3, 3], g[3, 3]
    s, t = [Matrix(symbols(n+"0:3")) for n in ("s", "t")]
    # Алгебраически хватает chi_i=1-s_i*t_i.
    chi = Matrix([1-s[i]*t[i] for i in range(3)])
    D = diag(*chi)
    X = zeros(4)
    for i, j in combinations(range(4), 2):
        X[i, j] = symbols(f"x{i}{j}")
        X[j, i] = -X[i, j]
    z = Matrix(symbols("z0:4"))
    c, w, b, H = z[:3, :], z[3], X[:3, 3], X[:3, :3]
    n = D*c
    l = G*w+d.dot(n)
    v = 2*gram*b+gram*n+d*w
    e = eye(3)
    a = t.multiply_elementwise(c)
    comm = D*gram-gram*D
    spatial = [wedge(e[:, i], v)-c[i]*comm+a[i]*wedge(s, gram[:, i])/2
               for i in range(3)]
    boost = ((2*d.dot(b)+l)*e - 2*(H*gram+b*d.T)
             + c*((e-D)*d).T + a.multiply_elementwise(d)*s.T/2)
    # Для сравнения с полным символом восстанавливаем члены с s.c.
    for i in range(3):
        spatial[i] -= t[i]*s.dot(c)*wedge(e[:, i], gram[:, i])/2
        boost[i, i] -= t[i]*s.dot(c)*d[i]/2
    for r in range(4):
        for m, j in combinations(range(4), 2):
            test = wedge(eye(4)[:, m], eye(4)[:, j])
            exact = raw(g, s.col_join(Matrix([0])), chi.col_join(Matrix([1])),
                        t.col_join(Matrix([0])), test, r, X, z)
            if r < 3:
                reduced = boost[r, m] if j == 3 else spatial[r][m, j]
            else:
                reduced = -(gram*n+D*d*w)[m] if j == 3 else -comm[m, j]*w
            zero(exact-reduced)
    print("C2: all 24 angular rows, symbolic shift and spatial block")
    for i in range(3):
        spatial[i] += t[i]*s.dot(c)*wedge(e[:, i], gram[:, i])/2
        boost[i, i] += t[i]*s.dot(c)*d[i]/2
    contraction = sum((spatial[i][i, :].T for i in range(3)), zeros(3, 1))
    zero(contraction-2*v-comm*c-gram*(e-D)*c/2
         +s*sum(a[i]*gram[i, i] for i in range(3))/2)
    zero(boost.trace()-(4*d.dot(b)+3*l+3*(c-n).dot(d)/2))
    print("Spatial contraction and boost trace: exact identities")


def check_exception():
    # Единственный вырожденный случай, когда G_sp*c отлично от нуля.
    # Нормируем l=d.n=1, обозначаем a=d.c, d0=d.b.
    a, d0, B = symbols("a d0 B")
    trace, skew = 4*d0+3*(a+1)/2, 2*d0+a+1
    zero(2*(2*skew-trace)-(a+1))
    zero((B*a+Q(1, 2))-B*(a+1)-(Q(1, 2)-B))
    assert 4*Q(1, 2)+Q(1, 2) == Q(5, 2)
    print("Singular spatial block: B=1/2 contradicts 4B+1/2=0")
    # bad 2 = pi/2 modulo pi, bad 1 = pi, 0 = zero, g = regular.
    double = {"2": "1", "1": "0", "0": "0", "g": "g"}
    # g may map to a bad coordinate under doubling. The next count
    # uses only the loss of one nonzero component per bad two-step.
    for q in product(double, repeat=3):
        if "1" not in q and "2" not in q:
            continue
        nnz = sum(x != "0" for x in q)
        upper = sum(double[double[x]] != "0" for x in q)
        assert upper <= nnz-1
    print("Bad nodes: at most three successive two-step losses of support")

def check_nonzero_lambda():
    # Строка мерки требует sum chi*s*c = L*lambda.
    x, y, z, L, si, sj, sk, lam = symbols("x y z L si sj sk lam")
    ci = lam*(L-y)/((x-y)*si)
    cj = lam*(L-x)/((y-x)*sj)
    zero((si*ci+sj*cj-lam).cancel())
    zero((x*si*ci+y*sj*cj-L*lam).cancel())
    ti, tj, tk = (1-x)/si, (1-y)/sj, (1-z)/sk
    al_i, al_j = ti*lam*(L-x)/2, tj*lam*(L-y)/2
    R = x*ci/(y*cj)
    Bi = L-y-(1-x)*(L-x)/(2*x)
    Bj = L-x-(1-y)*(L-y)/(2*y)
    V = lam*Bi/si
    zero(((x-y)*x*ci-x*V-al_i).cancel())
    zero(((y-x)*y*cj-y*lam*Bj/sj-al_j).cancel())
    zero((V+R*lam*Bj/sj-
          lam/si*(L-y)/y*(y*Bi/(L-y)-x*Bj/(L-x))).cancel())
    zero((2*x*Bi-2*y*Bj-(x-y)*(3*L+1-x-y)).cancel())
    # Полный ненулевой носитель n. Сравниваем x,y и x,z в равенстве (7).
    n = symbols("n")
    K = (y-x)*(x-z)*n/y
    K2 = (z-x)*(x-y)*n/z
    zero(((1/x-1/y)*(x-z)*n-K/x).cancel())
    zero((y*K-z*K2).cancel())
    # Для носителя из двух мест подставляем матрицу Gamma с Gamma*n=0
    # в исходные строки, не в их свертки.
    A, d, q = symbols("A d q")
    gr = Matrix([[A, -R*A, d], [-R*A, R*R*A, -R*d], [d, -R*d, q]])
    D = diag(x, y, z)
    s = Matrix([si, sj, sk])
    a = Matrix([ci, cj, 0])
    u = Matrix([ti, tj, tk])
    E = eye(3)
    vv = V*gr[:, 0]
    zero((gr*D*a).applyfunc(lambda v: v.cancel()))
    rows = [wedge(E[:, r], vv) - a[r]*(D*gr-gr*D)
            + u[r]*wedge(a[r]*s-lam*E[:, r], gr[:, r])/2
            for r in range(3)]
    zero((rows[2][2, 0]-V*A+lam*tk*d/2).cancel())
    zero((rows[0][1, 2]/(ci*R*d)
          -(y-z+ti*(sj/R+sk*A/d)/2)).cancel())
    zero((rows[1][0, 2]/(-cj*d)
          -(x-z+tj*(si*R-sk*R*A/d)/2)).cancel())
    # В этой нормировке d/A=2 Bi/(si tk) и d/A=-2 R Bj/(sj tk).
    irow = rows[0][1, 2]/(ci*R*d)
    jrow = rows[1][0, 2]/(-cj*d)
    zero((irow.subs(d, 2*A*Bi/(si*tk))
          - (y*Bi/(L-y)-z+(1-x)*(1-z)/(4*Bi))).cancel())
    zero((jrow.subs(d, -2*A*R*Bj/(sj*tk))
          - (x*Bj/(L-x)-z+(1-y)*(1-z)/(4*Bj))).cancel())
    zero(((1-x)*(L-x)/x-(1-y)*(L-y)/y
          -(y-x)*(L-x*y)/(x*y)).cancel())
    # w=1. Сумма диагональных и внесенных поправок дает G+a.
    G, a0, R0, sc = symbols("G a R sc")
    d0 = -3*R0*lam/2
    ell = a0+2*R0*lam
    left = -3*R0*sc
    right = 2*d0+G+ell-2*R0*sc-R0*sc+lam*R0
    zero(right-left-G-a0)
    print("Nonzero divergence: w=1 gives G+a=0, w=0 requires x*y=L>1")


def check_full_block():
    g = frame()
    W = [zeros(4) for _ in range(4)]
    for r in range(4):
        for i, j in combinations(range(4), 2):
            W[r][i, j] = symbols(f"w{r}{i}{j}")
            W[r][j, i] = -W[r][i, j]
    v = sum(((g*W[j])[:, j] for j in range(4)), zeros(4, 1))
    Z = [W[j]*g for j in range(4)]
    E = eye(4)
    for n in range(4):
        contracted = 0
        for m in range(4):
            B = wedge(E[:, m], E[:, n])
            values = [B*Z[j].T*(-1)-Z[j]*B for j in range(4)]
            for r in range(4):
                exact = sum(values[j][r, j] for j in range(4))
                zero(exact-E[r, m]*v[n]+E[r, n]*v[m]+Z[n][r, m]-Z[m][r, n])
                if r == m:
                    contracted += exact
        zero(contracted-2*v[n])
    print("Angular block on both measures: contraction gives 2*v")
    # Проверка в точке четности. При z=0 остается только пассивный столбец.
    for r, half_cos in enumerate((0, 0, 0, 1)):
        for i, j in combinations(range(4), 2):
            B = wedge(E[:, i], E[:, j])
            zero(half_cos*(B*g*W[3]-W[3]*g*B)[r, 3])
    print("At (pi,pi,pi) with z=0 all six X3 components are unseen by angular rows")


def check_averages():
    # Квадрат среднего на двоичном кубе, все начала. Границы (14)
    # мультиаффинны по трем cos^2(k/2), проверяем вершины.
    for a, b, c in product((0, 1), repeat=3):
        delta = 4*(3-a-b-c)
        assert Q(delta, 12) <= 1-a*b*c <= Q(delta, 4)
    # Фаза k=(pi/3,pi,0) без комплексной арифметики.
    # Числа в строке — дважды действительная часть exp(i*pi*n/3).
    values = (2, 1, -1, -2, -1, 1)
    def df(i, j):
        return (-1)**j*(values[(i+1) % 6]-values[(i-1) % 6])

    for n in range(3):
        i = 2*n
        old = values[(i+2) % 6]-values[(i-2) % 6]
        assert old == df(i+1, 0)+df(i-1, 0)
        assert sum(df(i+r, j) for r, j in product(range(2), repeat=2)) == 0
    assert values[4]-values[0] != 0
    print("All-start means: sharp multipliers 1/12 and 1/4, old angular minor survives")
    # Два коммутирующих дифференцирования от чистого градиента в (11).
    from sympy import Function, diff
    u = symbols("r0:3")
    v, w = [Function(name)(*u) for name in ("v", "w")]
    for i, j in combinations(range(3), 2):
        zero(diff(v*diff(w, u[j]), u[i])-diff(v*diff(w, u[i]), u[j])
             -diff(v, u[i])*diff(w, u[j])+diff(v, u[j])*diff(w, u[i]))
    print("Continuum gradient contribution: exact divergence for every pair")

if __name__ == "__main__":
    check_units()
    check_angular()
    check_exception()
    check_nonzero_lambda()
    check_full_block()
    check_averages()
