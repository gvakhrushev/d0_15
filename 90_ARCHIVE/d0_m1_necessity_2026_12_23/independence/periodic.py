"""Match the four-link insertion against both sides of all actual signed rows.

This is a finite stencil test with deliberately rough coefficients. Averages
over the four distinct translates count each periodic neighbourhood once.
No periodic boundary condition is used in the continuum argument.
"""
import contextlib
from functools import lru_cache
import io
import itertools as it
import json
from math import isqrt

import numpy as np

from waves import SIGNS, paper, clock, need

I = np.eye(4)
eta = np.diag([1., -1., -1., -1.])
axes = tuple(it.product(range(4), repeat=2))
basis = np.array(clock.scene.old.bases, dtype=float)


def data(n):
    """Four determined sets of physical integers. Use no random draws."""
    # e and ell approach their limits, but divided differences grow.
    # Omega and y oscillate at full amplitude.
    m = n**6
    table = []
    for i in range(4):
        q = [(7*k+5*k*i+3*i*i+(k % 5)**2) % 23-11 for k in range(74)]
        row = [q[k]*(m//(32*isqrt(n))) for k in range(16)]
        for j in range(4):
            row[5*j] += m
        row += [q[k]*(m//(32*n)) for k in range(16, 64)]
        row += [m+q[k]*(m//(32*isqrt(n))) for k in (64, 65)]
        row += [q[k]*(m//32) for k in range(66, 74)]
        table.append(tuple(row))
    return table


def packing(n, rows):
    """All 96 signed plaquettes per address for the two measurements."""
    h = 1/n
    info = []
    for row in rows:
        z = np.asarray(row, dtype=float)/n**6
        E = z[:16].reshape(4, 4)
        W = n*np.tensordot(z[16:64].reshape(2, 4, 6), basis, axes=1) @ eta
        info.append((E, W, z[64:66], z[66:].reshape(2, 4)))
    P, shift, w, L, R = [], [], [], [], []
    for k, (e, _, ell, y) in enumerate(info):
        B = np.linalg.inv(e)
        for r, t in it.permutations(range(4), 2):
            p = np.linalg.det(e)*(np.outer(B[r], B[t])-np.outer(B[t], B[r]))
            for s, u, a in it.product((-1, 1), (-1, 1), (0, 1)):
                P.append((s*u/32)*p)
                shift.append(y[a]/ell[a])
                i = k
                for j, sign in ((r, s), (t, u), (r, -s), (t, -u)):
                    end = (i+sign) % len(rows)
                    first = i if sign == 1 else end
                    w.append(sign*info[first][1][a, j])
                    L.append(sign*info[i][2][a]*info[i][0][:, j])
                    R.append(sign*info[end][2][a]*info[end][0][:, j])
                    i = end
                need(i == k, "closed loop")
    P = np.array(P)
    w = np.array(w).reshape(-1, 4, 4, 4)
    shift = np.array(shift)[:, None, :]
    L = np.array(L).reshape(-1, 4, 4, 1)
    R = np.array(R).reshape(-1, 4, 4, 1)
    need(len(P) == 96*len(rows), "every orientation")

    def density(H):
        X, U, v = 0*P, 0*P, 0*L[:, 0]
        for j in range(4):
            a, l, r = w[:, j], L[:, j], R[:, j]
            C = np.linalg.inv(I-h*a@H/2) @ a
            d = C@H@r/2
            U = U+C@H@a/2+X@H@C
            v = v+d+X@H@((l+r)/2+h*d)
            X = X+C+h*X@H@C
        return (P*(U+v@shift)).sum()/len(rows)
    return info, density


def test(n, markers):
    rows = data(n)
    raw = []
    for k in range(len(rows)):
        @lru_cache(None)
        def read(pos):
            return rows[(k+sum(v//2 for v in pos)) % len(rows)]

        count = clock.issued_differences(n, read, markers, widths=(n**6, n**12))
        need(len(count) == 74 and all(len(row) == 2 for row in count), "complete stencil")
        raw.append(np.asarray(count, dtype=float)*[-1, 1]*n**8/(32*(2*n**12)**4))
    info, density = packing(n, rows)
    obs = np.array(raw)
    step = 1.e-18
    worst, omitted, scale = 0., 0., 0.
    for i, j in axes:
        M = np.zeros_like(I)
        M[i, j] = 1
        D = M.T@eta+eta@M-np.trace(M)*eta
        answer = density(eta+1j*step*D).imag/step
        readings = []
        for e, W, _, y in info:
            delta = list((M@e).flat)
            K = (M@W+W@M.T-np.trace(M)*W)@eta/n
            for a, r in it.product(range(2), range(4)):
                delta.extend(s*K[a, r, b, c] for (b, c), s in zip(paper.BASIS, SIGNS))
            delta.extend((0, 0))
            delta.extend((y@M.T-np.trace(M)*y).flat)
            readings.append(delta)
        p = np.asarray(readings)[:, :, None]*obs
        worst = max(worst, np.max(np.abs(p.sum(axis=1).mean(axis=0)-answer)))
        omitted = max(omitted, np.max(np.abs(p[:, :16].sum(axis=1).mean(axis=0)-answer)))
    for a in (0, 1):
        ell = np.asarray([v[2][a] for v in info])
        scale = max(scale, np.max(np.abs((ell[:, None]*obs[:, 64+a]).mean(axis=0))))
    return list(map(float, (worst, scale, omitted)))


def run():
    with contextlib.redirect_stdout(io.StringIO()):
        markers = clock.literal_retention()
    out = {n: test(n, markers) for n in (16, 64, 256)}
    for n, (local, scalar, missed) in out.items():
        need(max(local, scalar)*n**4 < 1, "both signs and all rows before taking the limit")
        need(missed > isqrt(n)/8, "dropping the connection and shift changes the answer")
    return out


if __name__ == "__main__":
    print(json.dumps(run()))
