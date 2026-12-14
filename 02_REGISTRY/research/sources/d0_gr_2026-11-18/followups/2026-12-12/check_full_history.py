"""Exact finite probes for HT6–HT7. No assumption about physical Cost−Info.

The endpoint values are algebraic fixtures in log-phi units, not compiled
H.1 programs. The unknown global charge is part of both endpoint prices.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import isqrt


def check(ok, context):
    if not ok:
        raise ArithmeticError(context)


def dot(x, y):
    check(len(x) == len(y), 'dot dimensions')
    return sum(a*b for a, b in zip(x, y))


def distance(x, y):
    check(len(x) == len(y), 'distance dimensions')
    return sum(abs(a-b) for a, b in zip(x, y))


def opposite(x):
    return tuple(-a for a in x)


T = F(1, 32)
# Endpoint charge ±T: B_j=2T so that b=B_j/(2T)=1.
B = 2*T
BOUND = B/(2*T)


def local(i, x):
    # Choose q=1-phi^(-k), so that f_min(q)=k exactly.
    # phi<5/3 implies phi^5<16: 1<k<5/4 puts q between p² and 1/2.
    k = F(9, 8) + (1+F(i % 5, 5))*x + x*x + x**3
    check(1 < k < F(5, 4), 'strict modal collar')
    return k


def endpoints(m):
    return tuple({s: local(i, s*T) for s in (-1, 0, 1)} for i in range(m))


def slopes(names):
    return tuple((pair[1]-pair[-1])/(2*T) for pair in names)


def measure(names, signs, charge):
    check(len(names) == len(signs), 'program dimensions')
    def price(row):
        extra = charge(row)
        check(abs(extra) <= B/2, 'charge exceeds declared range')
        return sum(pair[s] for pair, s in zip(names, row)) + extra
    return (price(signs)-price(opposite(signs)))/(2*T)


def walsh_test(m):
    bits = m.bit_length()-1
    check(m == 2**bits and bits % 2 == 0, 'need an even number of binary digits')
    names = endpoints(m)
    a = slopes(names)
    # One global function of the program, with no knowledge of the probe ID.
    # On Walsh rows this implements a quadratic bent sign, forcing the
    # worst l1 error. On an isolated positive axis it always charges +T.
    def charge(row):
        sign = next((s for s in row if s), 0)
        for j in range(0, bits, 2):
            if row[1 << j] == row[2 << j] == -row[0] and row[0]:
                sign = -sign
        return T*sign

    isolated = [measure(names, tuple(int(i == j) for i in range(m)), charge)
                for j in range(m)]
    check(distance(isolated, a) == m*BOUND, 'isolated axes must fail after scaling')
    rows = [tuple((-1)**(bin(i & j).count('1')) for i in range(m)) for j in range(m)]
    y = [measure(names, row, charge) for row in rows]
    recovered = [dot(col, y)/m for col in zip(*rows)]
    check(sum(recovered) == y[0], 'physical diagonal')
    check(all(dot(row, recovered) == d for row, d in zip(rows, y)), 'full basis')
    check(distance(recovered, a) == isqrt(m)*BOUND, 'sharp HT6 bound')
    # A diagonal alone cannot distinguish two independent opposite rows.
    hidden = (1, -1)+(0,)*(m-2)
    check(dot(rows[0], hidden) == 0 and max(abs(dot(row, hidden)) for row in rows) == 2,
          'correlated-only tests would miss a nonzero independent source')
    print(f'HT6: M={m}, isolated error={distance(isolated, a)}, '
          f'joint error={distance(recovered, a)}, true diagonal retained.')


def solve(rows, data):
    """Rational Gauss–Jordan. Return None on a dependent selection."""
    mat = [[F(x) for x in row] + [data[row]] for row in rows]
    for i in range(len(rows)):
        pivot = next((r for r in range(i, len(rows)) if mat[r][i]), None)
        if pivot is None:
            return None
        mat[i], mat[pivot] = mat[pivot], mat[i]
        mat[i] = [x/mat[i][i] for x in mat[i]]
        for j in range(len(rows)):
            if j != i:
                mat[j] = [x-mat[j][i]*y for x, y in zip(mat[j], mat[i])]
    return tuple(row[-1] for row in mat)


def choose_basis(midpoints):
    """Lower hull on (1,-1,x), then the physical diagonal. No oracle slopes."""
    reduced = {(1,)+r[2:]: v for r, v in midpoints.items() if r[:2] == (1, -1)}
    n = len(next(iter(reduced)))
    candidates = []
    for rows in combinations(sorted(reduced), n):
        u = solve(rows, reduced)
        if u is not None and all(dot(u, r) <= v for r, v in reduced.items()):
            candidates.append((u[0], rows))
    _, active = max(candidates)  # lexicographic tie break
    return ((1,)*(n+1),) + tuple((1, -1)+r[1:] for r in active)


def hull_test():
    m = 4
    names = endpoints(m)
    a = slopes(names)
    cube = tuple(product((-1, 1), repeat=m))
    half = tuple(row for row in cube if row[0] == 1)
    rho = F(1, 4096)
    inverse_bound = m*m*isqrt(m**(m-1))
    choices = set()
    worst = F(0)
    # Exhaust the 256 odd extreme charges on the full four-copy cube.
    for signs in product((-1, 1), repeat=len(half)):
        charges = {row: T*s for row, s in zip(half, signs)}
        charges.update({opposite(row): -v for row, v in list(charges.items())})
        y = {row: measure(names, row, charges.__getitem__) for row in cube}
        check(max(abs(y[row]-dot(a, row)) for row in cube) == BOUND, 'HT7 input')
        centre = {row: y[row]+rho*row[0]*row[1]*row[2] for row in cube}
        basis = choose_basis(centre)
        choices.add(basis)
        estimate = solve(basis, centre)
        fitted = solve(basis, y)
        check(estimate is not None and fitted is not None, 'dependent basis')
        check(distance(estimate, a) <= 7*(BOUND+rho), 'midpoint error')
        check(distance(estimate, fitted) <= inverse_bound*rho, 'interval transport')
        check(all(dot(fitted, r) == y[r] for r in basis), 'unshifted interpolation')
        check(sum(fitted) == y[(1,)*m], 'diagonal was changed')
        limit = 7*(BOUND+rho) + inverse_bound*rho
        check(distance(fitted, a) <= limit, 'HT7 error')
        residual = max(abs(dot(fitted, r)-y[r]) for r in cube)
        check(residual <= limit+BOUND, 'held-out signs')
        worst = max(worst, residual)
    check(len(choices) > 1 and worst > 0, 'test did not exercise nonlinear fitting')
    print(f'HT7: {2**len(half)} charges, {len(choices)} selected bases, '
          f'maximum full-cube residual={worst}.')


if __name__ == '__main__':
    for size in (4, 16, 64):
        walsh_test(size)
    hull_test()
