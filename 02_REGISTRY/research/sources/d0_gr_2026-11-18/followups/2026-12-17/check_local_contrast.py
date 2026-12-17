"""Literal address and arm expansion of a local contrast on a joint input.

Run with Python 3.9+, NumPy and -W error. The old Spin is passive. The
calculation checks the finite operators, not the physical port assumptions.
"""
from functools import lru_cache
from itertools import product

import numpy as np


p = (np.sqrt(5.)-1)/2
G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
Z = np.diag([1., -1.])
q0 = 2*p**3


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def close(x, y, message):
    np.testing.assert_allclose(x, y, atol=1e-13, rtol=2e-12, err_msg=message)


def mul(a, b):
    return np.einsum("ij,j...->i...", a, b)


def norm2(x):
    return np.sum(abs(x)**2)


def unit(x):
    return x/np.sqrt(norm2(x))


def cell(size, i, j):
    e = np.eye(size)
    return np.outer(e[i], e[j])


def marginal_entries(state, i, j, k, l):
    a = mul(state, state.conj().T)
    b = mul(state.T, state.conj())
    return a[i, j].real, b[k, l].real


def dilation(t):
    # A matrix unit tensored with identity is only a partial permutation.
    # Add a whole copy, even when the target compression is zero.
    n = len(t)
    check(n > 0 and n & (n-1) == 0, "power of two")
    eye = np.eye(n)
    u = np.block([[t, eye-mul(t, t.T)], [eye-mul(t.T, t), t.T]])
    check(set(np.unique(u)) <= {0., 1.}, "unsigned")
    close(mul(u.T, u), np.eye(2*n), "permutation")
    # Local parity is corrected by a check bit. The other parity sector
    # remains a real part of the carrier, with identity action.
    code = [2*i + bin(i).count("1") % 2 for i in range(2*n)]
    gate = np.eye(4*n)
    gate[np.ix_(code, code)] = u
    row, col = np.nonzero(gate)
    check(all((bin(i).count("1")-bin(j).count("1")) % 2 == 0
              for i, j in zip(row, col)), "parity")
    close(mul(gate.T, gate), np.eye(4*n), "whole permutation")
    inject = np.eye(4*n)[:, code[:n]]
    close(mul(inject.T, mul(gate, inject)), t, "compression")
    return gate, inject


def sign_flags():
    # The orientation depends on the retained address. On the negative
    # address and arm 1, exchange two clean flags 00 <-> 11, apply two
    # SourceI calls on the first flag, then undo that permutation.
    swap = np.eye(4)[[3, 1, 2, 0]]
    phase = np.kron(Z, np.eye(2))
    clean = np.eye(4)[:, 0]
    for negative, arm in product((False, True), repeat=2):
        flag = swap if negative and arm else np.eye(4)
        hit = mul(flag.T, mul(phase, mul(flag, clean)))
        close(hit, (-1 if negative and arm else 1)*clean, "conditional phase")
        close(mul(flag.T, flag), np.eye(4), "flag completion")


def interference(t, orientation):
    gate, inject = dilation(t)
    d = len(gate)
    eye = np.eye(d)
    zero = np.zeros_like(eye)
    controlled = np.block([[eye, zero], [zero, gate]])
    # The sign belongs to the LAST splitter, not a phase on the whole word.
    # Z G Z is G inverse, each Z uses two SourceI calls.
    last = G if orientation == 1 else mul(Z, mul(G, Z))
    close(last, G if orientation == 1 else G.T, "oriented splitter")
    transform = mul(np.kron(last, eye), mul(controlled, np.kron(G, eye)))
    close(mul(transform.T, transform), np.eye(2*d), "both full output arms")
    on_input = mul(transform[:, :d], inject)
    close(on_input[d:], p*np.sqrt(p)*(mul(gate, inject)+orientation*inject),
          "second output amplitude")
    return on_input.reshape(2, d, len(t))


@lru_cache(None)
def addresses(depth):
    # Product of literal fresh G|0> columns. Keep all four suffixes,
    # including both misses on the successful zero prefix.
    amplitude = np.ones(1)
    for _ in range(depth+2):
        amplitude = np.kron(amplitude, G[:, 0])
    close(norm2(amplitude), 1., "all words")
    delta = p**(depth+3)
    close(amplitude[:4]**2, p**depth*np.array([p*p, p**3, p**3, p**4]),
          "00,01,10,11")
    close(norm2(amplitude[4:]), 1-p**depth, "other prefixes")
    close(amplitude[1:3]**2, [delta, delta], "two nonempty slots")
    return amplitude


def operator(m, n, indices, sigma, depth, sign):
    i, j, k, l = indices
    a = np.kron(cell(m, i, j), np.eye(n))
    b = np.kron(np.eye(m), cell(n, k, l))
    empty = interference(np.zeros_like(a), 1)
    second = [empty, interference(a, sign), interference(b, sign*sigma)]
    weights = addresses(depth)
    # Controls remain orthogonal until after the final splitter. Each
    # address has its own output rows, so no successful histories are lost.
    flags = np.zeros(len(weights), dtype=int)
    flags[1:3] = [1, 2]
    all_arms = np.stack(second)[flags]*weights[:, None, None, None]
    gram = np.einsum("qaij,qaik->jk", all_arms, all_arms)
    close(gram, np.eye(m*n), "whole initiated isometry")
    effect = np.einsum("qij,qik->jk", all_arms[:, 1], all_arms[:, 1])
    contrast = (a+a.T+sigma*(b+b.T))/2
    delta = p**(depth+3)
    close(effect, q0*(np.eye(m*n)+sign*delta*contrast), "all columns")
    return all_arms


def issue(state, op, depth):
    out = np.einsum("qaij,j->qai", op, state.ravel())
    arms = np.sum(abs(out)**2, axis=2)
    close(arms.sum(1), addresses(depth)**2, "mass for each unrecorded address")
    misses = np.arange(len(arms)) != 1
    misses[2] = False
    close(arms[misses, 1], q0*addresses(depth)[misses]**2, "empty background")
    result = arms[:, 1].sum()
    close(arms[:, 0].sum(), 1-result, "unconditional failure mass")
    check(0. < result < 1., "support")
    return result


def log_pair(qp, qm, delta, x):
    close(qp+qm, 2*q0, "pair centre")
    for z in (2.**-20, .5):
        lam = z*q0*delta/(1-z*q0)
        expected = -np.log1p(-(lam*x)**2)
        direct = -np.log1p(-z*qp)-np.log1p(-z*qm)
        close(direct, -2*np.log1p(-z*q0)+expected, "unsubtracted pair price")
        # At physical z the contrast can be much smaller than one ulp of
        # the constant. Use the measured half-difference and the exact centre.
        got = -np.log1p(-(z*(qp-qm)/(2*(1-z*q0)))**2)
        np.testing.assert_allclose(got/lam**2, expected/lam**2,
                                   rtol=2e-11, atol=2e-12,
                                   err_msg="price after division by actual gain")


def main():
    sign_flags()
    m, n = 4, 2
    rng = np.random.default_rng(413)
    xy = unit(np.outer(rng.normal(size=m), rng.normal(size=n)))
    real = unit(rng.normal(size=(m, n)))
    joint = unit(rng.normal(size=(m, n))+1j*rng.normal(size=(m, n)))
    bell = unit(np.eye(m, n))
    opposite = bell*np.array([1., -1.])
    states = [xy, real, joint, np.eye(m, n)[:, :1]*np.array([1., 0.]),
              bell, opposite]
    check(abs(np.vdot(bell, opposite)) < 1e-14, "distinct joint preparations")
    count = 0
    for indices, sigma, depth in product(
            [(0, 0, 0, 0), (0, 1, 1, 0), (3, 0, 1, 1), (2, 2, 0, 1)],
            (-1, 1), (0, 2, 5)):
        ops = [operator(m, n, indices, sigma, depth, sign) for sign in (1, -1)]
        results = []
        for state in states:
            r, s = marginal_entries(state, *indices)
            x, delta = r+sigma*s, p**(depth+3)
            qp, qm = [issue(state, op, depth) for op in ops]
            close([qp, qm], q0*np.array([1+delta*x, 1-delta*x]),
                  "joint input, local contrast")
            log_pair(qp, qm, delta, x)
            results.append((qp, qm))
            count += 1
        close(results[-1], results[-2], "orthogonal inputs with same marginals")
    print("PASS", count, "contrast pairs, real and complex joint inputs, both arms")
    print("q* =", q0, "delta =", [float(p**(k+3)) for k in (0, 2, 5)])


if __name__ == "__main__":
    main()
