"""C8. Ordered derivatives of the frame and sparse increments in (677)."""
import mpmath as mp
import sympy as sp


def bracket(a, b):
    return a*b-b*a


def cayley(X):
    I = sp.eye(4)
    return (I-X/2).inv()*(I+X/2)


def noncommuting():
    eta = sp.diag(1, -1, -1, -1)
    P, Q = sp.zeros(4), sp.zeros(4)
    P[1, 2], P[2, 1] = 1, -1
    Q[2, 3], Q[3, 2] = -1, 1
    J, L = cayley((2*P-Q)/3), cayley(P+Q/5)
    assert J.T*eta*J == eta and L.T*eta*L == eta and J*L != L*J

    # Test (687) directly by differentiating J_t=-J B_t, at one point.
    # The parameter labels are 0,1 here. All quantities are exact.
    omega = (P, Q)
    slow = (P-Q, -Q)
    partial = ((P, 2*P), (3*Q, P-Q))  # partial[j][i] = d_j Omega_i
    time, space, mixed = (2, -3), (3, 2), (1, 4)
    bt, bx, bt_x, bx_t = [sp.zeros(4) for _ in range(4)]
    radial, comm = sp.zeros(4), sp.zeros(4)
    for i in range(2):
        bt += omega[i]*time[i]
        bx += omega[i]*space[i]
        bt_x += omega[i]*mixed[i]+slow[i]*time[i]
        bx_t += omega[i]*mixed[i]
        radial -= slow[i]*time[i]
        for j in range(2):
            bt_x += partial[j][i]*space[j]*time[i]
            bx_t += partial[j][i]*time[j]*space[i]
            weight = time[j]*space[i]
            radial += (partial[j][i]-partial[i][j])*weight
            comm += bracket(omega[i], omega[j])*weight
    Ji = J.inv()
    jx, jt = J*(P+Q), -J*bt
    jxt = -jx*bt-J*bt_x
    dt = (jxt+jt*bx+J*bx_t)*Ji-(jx+J*bx)*Ji*jt*Ji
    assert dt == J*(radial+comm)*Ji and dt != J*(radial-comm)*Ji

    # Test (688) by differentiating J L^(-1).
    A = (jx+J*bx)*Ji
    Li, local = L.inv(), P-2*Q
    dl = (P+3*Q)*L
    M = J*Li
    direct = jx*Li-J*Li*dl*Li
    d1 = M*(dl+L*local)*Li
    d2 = J*(local-bx)*Li
    assert direct == A*M-d1+d2 and direct != A*M+d1+d2
    print("noncommuting rotations: (687),(688) exact, both wrong signs rejected")


def sparse_angles():
    mp.mp.dps = 360
    alpha, beta = mp.mpf(1)/4, mp.mpf(4)/5
    f, df, dp, dx, dy = (mp.mpf(0) for _ in range(5))

    def H(t):
        return t+abs(t)**mp.mpf("4.5")

    def DH(t):
        return 1+mp.mpf("4.5")*mp.sign(t)*abs(t)**mp.mpf("3.5")

    def add(m, weight, loc, den):
        arg = 2*mp.pi*((loc*pow(2, m, den)) % den)/den
        amp = mp.power(2, -m*weight)
        return amp*mp.sin(arg), amp*2*mp.pi*2**m*mp.cos(arg)

    # First vary the first parameter, then the second. The third
    # has zero angular connection, as does the first.
    for m in [24, 29, 120, 125, 720, 725]:
        u, du = add(m, alpha, 1, 7)
        v, dv = add(m, beta, 2, 11)
        x = -DH(f+u)*(df+du)*v
        y = (H(f+u)-H(f))*dp
        old = dy+H(f)*dp
        f += u
        df = df+du
        dx += x
        dy -= H(f)*dv
        dp += dv
        assert abs((dy+H(f)*dp)-old-y) < mp.mpf("1e-70")
        assert max(abs(x), abs(y)) < 100*mp.power(2, -m*(alpha+beta-1))
        if m in (29, 125, 725):
            print("sparse block", m, "horizontal increments < 100 * 2^(-m/20)")


if __name__ == "__main__":
    noncommuting()
    sparse_angles()
