"""All paths up to four steps, with shared local angular and nodal variables.

This differentiates the two-outcome log price after summing amplitudes,
including revisits, both scalar channels, and the variable physical losses.
Also compare an exact old bit and the result of erasing that bit.
All addresses remain paid.
"""
from collections import defaultdict
from itertools import product
import numpy as np

from check_car_walks import O, axes, letters, step, mask_at, gamma, target_sign, prediction
from check_boost_source import (
    times,
    a, c0, z, eye, eta, old, half_shift, scale_port, p, tiny, rows, need,
    cheap_word, calibrated, derivative, fixture, reference, pull,
)
from check_open_solution import field, independent_euler, P


def weight(n):
    # Stop on the first 1. A complementary pair of golden columns per bit.
    return p**(n+2)*((a*p)**3*c0**23)**n


def layout():
    # Positions in half-units. A group is one fixed base and destination.
    # A node or a midpoint is varied just once, even on repeated visits.
    words = defaultdict(list)
    for n in (2, 4):
        for path in product(letters, repeat=n):
            x, mask, sign = O, 0, 1
            edges, hits = [], {O}
            for i, s in path:
                mask, r = gamma(mask, i)
                sign *= r
                mid = step(x, i, s)
                y = step(mid, i, s)
                edges.append((x, y, i, s))
                x = y
                hits.update((mid, x))
            d = tuple(t//2 for t in x)
            need(mask_at(d) == mask, "end mask")
            if bin(mask).count("1") == 2:
                words[d].append((edges, hits, sign*weight(n)))
    table, groups, paths = {}, [], []
    strength = 0.
    for d, entries in words.items():
        i, j = [k for k in axes if d[k] % 2]
        side = np.sign(d[i]*d[j])
        if (i, j) == (0, 1):
            for m in (1, 2):
                if 2*m >= sum(map(abs, d)):
                    strength += weight(2*m)*side*prediction(m, d, i, j)
        for pivot in sorted(set.union(*(q[1] for q in entries))):
            idx = len(groups)
            direction = next((l for l in axes if pivot[l] % 2), -1)
            base = tuple(-a0 for a0 in pivot)
            end = tuple(b+2*t for b, t in zip(base, d))
            groups.append((base, end, i, j, side, direction))
            for path, _, w in entries:
                route = []
                for u, v, k, s in path:
                    x = tuple(b+r for b, r in zip(base, u))
                    y = tuple(b+r for b, r in zip(base, v))
                    route.append(table.setdefault((x, y, k, s), len(table)+1))
                route.extend([0]*(4-len(route)))
                paths.append((idx, target_sign(i, j)*w, route))
    need(len(words) == 168 and len(groups) == 5760 and len(paths) == 175296,
         "all incident starts, including translated detours")
    print("sites", len(words), "groups", len(groups), "paths with shifts", len(paths),
          "links", len(table), "strength", strength, flush=True)
    convert = lambda seq: tuple(np.asarray(q) for q in zip(*seq))
    return convert(table), convert(groups), convert(paths), strength


def links(h, sample, label, spec):
    x, y, axis, sign = spec
    u, v = sample(h*x/2), sample(h*y/2)
    mid = (x+y)/4
    raw = sample(h*mid)[:, 16:64].reshape(-1, 2, 4, 6)
    theta = calibrated(h*raw[np.arange(len(x)), label, axis], True)
    zero = (mid == 0).all(axis=1)
    near = (x == 0).all(axis=1)
    far = (y == 0).all(axis=1)
    touch = np.flatnonzero(zero | near | far)
    need(touch.size == 24 and np.all((zero+near+far)[touch]), "incident links")

    def block(b, c, angles, k, s):
        ang, loss = cheap_word(angles)
        ang[s < 0] = np.linalg.inv(ang[s < 0])
        coord = k[:, None, None]+4*np.arange(4)
        el = np.take_along_axis(b, coord, axis=2)
        er = np.take_along_axis(c, coord, axis=2)
        dx = s[:, None, None]*h*.5
        left, pl = half_shift(dx*el)
        right, pr = half_shift(dx*er)
        ratio = old.odds(c[..., 64+label])/old.odds(b[..., 64+label])
        rho, scale, _ = scale_port(ratio)
        op = np.zeros(ang.shape[:-2]+(5, 5), dtype=ang.dtype)
        op[..., :4, :4] = rho[..., None, None]*ang
        op[..., :4, 4] = left+np.einsum("...ij,...j->...i", op[..., :4, :4], right)
        op[..., 4, 4] = 1
        # scale is rho^(-1/2) times the attenuation of this conversion.
        return op*(pl*pr*scale*loss)[..., None, None]

    full = np.zeros((1+len(x), 5, 5))
    full[0] = np.eye(5)
    full[1:] = block(u[:, None], v[:, None], theta[:, None], axis, sign)[:, 0]
    # One independent derivative per actual setting. Only the 24 incident
    # links need complex arithmetic. Entries not touched stay exactly real.
    du = 1j*tiny*np.eye(74)[rows]
    ds = np.pad(1j*tiny*np.eye(6), ((0, len(rows)-6), (0, 0)))
    deriv = block(u[touch, None]+near[touch, None, None]*du,
                  v[touch, None]+far[touch, None, None]*du,
                  theta[touch, None]+zero[touch, None, None]*ds,
                  axis[touch], sign[touch]).imag/tiny
    index = np.full(len(full), -1)
    index[touch+1] = np.arange(len(touch))
    return full, deriv, index


def kernel(group_count, parts, paths):
    full, deriv, index = parts
    group, w, steps = paths
    end = np.zeros((group_count, 5, 5))
    change = np.zeros((group_count, len(rows), 5, 5))
    for start in range(0, len(w), 4096):
        batch = slice(start, start+4096)
        op = full[steps[batch]]
        pre = [np.broadcast_to(np.eye(5), op[:, 0].shape)]
        for t in range(4):
            pre.append(times(pre[-1], op[:, t]))
        suffix = pre[0]
        np.add.at(end, group[batch], pre[-1]*w[batch, None, None])
        for t in reversed(range(4)):
            idx = index[steps[batch, t]]
            hit = idx >= 0
            if hit.any():
                x = times(pre[t][hit, None], deriv[idx[hit]], suffix[hit, None])
                np.add.at(change, group[batch][hit], x*w[batch][hit, None, None, None])
            suffix = times(op[:, t], suffix)
    return end, change


def price(h, sample, info):
    edges, group, paths, strength = info
    x, y, ii, jj, side, direction = group
    delta = 1j*tiny*np.eye(74)[rows]
    node = direction == -1
    def columns(points):
        state = sample(h*points/2)
        hit = (points == 0).all(axis=1)
        return state[:, None]+hit[:, None, None]*delta
    u, v = columns(x), columns(y)
    batch = np.arange(len(x))
    e, f = (t[..., :16].reshape(len(x), -1, 4, 4) for t in (u, v))
    b, a1, volume = np.linalg.inv(e), np.linalg.inv(f), np.linalg.det(e)
    slopes = 2*p**3/old.L
    ans = np.zeros((3, 74))
    for label in (0, 1):
        val, diff = kernel(len(x), links(h, sample, label, edges), paths)
        need(np.max(abs(diff[~node, 6:])) == 0, "only six controls on a midpoint")
        packet = val[:, None]+1j*tiny*diff
        for i, j, sign in ((ii, jj, 1), (jj, ii, -1)):
            out = b[batch, :, i]
            last = a1[batch, :, j]
            origin = v[..., 66+4*label:70+4*label]
            query = np.concatenate((np.einsum("...i,ij->...j", last, eta), (last*origin).sum(axis=2)[..., None]), axis=2)
            need(np.max(abs(volume)*np.linalg.norm(out, axis=2)*
                        np.linalg.norm(query, axis=2)) < old.L, "physical reserve")
            q = sign*volume*np.einsum("...i,...ij,...j->...", out, packet[..., :4, :], query)
            for row, (scale, gain) in enumerate(((side, 1.), ((1+side)/2, .5),
                                                 (np.ones_like(side), 1.))):
                # Keep the full two-outcome S' at the actual probability.
                base = slopes*scale*q[:, 0].real
                g = 2*old.a0-1
                ratio = (1+2*base/g)/(1-z*z*base*(g+base)/old.D0)
                need(np.max(abs(base)) < 0.01, "interior comparison")
                dx = ratio[:, None]*scale[:, None]*q.imag/(tiny*4*h*h*strength*gain)
                ans[row, rows] += dx[node].sum(axis=0)
                for k in axes:
                    t = 16+24*label+6*k
                    ans[row, t:t+6] += dx[direction == k, :6].sum(axis=0)
    return ans


def main():
    info = layout()
    state, gradient = fixture()
    expected = reference(state, gradient, tiny)
    t = 1.21
    need(independent_euler(t) < 1.e-12, "tilted two-scalar solution")
    for tag, sample, target in (
            ("off-shell", lambda x: state+np.einsum("ni,ij->nj", x, gradient), expected),
            ("solution", lambda x: field(t+np.einsum("ni,i->n", x, P[0])), np.zeros(74))):
        result = []
        for count in (128, 256, 512):
            h = 1/count
            ans, bit, blind = price(h, sample, info)
            ref = target.copy()
            ref[16:64] /= h
            omega = sample(np.zeros((1, 4)))[0, 16:64].reshape(8, 6)
            jac = derivative(calibrated(h*omega, True), True)
            error = abs(ans-pull(ref, jac))
            bit_error = abs(bit-pull(ref, jac))
            metrics = [error[rows].sum(), error[16:64].sum(),
                       bit_error[rows].sum(), bit_error[16:64].sum(),
                       abs(blind[rows]).sum(), abs(blind[16:64]).sum()]
            print(tag, count, *("%.8g" % v for v in metrics), flush=True)
            result.append(metrics)
        ratio = np.array(result[:-1])/np.array(result[1:])
        need(np.all(ratio[:, ::2] > 3.4) and np.all(ratio[:, 1::2] > 1.7),
             "independent nodes and physical angles")
        need(np.all(ratio[:, ::2] < 5.5) and np.all(ratio[:, 1::2] < 2.8),
             "expected orders before roundoff")


if __name__ == "__main__":
    main()
