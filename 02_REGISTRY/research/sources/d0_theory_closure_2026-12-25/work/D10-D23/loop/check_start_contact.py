"""Д18. Старые секущие e, один ненулевой столбец и исключение последнего квадрата."""
from itertools import combinations, permutations, product

import sympy as sp


I = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)
axes = range(4)
basis = tuple(I[:, i] for i in axes)
pairs = tuple(combinations(axes, 2))
Q = sp.Rational


def wedge(i, j):
    return basis[i]*basis[j].T-basis[j]*basis[i].T


def cayley(k):
    return 2*(I-k/2).inv()-I


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def largest(m):
    return max(map(abs, m))


def issued(e, s, y, threshold):
    # Именно V по старому порогу, затем свёртка с минором изменённой матрицы.
    V = (eta+s*y.T)*e.inv().T
    assert largest(V) < 8
    Vq = V.applyfunc(lambda v: sp.floor(threshold*v+sp.S.Half)/threshold)
    a = e.adjugate()*Vq
    return a-a.T


def endpoints(m):
    h = Q(1, 4**m)
    delta = h**6
    threshold = 2**(25*m)
    seen, wrong, err = 0, 0, sp.S.Zero
    for sign in (-1, 1):
        k = sign*wedge(2, 3)
        e = sp.diag(1, 1, 2, 2)+k
        p = e.T
        R = cayley(k)
        # Четыре поворота R, R^{-1}, R, R^{-1} в любом подписанном квадрате.
        assert R*p == e and cayley(-k)*e == p
        assert R.T*eta*R == eta and R.det() == 1
        y = h**5*e*basis[0]
        assert (y/delta).applyfunc(sp.floor) == y/delta
        cols = {}
        for i, sigma in product(axes, (-1, 1)):
            rows = [[], []]
            for z in basis:
                de = delta*z*basis[i].T
                ds = sigma*h*delta*z/2
                for b in (0, 1):
                    # У p столбец участвует в конце первой стороны, но не в начале второй.
                    df = (issued(e if b else e+de, R*ds if b else ds, y, threshold)
                          - issued(e if b else e-de, -R*ds if b else -ds, y, threshold))
                    rows[b].append(df/(sigma*h*delta))
            for j in axes:
                if j == i:
                    continue
                C = e.det()*e.inv().T*wedge(i, j)*e.inv()*y
                c, d = (sp.Matrix([M[i, j] for M in seq]) for seq in rows)
                assert largest(c-C) <= 64*h**5*sp.sqrt(h)
                assert largest(d-R.T*C) <= 64*h**5*sp.sqrt(h)
                err = max(err, largest(d-R.T*c)/(h**5*sp.sqrt(h)))
                assert err <= 128
                wrong += int(bool(largest(d+R.T*c) >= h**5))
                seen += 1
                if sigma > 0:
                    cols[i, j] = c/h**5
        for i in axes:
            A = sp.Matrix.hstack(*(cols[i, j] for j in axes if i != j))
            if i == 0:
                assert (A.T*A-I[:3, :3]).is_positive_definite
            else:
                exact = sp.Matrix.hstack(*(e.det()*e.inv().T*wedge(i, j)*basis[0]
                                          for j in axes if i != j))
                assert exact.rank() == 1 and largest(A-exact) <= 64*sp.sqrt(h)
    assert wrong
    print(f"m={m}: {seen} endpoint pairs, one axis above threshold, "
          f"{wrong} wrong signs detected, scaled error {err}.")


def hyperplane_and_corner():
    n = basis[0]+basis[1]
    null = sp.Matrix.hstack(n, basis[2], basis[3])
    assert (null.T*eta*null).rank() == 2
    basis7 = [I]+[wedge(*ij)*eta for ij in pairs]

    def rank(vectors):
        return sp.Matrix.hstack(*[(A*vectors).reshape(4*vectors.cols, 1)
                                  for A in basis7]).rank()

    assert rank(null) == 7 and rank(null[:, :2]) == 6
    # Проверка (8) по матричной производной Кэли при ненулевой петле.
    k = (wedge(0, 1)/5 + wedge(2, 3)/2)*eta
    R = cayley(k)
    U = (I-k/2).inv()
    e = sp.Matrix([[1, 1, 1, 1], [-1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    assert e.det() > 0 and not any((e.T*eta*e).diagonal())
    count, wrong = 0, 0
    for hol in [cayley(wedge(0, 3)*eta/2), sp.diag(-1, 1, -1, 1)]:
        hq = eta*hol*eta
        for i, j in permutations(axes, 2):
            B = e.det()*e.inv().T*wedge(i, j)*e.inv()
            C = U.T*(hq*B+B*hq.T)*U/2
            for ab in pairs:
                X = wedge(*ab)
                val = dot(B, U*X*eta*U*R.inv()*hol*eta)
                assert val == dot(C, X)
                wrong += int(val != dot(U.T*B*U, X))
                count += 1
    assert wrong
    print(f"Null hyperplane: 7/7, two columns: 6/7. "
          f"{count} corner derivatives, dropping Q breaks {wrong}.")


def last_square():
    n = basis[0]+basis[1]
    m = (basis[0]-basis[1])/2
    i, j = basis[2], basis[2]+n
    E = sp.Matrix.hstack(n, m, i, basis[3])
    F = sp.Matrix.hstack(n, m+i+n/2, j, basis[3])
    A = F*E.inv()
    assert A.T*eta*A == eta and A*i == j and A*n == n
    for q in (2, -2, 1):
        P = E*sp.diag(Q(1, q), q, 1, 1)*E.inv()
        S = A*P*A.inv()
        assert P*i == i and S*j == j
        assert P.T*eta*P == eta and S.T*eta*S == eta
        assert P*n == S*n == n/q
        H = S.inv()*P
        assert H*n == n and H*i == i+(1-q)*n
        assert (H*i == i) == (q == 1)
    print("Last square: both signs preserve the radical, only q=1 fixes the plane.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    for level in (8, 12):
        endpoints(level)
    hyperplane_and_corner()
    last_square()
