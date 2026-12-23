"""Differentiate one signed registration, its 75th (unconstrained) angle,
and all old node/angle inputs on a non-harmonic gauge of a curved solution.
There is no exchange of the two pre-existing names anywhere in this test.
"""
from itertools import product
from functools import lru_cache
import numpy as np
from check_q8_exchange import LETTERS, matrix, comp, need
from check_car_source import links
from check_q8_source import ends, SLOPE, ALPHA
from check_boost_source import (
    p, z, c0, old, eta, eye, tiny, rows, derivative, calibrated, pull,
)
from check_open_solution import field, P
from check_vacuum_source import pullback, fixture


WEIGHT = 3432*p**62*c0**46  # fixed transfer word, all returns through H=6
BETA = SLOPE/ALPHA
M = np.array([[1., 0., 0.], [.25, 1., 0.], [-.2, 0., 1.]])
DIR = np.array([0., 101/80, -21/20, 0.])
COORD = eye.copy()
COORD[1:, 1:] = np.linalg.inv(M)
C = np.ones((4, 4))-eye
P0 = np.linalg.inv(P)


def physical_sample(x, off=False, plain=False):
    # Common chart of both switchings, T=t+f(v X). The existing solution
    # uses X'=P X, so change both one-forms by P^{-1} J.
    v = np.array([0., 1., -1., 0.]) if plain else DIR
    u = np.einsum("ni,i->n", x, v)
    t = 1.21+x[:, 0]-(.31*u+.23*u**2/2+.7*u**3/6)
    J = np.broadcast_to(eye if plain else COORD, (len(x), 4, 4)).astype(x.dtype)
    J[:, 0] -= (.31+.23*u+.7*u**2/2)[:, None]*v
    mat = P0 @ J
    s = field(t)
    e = s[:, :16].reshape(-1, 4, 4) @ mat
    s[:, :16] = e.reshape(-1, 16)
    w = s[:, 16:64].reshape(-1, 2, 4, 6)
    s[:, 16:64] = np.einsum("naib,nij->najb", w, mat).reshape(-1, 48)
    if off:
        f, grad = fixture()
        s[:, 16:] += .7*(f[16:]+np.einsum("ij,jk->ik", x, grad[:, 16:]))
    b = np.linalg.inv(e)
    H = np.linalg.det(e)[:, None, None]*(b @ eta @ b.swapaxes(-1, -2))
    need(np.max(abs(np.sum(H*C, axis=(1, 2)))) < 2.e-14, "common gauge")
    return s


def continuum(off):
    # Independent differentiation of the 74-dimensional continuum action.
    def value(x, dx):
        return old.continuum(pullback(x), np.pad(dx, ((0, 0), (0, 88))))
    q = physical_sample(np.zeros((1, 4)), off)[0]
    dx = physical_sample(1j*tiny*eye, off).imag/tiny
    ans = np.array([value(q+1j*tiny*v, dx).imag/tiny for v in np.eye(74)])
    for i in range(4):
        x = q+1j*tiny*dx[i]
        base = value(x, dx)
        for j in range(66):
            d = dx.copy()
            d[i, j] += 1
            ans[j] -= (value(x, d)-base).imag/tiny
    if off:
        need(np.min(abs(ans)) > 1.e-9, "all off-shell rows tested")
    else:
        need(np.max(abs(ans)) < 1.e-12, "actual solution in the new chart")
    return ans


def new_names():
    U = matrix("XXX")
    # Compare a single transfer on the old column j to the two possible
    # signed outputs i. The unsigned old-identity test rejects i == j.
    factors = np.zeros((2, 8, 8, 4, 4))
    for r, t in product(range(8), repeat=2):
        w = comp(U[LETTERS[r]], U[LETTERS[t]])
        for j in range(4):
            y = comp(w, U[j, 1])
            for i in range(4):
                if i == j:
                    continue
                for k, s in enumerate((1, -1)):
                    factors[k, r, t, i, j] = np.mean(np.array(y) == U[i, s])
    need(np.array_equal(factors.sum(axis=(0, 1, 2)), 16*C), "unsigned leading moment")
    plus, minus = factors
    # With theta at zero the old tag reads v_perp, then rotates toward v.
    return minus-plus, p*plus+p*p*minus


ODD, FREE = new_names()


@lru_cache(None)
def grid(r):
    if r == 0:
        return np.zeros((1, 4), dtype=int)
    unit = np.array([s*eye[i] for i, s in LETTERS], dtype=int)
    pts = {(0, 0, 0, 0), *map(tuple, unit)}
    for _ in range(r):
        pts.update(map(tuple, (np.array(list(pts))[:, None, :]+2*unit).reshape(-1, 4)))
    return np.array(sorted((v for v in pts if sum(map(abs, v)) <= 2*r),
                           key=lambda v: (sum(map(abs, v)), v)))


@lru_cache(None)
def layout(r):
    pts = grid(r+2)
    lookup = {tuple(x): k for k, x in enumerate(pts)}
    start = grid(r)
    src = grid(r+1)
    need(np.array_equal(src, pts[:len(src)]), "indices")
    nb = np.array([[lookup[tuple(x+2*s*eye[i])] for i, s in LETTERS] for x in src])
    targets = nb[nb[:len(start)]]
    r0, r1 = (np.tile(a0, len(src)) for a0 in zip(*LETTERS))
    spec = np.repeat(src, 8, axis=0), pts[nb.ravel()], r0, r1
    ids = np.arange(1, 1+nb.size).reshape(nb.shape)
    first = np.broadcast_to(ids[:len(start), :, None], targets.shape)
    second = ids[nb[:len(start)]]
    base = np.broadcast_to(np.arange(len(start))[:, None, None], targets.shape)
    return pts, spec, (base.ravel(), targets.ravel(), first.ravel(), second.ravel())


def packets(h, sample, radius, gradients):
    pts, spec, (x, y, p0, p1) = layout(radius)
    n = len(grid(radius))
    state = sample(h*pts/2)
    W, U = np.zeros((2, n)), np.zeros((2, n))
    ans = np.zeros(74)
    for label in (0, 1):
        col, out = ends(state, label)
        b, db, lookup = links(h, sample, label, spec)
        packet = out[x] @ ((b[p0] @ b[p1])[:, :4, :] @ col[y])
        for buf, table in ((W, ODD), (U, FREE)):
            buf[label] = np.einsum("nrtij,rtij->n", packet.reshape(n, 8, 8, 4, 4), table)
        if not gradients:
            continue
        dcol, dout = (a.imag/tiny for a in ends(state[0]+1j*tiny*np.eye(74)[rows], label))
        hits = np.flatnonzero((x == 0) | (y == 0) | (lookup[p0] >= 0) | (lookup[p1] >= 0))
        base, dest, fst, snd = (a0[hits] for a0 in (x, y, p0, p1))
        def active(val, dv, idx):
            return val[:, None] + (1j*tiny)*(idx >= 0)[:, None, None, None]*dv[idx]
        left = active(out[base], dout[None], np.where(base == 0, 0, -1))
        right = active(col[dest], dcol[None], np.where(dest == 0, 0, -1))
        path = active(b[fst], db, lookup[fst]) @ active(b[snd], db, lookup[snd])
        dpacket = (left @ (path[..., :4, :] @ right)).imag/tiny
        coeff = ODD.reshape(64, 4, 4)[hits % 64]
        deriv = np.einsum("nkij,nij->nk", dpacket, coeff)
        slope = ratio(SLOPE*WEIGHT*W[label, base])
        d = slope[:, None]*deriv/(16*h*h)
        pivot = pts[base]
        mid = np.where((pivot % 2).any(axis=1), np.argmax(pivot % 2, axis=1), -1)
        need(not d[mid >= 0, 6:].any(), "angles only at their own midpoint")
        ans[rows] += d[mid < 0].sum(axis=0)
        for k in range(4):
            start = 16+24*label+6*k
            ans[start:start+6] += d[mid == k, :6].sum(axis=0)
    # q' normalized by 16*weight. Keep S'(q) at the actual probability.
    J = (ratio(SLOPE*WEIGHT*W)*U).sum(axis=0)/16
    return ans, J, W, U


def ratio(x):
    a0 = 2*old.a0-1
    return (1+2*x/a0)/(1-z*z*x*(a0+x)/old.D0)


def lift(h, off):
    sample = lambda x: physical_sample(x, off)
    _, j, _, _ = packets(h, sample, 4, False)
    pts = grid(4)
    e = sample(pts*h/2)[:, :16].reshape(-1, 4, 4)
    g = e.swapaxes(-1, -2) @ eta @ e
    H = -j[:, None, None]*C/np.sum(C*C)
    # Inverse differential of e -> det(e) g^{-1}, in dimension 4.
    shift = -.5*(e @ (H @ g-.5*np.trace(g @ H, axis1=1, axis2=2)[:, None, None]*eye))
    shift /= np.linalg.det(e)[:, None, None]
    lookup = {tuple(v): i for i, v in enumerate(pts)}
    def patched(x):
        u = sample(x)
        # On the translated lattices some midpoints have two odd coordinates.
        # They supply only the 48 connection entries, unchanged by this lift.
        coords = np.rint(2*x/h).astype(int)
        use = (coords % 2).sum(axis=1) <= 1
        idx = np.array([lookup[tuple(v)] for v in coords[use]])
        u[use, :16] += shift[idx].reshape(-1, 16)
        return u
    ans, after, W, U = packets(h, patched, 2, True)
    q = sample(np.zeros((1, 4)))[0]
    jac = derivative(calibrated(h*q[16:64].reshape(8, 6), True), True)
    # Verify the freely varied angle by an independent complex step in
    # the full centered product of the two logarithms.
    t = 1j*tiny
    offset = WEIGHT*(SLOPE*np.cos(t)*W[:, 0]+BETA*np.sin(t)*U[:, 0])
    r = -np.log1p(z*z*offset*(1-2*old.a0-offset)/old.D0)
    actual = r.imag.sum()/tiny/(z*z*(2*old.a0-1)/old.D0)/(16*SLOPE*WEIGHT*h*h)
    free = after[0]/(ALPHA*h*h)
    need(abs(free-actual) < 5.e-8, "the 75th physical derivative")
    return ans, jac, np.array([abs(j[0]/(ALPHA*h*h)), abs(free), np.linalg.norm(shift[0])])


def main():
    print("H=6", "weight", WEIGHT, "price gain before /h^2 and common multiplicity",
          16*SLOPE*WEIGHT*z*z*(2*old.a0-1)/old.D0, flush=True)
    control = []
    for count in (128, 256, 512):
        h = 1/count
        _, raw, _, _ = packets(h, lambda x: physical_sample(x, False, True), 0, False)
        control.append(abs(raw[0])/(ALPHA*h*h))
    print("solution without spatial shear, uncorrected angle", *control, flush=True)
    need(min(np.array(control[:-1])/np.array(control[1:])) > 3.9,
         "symmetric chart happened to remove the 75th residual by itself")
    exact = 527/(144000*ALPHA*1.21)
    for off in (False, True):
        ref = continuum(off)
        cases = []
        for count in (128, 256, 512):
            h = 1/count
            ans, jac, extra = lift(h, off)
            target = ref.copy()
            target[16:64] /= h
            error = abs(ans-pull(target, jac))
            metrics = np.r_[error[rows].sum(), error[16:64].sum(), extra]
            print("off" if off else "solution", count, *(f"{v:.10g}" for v in metrics), flush=True)
            cases.append(metrics)
        if not off:
            distance = np.abs(np.array(cases)[:, 2]-exact)
            need(np.min(distance[:-1]/distance[1:]) > 3.8 and distance[-1] < .005*exact,
                 "raw extra equation approaches its nonzero symbolic value")
        rates = np.array(cases[:-1])/np.array(cases[1:])
        need(np.all(rates > (3., 1.65, .82, 3., 3.)) and
             np.all(rates < (5.2, 2.4, 1.2, 5.2, 5.2)), "rates of all rows")
        need(cases[-1][2] > .001 and cases[-1][3] < .01*cases[-1][2],
             "raw angle not solved by merely sampling a solution")


if __name__ == "__main__":
    main()
