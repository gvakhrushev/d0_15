"""C2. Проверка миноров на линиях, включая предельные возмущения."""
import sympy as sp
from c2_symbol import reduce_line

C, s, c, b = sp.symbols('C s c b')
# Номера начиная с нуля. Три набора по 35 строк из общей матрицы.
rows = {
    1: [1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15, 16, *range(23, 45)],
    2: [0, 2, 3, 4, 6, 7, 8, 10, 11, 12, 14, 15, 16, *range(17, 23), *range(29, 45)],
    3: [0, 1, 3, 4, 5, 7, 8, 9, 11, 12, 13, 15, 16, *range(17, 29), *range(35, 45)]
}
tests = {
    'axis + shift': (1, [15, 21, 5, 8, 35, 36]),
    'axis + phi 1': (1, [15, 21, 35, 36, 11, 0]),
    'axis + phi 2': (1, [15, 21, 35, 36, 11, 1]),
    'two': (2, [13, 19, 29, 11, 35, 36]),
    'three': (3, [12, 18, 26, 28, 35, 36])
}


def solution(g, f):
    M = reduce_line(g, [s]*f+[0]*(4-f), [C]*f+[1]*(4-f))
    # В переменных sB,sλ, с делением первых 17 строк на s.
    M[:17, :] /= s
    for j in [*range(12), 34]:
        M[:, j] /= s
    M = M.applyfunc(lambda z: sp.cancel(z).subs(s*s, 4*C*(1-C)).expand())
    assert all(x.free_symbols <= {C} for x in M)
    cols = [j for j in range(37) if j not in (31, 32)]
    P = M[rows[f], cols]
    det = sp.factor(P.det(method='domain-ge'))
    assert det != 0
    Z = -P.inv(method="DM")*M[rows[f], [31, 32]]
    V = sp.zeros(37, 2)
    V[31:33, :] = sp.eye(2)
    for i, j in enumerate(cols):
        V[j, :] = Z[i, :]
    V = V.applyfunc(sp.factor)
    assert (M*V).applyfunc(sp.cancel).is_zero_matrix
    return det, V


def transferred(tag):
    f, kept = tests[tag]
    g = sp.diag(1, 2, 3, -1)
    if tag == 'axis + shift':
        g[0, 3] = g[3, 0] = 1
    if tag.startswith('axis + phi'):
        g = sp.Matrix([[-4, -1, -1, 0], [-1, -2, 0, 0], [-1, 0, -3, 0], [0, 0, 0, 1]])
    det, V = solution(g, f)

    def plug(x, sine):
        Q = V.subs(C, x)
        if tag.startswith('axis + phi'):
            # Строка A^0_j после умножения на s.
            for j in (0, 1):
                Q[j, :] += Q[35+j, :]/(1-x)
        Q[:12, :] /= sine
        return Q

    terms = [plug(c*c, 2*c*b)]
    for x, u in [(c, b), (-c, -b)]:
        Q = plug((1+x)/2, u)
        mult = [1]*12
        for j in (1, 2, 3):
            mult += [2*x if j < f else 2]*6
        mult += [0]*5 + [8*c*c if j < f else 4*(1+x) for j in (1, 2)]
        terms.append(-sp.diag(*mult)*Q)
    M = sp.Matrix.hstack(*terms)
    small = sp.factor(M[kept, :].det(method='domain-ge'))
    assert small != 0
    print(tag, "minor35 =", det, "rows6 =", kept, "minor6 =", small)
    return small


def check():
    results = [transferred(tag) for tag in tests]
    positive = 11*(c*c-sp.Rational(1, 2))**2+sp.Rational(13, 4)
    expected = [27*(4*c**2-13)**2/(128*b**2),
                -243*(2*c**2-5)/(64*b**2), 729*(2*c**2-5)/(128*b**2),
                -243*c**3*positive/(512*b),
                11*c**6*(c*c-1)**2*(5*c**2+4)**2/1024]
    for x, y in zip(results, expected):
        assert sp.cancel(x-y) == 0


if __name__ == '__main__':
    check()
