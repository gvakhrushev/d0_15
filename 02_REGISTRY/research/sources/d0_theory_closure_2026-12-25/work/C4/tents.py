"""C4. Контроль центральной первообразной и следа башенки.
До печати всё считается в рациональных числах. Для конечного теста берём
компактное ядро C^5. В доказательстве годится и гладкое ядро.
"""
from functools import lru_cache
from fractions import Fraction as Q
from math import comb

# Нормированное ядро const (1-x^2)^6 на [-1,1].
coeffs = [(-1)**k*comb(6, k) for k in range(7)]
unit = 1/sum(Q(2*c, 2*i+1) for i, c in enumerate(coeffs))


@lru_cache(None)
def positive(t, radius):
    """Свёртка x_+ и её производная. При radius=0 в углу берём полусумму."""
    if not radius and not t:
        return Q(0), Q(1, 2)
    if t <= -radius:
        return Q(0), Q(0)
    if t >= radius:
        return t, Q(1)
    z = t/radius
    mass = unit*sum(Q(c, 2*i+1)*(z**(2*i+1)+1) for i, c in enumerate(coeffs))
    first = unit*sum(Q(c, 2*i+2)*(z**(2*i+2)-1) for i, c in enumerate(coeffs))
    return t*mass-radius*first, mass


@lru_cache(None)
def hat(t, depth):
    if abs(t) >= 2:
        return Q(0), Q(0)
    if abs(t) > Q(65, 64):
        return Q(0), Q(0)
    if depth and min(abs(t-i) for i in (-1, 0, 1)) >= Q(1, 64):
        return hat(t, 0)
    radii = [Q(1, 64*2**m) for m in range(depth)] or [Q(0)]
    value, slope = Q(0), Q(0)
    for r in radii:
        for shift, w in ((1, 1), (0, -2), (-1, 1)):
            u, v = positive(t+shift, r)
            value += w*u
            slope += w*v
    return value/len(radii), slope/len(radii)


def square(t, s, depth):
    # Одна из двух копий.
    left, left_p = hat(t-1, depth)
    right, right_p = hat(t-2, depth)
    upper, upper_p = hat(s-1, depth)
    lower, lower_p = hat(s, depth)
    return (left*upper-right*lower, left_p*upper-right_p*lower,
            left*upper_p-right*lower_p)


@lru_cache(None)
def line(t, depth):
    u, x, y = square(t, t/4, depth)
    return u, x+y/4, y


def integrate(du, d):
    """На краю обе чётности нулевые. Две независимые суммы справа."""
    u = [Q(0)]
    before = Q(0)
    for slope in du:
        u.append(before+2*d*slope)
        before = u[-2]
    assert u[-2:] == [0, 0]
    assert all(u[i+1]-u[i-1] == 2*d*du[i] for i in range(1, len(du)))
    return u[:-1]


def check_raw():
    assert [line(Q(i), 0)[1] for i in range(5)] == [0, Q(-1, 8), 0, Q(1, 8), 0]
    assert sum(line(Q(i)+Q(1, 2), 0)[2] for i in range(4)) == 2
    for t in range(-4, 8, 2):
        assert line(Q(t), 0)[1] == 0
        for s in range(-6, 8, 2):
            assert square(Q(t), Q(s), 0)[1:] == (0, 0)
    print("raw trace derivative at 0,...,4:", ' '.join(str(line(Q(i), 0)[1]) for i in range(5)))
    print("normal integral = 2 per copy, 4 per period 32, all even-even gradients zero")


def check(d, depth):
    # Для одной копии центры в [-2,6) в координате t.
    n = int(1/d)
    points = [i*d for i in range(-2*n, 6*n)]
    b, bp = zip(*(hat(t, depth) for t in points))
    assert sum(bp[::2]) == sum(bp[1::2]) == 0
    B = integrate(bp, d)
    err_b = max(abs(u-v) for u, v in zip(b, B))
    assert err_b <= d/max(1, depth)
    vals, deriv, normal = zip(*(line(t, depth) for t in points))
    assert all(abs(g-hat(t-1, 0)[0]-hat(t-2, 0)[0]) <= Q(1, max(depth, 1))
               for t, g in zip(points, normal))
    bias = [sum(deriv[j::2])/len(deriv[j::2]) for j in range(2)]
    if not depth:
        assert bias == [0, 0]
    assert max(map(abs, bias)) <= d/max(1, depth)
    R = integrate([r-bias[i % 2] for i, r in enumerate(deriv)], d)
    err_r = max(abs(u-v) for u, v in zip(R, vals))
    assert err_r <= 2*d
    # Ненулевые коэффициенты по x вносят вклад также при y=x/4.
    # Поправка следа оставляет только вектор Q.
    for t in points:
        _, x, y = square(t, t/4, depth)
        assert x-line(t, depth)[1] == -y/4
    return [err_b/d, max(map(abs, bias))/d, err_r/d]


def main():
    check_raw()
    print("mesh d=1,...,1/256. Maxima over 9 dyadic meshes")
    print("depth     ||B_d-B||/d     |bias R'|/d     ||R_d-R||/d")
    for depth in [0, 1, 4, 16]:
        cases = [check(Q(1, 2**k), depth) for k in range(9)]
        print(f"{depth:5}", ' '.join(f'{float(max(col)):15.8g}' for col in zip(*cases)), flush=True)
    # Контроль. У одной первой шапки обнуляется только полная сумма.
    first = [hat(Q(i-1), 0)[1]*hat(Q(i, 4)-1, 0)[0] +
             hat(Q(i-1), 0)[0]*hat(Q(i, 4)-1, 0)[1]/4 for i in range(-2, 6)]
    assert sum(first) == 0 and sum(first[::2]) == Q(-1, 4)
    print('one hat alone: total 0, even sum -1/4, compact central primitive impossible')


if __name__ == '__main__':
    main()
