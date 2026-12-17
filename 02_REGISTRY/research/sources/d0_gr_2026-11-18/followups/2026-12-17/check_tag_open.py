"""Check the addressed tester and the full open-port covector.
Every input signal is computed before conditioning on success.
"""
from math import cos, fsum, sin, sqrt

import numpy as np

from check_tag_coverage import adj, close, frame, gram, mat, need, norm2, p, pro, tr, z
from check_tag_stationary import J1, j, op, proj, rot

lo, hi = p**4, p**2
rng = np.random.default_rng(1201726)


def address(P, E, t, literal=False):
    d = len(P)
    n = round(tr(P))
    q = np.diag(P)
    m = 1-np.diag(E)
    r = 1-2*t*m
    a = np.outer(q, q)
    err = 2*p**3*a*(1-np.outer(r, r))
    if literal:
        pos = np.array([sqrt(1-t), sqrt(t)])
        neg = pos*[1, -1]
        x = [np.kron(P[:, i], pos) for i in range(d)]
        y = [np.kron(P[:, i], neg if m[i] else pos) for i in range(d)]
        # Distinct pairs retain their two old sharp address headers.
        for i in range(d):
            for l in range(d):
                u, v = np.kron(y[i], x[l]), np.kron(x[i], y[l])
                close(p**3*norm2(u-v), err[i, l], "direct bad tag")
                close(norm2(p*u+p*p*v), a[i, l]-err[i, l], "first old message")
                close(norm2(p*p*u+p*v), a[i, l]-err[i, l], "second old message")
    x0 = 1-a+err
    need(np.min(x0) > -1.e-12 and np.max(x0) < 1+1.e-12, "whole effect domain")
    slope = 4*p**3*a*(m[:, None]+m[None, :]-4*t*np.outer(m, m))
    L = tr(mat(P, np.eye(d)-E))
    close(np.sum(err), 8*p**3*t*L*(n-t*L), "all ordered pairs")
    close(np.sum(slope), 8*p**3*L*(n-2*t*L), "sum of derivatives")
    fee = 2*fsum(j(x0.ravel()))
    heat_free_end = 2*(4*d*n)**2*J1
    dp = 2*z*fsum((slope/(1-z*x0)).ravel())
    return fee, heat_free_end, dp, L


def tester(P, E, literal):
    I = np.eye(len(P))
    book = []
    for t in (lo, hi):
        rows = np.array([address(P, E, t, literal), address(I-P, I-E, t, literal)])
        book.append(np.sum(rows, axis=0))
    fee, end, deriv, distance = book[1]
    avg = (fee-book[0][0])/(hi-lo)
    d, n = len(P), round(tr(P))
    close(end, book[0][1], "terminal charges do not switch")
    close(distance, norm2(P-E), "both physical answers")
    count = d*distance/2+(n-d/2)**2
    need(avg/z+1.e-8 >= 16*p**3*(1-lo-hi)*count, "discrete price meter")
    need(deriv/z+1.e-8 >= 16*p**3*(1-2*hi)*count, "one actual slope")
    return avg, distance


def core(W, P, dW):
    F = np.eye(W.shape[1])-mat(adj(W), P, W)
    g = -mat(adj(dW), P, W)
    R = np.linalg.inv(np.eye(len(F))-z*F)
    return fsum(j(np.linalg.eigvalsh(F))), z*tr(mat(R, g+adj(g)))


def source(d, n, literal):
    I = np.eye(d)
    k = d//2
    E, Z = proj(d, k), 2*proj(d, k)-I
    W = frame(d, False)[:, :n]
    M = rng.normal(size=(d, d))
    dW = mat(M-M.T, W)
    m = op(dW)
    target, grad = core(W, E, dW)
    need(abs(grad/z) > .0001, "live field covector")
    peak = 0.
    cases = [pro(frame(d, False)[:, :i]) for i in range(d+1)]
    for angle in (0., .0001, .1, .42, 1.2):
        H = rot(d, 0, k, angle)
        G = rot(d, 0, k, -angle)
        cases.append(mat(H, E, adj(H)))
        close(mat(G, E, adj(G)), mat(Z, cases[-1], Z), "symmetric realization")
    for P in cases:
        contrast, S = tester(P, E, literal)
        a, g = core(W, P, dW)
        b, f = core(mat(Z, W), P, mat(Z, dW))
        err = abs(g+f-2*grad)
        need(err/z < 4*m*S/(1-z)**3+2.e-11, "resolvent response on arbitrary ranks")
        need(err/z < 10*m*contrast/(z*8*d*p**3*(1-hi-lo))+2.e-9,
             "actual field error paid by the switch")
        if S < 1.e-20:
            close([a/z, b/z], [target/z, target/z], "absolute selected cost")
        if S > 1.e-9:
            peak = max(peak, err/z/m/S)
    # Finite probes in every independent normal direction.
    for i in range(k):
        for l in range(k, d):
            def trial(h):
                V = rot(d, i, l, h)
                P = mat(V, E, adj(V))
                a, b = (core(mat(D, W), P, dW)[0] for D in (I, Z))
                return (a+b)/z, tester(P, E, False)[0]/z
            close(trial(.31), trial(-.31), "equal signed secants")
    print("width", d, "ranks 0 to", d, "old", n, "peak |error|/(z*M*S)", f"{peak:.7g}")

def write_bits(b):
    """Matrix on two setting wires: one CX from a known one to a selected address."""
    return np.eye(4)[:, np.arange(4) ^ (1 << (1-b))]


def program(bits, clear):
    G = np.array([[sqrt(p), -p], [p, sqrt(p)]])
    A = mat(G, G)
    I = np.eye(2)
    X = I[::-1]
    state = np.zeros(32)
    state[0] = 1.
    for k, b in enumerate(bits):
        slot = np.kron(write_bits(b), np.eye(4)) if not k else np.kron(np.eye(4), write_bits(b))
        state = mat(np.kron(slot, I), state)
    for k in (0, 1):
        for i in range(16):
            t = (i >> (2-2*k)) & 1
            x = X if t else I
            a = i*2
            state[a:a+2] = mat(x, adj(A), x, A, state[a:a+2])
    if clear:
        for k in (1, 0):
            slot = (np.kron(write_bits(bits[k]), np.eye(4)) if not k
                    else np.kron(np.eye(4), write_bits(bits[k])))
            state = mat(np.kron(slot, I), state)
        close(state[:2], np.linalg.matrix_power(G, 4*sum(bits))[:, 0], "both real settings")
        close(state[2:], 0, "bank restored on the whole old input")
    return state


def cleared():
    W = [program(x, True) for x in ((0, 0), (0, 1), (1, 0), (1, 1))]
    Z = [program(x, False) for x in ((0, 0), (0, 1), (1, 0), (1, 1))]
    close(W[1], W[2], "same setting, same old frame")
    close(norm2(Z[1]-Z[2]), 2., "without clearing, identical physical rotations are orthogonal")
    # A filter that combines the tape with the output reveals the distinction.
    F = pro(Z[1][:, None])
    close([norm2(mat(F, a)) for a in (Z[1], Z[2])], [1., 0.], "tape leakage on a free port")
    print("two loaded address settings, inverse load and equal effective columns")


def old_bit():
    # The columns realize the public compression of LB267. Both independent
    # sphere derivatives come from the arithmetic and two real input vectors.
    # Collision term and a local multiplication with its independent report.
    m = 8
    D = m*m*2
    e = np.eye(D)[0]
    alpha, k, q0 = p*.97, p*p*.97/32, 2*p**3
    c = q0*p*p/8
    def sym(x):
        return (x+adj(x))/2
    def slot(a, b):
        return sym(np.outer(np.eye(m)[a], np.eye(m)[b])).ravel()
    u, l = slot(0, 3)-slot(1, 2), slot(0, 6)
    table = np.eye(m*m)+np.outer(u, l)+np.outer(l, u)
    def unit(x):
        return x/np.linalg.norm(x)
    def old_frame(x):
        return np.eye(D)-2*np.outer(unit(e-x), unit(e-x))
    def score(x, y):
        a, b = (w.reshape(m, m, 2) for w in (x, y))
        r = sym(np.einsum("ijk,ljk->il", a, b)).ravel()
        s = sym(np.einsum("ijk,ilk->jl", a, b)).ravel()
        A = mat(table, s).reshape(m, m)
        B = mat(adj(table), r).reshape(m, m)
        F = float(np.dot(r, A.ravel()))
        S = alpha*float(np.dot(x, y))+k*F
        def act(v):
            return (np.einsum("ij,jlk->ilk", A, v)+np.einsum("ij,ljk->lik", B, v)).ravel()
        return S, alpha*y+k*act(b)-(S+k*F)*x, alpha*x+k*act(a)-(S+k*F)*y, F
    x = unit(rng.normal(size=D))
    y = unit(rng.normal(size=D))
    a, b = (unit(t-x*float(np.dot(t, x))) for t in (e, np.roll(e, 1)))
    b = unit(a+3*b)
    b = unit(b-y*float(np.dot(b, y)))
    def turn(h):
        return x*cos(h)+a*sin(h), y*cos(h)+b*sin(h)
    S, gx, gy, _ = score(x, y)
    bad = np.r_[mat(adj(old_frame(x)[:, 1:]), gx), mat(adj(old_frame(y)[:, 1:]), gy), 0.]
    r = np.linalg.norm(bad)
    q = q0*(1+p*S)
    # Work on the exact two-dimensional invariant plane of the old register.
    # The remaining 2*D-2 columns have common scalar effect q.
    n = 2*D
    def blocks(q1, r1):
        E = np.array([[q1, c*r1], [c*r1, q1]])
        N = np.linalg.cholesky(np.eye(2)-E).T
        Y = np.linalg.cholesky(E).T
        h = np.vstack([N, Y])
        close(gram(h), np.eye(2), "two public output amplitudes")
        return h
    W = blocks(q, r)
    P = proj(4, 2)
    Z = 2*P-np.eye(4)
    close(gram(mat(P, W))[0, 1], -c*r, "inaccessible previous mark")
    for sign in (1., -1.):
        H = W.copy()
        H[2:] *= sign
        close(gram(mat(P, H)), gram(mat(P, W)), "same retained bit")
    h0 = 1.e-5
    def pair(h, hidden):
        S1, g1, g2, _ = score(*turn(h))
        r1 = sqrt(norm2(g1)+norm2(g2))
        q1 = q0*(1+p*S1)
        R = blocks(q1, r1)
        vals = []
        for L in (R, mat(Z, R)):
            F = gram(mat(np.eye(4)-P, L))
            if hidden:
                F = np.diag(np.diag(F))
            vals.extend(j(np.linalg.eigvalsh(F)))
        val = fsum(vals)+2*(n-2)*j(q1)
        expected = 2*n*j(q1)
        if not hidden:
            expected -= 2*np.log1p(-(z*c*r1/(1-z*q1))**2)
        close(val/z, expected/z, "paired open-port determinant")
        return val
    derivative = float(np.dot(a, gx)+np.dot(b, gy))
    need(abs(derivative) > 1.e-4 and alpha > .3, "nonzero two-pass derivative")
    scale = 2*n*z*q0*p/(1-z*q)
    for hidden in (True, False):
        observed = (pair(h0, hidden)-pair(-h0, hidden))/(2*h0*scale)
        need(abs(observed-derivative) < 5.e-8, "both first derivatives on the old register")
    print("two-pass", n, "old inputs, both visibility choices, normalized derivative", f"{derivative:.9g}")


if __name__ == "__main__":
    cleared()
    for width in (4, 8, 16, 32):
        source(width, width//2, width <= 8)
    old_bit()
