"""JB1–5. One label-blind WORK test, compatible overlap and RC3 return."""
from math import sqrt
from pathlib import Path

import numpy as np

from check_retained_input import G, Z, a, close, k, need, nps, p, prior, v

need(prior.blob(Path(__file__).with_name("check_retained_input.py")) ==
     "ec32d051bd7cf899f75444605138d69e709d7935", "IW input")

mu = np.array([p**2, p**3])


def mul(left, right):
    return np.einsum("ij,jk->ik", left, right)


def measured(Y, effects):
    """One POVM for both columns, with the actual subnormalized masses."""
    close(sum(effects), np.eye(len(Y)), "JB1 completeness")
    A = []
    for effect in effects:
        close(effect, effect.T, "JB1 symmetric effect")
        need(np.linalg.eigvalsh(effect).min() >= -1.e-12, "JB1 positive effect")
        block = mul(Y.T, mul(effect, Y))
        need(block[0, 1]**2 <= block[0, 0]*block[1, 1]+1.e-13, "JB1 branch bound")
        A.append(np.diag(block))
    return np.array(A)


def peak(f, overlap):
    gram = np.diag(mu)
    gram[0, 1] = gram[1, 0] = sqrt(mu.prod()/f.prod())*overlap
    low, high = np.linalg.eigvalsh(gram)
    return high, high-low


def compatible(A, Y):
    f = A.sum(axis=0)
    close(np.sum(Y**2, axis=0), f, "JB1 column masses")
    c = np.sqrt(A.prod(axis=1)).sum()
    inner = Y[:, 0]@Y[:, 1]
    need(abs(inner) <= c+1.e-12, "JB1 common test bound")
    ratio = np.clip(inner/c, -1., 1.) if c else 0.
    # Isometry on span(Y). For a larger ambient space, assign the unused
    # orthogonal complement to outcome zero without using a record label.
    target = np.zeros((len(A), 2, 2))
    target[:, 0, 0] = np.sqrt(A[:, 0])
    target[:, 0, 1] = ratio*np.sqrt(A[:, 1])
    target[:, 1, 1] = sqrt(1-ratio**2)*np.sqrt(A[:, 1])
    V = mul(target.reshape(-1, 2), np.linalg.pinv(Y))
    close(mul(V, Y), target.reshape(-1, 2), "JB2 isometry on both inputs")
    close(mul(V.T, mul(V, Y)), Y, "JB2 span preserved")
    effects = [mul(block.T, block) for block in V.reshape(len(A), 2, -1)]
    effects[0] += np.eye(len(Y))-mul(V.T, V)
    close(measured(Y, effects), A, "JB2 recovered law")
    vals, axes = np.linalg.eigh(mul(Y*(mu/f), Y.T))
    best = np.sum(mu*np.sum(axes[:, -1, None]*Y, axis=0)**2/f)
    close(best, vals[-1], "JB3 optimal passive axis")
    close(best, peak(f, inner)[0], "JB3 two-column reduction")
    optimum = peak(f, c)[0]
    need(0 < best <= optimum+1.e-12, "JB3 compatible maximum")
    return best, optimum


def common_test():
    rng = np.random.default_rng(33481)
    compatible(np.diag([.2, .8]), np.diag(np.sqrt([.2, .8])))
    compatible(np.outer([.3, .7], [.4, .6]), np.outer(v, np.sqrt([.4, .6])))
    for d, count in ((2, 2), (5, 3), (9, 6)):
        Y = rng.normal(size=(d, 2))
        Y /= np.linalg.norm(Y)
        test = np.linalg.qr(rng.normal(size=(count*d, d)))[0]
        effects = [mul(block.T, block) for block in test.reshape(count, d, d)]
        compatible(measured(Y, effects), Y)
        A = rng.uniform(.1, 1., size=(count, 2))
        A /= A.sum()
        f = A.sum(axis=0)
        c = np.sqrt(A.prod(axis=1)).sum()
        U = np.linalg.qr(rng.normal(size=(d, 2)))[0]
        for r in (-1., -.37, 0., .51, 1.):
            gram = np.array([[f[0], r*c], [r*c, f[1]]])
            best, optimum = compatible(A, mul(U, np.linalg.cholesky(gram).T))
            if abs(r) == 1:
                close(best, optimum, "JB3 both overlap signs attain the bound")
            else:
                need(best < optimum, "JB3 unsaturated overlap")
        # With the label, parallel columns reproduce A by separate coins.
        parallel = np.outer(U[:, 0], np.sqrt(f))
        for i in range(2):
            effects = [mass*np.eye(d)/f[i] for mass in A[:, i]]
            close(measured(parallel, effects)[:, i], A[:, i], "JB4 label leak")
        need(parallel[:, 0]@parallel[:, 1] > c, "JB4 no common reader")
        close(peak(f, sqrt(f.prod()))[0], mu.sum(), "JB4 unrestricted maximum")

    def table(Q):
        return np.array([[p*(1-Q), p*p*(1-Q)], [p*p*Q, p*Q]])

    for power in (8, 9):
        bank = np.linalg.matrix_power(G, power)
        amp = bank@v
        Q = amp[1]**2
        need(.064 < Q < .194, "JB5 actual bank in band")
        # Original event WORK after the inverse. The common event effect
        # is pulled through that inverse and never consults the report.
        undo = bank.T@Z
        Y = undo@(amp[:, None]*np.stack([v, v[::-1]]))
        effects = [np.outer(col, col) for col in undo.T]
        close(measured(Y, effects), table(Q), "JB5 single event test")
        best, optimum = compatible(table(Q), Y)
        close(best, optimum, "JB5 saturated event WORK")
        # The physical 0/10 tails are separate from this WORK. Keeping
        # them inside the reader input still gives the law, but can cost overlap.
        f, residual = nps(power)
        full = residual.T*np.sqrt(f)
        close(measured(full, [np.kron(L, np.eye(2)) for L in effects]),
              table(Q), "JB5 actual E0 and unobserved zero tail")
        need(full[:, 0]@full[:, 1] < a*p, "JB5 tail is not the bare event")

    for Q in (.064, .107, .194):
        A = table(Q)
        f = A.sum(axis=0)
        q = f[1]
        close(q, p*p+k*Q, "JB5 head calibration")
        c = np.sqrt(A.prod(axis=1)).sum()
        close(c, a*p, "JB5 constant overlap")
        _, gap = peak(f, c)
        close(gap**2, (mu[0]-mu[1])**2+4*mu.prod()*c*c/f.prod(), "JB5 gap")
        need(gap > mu[0]-mu[1] > 0, "JB5 nondegenerate axis")
        dQ = -.73
        expected = -mu.prod()*c*c*(1-2*q)*k*dQ/(gap*f.prod()**2)

        def value(t):
            A = table(Q+t*dQ)
            return peak(A.sum(axis=0), np.sqrt(A.prod(axis=1)).sum())[0]

        step = 1.e-5
        close((value(step)-value(-step))/(2*step), expected, "JB5 moving Q", 1.e-9)
        need(expected*dQ < 0, "JB5 strict sign")


def calibrated_reader():
    """JB9–11 and JB21–25. Same terminal weights, one measured pointer."""
    ell = np.array([sum(v[x]**2*v[x ^ i]*(p+(-1)**i*p*p)/2
                        for x in (0, 1)) for i in (0, 1)])
    alpha = (1+p**9)/2
    b = alpha**2*p*v**2*ell**2
    need(b[0] > b[1] > 0, "JB9 nondegenerate weights")

    def table(Q, t):
        theta = np.arctan2(p, a)
        d = np.array([np.sin(theta+t)**2, np.cos(theta-t)**2])
        return np.array([1-Q, Q])[:, None]*np.stack([1-d, d], axis=1)

    def ratio(A):
        return np.sqrt(A.prod(axis=1)).sum()**2/A.sum(axis=0).prod()

    def spectral(r):
        M = np.diag(b)
        M[0, 1] = M[1, 0] = sqrt(r*b.prod())
        return np.linalg.eigvalsh(M)[1]

    step = 1.e-5
    for Q in (.064, .134, .194):
        def three(t):
            A = table(t, 0.)
            flip = A.copy()
            flip[:, 1] = A[::-1, 1]
            both = np.vstack([np.diag(row) for row in A])
            return np.array([ratio(X) for X in (A, flip, both)])
        T = Q*(1-Q)
        u = p**3+p**6*T
        close(three(Q), np.array([p**3, T, 0])/u, "JB10 event, verdict, both")
        close((three(Q+step)-three(Q-step))/(2*step),
              p**3*(1-2*Q)/u**2*np.array([-p**6, 1., 0.]), "JB11 signs", 1.e-8)
        for mass in (.31, .5, .72):
            def value(z):
                t = (np.arcsin((2*mass-1)/np.hypot(2*a*p, k*(2*z-1)))
                     - np.arctan2(k*(2*z-1), 2*a*p))/2
                A = table(z, t)
                close(A[:, 1].sum(), mass, "JB21 fixed law")
                close(1-ratio(A), k*k*z*(1-z)/(mass*(1-mass)), "JB22 determinant")
                return spectral(ratio(A))
            gap = 2*value(Q)-sum(b)
            slope = b.prod()*k*k*(1-2*Q)/(gap*mass*(1-mass))
            close((value(Q-step)-value(Q+step))/(2*step), slope,
                  "JB23–24 constrained derivative", 1.e-10)
            need(slope > 0, "JB25 gain")


if __name__ == "__main__":
    common_test()
    calibrated_reader()
    print("JB1–5,9–11,21–25 common test, NPS2, signs and calibration OK. GR_closed=false")
