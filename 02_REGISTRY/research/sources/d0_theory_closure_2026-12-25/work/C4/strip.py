"""C4. Сумма энергии вещественной волны по всем местам полосы.

Локальный тест расчёта WAVE_RU. Берём один период по t=-x-2y,
z=y-x/4, U=t-alpha*sin(omega*t)/omega, V=z/b(t), b=U'.
Внутри полосы и на всех нужных соседях срезка равна единице.
"""
import numpy as np

PERIOD = 3/16
ELL = 1/128
OMEGA = 2*np.pi/PERIOD
P, Q = (-1., -2.), (-.25, 1.)
K = np.arctan2((1., 2.), (2., -1.))


def check(j, alpha):
    h = 2.**-j

    def b(t):
        return 1-alpha*np.cos(OMEGA*t)

    def u(t):
        return t-alpha*np.sin(OMEGA*t)/OMEGA

    def v(t, z):
        return z/b(t)

    def p(t, r):
        return (u(t+P[r]*h)-u(t-P[r]*h))/(2*h)

    def q(t, z, r):
        return (v(t+P[r]*h, z+Q[r]*h)-v(t-P[r]*h, z-Q[r]*h))/(2*h)

    def block(lo, hi):
        # m = -s0-2*s1, z/h = 3*s1/2 + m/4.
        m = np.arange(lo, hi)
        bound = (4*ELL/h)*b(m*h)
        # Не теряем узлы на концах замкнутой полосы при делении на 6.
        rounded = np.rint(bound)
        near = abs(rounded-bound) < 1.e-10
        assert not alpha or np.all((12*m[near]) % steps == 0)
        limit = np.floor(np.where(near, rounded, bound)).astype(int)
        left, right = -((limit+m)//6), (limit-m)//6
        count = right-left+1
        index = np.repeat(m, count)
        s1 = np.arange(len(index))+np.repeat(left-np.cumsum(count)+count, count)
        s0 = -index-2*s1
        t, z = h*index, h*(s1-s0/4)
        assert np.all(abs(v(t, z)) <= ELL+1.e-13)
        assert np.all(abs(v(m*h, h*(1.5*(left-1)+m/4))) >= ELL-1.e-13)
        assert np.all(abs(v(m*h, h*(1.5*(right+1)+m/4))) >= ELL-1.e-13)
        angle = K[0]*s0+K[1]*s1
        det = q(t, z, 0)*p(t, 1)-q(t, z, 1)*p(t, 0)
        assert det.min() > 1.35

        def term(r):
            return (q(t+h*P[r], z+h*Q[r], 1-r)*np.cos(angle+K[r])
                    - q(t-h*P[r], z-h*Q[r], 1-r)*np.cos(angle-K[r]))/2

        xm = -(term(0)-term(1))/det
        return len(index), h*h*np.sum(det*xm*xm)/(2*ELL)

    steps = int(PERIOD/h)
    assert 2*ELL > h*(1+2*ELL*OMEGA)/(1-alpha)
    parts = [block(i, min(steps, i+256)) for i in range(0, steps, 256)]
    total = sum(c for c, _ in parts)
    if not alpha:
        assert total == (steps//6)*(2*int(4*ELL/h)+1)
    return total, sum(r for _, r in parts)


def main():
    print('Real wave. Energy divided by strip width. Full sums in one t period')
    print('min b        j=14       j=15       j=16       limit    nodes(j=16)')
    for k in (0, 2, 4, 5, 6):
        minimum = 2.**-k
        alpha = 1-minimum
        exact = PERIOD/(10*np.sqrt(1-alpha**2))
        cases = [check(j, alpha) for j in (14, 15, 16)]
        print(f'{minimum:8g}', *(f'{r:10.7f}' for _, r in cases),
              f'{exact:10.7f}', f'{cases[-1][0]:12d}')
        assert abs(cases[-1][1]/exact-1) < .01


if __name__ == '__main__':
    main()
