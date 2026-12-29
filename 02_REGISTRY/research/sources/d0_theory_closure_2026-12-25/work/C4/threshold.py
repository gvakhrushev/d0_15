"""C4. Численные константы для границы H и стыка соседних уровней.

Арифметика рациональная. Плавающая точка используется для печати одной
колонки. Число ячеек в полном примере не перебирается.
"""
from fractions import Fraction as F
from math import factorial


def growth():
    # Первая причина выключения из дисперсии с весом 1.
    delta = F(1, 100)
    theta = delta/100
    assert 1-theta-theta**2 >= F(1, 2)
    assert 1+theta+theta**2 <= 2
    variance = F(9*5, 1024)
    # Вся ячейка по одну сторону порога, с запасом на замораживание.
    assert 2*(1+theta**2) <= 3
    assert (1-delta)/3 >= F(1, 4)
    assert 8*(1-theta**2) >= 7
    inactive = variance+F(4, 64)+F(1, 7)
    assert inactive < F(1, 4)
    min_nu = (1-delta)/8
    assert min_nu > F(1, 10)
    step_gain = (1-inactive)*min_nu/10
    assert step_gain >= F(1, 200)
    assert F(4, 200) > F(1, 64)
    print('inactive fraction <=', inactive, '< 1/4')
    print('gain / (theta^2 |E|) >= 1/200, N*tau/(200 H) >= 1/50 > 1/64')


def phases():
    # exp(2 i k1) = (-3-4i)/5. Произвольный начальный угол учтён
    # модулем суммы. Столбец может начинаться с любой фазы.
    c, s = F(-3, 5), F(-4, 5)
    x, y = F(1), F(0)
    u, v = F(0), F(0)
    for _ in range(8):
        u, v = u+x, v+y
        x, y = x*c-y*s, x*s+y*c
    squared = u*u+v*v
    assert squared <= F(5, 4)
    # Среднее cos^2 не меньше 1/2-sqrt(squared)/16.
    assert squared < (16*(F(1, 2)-F(3, 5)**2))**2
    assert F(3, 5)-F(1, 2) == F(1, 10)
    print('eight phases: squared norm of sum =', squared, ', max |cos| > 3/5')
    print('old error / (h t_n) >= 1/10 even at a change of strips')


def background():
    # Моменты точного шаблона в координате z. Коэффициент при производной
    # порядка k равен значению на z^k/k! в нуле при единичном шаге.
    P, Q = (-1, -2), (F(-1, 4), F(1))
    J = Q[0]*P[1]-Q[1]*P[0]

    def A(w, f):
        return lambda z: (w[1]*(f(z+Q[0])-f(z-Q[0]))
                          - w[0]*(f(z+Q[1])-f(z-Q[1])))/2

    def coefficients(k):
        def poly(z):
            return z**k/F(factorial(k))
        minus = lambda z: -A(Q, poly)(z)/J
        plus = lambda z: A(P, poly)(z)/J
        return minus(0), plus(0), A(Q, plus)(0)-A(P, minus)(0)

    xm, xp, rho = map(list, zip(*(coefficients(k) for k in range(6))))
    assert xm[:4] == [0, 0, 0, F(-5, 192)]
    assert xp[:4] == [0, 1, 0, F(11, 96)]
    assert rho == [0, 0, 0, 0, F(5, 64), 0]
    print('smooth background: X- correction', xm[3], 'X+ correction', xp[3])
    print('rho coefficients of h^0,...,h^5:', ' '.join(map(str, rho)))


def bridge(n):
    H = 2**(n+24)
    alpha = (n+10)**2
    t2 = F(alpha**2, H)
    assert (n+11)**2 <= F(5, 4)*alpha
    assert F((n+11)**4, 2*H) < t2
    # При n чётном H — квадрат целого. В таблице gamma = 1/4.
    root_H = 2**((n+24)//2)
    assert root_H**2 == H
    assert t2*H == alpha**2
    # Множитель перед c в (10) на первом фиксированном отрезке.
    factor = t2*H*F(1, 8*64)
    print(f'{n:5} {n+24:9} {alpha**2:17} {float(t2*root_H):17.6g} {str(factor):>23}')


if __name__ == '__main__':
    growth()
    phases()
    background()
    print('    n    log2 H          t_n^2 H     t_n^2 sqrt(H)   (10) factor before c')
    for index in (2, 8, 64, 256, 1024, 2048):
        bridge(index)
