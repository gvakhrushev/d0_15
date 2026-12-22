#!/usr/bin/env python3
"""Finite shift/phase model and a necessary spectral check for the concrete TT example.

The cyclic shift at irrational phase has a wrap-around defect. The finite heat
trace is well-defined. Two polarizations of a different operator do not by
themselves give an invariant sector of this one. This is a numerical comparison
at the supplied normalization, with no claim about all choices of Lsym.
"""
import numpy as np

from vp_finite_spin2_wave_operator_concrete import exact_rank, matmul, projector_matrix, tt_basis

N = 16
TOL = 1e-10


def phase_pair(theta):
    shift = np.roll(np.eye(N), 1, axis=1)
    phase = np.diag(np.exp(2j * np.pi * np.arange(N) * theta))
    return shift, phase


def defect(shift, phase, theta):
    return np.dot(shift, phase) - np.exp(2j * np.pi * theta) * np.dot(phase, shift)


def run_certificate() -> None:
    if not __debug__:
        raise RuntimeError("Run without -O so the certificate assertions are enabled")
    theta = (5**0.5 - 1) / 2
    u, v = phase_pair(theta)
    for op in (u, v):
        np.testing.assert_allclose(np.dot(op.conj().T, op), np.eye(N), atol=TOL, rtol=0)
    wrap = defect(u, v, theta)
    expected = np.zeros_like(wrap)
    expected[-1, 0] = 1 - np.exp(2j * np.pi * N * theta)
    np.testing.assert_allclose(wrap, expected, atol=TOL, rtol=0)
    assert np.linalg.matrix_rank(wrap, tol=TOL) == 1
    # A phase with integral winding has no wrap defect.
    rational = 9 / N
    assert np.linalg.norm(defect(*phase_pair(rational), rational)) < TOL

    d = u + u.conj().T + v + v.conj().T
    np.testing.assert_allclose(d, d.conj().T, atol=TOL, rtol=0)
    eigenvalues = np.linalg.eigvalsh(np.dot(d, d))
    np.testing.assert_allclose(eigenvalues, np.sort(np.linalg.eigvalsh(d) ** 2), atol=TOL, rtol=0)
    heat_trace = np.exp(-0.1 * eigenvalues).sum()
    assert np.all(eigenvalues >= -TOL) and 0 < heat_trace < N
    print(f"Finite N={N}, rank-one wrap defect, Tr exp(-0.1 D^2)={heat_trace:.9f}")

    # W_TT = Pi^2 in the concrete example (identity middle operator).
    # D^2 J = J W_TT on im(Pi) would require at least rank(Pi) eigenvalues 1.
    _, _, project, basis = tt_basis()
    pi = projector_matrix(project, basis)
    assert matmul(pi, pi) == pi
    rank = exact_rank(pi)
    assert rank == 2
    distances = np.abs(eigenvalues - 1)
    assert np.count_nonzero(distances < TOL) < rank
    print(f"TT rank={rank}, min |lambda(D^2)-1|={distances.min():.9f}")
    print("No match at unit normalization in this numerical example. A physical map remains open.")
    print("PASS_FINITE_SHIFT_PHASE_AND_TT_COMPARISON")


if __name__ == "__main__":
    run_certificate()
