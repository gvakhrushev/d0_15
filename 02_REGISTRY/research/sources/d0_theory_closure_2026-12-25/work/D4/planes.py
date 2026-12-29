"""16 плоскостей источника. Точные миноры для F из исходных строк C2."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sympy as sp

here = Path(__file__).resolve().parent
ref = 'e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1'
name = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py'
digest = '85751b00662d3c6ad564d8adae5ceba098b8e18470c257f8773c368aaeebab56'
path = here.parent/'C2'/'c2_symbol.py'
if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest:
    src = path.read_bytes()
else:
    src = subprocess.check_output(['git', 'show', ref+':'+name], cwd=here)
if sha256(src).hexdigest() != digest:
    raise ValueError("C2 source differs")
ns = {'__name__': 'c2_frozen'}
exec(compile(src, name, 'exec'), ns)
from itertools import combinations

H = ns['compact']
G = sp.Matrix([[-3, 1, 1, 1], [1, -4, 1, 2], [1, 1, -3, 2], [1, 2, 2, 4]])
weak = list(range(35)) + list(range(41, 45))  # все строки, кроме K_3
cols = list(range(17)) + list(range(23, 45))  # W_0=0
rat = sp.Rational


def directions():
    def orient(v):
        a = next(x for x in v if x)
        return tuple((1 if a > 0 else -1)*x for x in v)

    lines = sorted({orient(v) for v in product((-1, 0, 1), repeat=3) if any(v)})
    planes = {}
    zero = 0
    for a, b in combinations(lines, 2):
        n = tuple(sp.Matrix(a).cross(sp.Matrix(b)))
        # Словарь коэффициентов у U(t+p) ^ V(w+q).
        d = {}
        for i, sign in product(range(3), (-1, 1)):
            k = sign*a[i], sign*b[i]
            d[k] = d.get(k, 0) + sign*n[i]
        if not any(d.values()):
            zero += 1
            assert 0 in n
        else:
            assert 0 not in n
            planes.setdefault(orient(n), []).append((a, b))
    assert (len(lines), zero, len(planes)) == (13, 54, 16)
    assert sorted(map(len, planes.values())) == [1]*12+[3]*4
    for n, pairs in planes.items():
        assert sorted(map(abs, n)) == [1, 1, 1 if len(pairs) == 3 else 2]
    print('directions=13 pairs=78 cancelled=54 remaining=24 planes=4*111+12*211')


def add(a, b):
    return (a+b)/(1-a*b)


def twice(a):
    return add(a, a)


def basis(t):
    # Сначала уничтожаем только 11 мешающих степеней свободы A,p.
    t = [*t, sp.S.Zero]
    c = [1/(1+u*u) for u in t]
    s = [2*u*v for u, v in zip(t, c)]
    M = H(G, s, c, t).extract(weak, cols)
    left = sp.Matrix.hstack(*M[:, :17].T.nullspace()).T
    assert left.rows == 39-11
    R = left*M[:, 17:]
    V = sp.Matrix.hstack(*R.nullspace())
    assert V.shape == (22, 3) and (R*V).is_zero_matrix
    return V[:18, :]


def test_surface(name, q, signs):
    P = basis(list(map(twice, q)))
    C = []
    for flags in signs:
        v = [a if not flag else -1/a for a, flag in zip(q, flags)]
        weights = sum([[2*(1-u*u)/(1+u*u)]*6 for u in v[1:]], []) + [2]*6
        C.append(sp.diag(*weights)*basis(v))
    T = sp.Matrix.hstack(P, *C)
    rank = T.to_DM().rank()
    print(name, 'blocks', 1+len(C), 'rank', rank, 'of', T.cols)
    assert rank == T.cols


def surfaces():
    p, q = rat(1, 3), rat(1, 5)
    test_surface('111', [add(p, q), p, q],
                 [(i ^ j, i, j) for i, j in product(range(2), repeat=2)])
    test_surface('211', [p, q, add(twice(p), q)],
                 [(i, j, j) for i, j in product(range(2), repeat=2)])
    p = rat(1, 4)
    t = [sp.S.Zero, p, twice(p), add(p, twice(p))]
    for v in [(1, 1, 2), (1, 1, 3), (1, 2, 0)]:
        test_surface(str(v), [t[i] for i in v],
                     [(0, 0, 0), tuple(i % 2 for i in v)])


def line(f, x):
    # На линии умножили B, lambda на sin q, первые 17 строк поделили на sin q.
    # t_i встречается лишь в t_i*s_j. На активных t_i*s_j=1-x.
    s = [sp.S.One]*f + [sp.S.Zero]*(4-f)
    c = [(1+x)/2]*f + [sp.S.One]*(4-f)
    t = [1-x]*f + [sp.S.Zero]*(4-f)
    keep = [4*i+j for i in range(3) for j in (1, 2, 3)] + list(range(23, 45))
    L = sp.zeros(45, 3)
    L[41:45, 0] = sp.Matrix(s)
    L[42, 1] = L[43, 2] = 1
    return H(G, s, c, t)[:, keep].row_join(L).extract(weak, range(34))


rows = [2, 5, 8] + list(range(9, 27)) + [32, 33]
take = sp.eye(34).extract(rows, range(34))


def send(f, x):
    return sp.diag(*([2*x]*3 + [2*x]*6 + ([2*x] if f == 3 else [2])*6
                     + [2]*6 + [8*x*x] + ([8*x*x] if f == 3 else [4*(1+x)])))


def subtree(f, x, depth, keep_T=True):
    V = sp.Matrix.hstack(*line(f, x).nullspace())
    assert V.shape == (34, 5)
    if depth:
        y = sp.sqrt((1+x)/2)
        children = sp.Matrix.hstack(*(subtree(f, u, depth-1, keep_T) for u in (y, -y)))
        if keep_T:
            assert children.rank() == children.cols
        else:
            children = sp.Matrix.hstack(*children.columnspace())
        B = take*V if keep_T else (take*V)[:-2, :]
        ns0 = B.row_join(children).nullspace()
        if not ns0:
            return sp.zeros(B.rows, 0)
        V = V*sp.Matrix.hstack(*ns0)[:V.cols, :]
    U = send(f, x)*take*V
    if not keep_T:
        U = U[:-2, :]
    assert U.rank() == V.cols == V[9:27, :].rank()
    return U


def one_odd(f):
    x = sp.Symbol('x')
    node = line(f, x)
    P = node.subs(x, 2*x*x-1)
    U = sp.diag(P, node).col_join(take.row_join(-send(f, x)*take))
    # Порядок три. В частности, родительский синус противоположен дочернему.
    test = U.subs(x, -sp.S.Half)
    piv = test.T.to_DM().rref()[1]
    assert len(piv) == 68
    no_T = test[:-2, :].rank()
    print('f', f, 'period 3 rank', len(piv), 'without T', no_T)
    print('rows', *piv)
    p = sp.Poly(U.extract(piv, range(68)).to_DM().det().as_expr(), x)
    assert p.degree() == {2: 17, 3: 19}[f]
    print('degree', p.degree())
    for q, m in p.factor_list()[1]:
        n = q.count_roots(-1, 1)
        print('  factor', q.as_expr(), 'multiplicity', m, 'roots in [-1,1]', n)
        assert n < q.degree() or q.monic().as_expr() in (x, x-1)


def check_at_child(q):
    # Точное раскрытие 39 строк в окрестности, без предела вдоль прямой.
    t = [*q, sp.S.Zero]
    c = [1/(1+u*u) for u in t]
    s = [2*u*v for u, v in zip(t, c)]
    M = H(G, s, c, t)
    A = sp.Matrix(4, 4, sp.symbols('a0:16'))
    p = sp.Symbol('p')
    tau = -A[3, 3]
    zeta = [(A[i, 0]-tau*int(i == 0))/s[0] for i in range(3)]
    B = sp.zeros(4)
    for i in range(3):
        for j in (1, 2, 3):
            B[i, j] = A[i, j]-tau*int(i == j)-zeta[i]*s[j]
    J = A.trace()+p+A[3, 3]
    L = tau*(sum(c)-2)+sum(c[i]*s[i]*zeta[i] for i in range(3))+sum(c)*p
    U = M[:, :17]*sp.Matrix([*A, p])-M[:, :16]*sp.Matrix(list(B))
    for j in range(4):
        U[41+j] -= s[j]*(c[0]*(J-B.trace())-L)
        U[41+j] -= s[j]*(c[j]-c[0])*(J-B.trace())
    assert U[weak, :].applyfunc(sp.expand).is_zero_matrix
    x = [2*u-1 for u in c]
    for j in (1, 2):
        assert (2*s[j]*x[j]*(x[j]**2-x[0]**2)
                == 8*x[j]*(c[j]+c[0]-1)*s[j]*(c[j]-c[0]))


def pure():
    # Проверяем тождества §4 на независимых символах диагонали и векторов.
    from sympy import Matrix as mat
    g = sp.diag(*sp.symbols('g0:4'))
    t = [rat(1, 3), rat(-1, 5), rat(2, 3), sp.S.Zero]
    c = [1/(1+u*u) for u in t]
    s = sp.Matrix([2*u*v for u, v in zip(t, c)])
    C = sp.diag(*c)
    M = H(g, s, c, t)
    pairs = ns['pairs']
    es = sp.eye(4)
    e = es[:, 3]

    def vec(W, z):
        out = mat([0]*17+[R[i, j] for R in W for i, j in pairs]+list(z))
        assert (M*out)[:17, :].applyfunc(sp.expand).is_zero_matrix
        return out

    def wedge(v):
        return v*e.T-e*v.T

    transverse = mat.hstack(*(es[:, i]-s[i]/s[0]*es[:, 0] for i in (1, 2)))

    def test(name):
        D = sp.zeros(4)
        D[:, 1:3] = transverse*mat(2, 2, sp.symbols(name+'0:4'))
        return vec([wedge(D[:, i]) for i in range(4)], 2*D.trace()*e), D

    w = mat([*s[:3, :].cross((C*s)[:3, :]), 0])
    v = -C*w/2
    X = vec([sp.zeros(4)]*3+[wedge(v)], w)
    A, V = test('a')
    B, P = test('b')
    assert sp.expand(((A+X).T*M*B)[0]-2*g[3, 3]*((P*V).trace()+P.trace()*V.trace())) == 0
    R = mat(4, 4, lambda i, j: sum(sp.LeviCivita(i, j, k, 3)*s[k] for k in range(3)))
    u = sp.Matrix.hstack(R[:, 1], R[:, 2]).gauss_jordan_solve(v)[0]
    Y = vec([sp.zeros(4), R*u[0], R*u[1], sp.zeros(4)], w)
    assert sp.expand((Y.T*M*X-w.T*C*g*(3*C/2-es)*w)[0]) == 0


if __name__ == '__main__':
    for angles in ((1, 1, 0), (1, 1, 1), (1, 2, -3), (3, -1, 0)):
        check_at_child([rat(a, 5) for a in angles])
    pure()
    print('39 rows expansion, T transfer, two pure boost pairings: exact')
    directions()
    surfaces()
    for f in (2, 3):
        x = 2*(2*rat(3, 5)**2-1)**2-1
        counts = [subtree(f, x, l).cols for l in range(3)]
        no_T = subtree(f, x, 2, False).cols
        print('f', f, 'dimensions at depths 0..2', counts, 'without T', no_T)
        assert counts == [5, 2, 0] and no_T > 0
        one_odd(f)
