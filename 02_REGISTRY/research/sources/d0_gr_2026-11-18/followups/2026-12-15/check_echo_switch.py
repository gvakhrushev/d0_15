"""Four settings of HY2–4. The paid missing harmonic is an input test."""
from itertools import product
from math import sqrt
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "d0_native_execution_domain_2026-10-24"))
import native_execution as native


p = float(native.P)
rng = np.random.default_rng(334)
settings = list(product((0, 1), repeat=2))
sigma, tau = (-1)**np.array(settings).T
norm = np.linalg.norm


def need(test, message):
    if not test:
        raise ValueError(message)


def close(x, y, message):
    need(np.allclose(x, y, rtol=1.e-12, atol=1.e-12), message)


def random_unit(shape):
    z = rng.normal(size=shape)+1j*rng.normal(size=shape)
    return z/norm(z)


def switches(split):
    # Native order x, t (fresh), d, y, Spin. U_v(t) adds the phase vt
    # when the marked sector is x=0. The same slot is U_0(t) for x=1.
    bare = native.Execution(6, (), (), (), native.G_CX_SOURCE_I, 2, (4, 5))

    def matrix(op, *wires):
        return np.array(native.gate_matrix(bare, native.Gate(op, wires)), dtype=float)

    S = matrix("SourceI", 2, 4, 5)
    B, T, D = (matrix("CX", i, j) for i, j in ((0, 2), (1, 2), (2, 3)))

    def U(bit, control):
        return ([S,S,control,S,S,control,D,D] if bit else
                [S,S,control,D,D,control,S,S])

    V = [[S,S,D,T,S,S,D,B]*2, [S,S,S,T,S,D,D,B]*2]
    x, t = np.arange(64)//32, np.arange(64)//16 % 2
    # Include later coherent recombination in the tested visible inverse.
    body = [matrix("G", 1), matrix("CX", 1, 3), matrix("G", 0), S]
    words = []
    for u, v in settings:
        gate = np.eye(64)
        for stage in U(u, B)+V[v]+U(v*(1-split), T):
            gate = np.einsum("ij,jk->ik", stage, gate)
        expected = (-1)**(u*x+v*t*(x == split))
        need(np.array_equal(gate, np.diag(expected)), "HY2–4 on every column")
        for stage in body:
            gate = np.einsum("ij,jk->ik", stage, gate)
        words.append(gate)
    return np.stack(words)


def coeff(sign, values):
    return np.einsum("s,s...->...", sign/4, values)


def check_echo(gates, psi, F, W, missing, m):
    restored = np.einsum("sji,sjh->sih", gates, W)
    h = np.einsum("i,sih->sh", psi.conj(), restored)
    E = W-F[:, :, None]*h[:, None, :]
    n = norm(W, axis=(1, 2))
    need(min(n) > 0, "nonempty settings")
    M = max(n)
    e = max(norm(E, axis=(1, 2))/n)
    close(norm(h, axis=1)**2+norm(E, axis=(1, 2))**2, n*n, "two echo outcomes")
    delta = norm(coeff(missing, W))/M
    # Orthogonal sectors of F determine the Walsh modes of the receipt h.
    modes = [sigma, sigma*tau, tau]
    weights = np.array([norm(coeff(missing*s, F))**2 for s in modes])
    close(weights[:2], [m*p*p, m*p], "fresh split weights")
    close(weights[2], 1-m, "unsplit weight")
    defect = coeff(missing, W-E)
    close(sum(w*norm(coeff(s, h))**2 for w, s in zip(weights, modes)),
          norm(defect)**2, "missing harmonic identity")
    need(norm(defect) <= M*(delta+e+1.e-12), "two error sources")
    bound = 2*(delta+e)/sqrt(m*p**3)
    gap = 1-sqrt(max(0., 1-e*e))
    for i in (0, 1):
        need(norm(h[i]-h[i+2])/M <= bound+1.e-12, "receipt at fixed v")
        need(abs(n[i]-n[i+2])/M <= bound+gap+1.e-12, "relative norm at fixed v")
    if m < 1:
        all_pairs = 2*(delta+e)*sqrt(sum(sorted(1/weights)[-2:]))+gap
        need(1-min(n)/M <= all_pairs+1.e-12, "relative norm on all four settings")
        if all_pairs < 1:
            need(abs(np.log(n[0]/n[2])) <= -np.log1p(-all_pairs)+1.e-12, "log ratio")
    return e, delta, n


def run(split, m, gates):
    fresh = np.array([sqrt(p), p])
    parent = np.stack([sqrt(m if b == split else 1-m)*random_unit(16) for b in (0, 1)])
    psi = np.einsum("xi,t->xti", parent, fresh).ravel()
    F = np.einsum("sij,j->si", gates, psi)
    missing = tau if split else sigma*tau
    close(coeff(missing, F), 0., "missing native mode")
    ideal = F[:, :, None]*random_unit(5)
    e, delta, _ = check_echo(gates, psi, F, ideal, missing, m)
    close([e, delta], 0., "exact four settings")

    # Arbitrary complex visible-hidden path sums in all three allowed modes.
    noise = random_unit(ideal.shape)
    direction = missing[:, None, None]
    leak = direction*coeff(missing, noise)
    for error in (0., .02):
        W = ideal+.01*(noise-leak)+error*leak
        e, delta, _ = check_echo(gates, psi, F, W, missing, m)
        need(.001 < e < .02, "nonzero rejection")
        need(delta > .001 if error else delta < 1.e-12, "controlled leakage")

    # Reciprocal sector weights saturate the leakage bound for v=0.
    # With only the two u signs at v=0, both echoes are perfect.
    drift_u = sigma*(p+p*p*tau)
    hostile = ideal*(1+.25*drift_u[:, None, None])
    base, signed = (hostile[0]+hostile[2])/2, (hostile[0]-hostile[2])/2
    close(hostile[::2], base+sigma[::2, None, None]*signed, "two-sign expansion")
    e, delta, n = check_echo(gates, psi, F, hostile, missing, m)
    close([e, n[0]/n[2]], [0., 5/3], "two signs cannot fix the scale")
    close((n[0]-n[2])/max(n), 2*delta/sqrt(m*p**3), "sharp leakage cost")
    if m == 1:
        drift = ideal*(1+.25*tau[:, None, None])
        e, delta, n = check_echo(gates, psi, F, drift, missing, m)
        close([e, delta, n[0]/n[1]], [0., 0., 5/3], "no comparison across v")


if __name__ == "__main__":
    for split_bit in (0, 1):
        matrices = switches(split_bit)
        for mass in (.5, .806, .936, 1.):
            run(split_bit, mass, matrices)
    print("HY2–4 echo: both splits, relative norms, leakage and two-sign controls verified")
