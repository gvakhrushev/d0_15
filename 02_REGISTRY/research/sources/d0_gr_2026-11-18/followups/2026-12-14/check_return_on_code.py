"""IY. Actual NPS2, local inputs, two leaves and signed coherent return.

This small event bank tests the algebra on the ideal code. No assumption
about physical prices or a refining metric table is made.
"""
from collections import Counter
from math import atan2, cos, prod, sin, sqrt
from pathlib import Path

import numpy as np

from check_retained_input import CX, G, a, close, k, need, nps, p, prior, v

need(prior.blob(Path(__file__).with_name("check_retained_input.py")) ==
     "ec32d051bd7cf899f75444605138d69e709d7935", "IW input")
angle = atan2(p, a)
u, offset = (a+p)/2, (a-p)/2
der = -2*p*u*np.array([1., a])


def amp(q):
    return p*np.array([u*(1-2*q)+offset, a*(u*(1-2*q)-offset)])


def rot(t):
    return np.array([[cos(t), -sin(t)], [sin(t), cos(t)]])


def section(choice, length, parity):
    # 0 and 1 are helpers, 2 is the address, 3 is the sign.
    A, B = (0, 3), (1, 3)
    power = [(3,)]*length
    words = [[A, A]+power+[B, B], [A, B]+power+[A, B]]
    i, j = {0: (0, 1), 1: (0, 0), -1: (1, 1)}[choice]
    guard = [(2, 3)]*parity
    return guard+words[i]+words[j]+guard


def words():
    bell = np.array([0., 1., 1., 0.])/sqrt(2)
    close(np.kron(v, v)@bell, sqrt(2)*a*p, "IY16")
    for length in (1, 4, 11):
        for s in range(2):
            inventory = None
            for choice in (-1, 0, 1):
                seq = sum((section(choice if i == s else 0, length, i)
                           for i in range(2)), [])
                if inventory is None:
                    inventory = Counter(seq)
                need(Counter(seq) == inventory, "IY15 inventory by wire")
                # Propagate all columns alongside a purification of the input.
                x = np.column_stack((np.eye(16), np.kron(bell[:, None], np.eye(4)/2)))
                for wires in seq:
                    op = G if len(wires) == 1 else CX
                    axes = list(wires)+[j for j in range(5) if j not in wires]
                    y = x.reshape((2,)*4+(20,)).transpose(axes)
                    mat = y[..., 16:].reshape(len(op), -1)
                    close(np.einsum("ik,jk->ij", mat, mat), np.eye(len(op))/len(op), "IY15 local input")
                    y = np.einsum("ij,jk->ik", op, y.reshape(len(op), -1)).reshape(y.shape)
                    x = y.transpose(np.argsort(axes)).reshape(16, 20)
                ref = np.zeros((16, 16))
                for j in range(8):
                    sign = (-1)**(s*(j % 2))
                    n = choice*sign if j//2 in (1, 2) else 1+(-1)**(j % 2)
                    ref[2*j:2*j+2, 2*j:2*j+2] = rot(2*length*angle*n)
                close(x[:, :16], ref, "IY15 all columns")
    print("IY15–16 G and CX, both masks, every local input and all 16 columns OK")


def bank(powers):
    # The last axis keeps event and unmeasured tail. The pointer is r.
    active, q = [], []
    for power in powers:
        prob, columns = nps(power)
        Q = sin((power+1)*angle)**2
        close(prob[1], p*p+k*Q, "IY3 report")
        raw = columns*np.sqrt(prob[:, None])
        close(v*(raw@np.kron(v, v)), amp(Q), "IY3 passive projection")
        active.append(raw)
        q.append(Q)
    return np.array(active), np.array(q).reshape(-1, 2)


def experiment(d, encoded, helper, powers):
    m, D = 2**d, 2**(d+1)
    H = np.array([[(-1)**(bin(s & i).count("1")) for i in range(m)]
                  for s in range(m)], float)
    close(H.T@H, m*np.eye(m), "IY7")
    raw, q = bank(powers)
    need(len(raw) == D and np.max(q) < .25, "IY6 chart")
    # Directly restrict the passive vector to the active code.
    bits = [[(i >> j) & 1 for j in range(d)] for i in range(m)]
    labels = [[b for x in row for b in (x, 1-x)] if encoded else row for row in bits]
    passive = np.array([prod(v[b] for b in label) for label in labels])
    w = np.full(m, 1/m) if encoded else passive**2
    aux = sqrt(2)*a*p if helper else 1.
    factor = ((2*k)**d if encoded else 1.)*aux/sqrt(D)
    close(w.sum(), 1., "IY4 weights")
    prob = np.sum(raw**2, axis=(0, 2))/D
    qstar = w@q@(v*v)
    B = -2*a*p*np.sum(amp(qstar)*der/prob)
    need(B > 0., "IY6 gain")
    # A non-scalar old contraction with a kernel.
    T = np.array([[.6, .2, 0.], [.2, .3, 0.], [0., 0., 0.]])
    eig = np.linalg.eigvalsh(T)
    z = 2.**-20

    def returned(t):
        # Row index is R, column index is C. No measurement of i,b.
        state = np.zeros((D, D, 2, 4))
        for i in range(m):
            for b in range(2):
                j = 2*i+b
                state[j, 2*i:2*i+2] = rot(t[i])[:, b, None, None]*raw[j]/sqrt(D)
        mat = state.transpose(1, 0, 2, 3).reshape(D, -1)
        close(np.einsum("ik,jk->ij", mat, mat), np.eye(D)/D, "IY1 marginal C")
        close(np.sum(state**2, axis=(0, 1, 3)), prob, "IY4 leaves")
        address = np.kron(passive, v)
        passive_root = aux*np.kron(np.kron(address, address), np.kron(v, v))
        A, h = np.zeros(2), 0.
        for r in range(2):
            col = state[:, :, r, :].ravel()
            A[r] = v[r]*np.sum(passive_root*col)
            projected = col*(A[r]/np.sum(col**2))
            h += np.sum(projected**2)
        close(h, np.sum(A*A/prob), "IY4 Gram inverse")
        return A, h

    A0, h0 = returned(np.zeros(m))
    close(A0, factor*amp(qstar), "IY5 passive centre")
    W = z*np.sum(eig/(1-z+z*h0*eig))
    dq = q[:, 1]-q[:, 0]
    truth = -W*B*factor**2*w*dq
    step = 2*angle
    out = []
    for s in range(m):
        Aplus, hp = returned(step*H[s])
        Aminus, hm = returned(-step*H[s])
        slope = -factor*a*p*der*(H[s]@(w*dq))
        close(Aplus, A0*cos(step)+slope*sin(step), "IY11 plus")
        close(Aminus, A0*cos(step)-slope*sin(step), "IY11 minus")
        dh = (hp-hm)/sin(2*step)
        close(-dh/factor**2, (H[s]@truth)/(W*factor**2), "IY6")
        # logdet ratio, evaluated without subtracting close log determinants.
        delta = -np.log1p(z*eig*(hp-hm)/(1-z+z*hm*eig)).sum()
        nodes, coeff = np.polynomial.legendre.leggauss(8)
        path = (hp+hm)/2+nodes[:, None]*(hp-hm)/2
        mean = coeff@np.sum(z*eig/(1-z+z*path*eig), axis=1)/2
        need(z*eig.sum() <= mean <= z*eig.sum()/(1-z), "IY12 bounds")
        out.append(-delta/(mean*factor**2*B*sin(2*step)))
    recovered = H.T@out/(m*w)
    close(recovered, dq, "IY8/9/12 signed inverse", 2.e-11)
    if np.ptp(q) > 0:
        need(min(recovered) < 0 < max(recovered), "signed probes")
    else:
        close(recovered, np.zeros(m), "no contrast")
    if encoded:
        noise = np.linspace(-.001, .002, m)
        need(max(abs(H.T@(out+noise)-dq)) <= sum(abs(noise))+2.e-11, "IY10")


def aligned(d, powers):
    m, D = 2**d, 2**(d+1)
    raw, q = bank(powers)
    # Include independent perturbations on the unmatched address sectors.
    i, j = np.indices((D, D))
    sign = (i ^ j) % 2
    Q = q[j//2, sign]
    x = np.kron(np.eye(m), rot(np.pi/4).T)/sqrt(D)
    work = raw[2*(j//2)+sign]
    passive = v[:, None]*np.kron(v, v)[None, :]
    active = x[:, :, None, None]*work
    mat = active.transpose(1, 0, 2, 3).reshape(D, -1)
    close(np.einsum("ik,jk->ij", mat, mat), np.eye(D)/D, "IY23 marginal")
    mu = np.sum(x*x*Q)
    P = np.array([p-k*mu, p*p+k*mu])
    C = -2*np.sum(amp(mu)*der/P)
    Cf = C+2*np.sum(amp(mu)**2*np.array([-k, k])/P**2)
    f = x*(Q-mu)

    def h(X, Y):
        col = X[:, :, None, None]*work
        prob = np.sum(col**2, axis=(0, 1, 3))
        A = np.einsum("ijrt,ij,rt->r", col, Y, passive)
        return np.sum(A**2/prob)

    close(h(x, x), np.sum(amp(mu)**2/P), "IY20 no width factor")
    rng = np.random.default_rng(33435+d)
    for tangent in (rng.normal(size=x.shape), f, x*(i == j), np.roll(x, 2, axis=0)):
        u0 = tangent-x*np.sum(x*tangent)
        if np.linalg.norm(u0) < 1.e-12:
            continue
        direction = u0/np.linalg.norm(u0)
        t = 1.e-4
        plus = cos(t)*x+sin(t)*direction
        minus = cos(t)*x-sin(t)*direction
        close((h(x, minus)-h(x, plus))/(2*t), C*np.sum(direction*f), "IY21 Y", 1.e-8)
        close((h(minus, x)-h(plus, x))/(2*t), Cf*np.sum(direction*f), "IY21 X", 1.e-8)
    H = np.array([[(-1)**(bin(s & b).count("1")) for b in range(m)]
                  for s in range(m)], float)
    out = []
    step = 2*angle
    for row in H:
        def Y(beta):
            y = np.zeros((D, D))
            for idx in range(m):
                block = slice(2*idx, 2*idx+2)
                y[block, block] = rot(np.pi/4-row[idx]*beta).T/sqrt(D)
            return y

        out.append((h(x, Y(step))-h(x, Y(-step)))/(C*sin(2*step)))
    close(2*H.T@out, q[:, 1]-q[:, 0], "IY24 signed inverse", 2.e-11)
    need(np.linalg.norm(f) <= np.max(abs(Q-Q.mean()))+1.e-12, "IY26")
    if np.ptp(q) == 0:
        close(f, np.zeros_like(f), "IY22 both independent derivatives vanish")
    for beta in (-.03, 0., .03):
        entry = rot(beta).T.ravel()/sqrt(2)
        tariff = np.kron(np.diag([1., -1.]), np.array([[0., 1.], [1., 0.]]))
        close(1+entry@tariff@entry, 1+sin(2*beta), "IY27 counterexample")


def twin(powers):
    raw, q = bank(powers)
    m = len(q)
    s = np.array([amp(t)/v for t in q.ravel()]).reshape(m, 2, 2)
    other = s[:, ::-1]
    D = s*v
    b = np.einsum("ijr,ijc->rc", D, other)/(2*m)
    P = np.sum(raw**2, axis=(0, 2))/(2*m)
    T = b.T@(b/P[:, None])
    eig, vec = np.linalg.eigh(T)
    n = vec[:, 1]
    close(T@n, eig[1]*n, "IY35 stationarity")
    need(eig[1] > eig[0], "IY35 gap")
    fixed = np.array([1., -1.])/sqrt(2)
    close((s@fixed).ravel(), np.full(2*m, sqrt(2)*a*offset), "IY29")
    O = rot(angle-atan2(n[1], n[0]))
    close(v@O, n, "IY35 rotated passive vector")
    # Paired work on two complete copies. No second read.
    w0 = raw.reshape(m, 2, 2, 4)
    w = np.einsum("ijrt,ijlk,sl->ijrtsk", w0, w0[:, ::-1], O)
    root = np.kron(v, v)
    proj = np.einsum("ijrtsk,r,t,s,k->ijr", w, v, root, v, root)
    close(proj, D*(other@n)[..., None], "IY35 passive amplitude")
    w = w.reshape(m, 2, -1)
    A, B = w.mean(axis=1), (w[:, 1]-w[:, 0])/2
    close(np.einsum("ik,jk->ij", A, B), np.zeros((m, m)), "IY30 across distinct addresses")
    ell = der*(n@s[0, 0])-D[0, 0]*(n@(der/v))
    close(proj[:, 1]-proj[:, 0], np.diff(q, axis=1)*ell, "IY36")
    gain = -2*np.sum((b@n)*ell/P)
    if np.ptp(q) == 0:
        t = q[0, 0]
        U, V = u*(1-2*t), offset
        ref = -8*u*a**4*V*(U**2-V**2)*(p/P[0]-p*p/P[1])
        close(gain, ref, "IY38")
        need(gain < 0. if t > 1.e-10 else abs(gain) < 1.e-12, "IY38 sign")
    else:
        need(abs(gain) > 1.e-7, "IY37 gain on test table")

    def undo(beta):
        # State axes are r,c,r',c',address,work.
        x = np.zeros((2, 2, 2, 2, m, w.shape[-1]))
        for i in range(m):
            for r in range(2):
                for c in range(2):
                    x[r, c, 0, 0, i] = rot(np.pi/4)[c, r]*w[i, c ^ r]/sqrt(2*m)
            x[:, :, 0, 0, i] = np.einsum("ba,rak->rbk", rot(beta[i]-np.pi/4),
                                            x[:, :, 0, 0, i])
        plus = np.cos(beta)[:, None]*A-np.sin(beta)[:, None]*B
        minus = np.sin(beta)[:, None]*A+np.cos(beta)[:, None]*B
        close(x[0, 0, 0, 0]*sqrt(2*m), plus, "IY31 P")
        close(x[0, 1, 0, 0]*sqrt(2*m), minus, "IY31 N")
        observed = []
        for wires in ((0, 2), (1, 3), (0, 1), (2, 3), (0, 2), (0,)):
            op = CX if len(wires) == 2 else rot(-np.pi/4)
            axes = list(wires)+[i for i in range(6) if i not in wires]
            y = x.transpose(axes)
            mat = y.reshape(len(op), -1)
            observed.append(np.einsum("ik,jk->ij", mat, mat))
            y = np.einsum("ij,jk->ik", op, mat).reshape(y.shape)
            x = y.transpose(np.argsort(axes))
        close(x[0, 0, 0, 0]*sqrt(m), plus, "IY32 first label")
        close(x[1, 1, 0, 1]*sqrt(m), -minus, "IY32 second label")
        addr = x.transpose(4, 0, 1, 2, 3, 5).reshape(m, -1)
        obs = np.einsum("ik,jk->ij", addr, addr)
        close(m*obs, np.cos(beta[:, None]-beta)*(np.einsum("ik,jk->ij", A, A)+np.einsum("ik,jk->ij", B, B)), "IY33")
        col = x[0, 0, 0, 0].sum(axis=0).reshape(2, 4, 2, 4)/sqrt(m)
        Ar = np.einsum("rtsk,r,t,s,k->r", col, v, root, v, root)
        return observed+[obs], np.sum(Ar**2/P)

    H = np.array([[(-1)**(bin(i & j).count("1")) for i in range(m)]
                  for j in range(m)], float)
    step = .43
    out = []
    for row in H:
        left, hp = undo(row*step)
        right, hm = undo(-row*step)
        for x, y in zip(left, right):
            close(x, y, "IY32 local equality on both ends")
        if np.ptp(q):
            out.append(2*(hp-hm)/(gain*sin(2*step)))
        else:
            close(hp, hm, "IY37 constant field")
    if out:
        close(H.T@out, q[:, 1]-q[:, 0], "IY37 signed inverse", 2.e-10)


if __name__ == "__main__":
    words()
    series = [-1, 4, 3, 13, 9, 8, 18, 22, 4, -1, 8, 3, 23, 18, 13, 9]
    for d in range(1, 4):
        for code in (False, True):
            for helper in (False, True):
                experiment(d, code, helper, series[:2**(d+1)])
                experiment(d, code, helper, [4]*2**(d+1))
    print("IY1–12 signed recovery and null controls for 2, 4, 8 directions OK")
    for width in range(1, 4):
        aligned(width, series[:2**(width+1)])
        aligned(width, [4]*2**(width+1))
    print("IY19–27 aligned preparation, independent derivatives and tariff control OK")
    for width in range(1, 4):
        twin(series[:2**(width+1)])
        for power in (-1, 3, 4):
            twin([power]*2**(width+1))
    print("IY28–38 twin banks, local return, free pointer, sign and null controls OK")
