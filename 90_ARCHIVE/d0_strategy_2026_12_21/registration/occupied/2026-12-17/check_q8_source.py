"""Full scene prices, both losses on an immediate return, shared probes.

Differentiate the successful block of the *whole* sum over the K graph
and then the two log terms. The partition into active and idle vertices is
exact. Positive and negative moves have their own actual matrices. The
outgoing and incoming signed names are interchanged only in the old memory.
"""
from itertools import product
import numpy as np
from check_q8_exchange import (
    AXES, LETTERS, matrix, comp, exchange, I, scaled_weights, need,
)
from check_car_source import links
from check_boost_source import (
    a, c0, z, eta, old, p, tiny, rows, cheap_word, derivative, calibrated,
    fixture, reference, pull,
)
from check_open_solution import field, independent_euler, P


HORIZON = 10
ALPHA = a*p
SLOPE = 2*p**3*(2*ALPHA**6)/old.L


def basis():
    U = matrix("XXX")
    center = comp(U[0, 1], U[0, 1])
    # Choose the first representative modulo the central involution;
    # no signed exchange table or order basis is set in advance.
    groups = [I]
    steps, queries = [], []
    for _ in range(4):
        new = []
        move = []
        for i in AXES:
            route = []
            for g in groups:
                y = comp(U[i, 1], g)
                negative = comp(U[i, -1], g)
                need(negative == comp(center, y), "opposite step")
                if y not in new and negative not in new:
                    new.append(y)
                route.append((new.index(y), 1) if y in new else (new.index(negative), -1))
            need(len({k for k, _ in route}) == len(route), "permutation on old names")
            move.append(tuple(np.array(k) for k in zip(*route)))
        table = np.zeros((len(new), 4, 4))
        for k, g in enumerate(new):
            for i, j in product(AXES, repeat=2):
                r = exchange(U, g, i, j)
                need(r == -exchange(U, comp(center, g), i, j), "exact difference")
                table[k, i, j] = r/16
        steps.append(move)
        queries.append(table)
        groups = new
    need(not queries[0].any() and not queries[2].any(), "odd lengths absent")
    return steps, queries


STEPS, TEST = basis()


def lattice():
    # Half-grid coordinates. One even lattice for the node, four translated
    # ones for the four incident midpoint types. Radius 8 catches all bases
    # that can contribute to a probe. Radius 16 gives every *unperturbed*
    # value needed for the nonlinear derivative at those bases.
    pts = {(0, 0, 0, 0)}
    pts.update(tuple(s*(k == i) for k in AXES) for i, s in LETTERS)
    for _ in range(8):
        pts |= {tuple(q+2*s*(k == i) for k, q in enumerate(x)) for x in pts for i, s in LETTERS}
    pts = np.array(sorted(pts, key=lambda v: (sum(map(abs, v)), v)))
    radii = abs(pts).sum(axis=1)
    sizes = [int((radii <= 2*k).sum()) for k in range(9)]
    pts = pts[:sizes[-1]]
    index = {tuple(x): k for k, x in enumerate(pts)}
    src = pts[:sizes[-2]]
    nb = np.array([[index[tuple(x+2*s*np.eye(4, dtype=int)[i])] for i, s in LETTERS]
                   for x in src])
    axes, sign = (np.tile(a0, len(src)) for a0 in zip(*LETTERS))
    spec = np.repeat(src, 8, axis=0), pts[nb.ravel()], axes, sign
    edge = np.arange(1, nb.size+1).reshape(nb.shape)
    opposite = edge[nb[:sizes[6]], np.arange(8)[None, :] ^ 1]
    marked = np.where((pts[:sizes[4]] % 2).any(axis=1),
                      np.argmax(pts[:sizes[4]] % 2, axis=1), -1)
    print("signed links", len(axes), "starts", sizes[4], "horizon", HORIZON,
          "slope", SLOPE, "test dimensions", [len(t) for t in TEST], flush=True)
    return pts, sizes, nb, spec, edge, opposite, marked


def turn(block, db, ids, edge, opposite, sizes):
    # A return is a scalar times the identity, *not* an omitted operation.
    u = edge[:len(opposite)]
    scale = block[:, 4, 4]
    v = np.mean(scale[u]*scale[opposite], axis=1)
    t = sizes[1]
    d = np.zeros((t, len(rows)))
    for a0, b0 in ((u, opposite), (opposite, u)):
        x, y = np.nonzero(ids[a0] >= 0)
        need((x < t).all(), "turn support")
        np.add.at(d, x, db[ids[a0[x, y]], :, 4, 4]*scale[b0[x, y], None]/8)
    ident = np.eye(5)
    check = block[u[:t]] @ block[opposite[:t]]
    need(np.max(abs(check-(scale[u[:t]]*scale[opposite[:t]])[..., None, None]*ident))
         < 2.e-14, "physical inverse, scalar losses retained")
    need(abs(v-1).max() > 0 and abs(d).max() > 0, "nontrivial losses and derivatives")
    return v, d


def ends(state, label):
    e = state[..., :16].reshape(state.shape[:-1]+(4, 4))
    b = np.linalg.inv(e)
    origin = state[..., 66+4*label:70+4*label]
    column = np.concatenate((eta @ b.swapaxes(-1, -2),
                             (b @ origin[..., None]).swapaxes(-1, -2)), axis=-2)
    out = np.linalg.det(e)[..., None, None]*b
    need(np.max(np.linalg.norm(column, axis=-2))*np.max(np.linalg.norm(out, axis=-1))
         < old.L, "query reserve")
    return column, out


def transport(powers, data):
    sizes, nb, edge, block, db, ids, back, dback, col, dcol = data
    n = len(powers)-1
    v = col[:sizes[4+n], None]
    d = dcol[None, None]
    for t, power in enumerate(reversed(powers)):
        if power:
            ds = power*back[:len(dback), None]**(power-1)*dback
            if len(d) < len(ds):
                d = np.pad(d, ((0, len(ds)-len(d)), (0, 0), (0, 0), (0, 0), (0, 0)))
            d = d*(back[:len(d)]**power)[:, None, None, None, None]
            d[:len(ds)] += ds[:, None, :, None, None]*v[:len(ds), :, None]
            v = v*(back[:len(v)]**power)[:, None, None, None]
        if t == n:
            break
        num = sizes[3+n-t]
        support = sizes[sizes.index(len(d))+1]
        out = np.zeros((num, len(TEST[t]), 5, 4))
        change = np.zeros((support, len(TEST[t]), len(rows), 5, 4))
        for m, (i, s) in enumerate(LETTERS):
            target, eps = STEPS[t][i]
            coeff = s*eps[:, None, None]
            dest, e = nb[:num, m], edge[:num, m]
            out[:, target] += coeff*(block[e, None] @ v[dest])
            ix = np.flatnonzero(dest[:support] < len(d))
            change[ix[:, None], target] += coeff[:, None]*(block[e[ix], None, None] @ d[dest[ix]])
            hit = np.flatnonzero(ids[e] >= 0)
            need((hit < support).all(), "link derivatives")
            change[hit[:, None], target] += coeff[:, None]*(
                db[ids[e[hit]], None] @ v[dest[hit], :, None])
        v, d = out, change
    return v, d


def evaluate(h, sample, info, weights):
    pts, sizes, nb, spec, edge, opposite, marked = info
    ans = np.zeros(74)
    gain = 4*sum(x for (n, _), x in weights.items() if n == 2)
    for label in (0, 1):
        block, db, ids = links(h, sample, label, spec)
        back, dback = turn(block, db, ids, edge, opposite, sizes)
        state = sample(h*pts/2)
        col, out = ends(state, label)
        dcol, dout = (x.imag/tiny for x in ends(state[0]+1j*tiny*np.eye(74)[rows], label))
        out = out[:sizes[4]]
        v, d = np.zeros(len(out)), np.zeros((len(out), len(rows)))
        data = sizes, nb, edge, block, db, ids, back, dback, col, dcol
        for (n, powers), w in weights.items():
            if n not in (2, 4):
                continue
            f, df = transport(powers, data)
            C = TEST[n-1]*w/gain
            v += np.einsum("xik,xgkj,gij->x", out, f[..., :4, :], C, optimize=True)
            d[:len(df)] += np.einsum("xik,xgrkj,gij->xr", out[:len(df)],
                                     df[..., :4, :], C, optimize=True)
            d[0] += np.einsum("rik,gkj,gij->r", dout, f[0, :, :4], C)
        offset = SLOPE*gain*v
        g = 2*old.a0-1
        ratio = (1+2*offset/g)/(1-z*z*offset*(g+offset)/old.D0)
        need(np.max(abs(offset)) < .01, "interior")
        dx = ratio[:, None]*d/(4*h*h)
        ans[rows] += dx[marked == -1].sum(axis=0)
        for k in AXES:
            t = 16+24*label+6*k
            ans[t:t+6] += dx[marked == k, :6].sum(axis=0)
        need(not d[marked >= 0, 6:].any(), "only six angles at one midpoint")
    return ans

def wrong_order(weights):
    # Flat e=I, y=0. An angular control of the third link, in the plane
    # of the first two spatial axes. All starts are translated equally.
    # Compute the ungauged, uniform derivative via the full permutations.
    U = matrix("III")
    w1 = sum(x for (n, _), x in weights.items() if n == 1)
    angle = np.zeros(6, complex)
    angle[3] = 1j*tiny
    rot, loss = cheap_word(angle)
    need(loss.imag == 0, "first derivative of both turn losses at zero")
    d = np.zeros((4, 4))
    d[1, 2], d[2, 1] = -1, 1
    dx = rot.imag/tiny
    need(np.max(abs(dx-d*dx[2, 1])) < 1.e-14, "physical rotation axis")
    drift = np.zeros(5)
    for (n, _), w in weights.items():
        if n == 0:
            continue
        for word in product(LETTERS, repeat=n):
            g, count = I, 0
            for l in word:
                g = comp(g, U[l])
                count += (l[0] == 3)*l[1]
            if count:
                for i, j in ((1, 2), (2, 1)):
                    drift[n] += w/w1*exchange(U, g, i, j)/16*count*dx[i, j]*eta[j, j]
    need(abs(drift[1]-4*dx[2, 1]) < 1.e-13 and abs(drift[2:]).max() < 1.e-14,
         "the flat spurious torque cannot be cancelled")
    print("III flat angular derivative divided by w1", drift, flush=True)


def main():
    weights = scaled_weights(HORIZON, p, c0)
    wrong_order(weights)
    info = lattice()
    state, gradient = fixture()
    expected = reference(state, gradient, tiny)
    t = 1.21
    need(independent_euler(t) < 1.e-12, "independent solution")
    for tag, sample, target in (
            ("off-shell", lambda x: state+np.einsum("ni,ij->nj", x, gradient), expected),
            ("solution", lambda x: field(t+np.einsum("ni,i->n", x, P[0])), np.zeros(74))):
        results = []
        for count in (128, 256, 512):
            h = 1/count
            ans = evaluate(h, sample, info, weights)
            ref = target.copy()
            ref[16:64] /= h
            omega = sample(np.zeros((1, 4)))[0, 16:64].reshape(8, 6)
            jac = derivative(calibrated(h*omega, True), True)
            error = abs(ans-pull(ref, jac))
            metrics = (error[rows].sum(), error[16:64].sum())
            results.append(metrics)
            print(tag, count, *("%.10g" % v for v in metrics), flush=True)
        ratio = np.array(results[:-1])/np.array(results[1:])
        need(np.all(ratio > (3.5, 1.8)) and np.all(ratio < (4.5, 2.3)),
             "all physical variations in the source units")


if __name__ == "__main__":
    main()
