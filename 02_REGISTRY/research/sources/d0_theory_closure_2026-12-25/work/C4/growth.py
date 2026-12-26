"""C4. Проверка численных констант в BUILD_RU.md над рациональными числами.

Проверяются целые диапазоны относительных ошибок. Полосы из тысяч
миллиардов шагов не материализуются. При удвоении используется Бернулли.
"""
from fractions import Fraction as R


def constants():
    # b_l/b_0 in [1-delta,1+delta]. Функции в ячейке меняются
    # относительно левого края не больше чем на theta^2.
    delta, theta, eta = R(1, 100), R(1, 10000), R(1, 10)
    r = 1/(1-theta**2)
    assert r < 2
    # |mu/b_l-1|, |nu/A_l-1| <= r theta^2. Раскрываем произведение.
    cubic = 2*r+theta*(r*(1+eta)+r*(1+r))+r**2*(1+eta)
    assert cubic < 10
    mu_over_b0 = (1+delta)*r
    z_change = (1+delta)*2*r  # |Z(x)-Z(left)| / theta^2
    assert z_change < 4 and mu_over_b0 < 2
    assert 4*theta**2+2*theta < delta/6  # theta <= delta/100
    # |A0 Z mu/b0 - (A0 Z mu/b0)_left| / (A0 theta^2)
    cross = mu_over_b0*z_change+delta*(1+delta)*2*r
    assert cross < 5
    assert 4+2*cross*theta < 5
    c1 = R(1, 1024)
    inactive = 9*5*c1
    # A_l/A0 >= (1-delta)/(1+delta)^2 from bA and b_l/b0.
    nu_over_A0 = (1-delta)/(1+delta)**2/(1+theta**2)
    gain = (1-inactive)*nu_over_A0/10
    assert inactive < R(1, 2) and nu_over_A0 > R(1, 2) and gain > R(1, 40)
    print('coefficient of theta^3 in product error < 10, variance increment <= 5 theta^2')
    print('inactive mass fraction <=', inactive, 'gain per group >= tau/40')
    return c1


def bounds(n, c1):
    # Любое последующее уменьшение delta допустимо с пересчётом N.
    delta = R(1, 2**(12+n))
    tau = c1*delta**2
    length = R(1, 2**(n+2))
    group_count = 80/tau
    assert group_count.denominator == 1
    # (1+tau/80)^group_count >= 1+group_count*tau/80 = 2.
    doublings = n+2+(n**6-1).bit_length()
    N = int(group_count)*doublings
    eta = min(delta/100, delta/(1000*N*tau))
    assert 40*N*tau*(eta+eta) <= delta
    # Для каждой группы дополнительно уменьшаем theta до требований сетки.
    assert N*tau*(eta+10*eta) < delta/4
    mass = length*2**doublings
    assert mass >= n**6
    ratio = mass/n**2
    assert ratio >= n**4
    print(f'{n:3} {N:34} {doublings:8} {str(mass):>15} {str(ratio):>17}')


if __name__ == '__main__':
    factor = constants()
    print(f'  n {"N":>34}  doubles {"int A min":>15} {"int A/n^2 min":>17}')
    for index in (1, 2, 3, 4, 8, 16, 32):
        bounds(index, factor)
