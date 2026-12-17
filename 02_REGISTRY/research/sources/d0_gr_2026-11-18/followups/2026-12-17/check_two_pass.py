"""Two independent passes, all old inputs, no analytic gradients in the job list."""
from math import comb, fsum
import numpy as np

p = (np.sqrt(5.) - 1) / 2
q0, z = 2*p**3, 2.**-20
rng = np.random.default_rng(266)
M = 16
I = np.eye(M)
D = M*M*2
n = 2*D                       # one padding input
e = np.eye(D)[:, 0]


def check(test, label):
    if not test:
        raise AssertionError(label)


def near(x, y, tol=3e-11):
    np.testing.assert_allclose(x, y, atol=tol, rtol=tol)


def vec(x):
    return x.reshape(-1)


def unit(x):
    return x / np.linalg.norm(x)


def frame(x):
    v = unit(e - x)
    return np.eye(D) - 2*np.outer(v, v)


def sym(x):
    return (x+x.T)/2


def xy(i, j):
    return sym(np.outer(I[i], I[j]))


def line(x):
    return np.r_[x/np.sqrt(M), np.zeros(M-len(x)-1), np.sqrt(1-x@x/M)]


def mat(x):
    return x.reshape(M, M, 2)


def reduce(x, y):
    a, b = mat(x), mat(y)
    return (vec(sym(np.einsum("ijk,ljk->il", a, b))),
            vec(sym(np.einsum("ijk,ilk->jl", a, b))))


def apply(A, B, x):
    return vec(np.einsum("ij,jlk->ilk", A, mat(x)) +
               np.einsum("ij,ljk->lik", B, mat(x)))


# Same arithmetic as the multiplication witness of check_joint_stationarity.
terms = [(xy(0, 0)-I/M, xy(0, 5)), (xy(0, 3)-xy(1, 2), xy(0, 6)),
         (xy(0, 4)-xy(1, 3), xy(0, 7)), (xy(0, 4), xy(0, 0))]
W = np.eye(M*M)
for f, g in terms:
    W += np.outer(vec(f), vec(g)) + np.outer(vec(g), vec(f))
C = max(abs(W).sum(axis=0))

# Each entry is an actual signed partial permutation and its unsigned weight.
def pieces(A):
    if np.allclose(A, xy(0, 0)-I/M):
        return [(1., xy(0, 0)), (1/M, -I)]
    return [(abs(A[i, j]), np.sign(A[i, j])*np.outer(I[i], I[j]))
            for i, j in zip(*np.nonzero(A))]


jobs = []
for i in range(M):
    for j in range(M):
        if (i & j).bit_count() % 2:
            continue
        P = np.zeros_like(I)
        for t in range(M):
            P[i ^ t, t] = (-1)**((j & t).bit_count())
        near(P.T, P)
        jobs.append((1/M, P, P))
for f, g in terms:
    for a, F in pieces(f):
        for b, G in pieces(g):
            jobs.extend([(a*b, F, G), (a*b, G, F)])
for _, A, B in jobs:
    for H in (A, B):
        check(np.all(np.abs(H).sum(axis=0) <= 1) and
              np.all(np.abs(H).sum(axis=1) <= 1), "partial permutation")
J = sum(w*np.outer(vec(A), vec(B)) for w, A, B in jobs)
for j in range(M*M):
    u = vec(xy(*divmod(j, M)))
    near(J@u, W@u)
# One must symmetrize *both* local factors before taking the expectation.
near(J, J.T)
B0 = 1 << int(np.ceil(np.log2(max(sum(a for a, _, _ in jobs), 8*C))))
counts = [int(w*4*M) for w, _, _ in jobs]
near(np.array(counts)/(4*M), [w for w, _, _ in jobs], 0.)
size = 4*M*B0
check(sum(counts) <= size and size & (size-1) == 0, "integer word")
# Four more jobs (derivative of either factor in either channel) per entry.
b = (size*4).bit_length()-1
length = 4*b+16
mu = fsum((comb(length, i)//(4*size))*(4*size)*p**(length+i)
          for i in range(length+1))
check(.5 < mu <= 1+1e-13, "golden blocks")
# Same complete lists for the ordinary and the variation comparison.
# Use 4 slots for the linear term too, duplicate the ordinary job four times.
alpha, k = p*mu, p*p*mu/B0
c = q0*p*p/8


def score(x, y):
    r, s = reduce(x, y)
    A, B = (W@s).reshape(M, M), (W.T@r).reshape(M, M)
    f, a = r@W@s, x@y
    lam = alpha*a+2*k*f
    return (alpha*a+k*f, alpha*y+k*apply(A, B, y)-lam*x,
            alpha*x+k*apply(A, B, x)-lam*y, lam)


def go(x, y, test_jobs):
    U, V = frame(x), frame(y).T
    u, v = U[:, 1:], V.T[:, 1:]
    S, gx, gy, lam = score(x, y)
    h = np.r_[u.T@gx, v.T@gy, 0.]
    r = np.linalg.norm(h)
    sig = 1 if lam >= 0 else -1
    a0, b0 = reduce(x, y)
    delta = x-sig*y
    near((alpha+abs(lam))*delta + k*apply((W@b0).reshape(M, M),
                                          (W.T@a0).reshape(M, M), delta), gy-sig*gx)
    check((alpha-2*k*C)*np.linalg.norm(x-sig*y) <=
          np.linalg.norm(gx)+np.linalg.norm(gy)+1e-13, "independent passes")
    if test_jobs:
        # Full transferred vectors in the old mark frame. Each K is a
        # compression of an isometry, failed amplitudes get disjoint flags.
        T, hx, hy = alpha*(x@y), alpha*y, alpha*x
        for w, A, B in jobs:
            ax = apply(A, np.zeros_like(I), x)
            bx = apply(np.zeros_like(I), B, x)
            ay = apply(A.T, np.zeros_like(I), y)
            by = apply(np.zeros_like(I), B.T, y)
            a, d = y@ax, y@bx
            T += k*w*a*d
            hx = hx + k*w*(d*ay+a*by)
            hy = hy + k*w*(d*ax+a*bx)
        near(T, S)
        near(np.r_[u.T@hx, v.T@hy, 0.], h)
    q = q0*(1+p*S)
    check(.17 < q-c*r <= q+c*r < .83, "both output margins")
    if test_jobs:
        E = np.eye(n)*q
        E[0, 1:] = E[1:, 0] = c*h
        P = np.ones(n)
        P[0] = -1
        near(E*(P[:, None] == P), q*np.eye(n))
        # Compute the unprotected determinant with no use of its eigenvalues.
        R = np.linalg.cholesky(np.eye(n)-z*E)
        near(R@R.T, np.eye(n)-z*E)
        ld = 2*fsum(np.log(np.diag(R)))
        near(ld, n*np.log1p(-z*q)+np.log1p(-(z*c*r/(1-z*q))**2), 1e-12)
        # Gram of actual branch zero: distinguishability without a copied label.
        zero = np.linalg.cholesky(np.eye(n)-E).T
        near(zero[:, 0]@zero[:, 1:], -c*h)
        if r > 1.e-7:
            check(np.linalg.norm(zero[:, 0]@zero[:, 1:]) > 1.e-9,
                  "a leaked reference bit would hide this error")
    return -n*np.log1p(-z*q)-np.log1p(-(z*c*r/(1-z*q))**2)


def comparison():
    # Check the two-arm interference explicitly, including complementary ports.
    m = 7
    for j in range(20):
        a = rng.uniform(-1, 1)
        b = rng.normal(size=m-1)
        b /= max(np.linalg.norm(b)*1.1, 1.)
        l, r = np.r_[a, np.zeros(m-1)], np.r_[0., b]
        L, R = np.zeros((1+2*m, m)), np.zeros((1+2*m, m))
        L[0], R[0] = l, r
        L[1:m+1] = np.linalg.cholesky(np.eye(m)-np.outer(l, l)).T
        R[m+1:] = np.linalg.cholesky(np.eye(m)-np.outer(r, r)).T
        out1, out0 = p*np.sqrt(p)*(L+R), p*L-p*p*R
        near(out0.T@out0+out1.T@out1, np.eye(m))
        near(out1.T@out1, q0*(np.eye(m)+(np.outer(l, r)+np.outer(r, l))/2))
        # Reusing failure flags introduces an unprogrammed signal.
        R[1:m+1], R[m+1:] = R[m+1:].copy(), 0
        check(np.linalg.norm((L+R).T@(L+R)-out1.T@out1/p**3) > 1, "bad flags")


def supports():
    # Complete arrivals vs arrivals after active inputs, in the same frame.
    O = np.linalg.qr(rng.normal(size=(7, 7)))[0]
    q = .37
    E = np.eye(3)*q
    E[0, 1:] = E[1:, 0] = [.04, .02]
    X = np.linalg.cholesky(np.eye(3)-E).T
    Y = np.linalg.cholesky(np.eye(3)-X.T@X)
    active = O[:, :3]@X + O[:, 3:6]@Y.T
    near(active.T@active, np.eye(3))
    R = active@active.T
    incoming = O[:, :3]@O[:, :3].T
    C0 = R@incoming@R
    near(active.T@C0@active, np.eye(3)-E)
    check(np.linalg.matrix_rank(C0) == 3, "support equality")
    hidden = np.outer(O[:, 6], O[:, 6])
    R1 = R+hidden
    near(R1@incoming@R1, C0)
    near(np.trace(hidden@R1), 1.)
    near(np.trace(hidden@C0), 0.)
    near(np.trace(hidden@R1@(np.eye(7)-incoming)@R1), 1.)
    check(np.all(np.diag(C0) > 0.), "a basis alone misses the new direction")
    # The accepted branch lies wholly in its delivered support.
    near((np.eye(7)-R)@active, 0.)


def run():
    supports()
    comparison()
    x0 = line(np.array([1., .3, -.2, -.06, -.018, .4, -.5, .6]))
    y0 = line(np.array([1., .2, .4, .08, .016, -.2, .7, -.1]))
    mem = unit(np.array([.7, .2]))
    base = vec(np.einsum("i,j,k->ijk", x0, y0, mem))
    for sig in (1, -1):
        a, b = sym(np.outer(x0, x0)), sym(np.outer(y0, y0))
        T = (x0@y0)**2+sum((x0@f@x0)*(y0@g@y0)+(x0@g@x0)*(y0@f@y0)
                           for f, g in terms)
        near(vec(a)@W@vec(b), T)
        S, gx, gy, _ = score(base, sig*base)
        near(S, sig*alpha+k*T)
        near(gx, sig*gy)
        go(base, sig*base, True)
        # Orthogonal complement of the two local real tangents and memory.
        H = mat(gx)
        near(np.einsum("ai,bj,ijk->abk", I-a, I-b, H), 0.)
        near(H, np.einsum("ijk,k,l->ijl", H, mem, mem))
    for i in range(8):
        x, y = (unit(rng.normal(size=D)) for _ in range(2))
        a, b = (unit(rng.normal(size=D)) for _ in range(2))
        a, b = unit(a-x*(a@x)), unit(b-y*(b@y))
        go(x, y, i < 2)
        s, gx, gy, _ = score(x, y)
        t = 1.e-5
        ds = (score(unit(x+t*a), unit(y+t*b))[0] -
              score(unit(x-t*a), unit(y-t*b))[0])/(2*t)
        near(ds, a@gx+b@gy, 2.e-9)
        q = q0*(1+p*s)
        # Differential of full unprotected log with gradient correction.
        val = (go(unit(x+t*a), unit(y+t*b), False) -
               go(unit(x-t*a), unit(y-t*b), False))/(2*t)
        near(val/(n*z*q0*p/(1-z*q)), a@gx+b@gy, 1.e-8)
    # At orthogonal memories F and its derivative vanish, but alignment remains.
    f = np.eye(D)[-1]
    b = np.eye(D)[-2]
    _, g, h, _ = score(f, b)
    near(g, alpha*b)
    near(h, alpha*f)
    # No reserve: stationary equal mixture on two unused axes.
    bad = np.zeros((M, M, 2))
    bad[9, 9, 0] = bad[10, 10, 1] = np.sqrt(.5)
    _, g, h, _ = score(vec(bad), vec(bad))
    near(g, 0.)
    near(h, 0.)
    print(f"two passes, M={M}, old dimension={n}, B={B0}, terms={len(jobs)}, "
          f"mu={mu:.12f}, k={k:.9f}, c={c:.9f}")


if __name__ == "__main__":
    run()
