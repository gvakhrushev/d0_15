"""Exact local checks for (4786)-(4836); no propagation is inferred from them."""

from fractions import Fraction as F
from itertools import product
from random import Random

from sympy import Matrix, diag, expand, symbols, zeros

I = range(4)
IJ = list(product(I, repeat=2))


def curvature(v, x, y):
    """One arbitrary second jet; x[i]=partial_i v, y[i,j]=partial_ij v."""
    a = v.inv()
    da = [-a*m*a for m in x]
    # Direct derivative of the Levi-Civita connection.
    L = [Matrix(4, 4, lambda i, j: (x[i][j, b]+x[j][i, b]-x[b][i, j])/2)
         for b in I]
    C = [sum((a[u, b]*L[b] for b in I), zeros(4)) for u in I]
    IC = [[sum((da[l][u, b]*L[b]+a[u, b]*Matrix(
        4, 4, lambda i, j: (y[l, i][j, b]+y[l, j][i, b]-y[l, b][i, j])/2)
        for b in I), zeros(4)) for u in I] for l in I]
    H = Matrix([sum(a[i, j]*C[u][i, j] for i, j in IJ) for u in I])
    dH = [Matrix([sum(da[l][i, j]*C[u][i, j]+a[i, j]*IC[l][u][i, j]
                      for i, j in IJ) for u in I]) for l in I]
    direct = Matrix(4, 4, lambda i, j: 2*sum(
        IC[r][r][i, j]-IC[j][r][i, r]+sum(
            C[r][r, s]*C[s][i, j]-C[r][j, s]*C[s][i, r] for s in I) for r in I))
    Lwave = sum((da[r][r, s]*x[s]+a[r, s]*y[r, s] for r, s in IJ), zeros(4))
    # Candidate (4795): use minors with the indices as in the proof.
    d_vH = Matrix.hstack(*(x[i]*H+v*dH[i] for i in I))
    mm = Matrix(4, 4, lambda i, j: sum(
        da[r][r, s]*x[i][j, s]-da[i][r, s]*x[r][j, s] for r, s in IJ))
    cc = Matrix(4, 4, lambda i, j: sum(
        C[r][r, s]*C[s][j, i]-C[r][j, s]*C[s][r, i] for r, s in IJ))
    formula = -Lwave+d_vH+d_vH.T+2*cc+mm+mm.T
    assert formula == direct
    conv = sum((da[j][j, 0]*x[0]-da[0][0, j]*x[j] for j in range(1, 4)), zeros(4))
    A = Matrix.hstack(*(v*dH[i] for i in I))
    Bhat2 = direct+Lwave-A-A.T+conv
    vH = Matrix.hstack(*(x[i]*H for i in I))
    assert Bhat2 == 2*cc+mm+mm.T+vH+vH.T+conv
    return H, Bhat2, mm+mm.T, C


def jets():
    rng = Random(20261228)

    def sym():
        m = Matrix(4, 4, lambda i, j: rng.randint(-4, 4))
        return m+m.T

    missed = 0
    n = 6
    for j in range(n):
        g = diag(-2, 3, 4, 5)
        g[0, 1] = g[1, 0] = j-2
        x = [sym() for _ in I]
        y = {}
        for i, l in IJ:
            if i <= l:
                y[i, l] = y[l, i] = sym()
        _, _, minor, _ = curvature(g, x, y)
        missed += sum(z != 0 for z in minor)
    assert missed > 0
    print("4795/4796:", 16*n, "Ricci entries from second jets;", missed, "fail without inverse-metric minors")

    g = diag(-1, 1, 1, 1)
    k = Matrix([-1, 0, 0, 1])
    f = Matrix([2, -3, 4, 7])
    y0 = {(i, j): zeros(4) for i, j in IJ}
    h = k*f.T+f*k.T
    H, B, _, C = curvature(g, [u*h for u in k], y0)
    assert H == zeros(4, 1) and B == zeros(4)
    assert C == [(g*f)[r]*k*k.T for r in I]
    H, B, _, C = curvature(g, [u*(h+diag(0, 3, -3, 0)) for u in k], y0)
    assert H == zeros(4, 1) and B == -9*k*k.T
    print("4790: pure gauge gives 4 longitudinal matrices and B2=0; transverse (3,-3) gives B2=-9*k*k^T")


def minors():
    for n in (2, 10, 100, 10**6):
        # Two input frequencies sum to (1,0), each potential has size 1/n.
        k, l = (n, n), (1-n, -n)
        det = F(k[0]*l[1]-k[1]*l[0], n*n)
        ordinary = F(k[0]*l[0], n*n)
        by_parts = F((k[0]+l[0])*l[1]-(k[1]+l[1])*l[0], n*n)
        assert det == by_parts == -F(1, n)
        assert ordinary == -1+F(1, n)
    print("4799: two high frequencies at output (1,0): minor", det, "ordinary product", ordinary)


def energy():
    A, At, b, bx, C, Ct, Cx = symbols("A At b bx C Ct Cx")
    P, Pt, Px, Q, Qx, e = symbols("P Pt Px Q Qx e")
    source = At*P+A*Pt+2*bx*P+2*b*Px+Cx*Q+C*Qx
    Qt = Px+e
    Et = -At*P**2/2-A*Pt*P+Ct*Q**2/2+C*Qt*Q
    Jx = -bx*P**2-2*b*Px*P-Cx*P*Q-C*Px*Q-C*P*Qx
    candidate = -P*source+(At/2+bx)*P**2+Ct*Q**2/2+C*e*Q
    assert expand(Et+Jx-candidate) == 0
    assert expand(Et+Jx-(candidate-C*e*Q)) == C*Q*e
    assert expand(Et+Jx-(candidate-bx*P**2)) == P**2*bx
    print("4826: exact scalar identity; omitted terms leave C*Q*e or P**2*bx")


def powers():
    # h exponents stored as a + b*nu. Check both ends of the interval
    # d=h^(1+j*nu), j in [3,4], where loss is affine in j.
    for j in (3, 4):
        q = -1-2*j
        assert q >= -9
        assert 16-3*j >= 4
        assert 3*(5-j) >= 3
        assert 4*5-2*4-j >= 8
        assert 16+q >= 7
        assert F(j, 2)-1 >= F(1, 2)
    print("4810-4830: scale margins 4nu,3nu,8nu,7nu,nu/2; no time derivative of the unsmoothed speed")


if __name__ == "__main__":
    jets()
    minors()
    energy()
    powers()
