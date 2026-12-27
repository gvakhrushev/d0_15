"""C8. A fluctuation absent from the two-profile row, recovered by the full equations."""
from itertools import product

import numpy as np
import sympy as sp

from birth import Trial
from check import BASE, ETA, SKEW, site_rows
from interference import bracket, mu
from locked_phases import Record, I, Q
from three_steps import fast, slow
from two_factors import extra, packet, tail

a = np.array([1, 0, -1])
b = np.array([0, 1, -1])
d = np.ones(3, int)
v = np.array([1, -2, 1])


def identities():
    c, z, u, vv, B, t, R = sp.symbols('c z u v B t R')
    w = sp.Matrix([(u+vv)/2, B, (vv-u)/2])
    e = sp.Matrix(a)
    l = sp.Matrix([c-z, 1, c+z])
    r = sp.Rational(1, 4)
    C = sp.Matrix([(2-c-3*z)/4, r, (2-c+3*z)/4])
    mod = lambda f: sp.factor(sp.rem(sp.expand(f), 3*z*z+c*c-1, z))
    Z = sp.Matrix([e[j]*sum(w[i]*(C[j]*l[i]-r) for i in range(3)) -
                   sum(e[i]*w[i]*(C[i]*l[j]-r) for i in range(3))
                   for j in range(3)])
    Y = sp.Matrix([(2*t-(1+sum(C)-C[i])*R)*l[i]+4*Z[i]/3 for i in range(3)])
    half = sp.Rational(1, 2)
    U = (sp.Matrix([[0, 1, 0], [half, -c, half], [-half, -z, half]])*Y).applyfunc(mod)
    assert mod(U.jacobian([t, u, vv]).det()-4*(c-1)**2/9) == 0
    ans = {t: (c*c+2)*R/2, u: 3*((4*c**3+c+1)*R-4*B*z)/(8*(c-1)),
           vv: (3*(2*c+1)**2*R*z+4*(c-1)*B)/(8*(c-1))}
    assert all(mod(sp.together(f.subs(ans)).as_numer_denom()[0]) == 0 for f in Y)
    assert sp.expand((t+u)*l-e*w.dot(l)) == sp.Matrix(
        [sp.expand((t+u)*c-t*z-c*vv-B), t+u, sp.expand((t+u)*c+t*z+c*vv+B)])
    print("Three readout rows, reduced determinant:", sp.factor(mod(U.jacobian([t, u, vv]).det())))
    assert sp.expand(2*c*c-1-c-(c-1)*(2*c+1)) == 0
    U0 = lambda co, si: 3*B*si/(2*(1-co))
    assert sp.cancel(U0(2*c*c-1, -2*c*z)+(U0(c, z)+U0(-c, -z))/2) == 0
    p, q = sp.symbols("p q", nonzero=True)
    powers = (p, q, 1/(p*q))
    assert sp.cancel(sum(i**2-i**-2 for i in powers)
                     - sp.prod(1+i for i in powers)*sum(i-1/i for i in powers)) == 0
    print("Profile transmission and the two opposite signs in (1300) are exact.")
    af, bf, vv, dd = map(sp.Matrix, (a, b, v, d))
    r1, r2, w0, s = sp.symbols("f g w s")
    F = sp.eye(3)+r1*af*af.T+vv*(r2*bf+w0*af+s*sp.eye(3)[:, 0]).T
    assert sp.expand(F.det()-(1+2*r1)*(1-3*r2+s)) == 0
    assert F.T*dd == dd and af.cross(vv) == -2*dd
    assert (F.cofactor_matrix()-F.subs(w0, 0).cofactor_matrix()+w0*af*vv.T).applyfunc(sp.expand) == sp.zeros(3)
    mixed = (F.cofactor_matrix().diff(r1, r2)).applyfunc(sp.expand)
    assert mixed == -2*dd*dd.T
    for t0, direction in [(r1, af), (r2, bf), (w0, af), (s, sp.eye(3)[:, 0])]:
        assert (F.cofactor_matrix().diff(t0).subs({r1: 0, r2: 0, w0: 0, s: 0})*direction).applyfunc(sp.expand) == sp.zeros(3, 1)
    for var, direction in [(r1, af), (w0, af), (r2, bf)]:
        mat = F.cofactor_matrix().diff(s, var)
        for vector in (direction, sp.eye(3)[:, 0]):
            assert mat*vector == sp.zeros(3, 1)
    print("Determinant independent of the shear, F^t d=d, a cross v=-2d.")


def mixed_rows(t, sgn, w, *, a=a, d=d):
    base = BASE.copy()
    base[0, :3] = 0
    D = sgn*Q
    trial = Trial(0)
    e = np.zeros((1, 4))
    def row(r, p, u, z):
        F = lambda x: np.eye(3)+(
            r*np.cos(t*(x[..., :3]@a)+u))[..., None, None]*np.outer(w, a)
        T = lambda x: p*np.cos(D*(x[..., :3]@d)+z)
        def E(x):
            A = np.zeros(x.shape[:-1]+(4, 4))
            A[..., :3, :3] = np.exp(T(x))[..., None, None]*F(x)
            A[..., 3, 3] = np.exp(-T(x))
            return base@A
        trial.e = E
        trial.phi = lambda x, sector: T(x)/3
        _, gk, _, gy = site_rows(trial, e, 1., ETA, (0, 15))
        assert np.max(abs(gk[0]-gk[1])) == np.max(abs(gy[0]-gy[1])) == 0
        frame = E(e)[0]
        P = np.stack([ETA@frame@np.array(SKEW[k], float)@frame.T@ETA for k in (2, 4, 5)])
        g = np.einsum("ij,kij->k", gk[0, 0, 3], P)/np.linalg.det(frame)
        y = 4*gy[0, 0]@frame[:, :3]/np.linalg.det(frame)
        # Remove the central inverse cofactor before differencing.
        mat = F(e)[0]
        return np.r_[np.linalg.det(mat)*np.linalg.solve(mat.T, g), y]
    def recover(h):
        parts = []
        for r, p in product([-1, 1], repeat=2):
            # exp(ix) = cos(x) + i cos(x - pi/2)
            C = sum((1j)**(i+j)*row(h*r, h*p, -i*np.pi/2, -j*np.pi/2)
                    for i, j in product([0, 1], repeat=2))
            parts.append((r*p)*C)
        return sum(parts)/(4*h*h)
    G = (4*recover(.00125)-recover(.0025))/3
    freq = D*d+t*a
    S, C = np.sin(freq), (1+np.cos(freq))/2
    r = np.sin(D)
    Z = np.array([a[j]*sum(w[i]*(C[j]*S[i]-.25*r*d[i]) for i in range(3)) -
                  sum(a[i]*w[i]*(C[i]*S[j]-.25*r*d[j]) for i in range(3))
                  for j in range(3)])
    expected = np.r_[-2j*((a@w)*S-a*(w@S)), 4j*Z/3]
    err = np.max(abs(G-expected))
    assert err < 5.e-8, (t, sgn, w, G, expected, err)
    return G


def all_rows():
    for (t, sgn), w in zip(product([np.pi/3, np.pi/2, np.pi, 2*np.pi/5], [1, -1]),
                           [*np.eye(3), v, *np.eye(3), np.array([2, -1, 3])]):
        mixed_rows(t, sgn, w)
    print("Mixed terms vs 48 original loops, both meters, 8 tests within 5e-8.")


def wavetrain(j, n, include=True):
    X, Y = n[:, :3]@a, n[:, :3]@b
    smooth = (1-slow(n[:, 0], j, 3).real)/64
    f, g, w, T = (np.zeros(len(X)) for k in range(4))
    for m in range(3, j+1):
        D = (1+2*f)*(1-3*g+smooth)
        x, y = fast(X, j, m), fast(Y, j, m)
        u, z = tail(m), (tail(m+1) if m < j else 0)
        f += (u-z)*(x.real-1)
        g += (u-z)*(y.real-1)
        L = (1+2*f)*(1-3*g+smooth)
        T += 1.5*(u*u/D-z*z/L)*(x*y).real
    if include:
        for k in range(3, j.bit_length()+1):
            w += extra(k, j, X)/tail(packet(k)[0])
    F = (np.eye(3)+np.outer(a, a)*f[:, None, None]+np.outer(v, b)*g[:, None, None]
         +np.outer(v, a)*w[:, None, None]+np.outer(v, I[0, :3])*smooth[:, None, None])
    assert np.max(abs(np.linalg.det(F)-L)) < 1.e-14
    assert np.max(abs(T)) < .0001
    return F, T


def fields(j, n):
    F, T = wavetrain(j, n)
    E = np.zeros((len(n), 4, 4))
    E[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    E[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return E, T/3


def compare(j, n, include):
    basis = np.eye(4, dtype=int)[:3]
    sites = np.concatenate([n+u for u in np.vstack([basis, -basis, basis[0]*0])])
    F, T = wavetrain(j, sites, include)
    dep = F-np.eye(3)
    cof = lambda A: np.cross(A[:, :, [1, 2, 0]], A[:, :, [2, 0, 1]], axis=1)
    def div(A):
        Z = A.reshape(7, len(n), 3, 3)
        return np.einsum("insi->ns", Z[:3]-Z[3:6])/2
    N = div(cof(dep))
    mid = slice(-len(n), None)
    x = np.tile(T[mid], 7)
    full = N+div(cof(F)*np.expm1(2*(T-x))[:, None, None])
    gamma = -np.einsum("nji,nj->ni", F[mid], full)/np.linalg.det(F[mid])[:, None]
    return N, gamma


def stored():
    rng = np.random.default_rng(1296)
    n = rng.integers(-1500, 1500, size=(147, 4))
    for j in range(3, 26):
        for f1, f2 in zip(fields(j, n), fields(j+1, 2*n)):
            assert np.max(abs(f1-f2)) < 1.e-13
        for axis in (1, 3):
            def turn(i, m):
                K = Record(i).K(n*2.**(-j)+m*I[axis]*2.**(-j-2), axis, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            assert np.max(abs(turn(j, 2)-turn(j+1, 1)@turn(j+1, 3))) < 1.e-13
    print("Stored E, Phi, y=0 and the two half-rotations through grid 26.")
    print("27 classes. N/t^2 RMS, max vector error, max change in gamma(T) / t^3.")
    group = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    for j in (8, 12, 16, 24, 32, 63, 64, 96, 127, 128, 192, 256):
        t = tail(j)
        N, gamma = compare(j, group, True)
        old, gamma0 = compare(j, group, False)
        assert np.max(abs(N-old)) < 1.e-15
        phase = (group[:, :3]@d) % 3
        target = 3*np.sin(Q)*np.sin(Q*phase[:, None])*d
        err = np.max(abs(N/t**2-target))
        change = np.max(abs(gamma-gamma0))/t**3
        ampl = np.linalg.norm(N/t**2)/np.sqrt(len(group))
        print(f"{j:4} {ampl:11.7f} {err:12.7f} {change:13.7f}")
    assert abs(ampl-9/(2*np.sqrt(2))) < .02 and err < .03
    print("At h e_1: component 0 of the normalized difference (1306).")
    point = np.array([[0, 1, 0, 0]])
    for j in (12, 24, 48, 96, 192, 255, 256):
        val = sum(extra(k, j, np.array([1]))[0]/tail(packet(k)[0])
                  for k in range(3, j.bit_length()+1))
        base = compare(j, point, False)[1]
        new = compare(j, point, True)[1]
        scaled = (new-base)[0]/(tail(j)**2*val)
        assert np.max(abs(scaled-scaled[0]*a)) < .00001
        print(f"{j:4}  {scaled[0]:12.7f}")
    assert abs(scaled[0]+4.5) < .025


if __name__ == "__main__":
    from two_factors import total

    identities()
    all_rows()
    stored()
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=fields, record=Record, commutator=bracket, phase=I[2]-I[0])
