"""Two independent real preparations: exact routing and hostile joint directions.

The address bins are counted in Z[p]. Matchings with identical wiring are
run-length encoded, never sampled. Dense arithmetic is confined to the small
example. The affine stencil uses its existing independent gate circuit.
"""
from math import comb
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from check_single_stencil import circuit, data, m, M, h, z
from check_affine_source import fixture, p, need


def gold_mass(bits):
    # p^2 = 1-p. One pair of integers per weight class.
    L = 4*bits+16
    powers = [(1, 0)]
    for _ in range(2*L):
        a, b = powers[-1]
        powers.append((b, a-b))
    count = 2**bits
    whole, keep, tail = [0, 0], [0, 0], [0, 0]
    for j in range(L+1):
        n = comb(L, j)
        cycles, rest = divmod(n, count)
        for i in range(2):
            c = powers[L+j][i]
            whole[i] += c*n
            keep[i] += c*cycles*count
            tail[i] += c*rest
    need(whole == [1, 0] == [x+y for x, y in zip(keep, tail)], "exact mass")
    # Avoid cancellation in the large integer representation.
    lost = sum((comb(L, j) % count)*p**(L+j) for j in range(L+1))
    need(0 < lost <= (L+1)*count*p**L < .5, "tail retained")
    return 1-lost


def apply(a, x):
    return np.einsum("ij,j->i", a, x)


def wiring(D, phi):
    # Compute the common denominator, pad, and remove whole runs of matches.
    N = len(D)
    c = 0
    while np.sum(abs(D), axis=1).max() > 2.**(c-2):
        c += 1
    k = c
    while np.any(np.modf(np.ldexp(D, k-c))[0]):
        k += 1
    signed = np.ldexp(D, k-c).astype(np.int64)
    left = abs(signed)
    deg = 1 << k
    full = left.copy()
    row, col = deg-full.sum(1), deg-full.sum(0)
    i = j = 0
    while i < N and j < N:
        d = min(row[i], col[j])
        full[i, j] += d
        row[i] -= d
        col[j] -= d
        i += int(row[i] == 0)
        j += int(col[j] == 0)
    need(not row.any() and not col.any(), "regular completion")
    used = np.zeros_like(signed)
    addr = np.arange(N)
    padded = np.r_[phi, np.zeros_like(phi)]
    total, slots, runs = 0., 0, 0
    while full.any():
        mate = maximum_bipartite_matching(csr_matrix(full), perm_type="column")
        need(min(mate) >= 0, "perfect matching")
        n = full[addr, mate].min()
        actual = left[addr, mate]
        if (actual > 0).any():
            n = min(n, actual[actual > 0].min())
        full[addr, mate] -= n
        left[addr, mate] -= n*(actual > 0)
        for sign in (-1, 1):
            mask = (actual > 0) & (sign*signed[addr, mate] > 0)
            used[addr[mask], mate[mask]] += sign*n
            # Explicit extension on two copies, including the zero compression.
            perm = np.r_[mate+N*(~mask), mate+N*mask]
            need(np.array_equal(np.sort(perm), np.arange(2*N)), "permutation")
            out = p*np.sqrt(p)*(padded[perm]+sign*padded)
            total += n*np.sum(out**2)
            slots += n
        runs += 1
    need(np.array_equal(used, signed) and slots == 2*deg, "integer operator")
    mu = gold_mass(k+1)
    lam = mu/2**(c+1)
    q = mu*total/slots+(1-mu)*2*p**3
    target = 2*p**3*(1+lam*np.sum(phi*apply(D, phi)))
    need(abs(q-target) < 3.e-15, "literal joint probability")
    print("routing:", N, "axes,", slots, "slots,", runs, "matching runs, q", q)
    return lam


def clock():
    # Physical Walsh selectors, then a different closure from the Gray clock.
    G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    flip = np.array([[0., 1.], [1., 0.]])
    n = 4
    for target in range(1 << (n-1)):
        for y in range(1 << (n-1)):
            a = np.eye(2)
            for s in range(1 << (n-1)):
                b = G.T if bin(s & target).count("1") % 2 else G
                x = flip if bin(s & y).count("1") % 2 else np.eye(2)
                a = x@b@b@x@a
            want = np.linalg.matrix_power(G, 1 << n) if y == target else np.eye(2)
            need(np.max(abs(a-want)) < 1.e-13, "selector")
    for n in range(2, 6):
        U = flip
        for j in range(n-1):
            U = np.kron(U, np.linalg.matrix_power(G, 1 << j))
        vec = np.eye(len(U))[0]
        cols = []
        for _ in range(len(U)):
            cols.append(vec)
            vec = apply(U, vec)
        need(U[0, 0] == 0 and np.linalg.matrix_rank(np.stack(cols)) == len(U),
             "two halves span")
        need((1+sum(1 << j for j in range(n-1))) % 2 == 0, "parity")
    # On a single root leg, an unmarked reset with nonzero amplitude
    # generally does not transmit the old difference, even with empty P.
    S = np.kron(G@G, np.linalg.matrix_power(G, 4))
    need(0 < abs(S[0, 0]) < 1 and np.linalg.norm(S[0, 1:])*abs(S[0, 0]) > .01,
         "last comparison incompatible with the empty cut")
    print("64 Walsh blocks, flip clock spans 4, 8, 16, 32 axes")


def small():
    # Coordinates are a, x, y, r, w, tau_a, tau_r, tau_w, and reserve.
    size, mass = 9, 64.
    rng = np.random.default_rng(3123)
    eye = np.eye(size)

    def xy(i, j):
        b = np.outer(eye[i], eye[j])
        return (b+b.T)/2

    def unit(x):
        return np.r_[x/np.sqrt(mass), np.sqrt(1-np.sum(x*x)/mass)]

    def raw(x, y, u, ell):
        a = np.sqrt(1+u[0])
        r0 = (x*y+u[1])/a
        w0 = (r0*x+u[2])/a
        return np.r_[a, x, y, r0, w0, ell/a]

    swap = np.eye(size**2).reshape((size,)*4).transpose(1, 0, 2, 3).reshape((size**2,)*2)
    D = swap.copy()
    for f, g in [(xy(0, 0)-eye/mass, xy(0, 5)), (xy(0, 3)-xy(1, 2), xy(0, 6)),
                 (xy(0, 4)-xy(1, 3), xy(0, 7)), (xy(0, 4), xy(0, 0))]:
        D += np.kron(f, g)+np.kron(g, f)
    x, y = .37, -.45
    u, ell = np.zeros(3), np.array([-.5*x*x*y, -x, -1.])
    center = raw(x, y, u, ell)
    psi = unit(center)
    product = np.kron(psi, psi)
    # Check routing on two distinct inputs.
    other = raw(.21, .5, rng.normal(size=3)*.2, rng.normal(size=3)*.3)
    lam = wiring(D, np.kron(psi, unit(other)))

    def score(l, r):
        w = np.kron(unit(l), unit(r))
        return np.sum(w*apply(D, w))

    def cost(l, r):
        return -4*np.log1p(-z*2*p**3*(1+lam*score(l, r)))

    q = 2*p**3*(1+lam*score(center, center))
    gain = 32*4*z/(1-z*q)*2*p**3*lam/(mass**2*h**2)
    step = 1.e-19j
    errors = []
    for side in (0, 1):
        for i in range(8):
            inputs = np.r_[x, y, u, ell] + step*np.eye(8)[i]
            pair = [center, center]
            pair[side] = raw(inputs[0], inputs[1], inputs[2:5], inputs[5:])
            result = cost(*pair).imag/(step.imag*gain)
            expected = h*h/32*np.r_[2*x*y, x*x, np.zeros(6)][i]
            errors.append(abs(result-expected))
    need(max(errors) < 1.e-12, "independent columns")
    c0, diff = (center+other)/2, (center-other)/2
    diag = score(c0+(1+step)*diff, c0-(1+step)*diff).imag/step.imag
    need(diag < -2*np.sum(diff**2)/mass, "strict approach")

    def deriv(d_u, d_l):
        return unit(raw(x, y, u+step*d_u, ell+step*d_l)).imag/step.imag

    e = np.eye(3)[1]
    dx, dy = deriv(u, e), deriv(e, u)
    w = np.kron(dx, dy)
    val = 4*mass**2*np.sum(w*apply(D, product))
    need(abs(val-1) < 1.e-12 and max(abs(dx@psi), abs(dy@psi)) < 1.e-13,
         "hidden joint tangent")
    for t in (0., .0001, .003):
        a = product+t*rng.normal(size=len(product))
        a /= np.linalg.norm(a)
        b = apply(D, a)
        theta = a@b
        res = np.linalg.norm(b-theta*a)
        av = a.reshape(size, size)
        v = (av[-1]+av[:, -1])/2
        lower = np.linalg.norm(apply(xy(0, 5), v))
        need(abs(av[-1, -1]) > .5 and .03 < lower <= 3*mass*res, "uniform obstruction")
    print("16 independent derivatives max", "%.3g" % max(errors),
          "joint scaled", "%.10g" % val, "radial", "%.6g" % diag)


def affine():
    # The existing circuit has one independent local anchor per work output.
    rng = np.random.default_rng(8871)
    inputs, w = data(fixture()[0])
    val, backward, raw = circuit(inputs)
    field, grad = backward(np.ones(m))
    need(np.max(abs(val-1-w)) < 1.e-12, "direct affine answers")
    # W = a^3 r = (1+u0)(val-1). The old output is 1+a*r.
    grad[0] += val-1
    mask = np.ones_like(grad, dtype=bool)
    mask[1:1+len(field)] = False
    ell = -grad*mask
    need(np.sum(raw**2)+np.sum(ell**2) < M/4, "reserve")
    need(np.max(abs(grad+ell)) < 1.e-13, "arithmetic rows")
    step = 1.e-20j
    err = 0.
    for _ in range(3):
        work, adj, us, ls, predicted = [], [], [], [], 0.
        for _side in range(2):
            du = rng.normal(size=grad.shape)*mask
            dl = rng.normal(size=grad.shape)*mask
            dx = [rng.normal(size=x.shape) for x in inputs]
            v = circuit([x+step*e for x, e in zip(inputs, dx)], step*du)[0]
            work.append(v-1)
            adj.append(1+step*du[0])
            us.append(step*du)
            ls.append(ell+step*dl)
            predicted += np.sum(field*np.vstack([x.reshape(-1, m) for x in dx]))
        # S has zero derivative on the diagonal, including opposite changes.
        observed = sum(np.sum(us[j]*ls[1-j])+np.sum(work[j]*adj[1-j]) for j in range(2))
        err = max(err, abs(observed.imag/step.imag-predicted))
    need(err < 1.e-9, "crossed probes on both independent linearizations")
    print("48 affine work outputs per line,", mask.sum(), "rows per line, error", "%.3g" % err)


if __name__ == "__main__":
    clock()
    small()
    affine()
