"""JU29 normalization on a fixed square carrier, with the same D on both sides.

Checks the conditional balance and stability statements. No assumption that
the two test states are available, or that a physical denominator equals D0.
"""
from mpmath import mp

import check_single_sign_clock_gauge as clock
from check_single_sign_clock_gauge import need


def tr(X):
    return mp.fsum(X[i, i] for i in range(X.rows))


def close(X, Y, label):
    need(mp.norm(X-Y) < mp.mpf("1e-75"), label)


def root(A):
    close(A, A.H, "Hermitian metric")
    s, Q = mp.eighe(A)
    need(min(s) > 0, "positive metric")
    return Q*mp.diag([mp.sqrt(t) for t in s])*Q.H


def check(D, D0, U):
    I = mp.eye(D.rows)
    close(U.H*U, I, "nominal unitary")
    H0, L = root(D0), root(D)**-1
    A = H0*U*H0
    W, R = L*A*L, L*D0*L
    H = root(R)
    V = H**-1*L*H0
    T = V*U*V.H
    close(V.H*V, I, "polar factor")
    close(W, H*T*H, "positive congruence")
    close(W.H*R**-1*W, R, "weighted isometry")
    B, E, F = R-R**-1, W.H*W-I, W*W.H-I
    gap = mp.norm(F*H**-1)**2
    close(tr(E*B), gap, "balance")
    close(tr(F**2*R**-1), gap, "weighted square")
    diff = W-T
    close(H**-1*diff+diff*H, F*H**-1*T, "Sylvester identity")
    # Take the HS inner product with diff, then Cauchy-Schwarz.
    r = mp.eighe(R, eigvals_only=True)
    factor = (1/mp.sqrt(max(r))+mp.sqrt(min(r)))**-2
    need(mp.norm(diff)**2 <= factor*gap+mp.mpf("1e-75")
         and factor <= max(r), "polar stability")

    # Two normalized density matrices, one per nonzero signed part.
    b, Q = mp.eighe(B)
    tests = []
    for sign in (1, -1):
        weights = [max(0, sign*x) for x in b]
        mass = mp.fsum(weights)
        if mass:
            rho = Q*mp.diag(weights)*Q.H/mass
            tests.append((sign*mass, tr(E*rho)))
    close(mp.fsum(mass*error for mass, error in tests), gap, "two means")
    return gap, E, tests


def complex_examples():
    # X is positive definite, so D=X^2 has square root X. In every case
    # D0=X R X. A reciprocal pair of eigenvalues permits exact nontrivial
    # normalization with D != D0 and V U V* != U.
    X = mp.matrix([[2, 1j], [-1j, 3]])
    D = X**2
    R = mp.diag([4, mp.mpf(1)/4])
    D0 = X*R*X
    need(mp.norm(D*D0-D0*D) > 1, "noncommuting metrics")
    V = root(R)**-1*X**-1*root(D0)
    for angle in [0, mp.mpf("1e-25"), mp.mpf(".71")]:
        c, s = mp.cos(angle), mp.sin(angle)
        T = mp.matrix([[s, c], [-c, s]])
        U = V.H*T*V
        gap, E, tests = check(D, D0, U)
        need(len(tests) == 2 and mp.norm(U-T) > .01, "two active parts and polar turn")
        if angle == 0:
            close(E, mp.zeros(2), "exact normalized noncommuting instance")
        else:
            need(gap > angle**2 and mp.norm(E) > angle, "resolved perturbation")
    # Dense independent complex example.
    F = mp.matrix([[mp.expjpi(mp.mpf(2*i*j)/3) for j in range(3)]
                   for i in range(3)])/mp.sqrt(3)
    P = mp.matrix([[1, 1j, 2], [-1, 2, 1j], [2j, 1, 1]])
    D, D0 = mp.eye(3)+P.H*P, F*mp.diag([1, 2, 7])*F.H
    need(mp.norm(D*D0-D0*D) > 1, "independent dense metrics")
    need(check(D, D0, F)[0] > .01, "dense defect")

    # Hostile: the uniform mean is 1, and in the second basis even every
    # individual computational input gives 1. R is not diagonal there.
    for Q in (mp.eye(2), mp.matrix([[1, 1], [1, -1]])/mp.sqrt(2)):
        R = Q*mp.diag([mp.sqrt(1.5), mp.sqrt(.5)])*Q.H
        Y = X if Q[0, 1] else mp.diag([2, 3])
        gap, E, tests = check(Y**2, Y*R*Y, mp.eye(2))
        close(tr(E), 0, "common mean misses the defect")
        if Q[0, 1]:
            close(E[0, 0], 0, "wrong test basis")
        else:
            close(E[0, 0], .5, "diagonal metrics detected by basis inputs")
        need(gap > .1 and all(abs(e) > .49 for _, e in tests), "two tests detect it")


def sparse_clock():
    # Reuse the full RC1 including all complementary columns. No dense
    # matrix allocation. D0_i=scale*s_i^2, D_i=D0_i/r_i.
    roots = clock.leaves()
    target, raw, marks, scale = clock.clock(clock.word(True), roots)
    a = mp.sqrt((mp.sqrt(5)-1)/2)

    def value(z):
        return mp.polyval(z[::-1], a)

    h0 = [mp.sqrt(value(scale))*value(roots[marks[i]]) for i in range(len(raw))]
    gap = square = distance = 0
    for j, column in enumerate(raw):
        rj = mp.mpf(2)**(j % 3-1)
        nominal = actual = 0
        for i, z in column.items():
            ri = mp.mpf(2)**(i % 3-1)
            u = value(target[j][i])
            raw_value = value(z)
            close(raw_value/(h0[i]*h0[j]), u, "D0 restores the complete clock")
            w = raw_value/(h0[i]/mp.sqrt(ri))/(h0[j]/mp.sqrt(rj))
            nominal += u**2
            actual += w**2
            distance += (w-u)**2
            # Entries of H^-1 diff + diff H, including all defect slots.
            square += (1/mp.sqrt(ri)+mp.sqrt(rj))**2*(w-u)**2
        close(nominal, 1, "all original basis inputs")
        gap += (actual-1)*(rj-1/rj)
    close(gap, square, "complete sparse balance")
    need(0 < distance <= 2*gap, "complete sparse perturbation")


if __name__ == "__main__":
    with mp.workdps(105):
        complex_examples()
        sparse_clock()
    print("Weighted trace, two tests, polar stability and full sparse RC1 verified.")
    print("Conditional normalization only. GR_closed=false")
