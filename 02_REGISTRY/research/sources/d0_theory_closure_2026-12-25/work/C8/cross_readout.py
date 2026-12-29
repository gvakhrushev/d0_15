"""C8. Mixed shift test for two hidden cubic harmonics on the original lattice."""

from itertools import combinations, product
from math import sqrt
from functools import lru_cache

import numpy as np
import sympy as sp

from six_directions import a, e, b, bp, d, dm, v, vm, I, Q, Record, BASE, bracket, w0
from three_steps import fast
from two_factors import packet, total

eps = 1/512
axes = np.array([a, e, b, bp, [1, -1, 0], [1, 1, 0]])
pol = np.array([a, e, v, vm, [1, 0, 0], [1, 0, 0]])
D = np.array([(1, u, w) for u, w in product((-1, 1), repeat=2)])
triads = [(0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4)]
E = np.eye(3, dtype=int)


def plane(n):
    return list(np.flatnonzero(axes@n == 0))


def determinant(P, ids):
    i, j, k = ids
    return int(np.cross(P[i], P[j])@P[k])


def cases():
    for direction in D:
        ids = plane(direction)
        for q in range(6):
            if q in ids:
                continue
            for r, s in combinations(ids, 2):
                if not all(np.cross(axes[q], axes[s])):
                    r, s = s, r
                assert all(np.cross(axes[q], axes[s]))
                yield direction, q, r, s


def check_spaces():
    bad = np.array([[1, 2, 10], [1, 5, 13], [1, 3, 10],
                    [1, 6, 19], [1, 4, 10], [1, 7, 27]])
    assert sorted(tuple(plane(n)) for n in D) == triads
    assert all(abs(determinant(pol, ids)) == 2 for ids in triads)
    det = [determinant(bad, ids) for ids in triads]
    assert det == [0, 23, -22, 3]
    # For lines, a pair can be recovered if its nonzero cross product
    # is outside the span of the remaining products on its plane.
    def recover(i, j):
        n = np.cross(axes[i], axes[j])
        if not all(n):
            return False
        k, = set(plane(n)) - {i, j}
        return determinant(bad, (i, j, k)) != 0
    hidden = {}
    for n, q, r, s in cases():
        if not recover(q, r) and not recover(q, s):
            hidden.setdefault((tuple(n), q), []).append(np.cross(bad[r], bad[s]))
    assert len(hidden) == 6
    for (n, q), missing in hidden.items():
        assert len(missing) == 1 and any(np.cross(n, missing[0]))
    assert np.array_equal(np.cross(v, a), -2*d)
    assert not np.any(np.cross(a, a)) and np.array_equal(np.cross(e, a), [0, 2, 0])
    print("Condition (1455) for four triples:", det,
          "hidden but transverse lines:", len(hidden))
    print("Negative control: K contains a tensor a (x) d and P a = 0.")


def cofactor(x):
    return np.cross(x[..., [1, 2, 0]], x[..., [2, 0, 1]], axis=-2)


def shift(x, delta):
    return np.roll(x, tuple(-v for v in delta), axis=tuple(range(len(delta))))


def operator(x, r, s, index_r, index_s):
    # Twice D_rs in (1448). Its two arguments may live on a larger tensor.
    out = np.zeros_like(x)
    for j, c in enumerate(np.cross(r, s)):
        w = np.zeros(x.ndim, int)
        w[index_r], w[index_s] = r[j], s[j]
        out += c*(shift(x, w)-shift(x, -w))
    return out


def annihilator(x, normal, to_step):
    for n in D:
        if any(np.cross(n, normal)):
            x = shift(x, to_step(n))-x
    return x


def integer_shifts():
    # Six scalar profiles, all planes active. Pairs are read from full cofactors.
    size = 12
    p = np.arange(size)
    n = np.indices((size,)*3).transpose(1, 2, 3, 0)
    alpha = np.random.default_rng(1450).integers(-3, 4, size=(6, size))
    R = np.array([(1, j, j*j) for j in range(6)])
    F = E+sum(alpha[j, (n@u) % size][..., None, None]*np.outer(w, u)
              for j, (u, w) in enumerate(zip(axes, R)))
    cof = cofactor(F)
    N = sum(shift(cof[..., j], E[j])-shift(cof[..., j], -E[j]) for j in range(3))
    count = 0
    for normal, q, r, s in cases():
        x, y, z = axes[[r, s, q]]
        m = np.cross(z, y)
        assert abs(np.cross(x, y)@z) == 2
        other, = set(plane(m)) - {q, s}
        w = next(u for u in np.vstack([E, -E]) if u@z == 1 and u@y == 0)
        scalar = annihilator(N@R[other], m, lambda n: n)
        det = determinant(R, (q, s, other))
        residue = shift(scalar, 3*w)-scalar
        H = alpha[q, (p+3) % size]-alpha[q]
        B = operator(H[:, None]*alpha[s], z, y, 0, 1)
        B = annihilator(B, m, lambda n: [z@n, y@n])
        assert np.array_equal(residue, det*B[(n@z) % size, (n@y) % size])
        T = operator(alpha[r][None, :, None]*alpha[s][None, None, :], x, y, 1, 2)
        left = operator(H[:, None, None]*T, z, y, 0, 2)
        left = annihilator(left, m, lambda n: [z@n, 0, y@n])
        right = operator(alpha[r][None, :, None]*B[:, None, :], x, y, 1, 2)
        assert np.array_equal(left, right) and left.any()
        # The second form uses actual lattice translations for both parities.
        for delta in (0, 1):
            changed = shift(residue, delta*w)
            v0 = left[(n@z+delta) % size, (n@x) % size, (n@y) % size]
            def piece(j, sign):
                f = alpha[r, (n@x+sign*x[j]) % size]-alpha[r, (n@x) % size]
                step = sign*(E[j]-z[j]*w)
                return f*shift(changed, step)
            assert np.array_equal(det*v0, sum(c*(piece(j, 1)-piece(j, -1))
                                              for j, c in enumerate(np.cross(x, y))))
        count += 1
    print("Integer stencil (1449), (1450), all planes, both parity classes:", count)


@lru_cache(None)
def polynomial(i, j, sign):
    z, y = axes[[i, j]]
    m = np.cross(z, y)
    # Norm over the two primitive cubic roots, after clearing Laurent powers.
    X, Y = sp.symbols("X Y")
    def mono(a, b):
        return X**int(a)*Y**int(sign*b % 3)
    poly = sum(int(c)*(mono(z[t], y[t])-mono(-z[t], -y[t])) for t, c in enumerate(m))
    poly *= sp.prod(mono(z@n, y@n)-1 for n in D if any(np.cross(n, m)))
    norm = sp.resultant(sp.expand(poly*X**7), Y**2+Y+1, Y)
    assert norm and all(sp.rem(X**6-1, factor, X) == 0 or factor == X
                        for factor, _ in sp.factor_list(norm, X)[1])
    return norm


def symbols():
    count = 0
    for direction, q, r, s in cases():
        for n in (direction, -direction):
            x, y = axes[[r, s]]
            u = next(w for w in np.vstack([E, -E]) if w@x == 0 and w@y == 1)
            assert all(n@m % 3 != 0 for m in D if any(np.cross(m, n)))
            t = int(n@u)
            assert abs(t) == 1 and polynomial(q, s, t) != 0
            count += 1
    print("Norm polynomials at both signs of d, all nonzero roots are sixth roots:", count)


def amplitude(m):
    return eps*m**(-.25)


def size_w(m):
    return eps*m**(-1/3)


def packet_value(k, j, y):
    m, _, p = packet(k)
    if m//2 >= j:
        return np.zeros_like(y, dtype=float)
    den = 1 << (j-m//2)
    x = np.array([int(v0)*p % den / den for v0 in y.flat]).reshape(y.shape)
    return size_w(m)*(np.cos(2*np.pi*x)-1)*(1+2*fast(y, j, m).real)/3


def trial(j, n):
    y = n[:, :3]@axes.T
    W = sum((packet_value(k, j, y) for k in range(3, j.bit_length()+1)),
            start=np.zeros(y.shape))
    R = np.zeros((len(n), 3))
    T = np.zeros(len(n))
    for m in range(3, j+1):
        waves = fast(y[:, [0, 2, 3]], j, m)
        u, t = amplitude(m), amplitude(m+1) if m < j else 0.
        R += (u-t)*(waves.real-1)
        T += 1.5*(u**2-t**2)*(waves[:, 0].conj()*waves[:, 2]-waves[:, 0]*waves[:, 1]).real
    profiles = W/np.array([64, 1, 64, 64, 8, 8])
    profiles[:, [0, 2, 3]] += R
    F = E+np.einsum("nk,ki,kj->nij", profiles, pol, axes)
    return F, T


def fields(j, n):
    F, T = trial(j, n)
    frame = np.zeros((len(n), 4, 4))
    frame[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    frame[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return frame, T/3


def storage():
    bound = (2*(2+2*sqrt(12))*amplitude(3)
             + 2*(2+sqrt(2)/4+(2+2*sqrt(12))/64)*eps*.5/(1-2**(-1/3)))
    assert bound < .06
    print("Uniform bound on ||F-I||:", round(bound, 9))
    n = np.random.default_rng(1456).integers(-10000, 10000, size=(85, 4))
    for i in range(3, 23):
        for old, new in zip(fields(i, n), fields(i+1, n*2)):
            assert np.max(abs(old-new)) < 1.e-13
        for axis in (1, 3):
            def turn(j, l):
                k = Record(j).K(n*2.**(-i)+l*I[axis]*2.**(-i-2), axis, 0)
                return np.linalg.solve(I-k/2, I+k/2)
            assert np.max(abs(turn(i, 2)-turn(i+1, 1)@turn(i+1, 3))) < 1.e-13
    print("Stored fields and two half-rotations through grid 23.")


def measurements():
    n = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    z = n[:, :3]@e
    print("i, |W(3h)|/s_M, |H U_+|/(s_M t_i^2) at zero and maximum masked sum.")
    for k in range(6, 11):
        m, p, _ = packet(k)
        for j in [3*m//4, m]:
            H = packet_value(k, j, z+3)-packet_value(k, j, z)
            W = sum(packet_value(l, j, z+3) for l in range(3, k+1))
            assert -W[0] >= 2*size_w(m)/p**2
            alpha = -.75j*np.exp(1j*Q*((-1)**j)*((n[:, :3]@d) % 3))
            beta = .75j*np.exp(1j*Q*((-1)**j)*((n[:, :3]@dm) % 3))
            ratio = np.max(abs(H*(alpha+beta)))/size_w(m)
            assert ratio < 1.e-13 and abs(H[0]*alpha[0]) >= 1.5*size_w(m)/p**2
            print(f"{j:4} {-W[0]/size_w(m):10.6f} {abs(H[0]*alpha[0])/size_w(m):10.6f} <1e-13")
        assert abs(packet_value(k, m+1, np.array([1]))[0]) > 1.e-10*size_w(m)
    print("Outside (1458) at M+1 the same mask at argument 1 is nonzero.")
    print("27 classes at origin: N/t^2 RMS, maximum error relative to two leading modes.")
    sites = np.concatenate([n+x for x in np.vstack([I[:3], -I[:3]]).astype(int)])
    sine = lambda v0: np.sin(Q*((n[:, :3]@v0) % 3))[:, None]
    target = 3*np.sin(Q)*(dm*sine(dm)-d*sine(d))
    assert abs(np.linalg.norm(target)/sqrt(len(n))-4.5) < 1.e-13
    for j in (12, 19, 31, 32, 41, 53, 64, 99, 127, 191, 255, 300, 511, 512, 700, 999):
        F, _ = trial(j, sites)
        cof = cofactor(F-E).reshape(6, 27, 3, 3)
        N = np.einsum("insi->ns", cof[:3]-cof[3:])/2/amplitude(j)**2
        rms, err = np.linalg.norm(N)/sqrt(len(n)), np.max(abs(N-target))
        print(f"{j:4}  {rms:11.7f}  {err:11.7f}")
        assert err < 14*j**(-1/12)


if __name__ == "__main__":
    check_spaces()
    integer_shifts()
    symbols()
    storage()
    measurements()
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=fields, record=Record, commutator=bracket, phase=w0-2*I[0])
