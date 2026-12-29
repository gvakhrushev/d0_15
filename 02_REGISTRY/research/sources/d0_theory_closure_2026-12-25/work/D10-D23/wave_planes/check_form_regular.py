"""Д19. Точные проверки FORM_DENSITY (3) и FORM_REGULAR §1, (5).
Стационарные произвольные рациональные двухструи, без полевых уравнений.
"""
from itertools import product

import sympy as S

axes = S.symbols('x:4')
O = dict.fromkeys(axes, 0)
x, y, z, _ = axes
I = range(3)


def zero(m):
    return m.subs(O)


def ricci(field):
    """Общие координатные формулы для обеих сигнатур."""
    n = field.rows
    A = range(n)
    matrix = zero(field)
    inv = matrix.inv()
    D = [zero(field.diff(axes[i])) for i in A]
    DD = [[zero(field.diff(axes[i], axes[j])) for j in A] for i in A]
    inverse_diff = [-inv*d*inv for d in D]

    def first(G, i, j):
        return S.Matrix([(G[i][j,k]+G[j][i,k]-G[k][i,j])/2 for k in A])

    c, dc = {}, {}
    for i, j in product(A, repeat=2):
        v = first(D, i, j)
        c[i, j] = inv*v
        for r in A:
            dc[i, j, r] = inverse_diff[r]*v + inv*first(DD[r], i, j)

    def entry(i, j):
        return sum(dc[i,j,k][k]-dc[i,k,j][k] + sum(
            c[k,l][k]*c[i,j][l] - c[j,l][k]*c[i,k][l] for l in A)
                   for k in A)
    ric = S.Matrix(n, n, entry)
    assert ric == ric.T
    return ric, S.trace(inv*ric), c, inverse_diff, D, DD


def check(seed):
    T = S.Matrix([[2, seed, 1], [0,3,-1], [0,0,2]]) + S.Matrix([
        [x+2*y,z-x,y*z],[x*z,3*z+y,2*x-y],[2*y+x*x,x+z,3*x]])
    Q = T.T*T
    rho = seed+2+(x-2*y+z+3*x*x-z*y)
    beta = S.Matrix([seed-y+x*z, 1+z+3*y, 2*x-z+x*y])
    theta = beta.col_join(S.Matrix([1]))
    g = rho**2 * (theta*theta.T) - S.diag(Q,0) / rho**2

    _, Rq, gamma, *_ = ricci(Q)
    Ric, Rg, _, di, dg, ddg = ricci(g)
    G, q, b, inv = zero(rho)**2, zero(Q), zero(beta), zero(g).inv()
    qi = q.inv()
    du = S.Matrix([zero(rho.diff(t)/rho) for t in axes[:3]])
    db = S.Matrix(3, 3, lambda i,j: zero(
        beta[j].diff(axes[i])-beta[i].diff(axes[j])))
    lap = sum(qi[i,j]*(zero((rho.diff(axes[i])/rho).diff(axes[j]))
              -du.dot(gamma[i,j])) for i,j in product(I, repeat=2))
    grad = du.dot(qi*du)
    flux = G**2*S.trace(qi*db*qi*db.T)/4
    assert Rg/G == -Rq + 2*grad - flux - 2*lap
    assert lap and grad and flux

    # J и его дивергенция из g, без формул редукции.
    volume = S.sqrt(-zero(g).det())
    assert volume == S.sqrt(q.det())/G
    A = S.sqrt(q.det())*qi
    w = S.Matrix([db[1,2],db[2,0],db[0,1]])
    form = lambda D: S.Matrix(4,4,lambda i,j: D[i][j,3]-D[j][i,3])
    F = form(dg)
    J = volume*inv*F*inv
    assert S.Matrix([J[1,2],J[2,0],J[0,1]]) == G**2*A.inv()*w
    assert J[:3,3] + J[:3,:3]*b == -2*A*du
    divergence = S.zeros(4,1)
    for k in I:
        dJ = (J*S.trace(inv*dg[k])/2 + volume*(
             di[k]*F*inv + inv*form(ddg[k])*inv + inv*F*di[k]))
        divergence += dJ[k,:].T
    assert divergence == -2*volume*inv*Ric[:,3]
    assert all(divergence)
    print('rho =', zero(rho), 'R4/G =', Rg/G, 'R3 =', Rq,
          'twist =', flux, 'div(J) =', tuple(divergence))


if __name__ == '__main__':
    for i in (0,1,3):
        check(i)
