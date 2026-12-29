"""C2. Внутренние строки в начале спектра и точный пример для шага репера."""
from itertools import product
import sympy as sp
from c2_symbol import compact, I, axes, pairs


def principal():
    """Старший член системы в единицах разности. Здесь все четыре s независимы."""
    g = sp.symbols('g0:4')
    s = sp.symbols('s0:4')
    G = sp.diag(*g)
    H = compact(G, s, [sp.Integer(1)]*4, [sp.Integer(0)]*4)
    A = H[17:, 17:]
    det = A.det(method='domain-ge').factor()
    assert det == 81*2**24*sp.prod(g)**7
    Y = -(A.inv(method='DM')*H[17:, :17])[24:, :]
    assert Y[:, :16].applyfunc(sp.cancel).is_zero_matrix
    assert Y[:, 16] == 4*G.inv()*sp.Matrix(s)
    assert H[16, 41:] == -3*sp.Matrix(s).T
    print('principal: det28 =', det, 'y from A = 0, y from p = 4 g^-1 s, p row = -3s')


def tent_table(j, exponent):
    """Точная периодическая функция в узлах n/2^j."""
    N = 2**j
    f = []
    for n in range(N):
        total = 0
        for m in range(j):
            r = n*2**m % N
            total += sp.Rational(min(r, N-r), N*2**int(sp.ceiling(exponent*m)))
        f.append(total/64)
    return f


def loops(f, broken=False):
    """При K=y=0, обе ℓ=1. Проверяются сдвиги и производные по каждому ребру.

    Точки, отличающиеся сдвигом вдоль слоя, эквивалентны. Каждое слагаемое
    ребра вносится по индексу его начала и номеру оси со знаком обхода.
    """
    N = len(f)
    l = (1, -1, 1, 0)
    E = sp.Matrix([[0, 0, 0, -1], [4, 1, 1, 0], [1, 3, 1, 0], [1, 0, 3, 0]])
    Z = E*sp.Matrix([1, 1, 0, 0])
    a = [E+q*Z*sp.Matrix([l]) for q in f]
    if broken:
        a[0][1, 0] += sp.Rational(1, 64)
    assert all(e.det() > 0 and all((x*N**6).q == 1 for x in e) for e in a)
    # Для 48 направленных петель старые строки e и Φ тождественно нулевые
    # при любых e и ℓ, если K=y=0. Производные по y исчезают при τ=0.
    co = [e.inv() for e in a]
    diag = [e.det() for e in a]
    grad = [[[0]*6 for _ in I] for _ in f]
    shifts = 0
    for n in range(N):
        b = co[n]
        for r, t in axes:
            G = [2*diag[n]*(b[r, i]*b[t, j]-b[r, j]*b[t, i]) for i, j in pairs]
            for u, w in product((1, -1), repeat=2):
                x, dis = n, [0]*4
                for k, sign in [(r, u), (t, w), (r, -u), (t, -w)]:
                    y = (x+sign*l[k]) % N
                    for i in I:
                        dis[i] += sign*(a[x][i, k]+a[y][i, k])
                    edge = grad[x if sign > 0 else y][k]
                    for h, val in enumerate(G):
                        edge[h] += sign*u*w*val
                    x = y
                assert x == n
                shifts += int(any(dis))
    return shifts, sum(int(w != 0) for item in grad for ar in item for w in ar)


def jitter():
    gamma = sp.Rational(1, 2)
    f = tent_table(5, gamma)
    assert f[::2] == tent_table(4, gamma)
    counts = loops(f)
    bad = loops(f, True)
    assert counts == (0, 0) and all(bad)
    print("rough: 32 layers x 48 loops; nonzero shifts and K rows", counts,
          "one altered entry", bad)
    for r in (gamma, sp.Rational(3, 4)):
        vals = []
        for j in (4, 8, 12, 16, 32, 64):
            df = sum(sp.Rational(2**m, 2**(j+int(sp.ceiling(r*m)))) for m in range(j))/64
            vals.append(float(df*2**(j//2)))
        print('gamma', r, 'f(h)/sqrt(h) for j=4,8,12,16,32,64:',
              ' '.join('%.7g' % v for v in vals))
        if r == gamma:
            assert min(vals) >= 1/128
        else:
            assert vals[-1] < vals[0]/1000


def telescoping():
    """Разности по одной координате, без переноса сетки или замены весов."""
    N = 128
    h = sp.Rational(1, N)
    u = tent_table(7, sp.Rational(3, 4))
    v = [a*(n % 7-3) for n, a in enumerate(tent_table(7, sp.Rational(1, 2)))]
    def D(t):
        return [(u[(i+t) % N]-u[i])/(t*h) for i in range(N)]
    def pair(a, b):
        return h*sum(x*y for x, y in zip(a, b))
    S = 0
    for t in (1, 2, 4, 8, 16):
        weight = [v[i]-v[i-t] for i in range(N)]
        d = pair(weight, D(t))/2
        assert pair(v, D(t))-pair(v, D(2*t)) == d
        S += d
    assert S != 0 and pair(v, D(1)) == S+pair(v, D(32))
    print("single grid: 5 dyadic identities, sum =", S)


if __name__ == '__main__':
    principal()
    jitter()
    telescoping()
