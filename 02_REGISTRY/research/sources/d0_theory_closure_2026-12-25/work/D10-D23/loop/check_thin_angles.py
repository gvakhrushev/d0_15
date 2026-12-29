"""Д18. Ранг по пробам одной буквы, чётная разность, знаки дочерних рёбер."""
from itertools import combinations, permutations, product

import sympy as sp


I = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)
axes = range(4)
basis = tuple(I[:, i] for i in axes)
pairs = tuple(combinations(axes, 2))
ordered = tuple(permutations(axes, 2))
Q = sp.Rational


def wedge(i, j):
    return basis[i]*basis[j].T-basis[j]*basis[i].T


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cayley(k):
    return 2*(I-k/2).inv()-I


def matrix_rank(e):
    """Сначала три площади на ось. Затем ровно шесть диагональных строк."""
    inv = e.inv()
    area = {(i, j): e.det()*inv.T*wedge(i, j)*inv for i, j in ordered}
    selected = {p: max(ordered, key=lambda key: abs(area[key][p])) for p in pairs}
    assert all(area[key][p] for p, key in selected.items())

    def column(H, axis=None, k=sp.zeros(4)):
        Z = sp.trace(H)*I/2-H.T
        one = []
        two = []
        for i, j in ordered:
            A = Z+k.T/2 if i == axis else Z
            B = area[i, j]
            dB = A*B+B*A.T
            one.extend(2*dB[p] for p in pairs)
        for p, key in selected.items():
            i, j = key
            two.append(-(eta*k)[p]*area[i, j][p] if i == axis else 0)
        return sp.Matrix(one+two)

    cols = [column(a*b.T) for a, b in product(basis, repeat=2)]
    cols += [column(sp.zeros(4), i, wedge(*p)*eta) for i, p in product(axes, pairs)]
    all_rows = sp.Matrix.hstack(*cols)
    assert all_rows[:-6, :].to_DM().rank() == 34
    assert all_rows.to_DM().rank() == 40
    assert all_rows[:-1, :].to_DM().rank() == 39


def old_pair(j):
    """Две угловые версии и две версии одной координаты y без центра."""
    h = Q(1, 4**j)
    delta = h**6
    threshold = 2**(25*j)
    count, wrong, lost_sign = 0, 0, 0
    k = wedge(2, 3)
    e = sp.diag(1, 1, 2, 2)+k
    R = cayley(k)
    assert R*(sp.diag(1, 1, 2, 2)-k) == e
    assert (R*eta*R.T-eta).is_zero_matrix
    U = (I-k/2).inv()
    y = sp.Matrix([1, 2, 3, 4])/8
    scale = Q(1, threshold)
    for i, l in ordered:
        u = basis[i]
        B = e.det()*e.inv().T*wedge(i, l)*e.inv()
        W = U.T*B*U

        def price(t, X, s):
            hol = cayley(k+t*X*eta)*R.inv()
            shift = h*(I-hol)*e*u/2
            V = (hol*eta+shift*(y+s*basis[0]).T)*e.inv().T
            assert max(abs(x) for x in V) < 8
            issued = V.applyfunc(lambda x: sp.floor(threshold*x+sp.S.Half)/threshold)
            A = e.adjugate()*issued
            return A[i, l]-A[l, i]

        common_y = price(0, I, delta)+price(0, I, -delta)
        for a, b in pairs:
            X = wedge(a, b)
            lo, hi = price(-delta, X, 0), price(delta, X, 0)
            d1 = (hi-lo)/(2*delta)
            d2 = (hi+lo-common_y)/delta**2
            V1 = U*X*U.T
            V2 = U*X*eta*U*X*U.T
            expected1 = dot(B, V1*(I-h*eta*e*u*y.T/2))
            expected2 = dot(B, V2*(I-h*eta*e*u*y.T/2))
            assert abs(d1-expected1) < 32*scale/delta
            assert abs(d2-expected2) < 64*scale/delta**2
            assert dot(B, V2) == -(eta*U-U.T*eta)[a, b]*dot(W, X)/2
            fixed = d1+h*dot(B, V1*eta*e*u*y.T)/2
            assert abs(fixed-dot(W, X)) < 32*scale/delta
            other = d1+h*dot(B, X*eta*e*u*y.T)/2
            wrong += int(bool(abs(other-dot(W, X)) > h/1000))
            lost_sign += int(bool(abs(2*d1-fixed-dot(W, X)) > h/1000))
            count += 1
    assert wrong and lost_sign
    print(f"j={j}: {count} signed probes, replacing A by I fails in {wrong}, reversing the correction in {lost_sign}.")


def signs():
    """Проверка локального исключения знаков без предположения о возврате знака."""
    pass_count, extra = 0, 0
    for p, ell in product(product((-1, 1), repeat=4), product((1, 2), repeat=4)):
        m = [ell[0]]
        acc = 1
        for k in axes:
            acc *= p[k]
            m.append(acc*ell[(k+1) % 4])
        row1 = m[0]+m[1]-m[2]-m[3]
        row2 = m[1]+m[2]-m[3]-m[4]
        good = row1 == row2 == 0
        assert good == (len(set(p)) == 1 and ell[:2] == ell[2:])
        pass_count += int(good)
        extra += int(row1 == 0 and not good)
    assert extra > 0
    print(f"Square signs: {pass_count}/256 meet both rows, {extra} further cases meet only the first.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    null = sp.Matrix([[1, 1, 1, 1], [-1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    assert null.det() > 0 and not any((null.T*eta*null).diagonal())
    generic = sp.Matrix([[1, 1, 1, 1], [1, 2, 1, 1], [1, 1, 2, 1], [1, 1, 1, 2]])
    for frame in (I, null, null.inv().T, generic):
        matrix_rank(frame)
    print("Four frames. Odd rank 34/40, six even rows 40/40, five 39/40.")
    for level in (2, 6):
        old_pair(level)
    signs()
