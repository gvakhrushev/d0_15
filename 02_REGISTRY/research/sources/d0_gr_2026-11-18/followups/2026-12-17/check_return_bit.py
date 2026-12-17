"""Return bit, full leakage, free pointer equations, and both oriented affine cells.

Uses the same independent gate circuit and continuum reference as its two
consumers. No continuum limit, large reversible compiler or access axiom
is inferred by the program.
"""
import numpy as np
from check_single_stencil import circuit, data, m, M, h
from check_affine_source import (fixture, continuum, decode, ordered, odds, p,
                                 z, eta, eye, need)

r = 4
A, B, C = 2.**-15, 2.**-4, 2.**-6
eps = 2.e-20


def dot(x, y):
    return np.sum(x*y)


def price(x):
    return -np.log1p(-z*x)


def mul(a, b):
    return np.einsum("ij,jk->ik", a, b)


def returns():
    # ZC12c in the pair coordinates, with spectator Spin.
    d = 4
    I = np.eye(2*d*r)
    W, V, x, y, v, w, *_ = np.split(I, 2*d, axis=1)
    H, X = W@W.T, x@x.T + y@y.T
    G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    U = np.zeros_like(I)
    for k in range(d):
        i, j = (k+1) % d, k
        U[2*r*i:2*r*(i+1), 2*r*j:2*r*(j+1)] = np.kron(
            G@G if k == 0 else np.eye(2), np.eye(r))
    cols = [W]
    for _ in range(1, 2*d):
        cols.append(mul(U, cols[-1]))
    frame = np.hstack(cols)
    need(abs(np.linalg.eigvalsh(mul(frame.T, frame))[0] - (1-p**3)) < 1.e-12, "span")
    need(np.linalg.norm(mul(W.T, mul(U, W))) == 0, "last edge")

    def defects(P, R, probes, table):
        groups = [[], []]
        for b, E in enumerate([I-H, H]):
            for a, D in enumerate([I-P, P]):
                groups[table[2*b+a]].append(mul(R, mul(D, mul(E, probes))))
        return np.linalg.norm(mul(np.hstack(groups[0]).T, np.hstack(groups[1])))

    def trial(q, mode, probes=frame, table=(0, 1, 0, 0)):
        L = np.sqrt(1-q)*W - np.sqrt(q)*V
        R = L@L.T + x@x.T + v@v.T
        P = H+X
        if mode == "copy":
            P += V@V.T
        if mode == "coupled":
            u = np.cos(q)*y + np.sin(q)*v
            P = H + x@x.T + u@u.T
        stop = x@x.T + w@w.T
        seq = [H, H + y@y.T, P, R, stop, 0*I, mul(U.T, mul(H, U))]
        if mode == "wait":
            seq.insert(4, R)
        res, values = [], []
        for left, right in zip(seq, seq[1:]):
            res.append(defects(left, right, probes, table))
            F = mul(left, mul(I-right, left))
            values.extend(np.linalg.eigvalsh(F))
        vals = np.array(values)
        interior = vals[(vals > 1.e-10) & (vals < 1-1.e-10)]
        return max(res), np.sum(price(vals)), interior

    costs = []
    for q in [.13, .31, .71]:
        err, total, f = trial(q, "live")
        need(err < 1.e-12 and len(f) == r and np.max(abs(f-q)) < 1.e-12, "one bit")
        costs.append((total-r*price(q))/price(1.))
        for mode in ("wait", "copy", "coupled"):
            need(trial(q, mode)[0] > .01, mode)
        need(trial(q, "copy", W)[0] < 1.e-12, "lost span")
        need(trial(q, "live", table=(1, 1, 0, 0))[0] > .01, "too much memory")
        need(trial(q, "copy", table=(0, 1, 0, 1))[0] < 1.e-12, "forget root")
    need(np.ptp(costs) < 1.e-11 and abs(costs[0]-round(costs[0])) < 1.e-11,
         "integer price")
    need(abs(trial(.13, "copy")[1]-trial(.71, "copy")[1]) < 1.e-15, "flat")
    print("ZC12c: width", len(W), "K", round(costs[0]), "nonintegral modes", len(f))


def pointers():
    inputs, w = data(fixture()[0])
    v, backward, raw = circuit(inputs)
    field, adj = backward(np.ones(m))
    need(np.max(abs(v-1-w)) < 1.e-12, "work")
    # Anchor, raw inputs (not constraints), all arithmetic nodes.
    mask = np.ones_like(adj, dtype=bool)
    mask[1:1+len(field)] = False
    need(np.max(abs(adj[~mask])) == 0, "raw slots")
    n = np.count_nonzero(mask)+1
    need(dot(raw, raw) < M*.9, "free column")
    s = np.ones(n)/n
    lam = -A*s[0]*adj[mask]/C
    shift = A*np.sum(v)/(M*B)
    g = (1-shift)*s
    g[0] += shift
    tp, tm = (s[1:]+lam)/2, (s[1:]-lam)/2
    need(min(tp.min(), tm.min(), g.min()) > .25/n, "full support")
    need(max(abs(g.sum()-1), abs(s.sum()-1)) < 1.e-13, "mass")
    need(np.max(abs(A*s[0]*adj[mask]+C*lam)) < 1.e-20, "u rows")
    dsrow = -M*B*g
    dsrow[0] += A*v.sum()
    need(np.ptp(dsrow) < 1.e-12 and np.ptp(s) == 0, "both simplices")

    def prob(vals, u, s1, l1, g1):
        return .5-B*dot(s1, g1)+(A*s1[0]*np.sum(vals)+C*dot(l1, u[mask]))/M

    q = prob(v, np.zeros_like(adj), s, lam, g)
    gain = 16*r*z*A*s[0]/((1-z*q)*M*h*h)
    rng = np.random.default_rng(413)
    err = 0.
    for _ in range(4):
        ds, dg = (rng.normal(size=n)/n for _ in range(2))
        ds -= ds.mean()
        dg -= dg.mean()
        dl = rng.normal(size=n-1)/n
        du = rng.normal(size=raw.shape)*mask
        dx = [rng.normal(size=x.shape) for x in inputs]
        step = 1j*eps
        shifted = circuit([x+step*e for x, e in zip(inputs, dx)], step*du)[0]
        # Center the constant covectors on the simplex to avoid cancellation
        # of a much larger background when testing infinitesimal directions.
        q1 = prob(shifted, step*du, s+step*ds, lam+step*dl, g+step*dg)
        q1 += step*B*(g[1]*ds.sum()+s[0]*dg.sum())
        observed = r*price(q1).imag/(eps*gain)
        target = h*h/16*dot(field, np.vstack([x.reshape(-1, m) for x in dx]))
        err = max(err, abs(observed-target))
    need(err < 1.e-8 and gain > 0, "joint derivative")
    need(np.sum(v) > 0 and abs(adj[mask]).max() > .5, "free contrast and sign")
    print("arithmetic", n-1, "work", len(v), "n min mass %.6g" %
          (n*min(tp.min(), tm.min(), g.min())), "gain %.6g err %.3g" % (gain, err))


def all_rows():
    # Direct oriented loops using signed steps, midpoint and half translations.
    point, slope = fixture()

    def density(x, step):
        e, _, _, Y = decode(x)
        dual = eta@np.linalg.inv(e).T
        total = 0.
        for delta in (step, -step):
            for a in range(2):
                cache = {}

                def edge(off, k):
                    if (off, k) not in cache:
                        left = x if off is None else x+delta*slope[off]
                        right = left+delta*slope[k]
                        el, _, pl, _ = decode(left)
                        er, _, pr, _ = decode(right)
                        half = delta*decode((left+right)/2)[1][a, k]/2
                        b = odds(pr[a])/odds(pl[a])*np.linalg.solve(eye-half, eye+half)
                        u = np.eye(5, dtype=x.dtype)
                        u[:4, :4] = b
                        u[:4, 4] = delta*(el[:, k]+b@er[:, k])/2
                        cache[off, k] = u
                    return cache[off, k]

                for k, (i, j) in enumerate(ordered):
                    T = edge(None, i)@edge(i, j)@np.linalg.inv(edge(None, j)@edge(j, i))
                    D = T-np.linalg.inv(T)
                    cols = e.copy()
                    cols[:, i] = D[:4, :4]@dual[:, j]
                    total += np.linalg.det(cols)+dot(Y[a, k], D[:4, 4])
        return total/(16*step**2)

    probes = point[None, :] + 1j*eps*np.eye(len(point))
    ref = np.array([continuum(x, slope).imag/eps for x in probes])
    need(np.count_nonzero(abs(ref) > 1.e-8) == 162, "nontrivial variation")
    errs = []
    for scale in (1/16, 1/32, 1/64):
        got = np.array([density(x, scale).imag/eps for x in probes])
        errs.append(np.sum(abs(got-ref)))
    need(all(.2 < b/a < .3 for a, b in zip(errs, errs[1:])), "two signs")
    print("162 affine directions, density l1", *("%.6g" % e for e in errs))


if __name__ == "__main__":
    returns()
    pointers()
    all_rows()
