"""Passive 0/10/11 probes on the single measured clock.

One return row A needs only AA* <= I. The determinant is the physical JK7
only for a unitary completion with W=0 (here the full projective router).
Numerical checks, including variants of the closing row, make no assertion
that a particular passive input, measurement or completion is compulsory.
"""
import numpy as np

import check_single_sign_clock_gauge as clock


p = (np.sqrt(5)-1)/2
mu = np.array([p, p**3, p**4])
r = 4
eye = np.eye(r)
need = clock.need


def same(x, y, message):
    need(np.allclose(x, y, atol=2e-12, rtol=2e-12), message)


def mul(a, b):
    # Direct small matrix products, including the sparse 384-row columns.
    return np.einsum("ij,jk->ik", a, b)


def mass(a):
    return np.vdot(a, a).real/r


def ports():
    """Use the actual split, helper birth and two CX, with Spin factored out."""
    word = clock.word(True)
    clock.measured(word)  # exact zero in 11, independently of roundoff below
    tick, _, _, _ = clock.clock(word, clock.leaves())
    n = clock.width

    def value(x):
        return sum(c*p**(i/2) for i, c in enumerate(x))

    def advance(state, steps):
        for _ in range(steps):
            out = {}
            for i, u in state.items():
                for j, weight in tick[i].items():
                    out[j] = out.get(j, 0.) + u*value(weight)
            state = out
        return state

    split = len(tick)-15*n-n
    final = [[split+n+(5*i+3)*n+x for x in range(2*n)] for i in range(3)]

    def blocks(state):
        return np.array([[state.get(x, 0.) for x in ids] for ids in final])

    old = advance({0: 1.}, 4)
    passive = blocks(advance({split+x: old[n-1+x] for x in range(n)}, 3))
    active = blocks(advance(old, len(word)+3))
    row = blocks({x: value(col[0]) for x, col in enumerate(tick) if 0 in col})
    same(row, passive, "actual RC1 adjoint on the root")
    same(np.sum(passive**2, axis=1), mu, "all passive addresses")
    f = np.sum(active**2, axis=1)
    same([f.sum(), f[2]], [1, 0], "active support")
    need(min(f[:2]) > 0, "two occupied leaves")

    def lift(i, vector):
        return np.kron(np.kron(np.eye(3)[i], vector)[:, None], eye)

    j = [lift(i, passive[i]/np.sqrt(mu[i])) for i in range(3)]
    leaves = [lift(i, active[i]/np.sqrt(f[i])) for i in range(2)]
    lam = np.array([mass(j[i].T @ leaf) for i, leaf in enumerate(leaves)] + [0.])
    L = np.hstack(leaves)
    for i, v in enumerate(j):
        compressed = mul(L.T, v)
        same(mul(compressed.T, compressed), lam[i]*eye, "IB155 scalar per address")
    return j, L, f, lam


def check(A, j, L, f, lam, unitary=True, scalar=True):
    gram = mul(A, A.conj().T)
    need(np.linalg.eigvalsh(gram)[-1] <= 1+1e-12, "row contraction")
    # A tag followed by a return, on the unfiltered passive input I/r.
    joint = np.array([mass(mul(A, np.sqrt(w)*v)) for w, v in zip(mu, j)])
    P = joint/mu
    # Two ONE-SIDED tests with bounded statistics on actual records.
    # Both score zero on failure. For eps=0 the lower bounds are exact.
    signs = np.array([1., -1.])
    coeff = (1+np.outer(signs, lam)) * (mu.min()/(2*mu))
    need(np.all((0 <= coeff) & (coeff <= 1)), "scores in [0,1]")
    scores = (coeff @ joint)*2/mu.min()
    h0 = lam @ mu
    deficit = 1+signs*h0-scores
    eps = max(0., deficit.max())
    delta = 1-scores.mean()
    g = signs @ scores/2
    same([delta, g], [1-P.sum(), lam @ P], "two scores")
    same(eps, delta+abs(g-h0), "both one-sided tolerances")
    need(delta >= -1e-12, "trace budget over all three addresses")
    delta = max(0., delta)
    J = np.hstack(j)
    X = mul(mul(A, J), J.T)
    Y = A-X
    same(mass(mul(X, L)), g, "orthogonal addresses and scalar compression")
    same(mass(Y)+1-np.trace(gram).real/r, delta, "missing row budget")
    C = mul(A, L)
    h = mass(C)
    # In normalized Hilbert-Schmidt space X*,Y* are orthogonal. The
    # eigenvalues of |A*><A*|-|X*><X*| are (b +/- sqrt(b²+4b(1-delta)))/2
    # with b=||Y||²/r <= delta. Both magnitudes increase with b.
    radius = np.sqrt(delta*(4-3*delta))/2
    need(abs(h-g-delta/2) <= radius+2e-12, "two-sided projection bound")
    if eps <= 1/3:
        # (sqrt(4d-3d²)-d)/2 increases up to d=1/3.
        need(abs(h-h0) <= (eps+np.sqrt(eps*(4-3*eps)))/2+2e-12,
             "error against the reference")
    excess = 2*np.sqrt(delta*((lam*(1-lam)) @ P))
    need(-excess-2e-12 <= h-g <= excess+delta+2e-12, "angle-sensitive bound")
    if scalar:
        same(mul(C, C.conj().T), h*eye, "scalar root return")
    if not unitary:
        return P, h
    # Coisometric rows extend to unitaries on the terminal defect space.
    # The full router fills the unused split direction, so W=0 in JK7.
    same(gram, eye, "row admits unitary completion")
    u = [mass(np.sqrt(w)*c) for w, c in zip(f[:2], np.hsplit(C, 2))]
    same(np.sum(u/f[:2]), h, "JK9 conditional returns")
    for z in (.37, 2.**-20):
        price = -np.linalg.slogdet((1-z)*np.eye(2*r)+z*mul(C.conj().T, C))[1]
        baseline = -r*(np.log1p(-z)+np.log1p(-z*(1-h)))
        if scalar:
            same(price, baseline, "JK9 determinant")
        else:
            # At fixed trace a spread of eigenvalues changes the logdet.
            need(-2e-12 <= price-baseline <= r*z*z*h*(1-h)/(2*(1-z)**2)+2e-12,
                 "second-order scalar approximation")
            if z == .37:
                need(price > baseline+1e-7, "trace alone misses the full determinant")
    return P, h


def main():
    j, L, f, lam = ports()
    B = sum(np.sqrt(w)*v for w, v in zip(mu, j))

    def probe(A, **kw):
        return check(A, j, L, f, lam, **kw)

    P, h = probe(B.T)
    same(P, mu, "saturated passive conditionals including 11")
    same(h, mass(mul(L.T, B)), "IB155 passive question on the reached support")
    same(h, lam @ mu, "calibrated return")
    need(abs(h-(lam*mu) @ f) > .01, "JF3 weights are different")
    phased = B.T-2*np.sqrt(mu[1])*j[1].T
    _, other = probe(phased)
    same(other, h, "independent phases")
    need(abs(mass(mul(phased, B))-mass(mul(B.T, B))) > .1, "coherent sum is phase sensitive")
    same(sum(mass(mul(phased, np.sqrt(w)*v)) for w, v in zip(mu, j)), mu @ mu,
         "dephased joint return is phase independent")

    # Same two scores with different address frequencies and Spin transports.
    changed = mu+.05*np.cross(np.ones(3), lam)
    A = sum(np.sqrt(w)*mul(np.roll(eye, i, 0), v.T) for i, (w, v) in enumerate(zip(changed, j)))
    P, other = probe(A)
    same(P, changed, "conditionals need not be prescribed separately")
    same(other, h, "two scores suffice")
    need(abs((P-mu) @ (lam*f)) > 1e-5, "two scores need not fix the JF archive")

    # Either lower bound alone can pass while h moves in the other direction.
    for sign in (1, -1):
        shifted = mu+sign*np.array([.04, 0., -.04])
        P, other = probe(sum(np.sqrt(w)*v.T for w, v in zip(shifted, j)))
        need((1+sign*lam) @ P > 1+sign*h and abs(other-h) > .01,
             "a single lower bound does not suffice")

    # Move exactly the 11 budget to a component invisible on j_0.
    k = (L[:, :r]-mul(j[0], mul(j[0].T, L[:, :r])))/np.sqrt(1-lam[0])
    for angle in (.001, .3, np.pi/2):
        tilted = B.T+np.sqrt(mu[2])*((np.cos(angle)-1)*j[2].T+np.sin(angle)*k.T)
        P, other = probe(tilted)
        same(P[:2], mu[:2], "0 and 10 alone do not constrain leakage")
        need(abs(other-h) > 1e-5, "lost 11 control changes h")
        probe(.91*tilted, unitary=False)

    # All three conditional averages are correct, but CC* is not scalar.
    shifts = np.array([.1, -.1, 0.])
    nonuniform = sum(mul(np.diag(np.sqrt(w+s*np.array([1, 1, -1, -1]))), v.T)
                     for w, s, v in zip(mu, shifts, j))
    same(probe(nonuniform, scalar=False)[0], mu, "averages do not fix each Spin axis")

    # Both universal endpoints are sharp for abstract two-plane probes.
    for d in (1e-6, .2, .99):
        a = np.sqrt([1-d, d])
        x = np.array([a[0], 0.])
        _, axes = np.linalg.eigh(np.outer(a, a)-np.outer(x, x))
        same((a @ axes)**2-(x @ axes)**2,
             (d+np.array([-1, 1])*np.sqrt(d*(4-3*d)))/2, "sharp endpoints")
    print("passive return, h =", h, "lambda =", lam)


if __name__ == "__main__":
    main()
