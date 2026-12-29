"""C8. Two waves with variable elliptic polarization on one stored profile."""
from itertools import product
import mpmath as mp

import numpy as np
import sympy as sp

from interference import a as a4, b as b4
from residue_cell import xyz, Q, fit, loops
from helicity import index
from layers import directions


a, b = a4[:3], b4[:3]
d = np.array([-1, 0, 1])
u = np.array([1, 2, 1])
eps = 1/32
t3 = 3**(-.75)


def transverse(z):
    return z-b*(z@b)/3


def xyz_frame(t, quarter):
    A = np.exp(1j*Q*quarter/4)
    p, w = eps*t*(u+1j*t*b), eps*t*t*(u-1j*t*b)
    F = np.eye(3)+quarter*np.outer(-2*eps*t3*u+2*eps*t3**2*b, a)
    phi = lambda v: np.exp(1j*Q*(xyz@v))
    frozen = (F+2*np.real(A*(phi(a)-phi(a)[12*quarter])[:, None, None]*np.outer(p, a)
                          +(phi(b)-phi(b)[12*quarter])[:, None, None]*np.outer(w, b)))
    assert np.max(abs(frozen[12*quarter]-F)) < 1.e-14
    assert np.max(abs(d@frozen-d)) < 1.e-14
    return F, frozen


def algebra():
    A, B, U, D = map(sp.Matrix, (a, b, u, d))
    assert U == D.cross(B) and U.cross(B) == -3*D
    t, f, g = sp.symbols("t f g", real=True)
    p, w = t*(U+sp.I*t*B), t*t*(U-sp.I*t*B)
    assert sp.simplify(p.cross(w)) == 6*sp.I*t**4*D
    assert sp.simplify(p.cross(sp.conjugate(w))) == sp.zeros(3, 1)
    H = sp.eye(3)+(f*U+g*B)*A.T
    assert H.det() == 1+3*f
    assert sp.simplify(B.dot(H.inv()*U)+9*g/H.det()) == 0
    assert all(index(m) % 4 == 3 for m in range(3, 101))
    assert tuple(xyz[12]) == (1, 1, 0)
    assert all(((-1)**(j+1)*2**(j-3)) % 3 == 1 for j in range(3, 101))
    print("Exact products, quarter phase at residue (1,1,0), determinant and b projection")

    count = 0
    for v, z, n in directions():
        if sum(map(abs, v)) != 2 or sum(map(abs, z)) != 3:
            continue
        v, z, n = map(sp.Matrix, (v, z, n))
        residues = [((v+s*z).applyfunc(lambda x: (x+1) % 3-1)) for s in (1, -1)]
        assert all(abs(n.dot(r)) == 3 and r.dot(r) == 2 for r in residues)
        assert residues[0].cross(residues[1]) != sp.zeros(3, 1)
        # Of the four sum frequencies times the four original frequencies
        # only the indicated two can reach each original output.
        for A, B in ((v, z), (z, v)):
            hits = []
            for l, m, k in product((-1, 1), (-1, 1), range(4)):
                x = (A, -A, B, -B)[k]
                if all(r % 3 == 0 for r in l*A+m*B+x-B):
                    hits.append((l, m, k))
            assert hits == [(-1, 1, 0), (1, 1, 1)]
        count += 1
    assert count == 48
    print("Both original outputs, 48 signed directions: residues and all cubic collisions exact")


def cells():
    f, g = -2*eps*t3, 2*eps*t3**2
    limit = 162*np.sin(Q)*g/(1+3*f)**2
    print("Two sites of the same profile; transverse b coefficient / (eps^3 t^5)")
    print("Real parts, full 27-site fit at machine precision")
    print(" t         origin      quarter")
    for t in (.30, .15, .08, .04):
        coeffs = []
        for x in (0, 1):
            _, F = xyz_frame(t, x)
            alpha, p, gamma, Y = fit(F)
            if t == .30:
                H, z = loops(F, alpha, p)
                assert np.max(abs(gamma-H)) < 5.e-14 and np.max(abs(Y-z)) < 5.e-14
            coeff = np.exp(-1j*Q*(xyz@b))@gamma/27
            coeffs.append(transverse(coeff)@a/(2*eps**3*t**5))
        print(f"{t:4.2f} {coeffs[0].real:12.6f} {coeffs[1].real:12.6f}")
    print(f"Limit   {0.:10.6f} {limit:12.6f}")
    assert abs(coeffs[0].real) < .05 and abs(coeffs[1].real-limit) < .05
    assert max(abs(z.imag) for z in coeffs) < 2.2


def recompute(t, quarter):
    # Directly assemble the 3 x 27 x 27 passive operator, without numpy inversion.
    prec = mp.mpf(1)/32
    T = mp.power(3, -mp.mpf(3)/4)
    A, B, U = [mp.matrix(v.tolist()) for v in (a, b, u)]
    p0 = prec*t*(U+mp.j*t*B)*mp.expjpi(mp.mpf(quarter)/6)
    w0 = prec*t*t*(U-mp.j*t*B)
    fc = mp.eye(3)+quarter*(-2*prec*T*U+2*prec*T**2*B)*A.T
    F, co, det = [], [], []
    ib = np.arange(27).reshape(3, 3, 3)
    def wave(idx, vec):
        return mp.expjpi(mp.mpf(2*int(xyz[idx]@vec))/3)
    for k in range(27):
        add = (wave(k, a)-wave(12*quarter, a))*p0*A.T+(wave(k, b)-wave(12*quarter, b))*w0*B.T
        M = fc+2*add.apply(mp.re)
        F.append(M)
        det.append(mp.det(M))
        co.append(det[-1]*M**-1)
    deriv = [mp.matrix(27) for _ in range(3)]
    gamma = [mp.matrix(27) for _ in range(3)]
    for idx in range(27):
        for i, sign in product(range(3), (-1, 1)):
            other = int(np.roll(ib, -sign, i).ravel()[idx])
            deriv[i][idx, other] = mp.mpf(sign)/2
            val = -sign*co[other][i, :]*F[idx]/(2*det[idx])
            for j in range(3):
                gamma[j][idx, other] = val[j]
    L = sum(deriv[i]*gamma[i] for i in range(3))+mp.ones(27)/27
    alpha = mp.lu_solve(L, mp.ones(27, 1))
    vals = (gamma[0]+gamma[1])*alpha/2
    return sum(mp.conj(wave(k, b))*vals[k] for k in range(27))/(27*prec**3*t**5)


def precision():
    print("50 decimal digits, both components of the unrounded projection")
    print("       t         origin (Re, Im)         quarter (Re, Im)")
    with mp.workdps(50):
        e = mp.mpf(1)/32
        T = mp.power(3, -mp.mpf(3)/4)
        target = 162*mp.sqrt(3)*e*T**2/(1-6*e*T)**2
        for n in (2, 4, 6):
            t = mp.mpf(10)**-n
            z = [recompute(t, k) for k in (0, 1)]
            assert abs(z[0]) < 60*t and abs(z[1]-target) < 60*t
            print(f"  1e-{n:d}  "+'   '.join(f"({float(v.real):.8f}, {float(v.imag):.8f})" for v in z))


if __name__ == "__main__":
    algebra()
    cells()
    precision()
