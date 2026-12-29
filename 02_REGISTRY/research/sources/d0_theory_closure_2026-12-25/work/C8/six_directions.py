"""C8. Four active planes, one projected pair and a masked irregular fourth wave."""
from itertools import combinations, product

import numpy as np
import sympy as sp

from hidden_shear import a, b, d, I, Q, Record, BASE, bracket
from three_steps import fast
from two_factors import packet, total

bp = np.array([0, 1, 1])
e = np.array([1, 0, 1])
dm = np.array([-1, 1, -1])
v = np.array([-1, 2, -1])
vm = np.array([-1, -2, -1])
w0 = np.array([1, 0, 1, 0])
eps = 1/256


def algebra():
    short = [q for q in product([-1, 0, 1], repeat=3)
             if q > (0, 0, 0) and sum(map(abs, q)) == 2]
    normals = set()
    for x, y in combinations(short, 2):
        n = np.cross(x, y)
        if all(n):
            assert all(abs(n) == 1)
            normals.add(tuple(n*n[0]))
    assert len(normals) == 4
    factors = [2+sum(2 if k == 0 else -1 for k in q)
               for q in product([-1, 0, 1], repeat=3)]
    print("Six short directions, four planes. Factors and counts:",
          [(i, factors.count(i)) for i in sorted(set(factors))])
    assert np.array_equal(np.cross(a, b), d) and np.array_equal(np.cross(a, bp), -dm)
    assert np.array_equal(np.cross(a, v), 2*d) and np.array_equal(np.cross(a, vm), 2*dm)

    # The four signed representatives of a fixed positive direction e.
    C, L, B, x, y, T, R = sp.symbols("C L B x y T R")
    pol = sp.Matrix([x, B, y])
    u = x+y
    M = sp.Matrix(e)
    l = sp.Matrix([L, 1, L])
    r = sp.Rational(1, 4)
    c = sp.Matrix([C, r, C])
    for sign in [-1, 1]:
        mode = sp.Matrix([sign, 1, sign])
        Z = sp.Matrix([M[j]*sum(pol[i]*(c[j]*l[i]-r*mode[i]) for i in range(3))
                       -sum(M[i]*pol[i]*(c[i]*l[j]-r*mode[j]) for i in range(3))
                       for j in range(3)])
        assert sp.expand(u*l-M*(l.dot(pol))) == sp.Matrix([-B, u, -B])
        assert sp.expand(Z-(C-r)*sp.Matrix([B, -u, B])) == sp.zeros(3, 1)
        raw = sp.Matrix([(2*T-(1+sum(c)-c[j])*R)*l[j]+4*Z[j]/3 for j in range(3)])
        reduced = raw.subs({T: -u, B: -u*L})
        assert sp.expand(reduced[0]-L*reduced[1]-L*(C-r)*R) == 0
        assert sp.expand(reduced[1].subs(R, 0)+(2+4*(C-r)/3)*u) == 0
    print("Exact projected rows at both signs and elimination in (1323).")

    # A finite check of coincidences, including intersections with 2k in the group.
    K = 84
    lines = {}
    for m in short:
        t = np.arange(K)[:, None]*np.array(m)[None, :]
        for idx in product([-1, 1], repeat=3):
            orbit = frozenset(map(tuple, ((K//3)*np.array(idx)+t) % K))
            lines.setdefault(orbit, []).append((m, idx))
    assert len(lines) == 36
    duplicates = [z for z in lines.values() if len(z) > 1]
    assert len(duplicates) == 12
    assert all(len(z) == 2 and z[0][0] == z[1][0] for z in duplicates)
    for x, y in combinations(lines, 2):
        for k in x & y:
            assert all(6*s % K == 0 for s in k)
    print("On the 84-grid, 36 lines, 12 with double input. Every crossing doubles into Q.")


def tail(m):
    return eps/m**.5


def added(m):
    return eps/m**.75


def mask(k, j, z):
    M, _, p = packet(k)
    if M//2 >= j:
        return np.zeros(len(z))
    den = 1 << (j-M//2)
    x = np.array([int(v0)*p % den / den for v0 in z])
    return added(M)*(np.cos(2*np.pi*x)-1)*(1+2*fast(z, j, M).real)/3


def frame(j, n):
    X, Y, Yp, Z = (n[:, :3]@np.stack([a, b, bp, e]).T).T
    f, g, gp, w, T = (np.zeros(len(n)) for k in range(5))
    for m in range(3, j+1):
        fx, fy, fp = (fast(z, j, m) for z in (X, Y, Yp))
        u, t = tail(m), tail(m+1) if m < j else 0
        f += (u-t)*(fx.real-1)
        g += (u-t)*(fy.real-1)
        gp += (u-t)*(fp.real-1)
        T += 1.5*(u*u-t*t)*((fx.conj()*fp).real-(fx*fy).real)
    for k in range(3, j.bit_length()+1):
        w += mask(k, j, Z)
    F = (np.eye(3)+np.outer(a, a)*f[:, None, None]+np.outer(v, b)*g[:, None, None]
         +np.outer(vm, bp)*gp[:, None, None]+np.outer(e, e)*w[:, None, None])
    return F, T, w


def fields(j, n):
    F, T, _ = frame(j, n)
    E = np.zeros((len(n), 4, 4))
    E[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    E[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return E, T/3


def check_storage():
    n = np.random.default_rng(1320).integers(-10000, 10000, size=(109, 4))
    for i in range(3, 22):
        for u, z in zip(fields(i, n), fields(i+1, n*2)):
            assert np.max(abs(u-z)) < 1.e-13
        for axis in (1, 3):
            def R(j, l):
                k = Record(j).K(n*2.**(-i)+l*I[axis]*2.**(-i-2), axis, 0)
                return np.linalg.solve(I-k/2, I+k/2)
            assert np.max(abs(R(i, 2)-R(i+1, 1)@R(i+1, 3))) < 1.e-13
    print("Stored frame, meters, y=0, both half-rotation products through grid 22.")


def measures():
    n = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    E = np.eye(4, dtype=int)[:3]
    print("27 classes: N/t^2 RMS, max vector error, |F(h b0)-I|/t.")
    for j in (8, 12, 16, 24, 32, 63, 64, 96, 127, 128, 192, 255, 256, 384):
        sites = np.concatenate([n+x for x in np.vstack([E, -E])])
        f, _, _ = frame(j, sites)
        A = f-np.eye(3)
        cof = np.cross(A[:, :, [1, 2, 0]], A[:, :, [2, 0, 1]], axis=1).reshape(6, 27, 3, 3)
        N = np.einsum("insi->ns", cof[:3]-cof[3:])/2/tail(j)**2
        s = lambda m: np.sin(Q*((n[:, :3]@m) % 3))[:, None]
        target = 3*np.sin(Q)*(dm*s(dm)-d*s(d))
        rms = np.linalg.norm(N)/np.sqrt(len(n))
        err = np.max(abs(N-target))
        assert err < 8*j**(-.25) and abs(rms-4.5) < 1.2*j**(-.25)
        print(f"{j:3}  {rms:11.7f} {err:12.7f} {np.linalg.norm(A[0])/tail(j):10.6f}")
    # Nonzero part beyond the leading cancellation. Use all central cofactors.
    sites = np.array([2, 2, 2, 0])+np.vstack([E, -E])
    F, _, W = frame(5, sites)
    def row(A):
        cof = np.cross(A[:, :, [1, 2, 0]], A[:, :, [2, 0, 1]], axis=1)
        return np.einsum("isi->s", cof[:3]-cof[3:])/2
    part = row(F)-row(F-W[:, None, None]*np.outer(e, e))
    expected = added(8)*((3-np.sqrt(3))*(tail(3)-tail(4))+6*tail(5))*a
    assert np.max(abs(part-expected)) < 1.e-14
    print(f"Nonzero difference from W, grid 5, node (2,2,2): {part[0]:.9e} * a")
    print("Single constituent vs their sum with the current added wave; normalized by s_M t_i^2.")
    for k in range(3, 10):
        m, p, _ = packet(k)
        j = 3*m//4+int(k % 2 == 0)
        z = n[:, :3]@e
        H = mask(k, j, z+3)-mask(k, j, z)
        assert abs(H[0]) >= 2*added(m)/p**2
        alpha = -(3j/4)*np.exp(1j*Q*((-1)**j)*((n[:, :3]@d) % 3))
        beta = (3j/4)*np.exp(1j*Q*((-1)**j)*((n[:, :3]@dm) % 3))
        ratio = np.max(abs(H*(alpha+beta)))/added(m)
        assert ratio < 1.e-13
        print(f"{j:3} {np.max(abs(H*alpha))/added(m):11.7f} {ratio:.1e}")



def compare():
    from hidden_shear import mixed_rows

    for theta, sign, w in [(1.4, 1, b), (2.1, -1, d), (np.pi/3, 1, a), (np.pi, -1, v)]:
        x = mixed_rows(theta-sign*Q, sign, w, a=e, d=d)
        y = mixed_rows(theta+sign*Q, sign, w, a=e, d=dm)
        assert np.max(abs(x-y)) < 5.e-8
        C = (1+np.cos(theta))/2
        rhs = -1j*np.sin(sign*Q)*np.array([-w[1], e@w, -w[1]])
        expected = np.r_[2*rhs, 4*(C-.25)*rhs/3]
        assert np.max(abs(x-expected)) < 5.e-8
    print("Projected mixed rows for both carriers and their difference within 5e-8.")


if __name__ == "__main__":
    algebra()
    compare()
    check_storage()
    measures()
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=fields, record=Record, commutator=bracket, phase=w0-2*I[0])
