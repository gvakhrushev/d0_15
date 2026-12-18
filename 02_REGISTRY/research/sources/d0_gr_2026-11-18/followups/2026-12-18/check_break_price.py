"""Full two-outcome price on the stopped ports, its differential and a
right inverse on unrestricted fields. No generated logs or local imports.
The large physical networks are tested through their marked blocks.
"""
import numpy as np


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


p = (np.sqrt(5.)-1)/2
a, z, q0 = np.sqrt(p), 2.**-20, p**2+p**4
angle = 14*np.arcsin(p)
c, tau = np.cos(angle)**2, np.tan(angle)
lam = p*a**3*c**64
beta = 2*p**3*(a*p)**2*.5*c**46
gap = 2*q0-1
D0 = 1-z+z*z*q0*(1-q0)
tiny = 1.e-24
eye = np.eye(4)
rng = np.random.default_rng(143119)


def frame(e, h):
    w = h*e/2
    s = w/(tau*(1+np.sqrt(1-w*w)))
    D = np.prod((1-tau**4*s**4)/(1+s*s)**2)**2
    return lam*h*D*e, D


def expand(T, N):
    z0 = T.T
    F = eye-z0@T
    steps, x = [], T
    for _ in range(N):
        steps.append(x)
        x = x@F
    return np.asarray(steps), np.linalg.matrix_power(F, N)


def price(delta):
    # Exactly [S(a+delta)-S(a)]/S'(a) with the background subtracted
    # algebraically after billing. Avoid 1 - tiny rounding to 1.
    t = (z*z/D0)*delta*(gap+delta)
    # Complex log1p may lose the entire real part on this scale.
    re = np.log1p(-2*t.real+np.abs(t)**2)/2
    im = np.arctan2(-t.imag, 1-t.real)
    return -(re+1j*im)*D0/(z*z*gap)


def gradients(x, M, h, N):
    xx = x.astype(complex)
    H = M.astype(complex)
    def ports(x):
        T, D = frame(x, h)
        Z, rest = expand(T, N)
        return Z, rest, D
    def sample(x):
        Z, rest, D = ports(x)
        L, R = Z[:, :, 0], Z[:, :, 1]
        Y = L@H@R.T
        need(max(abs(Y.ravel()))*beta < .1, "probability interval")
        raw = price(beta*Y).sum()/beta
        # S' ratio in factored form, no log derivatives in this formula
        d = beta*Y.real
        ratio = (1+2*d/gap)/(1-z*z*d*(gap+d)/D0)
        deriv = (ratio*Y.imag).sum()
        need(abs(deriv-raw.imag) < 1.e-10*(abs(deriv)+tiny), "log derivative")
        A = np.linalg.inv(x)
        inv = A@H@A.T
        direct = (eye-rest)@inv@(eye-rest)
        need(abs((lam*h*D)**2*Y.sum()-direct[0, 1]) < 4.e-12, "both tails")
        return np.array([raw*(lam*h)**2, Y.sum()*(lam*h)**2,
                         inv[0, 1]/D**2, inv[0, 1]])
    base = sample(xx).real
    slopes = []
    for dest in (xx, H):
        for j in range(16):
            dest.flat[j] += 1j*tiny
            slopes.append(sample(xx).imag/tiny)
            dest.flat[j] -= 1j*tiny
    return base, np.asarray(slopes)


def direct():
    x = 1.7*eye+.05*rng.normal(size=(4, 4))
    m = rng.normal(size=(4, 4))
    # A small step window where all N^2 nonlinear operations fit in RAM.
    for h in (.045, .032):
        T, _ = frame(x, h)
        N = 512
        Z, rest = expand(T, N)
        norm = np.linalg.norm(rest, 2)
        M = h*h*m
        base, d = gradients(x, M, h, N)
        nonlin, tail = abs(np.diff(d[:, :3], axis=1)).sum(axis=0)
        need(abs(base[0]-base[1]) < 1.e-5*abs(base[1]) and base[0] != 0, "nonzero price")
        need(nonlin > 1.e-12 and norm > .001 and tail > .001, "live tests")
        need(tail < 100*(1+N*h*h)*norm, "finite tail")
        print("Full pairs", N*N, "h", h, "value", base[0],
              "nonlinear", nonlin, "differentiated tails", tail)
        diag = (Z[:, :, 0]@M*Z[:, :, 1]).sum()*(lam*h)**2
        need(abs(diag-base[1]) > .9*abs(base[1]), "synchronous schedule")


def tensor():
    # An arbitrary entangled orthogonal refinement need not give products.
    T = .23*eye+rng.normal(size=(4, 4))*.02
    U = .41*eye+rng.normal(size=(4, 4))*.03
    C = np.kron(T, U)
    A, B = (np.linalg.matrix_power(eye-Y.T@Y, m) for Y, m in ((T, 82), (U, 38)))
    I = np.eye(16)
    w, b = np.linalg.eigh(np.kron(eye-A, eye-B))
    path = np.linalg.qr(rng.normal(size=(48, 16)))[0]@(np.sqrt(w)[:, None]*b.T)
    M = rng.normal(size=(4, 4))
    original = np.linalg.inv(T)@M@np.linalg.inv(U).T
    expected = (eye-A)@original@(eye-B)
    for count in (3, 8, 16, 48):
        Y = np.linalg.qr(rng.normal(size=(48, 48)))[0]@path
        leaves = np.array([a.T@a for a in np.array_split(Y, count)])
        Z = np.array([np.linalg.solve(C.T, leaf) for leaf in leaves])
        got = np.einsum("labij,ab->lij", Z.reshape(-1, 4, 4, 4, 4), M)
        need(abs(got.sum(axis=0)-expected).max() < 2.e-12, "joint sum")
        need(np.linalg.svd(Z[0].reshape(4, 4, 4, 4).transpose(0, 2, 1, 3)
                           .reshape(16, 16), compute_uv=False)[1] > .01, "not a product")
        need(sum(np.linalg.norm(v, 2) for v in Z) <= 16*np.linalg.norm(
            np.linalg.inv(C), 2), "total variation bound")
    print("PASS nonproduct histories and a non-symmetric insertion")


def lift():
    # Exactly the inverse of (e,Phi,y) -> (c e,Phi-log c,y/c)
    # for c = det(e)^(-1/2). Check all 74 columns and 42 output rows.
    x = np.r_[ (eye+.09*rng.normal(size=(4, 4))).ravel(), rng.normal(size=58)]
    def change(x):
        C = np.linalg.det(x[:16].reshape(4, 4))**(-.5)
        return np.r_[C*x[:16], x[16:18]-np.log(C), x[18:26]/C, x[26:]]
    y = change(x)
    need(abs(x-change(y)).max() < 2.e-14, "involutive units")
    def diff(f, point):
        return np.array([f(point+1j*tiny*row).imag/tiny for row in np.eye(74)]).T
    J, K = diff(change, x), diff(change, y)
    need(abs(K@J-np.eye(74)).max() < 2.e-13, "all independent variables")
    offset = rng.normal(size=(24, 26))  # arbitrary local derivative of mean C(v)
    for h in (.5, .0625, .00390625):
        R = np.zeros((74, 42))
        R[:18, :18] = np.eye(18)
        R[26:50] = R[50:] = h*(np.eye(42)[18:]-offset@R[:26])
        A = np.zeros((42, 74))
        A[:18, :18], A[18:, :26] = np.eye(18), offset
        A[18:, 26:50] = A[18:, 50:] = np.eye(24)/(2*h)
        need(abs(A@J@K@R-np.eye(42)).max() < 1.e-12, "right inverse")
        need(np.linalg.matrix_rank(A@J) == 42, "42 rows")
    print("PASS raw units, inverse and all 42 represented variations")



def large():
    # Compare the full first differential at physically long deadlines
    # by powering the small wait matrix. Bound the unsummed log remainder
    # separately. Do not allocate all N^2 addresses in this test.
    x = 1.7*eye+.08*rng.normal(size=(4, 4))
    y = rng.normal(size=(4, 4))
    M = rng.normal(size=(4, 4))
    b = lam*1.1
    for h in (.015625, .0078125, .00390625):
        stop = 2**int(np.ceil(np.log2(10*np.log(1/h)/(b*h)**2)))
        v = x+1j*tiny*y
        T, D = frame(v, h)
        need(np.linalg.svd(T.real, compute_uv=False)[-1] >= b*h, "port gap")
        F = eye-T.T@T
        tail = np.linalg.matrix_power(F, stop)
        # Binary doubling of the actual sum, no use of an inverse
        width, Y, H = 1, T, F
        while width < stop:
            Y = Y+Y@H
            H = H@H
            width *= 2
        B = np.linalg.inv(v)
        actual = (lam*h)**2 * Y.T@M@Y
        ref = B@M@B.T/D**2
        d = np.max(abs((actual-ref).imag))/tiny
        q = np.linalg.norm(tail.real, 2)
        dq = np.linalg.norm(tail.imag, 2)/tiny
        need(q < 1.01*h**10 and dq < 1000*h**9, "power estimate")
        need(np.max(abs(actual-ref)) < 2.e-8 and d < 2.e-7,
             "differentiated finite inverse")
        # The norm of the tail derivative is tiny even when the measured
        # discrepancy plateaus at roundoff.
        print("h", h, "N", stop, "tail", q, "Dtail", dq, "d error", d)


if __name__ == "__main__":
    tensor()
    lift()
    large()
    direct()
