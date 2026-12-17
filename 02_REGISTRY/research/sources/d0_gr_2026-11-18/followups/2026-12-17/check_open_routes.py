"""Compare two OPEN orders with common tokens but different physical losses.

Differentiate all incident routes of a bulk node or edge midpoint. Only the
tested variable is perturbed. Repeated visits are not counted twice as bases,
and a single perturbation affects every occurrence in both orders.
"""
from itertools import product
import numpy as np

from check_boost_source import (
    a, tiny, c0, z, eye, eta, old, order, half_shift, scale_port,
    cheap_word, calibrated, derivative, fixture, reference, rows, pull, need,
)


def sequences(first, second, background, regime, diagonal=False):
    first_change = next(i for i in range(len(first)) if first[i] != second[i])
    x, y = first[first_change], second[first_change]
    need(first.index(x) < first.index(y) and second.index(y) < second.index(x),
         "relative order certificate")
    pairs = list(product(range(4), repeat=2)) if diagonal else order
    for label, (i, j) in product((0, 1), pairs):
        axes = (i, j)+tuple((i+j+m+1) % 4 for m in range(len(first)-2))
        directions = dict(zip([x, y]+[k for k in first if k not in (x, y)], axes))
        if regime == "one":
            masks = [(1, 1, 1)]
        elif regime == "common":
            masks = [(s, s, 1) for s in (-1, 1)]
        elif regime in ("no-background", "cancel"):
            masks = list(product((-1, 1), (-1, 1), (1,)))
        else:
            masks = list(product((-1, 1), repeat=3))
        for u, v, w in masks:
            signs = {x: u, y: v}
            for k in first:
                if k not in signs:
                    signs[k] = w * background[k]
            steps = np.array([[signs[k]*eye[directions[k]] for k in seq]
                              for seq in (first, second)])
            if regime == "cancel":
                # first=(0,1,2), second=(1,2,0), same forward commands.
                steps[0, 2] = steps[1, 1] = -v*eye[j]
            points = np.concatenate((np.zeros((2, 1, 4)), steps.cumsum(axis=1)), axis=1)
            need(np.array_equal(points[0, -1], points[1, -1]), "same endpoints")
            yield label, i, j, u*v, points


def centers(seqs, node):
    for label, i, j, factor, points in seqs:
        locations = points if node else .5*(points[:, :-1]+points[:, 1:])
        for x in np.unique(locations.reshape(-1, 4), axis=0):
            direction = (-1 if node else np.flatnonzero(x != np.round(x))[0])
            yield label, i, j, factor, points-x, direction


def open_readout(vf, vl, ls, ii, jj, factor, first, second, a1, a2, b):
    unique_sel = np.arange(len(ls))
    e0, e1 = (x[:, :, :16].reshape(len(ls), -1, 4, 4) for x in (vf, vl))
    out = np.linalg.inv(e0)[unique_sel, :, ii, :]
    last = np.linalg.inv(e1)[unique_sel, :, jj, :]
    y = vl[:, :, 66:].reshape(len(ls), -1, 2, 4)[unique_sel, :, ls, :]
    query = np.concatenate((np.einsum("bni,ij->bnj", last, eta),
                            np.einsum("bni,bni->bn", last, y)[..., None]), axis=-1)
    need(np.max(abs(np.linalg.det(e0))*np.linalg.norm(out, axis=-1)*
                np.linalg.norm(query, axis=-1)) < old.L, "common detector reserve")

    def scalar(w):
        return (factor[:, None]*np.linalg.det(e0)*
                np.einsum("...i,...ij,...j->...", out, w[..., :4, :], query))

    v, w = scalar(first), scalar(second)
    issued = a1*v-a2*w
    plain = v-w
    delta = b*issued.real
    g = 2*old.a0-1
    ratio = (1+2*delta/g)/(1-z*z*delta*(g+delta)/old.D0)
    need(np.max(abs(delta)) < .1, "unconditional binary probability")
    dx = np.array([issued.imag*ratio, plain.imag, (a1.imag*v.real-a2.imag*w.real)*ratio])
    return dx


def gradient(h, state, slopes, seqs, sample=None, *, readout=open_readout, size=74):
    ans = np.zeros((3, size))
    node_rows = np.r_[rows, 74:size]
    if sample is None:
        def sample(x):
            return state + np.einsum("bi,ij->bj", x, slopes)
    # Rows: the full response, the signed value omitting losses,
    # and the derivative lost when treating route losses as fixed numbers.
    length = seqs[0][-1].shape[1]-1
    b = old.b0*old.K**4*c0**(23*length)
    signs = sum(label == i == 0 and j == 1 for label, i, j, _, _ in seqs)
    jac = None

    for node in (True, False):
        ls, ii, jj, factor, rel, direction = (np.array(x) for x in zip(*centers(seqs, node)))
        unique_sel = np.arange(len(ls))
        dim = len(node_rows) if node else 6
        ans_dtype = np.complex128

        def column(x):
            raw = sample(h*x)
            raw = raw[:, None, :].astype(ans_dtype)
            if node:
                raw = raw+1j*tiny*(x == 0).all(axis=1)[:, None, None]*np.eye(size)[node_rows]
            return raw

        # A finite list of midpoints, shared by both paths and all probes.
        midpoints = .5*(rel[:, :, 1:]+rel[:, :, :-1])
        coords, mid_id = np.unique(midpoints.reshape(-1, 4), axis=0, return_inverse=True)
        mid_id = mid_id.reshape(midpoints.shape[:-1])
        data = sample(h*coords)
        theta = calibrated(h*data[:, 16:64].reshape(-1, 2, 4, 6), True)
        if not node:
            jac = derivative(theta[(coords == 0).all(axis=1)][0], True).reshape(8, 6, 6)
            need(np.max(np.linalg.cond(jac)) < 1.1, "angular coordinates")

        def edge(path, t):
            start = rel[:, path, t]
            end = rel[:, path, t+1]
            u, v = column(start), column(end)
            sign = (end-start).sum(axis=-1)
            axis = np.abs(end-start).argmax(axis=-1)
            settings = theta[mid_id[:, path, t], ls, axis][:, None, :].astype(ans_dtype)
            if not node:
                hit = (midpoints[:, path, t] == 0).all(axis=1)
                need(np.all(axis[hit] == direction[hit]), "one geometric edge center")
                settings = settings+1j*tiny*hit[:, None, None]*np.eye(6)
            angular, rate = cheap_word(settings)
            backward = sign < 0
            angular[backward] = np.linalg.inv(angular[backward])
            el = np.take_along_axis(u, (axis[:, None, None]+4*np.arange(4)), axis=2)
            er = np.take_along_axis(v, (axis[:, None, None]+4*np.arange(4)), axis=2)
            dx = sign[:, None, None]*h*.5
            left, pl = half_shift(dx*el)
            right, pr = half_shift(dx*er)
            odds = old.odds(v[unique_sel, :, 64+ls])/old.odds(u[unique_sel, :, 64+ls])
            rho, pscale, _ = scale_port(odds)
            raw = np.zeros((len(ls), dim, 5, 5), dtype=ans_dtype)
            raw[..., :4, :4] = rho[..., None, None]*angular
            raw[..., :4, 4] = left+np.einsum("...ij,...j->...i", raw[..., :4, :4], right)
            raw[..., 4, 4] = 1
            return raw, pl*pr*pscale*rate

        def route(path):
            op, rate = edge(path, 0)
            for t in range(1, length):
                value, gain = edge(path, t)
                op = np.einsum("...ij,...jk->...ik", op, value)
                rate = rate*gain
            return op, rate

        first, a1 = route(0)
        second, a2 = route(1)
        if node:
            need(np.max(abs(a1-a2)) > 1.e-19, "do not identify survival factors")
        vf, vl = column(rel[:, 0, 0]), column(rel[:, 0, -1])
        dx = readout(vf, vl, ls, ii, jj, factor, first, second, a1, a2, b)
        dx /= 4*signs*tiny*h*h
        if node:
            ans[:, node_rows] += dx.sum(axis=1)
        else:
            for s in range(2):
                for i in range(4):
                    k = 16+24*s+6*i
                    ans[:, k:k+6] += dx[:, (ls == s) & (direction == i)].sum(axis=1)
    return ans, jac


def test(first, second, regime, levels, diagonal=False):
    x, slopes = fixture()
    target = reference(x, slopes, tiny)
    seqs = list(sequences(first, second, [(-1)**i for i in range(len(first))], regime, diagonal))
    print(regime, first, second, "addresses", len(seqs), flush=True)
    errors = []
    for count in levels:
        h = 1/count
        ans, jac = gradient(h, x, slopes, seqs)
        ref = target.copy()
        ref[16:64] /= h
        diff = abs(ans[0]-pull(ref, jac))
        error = [diff[rows].sum(), diff[16:64].sum(), abs(ans[0]-ans[1]).sum(),
                 abs(ans[2]).sum(), abs(ans[0, rows]).sum(), abs(ans[0, 16:64]).sum()]
        errors.append(error)
        print("h", h, " ".join("%.7g" % v for v in error), flush=True)
    return np.array(errors)


def connection_hessian(e):
    inv = np.linalg.inv(e)
    dual = eta @ inv.T
    hess = np.zeros((24, 24))
    for i, j in order:
        comm = np.einsum("aij,bjk->abik", old.bases, old.bases)
        comm = comm-comm.swapaxes(0, 1)
        pars = np.einsum("i,abij,j->ab", inv[i], comm, dual[:, j])
        other = np.einsum("i,abij,j->ab", inv[j], comm, dual[:, i])
        hess[6*i:6*i+6, 6*j:6*j+6] = np.linalg.det(e)*(pars-other)/4
    need(np.max(abs(hess-hess.T)) < 2.e-15 and np.linalg.cond(hess) < 50,
         "fixed-y connection block")
    return hess


def asymmetry(first, second, regime, levels):
    x, slopes = fixture()
    target = reference(x, slopes, tiny)
    hess = connection_hessian(x[:16].reshape(4, 4))
    seqs = list(sequences(first, second, [(-1)**i for i in range(len(first))], regime))
    print("Two-scale center adjustment", regime, first, second, flush=True)
    measured = []
    for count in levels:
        h = 1/count
        ans, jac = gradient(h, x, slopes, seqs)
        actual = h*np.linalg.solve(jac.swapaxes(-1, -2),
                                   ans[0, 16:64].reshape(8, 6, 1)).reshape(2, 24)
        measured.append((actual, ans[0], jac))
    history = []
    for count, (current, before, jac), (fine, _, _) in zip(levels, measured, measured[1:]):
        h = 1/count
        shift = -2*np.linalg.solve(hess, (current-fine).T).T.ravel()
        adjusted = x.copy()
        adjusted[16:64] += shift
        # Extending this adjustment constantly over the tested cell suffices:
        # the leading angular equation contains no derivatives of omega.
        changed, jac2 = gradient(h, adjusted, slopes, seqs)
        ref = target.copy()
        ref[16:64] /= h
        error = abs(changed[0]-pull(ref, jac2))
        report = [np.linalg.norm(shift), abs(before-pull(ref, jac))[16:64].sum(),
                  error[16:64].sum(), error[rows].sum()]
        history.append(report)
        print("h", h, "shift, original raw, adjusted raw, nodes",
              " ".join("%.7g" % v for v in report), flush=True)
    return np.array(history)


def main():
    for u, v, kind, diagonal in (((0, 1), (1, 0), "common", False),
                                  ((0, 1, 2, 3), (2, 3, 1, 0), "all", True),
                                  ((0, 1, 2, 3, 4), (0, 4, 2, 3, 1), "all", False)):
        e = test(u, v, kind, (128, 256, 512, 1024), diagonal)
        ratios = e[1:, :2]/e[:-1, :2]
        need(np.max(abs(ratios-[.25, .50])) < .01, "26 node and 48 raw rows")
        need(e[-1, 0] < .003 and e[-1, 1] < .20, "absolute covector errors")
        need(e[-1, 3] > .001, "angles of failed outcomes were differentiated")
    for u, v, kind in (((0, 1), (1, 0), "one"),
                       ((0, 1, 2, 3), (2, 3, 1, 0), "no-background")):
        series = asymmetry(u, v, kind, (256, 512, 1024, 2048, 4096))
        need(np.max(abs(series[1:, 2]/series[:-1, 2]-.5)) < .01, "corrected raw limit")
        need(series[-1, 2] < .025 and series[-1, 3] < .003, "corrected errors")
        need(series[-1, 1] > .2, "uncorrected raw residual")
    negative = test((0, 1, 2), (1, 2, 0), "cancel", (128, 256, 512, 1024))
    need(negative[-1, 0] > 5 and negative[-1, 1] > 500 and
         np.max(negative[-1, 4:]) < .001, "a wrong task cancels the source")
    print("PASS open orders, paid slopes, one-sided recovery, negative control. GR_closed=false")


if __name__ == "__main__":
    main()
