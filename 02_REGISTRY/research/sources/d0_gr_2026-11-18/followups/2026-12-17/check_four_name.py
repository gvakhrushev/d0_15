"""Last-slot repeat tests, prefix ranks and the two open columns of one name.

The finite fixture runs the full reversible dilations on a purification
of the memory state. It tests the output port, not the price of its clock.
"""
from itertools import combinations, permutations, product
import numpy as np


def need(ok, why):
    if not ok:
        raise ValueError(why)


def close(x, y, why):
    need(np.allclose(x, y, atol=3e-13, rtol=3e-12), why)


p = (np.sqrt(5)-1)/2
G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
axes = np.eye(4)
eta = np.diag([1., -1., -1., -1.])
rng = np.random.default_rng(42719)


def constraints():
    # The final slot repeats slot j. Each of the two free slots runs over
    # four axes. Use only one golden superposition per pair of axes.
    tests = list(axes)+[G[0, 0]*u+G[1, 0]*v for u, v in combinations(axes, 2)]
    rows = []
    for j, z, u, v in product(range(3), tests, axes, axes):
        x = [u, v, z]
        x.insert(j, z)
        rows.append(np.einsum("a,b,c,d->abcd", *x))
    full = np.array(rows).reshape(480, 256)
    _, s, vt = np.linalg.svd(full, full_matrices=False)
    need(s[-1] < 1e-12 and s[-2] > .1, "one free coefficient")
    axes_only = full.reshape(3, 10, 16, 256)[:, :4].reshape(-1, 256)
    small = [256-int(np.linalg.matrix_rank(t)) for t in (full[:320], axes_only)]
    need(small == [16, 108], "indispensable duplicates and superpositions")
    f = (vt[-1]/vt[-1, 27]).reshape((4,)*4)  # normalize on (0,1,2,3)
    close(full@f.ravel(), 0, "all repeat tests")
    for idx in product(range(4), repeat=4):
        close(f[idx], np.linalg.det(axes[list(idx)]), "orientation")
    ranks = [int(np.linalg.matrix_rank(f.reshape(4**j, -1), tol=1e-11))
             for j in range(5)]
    need(ranks == [1, 4, 6, 4, 1], "continuation ranks")
    print("480 x 256 rank 255, nullities with missing slot and axes only",
          small, "prefix ranks", ranks)
    return f


def opened(F, e, j):
    values = []
    for z in axes:
        x = list(e.T)
        x[j] = z
        values.append(np.einsum("iabcd,a,b,c,d->i", F, *x))
    return np.array(values).T


def edge(e, direction, s, family):
    # Same frame, varying Lorentz turns and ruler ratios on all edges.
    def at(x, j):
        y = x+s*axes[j]
        t = (x+y)/2
        a = family[j]+.4*np.outer(t, np.roll(t+1, j))
        h = s*eta@(a-a.T)/2
        u = np.linalg.solve(axes-h, axes+h)
        close(u.T@eta@u, eta, "Lorentz edge")
        g = np.eye(5)
        g[:4, :4] = u*np.exp(direction@(y-x))
        g[:4, 4] = s*(e[:, j]+g[:4, :4]@e[:, j])/2
        return g
    return at


def extend(a):
    # Unused coordinates of every block are real failure ports.
    m = np.zeros((5, 5))
    m[:a.shape[0], :a.shape[1]] = a
    return m


def dilate(a):
    u, s, vt = np.linalg.svd(a)
    need(max(s) < 1, "strict contraction")
    c = np.sqrt(1-s*s)
    z = np.block([[a, (u*c)@u.T], [(vt.T*c)@vt, -a.T]])
    close(z.T@z, np.eye(10), "whole gate")
    return z


K = 2.0  # one attenuation for every edge in either order
L = 2.0  # input lift
SCALE = 1.5  # per presented old letter


def detector(km, kn, lift, route, psi):
    # Register order: outer arm, inner arm, work (success and seven
    # failure blocks), purification partner. Every failure travels on.
    root = np.zeros((2, 2, 40, len(psi)))
    root[0, 0, :len(psi)] = psi
    a = np.einsum("ij,jklm->iklm", G, root)
    a[1] = np.einsum("ij,jlm->ilm", G, a[1])
    for side, path in enumerate(([np.linalg.inv(g) for g in route[::-1]], route)):
        blocks = [extend(kn.T)/SCALE**3, lift/L, *(g/K for g in path[::-1]), extend(km)/SCALE**3]
        for j, block in enumerate(blocks, 1):
            wires = [*range(5), *range(5*j, 5*j+5)]
            a[1, side, wires] = dilate(block)@a[1, side, wires]
    a[1] = np.einsum("ij,jlm->ilm", G.T, a[1])
    need(np.linalg.norm(a[1, :, 5:]) > .5, "nonempty failure branches")
    a[0] = a[0, ::-1]  # reference targets the difference arm
    out = np.einsum("ij,jklm->iklm", G.T, a)
    close(np.sum(out**2), 1, "complete distribution")
    return np.sum(out[0]**2)


def test():
    w = np.array([.2, -.35, .24])/3
    need(0 < 24*(w@w) <= 1, "full name contraction")
    F = w[:, None, None, None, None]*constraints()
    form = F.reshape(3, -1)
    close(form@form.T, 24*np.outer(w, w), "full accepted block on all inputs")
    need(np.linalg.norm(form, 2) <= 1, "reader must extend on the whole tensor space")
    e = axes+.18*rng.normal(size=(4, 4))
    need(max(np.linalg.norm(e, axis=0)) < SCALE, "old column preparations")
    b, E = np.linalg.inv(e), np.linalg.det(e)
    need(E > 0 and abs(E-1) > .05, "nonunit frame")
    k = [opened(F, e, i) for i in range(4)]
    psi = rng.normal(size=(3, 3))
    psi /= np.linalg.norm(psi)
    sigma = psi@psi.T
    need(np.linalg.eigvalsh(sigma)[0] > 0, "positive memory")
    weight = w@sigma@w
    gain = 2*p**3*p*np.sqrt(p)/(K**4*L*SCALE**6)
    missing_name = np.outer(np.cross(w, axes[0, :3]), axes[0, :3])
    missing_name /= np.linalg.norm(missing_name)
    deviations = []
    for _ in range(2):
        family = .3*rng.normal(size=(4, 4, 4))
        direction = .2*rng.normal(size=4)
        y = .3*rng.normal(size=4)
        lift = extend(np.vstack((eta, y)))
        for s in (-.13, .13):
            g = edge(e, direction, s, family)
            for mu, nu in permutations(range(4), 2):
                x = np.zeros(4)
                route = [g(x, mu), g(s*axes[mu], nu),
                         np.linalg.inv(g(s*axes[nu], mu)), np.linalg.inv(g(x, nu))]
                P = np.linalg.multi_dot(route)
                delta = (P-np.linalg.inv(P))[:4]
                linear = delta[:, :4]@eta
                A = linear+np.outer(delta[:, 4], y)
                W = E*b[mu]@A@b[nu]
                M = k[mu]@A@k[nu].T
                signal = weight*E*W
                close(np.trace(sigma@M), signal, "two openings of one name")
                q = detector(k[mu], k[nu], lift, route, psi)
                close(q, p**2+p**4+gain*signal, "paid port with failures")
                if not deviations:
                    blind = detector(k[mu], k[nu], lift, route, missing_name)
                    close(blind, p**2+p**4, "memory orthogonal to the name")
                missing = weight*E**2*b[mu]@linear@b[nu]
                other = np.trace(sigma@M@np.diag([1, -1, 1]))
                deviations.append([q-(p**2+p**4), gain*(missing-signal),
                                   gain*(other-signal), gain*(weight*W-signal)])
    errors = np.max(np.abs(deviations), axis=0)
    need(min(errors) > 1e-9, "signal, lost shift, mismatched name, missing E")
    print("48 paths, gain", gain, "signal and controls", errors)


if __name__ == "__main__":
    test()
