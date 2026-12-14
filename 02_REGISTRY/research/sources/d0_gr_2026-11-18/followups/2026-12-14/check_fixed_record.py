"""IZ. Small real masked circuits and actual heads. No physical tariff assumed."""
from itertools import product
from math import asin, atan2, cos, log, sin, sqrt
from pathlib import Path

import numpy as np

from check_return_on_code import CX, G, a, close, k, need, p, prior, rot, v

need(prior.blob(Path(__file__).with_name("check_return_on_code.py")) ==
     "e4ffc50e7cbeb6438c01e0e29ba096e8b0067565", "IY input")
I, X, Z = np.eye(2), np.eye(2)[::-1], np.diag([1., -1.])
zeta = 2.**-20


def tensor(*parts):
    ans = np.array([1.])
    for part in parts:
        ans = np.kron(ans, part)
    return ans


def mul(A, B):
    return np.einsum("ij,jk->ik", A, B)


def mv(A, v0):
    return np.einsum("ij,j->i", A, v0)


def front(psi, sites):
    n = psi.size.bit_length()-1
    axes = list(sites)+[j for j in range(n) if j not in sites]
    mat = psi.reshape((2,)*n).transpose(axes).reshape(2**len(sites), -1)
    return mat, axes


def apply(psi, op, *sites, check=False):
    mat, axes = front(psi, sites)
    if check:
        close(mul(mat, mat.T), np.eye(len(op))/len(op), ("local inputs", sites))
    return mul(op, mat).reshape((2,)*len(axes)).transpose(np.argsort(axes)).ravel()


def enc():
    out = np.zeros((32, 2))
    for x, z, i in product(range(2), repeat=3):
        out[24*x+6*z+(x^i), i] = (-1.)**(z*i)/2
    close(mul(out.T, out), I, "IZ5")
    return out


E = enc()
E2 = np.kron(E, E)
passive = tensor(*([v]*5))
ell = mv(E.T, passive)
sxi = np.array([[v[x]**2*v[x ^ i]*(p+(-1)**i*p**2)/2 for i in range(2)]
                for x in range(2)])
close(sxi.sum(axis=0), ell, "IZ10")
weights = 2*p*p*(ell@ell)*(sxi*sxi).sum(axis=0)


def turn(psi, j, op, check=True):
    for gate, sites in ((CX, (j+2, j)), (CX, (j, j+4)), (op, (j+4,)),
                        (CX, (j, j+4)), (CX, (j+2, j))):
        psi = apply(psi, gate, *sites, check=check)
    return psi


def add(psi, check=True):
    for sites in ((4, 9), (0, 5), (1, 6), (7, 2), (8, 3)):
        psi = apply(psi, CX, *sites, check=check)
    return psi


def sign(psi, j):
    for pos in (j+4, j):
        psi = apply(psi, Z, pos, check=True)
    return psi


def prepare(psi, reverse=False):
    bell = rot(np.pi/4)
    seq = [(G.T, (j,)) for j in range(5)]
    seq += [(bell, (0,)), (CX, (0, 1)), (bell, (2,)), (CX, (2, 3)), (CX, (0, 4))]
    for op, sites in (reversed(seq) if reverse else seq):
        psi = apply(psi, op.T if reverse else op, *sites)
    return psi


def circuit():
    close(prepare(passive), E[:, 0], "IZ5 prep")
    for v0 in list(np.eye(4))+list(np.random.default_rng(36).normal(size=(5, 4))):
        w = v0/np.linalg.norm(v0)
        psi = mv(E2, w)
        close(add(psi), mv(E2, CX@w), "IZ6 CX")
        for j in (0, 5):
            for op in (G, G.T, rot(.49), rot(-.23)):
                ctrl = np.kron(op, I) if j == 0 else np.kron(I, op)
                close(turn(psi, j, op), mv(E2, ctrl@w), "IZ6 R")
            ctrl = np.kron(Z, I) if j == 0 else np.kron(I, Z)
            close(sign(psi, j), mv(E2, ctrl@w), "IZ6 Z")
    for eps in (0., 1.e-3, -.27, 1.):
        col = np.array([cos(eps), sin(eps)])
        state = add(tensor(mv(E, col), E[:, 0])).reshape(32, 32)
        clean = np.stack([prepare(x, True) for x in E.T], axis=1)
        close(clean[:, 0], passive, "IZ8 neutral block")
        for y in (state, state.T):
            close(mul(y, y.T), mul(E*col**2, E.T), "IZ9 local exit")
        final = mul(clean*col, clean.T)
        close(passive@mv(final, passive), col[0], "IZ10 passive row")
    cross = np.outer(E[:, 0], E[:, 1])
    need(np.linalg.norm(cross+cross.T) > 1, "copy control")


def chart(Q, mu):
    amp, phase = np.hypot(2*a*p, k*(1-2*Q)), atan2(k*(1-2*Q), 2*a*p)
    t = (phase+asin((2*mu-1)/amp))/2
    C = np.diag([sqrt(1-Q), -sqrt(Q)])@np.array([[a, p], [p, a]])
    cols = C@rot(t).T
    probs = (cols*cols).sum(axis=0)
    close(probs, [1-mu, mu], "IZ3")
    u = mu*(1-mu)
    D = k*k*Q*(1-Q)
    close(np.linalg.det(cols)**2, D, "IZ3 determinant")
    mt = 2*cols[:, 0]@cols[:, 1]
    close(mt*mt, 4*(u-D), "IZ3 angular speed")
    need(mt > .84, "IZ4 available turn")
    M = (cols*(weights/probs))@cols.T
    close(np.linalg.det(M), weights.prod()*D/u, "IZ11")
    vals, vecs = np.linalg.eigh(M)
    B = rot(atan2(ell[1], ell[0])-atan2(vecs[1, 1], vecs[0, 1]))
    close((ell@B@M@B.T@ell)/(ell@ell), vals[1], "IZ14 maximum")
    gap = sqrt(weights.sum()**2-4*weights.prod()*D/u)
    close(vals, (weights.sum()+np.array([-gap, gap]))/2, "IZ14 spectrum")
    gain = weights.prod()*k*k*(1-2*Q)/(u*gap)
    need(gain > .000044, "IZ15 slope")
    return t, cols, B, vals[1], gain


def coords(rho):
    b = np.trace(rho@Z)
    g = np.trace(rho@G.T@Z@G)
    return np.array([b, (k*b-g)/(2*a*p)])


def tails(state, pairs):
    for head, tail in pairs:
        first = np.kron(I, G)@CX
        density = np.kron(I/2, np.outer(v, v))
        after = (CX@density@CX).reshape(2, 2, 2, 2).trace(axis1=0, axis2=2)
        for op, sites, ref in ((CX, (head, tail), density), (G, (tail,), after),
                               (CX, (head, tail), first@density@first.T)):
            red = front(state, sites)[0]
            close(mul(red, red.T), ref, "IZ7 local E0")
            state = apply(state, op, *sites)
    return state


def leaves(Q, mu):
    t, cols, B, top, _ = chart(Q, mu)
    # Small NPS2: event, pointer, controlled X, sign, inverse, common frame.
    bank = rot(asin(sqrt(Q))-atan2(p, a))
    state = tensor(E[:, 0], E[:, 0])
    state = turn(turn(state, 0, G), 5, G)
    state = turn(state, 0, bank)
    state = sign(add(state), 0)
    state = turn(turn(state, 0, bank.T), 0, B@bank)
    state = turn(state, 5, rot(t))
    close(state, mv(E2, (B@cols).ravel()), "NPS2 after handoff")
    state = tails(tensor(state, v, v), ((5, 10), (9, 11)))
    view, _ = front(state, (5, 9, 10, 11))
    view = view.reshape(2, 2, 2, 2, -1)
    base = tensor(*([v]*8))
    h, length = 0., 0.
    rays = {}
    for x, y in product(range(2), repeat=2):
        i = x ^ y
        w = view[x, y]
        if x:
            close(w[1], 0, "first 11 forbidden")
        if y:
            close(w[:, 1], 0, "second 11 forbidden")
        mass = np.sum(w*w)
        close(mass, [1-mu, mu][i]/2, "IZ7 leaf mass")
        length += mass*(2+x+y)
        proj = v[x]*v[y]*np.einsum("ijk,i,j,k->", w, v, v, base)
        close(proj, p*sxi[x, i]*(ell@B@cols[:, i]), "IZ10 full projection")
        h += proj**2/mass
        logical = mul(E.T, w.reshape(4, 32, -1).transpose(1, 0, 2).reshape(32, -1))
        rho = mul(logical, logical.T)/mass
        rays[x, y] = rho
        close(rho@rho, rho, "IZ12 pure conditional work")
    close(length, 3, "IZ7 no extra word")
    close(h, top, "IZ11 normalized RC3")
    for j, l in product(rays, repeat=2):
        same = sum(j) % 2 == sum(l) % 2
        swap = np.trace(rays[j]@rays[l])
        close((1-swap)/2, 0 if same else k*k*Q*(1-Q)/(2*mu*(1-mu)), "IZ12")
        close(2*swap-1, coords(rays[j])@coords(rays[l]), "single-bit audit")
    if mu == .5:
        need(max((rot(t)@v)[1]**2, (rot(t)@X@v)[0]**2) < .486, "IZ17 labels")
    return h


def swap_check():
    # Every matrix element of the two-setting, label-blind reader.
    for n in (1, 2, 3):
        d = 2**n
        ans = np.zeros((d*d, d*d))
        for z in range(d):
            bits = [i for i in range(n) if (z >> (n-1-i)) & 1]
            if not bits:
                op = np.eye(d)
            else:
                j = bits[0]
                op = np.zeros((d, d))
                for i in range(d):
                    r = np.eye(d)[i]
                    for l in bits[1:]:
                        r = apply(r, CX, j, l)
                    r = apply(r, (k*Z-G.T@Z@G)/(2*a*p), j)
                    for l in reversed(bits[1:]):
                        r = apply(r, CX, j, l)
                    op[:, i] = r
            rows = [i*d+(z ^ i) for i in range(d)]
            ans[np.ix_(rows, rows)] = op
        close(ans, np.eye(d*d).reshape(d, d, d, d).transpose(1, 0, 2, 3)
              .reshape(d*d, d*d), "IZ12 SWAP")
    diff = (np.eye(4)-np.kron(Z, Z))/2
    U = np.kron(G, G)
    close(np.linalg.eigvalsh(diff+U.T@diff@U), [0, 1-k, 1+k, 2],
          "two-setting address calibration")


def split():
    for mu in (.25, p*p, .5, .75):
        last = None
        for Q in (.064, .1, .14, .194):
            top = leaves(Q, mu)
            _, _, _, _, slope = chart(Q, mu)
            if last is not None:
                need(last-top > .000044*(Q-lo), "IZ15 finite bound")
            last, lo = top, Q
            eps = 1.e-5
            plus = chart(Q+eps, mu)[3]
            minus = chart(Q-eps, mu)[3]
            close((minus-plus)/(2*eps), slope, "IZ15 derivative", 1.e-10)
            need(top <= chart(Q, .5)[3]+1.e-14, "IZ17")
            need(weights.sum() > top, "label-dependent alignment loses the signal")
    # Finite configuration with most expensive leaf arbitrary.
    grid = np.linspace(.25, .75, 19)
    for charge in (lambda x: 0., lambda x: abs(x-.3), lambda x: 7*x-.1*x**3):
        def minimum(Q):
            return min(-4*log(1-zeta+zeta*chart(Q, u)[3])+charge(u) for u in grid)
        need(minimum(.194)-minimum(.064) > .000044*4*zeta*.13,
             "IZ16 minimum at common or changing frequency")


def fixed_gate():
    cz = np.diag([1., 1., 1., -1.])
    for x in list(np.eye(4))+[tensor(v, v)]:
        psi = mv(E2, x)
        for sites in ((4, 9), (0, 5)):
            psi = apply(psi, cz, *sites, check=True)
        for sites in ((5, 2), (6, 3), (0, 7), (1, 8)):
            psi = apply(psi, CX, *sites, check=True)
        close(psi, mv(E2, cz@x), "IZ22 masked CZ")
    for r, f in product(range(2), repeat=2):
        # Compute the physical action on both helper columns.
        seq = ((0, 1), (r, -1), (f, -1), (r ^ f, 1))
        mat = I
        for flag, power in seq:
            ctrl = X if flag else I
            mat = ctrl@(G if power == 1 else G.T)@ctrl@mat
        close(mat, np.linalg.matrix_power(G, 4*r*f), "IZ22")
    # Logical correctness must survive arbitrary finite key amplitudes.
    for x, z, y, t in product(range(2), repeat=4):
        data = tensor(v, X@v)
        b = np.zeros(1024)
        for i, j in product(range(2), repeat=2):
            pos = (24*x+6*z+(x ^ i))*32+24*y+6*t+(y ^ j)
            b[pos] = (-1)**(z*i+t*j)*data[2*i+j]
        b = add(turn(b, 0, G, False), False)
        b = turn(b, 5, G.T, False)
        for key in (0, 5):
            b = apply(b, CX, key, key+4)
            b = apply(b, cz, key+2, key+4)
        ref = np.kron(I, G.T)@CX@np.kron(G, I)@data
        base = (24*x+6*(z ^ t))*32+24*(x ^ y)+6*t
        close(b[base+np.array([0, 1, 32, 33])], ref, "literal key branch")


lam, nu = k*k, 1-k*k
single = p*v**2*ell**2*(ell@ell)


def one_head(Y, q, c):
    # Perform the actual two-CX logical readout and E0, retaining the zero tail.
    psi = tensor(mv(E2, Y.ravel()), I[:, 0], v)
    psi = apply(psi, CX, 5, 10)
    red = front(psi, (9, 10))[0]
    close(mul(red, red.T), np.diag([1-q, q, q, 1-q])/2, "IZ19 pair tariff")
    psi = apply(psi, CX, 9, 10)
    for gate, sites in ((CX, (10, 11)), (G, (11,)), (CX, (10, 11))):
        psi = apply(psi, gate, *sites)
    view = front(psi, (10, 11))[0].reshape(2, 2, -1)
    close(view[1, 1], 0, "IZ19 no 11")
    h = 0.
    for i, prob in enumerate((1-q, q)):
        close(np.sum(view[i]**2), prob, "IZ19 literal report law")
        amp = v[i]*np.dot(mv(view[i].T, v), tensor(passive, passive))
        close(amp, a*v[i]*ell[i]*(ell@Y[:, i]), "IZ19 passive amplitude")
        h += amp**2/prob
    M = (Y*(single/np.array([1-q, q])))@Y.T
    close(h, (ell@M@ell)/(ell@ell), "IZ19 h")
    close(np.linalg.det(M), single.prod()*(1-c*c/(q*(1-q))), "IZ19 det")


def actual(Q, angles, flip=True):
    # Address, sign of probe, event, comparator bit, helper, pointer.
    m = len(angles)
    result = np.zeros((m, 2, 2, 2, 2, 2))
    for i, b, e, f, r in product(
            range(m), range(2), range(2), range(2), range(2)):
        v0 = sqrt([1-Q[i, b], Q[i, b]][e]/(2*m))
        sent = rot(angles[i])[f, b]
        aux = np.linalg.matrix_power(G, 4*r*f)[:, 0]
        result[i, b, e, f, :, r] = (v0*sent*v[r ^ e]*(-1)**(e+int(flip)*e*r))*aux
    return result.reshape(-1, 2)


def single_value(Q, angles, demo=False):
    q = p*p+k*Q.mean()
    c = a*p*(lam*(1-2*Q.mean())+nu*np.mean((Q[:, 1]-Q[:, 0])*np.cos(2*angles)))
    gram = np.array([[1-q, c], [c, q]])
    factor = np.linalg.cholesky(gram).T
    M = (factor*(single/np.array([1-q, q])))@factor.T
    vals, vecs = np.linalg.eigh(M)
    W = 4*zeta/(1-zeta+zeta*vals[1])
    K = 2*W*single.prod()*c/(q*(1-q)*(vals[1]-vals[0]))
    need(c > .011 and K > .000017*4*zeta, "IZ25 positive coefficient")
    if demo:
        full = actual(Q, angles)
        close(mul(full.T, full), gram, "IZ24 direct columns")
        frame = rot(atan2(ell[1], ell[0])-atan2(vecs[1, 1], vecs[0, 1]))
        one_head(frame@factor, q, c)
        for angle in (0., .3, 1.):
            r = rot(angle)@frame
            need((ell@r@M@r.T@ell)/(ell@ell) < vals[1]+1.e-14, "IZ19 extremum")
        control = actual(Q, angles, False)
        close(mul(control.T, control)[0, 1], a*p*lam, "without sign all rows die")
    return vals[1], W, K


def rows():
    # One simultaneous signed system, both signs and a zero. Not a GR table.
    m, step = 8, 3.e-3
    H = np.array([[(-1)**(bin(s & i).count("1")) for i in range(m)] for s in range(m)])
    probe = np.array([1., -.84, 0., .52, -.7, .9, -.31, .27])
    Q = .123+step*np.outer(probe, [-1., 1.])
    for angles in (np.full(m, np.pi/4), np.linspace(.55, 1., m)):
        _, W, K = single_value(Q, angles, True)
        gain = 4*K*a*p*nu*step
        deriv = []
        for mask in H:
            w = 2.e-3
            hp = single_value(Q, angles+w*mask, True)[0]
            hm = single_value(Q, angles-w*mask, True)[0]
            # Exact difference of the squared overlaps from IZ24, then
            # rationalize the square roots in IZ19 at the central gain.
            c0 = a*p*lam*(1-2*Q.mean())
            c1 = a*p*nu*np.mean((Q[:, 1]-Q[:, 0])*np.cos(2*angles))
            midpoint = c0+c1*cos(2*w)
            gap0 = 2*single_value(Q, angles)[0]-single.sum()
            avg_gap = hp+hm-single.sum()
            deriv.append(W*(hm-hp)/sin(2*w)*(c0+c1)/midpoint*avg_gap/gap0)
        close(mv(H.T, np.array(deriv))/gain, np.sin(2*angles)*probe, "IZ25 signed inverse", 3.e-8)
    for row in H:
        close(single_value(Q, row*.01)[0], single_value(Q, -row*.01)[0],
              "singular mixer kills every odd row")
    # General reader of IZ21, balanced and unbalanced changes.
    weights_j = np.arange(1, Q.size+1, dtype=float).reshape(Q.shape)
    weights_j /= weights_j.sum()
    rng = np.random.default_rng(36)
    dp, dd = rng.normal(size=(2,)+Q.shape)
    dp -= dp.mean()
    dd -= np.sum(dd*weights_j)
    def overlap(t):
        probs = weights_j+t*dp
        d = a+t*(dd-np.sum(dd*probs))
        close(np.sum(probs*d), a, "IZ21 nonlinear calibration")
        return a*p*np.sum(probs*d*(1-2*Q))
    eps = 1.e-5
    close((overlap(eps)-overlap(-eps))/(2*eps),
          -2*a*p*(a*np.sum(dp*Q)+np.sum(dd*weights_j*Q)), "IZ21", 1.e-9)


def query(psi, event, orientation, angle, old=False):
    # Reference, f, SAM, e, retained answer, original r. No access to r
    # during the common WORK turn. Retain e and f even on identical inputs.
    out = np.zeros((2, 2, len(event), 2, 2, 2))
    for ref, lab, j, e, r in product(range(2), range(2), range(len(event)),
                                      range(2), range(2)):
        amp = np.dot(orientation[lab], psi[ref, :, j])
        value = r*lab if old else [e, lab][r]
        aux = rot(angle*value)[:, 0]
        sign0 = (-1)**(e+int(old)*r*e)
        out[ref, lab, j, e, :, r] = (amp*sign0*sqrt([1-event[j], event[j]][e])
                                      *v[r ^ e])*aux
    return out.reshape(-1, 2)


def optimum(gram):
    C = np.linalg.cholesky(gram).T
    M = (C*(single/np.diag(gram)))@C.T
    vals, axes = np.linalg.eigh(M)
    w = 4*zeta/(1-zeta+zeta*vals[1])
    K = 2*w*single.prod()*gram[0, 1]/(gram[0, 0]*gram[1, 1]*(vals[1]-vals[0]))
    B = rot(atan2(ell[1], ell[0])-atan2(axes[1, 1], axes[0, 1]))
    return vals[1], w, K, B@C


def linked():
    event = np.array([.064, .171, .194, .105])
    psi = v[:, None]*v[None, :]
    psi = psi.ravel()
    ref = np.sum(psi**2*event)
    for old, angle in ((True, 4*atan2(p, a)), (False, np.pi/2),
                       (False, 4*atan2(p, a))):
        xi = cos(angle)
        for phi in (0., np.pi/4, np.pi/2, -.328):
            U = rot(phi)
            n = np.array([np.trace(P@U.T@Z@U)/2 for P in (Z, X)])
            close(n@n, 1, "IZ30 orientation")
            initial = I[:, :, None]*psi/sqrt(2)
            bank = query(initial, event, U, angle, old)
            gram = mul(bank.T, bank)
            h, W, K, Y = optimum(gram)
            one_head(Y, gram[1, 1], gram[0, 1])
            if not old and abs(xi) < 1.e-10:
                need(K > .00039*4*zeta, "IZ38")
            factor = 2*nu if old else 1-xi
            for j in range(1, 4):
                diff = 2*psi[0]*psi[j]*(event[j]-event[0])
                response = []
                for l, P in enumerate((Z, X)):
                    slopes = []
                    for w in (.01, -.01):
                        x, y = psi.copy(), psi.copy()
                        x[[0, j]] = rot(w)@x[[0, j]]
                        y[[0, j]] = rot(-w)@y[[0, j]]
                        src = ((I+P)[:, :, None]*x+(I-P)[:, :, None]*y)/(2*sqrt(2))
                        full = query(src, event, U, angle, old)
                        A = mul(full.T, full)
                        qp, qm = np.sum(x*x*event), np.sum(y*y*event)
                        q = p*p+k*(qp+qm)/2
                        if old:
                            c = a*p*(lam*(1-qp-qm)-nu*n[l]*(qp-qm))
                        else:
                            c = a*p*(1+xi-(1-xi)*n[l]*(qp-qm))/2
                        close(A, [[1-q, c], [c, q]], "IZ31 / IZ37 / IZ39")
                        slopes.append(A)
                    close(slopes[0][1, 1], slopes[1][1, 1], "unchanged AD1")
                    # Subtract Gram matrices before evaluating the differential
                    # at the shared frame. Rotation gives an exact sin(2w).
                    dc = (slopes[0][0, 1]-slopes[1][0, 1])/sin(.02)
                    response.append(-dc/(a*p*factor))
                close(np.dot(response, n), diff, "IZ32 signed recovery")
                close(np.linalg.norm(response), abs(diff), "IZ33 no blind angle")
            # Test the whole tangent algebra on f with this SAM, including
            # the skew-on-f symmetric-on-SAM sector omitted by two axes.
            rng = np.random.default_rng(340)
            full = rng.normal(size=(8, 8))
            block = (full-full.T).reshape(2, 4, 2, 4)
            dpsi = np.einsum("aibj,rbj->rai", block, initial)
            tangent = query(dpsi, event, U, angle, old)
            dgram = mul(bank.T, tangent)+mul(tangent.T, bank)
            dz = [np.einsum("ab,aibj->ij", P, block)/2 for P in (I, Z, X)]
            A0, Az, Ax = [2*np.dot(psi*event, O@psi) for O in dz]
            close(dgram[1, 1], k*A0, "IZ34 original event")
            dmean = -2*lam*A0 if old else 0.
            dc = a*p*(dmean-factor*(n[0]*Az+n[1]*Ax))
            close(dgram[0, 1], dc, "IZ34 whole tangent")
            # Differentiate the actual two normalized projectors at the
            # central full WORK axis, holding the frame fixed throughout.
            axis = mv(bank, np.linalg.solve(gram, Y.T@ell/np.linalg.norm(ell)))
            close(np.dot(axis, axis), 1, "IZ38 fixed optimal axis")
            col = mv(bank.T, axis)
            dcol = mv(tangent.T, axis)
            q = np.diag(gram)
            dh = np.sum(single*(2*col*dcol/q-col**2*np.diag(dgram)/q**2))
            gap = 2*h-single.sum()
            gu = q.prod()
            jq = W*single.prod()*gram[0, 1]**2*(1-2*q[1])/(gu**2*gap)
            close(-W*dh, jq*k*A0-K*dc, "IZ34/38 direct row", 2.e-19)

    for e, f in product(range(2), repeat=2):
        # A hidden query label leaves perfectly distinguishable answers but
        # destroys coherence even on matching e=f.
        close(np.dot(I[e], I[f]), float(e == f), "IZ35")
        close(np.dot(tensor(I[0], I[e]), tensor(I[1], I[f])), 0.,
              "IZ35 hidden selector")


if __name__ == "__main__":
    circuit()
    swap_check()
    split()
    fixed_gate()
    rows()
    linked()
    print("IZ: masked gates, fixed-law split, single 0/10, signed inverse,"
          " full preparation tangent and calibrated comparison OK. GR_closed=false")
