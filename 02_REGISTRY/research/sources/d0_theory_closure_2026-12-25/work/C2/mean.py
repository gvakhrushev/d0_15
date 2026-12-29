"""C2. Перенос имён. Моменты проверяются тождественно и в точных дробях."""
from itertools import product
import sympy as sp

I = range(3)
signs = list(product((1, -1), repeat=3))


def check_transfer():
    """Полиномиальные равенства девяти условий передачи без подбора частот."""
    c = sp.symbols('c:3')
    u = sp.symbols('u:3')
    C = [a*a for a in c]
    D = [C[i]*u[i] for i in I]
    p = -sum(D)
    w = sp.prod(c)*sum(u)
    on_parent = sum((1+sum(C)-C[i])*D[i] for i in I)
    v = sp.symbols('v:3')
    A = [c[i-2]*c[i-1] for i in I]
    # Чётные моменты d. В столбце r номер r дополняет пару индексов.
    M = sp.zeros(3)
    for r in I:
        i, j = r-2, r-1
        M[i, r], M[j, r] = A[r]*u[i], A[r]*u[j]
        M[r, r] = -v[r]-M[i, r]-M[j, r]
    for r in I:
        i, j = r-2, r-1
        # Моменты p с одним и с тремя знаками.
        m1 = -c[r]*D[r]-sum(c[k]*M[k, 3-r-k] for k in I if k != r)
        # 4m_r + c_r m0 + sum c_k m_rk = m1
        assert sp.expand(m1-c[r]*p) == 0
        # 4 W - 3p, чётные моменты.
        assert sp.expand(A[r]*D[r]+A[i]*M[i, j]+A[j]*M[j, i]-c[r]*w) == 0
    m3 = -sum(c[k]*M[k, k] for k in I)-sum(c[k]*v[k] for k in I)
    assert sp.expand(m3-2*w) == 0
    m0 = sum(A[k]*M[k, k] for k in I)
    assert sp.expand(m0+p+sum(A[k]*v[k] for k in I)+on_parent) == 0
    print('mean: all transfer moments verified')


def check_norm():
    P, W, B, G, r = sp.symbols('P W B G r')
    b = (6*P+3*r*W)/(3+G)
    norm_v = (G*b*b-6*r*b*W+B*W*W)/9
    q = P*P+W*W/2-sp.Rational(5, 4)*norm_v-sp.Rational(3, 16)*b*b
    Q = sp.hessian(q, (P, W))/2
    det = ((72-20*B)*(G**2+G+sp.Rational(9, 4))+(180*G-63)*r*r)/(144*(G+3)**2)
    assert sp.cancel(Q.det()-det) == 0
    assert sp.cancel(Q[0, 0]-(4*G**2+4*G+9)/(4*(G+3)**2)) == 0
    print('mean: energy gap, diagonal and determinant exact')


def realize(c, P, w):
    """Строит дочерние d при заданных c и двух моментах матери."""
    C = [x**2 for x in c]
    A = [c[i-2]*c[i-1] for i in I]
    D = sp.Matrix([[1]*3, C, [a*a for a in A]]).inv()*sp.Matrix(
        [-P, -(1+sum(C))*P, sp.prod(c)*w])
    b = (6*P+3*sp.prod(c)*w)/(3+sum(a*a for a in A))
    v = [(b*A[i]-c[i]*w)/3 for i in I]
    m = [-sum(c[k]*v[3-i-k] for k in I if k != i)/4 for i in I]
    d = {}
    E = 0
    for z in signs:
        pp = (P+sum(z[i]*m[i]+z[i-1]*z[i-2]*v[i] for i in I)+sp.prod(z)*w/2)/8
        U = [(1+x*y)/2 for x, y in zip(c, z)]
        W = b*sp.prod(U)/4
        d[z] = sp.Matrix([[1]*3, U, [U[i-2]*U[i-1] for i in I]]).inv()*sp.Matrix(
            [-pp, -(1+sum(U))*pp, W])
        assert sum((1+sum(U)-U[i])*d[z][i] for i in I) == 0
        E += pp**2+sp.Rational(3, 8)*W**2/sp.prod(U)
    for i, j in product(I, repeat=2):
        assert sum(z[i]*z[j]*d[z][i] for z in signs) == c[j]/c[i]*D[i]
    ratio = E/(P**2+sp.Rational(3, 8)*w**2)
    assert ratio < sp.Rational(1, 4)
    print('mean: all 9 entries retained; energy ratio', ratio, '< 1/4')


if __name__ == '__main__':
    check_transfer()
    check_norm()
    realize([sp.Rational(1, i) for i in (2, 3, 4)], sp.Integer(1), sp.Integer(0))
