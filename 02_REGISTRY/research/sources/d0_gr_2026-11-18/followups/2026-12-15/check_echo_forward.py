"""Forward XOR and JB39 on joint inputs. Finite checks of the
comparison and of its use on RC3, conditional on access to the tests.
"""
from math import sqrt

import numpy as np

from check_measured_ledger import born, check, close, mul, need, p, sectors, tensor, z
from check_common_reader import CX, G, Z, a, unit, v


rng = np.random.default_rng(334)


def noise(shape):
    return unit(rng.normal(size=shape)+1j*rng.normal(size=shape))


def squared(A):
    return np.vdot(A, A).real


def density(A):
    # Each row holds the unobserved amplitude vector for that visible address.
    return mul(A, A.conj().T)


def jb39():
    # The auxiliary birth v is cleaned, then CX, Z, inverse G and G.
    gate = tensor(np.eye(2), mul(G.T, v)[:, None])
    for stage in (CX, tensor(Z, np.eye(2)), tensor(G.T, G)):
        gate = mul(stage, gate)
    close(gate[1], a*p*np.array([1., -1.]), "JB39 signed 01 row")
    return gate


reader = jb39()


def joint_reject(pair):
    """First two axes visible, remaining axes purify an arbitrary joint input."""
    size = len(pair)
    need(pair.shape[1] == size and size > 1 and size & (size-1) == 0, "n-bit registers")
    # First register controls bitwise CX into the second, now read as d.
    # d=0 always accepts. For each nonzero d the pivot controls one CX
    # onto each other bit of its support. Keep all the other readouts.
    indices = np.arange(size)
    loss = 0.
    for d in range(1, size):
        pivot = d & -d
        rows = indices ^ np.where(indices & pivot, d ^ pivot, 0)
        block = pair[rows, rows ^ d]
        branches = np.stack([block[(indices & pivot) == b] for b in (0, pivot)])
        out = mul(reader, branches)
        close(squared(out), squared(block), "all auxiliary outcomes")
        loss += squared(out[1])
    swap = np.vdot(pair, pair.swapaxes(0, 1)).real
    close(loss, p**3*(squared(pair)-swap), "joint swap expectation")
    return loss


def reject(A, B):
    """Product inputs, also for subnormalized sectors."""
    loss = joint_reject(np.einsum("ih,jk->ijhk", A, B))
    overlap = np.vdot(density(A), density(B)).real
    close(loss, p**3*(squared(A)*squared(B)-overlap), "full XOR failure")
    return loss


def references():
    for n in (1, 2, 4):
        dim = 2**n
        W = noise((dim, 5))
        F = noise((dim, 1))
        h = mul(F.conj().T, W)
        close(reject(W, F), p**3*squared(W-mul(F, h)), "reference with hidden memory")
        mixed_loss = reject(W, W)
        close(mixed_loss, p**3*(1-squared(density(W))), "two mixed preparations")
        need(mixed_loss > .01, "mixed visible input")
        wrong = unit((W-mul(F, h))[:, :1])*noise((1, 3))
        close([reject(wrong, wrong), reject(wrong, F)], [0., p**3],
              "two identical pure errors pass without a reference")


def nps_steps():
    # Three visible bits: event (eight G), pointer, tail. Z and inverse G
    # stand for their logical actions, without a claim on primitive costs.
    load = [tensor(G, np.eye(4))]*8
    return (load+[tensor(CX, np.eye(2)), tensor(Z, np.eye(4))]
            +[gate.T for gate in reversed(load)]
            +[tensor(np.eye(2), CX), tensor(np.eye(4), G), tensor(np.eye(2), CX)])


def chain(steps):
    # Independently prepared mixed paid cuts. Only one local gate is used
    # in each comparison. The ideal pure trajectory checks the final error.
    ideal = born[:, None]
    paid = ideal
    budget = 0.
    for gate in steps:
        ideal = mul(gate, ideal)
        new = unit(np.column_stack([ideal+.002*noise(ideal.shape),
                                    .002*noise((len(ideal), 3))]))
        forward = mul(gate, paid)
        budget += sqrt(reject(new, forward)/p**3)
        paid = new
        defect = 1-squared(mul(ideal.conj().T, paid))
        # Triangle inequality for pure projector distances and L² over
        # independent ensembles gives the squared sum, also at each prefix.
        need(defect <= min(budget**2, budget)+1.e-12, "local forward comparison")
    need(.001 < budget < .1 and defect > 1.e-6, "nontrivial mixed chain")


def adjacent(pair, target):
    """Compare both marginals with the same pure target on the later cut."""
    close(squared(pair), 1., "normalized joint state")
    n = len(target)
    first = density(pair.reshape(n, -1))
    second = density(pair.swapaxes(0, 1).reshape(n, -1))
    good = np.outer(target, target.conj())
    bad = np.eye(n)-good

    def component(left, right):
        return np.einsum("ij,kl,jlh->ikh", left, right, pair)

    bg, gb, bb = component(bad, good), component(good, bad), component(bad, bad)
    errors = np.array([squared(bg), squared(gb)])+squared(bb)
    close(errors, [np.vdot(bad, rho).real for rho in (first, second)], "marginal errors")
    cost = joint_reject(pair)/p**3
    cross = squared(bg-gb.swapaxes(0, 1))
    close(cost, cross+.5*squared(bb-bb.swapaxes(0, 1)), "orthogonal swap sectors")
    gap = abs(sqrt(errors[0])-sqrt(errors[1]))
    need(gap <= abs(sqrt(squared(bg))-sqrt(squared(gb)))+1.e-12, "common BB term")
    need(gap <= sqrt(cross)+1.e-12, "reverse triangle")
    return first, second, errors, sqrt(cost)


def correlated_chain(steps):
    adjacent(noise((4, 4, 5)), noise(4))
    # A symmetric entangled state with identical mixed, completely wrong marginals.
    I = np.eye(4)
    wrong = np.diag([0., 1., 1., 0.])[:, :, None]/sqrt(2)
    left, right, errors, gap = adjacent(wrong, I[0])
    close(left, right, "identical hostile marginals")
    close([*errors, gap, squared(left)], [1., 1., 0., .5], "no initial calibration")

    # One pair per step. The forwarded marginal is the preceding actual
    # marginal. No joint extension over the whole chain is required.
    ideal, other = born, tensor(G[:, 1], v, v)
    rho = np.outer(born, born)
    length = len(steps)
    scale = sqrt(length**2+(length-1)**2)
    budget = 0.
    for i, gate in enumerate(steps, 1):
        ideal, other = mul(gate, ideal), mul(gate, other)
        # The last joint state is a pure entangled superposition of BG and GB.
        gg = sqrt(length**2+(length-1)**2-i**2-(i-1)**2)*np.outer(ideal, ideal)
        rest = i*np.outer(other, ideal)+(i-1)*np.outer(ideal, other)
        pair = np.stack([gg, rest], axis=2)/scale
        first, second, errors, gap = adjacent(pair, ideal)
        close(second, mul(gate, mul(rho, gate.conj().T)), "same successive marginals")
        rho = first
        budget += gap
        close(gap, 1/scale, "sharp correlated step")
        close(errors[0], budget**2, "sharp accumulated error")
    need(squared(rho) < .6, "mixed marginal of final pure entangled pair")


def clock(Q, U):
    state = mul(U, born)[:, None]
    q = p*p+p**3*Q
    weights = np.array([1-q, q])
    leaves = [mul(sector, state) for sector in sectors]
    close([squared(w) for w in leaves], [1-q, q, 0.], "A67, including 11")
    # Independent passive register includes pointer and unmeasured tail.
    # Every label is retained. Normalize once for the reached projection.
    losses = np.array([reject(w, born[:, None]) for w in leaves[:2]])
    hits = 1-losses/(p**3*weights)
    amplitudes = v-(a+p)*Q
    close(hits, [p*p, p**3]*amplitudes**2/weights, "matched A67 projections")
    ledger, J = check(U, q, hits/[p, p**3])
    close(ledger, 1-weights@hits, "measured visits")
    close(J, -np.log1p(-z)-np.log1p(z*(sum(hits)-1)), "one RC3 spin copy", 1.e-14)
    return np.array([sum(hits), ledger, J/z])


def matched():
    steps = nps_steps()
    chain(steps)
    correlated_chain(steps)
    U = np.eye(8)
    for gate in steps:
        U = mul(gate, U)
    # Obtain the event on the loaded cut, before the copy and return.
    loaded = born
    for gate in steps[:8]:
        loaded = mul(gate, loaded)
    Q = squared(loaded[4:])
    need(.064 < Q < .194, "physical event band")
    h, _, _ = clock(Q, U)

    # Real logical perturbation of the two matched legs around this word.
    def trial(t):
        c, s = np.cos(t), np.sin(t)
        R = tensor(np.array([[c, -s], [s, c]]), np.eye(4))
        actual = np.eye(8)
        for gate in steps[:8]+[R]+steps[8:10]+[R.T]+steps[10:]:
            actual = mul(gate, actual)
        x = squared(mul(R, loaded)[4:])
        return x, clock(x, actual)

    x0, left = trial(-.00001)
    x1, right = trial(.00001)
    q = p*p+p**3*Q
    weights, change = np.array([1-q, q]), np.array([-p**3, p**3])
    amp = v-(a+p)*Q
    work = np.array([p*p, p**3])
    dh = -work@(2*(a+p)*amp/weights+amp**2*change/weights**2)
    dl = 2*(a+p)*(work@amp)
    close((right-left)/(x1-x0), [dh, dl, -dh/(1-z+z*h)], "h, ledger, J/z slopes", 1.e-7)
    need(dh < 0 < dl, "matched orientation")
    print(f"Forward echo, correlated cuts and A67: Q={Q:.8f}, h={h:.8f}, dh/dQ={dh:.8f}")


if __name__ == "__main__":
    references()
    matched()
