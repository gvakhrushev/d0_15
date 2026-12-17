"""Explicit old inputs and both private sectors. All visits have total density I."""
import numpy as np

z = 2.**-20
rng = np.random.default_rng(277)


def near(a, b, tol=2.e-11):
    np.testing.assert_allclose(a, b, rtol=tol, atol=tol)


def check(test, msg):
    if not test:
        raise AssertionError(msg)


def proj(x):
    return x@x.T


def price(block):
    return -np.log1p(-z*np.linalg.eigvalsh(block)).sum()


def error(R, D):
    # D and R-D are both supported in R.
    near(R@D, D)
    w = np.linalg.eigvalsh(D)
    check(min(w) > -1e-12 and max(w) < 1+1.e-12, "positive contraction")
    return np.minimum(w, 1-w).sum()


def run(q, n, first, k, tilt, sig):
    d = 2*n+4
    # Hidden basis fixed by seed, angles can follow physical controls.
    O = np.linalg.qr(rng.normal(size=(d, d)))[0]
    W, V = O[:, :n], O[:, n:2*n]
    I = np.eye(d)
    L = np.sqrt(1-q)*W-np.sqrt(q)*V
    Z = np.sqrt(q)*W+np.sqrt(1-q)*V
    C = proj(W[:, :first])
    M = proj(W)
    # Marked partners all active, empty partners outside the active input.
    P = M + proj(V[:, first:]) + proj(O[:, -4:-2])
    b, a = O[:, -4:-2], O[:, -2:]
    R = proj(L)+proj(np.cos(tilt)*b+np.sin(tilt)*a)
    D = R@(P-C)@R
    F = P@(I-R)@P
    near(W.T@R@W, (1-q)*np.eye(n))
    near(R@W, np.sqrt(1-q)*L)
    near(R@Z, 0.)
    # Trying to assign archive and missed root the same answer leaves
    # the entire opposite old class against its own complementary mass.
    other = proj(W[:, first:])
    near(error(R, R@other@R), (n-first)*min(q, 1-q))
    # The earlier step creates a hidden partner from the archive,
    # which need not have the same answer on its next active transfer.
    near((P-M)@M, 0.)
    near(proj(L[:, first:])@R@V[:, first:], -np.sqrt(q)*L[:, first:])
    near(L[:, :first].T@D, 0.)
    near(L[:, first:].T@D, L[:, first:].T)
    # Archive marked forces nonzero error. Exact even without decomposing D.
    near(error(R, R-R@C@R), first*min(q, 1-q))
    e = error(R, D)
    step = np.sin(tilt)**2
    near(e, 2*min(step, 1-step))
    near(np.trace(D-D@D), 2*step*(1-step))
    j = lambda x: -np.log1p(-z*x)
    near(price(F)/z, (first*j(q)+(n-first)*j(1.)+2*j(step))/z)
    Q = proj(L[:, :first])
    # The next input has first-lap empty mass 1-q on Q.
    C1 = (1-q)*Q
    wait = proj(L[:, :k])
    near(error(wait, wait@(R-C1)@wait), k*min(q, 1-q))
    R2 = proj(a)
    near(R2@L, 0.)
    # Close all inputs together. At tilt zero the two additional directions
    # also close. Moving them changes the location of integer losses.
    if tilt == 0.:
        near(error(R2, R2@(R-C1)@R2), 0.)
        near(price(F)/z, (first*j(q)+(n-first)*j(1.))/z)
        near(price(R@(I-R2)@R)/z, (n+2)*j(1.)/z)
        near(np.linalg.norm((P-C)@R-R@(P-C)), 0.)
        # Expanding P to include an empty partner eliminates one signal.
        P1 = P+proj(V[:, :1])
        D1 = R@(P1-C)@R
        near(error(R, D1), min(q, 1-q))
        near((price(P1@(I-R)@P1)-price(F))/z, (j(1)-j(q))/z)
    # A linked hidden loss can cancel the field price if archive is ignored.
    f = lambda t: 1.-(1.-z*.5)*((1-z*q)/(1-z*t))**(first/2)
    t = q+sig*.01
    near(first*(j(t)-j(q))/z-2*(j(.5)-j(f(t)/z))/z, 0., 2.e-9)


if __name__ == "__main__":
    for q in (.13, .39, .55, .83):
        for first, n in ((1, 4), (3, 4), (4, 12), (8, 12)):
            for angle in (0., .31, 1.24):
                for sig in (-1, 1):
                    run(q, n, first, first, angle, sig)
    print("96 cases: two ranks, archive response, live deadline, integer loss and tilted controls")
