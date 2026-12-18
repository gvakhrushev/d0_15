"""On-shell test with tilted coordinates and a moving Lorentz frame.

Both scalar inputs have nonzero, distinct gradients. Every midpoint in the
corrected stencil gets its own two-level shift. The independent infinitesimal
variations are taken after choosing the center, never along that section.
"""
from functools import lru_cache
import numpy as np

from check_open_routes import (
    gradient, sequences, connection_hessian, eta, eye, tiny, old, rows, a, need,
)
from check_vacuum_source import pullback

basis = old.bases
slope = np.array([1/15, 7/15])
# Proper time t is the first coordinate in X'=P X.
P = np.array([[1., .5, -.5, .5], [.2, 1., .1, -.1],
              [-.15, .2, 1., .1], [.25, -.1, .1, 1.]])


def field(t):
    t = np.atleast_1d(t)
    n = t.size
    out = np.zeros((n, 74), dtype=t.dtype)
    scale = t**(1/3)
    beta, alpha = .18*t*t, -.21*t
    frame = np.broadcast_to(eye, (n, 4, 4)).astype(t.dtype)
    frame[:, 0, 0] = frame[:, 1, 1] = np.cosh(beta)
    frame[:, 0, 1] = frame[:, 1, 0] = np.sinh(beta)
    frame[:, 2, 2] = frame[:, 3, 3] = np.cos(alpha)
    frame[:, 3, 2] = np.sin(alpha)
    frame[:, 2, 3] = -np.sin(alpha)
    inverse = eta @ frame.swapaxes(1, 2) @ eta
    need(np.max(abs(frame @ inverse-eye)) < 1.e-14, "moving frame")
    ed = frame.copy()
    ed[:, :, 1:] *= scale[:, None, None]
    out[:, :16] = (ed @ P).reshape(n, -1)
    boosts = np.einsum("ki,kab->iab", P[1:], basis[:3])
    rotated = frame[:, None] @ boosts @ inverse[:, None]
    spin = .36*t[:, None, None]*basis[0]-.21*basis[-1]
    amplitude = (scale/t)[:, None]*(1/3+slope)
    omega = (amplitude[:, :, None, None, None]*rotated[:, None]
             - P[0, :, None, None]*spin[:, None, None])
    lower = eta @ omega
    need(np.max(abs(lower+lower.swapaxes(-1, -2))) < 1.e-14, "connection chart")
    i, j = np.triu_indices(4, 1)
    out[:, 16:64] = lower[..., i, j].reshape(n, 48)
    out[:, 64:66] = a*np.tanh(np.log(t)[:, None]*slope/4)
    out[:, 66:] = (4*slope[None, :, None]*frame[:, None, :, 0]
                   /t[:, None, None]).reshape(n, 8)
    return out


def independent_euler(t):
    def density(x, dx):
        return old.continuum(pullback(x), np.pad(dx, ((0, 0), (0, 88))))
    x = field(t)[0]
    dx = P[0, :, None]*field(t+1j*tiny).imag/tiny
    equations = np.array([density(x+1j*tiny*v, dx).imag/tiny for v in np.eye(74)])
    # The continuum density is affine in all first derivatives.
    for mu in range(4):
        value = x+1j*tiny*dx[mu]
        base = density(value, dx)
        for col in range(66):
            deriv = dx.copy()
            deriv[mu, col] += 1
            equations[col] -= (density(value, deriv)-base).imag/tiny
    return np.max(abs(equations))


def trial(t, count, seqs):
    h = 1/count

    @lru_cache(None)
    def raw(t0, step):
        return gradient(step, None, None, seqs, lambda x: field(t0+x @ P[0]))

    def angular(t0, step):
        ans, jac = raw(t0, step)
        row = ans[0, 16:64].reshape(8, 6, 1)
        return step*np.linalg.solve(jac.swapaxes(-1, -2), row).reshape(2, 24)

    @lru_cache(None)
    def correction(t0):
        hess = connection_hessian(field(t0)[0, :16].reshape(4, 4))
        diff = angular(t0, h)-angular(t0, h/2)
        return -2*np.linalg.solve(hess, diff.T).T.ravel()

    def lifted(x):
        values = t+x @ P[0]
        distinct, idx = np.unique(values, return_inverse=True)
        data = field(distinct)
        data[:, 16:64] += np.stack([correction(point) for point in distinct])
        return data[idx.reshape(-1)]

    base = raw(t, h)[0][0]
    final = gradient(h, None, None, seqs, lifted)[0][0]
    need(correction.cache_info().currsize >= 5, "spatially varying shift")
    return np.array([abs(base[16:64]).sum(), abs(final[16:64]).sum(),
                     abs(final[rows]).sum(), np.linalg.norm(correction(t))])


def main():
    need(abs(slope @ slope-2/9) < 1.e-15 and np.linalg.det(P) > .5, "solution")
    seqs = list(sequences((0, 1), (1, 0), [1, 1], "one"))
    for t in (.875, 1.125):
        residual = independent_euler(t)
        print("Proper time", t, "max independent Euler", residual, flush=True)
        print("N, raw angles before and after, corrected nodes, shift", flush=True)
        series = []
        for count in (128, 256, 512, 1024, 2048, 4096):
            current = trial(t, count, seqs)
            series.append(current)
            print(count, " ".join("%.8g" % x for x in current), flush=True)
        seq = np.array(series)
        need(residual < 2.e-13, "74 continuum equations")
        need(np.max(abs(seq[-1, 1:]/seq[-2, 1:]-.5)) < .05, "linear recovery")
        need(seq[-1, 0] > .1 and seq[-1, 1] < .05 and seq[-1, 2] < .02,
             "raw obstruction and full recovery")
    print("PASS curved solution, inhomogeneous centers and both fields. GR_closed=false")


if __name__ == "__main__":
    main()
