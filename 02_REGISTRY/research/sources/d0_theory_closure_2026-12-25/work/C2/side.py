"""C2. Чётный момент боковых частей и проверка потери множителя."""
from itertools import product
import sympy as sp


def check():
    c = sp.symbols("c0:3")
    b = sp.symbols("b0:3")
    C = [t*t for t in c]
    s = [2*u*v for u, v in zip(c, b)]
    D = sp.symbols("D0:3")
    A = sp.Matrix(3, 3, sp.symbols("A0:9"))
    I = range(3)
    prod = sp.prod(b)
    # После умножения уравнения ребёнка на произведение трёх знаков.
    for z in product((1, -1), repeat=3):
        d = sp.symbols("d0:3")
        lhs = sp.prod(z)*sum(z[j]*c[j]*d[i] for i in I for j in I if i != j)
        rhs = sum(z[i]*z[3-i-j]*c[j]*d[i] for i in I for j in I if i != j)
        assert sp.expand(lhs-rhs) == 0
    for i in I:
        for j in I:
            if i == j:
                continue
            l = 3-i-j
            R = s[i]*A[i, l]-s[l]*D[i]
            # Замена b_l sum σ_i σ_l d_i = b_i A_il без деления на b_l.
            v = b[i]*b[j]*sp.prod(c)*c[j]*b[i]*A[i, l]
            w = b[i]*b[j]*c[j]**2*c[l]*R/2+prod*C[j]*C[l]*D[i]
            assert sp.expand(v-w) == 0
    q = sum(C[i-1]*C[i-2]*D[i] for i in I)
    t = (C[0]-C[1])*(C[0]-C[2])*D[0]
    assert sp.expand(q-t-C[0]*sum((C[1]+C[2]-C[i])*D[i] for i in I)) == 0
    print("side: 8 sign patterns, 6 weighted terms, diagonal moment exact")

    # Ошибка первого черновика. Одновременная смена двух знаков сохраняет
    # произведение, но коэффициент не сохраняется вне самого центра.
    x, y, t = c
    p = -(x-y)/(t-y)
    m = -(x-y)/(t+y)
    assert sp.cancel((p-m)+2*y*(x-y)/(t*t-y*y)) == 0
    assert sp.cancel(p-m) != 0 and sp.cancel((p-m).subs(y, 0)) == 0
    print("side: unweighted shortcut rejected; coefficient change =", sp.factor(p-m))


if __name__ == "__main__":
    check()
