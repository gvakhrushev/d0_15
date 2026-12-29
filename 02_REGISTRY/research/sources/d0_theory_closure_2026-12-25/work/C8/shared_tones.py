"""C8. Four coincident harmonics from two different pairs of 211 planes."""
from itertools import product
from math import sqrt

import numpy as np
import sympy as sp

from four_planes import S, Q, E, I, BASE, Record, bracket, w0, total, cofactor, fast
from triangle import original

e0 = E[0]
a, d = np.array([0, 1, -1]), np.array([0, 1, 1])
b = {q: e0+q*d for q in S}
c = {p: e0+p*a for p in S}
v = {q: np.array([-1, -q, 0]) for q in S}
w = {p: np.array([-1, 0, p]) for p in S}
k = {(p, q): np.array([1, -(p+q)//2, (p-q)//2]) for p, q in product(S, repeat=2)}
K = np.stack(list(k.values()))
drivers = np.stack([a, d, b[1], b[-1], c[1], c[-1]])
polar = np.stack([a, d, v[1], v[-1], w[1], w[-1]])
EPS = 2.**-10


def symbol():
    # The sign of each term comes from the actual cross product in (12).
    for j, t in product(range(6), repeat=2):
        u, z = drivers[[j, t]]
        m = np.cross(u, z)
        if not all(m):
            continue
        i, h = sorted((j, t))
        assert (i == 0 and h in (2, 3)) or (i == 1 and h in (4, 5))
    for (p, q), angle in k.items():
        assert np.array_equal((e0+p*a+q*d+1) % 3-1, angle)
        x, y = -q*np.cross(a, v[q]), p*np.cross(d, w[p])
        assert np.array_equal(x, [1, -q, -q])
        assert np.array_equal(y, [1, -p, p])
        assert np.array_equal(x+y, 2*angle)
        assert any(np.cross(x, angle)) and any(np.cross(y, angle))
        assert abs(d@x) == abs(a@y) == 2 and abs(a@angle) == abs(d@angle) == 1
        print((p, q), x.tolist(), "+", y.tolist(), "= 2 times", angle.tolist())
    acts = []
    for r in product((-1, 0, 1), repeat=3):
        h = 8-6*abs(r[0])-3*(abs(r[1])+abs(r[2]))
        if abs(h) == 1:
            assert h == -1 and tuple(np.array(r)*r[0]) in map(tuple, K)
            acts.append(r)
    assert len(acts) == 8
    # Check the full real tables, including the sum over both signs.
    pts = np.indices((3, 3, 3)).reshape(3, -1).T
    f = np.where(pts@drivers.T % 3 == 0, 2, -1)
    parts = f[:, :, None]*polar
    row = np.cross(parts[:, 0], parts[:, 3]-parts[:, 2])+np.cross(
        parts[:, 1], parts[:, 4]-parts[:, 5])
    assert np.array_equal(row, 2*np.where(pts@K.T % 3 == 0, 2, -1)@K)
    print("Real table on 27 nodes. Eight active frequencies. Each single part fails.")


def stencil():
    rng = np.random.default_rng(1576)
    n = 24
    fields = rng.integers(-100, 100, (6, n, 3))
    # Throughout the integer test B,C and N have been doubled.
    def coefficients(fs):
        h = len(fs[0])
        coords = np.indices((h,)*3).reshape(3, -1).T@drivers.T
        letters = np.array([f[z % h] for f, z in zip(fs, coords.T)])
        jets = np.roll(fs, -1, axis=1)-np.roll(fs, 1, axis=1)
        jets[:2] += 2*(np.roll(fs[:2], 1, axis=1)-fs[:2])
        m = np.arange(6)
        A, D, bp, bm, cp, cm = jets[m[:, None], coords.T % h]
        val = np.cross(A, bm-bp)+np.cross(D, cp-cm)
        F = np.einsum("ina,ib->nab", letters, drivers)
        J = cofactor(F).reshape((h,)*3+(3, 3))
        actual = sum(np.roll(J[..., i], -1, axis=i)-np.roll(J[..., i], 1, axis=i)
                     for i in range(3))
        assert np.array_equal(val.reshape(actual.shape), actual)
        return actual, jets
    N, j = coefficients(fields)
    coarse, _ = coefficients(fields[:, ::2])
    L = sum(weight*(np.roll(N, -1, axis=i)+np.roll(N, 1, axis=i))
            for i, weight in enumerate((2, 1, 1)))
    assert np.array_equal(L[::2, ::2, ::2], coarse)
    assert np.any((L-2*N-np.roll(N, -1, axis=0)-np.roll(N, 1, axis=0)
                   -sum(np.roll(N, h, axis=i) for h in S for i in (1, 2)))[::2, ::2, ::2])
    for x, h, u, m in product(range(3), range(2), range(2), S):
        # Holding r-mY fixed, shift r+mY by four.
        assert np.array_equal(drivers[:4]@np.array([2, m, m]), [0, 2*m, 2+2*m, 2-2*m])
        t = u-h+2*x
        y = 2*h+1
        sh = np.array([(y+2*u+1)//2, (t+u-h)//2, (u-h-t)//2])
        assert np.array_equal(drivers[:4]@sh, [t, u-h, 2*u+1, 2*h+1])
    # Read the untouched X,Y coefficients at the allowed points of one lattice only.
    for r, t, u, h in product(range(4), range(3), range(3), range(3)):
        delta = u-h
        xi = delta+2*t
        def read(z):
            return N[(r+u+h+z) % n, ((delta+xi)//2) % n, ((delta-xi)//2) % n]
        part2 = sum(np.cross(j[1, delta % n],
                            j[4, (r+u+h+z+xi) % n]-j[5, (r+u+h+z-xi) % n])
                    for z in (1, 3, 5))
        val = sum(read(z) for z in (1, 3, 5))-part2
        jm = fields[3, r+2*h+6]-fields[3, r+2*h]
        jp = fields[2, r+2*u+6]-fields[2, r+2*u]
        assert np.array_equal(val, np.cross(j[0, xi % n], jm-jp))
    print("Exact central minors and storage, determinant four, all parity offsets.")
    print("The old multiplier for 111 fails on the same integer profiles.")


def background():
    # The series proof is in the note. This is its Jacobian at the rational model.
    tri = [(i, j) for j in range(3) for i in range(j+1)]
    B = sp.Matrix(BASE).applyfunc(sp.Rational)
    x = sp.symbols("x0:10")
    T = sp.eye(3)
    for z, (i, j) in zip(x, tri):
        T[i, j] += z
    P = B.copy()
    P[1:, :3] = B[1:, :3]*T
    for i in range(4):
        P[0, i] += x[i+6]
    G = P.T*sp.diag(1, -1, -1, -1)*P
    V = sp.Matrix([G[i, j] for j in range(4) for i in range(j+1)])
    det = V.jacobian(x).subs(dict.fromkeys(x, 0)).det()
    assert det and B.det() == 1
    Z = sp.Matrix(bracket).applyfunc(sp.Rational)
    assert max(map(abs, Z)) < 3
    W = B.inv()*Z*B.inv().T
    assert W[:3, 3] == sp.Matrix([7, -64, 7])/32

    def direct(F):
        return -F.det()*(F.inv()*Z*F.inv().T)[1, 3]

    def complementary(F):
        return -sum((-1)**(i+j)*Z[i, j]*F[[r for r in range(4) if r not in (i, j)], [0, 2]].det()
                    for j in range(4) for i in range(j))
    assert direct(B) == complementary(B) == 2
    for i in range(4):
        changed = B.copy()
        changed[i, 2] += sp.Rational(i+1, 16)
        assert direct(changed) == complementary(changed)
    print("Jacobian at BASE =", det, "and H(BASE) = 2. Minors checked exactly.")


def amp(m):
    return EPS*m**(-1/6)


def wave(z, i, t):
    m = 1 << t
    if t % 2 == 0:
        num, denpow = 1, i-m+1
    else:
        num, denpow = (1 << (m//2))//(2*t+3), i-m//2
    if denpow <= 0:
        return np.zeros(z.shape)
    den = 1 << denpow
    phase = np.array([(num*int(q) % den)/den for q in z.ravel()]).reshape(z.shape)
    return amp(m)**2*(np.cos(2*np.pi*phase)-1)


def data(i, pts, local=False):
    args = pts[:, :3]@drivers.T
    phi = pts[:, :3]@K.T
    values = np.zeros(args.shape)
    T = np.zeros(len(pts))
    it = range(3, i.bit_length()+1)
    if local:
        ix = i.bit_length()-1
        assert i >= 4096 and ix % 2 == 0 and i-(1 << ix) in (0, 1)
        assert np.max(abs(pts)) <= 4
        it = (ix,)
    for m in range(i-96 if local else 3, i+1):
        t, h = amp(m), amp(m+1) if m < i else 0.
        osc = fast(args, i, m)
        values[:, :2] += (t-h)*(osc[:, :2].real-1)
        values[:, 2:] += (t-h)*osc[:, 2:].imag
        T += 1.5*(t*t-h*h)*fast(phi, i, m).imag.sum(axis=1)
    W = sum((wave(args[:, 2:4], i, t) for t in it), start=np.zeros((len(pts), 2)))
    main = np.einsum('nk,ki,kj->nij', values, polar, drivers)
    extra = np.einsum('nk,ki,kj->nij', W, polar[2:4], drivers[2:4])
    return main, extra, T


def frame(i, pts):
    H, W, T = data(i, pts)
    out = np.zeros((len(pts), 4, 4))
    out[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@(E+H+W))
    out[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return out, -T/9


def storage():
    phase = w0-2*I[0]
    assert np.array_equal(phase, [-1, 0, 1, 0]) and phase[1] == phase[3] == 0
    assert a[1] != 0  # The new short profile cannot serve as the rotation phase.
    amp_bound = (8+4*sqrt(6))*amp(3)+4*sqrt(6)*amp(8)**2/(1-2**(-1/3))
    assert amp_bound < .02 and 6*amp(3)**2 < 1.e-5
    print("Uniform spatial bound", round(amp_bound, 10))
    rng = np.random.default_rng(1587)
    points = rng.integers(-1024, 1024, (137, 4))
    for i in [*range(3, 24), 31, 32, 63, 64, 127, 128]:
        for x, y in zip(frame(i, points), frame(i+1, 2*points)):
            assert np.max(abs(x-y)) < 1.e-13
        if i <= 23:
            for axis, sector in product((1, 3), (0, 15)):
                def turn(j, l):
                    Z = Record(j).K(points*2.**(-i)+l*I[axis]*2.**(-i-2), axis, sector)
                    return np.linalg.solve(I-Z/2, I+Z/2)
                assert abs(turn(i, 2)-turn(i+1, 1)@turn(i+1, 3)).max() < 2.e-13
    for t in range(7, 14, 2):
        m = 1 << t
        z = np.array([3])
        for i in range(3*m//4, m+1):
            assert -wave(z, i, t)[0] >= 2*amp(m)**2/(2*t+3)**2
    print("Storage, half-rotations and odd block lower bound checked.")


def residue():
    # Exact coefficients on the 6^3 cell, with the sign of the sine at an even level.
    M = sp.Matrix
    rho = sp.sqrt(3)
    def sin(m):
        return (0, rho/2, -rho/2)[m % 3]

    def cos(m):
        return (1, -sp.S.Half, -sp.S.Half)[m % 3]

    def linear(V):
        return V.trace()*sp.eye(3)-V.T

    def values(s):
        H = sp.zeros(3)
        for j, z in enumerate(drivers):
            fac = cos(s@z)-1 if j < 2 else sin(s@z)
            H += fac*M(polar[j])*M(z).T
        W = sum((-2*(s@b[q] % 2)*M(v[q])*M(b[q]).T for q in S), sp.zeros(3))
        p = 3*sum(sin(s@h) for h in K)
        return H, W, p

    def div(fn, s):
        return sum((sg*fn(s+sg*E[j])[:, j] for j in range(3) for sg in S),
                   sp.zeros(3, 1))/2

    def cubic(s):
        H, _, p = values(s)
        return p*linear(H)

    def C(s):
        return div(cubic, s)

    def curl(fn, s):
        return sum((sg*M(E[j]).cross(fn(s+sg*E[j])) for j in range(3) for sg in S),
                   sp.zeros(3, 1))/2

    def second(s):
        H, _, p = values(s)
        return H.cofactor_matrix()+p*sp.eye(3)

    def fourth(s):
        H, W, p = values(s)
        return p*(H.cofactor_matrix()+linear(W))+p*p*sp.eye(3)/2

    for x in product(range(3), repeat=3):
        assert not any(div(second, np.array(x)))
    assert C(0*e0) == sp.zeros(3, 1) and C(e0) == -45*M(e0)/2
    assert div(fourth, 0*e0) == 60*rho*M(e0)
    cur = sp.expand(curl(C, E[2]))
    assert cur == 9*rho*M(E[1])/4
    for m in range(5):
        # A gradient added to the cubic row cannot change its central curl.
        def changed(s):
            return C(s)+div(lambda z: sp.eye(3)*int((z@mvec+7)**3 % 19), s)
        mvec = np.array([1, -1, m])
        assert sp.expand(curl(changed, E[2])) == cur
    print("Exact coefficients at 0, e0 and curl at e2: 60*sqrt(3), -45/2,", list(cur))
    x = sp.symbols('x')
    assert sp.expand((x-1)*(1+x**3)-(x**2-1)*(x**2-x+1)) == 0
    z = np.indices((6, 6, 6)).sum(axis=0)
    D = lambda f, ax: np.roll(f, -1, axis=ax)-np.roll(f, 1, axis=ax)
    vec = (-1.)**z
    assert np.max(abs(np.diff(vec, axis=1))) == 2
    for r in range(3):
        assert np.max(abs(D(vec, r))) == 0
        vec = (vec+np.roll(vec, -3, axis=r))/2
    assert not np.any(vec)
    print("The alternating field is missed by central differences and removed by averaging.")


def probe():
    B = sum(np.outer(v[s], b[s]) for s in S)
    L = np.trace(B)*E-B.T
    assert np.array_equal(L, np.array([[-2, 0, 0], [0, -2, 0], [0, 2, -4]]))
    assert np.array_equal(-2*L@(6*e0), 24*e0)
    assert np.array_equal(-3*np.cross(a, v[1]-v[-1]), 6*e0)
    xyz = np.indices((3, 3, 3)).reshape(3, -1).T
    pts = np.concatenate([xyz+h for h in np.vstack([E, -E])])
    target = -3*np.sin(Q)*np.cos(Q*(xyz@K.T))@K
    assert abs(np.linalg.norm(target)/sqrt(27)-3*sqrt(3)) < 1.e-13

    def div(cof):
        g = cof.reshape(6, 27, 3, 3)
        return np.einsum("insi->ns", g[:3]-g[3:])/2

    def mixed(H, W):
        # This expression avoids subtracting two order t^2 matrices.
        u, v0 = [1, 2, 0], [2, 0, 1]
        return np.cross(W[:, :, u], H[:, :, v0], axis=1)+np.cross(
            H[:, :, u], W[:, :, v0], axis=1)+cofactor(W)

    print("Grid      RMS(N/t^2)   max diff N/t^3    weighted/t^4     next diff/t^3")
    for m in (4, 6, 8, 10, 12, 16, 20, 24, 28):
        i = 1 << m
        t, h = amp(i), amp(i+1)
        H, W, T = data(i, pts, i > 4096)
        now = div(cofactor(H+W))/t**2
        assert np.max(abs(now-target)) < 60/i+20*t
        diff = mixed(H, W)
        change = abs(div(diff)).max()/t**3
        lin = (np.trace(W, axis1=1, axis2=2)[:, None, None]*E-W.transpose(0, 2, 1))
        weighted = div(np.expm1(2*T)[:, None, None]*(lin+diff))[0, 0]/t**4
        H1, W1, _ = data(i+1, pts, i > 4096)
        after = div(mixed(H1, W1))[9, 0]/(t*t*h)
        if i >= 256:
            assert change < 40/i
            assert abs(weighted-24*sqrt(3)) < 100*(t+1/i)
            assert abs(after-6) < 20/i
        print(f"{i:9}   {np.linalg.norm(now)/sqrt(27):11.8f}    {change:13.10f}"
              f"     {weighted:12.8f}     {after:12.8f}")


if __name__ == "__main__":
    symbol()
    stencil()
    background()
    storage()
    residue()
    probe()
    original(frame)
    print("Original comparison rows at BASE (the rational reference).")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=frame, record=Record, commutator=bracket, phase=w0-2*I[0])
