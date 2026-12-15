"""A programmed NPS2 echo before E0. Names remain coherent until the test.

One event bit and pointer per live name. W is the already summed paid
output with an arbitrary hidden register. Physical access to the inverse
and its calibration are assumptions, not consequences of this check.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import CX, G, Z, close, mul, need, p, tensor, v


n = 3
names = tensor(*([v]*n))
unload = tensor(*([G.T]*n))
reset = tensor(G.T, G.T)
eye = np.eye(2)


def norm2(x):
    return np.vdot(x, x).real


def program():
    """Forward loader, CX(e,r), event sign and matched backward loader."""
    Q = np.linspace(.064, .194, len(names))
    outputs, inverses = [], []
    for probability in Q:
        x, y = np.sqrt([1-probability, probability])
        bank = mul(np.array([[x, -y], [y, x]]), G.T)
        A = tensor(bank, eye)
        sign = tensor(Z, eye)
        O = mul(A.T, mul(sign, mul(CX, A)))
        undo = mul(A.T, mul(CX, mul(sign, A)))
        close(mul(undo, O), np.eye(4), "inverse on all columns")
        outputs.append(mul(O, tensor(v, v)))
        inverses.append(mul(reset, undo))
    Y = np.array(outputs)
    q = p*p+p**3*Q
    P = np.stack([1-q, q], axis=1)
    close(np.sum(Y.reshape(-1, 2, 2)**2, axis=1), P, "true pointer law")
    close(mul(unload, names), np.eye(len(names))[0], "all name births reversed")
    return Y, np.array(inverses), names[:, None]**2*P


def echo(W, Y, inverses, probabilities):
    """Use one controlled inverse, then inverse births on *every* visible bit."""
    bank_reset = np.einsum("wji,wih->wjh", inverses, W)
    returned = mul(unload, bank_reset).reshape(-1, W.shape[-1])
    h = returned[0]
    mass = norm2(W)
    need(mass > 0 and norm2(h) > 0, "nondegenerate echo")
    eta = norm2(returned[1:])/mass
    close(norm2(h)/mass, 1-eta, "full acceptance including names")
    residual = W-np.einsum("w,wi,h->wih", names, Y, h)
    close(norm2(residual)/mass, eta, "sum of squared name errors")
    close(np.einsum("w,wi,wih->h", names, Y, residual), 0., "orthogonal residual")
    # Sum over WORK and hidden receipts only after taking each absolute square.
    M = np.sum(abs(W.reshape(len(names), 2, 2, -1))**2, axis=(1, 3))
    close(np.sum(M), mass, "all names and both pointer values")
    ratio = np.sqrt(M/(norm2(h)*probabilities))
    limit = np.sqrt(eta/((1-eta)*probabilities))
    need(np.all(abs(ratio-1) <= limit+1.e-11), "per-cell relative bound")
    if eta < 1.e-24:
        close(M, norm2(h)*probabilities, "one absolute scale across the palette")
        close(M/mass, probabilities, "one joint normalization")
    return eta, M, bank_reset


def pair_failure(bank_reset, first):
    # Condition on the already supplied leading n-1 name bits, retaining
    # both alternatives of the last bit coherently. No new input is loaded.
    need(first % 2 == 0, "sibling names")
    pair = bank_reset[first:first+2]
    tested = mul(G.T, pair).reshape(-1, pair.shape[-1])
    return norm2(tested[1:])/norm2(pair)


def main():
    Y, inverses, probabilities = program()
    hidden = np.array([1.+.1j, -.41j, .32])
    ideal = np.einsum("w,wi,h->wih", names, Y, hidden)
    eta, exact, returned = echo(ideal, Y, inverses, probabilities)
    close([eta, pair_failure(returned, 2)], 0., "joint and conditioned perfect echo")
    rng = np.random.default_rng(334)
    path = rng.normal(size=ideal.shape)+1j*rng.normal(size=ideal.shape)
    # Overlapping receipts on two paths, not classical alternatives.
    for error in (1.e-6, .007, .1):
        other = ideal-(1-error)*path
        paid = path+other
        eta, _, _ = echo(paid, Y, inverses, probabilities)
        need(0 < eta < 1, "imperfect inverse")
        need(norm2(paid) < .1*(norm2(path)+norm2(other)), "path interference")

    # Individual all-zero tests miss arbitrary scalars depending on a name.
    scales = np.ones(len(names))
    scales[3] = 1.8
    eta, M, bank_reset = echo(scales[:, None, None]*ideal, Y, inverses, probabilities)
    close(bank_reset[:, 1:], 0., "all branch inverses pass without the name test")
    close(M/M.sum(axis=1, keepdims=True), exact/exact.sum(axis=1, keepdims=True),
          "separate pointer laws still pass")
    need(eta > .01 and pair_failure(bank_reset, 2) > .01, "unequal absolute prices")
    close(pair_failure(bank_reset, 0), 0., "unaffected pair")
    close(eta, 1-(names**2@scales)**2/(names**2@(scales**2)), "weighted variance")
    phases = np.ones(len(names))
    phases[3] = -1.
    eta, M, returned = echo(phases[:, None, None]*ideal, Y, inverses, probabilities)
    close(M, exact, "even the joint classical table misses a sign")
    close(pair_failure(returned, 2), 4*p**3, "golden relative sign")
    need(eta > .1, "phase detected by the full inverse")
    print("Programmed NPS2 echo, absolute and conditional laws, sibling and sign controls OK. "
          "GR_closed=false")


if __name__ == "__main__":
    main()
