"""Paired clocks in paid prefix frames. NumPy, Python 3.9+.

A common rotation acts only outside the already reached records. No
assumption that a physical task necessarily admits this intervention.
"""
import numpy as np


def mul(A, B):
    return np.einsum("ij,j...->i...", A, B)


def proj(Y):
    return mul(Y, Y.T)


def pair(A, B):
    O = np.zeros_like(A)
    return np.block([[A, O], [O, B]])


def close(x, y, name, atol=3.e-12):
    np.testing.assert_allclose(x, y, rtol=2.e-11, atol=atol, err_msg=name)


def need(test, name):
    if not test:
        raise AssertionError(name)


def rotation(x, y, angle):
    return (np.eye(len(x)) + (np.cos(angle)-1)*(np.outer(x, x)+np.outer(y, y))
            + np.sin(angle)*(np.outer(y, x)-np.outer(x, y)))


def prices(P, seam, z):
    # Every trace is divided by z. No hidden directions are discarded.
    I = np.eye(len(seam))
    out = []
    for A, R in zip(P, P[1:]+[seam]):
        F = mul(A, mul(I-R, A))
        out.append(-np.log1p(-z*np.linalg.eigvalsh(F)).sum()/z)
    return np.array(out)


def frame(n, rng):
    # Each old name has live and settled first responses, each retaining
    # a final bit. The final columns span the physically reached shell.
    d = 4*n+3
    I = np.eye(d)
    f = np.sqrt(np.array([.38, .62]))
    L = np.kron(np.eye(n), np.r_[f, 0., 0.]).T
    D = np.kron(np.eye(n), np.r_[0., 0., f]).T
    L = np.pad(L, ((0, 3), (0, 0)))
    D = np.pad(D, ((0, 3), (0, 0)))
    q = np.linspace(.13, .71, n)
    W = L*np.sqrt(1-q) + D*np.sqrt(q)
    V = -L*np.sqrt(q) + D*np.sqrt(1-q)
    j = np.sqrt(np.arange(1., n+1))
    j = mul(W, j/np.linalg.norm(j))
    J = np.outer(j, j)
    # The monodromy sends a reserved predecessor to the root.
    M = rotation(I[-1], j, np.pi/2)
    seam = mul(M.T, mul(J, M))
    E = [J]+[proj(W)]*3+[proj(L)]*2+[0*J]*3
    G = E[:4]+[proj(L)+proj(D)]*2+[proj(I[:, :-3])]*3
    close(mul(seam, G[-1]), 0., "reserved predecessor")
    for first, last in zip(G, G[1:]):
        close(mul(first, last), first, "nested history")
    # Full copier. A rank increase at s=1, deciding step m=3.
    P = [B.copy() for B in E]
    P[2] += proj(V)
    P[3] += proj(V)
    # Additional clock with unrestricted hidden orientations.
    Q = [J]
    for g, e in zip(G[1:], E[1:]):
        A = mul(I-g, rng.normal(size=(d, 2)))
        q0 = np.linalg.qr(A)[0]
        close(mul(g, q0), 0., "hidden orthogonality")
        Q.append(e+proj(q0))
    return E, G, P, Q, seam, W, V, q


def delay(length):
    # Both CX^2 and the five-step KH8 are identity on every input.
    word = []
    if length % 2:
        word.extend([(0, 1), (1, 2), (0, 1), (1, 2), (0, 2)])
    word.extend([(0, 1)]*(length-len(word)))
    need(len(word) == length, "delay length")
    for x in range(8):
        y = x
        for i, j in word:
            y ^= ((y >> i) & 1) << j
        need(x == y, "delay identities")
    return len(word)


def vacant(P, s):
    R = P[s+1]
    # The eigenvalue 1 of R-P singles out the intersection.
    eig, vec = np.linalg.eigh(R-P[s])
    close(eig[-1], 1., "one new incoming address")
    return vec[:, -1]

def compare(E, G, P, seam, x, s, m, z, short_test=False):
    # Carry the root through every paid delay slot. After M the root in
    # prefix coordinates is seam, not P[0]. Include both orderings.
    a, b = delay(6+max(s-m, 0)), delay(6+max(m-s, 0))

    def padded(seq):
        A = [E[0]]*a+seq+[seam]*b
        B = [E[0]]*b+seq+[seam]*a
        return [pair(v, w) for v, w in zip(A, B)]

    both = padded(P)
    shell = padded(G)
    last = pair(seam, seam)
    t = m+a
    need(t == s+b, "alignment")
    y = vacant(P, s)
    X = np.r_[x, np.zeros_like(x)]
    Y = np.r_[np.zeros_like(y), y]
    close(mul(both[t], X), X, "actual hidden input")
    close(mul(both[t], Y), 0., "vacant axis")
    close(mul(both[t+1], Y), Y, "new live axis")
    I = np.eye(len(X))
    F = mul(both[t], mul(I-both[t+1], both[t]))
    gain = np.dot(X, np.linalg.solve(I-z*F, mul(F, X)))
    old = prices(both, last, z)
    close(old.sum(), 2*prices(P, seam, z).sum(), "two copies with all delays")
    for angle in (.04, -.04, .4, np.pi/2):
        O = rotation(X, Y, angle)
        path = [mul(O, mul(B, O.T)) if k <= t else B for k, B in enumerate(both)]
        for p0, p1, g in zip(both, path, shell):
            close(mul(p1, g), mul(p0, g), "same old live and closed responses")
        close(path[0], both[0], "unchanged double root")
        new = prices(path, last, z)
        close(np.delete(new, t), np.delete(old, t), "one changed edge")
        delta = -np.log1p(z*np.sin(angle)**2*gain)/z
        close(new[t]-old[t], delta, "exact determinant change")
        if gain > .01:
            need(new.sum() < old.sum(), "strict descent through a stationary point")
        if short_test and angle == .4:
            # Rotating just the last slot can spoil the previous edge.
            short = list(both)
            short[t] = path[t]
            need(prices(short, last, z)[t-1] > old[t-1]+.01,
                 "preceding cuts must move together")
    return gain

def unmixed(E, G, P, seam, z):
    # An alternative first-variation check for the unmixed edges.
    # K=[R,X] is skew. Use its orthogonal Cayley path, tangent K.
    I = np.eye(len(seam))
    base = prices(P, seam, z)
    defects = []
    for t in (0, 1, 2, 4, 5, 6, 7, 8):
        R = (P[1:]+[seam])[t]
        X = P[t]-E[t]
        close(mul(G[t], R), mul(R, G[t]), "shell reduces the receiver")
        K = mul(R, X)-mul(X, R)
        close(mul(K, G[t]), 0., "older records fixed")
        C = mul(X, mul(I-R, X))
        delta = C-mul(C, C)
        eps = np.trace(delta)
        defects.append(eps)
        close(np.sum(K*K), 2*eps, "commutator")
        slope = -2*np.trace(np.linalg.solve(I-z*C, delta))
        need(slope <= -2*eps+1.e-12, "one-sided slope")
        estimates = []
        h = 2.e-5
        for sign in (-1, 1):
            A = sign*h*K/2
            O = np.linalg.solve(I-A, I+A)
            path = [mul(O, mul(B, O.T)) if k <= t else B for k, B in enumerate(P)]
            close(path[0], P[0], "seam receiver fixed")
            for p0, p1, g in zip(P, path, G):
                close(mul(p1, g), mul(p0, g), "all required columns")
            result = prices(path, seam, z)
            close(np.delete(result, t), np.delete(base, t), "other edges invariant")
            estimates.append(result[t])
        close((estimates[1]-estimates[0])/(2*h), slope, "directional derivative", 2.e-8)
    return max(defects)


def run(n, rng):
    E, G, P, Q, seam, W, V, q = frame(n, rng)
    for z in (2.**-20, .21):
        # The isolated copying solution is already a fixed-rank minimum.
        close(prices(P, seam, z)[3], -n*np.log1p(-z)/z, "rank-floor minimum")
        close(unmixed(E, G, E, seam, z), 0., "minimal section")
        close(unmixed(E, G, P, seam, z), 0., "copier outside decision")
        defect = unmixed(E, G, Q, seam, z)
        need(defect > .01, "nontrivial hidden slopes")
        x = V[:, 0]
        gain = compare(E, G, P, seam, x, 1, 3, z, True)
        close(gain, (1-q[0])/(1-z), "loss on copied direction")
        # A nonempty hidden copy can pass locally if it is carried.
        B = [M.copy() for M in P]
        reserve = np.eye(len(seam))[-2]
        for k in (2, 3, 4, 5):
            B[k] = E[k]+np.outer(reserve, reserve)
        close(compare(E, G, B, seam, reserve, 1, 3, z), 0., "carried hidden axis")
        need(compare(E, G, B, seam, reserve, 1, 5, z) > .9, "later loss")
        # Growth from a truly registered fork on the other line.
        if n > 1:
            close(compare(E, G, P, seam, x, 0, 3, z), gain, "old fork")
        for t in range(1, len(Q)):
            _, hidden = np.linalg.eigh(Q[t]-E[t])
            compare(E, G, Q, seam, hidden[:, -1], 0, t, z)
        # Tilt the seam into the reached shell. Paired rotations still work.
        y = W[:, 0]+reserve
        tilted = np.outer(y, y)/2
        compare(E, G, Q, tilted, hidden[:, -1], 0, len(Q)-1, z)
        B[6] = E[6]+proj(np.eye(len(seam))[:, -3:])
        compare(E, G, B, seam, reserve, 5, 3, z)
        print("addresses=%d z=%.8g max hidden defect=%.6g copied gain/z=%.6g" %
              (n, z, defect, gain))


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    for count in (1, 3, 5):
        run(count, rng)
    print("PASS  prefix rotations, seam, independent delays, displaced copies")
