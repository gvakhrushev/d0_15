"""Two coherent path orders, one affine readout, and a reflected cycle.

Finite checks of the ideal port matrices. All failure flags are retained.
The 512-dimensional example is for one Spin coordinate and one address.
This tests neither a primitive-word compiler nor the physical access rules.
"""
import numpy as np


p = (np.sqrt(5.) - 1) / 2
split = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
eta = np.diag([1., -1., -1., -1.])
K, L = 2.5, 3.
a = p**2 + p**4
b = 2*p**3 * p*np.sqrt(p) / (np.sqrt(5)*L*K**4)
width = 512
arm = width // 2


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


def check(left, right, what, tol=4e-12):
    delta = np.max(np.abs(left-right))
    need(delta < tol, f"{what}, error {delta}")


def mul(first, *rest):
    for other in rest:
        first = np.einsum("ij,jk->ik", first, other)
    return first


def lorentz(generator):
    return np.linalg.solve(np.eye(4) - generator/2, np.eye(4) + generator/2)


def extension(block):
    u, s, vt = np.linalg.svd(block)
    need(s.max() < 1., "strict attenuation")
    c = np.sqrt(1 - s*s)
    j = np.block([[block, mul(u*c, u.T)], [mul(vt.T*c, vt), -block.T]])
    check(mul(j.T, j), np.eye(10), "orthogonal on all accepted and rejected inputs")
    return j


def probes(seed, h, mu, nu, powers):
    rng = np.random.default_rng(seed)
    frames = np.eye(4) + .09*rng.normal(size=(4, 4, 4))
    # Vertices 0,1,2,3 stand for x, x+mu, x+nu, x+mu+nu.
    rulers = np.exp(.07 * rng.normal(size=(4, 2)))
    scales = np.prod(rulers**np.asarray(powers), axis=1)
    direct, pure, ratios = [], [], []
    for i, j, axis in [(0, 1, mu), (1, 3, nu), (2, 3, mu), (0, 2, nu)]:
        raw = .085 * rng.normal(size=(4, 4))
        u = lorentz(mul(eta, raw - raw.T))
        check(mul(u.T, eta, u), eta, "Lorentz edge")
        rho = scales[j]/scales[i]
        t = np.eye(5)
        t[:4, :4], t[:4, 4] = rho*u, h*frames[i, :, axis]
        direct.append(t)
        ratios.append(rho)
        pure.append(u)
    need(all(abs(r-1) > 1e-5 for r in ratios), "nontrivial ruler factors")
    check(ratios[0]*ratios[1]/(ratios[2]*ratios[3]), 1., "closed ruler product")
    d = mul(*path(pure))
    check(mul(*path(direct))[:4, :4], d, "scale drops out of linear block")
    check(mul(d.T, eta, d), eta, "Lorentz loop")
    return frames[0], direct, rng.normal(size=4)*.17


def path(edges):
    u, v, w, x = edges
    return [u, v, np.linalg.inv(w), np.linalg.inv(x)]


def reader(frame, mu, nu, y):
    inv = np.linalg.inv(frame)
    left = np.linalg.det(frame) * inv[mu]
    right = mul(eta, inv.T)[:, nu]
    c = np.zeros((5, 5))
    c[:4, :4] = np.outer(left, right)
    c[:4, 4] = y

    def contract(g):
        return np.einsum("i,ij,j->", left, g[:4, :4], right) + y.dot(g[:4, 4])
    return c, contract


def prepare(v, columns):
    # Householder on the full arm. The flag column is genuine padding.
    check(np.sum(v*v), 1., "unit input or reference")
    diff = -v.copy()
    diff[0] += 1
    norm = diff.dot(diff)
    need(norm > 1e-6, "nontrivial source")
    return columns - (2/norm)*np.outer(diff, np.einsum("i,ij->j", diff, columns))


def rotate(u, columns, half):
    view = columns.reshape(2, half, -1)
    view[:] = np.einsum("ij,jlk->ilk", u, view)


def experiment(edges, coeff, contract, all_inputs=False):
    forward = path(edges)
    inverse = [np.linalg.inv(u) for u in reversed(forward)]
    P, R = mul(*forward), mul(*inverse)
    check(R, np.linalg.inv(P), "independent reverse product")
    need(np.linalg.norm(P.T - R) > .01, "inverse is not the transposed block")
    # Data arm layout: order, success or first failure step, row, reference.
    # Six spare coordinates at the end of each arm include the norm flag.
    source = np.zeros(arm)
    source[:25] = np.eye(5).ravel()/np.sqrt(5)
    ref = np.zeros(arm)
    ref[125:150] = coeff.ravel()/L
    need(ref.dot(ref) < 1., "readout norm")
    ref[250] = np.sqrt(1-ref.dot(ref))
    # Execution on columns goes from the rightmost matrix to the leftmost.
    calls = [[extension(u/K) for u in reversed(seq)] for seq in (inverse, forward)]

    def run(v, undo):
        rotate(split, v, arm)
        if not undo:
            v[:arm] = prepare(ref, v[:arm])
            v[arm:] = prepare(source, v[arm:])
        data = v[arm:arm+250]
        rotate(split, data, 125)
        blocks = data.reshape(2, 5, 5, 5, -1)
        for t in (range(3, -1, -1) if undo else range(4)):
            for mode in (0, 1):
                cell = blocks[mode]
                incoming = cell[[0, t+1]].reshape(10, -1)
                j = calls[mode][t]
                cell[[0, t+1]] = mul(j.T if undo else j, incoming).reshape(2, 5, 5, -1)
        if not undo:
            # Include p from the exterior splitter in all three amplitudes.
            check(blocks[0, 0, :, :, 0], p*np.sqrt(p)*R/(K**4*np.sqrt(5)), "inverse port")
            check(blocks[1, 0, :, :, 0], p*p*P/(K**4*np.sqrt(5)), "direct port")
        rotate(split.T, data, 125)
        if not undo:
            check(blocks[1, 0, :, :, 0], p*p*np.sqrt(p)*(P-R)/(K**4*np.sqrt(5)),
                  "inner signed difference")
            need(np.sum(blocks[:, 1:, :, :, 0]**2) > .01, "failures really present")
            check(v[arm+250, 0], 0., "no overlap with norm flag")
        if undo:
            v[:arm] = prepare(ref, v[:arm])
            v[arm:] = prepare(source, v[arm:])
        rotate(split.T, v, arm)

    initial = np.eye(width) if all_inputs else np.eye(width, 1)
    v = initial.copy()
    run(v, False)
    q = np.sum(v[:arm, 0]**2)
    check(q + np.sum(v[arm:, 0]**2), 1., "complete output with every failure")
    check(q, a + b*contract(P-R), "unconditional probability")
    if all_inputs:
        check(mul(v.T, v), initial, "full 512-column Gram")
        run(v, True)
        check(v, initial, "reflected word on every input")
        # Direct reference for the monodromy: one G², then a cyclic shift.
        target = initial.copy()
        target[:2, :2] = mul(split, split)
        check(archive(v), np.roll(target, 2, axis=0), "ZC12c after reflection")
    return q


def archive(v):
    # ZC12c in (pair index, parity) coordinates.
    pairs = v.reshape(arm, 2, -1)
    out = np.einsum("ij,bjk->bik", split, pairs)
    out[:1] = np.einsum("ij,bjk->bik", split, out[:1])
    out[1:] = np.einsum("ij,bjk->bik", split.T, out[1:])
    return np.roll(out, 1, axis=0).reshape(v.shape)


def run_case(seed, h, mu, nu, powers):
    frame, edges, y = probes(seed, h, mu, nu, powers)
    c, contract = reader(frame, mu, nu, y)
    q = experiment(edges, c, contract, True)
    P = mul(*path(edges))
    R = np.linalg.inv(P)
    check(np.sum(c*(P-R)), contract(P-R), "vectorization convention")
    need(np.min(np.abs((P-R)[:4, 4])) > 1e-7, "all translation channels active")
    need(abs(contract(P-R)-y.dot((P-R)[:4, 4])) > 1e-5, "linear block active")
    step = 1e-3
    for axis in np.eye(4):
        plus, minus = [experiment(edges, *reader(frame, mu, nu, y+t*axis))
                       for t in (step, -step)]
        check((plus-minus)/(2*step*b), axis.dot((P-R)[:4, 4]), "reader row", 3e-9)
    no_translation = experiment(edges, *reader(frame, mu, nu, np.zeros(4)))
    check((q-no_translation)/b, y.dot((P-R)[:4, 4]), "translation versus linear part")
    # Change only the linear part of the first edge, keeping h e_mu fixed.
    for i in range(4):
        for j in range(i+1, 4):
            basis = np.zeros((5, 5))
            basis[i, j], basis[j, i] = eta[i, i], -eta[j, j]
            delta = mul(basis, P)
            delta[:, 4] -= np.einsum("ij,j->i", basis, edges[0][:, 4])
            target = contract(delta + mul(R, delta, R))
            def shift(s):
                word = list(edges)
                word[0] = edges[0].copy()
                word[0][:4, :4] = mul(lorentz(s*basis[:4, :4]), edges[0][:4, :4])
                return experiment(word, c, contract)
            t = 1.e-4
            slope = (shift(t)-shift(-t))/(2*t*b)
            check(slope, target, "six free Lorentz directions", 2.e-8)
    print(f"h={h}, powers={powers}, ordered face {(mu, nu)}, q={q:.13f}")
    return q


if __name__ == "__main__":
    first = run_case(231, .21, 0, 2, (1, 0))
    second = run_case(912, .13, 3, 1, (0, 1))
    need(abs(first-second) > 1e-6, "two distinct observations")
    print("512 input columns, both orders, no postselection, 4+6 free rows per case")
    print("reflected word and ZC12c closure on all columns")
