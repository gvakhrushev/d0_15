"""Differential of LB357 after the bounded nonlinear and tail errors.
Reuse the published 74-row open-order stencil. The input port and both
frame probes use the origin of the comparison, unlike the original stencil.
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"2026-12-17"))
from check_open_routes import (a, tiny, eta, old, rows, pull, need, gradient,
                               sequences, reference, fixture)
from check_boost_source import half_shift


def units(x):
    E = np.linalg.det(x[..., :16].reshape(x.shape[:-1]+(4, 4)))
    c = 1/np.sqrt(E)
    y = x.copy()
    y[..., :16] *= c[..., None]
    ratio = np.sqrt(old.odds(x[..., 64:66])/c[..., None])
    y[..., 64:66] = a*(ratio-1)/(ratio+1)
    y[..., 66:] /= c[..., None]
    return y


def get_reader(h):
    def read(vf, vl, ls, ii, jj, sign, first, second, a1, a2, b):
        select = np.arange(len(ls))
        e = vf[..., :16].reshape(len(ls), -1, 4, 4)
        old_b = np.linalg.inv(e)
        left, right = old_b[select, :, ii, :], old_b[select, :, jj, :]
        y = vl[..., 66:].reshape(len(ls), -1, 2, 4)[select, :, ls, :]
        piece = a1[..., None, None]*first[..., :4, :] - a2[..., None, None]*second[..., :4, :]
        M = piece[..., :4]*np.diag(eta)+piece[..., 4:5]*y[..., None, :]
        through = sign[:, None]*np.einsum("...i,...ij,...j->...", left, M, right)
        # Both half shifts in each of the four names, once per data column.
        _, atten = half_shift(h/2*e)
        D = np.prod(atten, axis=-1)**2
        need(np.all(D.real > .8), "uniform calibration")
        incident = through/D**2
        # Wrong alternative: freeze the inverse columns in a field change.
        frozen = sign[:, None]*np.einsum("...i,...ij,...j->...", left.real, M, right.real)/D**2
        return np.array([incident.imag, through.imag, frozen.imag])
    return read


def main():
    x, dx = fixture()
    y = units(x)
    J = units(x+1j*tiny*np.eye(74)).imag/tiny
    need(abs(units(y)-x).max() < 2.e-14, "both measured units")
    target = J@reference(y, dx@J, tiny)
    need(np.min(abs(target)) > 1.e-8, "off shell rows")
    seqs = list(sequences((0, 1), (1, 0), (1, 1), "no-background"))
    errors = []
    for level in (128, 256, 512, 1024, 2048):
        h = 1/level
        ans, jac = gradient(h, x, dx, seqs, readout=get_reader(h))
        ref = target.copy()
        ref[16:64] /= h
        err = abs(ans[0]-pull(ref, jac))
        row = [err[rows].sum(), err[16:64].sum(), abs(ans[0]-ans[1]).sum(),
               abs(ans[0]-ans[2]).sum()]
        errors.append(row)
        print(level, " ".join("%.8g" % v for v in row), flush=True)
    err = np.array(errors)
    need(abs(err[-1, :2]/err[-2, :2]-[.25, .5]).max() < .03, "all orders")
    need(err[-1, 3] > .1, "control has lost an actual row")
    print("PASS open controls, involution and all incident probes")


if __name__ == "__main__":
    main()
