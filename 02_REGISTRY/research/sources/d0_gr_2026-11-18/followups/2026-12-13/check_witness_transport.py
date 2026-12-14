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


def raw_paths():
    # IB62. Use exact arithmetic for the stringent cutoffs.
    j, m = 937874, 579639
    need(5*(j-1)**2 < (2**21-2)**2 < 5*j*j < (2**21)**2 < 5*(j+1)**2,
         "unique candidate multiple of sqrt(5)")
    lo, hi = sp.Rational(6180339887498948, 10**16), sp.Rational(6180339887498949, 10**16)
    need(lo+lo**2 < 1 < hi+hi**2, "bounds for p")
    need(0 < m-j*hi < m-j*lo < 1-sp.Rational(916, 100000), "candidate")
    need((1-lo**4)**30 < sp.Rational(882, 100000), "excluded at M=30")

    def leaves(n, w="", cost=0):
        if cost >= n:
            yield w, p**cost
        else:
            for i in (0, 1):
                yield from leaves(n, w+str(i), cost+1+i)

    def table(n, maps):
        weights = dict(leaves(n))
        need(set(weights) == set(maps), "exact support of cut")
        zero(sum(weights.values())-1, "complete positive raw mass")
        return sum((weight*maps[w] for w, weight in weights.items()),
                   sp.zeros(*next(iter(maps.values())).shape))

    a = sp.sqrt(p)
    X = sp.Matrix([[0, 1], [1, 0]])
    Z = sp.diag(1, -1)
    J, I = X*Z, sp.eye(2)
    kron = sp.kronecker_product
    R = X+p*J
    zero(R*R-p*I, "IB63")
    prep = table(2, {"00": I, "1": X, "01": J})
    gate = table(3, {"000": kron(X, I), "01": sp.eye(4), "10": -sp.eye(4),
                     "001": kron(J, I), "11": kron(I, J)})
    zero(prep-p**2*(I+R), "IB65 prefix")
    zero(gate-p**3*(kron(R, I)+p*kron(I, J)), "IB65 all G columns")
    flip = kron(I, X)
    det = table(3, {"000": flip, "01": flip, "10": -flip, "001": flip, "11": -flip})
    zero(det-p**3*flip, "IB65 all deterministic columns")
    # Multiply w by p*a to avoid negative powers.
    for sign in [1, -1]:
        w = sp.Matrix([p*a, sign])
        V = kron(w, I)
        zero(prep*w-p**2*(1+sign*a)*w, "IB66 prep")
        zero(gate*V-p**3*V*(sign*a*I+p*J), "IB66 both sectors")
    zero(p**3-1+p*(p**3+1), "overlap -p")
    need(81*lo > 49, "delta_1 < 1/8")
    need(2*p**6 > 0, "retained extra leaves in IB65")

    P, A = float(p), float(a)
    Rp, Gp = np.array(prep, float), np.array(gate, float)/P**3
    scale = math.sqrt(1+P**(-3))
    up, um = (np.array([[1.], [s*P**(-1.5)]])/scale for s in (1, -1))
    cx = np.eye(4)[[0, 1, 3, 2]]
    local = np.array(J, float)
    tests = np.diag([0., 1., 1., 0.])
    # Tensor order is auxiliary coordinate, input data, target.
    pair = np.kron(Gp, np.eye(2)).reshape((2,)*6).transpose(0, 2, 1, 3, 5, 4).reshape(8, 8)
    for n in [1, 3, 6, 10]:
        delta = ((1-A)/(1+A))**n
        s = (P**2*(1+A))**n*scale/2
        prefix = np.array([[1.], [0.]])
        for _ in range(n):
            prefix = mul(Rp, prefix)
        # Two input columns, rectangular birth and a noncommuting word.
        W = np.kron(prefix/s, np.eye(4)[:, [0, 2]])
        V = [np.eye(4)[:, [0, 2]] for _ in range(2)]
        for i in range(301):
            if i % 3 == 1:
                W = mul(np.kron(np.eye(2), cx), W)
                V = [mul(cx, v) for v in V]
            else:
                W = mul(pair, W)
                V = [mul(np.kron(np.eye(2), t*A*np.eye(2)+P*local), v)
                     for t, v in zip((1, -1), V)]
            if i not in (0, 2, 30, 300):
                continue
            close(W, np.kron(up, V[0])+delta*np.kron(um, V[1]), "IB66 full word")
            gram = mul(W.T, W)
            effect = mul(W.T, np.kron(np.eye(2), tests), W)
            target = mul(V[0].T, tests, V[0])
            z0 = float(z)
            cost = math.log(np.linalg.det(gram))-math.log(np.linalg.det(gram-z0*effect))
            J0 = -math.log(np.linalg.det(np.eye(2)-z0*target))
            need(abs(cost-J0) < 8*z0*delta/(1-z0)+1e-14, "IB68 full determinant")
            mu = 1-(1-P**6)*target[0, 0]
            actual = gram[0, 0]-(1-P**6)*effect[0, 0]
            need(abs(math.sqrt(mu)-math.sqrt(actual)) < delta+1e-13, "IB71 absolute")


def both_exits():
    a = sp.sqrt(p)
    G = sp.Matrix([[a, -p], [p, a]])
    v = G[:, 0]
    zero(G.T*v-sp.Matrix([1, 0]), "IB74 unchanged")
    zero(G.T*sp.diag(1, -1)*v-sp.Matrix([p**3, -2*a*p]), "IB74 sign")
    zero(1-p**6-4*p**3, "IB74 total")
    d = 1-p**6
    x, t = sp.symbols("x t", positive=True)
    mu = 1-x+x*(p**6+t*4*p**3)
    zero(mu-(1-(1-t)*d*x), "IB75 retain both exits")
    zero(sp.diff(mu, x)+(1-t)*d, "IB75 sign")
    zero(mu.subs(t, 1)-1, "no charge distinction")
    base = math.log(1/float(p))
    for q in [.39, .41, .49]:
        P = np.array([1-q, q])
        C = np.array([1., 2.])
        info = -np.log(P)/base
        H = mul(P, info)
        calibrated = H+C-mul(P, C)
        close(calibrated[1]-info[1], (1-q)*(1+math.log(q/(1-q))/base), "IB80")
        need(calibrated[1] > info[1], "IA87 bound exceeded")
        for nu in [1, 2]:
            for gain in [calibrated, info]:
                w = P*float(p)**(nu*(C-gain))
                Q = w/w.sum()
                div = mul(P, np.log(P/Q))/base
                close(-math.log(w.sum())/(nu*base), mul(P, C-gain)-div/nu, "IB77")
                u = Q/P-1
                eta = max(abs(u))
                need(eta < 1 and -1e-14 <= div <= mul(P, u*u)/(2*base*(1-eta)**2)+1e-14,
                     "IB78")
        if q == .39:
            h = -float(d)*math.log(float(d)) - float(p**6)*math.log(float(p**6))
            need(0 < base+math.log(q/(1-q)) < h, "joint gain reverses sign")


def minimum_price():
    ell = math.log(1/float(p))
    for nu in [1, 2, .5, 2/3]:
        # Construct a completion from the capacity inequalities.
        for q in [[.39], [.399, .407, .49], [.41, .425, .432, .449, .5]]:
            xs = np.array(list(product((0, 1), repeat=len(q))))
            P = np.prod(np.where(xs, q, 1-np.array(q)), axis=1)
            S = np.sum(1+xs, axis=1)+np.log(P)/ell
            base = -math.log(mul(P, np.exp(-nu*ell*S)))/(nu*ell)
            mean = mul(P, S)
            close(S.max(), sum(2+math.log(u)/ell for u in q), "IB86")
            gaps = [1+math.log(u/(1-u))/ell for u in q]
            close(S.max()-S, mul(1-xs, np.array(gaps)), "IB86 overhead")
            V = sum(x*x for x in gaps)
            for eps in [0, 1e-5, .02, .4, .9]:
                def cap(t):
                    return P*np.exp(nu*ell*(t-S))
                def loss(t):
                    return np.maximum(0, P-cap(t)).sum()
                lo, hi = base, max(S)
                for _ in range(70):
                    mid = (lo+hi)/2
                    if loss(mid) > eps:
                        lo = mid
                    else:
                        hi = mid
                U = cap(hi)
                extra = np.maximum(U-P, 0.)
                Q = np.minimum(P, U)
                if extra.sum() > 0:
                    Q += extra*(loss(hi)/extra.sum())
                w = np.log(U/Q)/(nu*ell)
                need(w.min() > -1e-12, "IB84 nonnegative")
                close(Q.sum(), 1, "IB84 total")
                need(np.abs(Q-P).sum()/2 <= eps+1e-12, "IB81 error")
                close(mul(P, np.exp(-nu*ell*(S+w))), math.exp(-nu*ell*hi), "IB81 charge")
                if nu < 1:
                    post = S+w+np.log(Q/P)/ell
                    close(Q/P, np.exp((nu/(1-nu))*ell*(hi-post)), "posterior information")
                if eps == 0:
                    close(hi, max(S), "IB83")
                else:
                    l = mean-math.sqrt(V/2*math.log(2/(1-eps)))-math.log(2/(1-eps))/nu/ell
                    r = mean+math.sqrt(V/2*math.log(1/eps))
                    need(l <= hi <= r, "IB88")
            for w in [np.zeros(len(P)), np.rint(S.max()-S), np.arange(len(P)) % 3]:
                Q = P*np.exp(-nu*ell*(S+w))
                Q /= Q.sum()
                h = gaps[0]
                r = math.exp(-nu*ell*min(h, 1-h))
                need(np.abs(Q-P).sum() >= q[0]*(1-r)-1e-13, "integer gap")

        # Change only one trial. Include every binomial tail entry.
        for m, q in product([40, 120, 320], [.395, .43, .48]):
            k = math.ceil(m*q+math.sqrt(m*math.log(m)))
            h = 1+math.log(q/(1-q))/ell
            c = math.exp(-nu*ell*h)
            probs = np.array([math.comb(m-1, j)*q**j*(1-q)**(m-1-j) for j in range(m)])
            B = probs[k-1]
            def tail(i):
                return math.sqrt(c)*sum(probs[j]*c**(j-i) for j in range(i, m))
            T0, T1 = tail(k), tail(k-1)
            T = (1-q)*T0+q*T1
            b = (B+(nu-1)*(T1-T0))/(nu*ell*T)
            need(min(nu, 1)*(1-c)/(nu*ell*math.sqrt(c)) <= b <= 2/(nu*ell*q*math.sqrt(c)), "IB92")
            def loss(delta, u):
                total = 0.
                for x, ux, qx in [(0, 1-u, 1-q), (1, u, q)]:
                    exponent = nu*(ell*(delta+(k-.5-np.arange(m)-x)*h)-math.log(ux/qx))
                    total += ux*mul(probs, -np.expm1(np.minimum(exponent, 0.)))
                return total
            eps = loss(0., q)
            need(0 < eps <= 1/m**2, "IB91")
            def change(u):
                lo, hi = -.3*h, .3*h
                need(loss(lo, u) > eps > loss(hi, u), "inside fixed cell")
                for _ in range(60):
                    mid = (lo+hi)/2
                    if loss(mid, u) > eps:
                        lo = mid
                    else:
                        hi = mid
                den = (1-q)*T0*((1-u)/(1-q))**(1-nu)+q*T1*(u/q)**(1-nu)
                close(hi, math.log((T+(u-q)*B)/den)/(nu*ell), "IB93 independent bit")
                return hi
            step = 1.e-4
            def chord(t):
                return (change(q+t)-change(q-t))/(2*t)
            close((4*chord(step/2)-chord(step))/3, b, "IB92 against original deficit")


def full_refinements():
    """IB97–107. Individual probabilities, including every rare word."""
    t = sp.symbols("t", positive=True)
    zero((t*p)**2*(1/t) - t*(1-p), "IB102 one symbol")
    zero((p+p**2)**6-1, "IB97 complete tree")
    gp = float(p)
    ell = -math.log(gp)
    q = np.array([.405, .443, .48, .495])
    x = np.array(list(product([0, 1], repeat=len(q))))
    P = np.prod(np.where(x, q, 1-q), axis=1)
    W = gp**(len(q)+x.sum(axis=1))
    close(W.sum(), 1., "IB98 complete")
    pos = lambda a: np.maximum(a, 0.).sum()
    D = lambda a: pos(P-np.exp(ell*a)*W)
    epsilon = .53*D(0)
    lo, hi = 0., max(np.log(P/W))/ell
    for _ in range(65):
        mid = .5*(lo+hi)
        if D(mid) > epsilon:
            lo = mid
        else:
            hi = mid
    probe = hi+.08
    mu = np.exp(ell*probe)*W/P
    e = P*np.maximum(mu-1, 0.)
    e *= D(probe)/e.sum()
    for nu, n in product([1., 1.5, 2., 4.], [2, 6, 12]):
        y = np.array(list(product([0, 1], repeat=n)))
        l = n+y.sum(axis=1)
        u = gp**l
        F, G0 = [], []
        for prob, w, m, excess in zip(P, W, mu, e):
            if m < 1:
                R, v = m*u, u
                R[-1] += 1-m
            else:
                tau = (1+excess/prob)**(1/nu)/m
                k = math.floor(-math.log(tau)/ell)
                v = gp**(l+k)
                count = np.searchsorted((1-gp)*np.cumsum(v), v.sum()-tau)+1
                if v.sum() > tau:
                    v[:count] *= gp
                need(1-gp**(n+1)-1e-12 <= v.sum()/tau <= 1+1e-12, "IB101")
                R = v/v.sum()
            close(R.sum(), 1., "IB97 row")
            F.extend(prob*R)
            G0.extend(w*v)
        F, G0 = np.array(F), np.array(G0)
        B = F*(np.exp(ell*probe)*G0/F)**nu
        Z = B.sum()
        need(1-gp**(2*n)-nu*gp**(n+1) <= Z <= 1+1e-12, "IB99 mass")
        A = probe-math.log(Z)/(nu*ell)
        Q, G = B/Z, G0/G0.sum()
        tv = pos(F-Q)
        need(np.all(Q > 0) and np.all(F > 0), "IB97 support")
        need(D(A)-1e-12 <= tv <= D(probe)+gp**(2*n)+nu*gp**(n+1), "IB100")
        if n == 12:
            need(hi < A < probe+.02 and tv <= epsilon, "IB99 joint")
        H = np.sum(F*(Q/F)**(1/nu))
        close(H, math.exp(ell*A)*G0.sum(), "IB103")
        need(1-tv-1e-12 <= H <= 1+1e-12 and pos(F-G) <= tv+1e-12, "IB103 joint")
    for h in [.01, .05, .14]:
        F = np.array([.6, .4, 0.])
        F1 = np.array([.6*math.cos(h)**2, .4, .6*math.sin(h)**2])
        for change in [0., -.05]:
            def measure(raw, shift):
                ids = raw > 0
                law = raw[ids]
                cost = np.array([1., 2.+shift, 10.])
                weights = gp**cost
                m = weights[ids]**2/law
                return -math.log(m.sum())/(2*ell), pos(law-m/m.sum()), weights[:2].sum()
            a, b, w = measure(F, 0.)
            c, d, v = measure(F1, change)
            bound = -math.log((1-max(b, d+F1[-1]))*(1-max(b, d)))/ell
            need(abs(c-a+math.log(v/w)/ell) <= bound, "IB105-106")
            need(F1[-1] <= np.linalg.norm(np.sqrt(F1)-np.sqrt(F))**2, "IB107")


def reversible_tests():
    """IB108–125. Reconstruct both sides and keep invalid branches."""
    gp = float(p)
    ell = -math.log(gp)
    kap = sp.Rational(3, 5)
    # Exact old return makes the two extension vectors coincide.
    v = sp.symbols("v")
    zero(sp.solve(kap-kap*v, v)[0]-1, "IB110")
    zero(1-kap**2-sp.Rational(16, 25), "IB120 threshold")
    zero(p+p**3+p**4-1, "IB108")
    for m, d in product([4, 7], [1, 2]):
        q = .46
        bits = np.array(list(product([0, 1], repeat=m)))
        K = bits.sum(axis=1)
        W = gp**(m+d*K)
        invalid = 0. if d == 1 else 1-(gp+gp**3)**m
        close(W.sum()+invalid, 1., "IB108 mass")
        j = math.ceil(m*q)+1
        E = K >= j
        P = q**K*(1-q)**(m-K)
        h = d+math.log(q/(1-q))/ell
        avg = np.dot(P, np.log(P/W))/ell
        t = m*(1+math.log1p(-q)/ell)+(j-.5)*h
        lam = math.exp(ell*t)
        eps = np.maximum(P-lam*W, 0.).sum()
        need(lam*W.sum() > 1 and 0 < eps < 1 and t > 0, "IB114")
        close(np.dot(P, np.log(P/(W/W.sum())))/ell,
              avg+math.log(W.sum())/ell, "IB125")
        close(t, math.log((P[E].sum()-eps)/W[E].sum())/ell, "IB123")
        close(np.sum((P-lam*W)[E]), eps, "IB112")
        # Optimal classical test with one partially accepted shell.
        acc = np.zeros_like(P)
        for level in range(m, -1, -1):
            mask = K == level
            acc[mask] = np.clip((1-eps-np.dot(P, acc))/P[mask].sum(), 0., 1.)
        close(np.dot(P, acc), 1-eps, "IB109")
        T = -math.log(np.dot(W, acc))/ell
        radius = lambda u: h*math.sqrt(m*math.log(1/u)/2)
        slack = .22
        off = math.log(1-eps-slack)/ell
        need(avg-radius(eps) <= T <= avg+radius(slack)-off, "IB119 test")
        need(avg-radius(slack)+off <= t <= avg+radius(eps), "IB119 synthesis")
        for delta in [0., eps/(2*W[E].sum())]:
            nu = lam+delta
            err = eps-delta*W[E].sum()
            # Never emit 11 on the actual side, even at finite precision.
            R = np.where(E, nu*W, P+err*(nu*W-P)/(nu*W.sum()-1+err))
            Rfail = np.r_[nu*W-R, nu*invalid]/(nu-1)
            need(min(R) > 0 and min(Rfail) >= -1e-13, "IB115 nonnegative")
            close(R.sum(), 1., "IB115")
            close(Rfail.sum(), 1., "IB115 negative answer")
            close(np.r_[R, 0.]/nu+(1-1/nu)*Rfail, np.r_[W, invalid], "IB115 passive")
            close(.5*abs(R-P).sum(), err, "IB115 measured")
            a = np.min(abs(P-R)/P)
            angle = math.sqrt(a*W[E].sum()*delta)
            u = np.array([math.cos(angle), math.sin(angle)])
            actual = .5*sum(np.linalg.norm(b*np.outer(u, u)-np.diag([r, 0.]), ord="nuc")
                            for b, r in zip(P, R))
            predicted = .5*sum(np.sqrt((P-R)**2+4*P*R*u[1]**2))
            close(actual, predicted, "IB116 trace norm")
            need(actual <= eps+1e-11, "IB117 entire channel")
        def inverse(u):
            rates = np.full(m, q)
            rates[1] = u
            probs = np.prod(np.where(bits, rates, 1-rates), axis=1)
            lo, hi = 1., 2*lam
            for _ in range(64):
                mid = (lo+hi)*.5
                if np.maximum(probs-mid*W, 0.).sum() > eps:
                    lo = mid
                else:
                    hi = mid
            return math.log(hi)/ell
        step = 2e-6
        b = math.comb(m-1, j-1)*q**(j-1)*(1-q)**(m-j)
        close((inverse(q+step)-inverse(q-step))/(2*step),
              b/(ell*(P[E].sum()-eps)), "IB124 independent slot")


def pair_costs():
    """IB126–136. Full support and independent rotations of active planes."""
    gp = float(p)
    q = np.array([.397, .462, .491])
    bits = np.array(list(product(range(3), repeat=len(q))))
    P = np.prod(np.select([bits == 0, bits == 1], [1-q, q], 0.), axis=1)
    B = np.prod(np.select([bits == 0, bits == 1], [gp, gp**3], gp**4), axis=1)
    close([P.sum(), B.sum()], [1., 1.], "IB126 all three letters")
    f = np.sqrt(gp*(1-q)) + np.sqrt(gp**3*q)
    overlap = np.sqrt(P*B).sum()
    close(overlap, np.prod(f), "IB127 complete product")
    knots = np.unique(np.r_[0., P/B, np.inf])
    val = 0.
    for a, b in zip(knots[:-1], knots[1:]):
        above = P/B > a
        if above.any():
            val += 2*B[above].sum()*(np.sqrt(b)-np.sqrt(a))
        if a:
            val += 2*P[~above].sum()*(1/np.sqrt(a)-1/np.sqrt(b))
    close(val/4, overlap, "IB128 all thresholds")
    old = np.diag([.83, .61])
    rng = np.random.default_rng(746)
    V = np.vstack([np.eye(2), np.zeros((2, 2))])
    for alpha in [1., 1.3, 2., 4.]:
        total = 0.
        rad = 0.
        opt = overlap*np.mean(np.diag(old)**alpha)
        for prob in np.sqrt(P*B):
            R, _ = np.linalg.qr(np.eye(4)+.06*rng.normal(size=(4, 4)))
            W = (R*np.sign(np.diag(R)))[:, :2]
            rad = max(rad, np.linalg.norm(V-W, ord=2))
            D = mul(V.T, W, old)
            L = mul(D.T, D) - (1-rad**2)*mul(old.T, old)
            need(np.linalg.eigvalsh(L).min() >= -1e-14, "IB135 matrix order")
            total += prob*np.mean(np.linalg.svd(D, compute_uv=False)**alpha)
        need(rad < 1 and opt*(1-rad**2)**(alpha/2) <= total <= opt,
             "IB134–135 varying old overlap")
    k, u = sp.symbols("k u", positive=True)
    zero(sp.diff(-4*sp.log(1-z+z*(k*u)**2), u) +
         8*z*k**2*u/(1-z+z*k**2*u**2), "IB130 slope")
    clock_pair()
    absolute_comparison()


def clock_pair():
    """IB137–144. Two initial columns, a birth and noncommuting real steps."""
    gp = float(p)
    J = np.kron(np.array([[gp**.5], [gp]]), np.eye(2))

    def rot(a):
        return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])

    G = np.kron(np.array([[gp**.5, gp], [gp, -gp**.5]]), np.eye(2))
    n, dim = 8, 14
    eye = np.eye(dim)
    stages = [eye[:, :2], eye[:, 2:6], eye[:, 6:10], eye[:, 10:]]
    R = mul(stages[0], J.T) + mul(stages[1], np.eye(4) - mul(J, J.T))
    close(mul(R.T, R), np.eye(4), "G3 all birth details")
    for theta, chi in [(.29, 0.), (.19, .43), (.73, .18)]:
        D = np.block([[rot(.17), np.zeros((2, 2))],
                      [np.zeros((2, 2)), rot(.17+chi)]])
        g = np.kron(rot(theta), np.eye(2))
        g = mul(g, np.diag([1., 1., 1., -1. if chi else 1.]))
        T = mul(R, g, stages[-1].T)
        V = [stages[0]]
        for i, move in enumerate([J, G, D]):
            step = mul(stages[i+1], move, stages[i].T)
            T += step
            V.append(mul(step, V[-1]))
        close(mul(T.T, T), eye, "G6 full unitary")
        W = np.hstack(V)
        P = mul(W, W.T)
        Q = eye-P
        U = mul(T, V[-1])
        C = mul(V[0].T, U)
        H = mul(C.T, C)
        F = mul(P, T.T, Q, T, P)
        close(mul(P, U), mul(V[0], C), "IB137 final projection")
        close(F, mul(V[-1], np.eye(2)-H, V[-1].T), "IB137 all columns")
        sig = np.linalg.svd(mul(W.T, T, W), compute_uv=False)
        lam = np.linalg.eigvalsh(H)
        close(np.sort(sig**2), np.r_[lam, np.ones(n-2)], "IB138 principal angles")
        for prob in [float(z), .37]:
            M = (1-prob)*P+prob*mul(T, P, T.T)
            pinched = mul(P, M, P) + mul(Q, M, Q)
            Jz = -np.linalg.slogdet(eye-prob*F)[1]
            close(-np.log(np.linalg.eigvalsh(mul(W.T, pinched, W))).sum(),
                  Jz, "IB139 relative entropy on its support")
            J3 = -2*np.log1p(-prob*(1-lam.mean()))
            gap = .5*(prob/(1-prob))**2*np.sum((lam-lam.mean())**2)
            need(-4e-14 <= Jz-J3 <= gap+4e-14, "IB140 clock coarse bound")
        tau = np.array([[.76, .13], [.13, .24]])
        loss = 1-np.trace(mul(tau, H))
        close(sum(np.trace(mul(F, B, tau, B.T)) for B in V), loss, "IB141 pass")
        sup = sum(x*B for x, B in zip([1., 2., 3., 4.], V))/np.sqrt(30.)
        close(np.trace(mul(F, sup, sup.T))/2,
              16*(1-lam.mean())/30, "IB142 clock address")
        close(np.trace(mul(F, sup, tau, sup.T)), 16*loss/30, "IB142 unknown spin")
        X = mul(U, tau, U.T)
        diff = X-mul(P, X, P)-mul(Q, X, Q)
        signal = 2*np.trace(mul(tau, H, np.eye(2)-H))
        close(np.trace(mul(P, T.T, diff, T)), signal, "IB144 reverse")
        need(signal > 1e-5, "IB144 nontrivial signal")
        for h in range(dim**2):
            observed = np.trace(mul(P, diff))
            if h < len(V):
                close(observed, 0., "IB144 forward before second cycle")
            if abs(observed) > 1e-6:
                break
            diff = mul(T, diff, T.T)
        else:
            raise ArithmeticError("IB144 finite forward distinction")
    m, t, s, k, b = sp.symbols("m t s k b", positive=True)
    rho = sp.diag(t, 1-t)
    dH = sp.diag(b, -b)
    zero(sp.trace(dH), "IB142 trace")
    zero(sp.trace(rho*dH)-(2*t-1)*b, "IB142 nonuniform")
    X = (s-t*s*b)*(k**2*sp.eye(2)+t*sp.diag(1, -1))
    tau = sp.diag(m+t, 1-m-t)
    zero(sp.diff(1-sp.trace(tau*X), t).subs(t, 0)/(s*k**2)
         - b + (2*m-1)/k**2, "IB143 moving input and old variation")


def absolute_comparison():
    """IB145–152. Compare one global and two separately normalized laws."""
    lam, r, d, e = sp.symbols("lam r d e", positive=True)
    x = lam*r/(1-lam+lam*r)
    b = e*(1-x)+d*x
    zero((1-lam)/lam*(b-e)/(d-b)-r, "IB146–148 clock odds")
    zero(x.subs(r, 1)-lam, "IB146 anchored marginal")
    A = sp.Matrix([[2, 1], [1, 3]])
    B = sp.Matrix([[3, -1], [-1, 1]])
    zero((1-p)*p*(A-B).T*(A-B) -
         (p*A.T*A+p**2*B.T*B-(p*A+p**2*B).T*(p*A+p**2*B)), "IB152 variance")
    zero((p-p**2)**2-p**6, "IB152 signed memory")
    gp = float(p)
    Ae = np.array([[2., .63], [.63, .51]])
    for v in [-.42, .0, .61]:
        Af = gp**(2*v)*Ae
        Bf = .63*Af
        x = gp*np.trace(Af)/(gp*np.trace(Af)+(1-gp)*np.trace(Ae))
        close(.63*x, gp*np.trace(Bf)/(gp*np.trace(Af)+(1-gp)*np.trace(Ae)),
              "IB146 actual joint law")
        close(np.trace(Bf)/np.trace(Af), .63, "IB146 separate normalization")
        need((abs(x-gp) < 1e-12) == (v == 0), "IB146 distinguishes common work")
        eps = abs(x-gp)
        def logit(t):
            return np.log(t/(1-t))
        D = max(abs(logit(gp+d)-logit(gp)) for d in [-eps, eps])
        delta = np.linalg.slogdet(Af)[1]-np.linalg.slogdet(Ae)[1]
        need(abs(delta) <= 2*D+1e-13, "IB147 log volume")
        S = -np.linalg.slogdet(Af-float(z)*Bf)[1]
        Jz = -2*np.log1p(-.63*float(z))
        close(S-Jz, -np.linalg.slogdet(Ae)[1]-delta, "IB149–151 initial factor")


def recorded_clock():
    """IB153–168. Registered leaf geometry, independent legs, compensation."""
    a, k = sp.sqrt(p), p**3
    u, d = (a+p)/2, (a-p)/2
    X, U, K, D = sp.symbols("X U K D", real=True)
    for eps in [-1, 1]:
        t = 1+eps*K*X
        g = U*X+eps*D
        zero((4*U*g/t-4*eps*K*g**2/t**2-4*(U-K*D)*g/t**2)*t**2,
             "IB161–162 two independent coefficients")
        zero(sp.cancel(sp.diff(g/t**2, X)*t**3-U+2*K*D+eps*K*U*X),
             "IB162 forward derivative numerator")
    zero(u+d-a, "IB162 upper endpoint plus")
    zero(u-d-p, "IB162 upper endpoint minus")
    zero(1+k-2*p, "IB162 denominator plus")
    zero(1-k-2*p**2, "IB162 denominator minus")
    zero((u+d)*(1-k)-a*(u-d)*(1+k), "IB162 concave polynomial at one")
    # Matched NPS2 geometry in the plane spanned by the two signal vectors.
    gp, uu, dd, kk = map(float, [p, u, d, k])
    sig = np.array([1., -1.])
    mu = np.array([gp**2, gp**3])
    for x in [0., .13, .31, .57, .89, 1.]:
        w = uu*x+sig*dd
        q = (1+sig*kk*x)/2
        h = (mu*w**2/q).sum()
        db = 2*uu*(mu*w/q).sum()
        nc = .5*kk*(sig*mu*w**2/q**2).sum()
        ef = db-2*nc
        need(4*dd*(uu-kk*dd)*(gp**2-gp**3)-1e-14 <= ef <= db+1e-14
             and db <= 4*gp*uu**2+1e-14, "IB162 both positive")
        close((ef+db)/(2*(db-nc)), 1., "IB164 physical lift")
        if x == 1.:
            continue
        theta = np.arccos(x)/2

        def response(front, back):
            # K_b = A_back^t (u Z + eps d I) A_front.
            yf = (uu+sig*dd)*np.cos(front)
            ys = (-uu+sig*dd)*np.sin(front)
            masses = yf**2 + ys**2
            t = np.cos(back)*yf+np.sin(back)*ys
            h_measured = (mu*t**2/masses).sum()
            return gp+gp**2*h_measured

        val = response(theta, theta)
        close(val, gp+gp**2*h, "IB160 stop + both live addresses")
        for fwd, bwd in [(1., 0.), (0., 1.), (.75, -.31), (1., 1.)]:
            def slope(t):
                return (response(theta+t*fwd, theta+t*bwd)
                        -response(theta-t*fwd, theta-t*bwd))/(2*t)
            hdot = -gp**2*np.sin(2*theta)*(ef*fwd+db*bwd)
            close((4*slope(.0005)-slope(.001))/3, hdot, "IB161 independent legs")
            Jdot = -4*float(z)*hdot/(1-float(z)+float(z)*val)
            gain = 4*float(z)*gp**2*(ef+db)/(1-float(z)+float(z)*val)
            close(Jdot/gain, np.sin(2*theta)*(ef*fwd+db*bwd)/(ef+db),
                  "IB164 all section directions")
    # Conditional matrices of unequal rank. Keep the zero mode and the
    # actual off-diagonal blocks of the passive image on early and late.
    rng = np.random.default_rng(839)
    ranks = [2, 1, 2]
    b = np.linalg.qr(rng.normal(size=(12, 2)))[0]
    V = np.zeros((12, 5))
    A = np.zeros((5, 6))
    Omega = np.zeros((12, 12))
    for j, r in enumerate(ranks):
        slot = slice(4*j, 4*j+4)
        cols = slice(sum(ranks[:j]), sum(ranks[:j+1]))
        V[slot, cols] = np.linalg.qr(rng.normal(size=(4, r)))[0]
        A[cols, 2*j:2*j+2] = np.eye(r, 2)+.12*rng.normal(size=(r, 2))
        Y = rng.normal(size=(4, 4))
        Omega[slot, slot] = Y-Y.T
    eye, z0 = np.eye(12), .27
    P = mul(V, V.T)
    H = mul(b.T, P, b)
    E = (1-z0)*eye+z0*mul(b, b.T)
    root = (1-z0)*np.eye(2)+z0*H
    Jz = -3*np.log1p(-z0)-np.linalg.slogdet(root)[1]

    def volume(G):
        ev = np.linalg.eigvalsh(G)
        need(abs(ev[0]) < 1e-12 and ev[1] > 1e-6, "IB156 common rank")
        return np.log(ev[1:]).sum()

    for scale in [np.ones(6), np.array([.3, .1, 2., 3., 1.3, .9])]:
        T = mul(V, A)*scale
        G = mul(T.T, T)
        close(mul(T, np.linalg.pinv(G), T.T), P, "IB155 full support")
        close(volume(G)-volume(mul(T.T, E, T)), Jz, "IB156 branch gauges")
        dT = mul(Omega, T) + T*scale
        dP = mul(eye-P, dT, np.linalg.pinv(T))
        dP = dP+dP.T
        K0 = mul(dP, P)-mul(P, dP)
        close(mul(K0, P)-mul(P, K0), dP, "IB165 reproducing tangent")
        close(K0.T, -K0, "IB165 skew")
        jdot = -z0*np.trace(mul(np.linalg.inv(root), b.T, dP, b))
        fix = -z0*np.trace(mul(np.linalg.inv(root), b.T,
                              mul(K0, P)-mul(P, K0), b))
        need(abs(jdot) > .001, "IB166 nonconstant uncompensated source")
        close(jdot, fix, "IB157–166 independent variation")
        # Compensate the *recovery* only by a linear response of its
        # actual compression. Compute differences of logdet separately.
        def rotate(generator, t):
            return np.linalg.solve(eye-.5*t*generator, eye+.5*t*generator)

        def sample(t, recovery):
            U = rotate(K0 if recovery else Omega, t)
            Pt = mul(U, P, U.T)
            change = z0*mul(b.T, Pt-P, b)
            J = -3*np.log1p(-z0)-np.linalg.slogdet(root+change)[1]
            work = np.trace(np.linalg.solve(root, change)) if recovery else .31*t
            return np.array([J+work, work]), Pt

        def chord(t, recovery):
            return (sample(t, recovery)[0]-sample(-t, recovery)[0])/(2*t)

        def richardson(recovery):
            return (4*chord(.0002, recovery)-chord(.0004, recovery))/3

        sf, uf = richardson(False)
        sr, ur = richardson(True)
        close(sr, 0., "IB166 independent stationarity")
        close(sf, uf-ur, "IB166 joint source from actual chords")
        for step in [.04, .013]:
            df, du = chord(step, False)
            dr, dw = chord(step, True)
            err = sum(np.linalg.norm(sample(t, False)[1]-sample(t, True)[1], 2)
                      for t in [-step, step])
            bound = 2*z0*err/((1-z0)*2*step)
            need(1e-10 < abs(df-du+dw-dr) <= bound, "IB167 finite residual")
        # Several directions and a nonsquare lift with small defects.
        forward = rng.normal(size=(2, 5))
        lift = np.linalg.pinv(forward)
        rec = rng.normal(size=(3, 5))
        force = np.array([sf, .29])
        residual, defect = rng.normal(size=3)*.01, rng.normal(size=5)*.02
        work_r = rng.normal(size=3)
        work_f = mul(forward.T, force)+defect+mul(rec.T, work_r-residual)
        budget = np.linalg.norm(lift, 2)*(
            np.linalg.norm(defect)+np.linalg.norm(work_f-mul(rec.T, work_r))
            +np.linalg.norm(rec, 2)*np.linalg.norm(residual))
        need(np.linalg.norm(force) <= budget, "IB168 lifted necessity")
    # Distinct left frames can agree on each input effect.
    P1 = np.diag([.4, .1])
    P2 = np.diag([.3, .2])
    Q2 = P2[::-1, :]
    close(mul(P2.T, P2), mul(Q2.T, Q2), "IB158 same right Gram")
    need(abs(np.linalg.det(np.eye(2)+mul(P1, P1.T)+mul(P2, P2.T)) -
             np.linalg.det(np.eye(2)+mul(P1, P1.T)+mul(Q2, Q2.T))) > .001,
         "IB158 left orientations survive")



def transfer_costs():
    """IB169–178. Entire distributions, both replacements, independent fields."""
    ell = math.log(1/float(p))
    q = np.array([.39, .44, .47, .405])
    other = np.array([.45, .415, .47, .43])
    bits = np.array(list(product([0., 1.], repeat=len(q))))
    hidden = 1+(bits[:, 0]+2*bits[:, 1]+3*bits[:, 2]+4*bits[:, 3])**2

    def weights(x):
        return np.where(bits, x, 1-x).prod(axis=1)

    def divergence(y, x):
        return mul(y, np.log(y/x))/ell

    px, py = weights(q), weights(other)
    hx, hy = -np.log(px)/ell, -np.log(py)/ell
    score = (bits-q)/(q*(1-q))
    fisher = np.diag(1/(q*(1-q)))
    close(mul(px, score), np.zeros(len(q)), "IB174 centered")
    close(mul(score.T*px, score), fisher, "IB175 full Fisher")
    need(divergence(py, px) <= ((other-q)**2/(q*(1-q))).sum()/ell,
         "IB178 divergence in genuine units")
    for alpha in [.5, 1.]:
        kappa = 1+alpha
        cx = 2.1+kappa*hx
        cy = 2.3+kappa*hy
        reweighted = np.exp(-ell*(cx-hx)/alpha)
        close(reweighted/reweighted.sum(), px, "IB169 Born")
        close(-alpha*np.log(reweighted.sum())/ell, 2.1, "IB169 shift")
        close(np.ptp(cy-cx),
              kappa*np.abs(np.log(other*(1-q)/(q*(1-other)))).sum()/ell,
              "IB175 exact oscillation")
        close(mul(py-px, cy-cx),
              -kappa*(divergence(py, px)+divergence(px, py)), "IB173 both laws")
        # Hold one actual receipt table fixed as a hostile alternative.
        need(np.ptp(cy-cx) > .1 and np.ptp(cy-cx-2.) > .1, "IB173 shift alone fails")
        for x, y, hx0, hy0, a0, a1 in [
                (px, py, hx, hy, 2.1, 2.3), (py, px, hy, hx, 2.3, 2.1)]:
            dx = .002*(hidden-mul(x, hidden))
            old = a0+kappa*hx0+dx
            fixed = mul(y, old)
            # A physical comparison cannot underspend a true minimum.
            extra = .013
            replacement = a1+kappa*mul(y, hy0)+extra
            transfer = replacement-fixed
            budget = kappa*divergence(y, x)+mul(y, dx)+transfer
            close(budget-(a1-a0), extra, "IB171 replacement gap")
            need(abs(mul(y, dx)) <= np.sqrt(mul(x, dx**2)*mul((x-y)**2, 1/x)),
                 "IB171 finite shift of hidden work")

        # Ground cost depends directly on the field. Vary independently
        # the law and the program calibrated at an input u. The latter
        # is optimal at u=x for zero hidden term by relative entropy.
        u_direction = np.array([.8, -.5, .23, -.4])
        velocities = np.array([.05, .32, -.04, -.25])
        gradient = np.array([.31, -.6, .44, .25])

        def price(x, u):
            return mul(x, gradient)-kappa*np.log(weights(u))/ell

        def net(x, u):
            actual = weights(x)
            return mul(actual, price(x, u)+np.log(actual)/ell)

        def diff(f, v):
            def slope(t):
                return (f(q+t*v)-f(q-t*v))/(2*t)
            return (4*slope(.0004)-slope(.0008))/3

        close(diff(lambda u: net(q, u), u_direction), 0., "IB172 stationarity")
        close(diff(lambda x: net(x, x), velocities),
              mul(gradient+alpha*np.log((1-q)/q)/ell, velocities),
              "IB172 direct work persists")
        # Complex step for component derivatives avoids cancellation
        # in the off-diagonal Fisher entries that vanish identically.
        def dc_along(v):
            x = q+1.e-18j*v
            return price(x, x).imag/1.e-18
        dc = np.column_stack([dc_along(v) for v in np.eye(4)])
        centered = dc-mul(px, dc)
        close(centered, -kappa*score/ell, "IB174 centered cost response")
        close(mul(centered.T*px, centered), (kappa/ell)**2*fisher,
              "IB174 independent responses")
        need(np.linalg.matrix_rank(centered) == len(q), "IB175 rank")
        gain = np.array([1., .2, .3, 1.5])
        coeff = alpha*np.log((1-q)/q)/ell
        need(np.all(coeff > 0.), "IB177 positive entropy derivative")
        lift = gain / mul(coeff, gain)
        close(mul(coeff, lift), 1., "IB177 actual scaling")
        # The cube diameter is in Hamming units even for additive shifts.
        low, high = .4, .47
        delta = kappa*math.log(high*(1-low)/(low*(1-high)))/ell
        for x in bits:
            costs = -kappa*np.log(weights(low+x*(high-low)))/ell
            for y in bits:
                other_costs = -kappa*np.log(weights(low+y*(high-low)))/ell
                close(np.ptp(costs-other_costs), delta*np.count_nonzero(x-y),
                      "IB176 cube diameter")



def minimum_execution():
    """IB179–183. Conditional continuations of a mandatory 0/10 record."""
    v = sp.Matrix([sp.sqrt(p), p])
    X = sp.Matrix([[0, 1], [1, 0]])
    G = sp.Matrix([[sp.sqrt(p), -p], [p, sp.sqrt(p)]])
    tail = v
    for gate, mass in [(sp.eye(2), p**2), (X, p), (G, 1), (X, 0)]:
        tail = gate*tail
        zero(tail[1]**2-mass, "NC1 test conditioned on control one")
    need(4*p**3 < 1, "IB179 three transitions dominate both alpha")
    need(p**sp.Rational(4, 3)+p**2 < 1 < p+p**sp.Rational(3, 2),
         "IB179 early head threshold depends on exponent")
    need(p**sp.Rational(3, 2)+p**2 < 1,
         "IB179 separate paid registration")
    lower, upper = (sp.Rational(j, 10**17) for j in
                    [12921646400972442, 12921646400972443])
    need(sp.Rational(412, 1000) < p**2+p**3*lower
         and p**2+p**3*upper < sp.Rational(413, 1000)
         and sp.Rational(587, 413)**3 > 1/p**2, "IB183 JC2 sign collar")

    gp, ell = float(p), -math.log(float(p))
    bits = np.array(list(product([0., 1.], repeat=5)))
    q = np.array([.403, .41, .41247, .401, .391])
    prob = np.where(bits, q, 1-q).prod(axis=1)
    h = -np.log(prob)/ell
    base = 5+bits.sum(axis=1)
    old = mul(prob, base-h)
    for alpha in [.5, 1.]:
        kappa = 1+alpha
        g = base-kappa*h
        a = np.max(g)
        a_add = np.maximum(1+kappa*np.log1p(-q)/ell, 2+kappa*np.log(q)/ell).sum()
        close(a, a_add, "IB180–183 complete maximizing history")
        price = a+alpha*mul(prob, h)
        close(np.max(3*len(q)-kappa*h)-a, 2*len(q), "IB183 obligatory gate gap")
        need(2-kappa >= 0, "IB180 golden zero path")
        R = np.array([.36, .49, .15])
        k = np.array([3., 6., 6.])
        masses = gp**(k/kappa)
        need(masses.sum() < 1, "IB179 nonuniform stopped tree")
        opt = masses/masses.sum()
        optimum = -kappa*math.log(masses.sum())/ell
        close(k+kappa*np.log(opt)/ell, optimum, "IB181 minimax witness")
        need(np.max(k+kappa*np.log(R)/ell) >= optimum, "IB181 arbitrary law")
        fine = np.outer(prob, R)
        gross = base[:, None]+k
        a1 = np.max(gross+kappa*np.log(fine)/ell)
        full = a1-alpha*(fine*np.log(fine)).sum()/ell
        close(full-price, a1-a-alpha*mul(R, np.log(R))/ell, "IB180 gap")
        need(a1 > a and full > price, "IB180 strict refinement loss")

        # Cheap-letter case with all compulsory histories, including overshoots.
        target = g.min()
        total, mass = 0., 0.
        for i, pi in enumerate(prob):
            stop = math.ceil((g[i]-target)/alpha)
            reach = [0.]*(stop+2)
            reach[0] = 1.
            for j in range(stop):
                reach[j+1] += reach[j]*gp
                reach[j+2] += reach[j]*gp**2
            for j in [stop, stop+1]:
                if not reach[j]:
                    continue
                extra = target-g[i]+alpha*j
                need(0 <= extra < 2*alpha, "IB182 one crossing")
                gross_cost = base[i]+j+extra
                close(gross_cost-kappa*(h[i]+j), target, "IB182 all leaves")
                total += pi*reach[j]*(gross_cost-h[i]-j)
                mass += pi*reach[j]
        close(mass, 1., "IB182 no selection")
        need(old <= total < old+2*alpha, "IB182 uniform overshoot bound")
        x = sp.symbols("x", positive=True)
        ell_s, k_s = sp.symbols("ell_s k_s", positive=True)
        entropy = -(x*sp.log(x)+(1-x)*sp.log(1-x))/ell_s
        for j, term in [(0, 1-x), (1, x)]:
            value = 1+j+k_s*sp.log(term)/ell_s+(k_s-1)*entropy
            slope = (k_s*(1 if j else -1)/term
                     +(k_s-1)*(sp.log(1-x)-sp.log(x)))/ell_s
            zero(sp.cancel(sp.diff(value, x)-slope), "IB183 two smooth sides")
        for u in [.39, .41247, .48]:
            lam = math.log((1-u)/u)/ell
            left = u < 1/(1+gp**(-1/kappa))
            slope = kappa*(-1/(1-u) if left else 1/u)/ell+alpha*lam
            need(1-lam > 0 and (slope < 0 if left else slope > 0),
                 "IB183 opposite signs and upper interval")


if __name__ == "__main__":
    gram_and_touch()
    terminal_and_port()
    matrix_variations()
    memory_scores()
    stability()
    delayed_clock()
    time_records()
    raw_paths()
    both_exits()
    minimum_price()
    full_refinements()
    reversible_tests()
    pair_costs()
    recorded_clock()
    transfer_costs()
    minimum_execution()
    print("IB controls passed. Full physical valuation remains open.")
