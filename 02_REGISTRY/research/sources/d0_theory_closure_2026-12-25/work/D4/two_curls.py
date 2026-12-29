"""Две свёртки углов. Непустые открытые участки и проверки размерностей."""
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

from functools import lru_cache
from itertools import combinations

H = ns['compact']
boost = [2, 4, 5]
G = sp.Matrix([[-3, 1, 1, 1], [1, -4, 1, 2], [1, 1, -3, 2], [1, 2, 2, 4]])
cols = [i for i in range(17, 45) if i not in (17, 18, 20)]
rows = list(range(17)) + [17+6*i+j for i in range(3) for j in boost] + [44]
rat = sp.Rational


def angle(a):
    return 2*a/(1-a*a)


def rank(a):
    return a.to_DM().rank()


def cut(m, seed, count=2):
    # Целые столбцы в локальном ядре. Коэффициенты обычные целые
    # с индексами 1..5 на 1..3, без источника случайных чисел.
    def f(i, j):
        k = ((i+1)*13+(j+2)*17+(seed+1)*37) % 257
        return (pow(int(k), 13, 257) % 73)-36
    a = sp.Matrix(m.cols, m.cols-count, f)
    assert rank(a) == a.cols
    return m*a


def raw(t, g=G):
    t = list(t)+[sp.S.Zero]
    c = [1/(1+a*a) for a in t]
    s = [2*a*b for a, b in zip(t, c)]
    h = H(g, s, c, t)
    # Часть строк K и z_3 не видит свободных приращений
    # подготовленного репера (A_{i3}=0, i<3).
    left = h.extract(rows[17:], [j for j in range(17) if j not in (3, 7, 11)])
    assert left.is_zero_matrix
    q = h.extract(rows, cols)
    k = sp.Matrix.hstack(*q.nullspace())
    d = 6-sp.Matrix([s[:3], [s[i]*c[i] for i in range(3)]]).rank()
    assert k.cols == d
    # В центре ребра W, первый пространственный блок убран калибровкой.
    w0 = sp.zeros(6, k.cols)
    for i, j in enumerate(boost):
        w0[j, :] = k[i, :]
    w = [w0, k[3:9, :], k[9:15, :], k[15:21, :]]
    curvature = sp.Matrix.vstack(*[s[i]*w[j]-s[j]*w[i]
                                  for i, j in combinations(range(4), 2)])
    assert rank(curvature) == d
    assert rank(k.extract([6, 12, 18], range(k.cols))) == 3
    return k[:21, :]


@lru_cache(None)
def keep(t):
    return raw(t)


def tr(t):
    x = [(1-p*p)/(1+p*p) for p in t]
    return sp.diag(*([x[0]]*3 + [x[1]]*6 + [x[2]]*6 + [1]*6))


def group(name, t, subset=None):
    p = tuple(map(angle, t))
    qs = list(product(*[(a, -1/a) if a else (a,) for a in t]))
    if subset:
        qs = [q for q in qs if subset(q)]
    assert len(set([p] + qs)) == 1+len(qs)
    b = [keep(p)] + [tr(q)*keep(q) for q in qs]
    joint = sp.Matrix.hstack(*(cut(m, i) for i, m in enumerate(b)))
    n = rank(joint)
    print(name, 'sites', len(b), 'columns', joint.cols, 'rank', n)
    assert n == joint.cols
    if name == 'torus':
        # Отрицательный контроль на той же подстановке и без хранения y.
        a = [cut(m, i, 1) for i, m in enumerate(b)]
        m = sp.Matrix.hstack(*a[1:])
        print('one row: children and all', rank(m), rank(m.row_join(a[0])))
        assert rank(m) == 21
    return b


def line(f):
    # Четыре угла внуков над одной прямой.
    t = rat(1, 3)
    a = angle(t)
    b = (t-1)/(t+1)
    z = (angle(a), a, -1/a, t, -1/t, b, -1/b)
    assert len(set(z)) == 7
    ts = [(x,)*f+(sp.S.Zero,)*(3-f) for x in z]
    c = [cut(keep(v), i) for i, v in enumerate(ts)]
    mat = sp.zeros(63, 21)
    for i in range(3):
        sl = slice(21*i, 21*(i+1))
        mat[sl, 3*i:3*(i+1)] = c[i]
        for j in (2*i+1, 2*i+2):
            assert angle(z[j]) == z[i]
            mat[sl, 3*j:3*(j+1)] = -tr(ts[j])*c[j]
    n1 = rank(mat[:21, :9])
    n2 = rank(mat)
    print('line', f, 'first', n1, '/ 9, second', n2, '/ 21')
    assert n2 == 21
    if f == 1:
        assert n1 == 7
        jj = [i for i in range(63) if i % 21 >= 3]
        drop = mat.extract(jj, range(21))
        print('axis without active boost on first edge', rank(drop), '/ 21')
        assert rank(drop) < 21


def shifts():
    def component(u, i):
        a, b, c = u[i], u[(i+1) % 3], u[(i+2) % 3]
        return (-3+2*b+4*c) if a else 2*(b-c)
    return ([tuple(component(u, i) for i in range(3)) for u in product((0, 1), repeat=3)]
            + [tuple(2*int(i == j) for i in range(3)) for j in range(3)])


def interp():
    s = shifts()
    assert len(set(s)) == 11
    assert len({tuple(x % 2 for x in v) for v in s[:8]}) == 8
    assert all({v[i] for v in s} == set(range(-3, 4)) for i in range(3))
    print('shifts', len(s), 'parities', 8, 'axis powers', 7, 'weights', 2*18*len(s))
    assert 25*9 < 256
    for q in [(rat(1, 3), rat(1, 5), 0), (rat(1, 3), rat(1, 3), rat(1, 3))]:
        u = [sp.cancel((1+sp.I*t)/(1-sp.I*t)) for t in q]
        # Квадраты u во всех трёх индексах — родитель.
        assert any(x*x != x**4 and sp.simplify(x*x-x**4) != 0 for x in u)
        assert sp.simplify(sum(x-1 for x in u)) != 0
    # Чистая чётность теряется в безразмерном синусе.
    ang = [sp.pi]*3+[sp.S.Zero]
    c = [sp.cos(a/2)**2 for a in ang]
    assert all(sp.sin(a) == 0 for a in ang)
    assert all(c[i] == 0 for i in range(3))
    print('parity: root sin = 0, each child has 3 nonzero sines')
    for sign in product((1, -1), repeat=3):
        assert all(sp.sin(a*sp.pi/2) != 0 for a in sign)


def isolated():
    # Одна пара на каждой из трёх прямых, период три.
    x = -sp.sqrt(3)
    for f in range(1, 4):
        t = (x,)*f+(sp.S.Zero,)*(3-f)
        p = tuple(map(angle, t))
        a, b = keep(p), tr(t)*keep(t)
        r = rank(a.row_join(b))
        print('period 3, f', f, 'sum of two spaces', r)
        assert r >= 6
    # При пересечении со специализацией без сдвига ось требует осторожности.
    z = (sp.Integer(2), sp.S.Zero, sp.S.Zero)
    g = sp.diag(-1, -1, -1, 1)
    a = raw(tuple(map(angle, z)), g)
    b = tr(z)*raw(z, g)
    assert rank(a.row_join(b)) == 5
    print('zero shift: axis sum', 5, '< 6')


def symbolic_line():
    names = sp.symbols('g:10')
    b = sp.zeros(4)
    for m, (i, j) in enumerate((i, j) for i in range(4) for j in range(i, 4)):
        b[i, j] = b[j, i] = names[m]
    s0, c0, t0 = sp.symbols('s C t')
    def verify(f, g, w):
        T = H(g, [s0]*f+[0]*(4-f), [c0]*f+[1]*(4-f), [t0]*f+[0]*(4-f))
        a = (T*w).extract(rows, [0]).applyfunc(sp.cancel)
        assert a.is_zero_matrix
    u = ns['skew'][3][:3, :3]
    v, beta = -u[:, 1], b[:3, 3]/b[3, 3]
    w = sp.zeros(45, 1)
    for i in range(3):
        for j, k in enumerate(boost):
            w[17+6*i+k] = (beta[i]*v - (u if i == 1 else sp.zeros(3))*beta)[j]
    w[17+6+3] = 1
    for j, k in enumerate(boost):
        w[35+k] = v[j]
    verify(1, b, w)
    for f in (2, 3):
        w = sp.zeros(45, 1)
        p = sp.zeros(3)
        for i in range(f):
            a, j = (i+1) % 3, (i+2) % 3
            p[a, j], p[j, a] = 1, -1
        for k, (i, j) in enumerate(ns['pairs']):
            if j < 3:
                w[35+k] = p[i, j]
        for i in range(3):
            for j, k in enumerate(boost):
                w[17+6*i+k] = -p[j, i]
        verify(f, sp.diag(-1, -1, -1, 1), w)
    print('three line witnesses: identities in the phase, axis for symbolic g')


def main():
    symbolic_line()
    interp()
    isolated()
    group('torus', tuple(map(sp.Integer, (3, 4, 5))))
    group('plane 0', (sp.Integer(2), sp.Integer(3), sp.S.Zero))
    group('plane 11', tuple(map(sp.Integer, (2, 2, 3))),
          lambda v: v[0] == v[1])
    for f in (1, 2, 3):
        line(f)


if __name__ == '__main__':
    main()
