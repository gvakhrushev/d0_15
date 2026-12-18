"""One internal clock on a tensor product. All flags are retained.
Check an arbitrary order difference against a single success amplitude.
"""
import numpy as np
from itertools import product


p = (np.sqrt(5)-1)/2
a = np.sqrt(p)
G = np.array([[a, -p], [p, a]])
rng = np.random.default_rng(782585)


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def mat(m, n):
    return np.linalg.qr(rng.normal(size=(m, n)))[0]


def address(m):
    old = np.array([1.])
    for _ in range(m):
        old = np.kron(old, G[:, 0])
    need(abs(old@old-1) < 1.e-13, "actual clock norm")
    return old


def unique():
    # n variables are the response to the n possible waiting histories.
    # Local complement of one address bit is enough to force rank one.
    for m in range(1, 8):
        n = 2**m
        x = address(m)
        t = x*x[::-1]
        need(np.max(abs(t-(p*a)**m)) < 1.e-14, "all internal contributions")
        E = np.eye(n)
        D = np.vstack([E-E[np.arange(n) ^ (1 << j)] for j in range(m)])
        need(np.linalg.matrix_rank(D) == n-1 and np.max(abs(D@t)) < 1.e-14,
             "translation law")
        need(abs(D@(x*x)).max() > .01, "no complement")
        # Reciprocity of the two presentations fixes the common coefficient.
        need(abs(t.sum()-(2*p*a)**m) < 1.e-14, "actual gain")


def one():
    T = .61*mat(4, 4)@np.diag([1, .81, .53, .42])@mat(4, 4)
    A = np.kron(T, T)
    I = np.eye(16)
    F = I-A.T@A
    M = rng.normal(size=(4, 4))
    desired = np.linalg.inv(T)@M@np.linalg.inv(T).T
    for m in (1, 3, 6, 9, 13):
        n = 2**m
        x = address(m)
        # The same single index controls both arguments even though
        # the wait operator is not a product of the two waits.
        power, amp = I, np.zeros_like(I)
        diag = np.zeros_like(I)
        B, C = np.eye(4), np.eye(4)-T.T@T
        for k in range(n):
            amp += x[k]*x[n-1-k]*(A@power)
            diag += np.kron(T@B, T@B)
            power, B = power@F, B@C
        norm = (p*a)**m
        need(abs(A.T@amp/norm+power-I).max() < 5.e-13, "one clock tail")
        # Sum all sixteen pairings under the common reference.
        measured = (M.ravel()@amp/norm).reshape(4, 4)
        need(abs(measured.ravel()-desired.ravel()@(I-power)).max() < 1.e-11,
             "contraction orientation")
        need(np.linalg.norm(M.ravel()@diag-measured.ravel()) > .01,
             "one joint test differs from common individual deadlines")
        if m == 13:
            need(np.linalg.norm(measured-desired) < 1.e-9, "one clock convergence")
        print("N", n, "gain", norm, "residual", np.linalg.norm(measured-desired))


def all_ports():
    # Independently retain every success AND failure column on the
    # address register. A full N-control dilation is used only here.
    T = mat(6, 4)[:4]
    A = np.kron(T, T)
    H = np.eye(16)
    F = H-A.T@A
    m = 4
    n = 2**m
    x = address(m)
    U = G
    for _ in range(m-1):
        U = np.kron(U, G)
    v = mat(16, 1)
    success, failed = [], []
    for k in range(n):
        Z = A@np.linalg.matrix_power(F, k)
        t, w = np.linalg.eigh(H-Z.T@Z)
        need(min(t) > -1.e-14, "contraction")
        success.append((Z@v).ravel())
        failed.append(((w*np.sqrt(np.maximum(0, t)))@w.T@v).ravel())
    full = U.T@(x[:, None]*np.column_stack((success, failed)))[::-1]
    need(abs(np.linalg.norm(full)-1) < 2.e-14, "all nonzero and zero ports")
    expect = (a*p)**m*np.sum(success, axis=0)
    need(abs(full[0, :16]-expect).max() < 1.e-14, "successful overlap")
    need(np.linalg.norm(full[1:]) > .2 and np.linalg.norm(full[0, 16:]) > .2,
         "detect missing failure spaces")
    # One nonzero terminal comparison fails if the address leaks a copy.
    leak = x*x[::-1]
    need(abs(np.linalg.norm(leak[:, None]*success)-np.linalg.norm(expect)) > .001,
         "which-wait leak")
    e = np.eye(4)
    for i, j in product(range(4), repeat=2):
        V = np.kron(e[i], e[j])
        need(np.argmax(V) == i*4+j, "terminal ordering")


if __name__ == "__main__":
    unique()
    all_ports()
    one()
    print("PASS one internal clock, flag norm, coherent gain, missing-order control")
