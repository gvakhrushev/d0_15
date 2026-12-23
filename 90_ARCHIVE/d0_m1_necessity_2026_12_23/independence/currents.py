"""Local identity before taking a limit.

Use a non-planar set of rational data on four corners, compare the
original homogeneous products with the regular expression, then
test additional rapidly varying waves and a frame-only control.
"""
import itertools as it
import json

import numpy as np
import sympy as s

from waves import frame, mp, need

I = s.eye(4)
eta = s.diag(1, -1, -1, -1)


def skew(a):
    return (a-a.T)/2


def pair(p, a):
    return (p.T*a).trace()


def press(e, r, t):
    b = e.inv()
    return e.det()*(b[r, :].T*b[t, :]-b[t, :].T*b[r, :])


def reg(w, E, H, h):
    # w[i] already includes orientation. The translations have
    # signed endpoints l,r. H replaces each contraction between factors.
    X, U, v = s.zeros(4), s.zeros(4), s.zeros(4, 1)
    for a, (l, r) in zip(w, E):
        b = (l+r)/2
        c = (I-h*a*H/2).inv()*a
        d = c*H*r/2
        U += c*H*a/2+X*H*c
        v += d+X*H*(b+h*d)
        X += c+h*X*H*c
    return U, v


def exact():
    # The test never assumes any discrete Euler equation.
    h = s.Rational(1, 17)

    def mat(k, cols=4):
        return s.Matrix(4, cols,
                        lambda i, j: s.Rational(((i+2)*(j+k+2)+k*k) % 17-8, 32))

    e = [I+mat(2*i+1) for i in range(4)]
    ell = [s.Rational(z, 16) for z in (17, 14, 21, 15)]
    y = mat(5, 1)
    p, c = press(e[0], 0, 3), y/ell[0]
    need(all(x.det() > 0 for x in e), "positive frame")
    roles = [(0, 1), (3, -1), (0, -1), (3, 1)]
    w = [sign*skew(mat(7+i)) for i, (_, sign) in enumerate(roles)]
    E = [[sign*ell[k]*e[k][:, r] for k in (i, (i+1) % 4)]
         for i, (r, sign) in enumerate(roles)]
    # Multiply the actual unscaled G_xy. No change of unit in this branch.
    hol = s.eye(5)
    for i, (r, sign) in enumerate(roles):
        j = (i+1) % 4
        R = (I-h*w[i]*eta/2).inv()*(I+h*w[i]*eta/2)
        B = ell[j]*R/ell[i]
        G = s.eye(5)
        G[:4, :4] = B
        G[:4, 4] = sign*h*(e[i][:, r]+B*e[j][:, r])/2
        hol *= G
    raw = hol[:4, :4]*eta+hol[:4, 4]*y.T
    U, v = reg(w, E, eta, h)
    leading = sum((x+(l+r)*c.T/2 for x, (l, r) in zip(w, E)), s.zeros(4))
    need(raw == eta+h*leading+h*h*(U+v*c.T), "exact original loop")
    need(pair(p, eta) == 0 and pair(p, leading) != 0, "nonzero first-order part")
    need(pair(p, raw) != pair(p, raw.T) and pair(p, v*c.T) != 0, "oriented translation")

    # Finite change of frame, not necessarily Lorentz.
    L = I+mat(9)
    d = L.det()
    P = press(L*e[0], 0, 3)
    H = L.T*eta*L/d
    A, b = reg([L*z*L.T/d for z in w],
               [(L*l, L*r) for l, r in E], eta, h)
    C, a = reg(w, E, H, h)
    need(P == d*L.inv().T*p*L.inv(), "cofactor")
    need(A == L*C*L.T/d and b == L*a, "insertion into the full loop")
    need(pair(P, A+b*(L*c/d).T) == pair(p, C+a*c.T), "regular density")
    need(pair(p, C+a*c.T) != pair(p, U+v*c.T), "must change the contraction")

    # Test the local cancellation on the leading term for unrelated
    # generator values at all four nodes and all four midpoints.
    M = [mat(i+21) for i in range(8)]
    f = [s.Rational(i-2, 5) for i in range(4)]
    x = [mat(i+39, 1) for i in range(8)]
    theta = [skew(mat(i+51)) for i in range(8)]
    dp = M[0].trace()*p-M[0].T*p-p*M[0]
    dc = (M[0]-(M[0].trace()+f[0])*I)*c+x[0]

    def rep(m, z):
        return m*z+z*m.T-m.trace()*z

    fail = 0
    for i, (z, (l, r)) in enumerate(zip(w, E)):
        j, k = (i+1) % 4, i+4
        sign = roles[i][1]
        B = (l+r)/2
        dB = ((M[i]+f[i]*I)*l+(M[j]+f[j]*I)*r)/2
        dz = rep(M[k], z)+sign*theta[k]-skew(B*x[k].T)
        val = pair(dp, z+B*c.T)+pair(p, dz+dB*c.T+B*dc.T)
        flux = (rep(M[k]-M[0], z) + sign*(theta[k]-theta[0])
                - skew(B*(x[k]-x[0]).T)
                + (dB-(M[0]+f[0]*I)*B)*c.T)
        need(val == pair(p, flux)+sign*pair(p, theta[0]), "local cancellation")
        fail += int(pair(p, skew(B*x[k].T)) != 0)
    need(fail and sum(z[1] for z in roles) == 0, "shift compensation and orientation")
    # Rank ten with a six-dimensional kernel. Check the explicit inverse.
    span = []
    for i, j in it.product(range(4), repeat=2):
        m = s.zeros(4)
        m[i, j] = 1
        D = m.T*eta+eta*m-m.trace()*eta
        span.append(D.reshape(16, 1))
        inv = eta*D/2-(eta*D).trace()*I/4
        need(inv.T*eta+eta*inv-inv.trace()*eta == D, "right inverse")
    need(s.Matrix.hstack(*span).rank() == 10, "symmetric rank")
    return {"rational_loop": True, "independent_insertions": 10}


def diagonal(kind, freq, phase):
    # Continuum regular term contracted with all 16 generators M.
    e, ell, y, spin = frame(kind, freq, 0, phase)
    e, ell, y, spin, H = [np.asarray(m, dtype=float) for m in (e, ell, y, spin, eta)]
    B = np.linalg.inv(e)
    derivative = np.zeros((4, 4))
    for a in range(2):
        W = (spin+np.array([np.outer(z, y[a])-np.outer(y[a], z) for z in e.T]) @ H/4) @ H
        C = W+[np.outer(z*ell[a], y[a]/ell[a]) for z in e.T]
        for r, t in it.permutations(range(4), 2):
            P = np.linalg.det(e)*(np.outer(B[r], B[t])-np.outer(B[t], B[r]))
            derivative += W[r].T @ P @ C[t].T/4
    return H @ (derivative+derivative.T)-np.trace(H @ derivative)*np.eye(4)


def run():
    mp.dps = 90
    result = exact()
    change = np.outer([1., 0, 0, -1], [1., 0, 0, 1])/8
    for kind in ("limit", "scalar", "vacuum", "mix", "flat_frame"):
        target = 0*change if kind in ("limit", "flat_frame") else change
        err = max(abs(diagonal(kind, 2**30, mp.pi*i/8)-target).max() for i in range(16))
        need(err < 1.e-9, "limit stress sign, two fields and pure gauge")
        result[kind] = float(err)
    return result


if __name__ == "__main__":
    print(json.dumps(run()))
