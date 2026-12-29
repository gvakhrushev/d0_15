"""Д19. Двоичная передача, две срезки и точный осевой оператор."""
from itertools import combinations, product
import sympy as s

I = range(4)
T = range(3)
pairs = list(combinations(I, 2))
alpha = s.Matrix([1, 3, 9])
p = s.Matrix([3, -1, 0])
q = s.Matrix([9, 0, -1])


def wedge(i, j):
    a = s.zeros(4)
    a[i, j], a[j, i] = 1, -1
    return a


def geometric():
    assert p.cross(q) == alpha
    assert min(abs(sum(e*a for a, e in zip(alpha, b))) for b in
               product((-1, 0, 1), repeat=3) if any(b)) == 1
    a, b, c = v = s.symbols('a b c')
    mat = s.Matrix([[1, t, 2*t**3-t] for t in v])
    assert s.expand(mat.det() - 2*(b-a)*(c-a)*(c-b)*sum(v)) == 0
    a, b, c = a, b, -a-b
    assert s.expand((b-c)**2 - 2*(a*a+b*b+c*c)+3*a*a) == 0
    x, y, z = s.symbols('x y z')
    det = s.Matrix([[1, x, x**2], [1, y, y**2], [1, z, z**2]]).det()
    assert s.expand(det - (y-x)*(z-x)*(z-y)) == 0
    # Граница с одной или несколькими компонентами π у 8q.
    assert 3*s.Rational(65, 81) > s.Rational(3, 2)
    assert s.cos(s.pi/8) < s.sqrt(8)/3
    assert 1-s.sqrt(8)/3 < s.cos(3*s.pi/8)
    # Родители с t=π дают несколько знаковых прямых и не входят
    # в обычное обращение трёх столбцов.
    for direction in product((-1, 0, 1), repeat=3):
        if not any(direction):
            continue
        assert s.Matrix.hstack(p, q, s.Matrix(direction)).det()
        assert sum(a*e for a, e in zip(alpha, direction))
        assert sum(a*abs(e) for a, e in zip(alpha, direction)) > 0
    print("doubling and line determinants exact, 26 oriented directions")


def core(W, z, g, sine, cosine, tangent, tests):
    """17 + tests + 4 строки C2, после снятия ненулевых полукосинусов."""
    C = [(1+t)/2 for t in cosine]
    tr = sum((W[i][:, i] for i in I), start=s.zeros(4, 1))
    sz = sum(sine[i]*z[i] for i in I)
    sw = sum(sine[i]*tr[i] for i in I)
    out = []
    for r, a in product(I, repeat=2):
        value = 2*(sine[r]*tr[a] + sum(sine[i]*W[r][i, a] for i in I))
        value += sine[r]*C[a]*z[a]
        out.append(value - (2*sw + C[r]*sz if r == a else 0))
    out.append(sum(sine[i]*(C[i]-sum(C))*z[i] for i in I))
    for r, B in tests:
        M = B*g
        out.append(sum(
            2*(M*W[j]-W[j]*g*B)[r, j]
            + cosine[j]*(M[r, j]*z[j]-M[j, j]*z[r])
            - tangent[r]*sine[j]*(M[r, r]*z[j]-M[j, r]*z[r])/2
            for j in I))
    y = [s.S.Zero]*4
    for r, j in product(I, repeat=2):
        M = W[r]*g
        y[j] += cosine[j]*M[r, j]-tangent[r]*sine[j]*M[r, r]/2
        y[r] -= cosine[j]*M[j, j]-tangent[r]*sine[j]*M[j, r]/2
    return s.Matrix(out+y)


boost = [(i, wedge(m, 3)) for i, m in product(T, repeat=2)]


def axis():
    J = s.Matrix([[0, 1], [-1, 0]])
    h, r, t = s.symbols('s r t')
    g = s.Matrix(4, 4, lambda i, j: s.Symbol('g%d%d' % (min(i, j), max(i, j))))
    G = g[3, 3]
    c = s.Matrix(s.symbols('c1 c2'))
    beta = g[1:3, 3]/G
    z = s.Matrix([0, *c, -beta.dot(c)])
    b = (1-r)*c/2
    gamma = J*(b+c/2)
    U = b*beta.T
    W = [s.zeros(4) for _ in I]
    for i, d in zip((1, 2, 3), [*gamma, s.S.Zero]):
        W[i][1:3, 1:3] = d*J
        mixed = b if i == 3 else U[:, i-1]-d*J*beta
        W[i][1:3, 3] = mixed
        W[i][3, 1:3] = -mixed.T
    vals = core(W, z, g, [h, 0, 0, 0], [r, s.S.One, s.S.One, s.S.One],
                [t, 0, 0, 0], boost)
    assert all(not s.cancel(v) for v in vals[:26]+[vals[29]])
    diff = vals[26:30, :] - s.diag(r, 1, 1, 1)*g*z/2
    assert all(not s.cancel(v) for v in diff)
    print("axis family, symbolic g: 27 rows vanish, y = diag(r,1,1,1)gz/2")


def sign():
    w, t, a, b, c, d = s.symbols('w t a b c d')
    # Ортонормированные касательные индексы, в том числе след y_3.
    x = s.symbols("x:9")
    X = [s.zeros(4)]
    for i in T:
        X.append(sum((x[3*i+j]*wedge(*pair) for j, pair in enumerate(
            ((2, 3), (3, 1), (1, 2)))), start=s.zeros(4)))
    z = s.Matrix([0, c, d, w])
    eq = [2*sum(X[j][i, j] for j in range(1, 4))+z[i] for i in range(1, 4)]
    eq += [2*(X[m][i, 3]+X[3][i, m])+(w if i == m else 0)
           for i, m in product((1, 2), repeat=2)]
    eq += [X[3][1, 3]-a, X[3][2, 3]-b, X[3][1, 2]-t]
    sol = s.solve(eq, (*x, w), dict=True)
    assert sol == [dict(zip((*x, w), (t, 0, b+d/2, 0, t, -a-c/2, b, -a, t, 0)))]
    X = [M.subs(sol[0]) for M in X]
    z = z.subs(sol[0])
    u, v, y, l = s.symbols("u v y l")
    D = s.Matrix([[0, 0, 0, 0], [0, u, v, 0], [0, v, y, 0], [0, 0, 0, -l]])
    Q = sum((X[i]*D*X[j]-X[j]*D*X[i])[i, j]+(X[i]*D)[i, j]*z[j]
            for i, j in product(I, repeat=2))

    def sq(i, j):
        return u*i*i+2*v*i*j+y*j*j
    expected = 2*t*t*(l-u-y) + 2*sq(a+c/4, b+d/4) + 3*sq(c, d)/8
    assert s.expand(Q-expected) == 0
    print("tangential boost equations: unique solution, z_time=0, square exact")


def subdivision():
    v = s.symbols("v0:11")
    m = len(v)
    c = [v[i]+v[i-1] for i in range(m)]
    t = [v[(i+1) % m]+v[i-1] for i in range(m)]
    old, old_r = None, None
    for depth in range(8):
        n = 2**depth
        F = [(c[i], c[(i+1) % m], t[i])[n*j % 3]
             for i in range(m) for j in range(n)]
        R = [(F[i-1]+F[(i+1) % len(F)])/2 for i in range(len(F))]
        if depth:
            assert old == F[::2]
            assert all(s.expand(a-b) == 0 for a, b in zip(R[::2], old_r))
        old, old_r = F, R
    assert any(s.expand(R[i]-F[i]) != 0 for i in range(len(F)))
    # Для запрета замены суммы одной ветвью.
    x = s.Symbol('x')
    r = 2*x*x-1
    plus, minus = (x+r)/(2*x), (x-r)/(2*x)
    assert s.simplify(plus+minus-1) == s.simplify(x*(plus-minus)-r) == 0
    assert not plus.subs(x, s.Rational(1, 2))
    assert s.expand((x+1)*(2*x-1)-(x+r)) == 0
    assert s.expand((1-x)*(2*x+1)-(x-r)) == 0
    print("subdivision: c and cos(k)c retained, symbolic cycle 11, depths 0..7")


def rank(M):
    return M.to_DM().rank()


def chart(u, G):
    """Сборка непосредственно из строк, без импорта C2 или Д4."""
    sn = [2*t/(1+t*t) for t in u]+[s.S.Zero]
    cs = [(1-t*t)/(1+t*t) for t in u]+[s.S.One]
    tg = [*u, s.S.Zero]
    var = s.Matrix(s.symbols("x:25"))
    offs = iter(var[:21])
    W = [sum((next(offs)*wedge(i, j) for i, j in pairs if k or j == 3),
             start=s.zeros(4)) for k in I]
    y = core(W, var[21:, :], G, sn, cs, tg, boost)
    A = y.extract([*range(26), 29], [0]).jacobian(var)
    assert A.shape == (27, 25)
    for m in T:
        M = wedge(m, 3)*G
        lhs = sum(M[i, j]*y[4*i+j] for i, j in product(I, repeat=2))
        rhs = sum(sn[i]*y[17+3*i+m] for i in T)
        assert s.expand(lhs-rhs) == 0
    V = s.Matrix.hstack(*A.nullspace())
    assert V.cols == 4 and rank(V[15:, :]) == 4 and rank(V[15:21, :]) == 3
    U = sum(a*(1+s.I*t)/(1-s.I*t) for a, t in zip(alpha, u))
    row = s.Matrix([[*p, -U]])
    extra = V*s.Matrix.hstack(*(row*V[21:, :]).nullspace())
    assert extra.cols == 3
    assert rank(extra[21:, :]) >= 1 and rank(extra[15:21, :]) >= 1
    return V, extra, cs, sn


def generic():
    G = s.Matrix([[-3, 1, 1, 1], [1, -4, 1, 2], [1, 1, -3, 2], [1, 2, 2, 4]])
    assert G[3, 3] > 0 and (-G.inv()[:3, :3]).is_positive_definite
    seed = [s.Rational(1, t) for t in (3, 4, 6)]
    a, b, _, sn = chart([2*t/(1-t*t) for t in seed], G)
    children = [[], []]
    row = s.Matrix([[*([0]*21), *sn]])
    assert (row*a).is_zero_matrix
    for u in product(*[(t, -1/t) for t in seed]):
        C, D, co, _ = chart(u, G)
        M = s.diag(*([co[0]]*3+[co[1]]*6+[co[2]]*6+[1]*10))
        for group, V in zip(children, (C, D)):
            group.append(M*V)
    for tag, group, parent in zip(("27", "27+first"), children, (a, b)):
        child = s.Matrix.hstack(*group)
        assert (row*child).is_zero_matrix
        assert rank(child) == rank(child.row_join(parent)) == 24
        print(tag, "parent", parent.cols, "children", child.cols,
              "rank child = rank joint = 24, choices", child.cols-24)


if __name__ == "__main__":
    geometric()
    axis()
    sign()
    subdivision()
    generic()
