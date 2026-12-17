"""Two independent attempts, one retained golden tag. NumPy, Python 3.9+.

Use the actual tensor outputs for the test. The spectator has no access to
either device. In particular P is never controlled by the tag.
"""
from itertools import product
import numpy as np


p = (np.sqrt(5.) - 1)/2
a, b = np.sqrt(p), p
G = np.array([[a, -b], [b, a]])
v, w = G.T
z = 2.**-20


def close(got, expected, message):
    np.testing.assert_allclose(got, expected, atol=4e-13, rtol=4e-12, err_msg=message)


def need(test, message):
    if not test:
        raise AssertionError(message)


def apply(A, x):
    return np.einsum("ij,j...->i...", A, x)


def phase_test():
    # One complex character of the two-spin rotation. Inverse = three calls.
    for i, j in product(range(2), repeat=2):
        need(1j**i * 1j**j * 1j**(3*(i ^ j)) == (-1)**(i*j), "CZ from X and CX")
    for outcome in range(2):
        Q = np.diag(np.eye(2)[outcome])
        q = float(v[outcome]**2)
        close(np.linalg.norm(apply(Q, v)-q*v)**2, q*(1-q), "sharp raw obstruction")


def tag(x, sign, A, E):
    """A is a success amplitude. For a possibly larger medium A = P S."""
    marked = apply(A, sign*x)
    ref = apply(A, x)
    left = np.kron(marked, ref)
    right = np.kron(ref, marked)
    B = np.dot(left, left)
    C = np.dot(left, right)
    close(B, np.dot(right, right), "identical devices")
    close(C, np.dot(x, sign*x)**2, "identity on open states")
    # D is the effect for success on both ports AND final tag v.
    K = np.stack((a*left, b*right))
    D = np.einsum("ik,jk->ij", K, K)
    wrong = []
    states = []
    for t, opposite in ((v, w), (w, v)):
        joint = np.stack((t[0]*left, t[1]*right))
        states.append(np.einsum("ik,jk->ij", joint, joint))
        wrong.append(np.linalg.norm(np.einsum("i,ij->j", opposite, joint))**2)
    close(wrong, np.full(2, 2*a*a*b*b*(B-C)), "returned wrong tag")
    close(B - np.dot(v, apply(D, v)), wrong[0], "raw one-bit test")
    close(np.sum(states[0]*states[1]), wrong[0]*(B+C), "support overlap")
    if B-C < 1.e-13:
        close(apply(D, v), B*v, "D descent")
        close(apply(D, apply(D, v)), B*B*v, "response descent")
    # Avoid E in the experiment. Check the predicted gap afterwards.
    delta = sign*x-apply(E, sign*x)
    close(wrong[0], 2*a*a*b*b*np.linalg.norm(apply(A, delta))**2, "projected gap")
    return wrong[0]


def walsh(n):
    return [np.array([(-1.)**bin(s & j).count("1") for j in range(n)]) for s in range(n)]


def spectral_test():
    # Two distinct open addresses, one closed, four outcomes each.
    # The direction mixed into the port connects different addresses.
    eye = np.eye(16)
    masks = [np.tile(row, 4) for row in walsh(4)]
    X = np.zeros((16, 3))
    for j in range(3):
        X[4*j:4*j+4, j] = np.sqrt(np.roll([.10, .15, .30, .45], j))
    X = X.T
    E = np.einsum("ki,kj->ij", X[:2], X[:2])
    shell = np.diag([1.]*12+[0.]*4)
    for h in range(3):
        # A visible old answer has the same frequency for different cuts.
        close(np.linalg.norm(X[h])**2, 1, "registered prefix")
    d = apply(shell-E-np.outer(X[2], X[2]), eye[1]+eye[6]+eye[9])
    d /= np.linalg.norm(d)
    for t in (0., .09, .65, np.pi/2):
        u = np.cos(t)*eye[12]+np.sin(t)*d
        P = E+np.outer(u, u)
        close(apply(P, P), P, "port")
        close(apply(P, X[2]), 0, "ordinary closed prefix")
        total = 0.
        for j, x in enumerate(X):
            for mask in masks:
                if j < 2:
                    total += tag(x, mask, P, E)/(2*a*a*b*b)
                else:
                    total += np.linalg.norm(apply(P, mask*x))**2
        total /= len(masks)
        prediction = sum(X[j, y]**2*np.linalg.norm(apply(P-E, eye[y]))**2
                         for j in range(3) for y in range(12))
        close(total, prediction, "Walsh average with unequal masses")
        eta = np.linalg.norm(apply(P-E, shell))**2
        close(eta, np.sin(t)**2, "extra direction")
        need(.10*eta-1.e-12 <= total <= eta+1.e-12, "weighted bound")
    # A pass on a larger carrier, without an effective projector on the visible one.
    S = np.eye(18, 16)
    u = np.r_[d*.6, .8, 0.]
    A = apply(S, E) + np.outer(u, .6*d)
    need(tag(X[0], masks[1], A, E) > .0001, "dilation can carry the extra direction")
    # If only closed support leaks, every open tag passes.
    u = apply(eye-np.outer(X[2], X[2]), eye[8])
    P = E+np.outer(u, u)/np.dot(u, u)
    close([tag(x, k, P, E) for k in masks for x in X[:2]], 0., "open controls")
    need(np.linalg.norm(apply(P, masks[1]*X[2])) > .1, "reopening independent")


def price(Ps, Us):
    ans = 0.
    I = np.eye(len(Ps[0]))
    for j, P in enumerate(Ps):
        Y = apply(I-Ps[(j+1) % len(Ps)], apply(Us[j], P))
        ans -= np.log1p(-z*np.linalg.eigvalsh(apply(Y.T, Y))).sum()
    return ans


def cost_test():
    # Terminal frame (c,b,f). The last stage is empty. Insert a reflected
    # edge pair on the working path. The whole calculation uses all columns.
    e = np.eye(8)
    bits = list(product(range(2), repeat=3))
    keep = [i for i, (c, y, f) in enumerate(bits) if c == y]
    zed = np.zeros_like(e)
    R = np.kron(np.kron(np.eye(2), G), np.eye(2))
    Us = [R, R.T, e, e, e]
    def proj(columns):
        return sum((np.outer(x, x) for x in columns), zed)
    end = proj(e[i] for i in keep)
    live = proj(np.kron(np.eye(4)[j], v) for j in (0, 3))
    # live on two match states (c,b) tensored with a pending last bit.
    def j(t):
        return -np.log1p(-z*t)
    full_prices = []
    for q in (.5, .15, .38, .73):
        x = np.sqrt([1-q, q])
        E = np.outer(x, x)
        sign = np.array([1., -1.])
        close(tag(x, sign, E, E), 0., "honest cut including zero pass")
        close(tag(x, sign, np.eye(2), E), 8*a*a*b*b*q*(1-q), "full copy")
        open_b = proj(np.kron(y, np.kron(x, v)) for y in np.eye(2))
        root = proj([np.kron(v, np.kron(x, v))])
        def cycle(B, F):
            return price([root, apply(R, apply(B, R.T)), B, F, zed], Us)
        close(cycle(open_b, live)/z, (j(q)+j(1-q)+2*j(1))/z, "one-column price")
        full_prices.append(cycle(e, end)/z)
        angle = .015
        extra = np.kron(np.array([1., 0.]), np.kron(np.array([-x[1], x[0]]), v))
        # Price change bound for a moving extra direction in a larger carrier.
        I = np.eye(9)
        u = np.r_[np.sin(angle)*extra, np.cos(angle)]
        P0, P1 = [np.pad(open_b, ((0, 1), (0, 1)))+np.outer(k, k)
                  for k in (I[8], u)]
        pad = lambda M: np.pad(M, ((0, 1), (0, 1)))
        costs = [price([pad(root), B, pad(live), np.zeros_like(I)], [I]*4)
                 for B in (P0, P1)]
        need(abs(costs[1]-costs[0]) <= 6*z/(1-z)*np.sqrt(6)*np.sin(angle), "price bound")
    close(full_prices, np.full(4, 8*j(1)/z), "same readout, constant full cost")
    print("q=.15: wrong tag for full copy %.9f, minimal 0; both give q=.15"
          % (8*a*a*b*b*.15*.85))



def edge(P, E, R, strength):
    """R is the next port already transported to the current frame."""
    I = np.eye(len(P))
    X = P-E
    # Measured yes/yes/no sequences on all inputs and old open inputs.
    seq = apply(I-P, apply(R, P))
    full = np.sum(seq**2)
    old = np.sum(apply(seq, E)**2)
    A = apply(E, apply(I-R, E))
    intrinsic = np.trace(A)-np.sum(A**2)
    excess = full+intrinsic-2*old
    comm = apply(R, X)-apply(X, R)
    close(excess, np.sum(comm**2)/2, "three-outcome identity")
    C = apply(X, apply(I-R, X))
    close(excess, np.trace(C)-np.sum(C**2), "unseen variance")
    coupling = apply(X, apply(R, E))
    close(intrinsic-old, np.sum(coupling**2), "visible deficit")
    F = apply(P, apply(I-R, P))
    def J(M):
        return -np.log1p(-strength*np.linalg.eigvalsh(M)).sum()
    ref = J(A)-np.log1p(-strength)*np.trace(C)
    scale = strength**2/(1-strength)**2
    need(-.5*scale*excess-2e-14 <= J(F)-ref <= scale*excess+2e-14,
         "full log determinant bound")
    return excess, full, intrinsic


def transverse_test():
    """At the centre X commutes with R. At both ends it need not."""
    strength = .21
    I = np.eye(4)
    E = np.outer(I[0], I[0])
    def J(M):
        return -np.log1p(-strength*np.linalg.eigvalsh(M)).sum()
    def probe(t):
        theta = .4+.7*t
        u = np.cos(t)*I[2]+np.sin(t)*I[1]
        r = np.cos(theta)*I[0]+np.sin(theta)*I[1]
        X = np.outer(u, u)
        P = X+E
        R = np.outer(r, r)+np.outer(I[2], I[2])
        defect, _, _ = edge(P, E, R, strength)
        if t:
            need(defect > .01*t*t, "the perturbation must leave the zero set")
        F = apply(P, apply(I-R, P))
        A = apply(E, apply(I-R, E))
        return J(F), J(A), X, R
    f0, a0, x0, r0 = probe(0.)
    close(f0, a0, "centre")
    errors = []
    for h in (1/32, 1/64, 1/128, 1/256):
        values = []
        for t in (h, -h):
            f, a0t, x, r = probe(t)
            move = np.linalg.norm(x-x0)+np.linalg.norm(r-r0)
            limit = 2*(-2*np.log1p(-strength)+(strength/(1-strength))**2)*move**2
            need(abs(f-a0t) <= limit, "central quadratic control")
            values.append(f-a0t)
        errors.append(abs(values[0]-values[1])/(2*h))
    need(errors[0] > 1e-6 and errors[-1] < errors[0]/50, "transverse covector")
    print("transverse derivative errors", ["%.3g" % err for err in errors])


def moment_test():
    # Same defect obtained without the backward open trial, using the
    # replica label on the deciding edge. R marks the first outcome.
    I = np.eye(4)
    for q in (.5, .15, .38, .73):
        x = np.sqrt([q, 1-q, 0., 0.])
        other = np.sqrt([1-q, q, 0., 0.])*np.array([1., -1., 1., 1.])
        E = np.outer(x, x)
        R = np.diag([1., 0., 1., 0.])
        for angle in (0., .3, 1., np.pi/2):
            u = np.sin(angle)*other+np.cos(angle)*I[2]
            P = E+np.outer(u, u)
            defect, full, intrinsic = edge(P, E, R, z)
            mass = tag(x, np.array([1., -1., 1., -1.]), P, E)
            close(full-intrinsic+mass/(4*a*a*b*b), defect, "combined tag identity")
    rng = np.random.default_rng(42)
    I = np.eye(8)
    E = np.diag([1., 1.] + [0.]*6)
    P = np.diag([1.]*4+[0.]*4)
    for count in range(40):
        A = np.linalg.qr(rng.normal(size=(8, 8)))[0][:, :1+count % 7]
        R = apply(A, A.T)
        for strength in (z, .25, .6):
            edge(P, E, R, strength)
    # One extra, independently rotating direction can exactly mask the
    # missing working contribution in the full trace of F-F^2.
    x = np.sqrt([.15, .85])
    Y = np.outer(x, x)
    R = np.kron(np.diag([1., 1., 0., 0.]), Y)
    E = np.diag([1.]+[0.]*7)
    bad = np.diag([1., 1., 1.]+[0.]*5)
    eps, full, intrinsic = edge(bad, E, R, z)
    close(full, intrinsic, "false positive from full trace alone")
    close(eps, 2*.15*.85, "overlap cannot be dropped")
    good = np.diag([1., 0., 1., 1.]+[0.]*4)
    close(edge(good, E, R, z)[0], 0., "nonempty hidden block")
    print("PASS  120 matrix tests, false saturation %.6f, exact nonempty block" % eps)


if __name__ == "__main__":
    phase_test()
    spectral_test()
    cost_test()
    moment_test()
    transverse_test()
    print("PASS  two-run tag, raw descent, hidden directions, closed controls, prices")
