"""Finite tests with unknown encodings and both real and complex payloads."""
from math import sqrt

import numpy as np

from check_tag_coverage import adj, close, frame, gram, mat, need, norm2, p, pro, tr

rng = np.random.default_rng(54129932)


def mixed(X):
    return tr(X)**2 - norm2(X)


def anonymous(P, C, w):
    """The readout retains its environment inside each exchanged payload."""
    R = round(tr(P))
    d, k = len(P), len(C)
    I = np.eye(d)
    close(sum(gram(c) for c in C), I, "no missing outputs")
    mu = min(np.linalg.eigvalsh(w))
    Y = mat(P, w, P)
    parts = [mat(c, Y, adj(c)) for c in C]
    close(sum(map(tr, parts)), tr(Y), "all accepted mass used")
    err = 2*p**3 * sum(map(mixed, parts))
    need(err >= 2*p**3 * mu**2 * R*(R-k)/k - 1.e-13, "anonymous lower bound")
    # Direct exchange of the complete output of each decoder.
    direct = 0.
    for x in parts:
        b = len(x)
        swap = np.eye(b*b).reshape(b, b, b, b).transpose(1, 0, 2, 3).reshape(b*b, b*b)
        amp = sqrt(p)*p*(swap-np.eye(b*b))
        direct += tr(mat(amp, np.kron(x, x), adj(amp)))
    close(direct, err, "independent mixed outputs")
    return err


def probe(d, k, cplx):
    V = frame(d, cplx)
    E = pro(V[:, :k])
    I = np.eye(d)
    F = I-E
    W = frame(d, cplx)
    weights = rng.uniform(.02, 1., d)
    weights /= sum(weights)
    full = mat(W, np.diag(weights), adj(W))
    mu = min(weights)
    decoder = frame(k*d, cplx)[:, :d].reshape(k, d, d)
    for r in range(k, d+1):
        Q = pro(frame(d, cplx)[:, :r])
        e = anonymous(Q, decoder, full)
        if r > k:
            need(e > 1.e-8, "extra axis exposed with a nonuniform unknown source")
        anonymous(Q, decoder, I/d)
        # The first address of header 0 receives all unused addresses.
        G = F+pro(V[:, :1])
        Y = mat(Q, full, Q)
        A, B = (mat(out, Y, out) for out in (G, F))
        err = 2*p**3*(p**2*mixed(A)+p**4*mixed(B)+2*p**3*tr(A)*tr(B))
        L = tr(mat(Q, F))
        need(err >= 4*p**6 * mu**2 * L-1.e-13, "unseen direction or changed position")
        need(norm2(Q-E) <= 2*L + 1.e-12 and tr(mat(Q, G)) > 1-1.e-12,
             "only the old lower rank is used")
    # All true live inputs are read exactly by this decoder.
    sharp = [pro(V[:, j:j+1]) + (F if j == 0 else np.zeros_like(F)) for j in range(k)]
    close(anonymous(E, sharp, full), 0., "matching payloads")
    # With a uniform source the lower bound is saturated at equal
    # ranks per label, for both effective and excess sectors.
    if d % k == 0:
        equal = [pro(V[:, j::k]) for j in range(k)]
        close(anonymous(I, equal, I/d), 2*p**3*(d-k)/(d*k), "sharp bound")


def excluded():
    I = np.eye(4)
    P = np.diag([1., 1., 0., 0.])
    only_one = np.diag([1., 0., 0., 0.])
    close(anonymous(P, [I], only_one), 0., "rank deficient preparation")
    need(anonymous(P, [I], I/4) > .05, "exposed output")
    # Full-rank marginals, perfectly correlated draws.
    v0 = np.kron(I[0], I[0])
    v1 = np.kron(I[1], I[1])
    correlated = .5*(np.outer(v0, v0)+np.outer(v1, v1))
    swap = np.eye(16).reshape(4, 4, 4, 4).transpose(1, 0, 2, 3).reshape(16, 16)
    close(tr(mat(np.eye(16)-swap, correlated)), 0., "not independent")
    # Orthogonal projective release on the routing line. Preservation
    # in the label basis leaves two independent values possible.
    Q0 = I[:2, :2]
    Q1 = np.diag([1., 0.])
    gate = np.block([[Q0, np.zeros_like(Q0)], [np.zeros_like(Q0), Q1]])
    v = np.kron(np.array([[sqrt(p)], [p]]), np.eye(2))
    t = np.kron(np.array([[-p], [sqrt(p)]]), np.eye(2))
    close(mat(adj(t), gate, v), sqrt(p)*p*(Q1-Q0), "golden question fixes equality")
    need(norm2(mat(adj(t), gate, v)) > .2, "different settings detected")


if __name__ == "__main__":
    runs = 0
    for complex_data in (False, True):
        for d in range(2, 8):
            for k in range(1, d):
                probe(d, k, complex_data)
                runs += d-k+1
    excluded()
    print(runs, "real or complex support checks, full-payload exchange and sharp bound OK")
    print("unexposed, correlated and different-route controls OK")
