"""C8. Two 111 planes, one hidden column, no constant polarization hypothesis."""
from itertools import product
from collections import defaultdict
from math import sqrt

import numpy as np
import sympy as sp

from cross_readout import a, e, b, d, E, I, Q, BASE, Record, packet, bracket, w0
from hidden_shear import mixed_rows
from three_steps import fast
from two_factors import total

dp = np.array([-1, 1, 1])
v = np.array([-1, 2, -1])
eps = 1/1024


def algebra():
    x, y, z, u, w, f, g, h = sp.symbols("x y z u w f g h")
    A, B, C, V, D = (sp.Matrix(s.tolist()) for s in (a, b, e, v, d))
    F = sp.eye(3)+f*V*A.T+g*A*B.T+h*A*C.T
    cof = F.cofactor_matrix()
    assert sp.expand(F.det()) == 1+g-6*f*g+4*f*h
    assert sp.expand(cof.T*A) == A-2*f*V and F.T*D == D
    assert sp.expand(cof-cof.subs(h, 0)) == -h*C*A.T+4*f*h*D*sp.Matrix([[0, 1, 0]])
    assert V.cross(A) == -2*D
    print("Exact determinant, cofactor difference, hidden transverse component in (1477).")

    def response(n, j, k, col):
        beta = sp.Rational(1, 4)
        l, j = sp.Matrix(k), sp.Matrix(j)
        cc = [beta if l[t] else 1 for t in range(3)]
        angular = j.dot(col)*l-j*col.dot(l)
        readout = sp.Matrix([j[t]*sum(col[i]*(cc[t]*l[i]-beta*n[i]) for i in range(3))
                             -sum(j[i]*col[i]*(cc[i]*l[t]-beta*n[t]) for i in range(3))
                             for t in range(3)])
        return angular, readout
    table = defaultdict(list)
    W = sp.Matrix([x, y, z])
    for n, j, sign in product([d, dp, -d, -dp], [a, b, e], [-1, 1]):
        k = (n+sign*j+1) % 3-1
        assert not any(np.array_equal(k, q) for q in (d, -d, dp, -dp))
        pro, read = response(n, j, k, W)
        table[tuple(map(int, k))].append((tuple(j), int(j@n), sign))
        if j@n == 0:
            kernel = sp.Matrix(k).cross(pro).col_join(sp.Matrix(k).cross(read)).jacobian(W)
            assert kernel.rank() == 3
        else:
            hidden = a if np.array_equal(j, e) else e
            kernel = pro.col_join(read).jacobian(W)
            assert kernel.rank() == 2 and kernel*sp.Matrix(hidden) == sp.zeros(6, 1)
    for q in (tuple(a), tuple(-e)):
        assert len(table[q]) == 1 and table[q][0][0] == tuple(b)
    for q in ((-1, 1, 0), (1, 1, 0)):
        assert len([rec for rec in table[q] if rec[0] != tuple(b)]) == 1
    assert sorted(len(v) for v in table.values()) == [1]*8+[2]*8
    pro, read = response(d, a, b, W)
    det = sp.Matrix([B.dot(W), read[0], read[1]+read[2]]).jacobian(W).det()
    assert det == -sp.Rational(9, 16)
    p = E[1]
    m1 = response(d, e, p, W)[0]
    m2 = response(dp, a, p, sp.Matrix([0, w, u]))[0]
    assert sp.expand(m1+m2) == sp.Matrix([-y-w, x+z-u, -y+w])
    print("24 signed terms on", len(table), "frequencies, determinant (1474):", det)
    print("Kernel on all transverse terms exact. Axis row (1475) separates both signs.")


def read_original():
    for n, j, s in product([d, dp], [a, b, e], (-1, 1)):
        mixed_rows(s*Q, 1, np.array([1., 2., -1.]), a=j, d=n)
    for n, j, hidden in ((d, e, a), (dp, a, e)):
        for t in (1.272, -Q, np.pi):
            assert np.max(abs(mixed_rows(t, 1, hidden, a=j, d=n))) < 5.e-8
    print("Mixed rows vs 48 orientations in both meters: all table entries, six hidden tests.")


def amp(i):
    return eps*i**(-.25)


def shear(i):
    return eps*i**(-.125)


def sample(j, n):
    x, y, z, s = (n[:, :3]@np.stack([a, b, e, d]).T).T
    f, g, h, T = np.zeros((4, len(n)))
    r = np.stack([x, y, s])
    for m in range(3, j+1):
        u, t = amp(m), amp(m+1) if m < j else 0.
        f0, g0, t0 = fast(r, j, m).real-1
        f += (u-t)*f0
        g += (u-t)*g0
        T += 1.5*(u*u-t*t)*t0
    for k in range(3, j.bit_length()+1):
        m, _, p = packet(k)
        if m//2 < j:
            den = 1 << (j-m//2)
            X = np.array([int(v0)*p % den / den for v0 in z])
            h += shear(m)*(np.cos(2*np.pi*X)-1)
    return f, g, h, T


def frame(j, n):
    f, g, h, T = sample(j, n)
    F = (E+np.outer(v, a)*f[:, None, None]+np.outer(a, b)*g[:, None, None]
         +np.outer(a, e)*h[:, None, None])
    A = np.zeros((len(n), 4, 4))
    A[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    A[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return A, T/3


def storage():
    bound = 2*(sqrt(12)+2)*amp(3)+4*shear(8)/(1-2**(-1/8))
    assert bound < .06
    print("Uniform bound on ||F-I||:", round(bound, 9))
    n = np.random.default_rng(1476).integers(-10000, 10000, size=(85, 4))
    for i in range(3, 23):
        for old, new in zip(frame(i, n), frame(i+1, 2*n)):
            assert np.max(abs(old-new)) < 1.e-13
        for axis in (1, 3):
            def turn(j, l):
                k = Record(j).K(n*2.**(-i)+l*I[axis]*2.**(-i-2), axis, 0)
                return np.linalg.solve(I-k/2, I+k/2)
            assert np.max(abs(turn(i, 2)-turn(i+1, 1)@turn(i+1, 3))) < 1.e-13
    print("Stored fields and two half-rotations through grid 23.")


def increments(f, g, h):
    # Work with cof(F)-I by exact expansion. Include the mixed fg and fh
    # before taking any differences, to avoid subtracting near-unit terms.
    def two(u, w):
        return (u@w)*E-np.outer(w, u)
    def mat(x):
        return x[:, None, None]
    return (mat(f)*two(v, a)+mat(g)*two(a, b)+mat(h)*two(a, e)
            +mat(f*g)*np.outer(np.cross(v, a), np.cross(a, b))
            +mat(f*h)*np.outer(np.cross(v, a), np.cross(a, e)))


def measure():
    n = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    n[0] = [1, 0, 0, 0]
    n[9] = [0, 0, 0, 0]
    sites = np.concatenate([n+x for x in np.vstack([I[:3], -I[:3]]).astype(int)])
    def div(cof):
        g = cof.reshape(6, 27, 3, 3)
        return np.einsum("insi->ns", g[:3]-g[3:])/2
    target = 3*np.sin(Q)*np.sin(Q*((n[:, :3]@d) % 3))[:, None]*d
    assert abs(np.linalg.norm(target)/sqrt(len(n))-9/(2*sqrt(2))) < 1.e-13
    print("i      N/t^2 RMS        weighted difference/(W t^3)    |W(h)|/s_M")
    for j in (12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024):
        f, g, h, T = sample(j, sites)
        cof = increments(f, g, h)
        ref = increments(f, g, 0*h)
        assert abs(div(cof)-div(ref)).max() < 1.e-16
        N = div(cof)/amp(j)**2
        assert np.max(abs(N-target)) < 25/j
        delta_cof = (-h[:, None, None]*np.outer(e, a)
                     +4*(f*h)[:, None, None]*np.outer(d, E[1]))
        assert abs(delta_cof-cof+ref).max() < 1.e-16
        G = div(np.expm1(2*T)[:, None, None]*delta_cof)
        f0, _, h0, _ = sample(j, n)
        diff = (np.expm1(2*T[27:54])-np.expm1(2*T[108:135]))/2
        assert np.max(abs(G-4*(f0*h0*diff)[:, None]*d)) < 1.e-21
        ratio = G[0, 0]/h0[0]/amp(j)**3
        assert abs(ratio-13.5) < 30/j
        M = 1 << (j-1).bit_length()
        print(f"{j:4}   {np.mean((N**2).sum(axis=-1))**.5:12.8f}"
              f"    {ratio:26.8f}   {abs(h0[0])/shear(M):11.7f}")


if __name__ == "__main__":
    algebra()
    read_original()
    storage()
    measure()
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=frame, record=Record, commutator=bracket, phase=w0-2*I[0])
