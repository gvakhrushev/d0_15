"""Finite controls for §7ib. Run with python3 -B or python3 -OB.

Exact identities and counterexamples followed by numerical stress checks.
Neither execution selects or verifies a physical Cost-Info law.
"""
import math
from itertools import product

import numpy as np
import sympy as sp

p = (sp.sqrt(5) - 1) / 2
z = sp.Rational(1, 2**20)


def need(statement, label):
    if not statement:
        raise ArithmeticError(label)


def zero(expr, label):
    if isinstance(expr, sp.MatrixBase):
        for elt in expr:
            zero(elt, label)
    else:
        need(sp.simplify(sp.expand(expr)) == 0, label)


def close(x, y, label):
    need(np.allclose(x, y, rtol=3e-10, atol=5e-12), label)


def gram_and_touch():
    # Two sectors of dimension two with a non-scalar normalizer.
    I = sp.eye(2)
    j = sp.sqrt(p) * I.col_join(p * I)
    r0, r1 = sp.Rational(4, 5), sp.Rational(3, 5)
    v = (r0*I).col_join(r1*I)
    h = sp.sqrt(p)*(r0+p*r1)
    s = h**2
    H = sp.diag(*([h*sp.sqrt(p)/r0]*2 + [h*sp.sqrt(p)*p/r1]*2))
    W = v*sp.Matrix([[2, -1], [0, 3]])
    dW = sp.Matrix([[1, 3], [2, -2], [4, 1], [-2, 5]])
    A = W.T*W
    P = j*j.T
    E = (1-z)*sp.eye(4)+z*P
    L = W.T*E*W
    zero(v.T*P*v-s*I, "IB7 supported passive mass")
    zero(j.T*H.inv()*j-I, "IB8")
    zero((H-P)*W, "IB11")
    zero(L-((1-z)+z*s)*A, "IB3-4 scalar return")
    zero(L.det()-((1-z)+z*s)**2*A.det(), "IB4")
    K = W*A.inv()-E*W*A.inv()/((1-z)+z*s)
    zero(W.T*K, "IB6")
    dG = dW.T*(H-s*sp.eye(4))*W+W.T*(H-s*sp.eye(4))*dW
    dC = dW.T*(P-s*sp.eye(4))*W+W.T*(P-s*sp.eye(4))*dW
    zero(dG-dC, "IB14")
    need(sp.simplify(dC[0, 1]) != 0, "nondiagonal displacement")
    zero(2*sp.trace(K.T*dW)*((1-z)+z*s)+z*sp.trace(A.inv()*dG), "IB15")
    reflected = sp.diag(1, 1, -1, -1)*W
    zero(reflected.T*H*reflected-W.T*H*W, "same recorded frequencies")
    need(sp.simplify(sp.trace(reflected.T*(H-P)*reflected)) > 0,
         "opposite relative amplitude violates IB13")
    A1, B1 = sp.diag(1, 2), sp.diag(0, 2)
    need(B1.trace()/A1.trace() == sp.Rational(2, 3) != sp.Rational(1, 2),
         "midpoint detects biased normalization")


def terminal_and_port():
    q, x, c = sp.symbols("q x c", positive=True)
    zero(sp.diff(p*(1-q)+p**3*q+2*p**2*sp.sqrt(q*(1-q)), q, 2)
         + p**2/(2*(q*(1-q))**sp.Rational(3, 2)), "IB23")
    poly = 1+x**2+2*c*x
    zero(sp.diff(-sp.diff(poly, x)/poly, c)+2*(1-x**2)/poly**2, "IB30")
    a = sp.sqrt(p)
    G = sp.Matrix([[a, -p], [p, a]])
    J = sp.diag(*([sp.Matrix([[0, -1], [1, 0]])]*2))
    S = sp.diag(sp.eye(4), J)
    Z = sp.diag(1, -1)
    zero(S**2-sp.kronecker_product(Z, sp.eye(4)), "SourceI port sign")
    R = Z*G**2*Z
    zero(R*G**2-sp.eye(2), "positive inverse")
    v = sp.Matrix([a, p])
    words = [R.T*Z*R, R, Z]
    parts = [sp.zeros(2, 1), sp.zeros(2, 1)]
    for bits in product([0, 1], repeat=3):
        y = v
        for bit, gate in zip(bits, words):
            if bit:
                y = gate*y
        zero(y.dot(y)-1, "unit port column")
        parts[bits[1]] += p**(bits[0]+bits[2])*y
    left, right = [u.applyfunc(sp.simplify) for u in parts]
    U = sp.eye(2)+p*Z
    zero(left-U*R.T*U*R*v, "IB33 first branch")
    zero(right-U**2*R*v, "IB33 second branch")
    contrast = sp.simplify(p**3*right.dot(right)-p*left.dot(left))
    need(contrast > 0, "IB33 sign reversal for frozen port")
    print("IB33 exact derivative after common positive factor:", contrast)


def matrix_variations():
    # SU(3) stationarity without U(3) stationarity at q=1/2.
    I = sp.eye(3)
    V = (-1+sp.sqrt(3)*sp.I)/2*I
    zero(V.det()-1, "special unitary")
    H = I+p*V  # common positive source multiplier suppressed
    X, Y = H, V.H*H
    zero((X-X.H)+p*(Y-Y.H), "IB35 trace constraint")
    need(X != X.H, "nonvanishing skew part")
    for M in [X, Y]:
        zero(M-M.H-sp.trace(M-M.H)/3*I, "traceless reaction")
    need(sp.simplify(sp.re(sp.trace(X))+sp.re(sp.trace(Y))) > 0,
         "IB37 interior slope")
    alpha, beta = sp.symbols("alpha beta", positive=True)
    u, v = sp.eye(3), sp.diag(1, -1, -1)
    B = sp.Matrix([1, 0, 0, -1, 0, 0])/sp.sqrt(2)
    L = sp.Matrix([[1, 0, 0, 1, 0, 0]])/sp.sqrt(2)
    cold = lambda gate: (L*sp.kronecker_product(gate, sp.eye(2))*B)[0]
    zero(cold(alpha*u+beta*v)-beta, "IB40")
    gens = []
    for i in range(3):
        gens.append(sp.I*I[:, i]*I[:, i].T)
        for j in range(i):
            e = I[:, i]*I[:, j].T
            gens.extend([e-e.T, sp.I*(e+e.T)])
    need(len(gens) == 9, "full local unitary basis")
    for g in gens:
        for gate in (u, v):
            zero(sp.re(cold(gate*g)), "IB40 local stationarity")
    Z = L.T*B.T-B*L
    zero(Z+Z.T, "ambient generator")
    zero((L*Z*B)[0]-1, "IB40 exposed direction")
    need(-z*p**3/(1-z+z*p**3/2) < 0, "IB40 reversed sign")


def mul(A, *rest):
    """Explicit contractions, including a finite check after each factor."""
    for B in rest:
        spec = ("i" if A.ndim == 1 else "ji") + (",i" if B.ndim == 1 else ",ik")
        A = np.einsum(spec, A, B, optimize=False)
        need(np.isfinite(A).all(), "finite product")
    return A


def factors(q):
    a = np.sqrt(float(p)*(1-q))
    b = np.sqrt(float(p)**3*q)
    da, db = -a/(2*(1-q)), b/(2*q)
    return a, b, da, db, -2*(da+db)/(a+b), -2*(da-db)/(a-b)


def memory_scores():
    # Every independent direction, including broken interchange symmetry.
    n = 6
    bits = np.array(list(product((0, 1), repeat=n)))
    masks = np.arange(2**(n-1))
    for common in (0.395, 0.456, 0.5):
        q = np.full(n, common)
        a, b, da, db, lo, hi = factors(q)
        P = np.prod(np.where(bits, q, 1-q), axis=1)
        mu = np.prod(np.where(bits, float(p)**3, float(p)), axis=1)
        score = bits/q-(1-bits)/(1-q)
        r = np.sqrt(mu*P)
        s = r.sum()**2
        h = r.sum()*np.sqrt(mu/P)
        close(mul(P, h), s, "IB9")
        need(0 < h.min() and h.max() <= 1+2e-13, "IB10")
        for mask in masks:
            times = [i for i in range(1, n) if mask >> (i-1) & 1]+[n]
            lengths = bits.cumsum(axis=1)[:, np.array(times)-1]
            D = np.all(lengths[:, None] == lengths[None, :], axis=2).astype(float)
            prob = mul(P, D, mu)
            close(prob, mul(r, D, r), "IB25")
            g = -mul(P*mul(D, mu), score)/prob
            close(g, -mul(r*mul(D, r), score)/prob, "IB25 independent tangent")
            need(np.min(g-lo) > -3e-12 and np.max(g-hi) < 3e-12, "IB29")
            if mask == 0:
                close(prob, sum(math.comb(n, k)**2*a[0]**(2*(n-k))*b[0]**(2*k)
                                for k in range(n+1)), "IB31")
        # Not an additive checkpoint, not symmetric under permutations.
        keys = [(sum(row), (row[1]+row[2]*row[4]) % 2) for row in bits]
        D = np.array([[int(k == l) for l in keys] for k in keys])
        nu = b/(a+b)
        cond = r*mul(D, r)/(mul(r, D, r))
        g = -mul(P*mul(D, mu), score)/(mul(P, D, mu))
        close(g-lo, (nu-mul(cond, bits))/(q*(1-q)), "IB27")
        need(abs(g-lo).sum() <= math.sqrt(n*math.log(len(set(keys)))/2) /
             min(q*(1-q)), "IB27 entropy bound")
        for signs in product((1, -1), repeat=n):
            sign = np.array(signs)
            close(-2*(da+sign*db)/(a+sign*b), np.where(sign == 1, lo, hi),
                  "IB17-19")
        # Noncommuting Q8 words on all four real Spin columns.
        i = np.array([[0, -1, 0, 0], [1, 0, 0, 0],
                      [0, 0, 0, -1], [0, 0, 1, 0]])
        j = np.array([[0, 0, -1, 0], [0, 0, 0, 1],
                      [1, 0, 0, 0], [0, -1, 0, 0]])
        close(mul(i, j), -mul(j, i), "Q8 noncommutativity")
        W = M = np.eye(4)
        for aa, bb, gate in zip(a, b, [i, j, -i, mul(i, j), -j, -np.eye(4)]):
            F = aa*np.eye(4)+bb*gate
            W, M = mul(F, W), mul(M, F.T, F)
        close(mul(W.T, W), M, "IB32")


def stability():
    # Near-stationary and far-from-stationary cases, also singular C.
    rng = np.random.default_rng(71281)
    adj = lambda x: x.conjugate().T
    norm = lambda x: np.linalg.norm(x, 2)
    rand = lambda m, n: rng.normal(size=(m, n))+1j*rng.normal(size=(m, n))
    for n, scale in product([2, 3, 5, 9], [0., 1e-7, 0.2, 2.]):
        for _ in range(12):
            eye = np.eye(n)
            U, V = [np.linalg.qr(eye+scale*rand(n, n))[0] for _ in range(2)]
            L, B = [np.diag(rng.uniform(.1, 1., n))+scale*rand(n, n)
                    for _ in range(2)]
            L[-1, :] = 0
            alpha, beta, da, db, lo, hi = factors(rng.uniform(.39, .5))
            A = alpha*U+beta*V
            C = mul(L, A, B)
            # Work with R_0=R to keep the scale of the check independent of z.
            R = np.linalg.inv((1-float(z))*eye+float(z)*mul(adj(C), C))
            H = mul(adj(L), C, R, adj(B))
            X, Y = mul(adj(U), H), mul(adj(V), H)
            w = np.trace(mul(adj(C), C, R)).real
            close(np.trace(mul(adj(A), H)), w, "IB35")
            need(w > 0, "nonzero actual gain")
            dev = []
            for T in (X, Y):
                K = (T-adj(T))/(2j)
                dev.append(norm(K-np.trace(K)/n*eye))
            delta = max(dev)
            m = math.sqrt((alpha+beta)/(alpha-beta))
            eps = n*delta*(m+2*(2*(n-1)*(alpha+beta)+beta*m)/(alpha-beta))
            value = -2*np.trace(da*X+db*Y).real
            gap = max(lo*w-value, value-hi*w, 0)
            need(gap <= (2*abs(db)+beta*hi)*eps+1e-11*w, "IB38-39")
            if scale == 0:
                close(value, w*lo, "IB36 at an exact stationary point")



def delayed_clock():
    # One canonical birth. In the frame of v the terminal rotation
    # is a two-plane rotation with a one-dimensional complement.
    t, power = sp.symbols("t power", positive=True)
    a, b = (1-t*t)/(1+t*t), 2*t/(1+t*t)
    w = a-power*b*b/(1-power*a)
    defect = (1-power**2)*b*b/(1-power*a)**2
    zero(sp.cancel(1-w*w-defect), "IB45 defect")
    zero(sp.cancel(sp.diff(1-w*w, t)-sp.diff(defect, t)), "IB48 derivative")
    direct = p-p*p
    cross = 2*p*sp.sqrt(p)
    zero(direct**2+cross**2-1, "actual Golden final gates")
    for l in (2, 8, 14, 20):
        series = -p**l*cross**2/(1-p**l*direct)
        need(sp.simplify(series**2-p**(2*l)*cross**2/(1-p**2)) < 0,
             "IB46 actual clock bound")
        # Independently build the RAW clock in physical coordinates.
        # S squared is Z. Count both calls, so each identity uses six gates.
        P = float(p)
        G = np.array([[math.sqrt(P), -P], [P, math.sqrt(P)]])
        S = np.diag([1., 1j])
        gates = [G, S, S, G, S, S]*((l-2)//6)+[G, G]
        v = G[:, 0:1]
        T = np.zeros((1+2*l, 1+2*l), dtype=complex)
        T[1:3, 0:1] = v
        U = np.zeros((len(T), l+1), dtype=complex)
        U[0, 0], U[1:3, 1:2] = 1., v
        for j, gate in enumerate(gates[:-1]):
            k = 1+2*j
            T[k+2:k+4, k:k+2] = gate
            U[k+2:k+4, j+2] = mul(gate, U[k:k+2, j+1])
        T[:1, -2:] = mul(v.T, gates[-1])
        T[1:3, -2:] = mul(np.eye(2)-mul(v, v.T), gates[-1])
        eye = np.eye(len(T))
        close(mul(T.conj().T, T), eye, "G6")
        close(mul(U.conj().T, U), np.eye(l+1), "G7")
        Q = eye-mul(U, U.conj().T)
        A, B = mul(U.conj().T, T, U), mul(U.conj().T, T, Q)
        L, D = mul(Q, T, U), mul(Q, T, Q)
        F = mul(L.conj().T, L)
        close(F[-1, -1], float(cross**2), "IB43 exit")
        close(A[0, -1], float(direct), "direct")
        total = np.zeros_like(A)
        survival = L.copy()
        for k in range(3*l):
            kernel = mul(B, survival)
            expected = np.zeros_like(A)
            if (k+1) % l == 0:
                expected[0, -1] = -float(cross**2*direct**((k+1)//l-1))
            close(kernel, expected, "first return delay and phase")
            total += mul(kernel.conj().T, kernel)
            survival = mul(D, survival)
            close(total+mul(survival.conj().T, survival), F, "IB43 finite cap")
        W = A+P*mul(B, np.linalg.solve(eye-P*D, L))
        close(W[0, -1], float(direct+series), "IB45 index k+1")
        close(np.linalg.det(mul(W.conj().T, W)), abs(W[0, -1])**2, "IB49")
        eta = P**l/math.sqrt(1-P**2)
        if eta < float(direct):
            need(abs(2*math.log(abs(W[0, -1]/float(direct)))) <=
                 2*eta/(float(direct)-eta), "IB50")
        if l >= 10:
            need(abs(F[-1, -1]) > .9, "finite window misses large mass")
    c = sp.symbols("c", positive=True)
    zero(-sp.diff(sp.log(c), c) + (1-z+z*c)/(z*c) *
         sp.diff(sp.log(1-z+z*c), c), "IB51")
    need(0 < p**18 < p**16 < 1, "loop floor")


def time_records():
    P = np.array([.12, .18, .11, .59])
    logbase = math.log(float(1/p))
    logp = lambda x: np.log(x)/logbase
    cost = np.array([5., 6., 57., 69.])
    H = lambda u: -mul(u, logp(u))
    info = cost+logp(P)+2*H(P)-mul(P, cost)
    close(mul(P, info), H(P), "GAIN")
    R = P[:2]/P[:2].sum()
    close(mul(P, cost)-mul(R, cost[:2]),
          2*H(P)+logp(P[:2].sum())-H(R)-mul(R, info[:2]), "IB54")
    need(mul(R, info[:2]) < 0, "delay violates nonnegative direct gain")

    # Preserve the observed masses exactly, change the hidden law.
    for gap in [2, 10, 40, 80]:
        u = np.array([.999, .001])
        gains = np.array([0., float(logp((float(p)**(-gap)-u[0])/u[1]))])
        v = u*float(p)**(gap-gains)
        close(v.sum(), 1., "equal observed masses")
        close(mul(u, gains)+mul(u, logp(u/v)), gap, "IB56")
        tv = np.sum(abs(v-u))/2
        need(tv+1e-12 >= (1-float(p)**gap)*(1-mul(u, gains)/gap), "IB57")
        need(tv > .5, "visible match hides a discrepancy")


if __name__ == "__main__":
    gram_and_touch()
    terminal_and_port()
    matrix_variations()
    memory_scores()
    stability()
    delayed_clock()
    time_records()
    print("IB controls passed. Full physical valuation remains open.")
