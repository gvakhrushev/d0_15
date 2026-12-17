"""Local signs, integer addresses, arbitrary complex joint inputs.
The eight active variables are the multiplication chain of check_two_lines.
Other slots remain free. The last tensor axis is passive memory.
"""
import numpy as np


n, p, eta = 16, (np.sqrt(5.)-1)/2, .04
q0, z = 2*p**3, 2.**-20
rng = np.random.default_rng(5991)
eye = np.eye(n)


def need(ok, what):
    if not ok:
        raise AssertionError(what)


def near(x, y, what, tol=4e-11):
    np.testing.assert_allclose(x, y, rtol=tol, atol=tol, err_msg=what)


def normed(x):
    return x/np.linalg.norm(x)


def unit(x):
    return np.r_[x/np.sqrt(n), np.zeros(n-1-len(x)), np.sqrt(1-np.sum(x*x)/n)]


def raw(x, y, u, ell):
    a = np.sqrt(1+u[0])
    r = (x*y+u[1])/a
    w = (r*x+u[2])/a
    return np.r_[a, x, y, r, w, ell/a]


def xy(i, j):
    b = np.outer(eye[i], eye[j])
    return (b+b.T)/2


def build():
    W = np.eye(n*n)
    D = W.reshape((n,)*4).transpose(1, 0, 2, 3).reshape((n*n,)*2).copy()
    for f, g in [(xy(0, 0)-eye/n, xy(0, 5)), (xy(0, 3)-xy(1, 2), xy(0, 6)),
                 (xy(0, 4)-xy(1, 3), xy(0, 7)), (xy(0, 4), xy(0, 0))]:
        W += np.outer(f, g)+np.outer(g, f)
        D += np.kron(f, g)+np.kron(g, f)
    C = np.max(np.sum(abs(W), axis=1))
    K = 1 << int(np.ceil(np.log2(8*C/eta)))
    den = 4*n
    pos = np.rint(den*np.maximum(W, 0.)).astype(int)
    neg = np.rint(den*np.maximum(-W, 0.)).astype(int)
    fill = den*K-np.sum(pos+neg, axis=1)
    need(min(fill) >= 0 and not (fill % 2).any(), "dyadic slack")
    for mat in (pos, neg):
        mat += np.diag(fill//2)
    need(np.array_equal(pos-neg, den*W), "exact signed counts")
    for axis in (0, 1):
        need(np.all(np.sum(pos+neg, axis=axis) == den*K), "complete rows and columns")
    plus, row, col = np.nonzero(np.stack([neg, pos]))
    times = np.stack([neg, pos])[plus, row, col]
    need(2*sum(times) == 2*den*K*n*n, "name count")
    return W, D, K, row, col, 2*plus-1, times/den


W, old, K, left, right, signs, weights = build()


def reduced(psi):
    a = np.einsum("ijk,ljk->il", psi, psi.conj()).real
    b = np.einsum("ijk,ilk->jl", psi, psi.conj()).real
    return a.ravel(), b.ravel()


def potential(psi, lam):
    r, s = reduced(psi)
    t = r[left]+signs*s[right]
    need(np.max(abs(lam*t)) < .5, "analytic range")
    f = -np.log1p(-(lam*t)**2)/(2*lam**2) if lam else t*t/2
    mult = weights*t/(1-(lam*t)**2)
    a = np.bincount(left, mult, minlength=n*n).reshape(n, n)
    b = np.bincount(right, signs*mult, minlength=n*n).reshape(n, n)
    A, B = (a+a.T)/2, (b+b.T)/2
    near(A, a, "symmetric A")
    near(B, b, "symmetric B")
    hp = np.einsum("ij,jkl->ikl", A, psi)+np.einsum("ij,kjl->kil", B, psi)
    residual = hp-np.vdot(psi, hp).real*psi
    return np.dot(weights, f), 2*residual, A, B


def check_state(psi, lam):
    v, g, A, B = potential(psi, lam)
    r, s = reduced(psi)
    v0, g0, A0, B0 = potential(psi, 0.)
    ideal = K/2*(r@r+s@s)+np.einsum("i,ij,j->", r, W, s)
    near(v0, ideal, "completed square")
    for H, H0, r0 in [(A, A0, r), (B, B0, s)]:
        need(np.linalg.norm(H-H0) <= 64*K*lam**2+1e-10, "log derivative")
        need(np.linalg.norm(H-K*r0.reshape(n, n), 2) <= K*eta/4, "perturbation")
    need(np.linalg.norm(g-g0) <= 256*K*lam**2+1e-10, "uniform tangent bound")
    need(v >= v0-1e-10 and v-v0 <= 64*K*lam**2, "uniform price bound")
    a, U = np.linalg.eigh(A)
    b, V = np.linalg.eigh(B)
    gap = min(a[-1]-a[-2], b[-1]-b[-2])
    need(np.linalg.norm(psi[-1, -1])**2 >= .5+eta, "reserve")
    need(gap >= K*eta, "local gaps")
    top = np.outer(U[:, -1], V[:, -1])
    spectator = np.einsum("ij,ijk->k", top, psi)
    alpha = np.linalg.norm(spectator)
    need(alpha**2 >= eta, "common top weight")
    closest = top[:, :, None]*normed(spectator)
    dist = np.linalg.norm(closest-psi)
    need(dist <= np.linalg.norm(g)/(gap*np.sqrt(2*eta))+1e-12, "spectral projection")
    d = rng.normal(size=psi.shape)+1j*rng.normal(size=psi.shape)
    d = normed(d-np.vdot(psi, d).real*psi)
    h = 2.**-15
    vals = [potential(normed(psi+k*h*d), lam)[0] for k in (-2, -1, 1, 2)]
    actual = (vals[0]-8*vals[1]+8*vals[2]-vals[3])/(12*h)
    near(actual, np.vdot(g, d).real, "joint derivative", 2.e-8)
    return gap, dist, alpha**2


def test():
    u = np.zeros(3)
    x, y = .37, -.45
    ell = np.array([-.5*x*x*y, -x, -1.])
    v = unit(raw(x, y, u, ell))
    prod = np.outer(v, v)[:, :, None]
    other = unit(raw(.21, .5, .15*rng.normal(size=3), .2*rng.normal(size=3)))
    two = np.outer(v, other)
    near(potential(two[:, :, None], 0.)[0]-K,
         np.einsum("i,ij,j->", two.ravel(), old, two.ravel()), "previous functional")
    k = next(i for i in range(100) if p**i <= 1/n)
    lam = z*q0*p**(3+k)/(1-z*q0)
    print("M", n, "K", K, "names", int(2*4*n*sum(weights)), "lambda", lam)
    eps = 1.e-19j
    g = potential(prod, lam)[1][:, :, 0]
    directions = []
    for i in range(8):
        tangent = np.r_[x, y, u, ell]+eps*np.eye(8)[i]
        dv = unit(raw(tangent[0], tangent[1], tangent[2:5], tangent[5:])).imag/eps.imag
        directions.append(dv)
        for t in (np.outer(dv, v), np.outer(v, dv)):
            near(n*n*np.vdot(g, t), np.r_[2*x*y, x*x, np.zeros(6)][i],
                 "independent field and reaction rows", 2e-9)
    normal = np.outer(directions[6], directions[3])
    previous = 4*n*n*np.einsum("i,ij,j->", normal.ravel(), old, prod.ravel())
    near(previous, 1., "old normal obstruction")
    near(np.vdot(g, normal), 0., "full normal")
    P = eye-np.outer(v, v)
    near(np.einsum("ij,jk,kl->il", P, g, P), 0., "whole normal block")
    print("original normal", previous, "new", np.vdot(g, normal))
    gap, prob = [], []
    for t in (.03, .15, .3, .45, .55):
        for _ in range(6):
            psi = rng.normal(size=(n, n, 3))+1j*rng.normal(size=(n, n, 3))
            psi[-1, -1] = 0.
            psi = t*normed(psi)
            psi[-1, -1] = np.sqrt(1-t*t)*normed(rng.normal(size=3)+1j*rng.normal(size=3))
            h, _, b = check_state(psi, .003)
            gap.append(h)
            prob.append(b)
    print("30 complex joint states, min gap", min(gap), "min top probability", min(prob))
    # Without a reserve the unused slots support a second stationary branch.
    bell = np.zeros((n, n, 2))
    bell[9, 9, 0] = bell[10, 10, 1] = 1/np.sqrt(2)
    near(potential(bell, lam)[1], 0., "reserve cannot be removed")
    near(np.linalg.norm(reduced(bell)[0])**2, .5, "mixed marginal")
    print("low reserve: stationary entanglement verified")


if __name__ == "__main__":
    test()
