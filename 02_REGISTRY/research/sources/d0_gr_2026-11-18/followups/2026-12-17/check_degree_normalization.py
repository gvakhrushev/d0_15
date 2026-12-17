"""Recover a candidate metric from raw signed prices and test it.

Same three ZC12c layers as check_return_saturation after W*W cancels.
One copy of the passive Spin factor. No input frame or calibrated output
is passed to balance(). Balancing alone is not the isometry test.
"""
import numpy as np
from check_return_saturation import clock, check


p = (np.sqrt(5.)-1)/2


def close(x, y, label):
    np.testing.assert_allclose(x, y, atol=3e-12, rtol=3e-12, err_msg=label)


def mul(a, b):
    return np.einsum("ij,jk->ik", a, b)


def raw_prices(m):
    # Index (phase, pair number, total bit parity) in the original order.
    size = 6*m
    raw = np.zeros((size, size))
    phase = np.arange(size)//(2*m)
    parity = np.arange(size) % 2
    info = 2 + (parity ^ (phase == 1))
    for i in range(size):
        t, j, b = phase[i], (i//2) % m, parity[i]
        if t == 2:
            raw[2*((j+1) % m)+b, i] = p**(-info[i])
            continue
        for bit in (0, 1):
            h = (t+1)*2*m + 2*j + bit
            twice = 1 + int(b != bit) + info[i] + info[h]
            check(twice > 0 and twice % 2 == 0, "positive integer gross work")
            sign = 1 if bit == b else (bit-b)*(-1 if t == 1 and j else 1)
            raw[h, i] = sign*p**(twice//2-info[i]-info[h])
    return raw, p**(-info)


def reference(m):
    # Independent normalized entries over Z[sqrt(p)] from the exact checker.
    out = np.zeros((6*m, 6*m))
    for i, col in enumerate(clock(m)):
        for j, a in col.items():
            out[j, i] = sum(value*np.sqrt(p)**k for k, value in enumerate(a))
    return out


def normalize(A, d):
    return A/np.sqrt(np.outer(d, d))


def balance(A):
    # Minimize sum_e |A_e|^2 exp(-x_i-x_j) + 2 sum_i x_i.
    # A null vector of the unsigned incidence changes d, never L.
    i, j = np.nonzero(A)
    identity = np.eye(len(A))
    incidence = identity[i]+identity[j]
    x = np.zeros(len(A))
    for _ in range(40):
        squared = A[i, j]**2*np.exp(-x[i]-x[j])
        gradient = 2-np.einsum("ei,e->i", incidence, squared)
        if max(abs(gradient)) < 5e-14:
            d = np.exp(x)
            return d, normalize(A, d)
        hessian = mul(incidence.T, squared[:, None]*incidence)
        x -= np.linalg.lstsq(hessian, gradient, rcond=1e-12)[0]
    raise ArithmeticError("candidate metric did not converge")


def isometry(A, d):
    close(mul(A.T, A/d[:, None]), np.diag(d), "A* D^-1 A = D")


def gap(A, d):
    L = normalize(A, d)
    sign, logdet = np.linalg.slogdet(A)
    check(sign != 0, "nonsingular raw prices")
    value = np.sum(L**2) + 2*np.log(d).sum() - len(A) - 2*logdet
    sv = np.linalg.svd(L, compute_uv=False)
    close(value, sum(sv**2-1-2*np.log(sv)), "determinant gap")
    check(value >= sum((sv-1)**2)-1e-11, "distance to a unitary")
    return value


def verify(m):
    A, frame = raw_prices(m)
    d, L = balance(A)
    I = np.eye(len(A))
    isometry(A, frame)
    isometry(A, d)
    close(gap(A, d), 0., "attained determinant lower bound")
    perturbed = d*np.exp(np.linspace(-.2, .3, len(A)))
    midpoint = np.sqrt(d*perturbed)
    difference = gap(A, d)+gap(A, perturbed)-2*gap(A, midpoint)
    close(difference, np.sum((L-normalize(A, perturbed))**2), "midpoint identity")
    close(L, reference(m), "same paid clock from the raw matrix")
    close(mul(L.T, L), I, "unconditional norm")
    n = 3*m
    turn = I
    for _ in range(n):
        turn = mul(L, turn)
    close(turn[0, 0]**2, p**6, "first return")
    first = mul(turn, turn)[0, 0]-turn[0, 0]**2
    close(first**2, (1-p**6)**2, "second first hit after a miss")

    # Signed row degrees would require L sqrt(d) = sqrt(d).
    close(mul((turn-I).T, turn-I), 2*(1-p**3)*I, "no +1 eigenvalue")
    check(np.max(abs(A.sum(axis=1)-d)) > .1, "signed row degree rejected")
    # Absolute row degrees would require |L| sqrt(d) = sqrt(d), yet
    # every mixed row contributes strictly positive cross terms.
    u = np.sqrt(d)
    image = np.einsum("ij,j->i", abs(L), u)
    cross = image**2 - np.einsum("ij,j->i", L**2, d)
    check(min(cross) > -1e-11 and max(cross) > .1, "strict mixing excess")
    close(sum(image**2)-sum(d), sum(cross), "absolute degree obstruction")
    wrong = normalize(A, abs(A).sum(axis=1))
    check(np.max(abs(mul(wrong.T, wrong)-I)) > .1, "absolute row degree fails")

    rows, cols = np.nonzero(A)
    nullity = len(A)-np.linalg.matrix_rank(I[rows]+I[cols])
    check(nullity == int(m % 2 == 0), "odd/even clock support")
    if nullity:
        # The 3m groups (pair,phase) alternate across each arrow.
        index = np.arange(len(A))
        color = (-1.)**(3*((index//2) % m) + index//(2*m))
        other = d*p**color
        check(max(abs(other-d)) > .1, "two distinct positive metrics")
        isometry(A, other)
        close(other[rows]*other[cols], d[rows]*d[cols], "edge products unique")
        close(normalize(A, other), L, "unchanged normalized operator")
    else:
        close(d, frame, "unique metric on odd cycle")

    # Corrupt one orientation or add one unit of gross price. Balancing
    # still fixes the trace but neither matrix admits a unitary scaling.
    for factor in (-1., p):
        bad = A.copy()
        bad[2*m, 0] *= factor
        bad_d, V = balance(bad)
        check(gap(bad, bad_d) > 1e-5, "strict gap at the minimum")
        close(np.sum(V**2), len(A), "balanced trace")
        check(np.max(abs(mul(V.T, V)-I)) > .01, "coherent defect detected")
    print(f"m={m}: {len(A)} axes, metric nullity {nullity}, both hits and controls passed")


if __name__ == "__main__":
    # No permutation contains the loop at 0. The infimum is zero as
    # d=(t,1/t) tends to infinity, but row orthogonality fails at every t.
    missing = np.array([[1., 1.], [1., 0.]])
    for t in (1., 10., 1000.):
        close(gap(missing, np.array([t, 1/t])), 1/t**2, "unattained infimum")
    for pairs in (1, 2, 4):
        verify(pairs)
