#!/usr/bin/env python3
"""D0-RANK3-METRIC-TRANSPORT-001. Spectrum of a weighted quotient.

The normalized symmetric representative is similar to the raw quotient.
Its eigenvalues alone do not choose a spacetime metric.
"""
import numpy as np


def quotient(parts):
    return np.tile(parts, (3, 1)) - np.diag(parts)


def spectrum(parts):
    raw = quotient(parts)
    gram = np.diag(parts)
    assert np.array_equal(gram @ raw, raw.T @ gram)
    root = np.sqrt(parts)
    symmetric = np.outer(root, root) - gram
    np.fill_diagonal(symmetric, 0)
    assert np.allclose(root[:, None]*raw, symmetric*root[None, :])
    return np.linalg.eigvalsh(symmetric)


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    parts = (9, 11, 13)
    raw = quotient(parts)
    assert not np.array_equal(raw, raw.T)
    ev = spectrum(parts)
    assert np.allclose(np.poly(ev), [1, 0, -359, -2574], rtol=0, atol=1e-9)
    assert ev[0] < ev[1] < 0 < ev[2]
    assert ev[1] - ev[0] > 0.5
    for n in (9, 11, 13):
        assert np.allclose(spectrum((n, n, n)), [-n, -n, 2*n])
    assert not np.allclose(np.poly(spectrum((9, 11, 12))), np.poly(ev))
    print("Weighted quotient eigenvalues:", ev)
    print("PASS_RANK3_METRIC_TRANSPORT")


if __name__ == "__main__":
    main()
