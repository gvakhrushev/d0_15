"""Checks for IK1–33. No assumption that every retained task exposes its raw register."""
from fractions import Fraction
from collections import Counter
from math import cos, factorial, log, prod, sin, sqrt

import numpy as np


def need(value, what):
    if not value:
        raise ArithmeticError(what)


def close(left, right, what, tol=3e-11):
    error = np.max(np.abs(np.asarray(left) - np.asarray(right)))
    need(error <= tol, (what, error))


def mul(a, b):
    return np.einsum("ij,j...->i...", a, b)


def proj(x):
    return np.outer(x, np.conj(x))


def power(x, n):
    out = np.eye(x.shape[0])
    for _ in range(n):
        out = mul(x, out)
    return out


def tensor(*args):
    out = 1
    for arg in args:
        out = np.kron(out, arg)
    return out


def unit(x):
    return x / np.linalg.norm(x)


p = (sqrt(5) - 1) / 2
a = sqrt(p)
v = np.array([a, p])
G = np.array([[a, -p], [p, a]])
X = np.array([[0, 1], [1, 0]])
Z = np.diag([1, -1])
CX = np.eye(4)[[0, 1, 3, 2]]
R = 0.5 + a * p
z = 2**-20
rng = np.random.default_rng(140334)


def compare():
    b = tensor(v, v, v)
    # Full-support calibration, including the illegal code.
    labels = [0, 0, 1, 2]
    masses = np.bincount(labels, weights=tensor(v, v)**2)
    close(masses, [p, p**3, p**4], "IK5")
    close(mul(CX, tensor(v, mul(G.T, v))), [a, 0, 0, p], "held-out line")
    # A genuine single port with residual Spin appears as complex amplitudes.
    x = unit(rng.normal(size=8) + 1j*rng.normal(size=8))
    for y in (x, b, unit(x - np.vdot(b, x)*b)):
        lmb = abs(np.vdot(b, y))**2
        D = np.linalg.eigvalsh(proj(y)-proj(b))[-1]
        close(D**2, 1-lmb, "IK8")
        D0 = np.sum(abs(mul(tensor(G.T, G.T, G.T), y)[1:])**2)
        close(D0, 1-lmb, "IK11")
    # Reversible change of the active output alone vs. simultaneous encoding.
    W = tensor(G, np.eye(4))
    close(np.vdot(mul(W, b), mul(W, x)), np.vdot(b, x), "joint transport")
    need(abs(abs(np.vdot(b, mul(W, x))) - abs(np.vdot(b, x))) > 0.01, "changed anchor")
    # Conjugation by the C_m words gives rotations only on the chosen edge.
    for s in (1, 2, 3):
        actual = np.eye(8)
        for m in range(4):
            parity = lambda i: bin(i & m).count("1") % 2
            control = np.eye(8)[[i ^ parity(i >> 1) for i in range(8)]]
            gate = tensor(np.eye(4), G.T if parity(s) else G)
            actual = mul(control, mul(gate, mul(control, actual)))
        target = np.eye(8)
        target[2*s:2*s+2, 2*s:2*s+2] = power(G, 4)
        close(actual, target, "IK10")
    # Extremely small average classical error need not control a coherent word.
    d = 256
    fresh = tensor(*([v]*8))
    first = np.eye(d)[0]
    reflection = np.eye(d)-2*proj(unit(fresh-first))
    close(mul(reflection, fresh), first, "coherent counterexample")
    err = np.sum(fresh**2*(1-reflection.diagonal()**2))
    need(err <= 4*np.max(fresh**2) and 1-fresh[0]**2 > 0.97, "IK12 scope")


def two_settings():
    I = np.eye(2)
    close(2*proj(v)-I, p**3*Z+2*a*p*X, "IK19")
    # A copy of the label in the inaccessible environment passes all Z tests
    # but changes a pure birth into a mixed visible state.
    copy = np.eye(4)[:, [0, 3]]
    copied = mul(copy, v).reshape(2, 2)
    close(mul(copied, copied.T), np.diag(v**2), "IK15 premise needed")
    # Isometric leakage from one excitation using a small real angle.
    # Both chosen inputs are pure at output, the environment differs.
    phi = 0.004
    U = np.array([[1, 0], [0, 0], [0, cos(phi)], [0, sin(phi)]])
    close(mul(U.T, U), I, "isometry")
    eps = 0.0
    for P in (proj(I[0]), proj(v)):
        F = tensor(P, I)
        A = mul(U.T, mul(F, U))
        mistake = mul(I-P, mul(A, I-P))+mul(P, mul(I-A, P))
        E = mul(F, U)-mul(U, P)
        close(mul(E.T, E), mistake, "IK18 projection")
        eps = max(eps, np.linalg.eigvalsh(mistake)[-1])
    k = (1+p**3)/(2*a*p)
    rho = 16*(1+k)**2*eps
    need(sin(phi)**2 <= rho < 1, "IK21 orthogonal inputs")
    L = proj(unit([1, 1j]))
    K = mul(U.T, mul(tensor(I, L), U))
    mean = sum(mul(op.T, mul(K, op)) for op in (I, X, Z, mul(X, Z)))/4
    close(mean, np.trace(K)*I/2, "IK20")
    # Nonorthogonal inputs with two pure images and different environments.
    # New x'=(r,sqrt(1-r^2)), b'=|0>, e_x=(cos(phi),sin(phi)).
    for r in (0.4, 1e-40):
        def encoding(t):
            y = tensor([r, sqrt(1-r*r)], [cos(t), sin(t)])
            col = np.eye(4)[0]
            return np.column_stack([col, unit(y-y[0]*col)]), y

        U, y = encoding(phi)
        x = np.array([r*cos(phi), sqrt(1-(r*cos(phi))**2)])
        close(mul(U, x), y, "IK13")
        eps = 0.0
        for P in (proj(I[0]), proj(v)):
            F = tensor(P, I)
            E = mul(F, U) - mul(U, P)
            eps = max(eps, np.linalg.norm(E, 2)**2)
        rho = 16*(1+k)**2*eps
        need(0 < rho < 1, "small error")
        f = log(r*r/(x[0]*x[0]))
        need(0 < f <= -log(1-rho), "IK21 relative")
        close(f, -log(1-sin(phi)**2), "IK23 value")
        need(2*sin(phi)/cos(phi) <= 2*sqrt(rho)/(1-rho), "IK23 differential")


def exact_cosine_interval():
    # Reduce T_25 modulo a^4+a^2-1, then enclose a by integer bisection.
    def times_a(c):
        return (c[3], c[0], c[1]-c[3], c[2])

    c, d = (1, 0, 0, 0), (0, 1, 0, 0)
    for _ in range(2, 26):
        c, d = d, tuple(2*x-y for x, y in zip(times_a(d), c))
    lo, hi = Fraction(0), Fraction(1)
    for _ in range(120):
        m = (lo+hi)/2
        if m**4+m**2 < 1:
            lo = m
        else:
            hi = m
    lower = sum(min(-k*lo**i, -k*hi**i) for i, k in enumerate(d))
    upper = sum(max(-k*lo**i, -k*hi**i) for i, k in enumerate(d))
    need(Fraction(583, 1000) < lower <= upper < Fraction(584, 1000), "IK26 exact")
    need(Fraction(34, 1000) < lo**2-upper <= hi**2-lower < Fraction(36, 1000), "IK26 sign")
    at_zero = (hi**2-lower)*(hi+hi**2)/2-(lo**2+lower)*(lo-hi**2)/2
    need(at_zero < -Fraction(75, 1000), "negative intercept")
    return float(lower)


def sign_control():
    h = exact_cosine_interval()
    rot = tensor(np.eye(2), power(G, 12))
    word = mul(CX, mul(rot, mul(CX, rot)))
    close(word[:2, :2], power(G, 24), "IK25 head zero")
    close(word[2:, 2:], np.eye(2), "IK25 head one")
    masks = [np.diag(row) for row in ([1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1])]
    for P in masks:
        close(mul(word.T, mul(P, word)), P, "all input letters")
    need(np.linalg.norm(mul(word, tensor(v, v))-tensor(v, v)) > 0.1, "anchor")
    # e,r,t and Spin represented by a complex phase i on the live port.
    # Every elementary call is retained, including the port restoration.
    def cx(i, j):
        return np.eye(8)[[n ^ ((1 << j) if n & (1 << i) else 0) for n in range(8)]]

    swap = ["CX20", "CX02", "CX20"]
    gates = {"CX20": cx(2, 0), "CX02": cx(0, 2), "CX10": cx(1, 0),
             "S2": np.diag([1]*4+[1j]*4), "G0": tensor(np.eye(4), G)}
    sign = swap + ["S2"]*2 + swap
    group_a = (["G0"]*6+sign)*2
    group_b = ["G0"]*12+sign*2
    calls_a = (group_a+["CX10"])*2
    calls_b = (group_b+["CX10"])*2
    need(Counter(calls_a) == Counter(calls_b) and len(calls_a) == 58, "IK28 calls")
    for calls, target in ((calls_a, np.eye(8)), (calls_b, tensor(np.eye(2), word))):
        actual = np.eye(8)
        for call in calls:
            actual = mul(gates[call], actual)
        close(actual, target, "IK28 full-column operator")
    x = Fraction(2, 55)
    bound = Fraction(176, 359)*x**58/(factorial(58)*(1-x*x)*(1-x/58))
    need(2*bound < Fraction(14, 10**163), "IF37 thermal bound")
    need(4*p*R*(1-R) > .004 and 4*p*.075*.034*.70 > .004, "IK28 slope")
    u, d = (a+p)/2, (a-p)/2
    for Q in (0.01, 0.2, 0.49):
        # Direct NPS2 after a two-dimensional real event preparation.
        # This checks a matrix identity, not a native realization of arbitrary Q.
        old = np.array([1., 0.])
        A = np.array([[sqrt(1-Q), -sqrt(Q)], [sqrt(Q), sqrt(1-Q)]])
        initial = tensor(old, v, v)
        psi = initial
        for gate in (tensor(A, np.eye(4)), tensor(CX, np.eye(2)), tensor(Z, np.eye(4)),
                     tensor(A.T, np.eye(4)), tensor(np.eye(2), CX),
                     tensor(np.eye(4), G), tensor(np.eye(2), CX)):
            psi = mul(gate, psi)
        other = mul(tensor(np.eye(2), word), psi)
        for out in (psi, other):
            probs = [np.linalg.norm(mul(tensor(np.eye(2), P), out))**2 for P in masks]
            q = p**2+p**3*Q
            close(probs, [1-q, q, 0.], "AD1")
        C0 = a*(1-2*R*Q)
        C12 = a*((p-h)*u*(1-2*Q)-(p+h)*d)
        close(np.vdot(initial, psi), C0, "NPS6")
        close(np.vdot(initial, other), C12, "IK26")
        need(C0*(-2*a*R) < 0 < C12*(-2*a*(p-h)*u), "IK27")


def independent_legs():
    # Differentiate the actual NPS12 compression with independent real
    # rotations in the forward/backward legs, plus moving old Gram and f.
    angles = np.array([.2, .39, .53])
    delta = rng.normal(size=(2, len(angles)))
    old = np.array([.1, .3, .5, .9])
    dold = np.array([.01, -.02, .015, .04])
    df = np.array([.01, .03, -.02])
    b = 1-2*R*np.sin(angles)**2
    L = prod(p*b**2)
    D = 1-z+z*L*old
    weight = z*L*np.sum(old/D)
    dQ = np.sin(2*angles)*np.mean(delta, axis=0)
    prediction = 4*R*weight*np.sum(dQ/b) - weight*np.sum(df) - z*L*np.sum(dold/D)

    def scaled_J(t):
        f, back = angles+t*delta
        C = a*(R*np.cos(f+back)+(1-R)*np.cos(f-back))
        actual = prod(C**2*np.exp(t*df))
        return -np.sum(np.log1p(z*(actual*(old+t*dold)-1)))/z

    dt = 1e-5
    close((scaled_J(dt)-scaled_J(-dt))/(2*dt), prediction/z, "IK31", 3e-9)
    gains = np.array([.8, 1.2, .6])
    weights = (gains/b)/np.sum(gains/b)
    close(sum(weights), 1, "IK32")
    need(4*R*weight*np.sum(gains/b) > 0, "IK33 gain")
    need(abs(np.sum(dQ/b)-np.sum(delta[0]*np.sin(2*angles)/b)) > .01, "lost leg")


if __name__ == "__main__":
    compare()
    two_settings()
    sign_control()
    independent_legs()
    print("IK: common reader, anchored calibration, two settings, exact sign and independent derivative OK")
