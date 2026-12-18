"""Two raw frame inputs and different stopping times on the same U, U* word.

Simulate every output column for the held flags, the two open orders and
the final two golden bits. Use ideal controlled route matrices, not a gate
synthesis or a claim of physical cut selection.
"""
from itertools import product
import numpy as np


p = (np.sqrt(5)-1)/2
a = np.sqrt(p)
theta = np.arcsin(p)
G = np.array([[a, -p], [p, a]])
m = 10
lam = np.sin(4*m*theta)
# Input P is the first four coordinates of an eight-dimensional space, Q the last.
P = np.arange(8) < 4
Q = ~P


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def unitary(rng, d, complex_data):
    z = rng.normal(size=(d, d))
    if complex_data:
        z = z + 1j*rng.normal(size=(d, d))
    return np.linalg.qr(z)[0]


def flag(x, live, bad):
    # The mask is conjugation by CX. Outside the live interval its action
    # on the fresh target must be independent of the state of the port.
    u = int(live)
    v = bad.astype(int)
    exponent = m*(3+(-1)**u+(-1)**v-(-1)**(u ^ v))
    need(np.array_equal(exponent, 4*m*(1-u*v)), "flag mask")
    z = exponent*theta
    return np.concatenate((x*np.cos(z), x*np.sin(z)))


def prepare(U, n, k, mu):
    # Row vectors store amplitudes, not bras. Flag histories are row indices.
    x = np.eye(8)[mu:mu+1]
    for j in range(n-1):
        x = flag(np.einsum("ab,ib->ia", U, x), j < k, Q)
        x = flag(np.einsum("ab,ib->ia", U.conj().T, x), j < k, ~P)
    x = np.einsum("ab,ib->ia", U, x)
    need(abs(np.sum(abs(x)**2)-1) < 2.e-13, "full arm norm")
    return x


def read_angle(n):
    # Success selects all flags, Q and inner arm 1. Expand its Walsh
    # indicator, including the two signed masks for d0 and d1.
    size = 1 << (2*n)
    pulses = {2: 55, 4: 28, 8: 43}[n]
    coeff = pulses*np.array([(-1)**i.bit_count() for i in range(size)])
    step = 1
    while step < size:
        pairs = coeff.reshape(-1, 2, step)
        x, y = pairs[:, 0].copy(), pairs[:, 1].copy()
        pairs[:, 0], pairs[:, 1] = x+y, x-y
        step *= 2
    need(not coeff[:-1].any() and coeff[-1] == size*pulses, "read mask")
    t = 2*coeff[-1]*theta
    need(np.sin(2*t) > .99, "read gain")
    return t


def terminal(left, right, r, s, t, expected):
    # Last axes are Q, inner arm and the four data coordinates.
    X = np.zeros((len(left), 2, 2, 4), dtype=left.dtype)
    X[:, :, 1] = left.reshape(-1, 2, 4)
    Y = np.zeros_like(X)
    Y[:, 0, 0] = right[:, :4]
    # G, s on 0 and r on 1, G^t. Leave both full route outputs.
    Y[:, 1] = np.einsum("ij,fjd->fid", G.T, np.stack(
        (a*(right[:, 4:]@s.T), p*(right[:, 4:]@r.T)), axis=1))
    X, Y = X.reshape(-1, 4), Y.reshape(-1, 4)
    need(abs(np.sum(abs(Y)**2)-1) < 2.e-13, "both inner outcomes")
    marked = np.sum(X[-1].conj()*Y[-1])
    need(abs(marked-expected) < 2.e-13, "marked overlap including phase")
    q = norm = 0.
    for d0, d1 in product((0, 1), repeat=2):
        mass = p**(2+d0+d1)
        # Every unmarked sector sees the identity on the outer arm.
        turn = np.zeros((len(X), 1))
        turn[-1] = ((-1)**d1-(-1)**d0)*t/2
        c, b = np.cos(turn), np.sin(turn)
        out = (c*a*X-b*p*Y, b*a*X+c*p*Y)
        probs = [np.sum(abs(z)**2) for z in out]
        need(abs(sum(probs)-1) < 3.e-13, "terminal pair")
        norm += mass*sum(probs)
        q += mass*probs[d0]  # b XOR d0 = 0
    rho = 2*p**3*a*p*np.sin(2*t)
    ideal = p**2+p**4+rho*expected.real
    need(abs(norm-1) < 3.e-13 and abs(q-ideal) < 3.e-13, "terminal law")
    unmasked = p**2+p**4+rho*np.sum(X.conj()*Y).real
    return abs(unmasked-q), q-(p**2+p**4)


def test():
    rng = np.random.default_rng(112348)
    for complex_data in (False, True):
        U = unitary(rng, 8, complex_data)
        r, s = (unitary(rng, 4, complex_data) for _ in range(2))
        e = U[4:, :4]
        F = np.eye(4)-e.conj().T@e
        need(np.all((0 < np.linalg.eigvalsh(F)) & (np.linalg.eigvalsh(F) < 1)),
             "strict regular frame")
        for n in (2, 4, 8):
            t = read_angle(n)
            need(lam > 1-1/(8*n), "uniform attenuation")
            raw = [e@np.linalg.matrix_power(F, k) for k in range(n)]
            target = np.linalg.solve(e.conj().T, np.eye(4)-np.linalg.matrix_power(F, n))
            need(np.max(abs(sum(raw)-target)) < 4.e-14, "finite inverse")
            arms = [[prepare(U, n, k, j) for k in range(n)] for j in (0, 1)]
            for j in (0, 1):
                for k, x in enumerate(arms[j]):
                    need(np.max(abs(x[-1, 4:]-lam**(2*n-2)*raw[k][:, j])) < 5.e-14,
                         "fixed schedule or masked stop")
            worst = signal = phase = signed_sum = 0.
            for k, l in product(range(n), repeat=2):
                u, v = raw[k][:, 0], raw[l][:, 1]
                expected = lam**(4*n-4)*a*p*(u.conj()@(r-s)@v)
                bad, delta = terminal(arms[0][k], arms[1][l], r, s, t, expected)
                worst, signal = max(worst, bad), max(signal, abs(delta))
                signed_sum += delta
                phase = max(phase, abs(expected.imag))
            scale = 2*p**3*(a*p)**2*np.sin(2*t)*lam**(4*n-4)
            reference = target[:, 0].conj()@(r-s)@target[:, 1]
            need(abs(signed_sum-scale*reference.real) < 2.e-12, "sum and gain")
            expected = lam**(4*n-4)*a*p*(e[:, 0].conj()@(s-r)@e[:, 1])
            _, back = terminal(arms[0][0], arms[1][0], s, r, t, expected)
            _, front = terminal(arms[0][0], arms[1][0], r, s, t, -expected)
            need(abs(front+back) < 3.e-13 and abs(front) > 1.e-5, "order sign")
            need(worst > 1.e-5 and signal > 1.e-5, "undetected failure interference")
            need(not complex_data or phase > 1.e-5, "missing complex control")
            print(f"N={n}, complex={complex_data}, pairs={n*n}, "
                  f"largest signal {signal:.7g}, contaminated change {worst:.7g}")
    print("PASS fixed U, U* arms and all terminal sectors")


if __name__ == "__main__":
    test()
