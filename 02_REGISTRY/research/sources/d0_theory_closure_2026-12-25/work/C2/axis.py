"""C2. Ось без сдвига при свободном общем поле."""
from itertools import product
import sympy as sp
from c2_symbol import reduce_line, pairs


def check():
    a, b, d, f, j, l, t = sp.symbols('a b d f j l t')
    g = sp.Matrix([[a, b, d, 0], [b, f, j, 0], [d, j, l, 0], [0, 0, 0, t]])
    v = sp.Matrix([0, d, -b, 0])
    L = g*v
    C, s = sp.symbols('C s')
    M = reduce_line(g, [s, 0, 0, 0], [C, 1, 1, 1])
    B = sp.zeros(4, 3)
    for r in range(1, 4):
        B[0, r-1] = L[r]/(4*s)
        for i in range(1, 4):
            B[i, r-1] = (C-sp.Rational(5, 4))*v[i]*g[0, r]/s
    assert B[:, 2].is_zero_matrix and B[1:, :].trace() == 0
    V = [*B]
    for r in range(1, 4):
        e = sp.eye(4)[:, r]
        W = (e*v.T-v*e.T)/4
        V += [W[i, j] for i, j in pairs]
    V += [*v, 0, -3*L[1]/4, -3*L[2]/4]
    Y = (M*sp.Matrix(V)).applyfunc(lambda y: sp.cancel(y).subs(s**2, 4*C*(1-C)).expand())
    bad = [(i, x) for i, x in enumerate(Y) if x != 0]
    assert not bad, bad[:3]
    print('axis: 45 lifted rows for symbolic shift-free g = 0')
    # В столбцах d_i = A_ii дочерней волны. Масштабы b_i/b_j сняты построчно.
    c = [sp.Rational(1, 2), 1, 1]
    cols = []
    for k in product((1, -1), repeat=3):
        if k[1:] == (1, 1):
            continue
        x = [a*r for a, r in zip(c, k)]
        u = [4+sum(x)-r for r in x]
        for z in ([u[1], -u[0], 0], [u[2], 0, -u[0]]):
            cols.append(sp.Matrix([k[i]*k[r]*z[i] for i in range(3) for r in range(3)]))
    A = sp.Matrix.hstack(*cols)
    rows = A.rref()[1]
    det = A[:, list(rows)].det()
    assert len(rows) == 9 and det
    print('axis: six lateral children, rank 9; columns', rows, 'det', det)


if __name__ == '__main__':
    check()
