"""One finite D0 -> GR execution, including negative controls.

The field word is contracted using the original ordered scene calculation.
For explicit clock matrices we use the invariance of the two moving eigenvalues
under orthogonal changes of the two head bases. No full circuit synthesis
or physical precision budget is inferred from the field calculation.
"""
from pathlib import Path
import math
import sys

import numpy as np
from scipy.linalg import det

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-17"))
import check_q8_source as scene
from check_q8_exchange import need, scaled_weights


p, a, z = scene.p, scene.a, scene.z
KMAX = 4*p**3
anchor = scene.old.a0


def close(x, y, msg, tol=3.e-11):
    need(np.max(abs(np.asarray(x)-np.asarray(y))) <= tol, msg)


def product(x, *factors):
    # Explicit contractions avoid incorrect BLAS exception flags on Accelerate.
    for y in factors:
        x = np.einsum("ij,jk->ik", x, y)
    return x


def paid():
    # Both entries of each paid column and both signs. The two outer
    # half-frames are removed once. The shared endpoint is charged once.
    g = np.array([[a, -p], [p, a]])
    flips = np.array([[0., 1.], [1., 0.]])
    work = [g, flips, g, flips]
    endpoint = np.array([2, 3])
    raw, actual = np.eye(2), np.eye(2)
    for i, gate in enumerate(work):
        other = endpoint[::-1]
        draws = (np.array([[1, 2], [2, 1]]) if i % 2 == 0 else np.zeros((2, 2), dtype=int))
        twice = draws + endpoint[None, :] + other[:, None]
        need(not (twice[gate != 0] % 2).any(), "one integer charge on every live edge")
        A = np.sign(gate)*p**(twice//2-endpoint[None, :]-other[:, None])
        right = p**(endpoint/2 if not i else endpoint)
        raw = product(A*right[None, :], raw)
        actual = product(gate, actual)
        close(p**(other[:, None]/2)*A*p**(endpoint[None, :]/2), gate, "local seam")
        endpoint = other
    close(p**(endpoint[:, None]/2)*raw, actual, "all paths, including destructive interference")
    need(np.linalg.norm(raw-actual) > .1, "omitting the outer frames must fail")


def execution(w, head):
    d = len(w)
    eye = np.eye(d)
    H = np.diag([1.]*d+[0.]*d)
    v = w-eye[0]
    if np.linalg.norm(v) == 0:
        W = eye
    else:
        W = eye-2*np.outer(v, v)/(v @ v)
        W[:, -1] *= -1.
    close(W[:, 0], w, "the old output including refusals")
    sign = np.diag(1.-2.*head)
    C = product(W.T, sign, W)
    P = np.diag([1.]+[0.]*(d-1))
    E = product(C, P, C.T)
    ports = np.kron(np.array([[a, -p], [p, a]]), eye)
    L = np.block([[eye-2*P, np.zeros_like(P)], [np.zeros_like(P), 2*E-eye]])
    M = product(ports.T, L, ports)
    close(product(M, M), np.eye(2*d), "closing the real comparison")
    close(M[d:, :d], 2*a*p*(P+E-eye), "one equality comparison on the two ports")
    # Implement the central sign by a constant change of basis and two X gates.
    J = np.eye(2*d)[np.arange(2*d) ^ (d+1)]
    signs, basis = np.linalg.eigh(J)
    diagonal = np.concatenate((np.diag(eye-2*P), -np.diag(eye-2*P)))
    perm = np.argsort(diagonal, kind="stable")
    O = np.zeros_like(J)
    O[:, perm] = basis
    need(np.allclose(signs, diagonal[perm]), "orientation pairing")
    if det(O) < 0:
        O[:, 0] *= -1.
    controlled = np.block([[eye, np.zeros_like(P)], [np.zeros_like(P), C.T]])
    V = product(O, controlled, ports)
    close(product(V.T, J, V), M, "the signed middle operation does not depend on w")
    return (V, J, V.T), M, H


def single_address_output(first, second, payload, width):
    # The original statement is invariant under rerouting the SAME payload
    # to another internal label. It does not equate the payloads themselves.
    ref = 1./first
    ref /= np.linalg.norm(ref)
    close(ref, second, "the reciprocal row is the physically reversed golden column")
    index = np.arange(1 << width)
    accepted = first*second
    for bit in range(width):
        close(accepted[index], accepted[index ^ (1 << bit)],
              "no response to a change of internal name", 1.e-16)
    false = second.copy()
    false[index % 2 != 0] *= -1
    close(false**2, second**2, "same unmarked basis probabilities")
    need(abs(false[0]*first[0]-false[1]*first[1]) > 1.e-7, "an address mark detects the false row")
    close(np.einsum("i,i", second, second), 1., "full acceptance of the fixed old reference")
    return math.fsum(float(x) for x in first*payload*ref)


def signed_pair():
    # Ordered names 1,j,k,i. Their product, read on the old real name,
    # has to be independent of where a serial record was cut in two.
    mult = np.zeros((4, 4, 4))
    mult[0] = mult[:, 0] = np.eye(4)
    for i in range(1, 4):
        mult[i, i, 0] = -1
        j, k = i % 3 + 1, (i+1) % 3 + 1
        mult[i, j, k], mult[j, i, k] = 1, -1
    answer = mult[:, :, 0]
    def seam(C):
        return (np.einsum("irb,bj->irj", mult, C)-np.einsum("ib,rjb->irj", C, mult))
    need(not seam(answer).any() and not (answer-answer.T).any(), "shift of the internal cut")
    need(seam(np.eye(4)).any(), "turning over one half changes the question")
    close(answer, scene.eta, "the same pairing as in the old independent Euler calculation")
    return answer


PAIR = signed_pair()


def named_ends(state, label):
    # The incoming four questions are calibrated against the old names.
    # The outgoing test sees three alternative columns and the replacement.
    shape = state.shape[:-1]
    frame = state[..., :16].reshape(shape+(4, 4))
    test = np.einsum("...ji,jk->...ik", frame, PAIR)
    top = np.linalg.inv(test)
    origin = state[..., 66+4*label:70+4*label]
    lower = np.einsum("...ji,jk,...k->...i", top, PAIR, origin)
    full = np.concatenate((top, lower[..., None, :]), axis=-2)
    row = np.empty_like(frame)
    for i in range(4):
        alt = np.delete(frame, i, axis=-1)
        for j in range(4):
            row[..., i, j] = (-1)**(i+j)*np.linalg.det(np.delete(alt, j, axis=-2))
    if not np.iscomplexobj(state):
        close(np.einsum("...ij,...jk->...ik", test, top), np.eye(4), "all four old questions")
        close(np.einsum("...ij,...jk->...ik", row, frame),
              np.linalg.det(frame)[..., None, None]*np.eye(4), "other names cannot pass")
        need(np.max(np.linalg.norm(full, axis=-2))*np.max(np.linalg.norm(row, axis=-1)) < scene.old.L,
             "fixed physical reserves at the two ends")
    return full, row



# The fixed splitter of Book III, with the two actual registration words.
# At integral multiples of L use powers of the full one-turn matrix.
BETA = 2*p*p
ALPHA = math.asin(p)
PERIOD = 18  # two sets of three matrix blocks, two six-command copies of one outcome


def thermal_coefficients():
    """Positive Laurent coefficients on the original 33 vertices and 30 transverse modes."""
    m = np.array([9., 11., 13.])
    c = 1/(35-m)
    x = np.sqrt(m*c)
    block = np.outer(x, x)-np.diag(x*x)
    close(np.diag(block), 0., "no within-zone edges")
    size = 72
    values = np.zeros((2*size+1, 3, 3))
    values[size] = np.eye(3)
    rest = np.zeros((2*size+1, 3))
    rest[size] = 1
    out = np.zeros_like(values)
    hidden = np.zeros_like(rest)
    for j in range(size+1):
        out += values
        hidden += rest
        if j < size:
            side = np.roll(values, -1, axis=0)+np.roll(values, 1, axis=0)
            values = (BETA/(j+1))*(np.einsum("ij,njk->nik", block, values)+c[None, :, None]*side)
            rest = (BETA/(j+1))*c*(np.roll(rest, -1, axis=0)+np.roll(rest, 1, axis=0))
    coef = math.exp(-BETA)*(np.trace(out[size:], axis1=1, axis2=2)+np.einsum("ij,j->i", hidden[size:], m-1))
    need(coef.min() > 0 and 0 < coef[PERIOD] < 1.e-21, "resolved clock coefficient")
    # Direct heat spectrum on the original K(9,11,13) at three test phases.
    types = np.repeat([0, 1, 2], m.astype(int))
    C = c[types]
    B = (types[None, :] != types[:, None])*np.sqrt(np.outer(C, C))
    for co in (-1., .173, 1.):
        spec = np.linalg.eigvalsh(np.eye(33)-B-2*co*np.diag(C))
        real = np.exp(-BETA*spec).sum()
        fourier = coef[0]+2*np.sum(np.cos(np.arange(1, len(coef))*math.acos(co))*coef[1:])
        close(fourier, real, "all 33 heat modes at a time phase", 2.e-13)
    return coef, B, C


def second_word(q, bits=1, duplicate=False):
    """Return to the calibration of the same old name. No sign on a single chosen path."""
    v = np.array([np.sqrt(1-q), np.sqrt(q), 0, 0])
    e = np.eye(4)
    o = e[0]
    C = e-2*np.outer(np.array([-v[1], v[0], 0, 0]), np.array([-v[1], v[0], 0, 0]))
    C[3, 3] = -1
    P = np.outer(o, o)
    if duplicate:
        C[2:, 2:] = C[:2, :2]
        P[2, 2] = 1.
    E = product(C, P, C.T)
    G = np.array([[a, -p], [p, a]])
    port = np.kron(G, e)
    def question(A):
        D = np.kron(np.diag([1., 0.]), e-2*P)+np.kron(np.diag([0., 1.]), 2*A-e)
        return product(port.T, D, port)
    M = question(E)
    N = product(question(P), M)
    t = 2**bits
    idx = np.arange(t)
    R = np.eye(t)[:, 2*idx % t+(idx >> (bits-1))]
    record = product(R, np.kron(np.eye(t//2), G.T))
    flip = product(R, np.kron(np.eye(t//2), G.T[::-1]))
    wire = np.kron(np.diag([1.]*4+[0.]*4), np.kron(flip, flip))
    wire += np.kron(np.diag([0.]*4+[1.]*4), np.kron(record, record))
    def turn(operator):
        return product(wire, np.kron(operator, np.eye(t*t)))
    return turn(N), turn(M), N


def archive_variation(mon, q, coef):
    L, size, eps = PERIOD, len(mon), 1.e-20
    # Perturb one physical stage of each copy, or only its archive input.
    # The first-order skew matrix is the actual q derivative on that seam.
    dmon = second_word(q+1j*eps)[0].imag/eps
    generator = product(mon.T, dmon)
    close(generator+generator.T, 0., "independent physical angular probe")
    C = math.cos(L*ALPHA)
    S = math.sin(L*ALPHA)
    both = np.kron(np.array([[C, -S], [S, C]]), mon)
    def tangent(choice):
        J = np.kron(choice, generator)
        turn = both+1j*eps*product(both, J)
        Z = (359+2*coef[0])*L*2*size
        power = np.eye(2*size)
        for k in range(L, len(coef), L):
            power = product(power, turn)
            Z += 4*coef[k]*L*np.trace(power)
        return np.log(Z).imag/(eps*BETA)
    whole = tangent(np.eye(2))
    hidden = tangent(np.diag([0., 1.]))
    need(abs(whole) > 0 and abs(2*hidden/whole-1) < 1.e-12, "a free archive swallows the field")
    need(abs(tangent(np.diag([1., -1.]))/whole) < 1.e-12,
         "cancellation by a forbidden change of relative command")
    # The full weighted input is made once, with its reference kept.
    v = np.ones(1)
    for _ in range((size-1).bit_length()):
        v = np.kron(v, [a, p])
    close(np.sum(v*v), 1., "one joint reference, including all unused addresses")
    need(np.linalg.norm(generator*v[None, :]) > .01,
         "the archive-only change violates the one-delay verification")
    print("independent archive / field", hidden/whole, "full price derivative", whole, flush=True)


def record_history(mon, q, bits):
    dim = 2**bits
    v = np.ones(1)
    for _ in range(bits):
        v = np.kron(v, [a, p])
    work = np.eye(8)[0]
    carrier = np.kron(work, np.kron(v, v))
    for _ in range(bits):
        carrier = np.einsum("ij,j->i", mon, carrier)
    # Read the actual pair of records after the final write, with no
    # intermediate external projection on work or discarded path.
    table = (carrier.reshape(8, dim, dim)**2).sum(axis=0)
    close(np.trace(table), 1., "all copies consistent, no postselection")
    rate = KMAX*(1-(1-2*q)**2)
    for old in range(dim):
        last, law = 1, 1.
        for j in reversed(range(bits)):
            new = (old >> ((j+1) % bits)) & 1
            law *= 1-rate if last == new else rate
            last = new
        close(table[old, old], law, "the full law of the actual ordered tape", 3.e-13)
    return table


def literal_clock(coef):
    """No angle oracle. Every command here is a genuine golden turn, X or CX.
    Two histories use identical resources. One signs the head of G, the other
    of GG. Both are checked against the untouched old address.
    """
    G = np.array([[a, -p], [p, a]])
    X = np.eye(2)[::-1]
    size = 32
    idx = np.arange(size)
    def single(target, gate):
        unit = np.zeros((size, size))
        mask = 1 << target
        for i in idx:
            for b in (0, 1):
                unit[(i & ~mask) | (b << target), i] = gate[b, (i >> target) & 1]
        return unit
    def cx(head, tail):
        return np.eye(size)[:, idx ^ (((idx >> head) & 1) << tail)]
    med = single(4, G)
    def trial(u):
        commands = [single(3, G), single(3, X)]
        for _ in range(2):
            for i in range(2):
                for gate in ((G, G, X, X) if i < u else (G, X, G, X)):
                    commands.append(single(2, gate))
            commands.append(cx(3, 2))
        commands.append(single(3, X))
        commands.extend(single(3, g) for g in (X, G, X))
        for t in (1, 0):
            commands.extend(single(t, g) for g in (X, G, X))
            commands.extend([single(3, X), cx(3, t), single(3, X)])
        L = len(commands)
        need(L == 36, "all paid layers including both copies of one outcome")
        colour = np.array([bin(i).count("1") % 2 for i in idx])
        origin = colour.copy()
        actual = np.eye(size)
        raw = np.eye(size)
        edges = cost = 0
        for work in commands:
            op = product(med, work)
            rows, cols = np.nonzero(op)
            k = np.rint(np.log(op[rows, cols]**2)/math.log(p)).astype(int)
            need(k.min() >= 1 and k.max() <= 4, "two simultaneous elementary moves")
            next_colour = np.zeros_like(colour)
            next_colour[rows] = (colour[cols]+k) % 2
            twist = k+colour[cols]+next_colour[rows]+4
            need((twist % 2 == 0).all(), "one vertex debit for every incoming edge")
            c = twist//2
            A = np.zeros_like(op)
            A[rows, cols] = np.sign(op[rows, cols])*p**(c-4-colour[cols]-next_colour[rows])
            actual = product(op, actual)
            paid_step = A*p**(1+colour[None, :]/2)*p**(1+next_colour[:, None]/2)
            close(paid_step, op, "recover all normalized commands")
            raw = product(A*p**(2+colour[None, :]), raw)
            edges += len(rows)
            cost += int(c.sum())
            colour = next_colour
        close(colour, origin, "no uncharged parity marker across the clock seam")
        rescaled = raw*p**((colour[:, None]-origin[None, :])/2)
        close(rescaled, actual, "reconstruct the whole turn from net edge prices")
        C = math.cos(ALPHA*L)
        S = math.sin(ALPHA*L)
        mono = actual[:16, :16]/C
        close(actual, np.kron(np.array([[C, -S], [S, C]]), mono), "all letters on the same clock")
        w = np.eye(2)
        for _ in range(u):
            w = product(G, w)
        q = w[1, 0]**2
        z0 = np.diag([1., -1.])
        compare = product(z0, w.T, z0, w)
        # The chronological product on the second port is the commutator.
        M = np.eye(4)
        M[2:, 2:] = product(compare, compare)
        N = product(np.kron(G.T, np.eye(2)), M, np.kron(G, np.eye(2)))
        wire = np.kron(np.diag([1., 1., 0., 0.]), np.kron(G.T[::-1], G.T[::-1]))
        wire += np.kron(np.diag([0., 0., 1., 1.]), np.kron(G.T, G.T))
        close(mono, product(wire, np.kron(N, np.eye(4))), "compiled ordered question")
        close(np.trace(mono), (2*a)**2*(2-4*p*(1-(1-2*q)**2)), "the actual trace signal")
        return (L, edges, cost), actual
    counts, first = trial(1)
    other, second = trial(2)
    need(counts == other, "same length, same gross charge and number of arrows")
    L = counts[0]
    # Compute the small difference before adding the identical volume.
    Z = (359+2*coef[0])*L*size
    lead = 4*L*coef[L]*np.trace(second-first)
    difference = 0.
    A, B = np.eye(size), np.eye(size)
    for k in range(L, len(coef), L):
        A, B = product(A, first), product(B, second)
        Z += 4*L*coef[k]*np.trace(A)
        difference += 4*L*coef[k]*np.trace(B-A)
    need(abs(difference/lead-1) < 1.e-12, "same signal on the two real executions")
    delta = math.log1p(difference/Z)/BETA
    need(0 < abs(delta) < 1.e-80, "actual signal on the literal letters")
    print("literal G X CX clock, length, edges, gross", counts, "price change", delta, flush=True)


def paired_price(mon, derivative, coef, L):
    """Derivative from the work channel at exactly one refused lap."""
    Z = thermal_sum(mon, coef, L)
    y = mon.T
    answer = 0.
    for k in range(L, len(coef), L):
        answer += (k//L)*coef[k]*math.cos(k*ALPHA)*np.trace(product(y, derivative))
        y = product(y, mon)
    return 4*L*answer/(BETA*Z)


def from_active(W, first, twice, coef, L, coherent=False):
    """Only ordinary active outputs at one and two periods. No intermediate flag."""
    if coherent:
        u = math.cos(L*ALPHA)
        divisor = -math.sin(L*ALPHA)**2
    else:
        u = (1+(p-p*p)**L)/2
        divisor = (1-u)**2
    gap = twice-u*(product(W, first)+product(first, W))
    return paired_price(W, gap/divisor, coef, L)


def active_only(stages, U, W, coef, eps, price, scale):
    """One and two complete active outputs, both with and without dephasing.
    For every column independently take the derivative of the output density
    times the calibrated output. No reference copy or sum of path amplitudes.
    """
    L, d = len(stages), len(W)
    # input index, output ket, output bra
    pure = np.einsum("ij,ik->ijk", np.eye(d), np.eye(d))
    counts = [pure, 0.*pure]
    def propagate(matrix, xs):
        tmp = np.einsum("ij,bjk->bik", matrix, xs)
        return np.einsum("bik,jk->bij", tmp, matrix)
    def recover(xs, target):
        return np.einsum("bij,jb->ib", xs.imag/eps, target)
    split, joined = [], []
    target, full = np.eye(d), np.eye(2*d)
    for lap in (1, 2):
        for sides in stages:
            moved = [propagate(side, x) for side, x in zip(sides, counts)]
            counts = [p*moved[b]+p*p*moved[1-b] for b in (0, 1)]
        target, full = product(W, target), product(U, full)
        expected = np.einsum("ij,kj->jik", target, target)
        factor = (1+(p-p*p)**(lap*L))/2
        close(counts[0].real, factor*expected, "unobserved archive and all active columns")
        split.append(recover(counts[0], target))
        factor = math.cos(lap*L*ALPHA)
        data = propagate(full[:d, :d], pure)
        close(data.real, factor**2*expected, "coherent active channel, same clock")
        joined.append(recover(data, target)/factor)
    for coherent, pair in enumerate((split, joined)):
        cost = from_active(W, *pair, coef, L, coherent)
        need(abs(cost-price) < 5.e-9*scale, "all price derivatives using active endpoints only")
    return split


def two_laps(cmds, directions, coef, density=False):
    """Independently compare the coherent heat and genuinely separated medium histories.
    All intermediate outcomes are unobserved. Keep the first refusal and second acceptance.
    """
    L, d, eps = len(cmds), len(cmds[0]), 1.e-20
    G = np.array([[a, -p], [p, a]])
    H = np.kron(G, np.eye(d))
    stages = []
    U, W = np.eye(2*d), np.eye(d)
    for command, K in zip(cmds, directions):
        sides = [command+1j*eps*product(command, A) for A in K]
        stages.append(sides)
        mixed = np.zeros((2*d, 2*d), dtype=complex)
        mixed[:d, :d], mixed[d:, d:] = sides
        U = product(H, mixed, U)
        W = product(command, W)
    # Coherent action on both sectors on the full clock.
    power = np.eye(2*d)
    Z = (359+2*coef[0])*L*2*d
    for k in range(L, len(coef), L):
        power = product(power, U)
        Z += 4*L*coef[k]*np.trace(power)
    price = np.log(Z).imag/(eps*BETA)
    # Actual conditional channel on the retained input with reference.
    v = np.ones(1)
    for _ in range((d-1).bit_length()):
        v = np.kron(v, [a, p])
    omega = np.diag(v).ravel()
    if density:
        matrix = np.outer(omega, omega)
        states = [matrix, 0.*matrix]
    paths = [np.eye(d), np.zeros((d, d))]
    flip = (1-(p-p*p)**L)/2
    for i, sides in enumerate(stages*2):
        evolved = [product(side, x) for side, x in zip(sides, paths)]
        paths = [p*evolved[b]+p*p*evolved[1-b] for b in (0, 1)]
        if density:
            maps = [np.kron(side, np.eye(d)) for side in sides]
            evolved = [product(side, x, side.T) for side, x in zip(maps, states)]
            states = [p*evolved[b]+p*p*evolved[1-b] for b in (0, 1)]
        if i == L-1:
            direct = paths[0].imag/eps/(1-flip)
            paths[0] *= 0.
            if density:
                states[0] *= 0.
    pair = paths[0]/(flip*flip)
    close(pair.real, product(W, W), "conditional transfer for two actual laps")
    derivative = pair.imag/eps
    if density:
        rho = states[0]/(flip*flip)
        end = (product(W, W)*v[None, :]).ravel()
        close(rho.real, np.outer(end, end), "true unmarked work and its reference")
        response = np.einsum("ij,j->i", rho.imag/eps, end).reshape(d, d)/v[None, :]
        close(response, derivative, "operator from the density of one actual pair")
        derivative = response
    pulled = paired_price(W, derivative, coef, L)
    scale = 4*L*coef[L]/(BETA*Z.real)
    need(abs(pulled-price)/scale < 2.e-10, "unrestricted archive and retained variations")
    first, second = active_only(stages, U, W, coef, eps, price, scale)
    close(direct, first/(1-flip), "ordinary one-lap observation")
    return direct, derivative, price/scale


def pressure_test(cmds, mon, coef):
    rng = np.random.default_rng(712)
    def twisting(L, d):
        noise = rng.normal(size=(L, 2, d, d))
        return noise-noise.transpose(0, 1, 3, 2)
    n = len(mon)
    probe = twisting(len(cmds), n)
    _, _, full = two_laps(cmds, probe, coef)
    need(abs(full) > .01, "a nonzero combined response")
    # Relative changes are allowed to violate single-delay agreement away from the centre.
    probe[:, 1] = -probe[:, 0]
    fast, pair, relative = two_laps(cmds, probe, coef)
    need(abs(relative) < 1.e-10 and np.linalg.norm(pair) > .1, "free relative equation solved")
    # A change at the seam on the archive input never acts on the first lap.
    probe[:, 0] *= 0
    probe[1:, 1] *= 0
    fast, pair, from_q = two_laps(cmds, probe, coef)
    close(fast, 0., "an ordinary success alone misses the perturbation")
    need(abs(from_q) > .01 and np.linalg.norm(pair) > .1, "a return detects the missed price")
    # Independent channel-level replay at a small size. No amplitudes are
    # combined across lost statuses in this density calculation.
    for L in (1, 2, 3, 5, 9):
        short = [np.linalg.qr(rng.normal(size=(4, 4)))[0] for _ in range(L)]
        two_laps(short, twisting(L, 4), coef, density=True)
    print("all stages, relative, archive only, same heat units", full, relative, from_q, flush=True)


def book_clock():
    coef, B, c = thermal_coefficients()
    literal_clock(coef)
    L = PERIOD
    q = anchor
    v = np.array([math.sqrt(1-q), math.sqrt(q), 0., 0.])
    ops, M, H = execution(v, np.array([0, 1, 0, 1]))
    _, M0, _ = execution(np.eye(4)[0], np.array([0, 1, 0, 1]))
    for n in (1, 2, 3):
        mon, first, N = second_word(q, n)
        table = record_history(mon, q, n)
        if n == 2:
            extra = second_word(q, n, True)[0]
            close(record_history(extra, q, n), table, "the same blank history with a second old name")
            need(abs(np.trace(extra)-np.trace(mon)) > 1., "the same records can hide a different heat trace")
        close(N, product(M0, M), "return by the unchanged reference comparator")
        close(product(mon.T, mon), np.eye(len(mon)), "a reversible register")
        change = np.linalg.norm(N[4:, 0])**2
        close(change, KMAX*(1-(1-2*q)**2), "two successive questions about one name")
        close(np.trace(mon), (2*a)**2*(4-4*p*(1-(1-2*q)**2)), "full tape trace, every state")
        close(np.trace(first), np.trace(second_word(q+.02, n)[1]), "no first harmonic without return")
        need(abs(np.trace(mon)-np.trace(second_word(q+.02, n)[0])) > .01,
             "the relative question is essential")
    mon, _, N = second_word(q)
    archive_variation(mon, q, coef)
    dim = len(mon)
    G = np.array([[a, -p], [p, a]])
    toggle = np.kron(np.array([[0., 1.], [1., 0.]]), np.eye(4))
    cmds = [np.kron(y, np.eye(4)) for y in ops]
    ref, _, _ = execution(np.eye(4)[0], np.array([0, 1, 0, 1]))
    cmds += [np.kron(y, np.eye(4)) for y in ref]
    for bit in range(2):
        def slot(y):
            return np.kron(y, np.eye(2)) if bit == 0 else np.kron(np.eye(2), y)
        cross = np.kron(H, np.eye(4))+np.kron(np.eye(8)-H, slot(np.eye(2)[::-1]))
        cmds += [np.kron(np.eye(8), slot(y)) for y in (np.eye(2)[::-1], G, np.eye(2)[::-1])]
        cmds += [np.kron(toggle, np.eye(4)), cross, np.kron(toggle, np.eye(4))]
    need(len(cmds) == L, "no free closing command")
    pressure_test(cmds, mon, coef)
    V = np.zeros((dim*L, dim*L))
    for i, cmd in enumerate(cmds):
        j = (i+1) % L
        V[j*dim:(j+1)*dim, i*dim:(i+1)*dim] = cmd
    def full_turn(clock):
        # Preserve the actual ordered blocks. No dense repeated squaring.
        out = np.zeros_like(clock)
        count = len(clock)//L
        for i in range(L):
            indices = (np.arange(count)//dim*dim*L+i*dim+np.arange(count)%dim)
            pos, Mblock = indices, np.eye(count)
            for j in range(L):
                nxt = (np.arange(count)//dim*dim*L+((i+j+1) % L)*dim+np.arange(count)%dim)
                Mblock = product(clock[np.ix_(nxt, pos)], Mblock)
                pos = nxt
            out[np.ix_(indices, indices)] = Mblock
        return out
    V_L = full_turn(V)
    close(V_L[:dim, :dim], mon, "the actual product visits both questions and the tape")
    t = len(V)
    I = np.eye(t)
    # Different archive names at each stage. Recover their identification
    # from C and W without passing the original archive frame.
    J = I[:, np.arange(t)^(dim//2)]
    U = np.block([[a*V, -p*product(V, J.T)], [p*product(J, V), a*product(J, V, J.T)]])
    A, B0, C, D = U[:t, :t], U[:t, t:], U[t:, :t], U[t:, t:]
    close(product(C.T, C), p*p*I, "constant return on the whole retained sector")
    close(product(A.T, B0)+product(A, C.T), 0., "all medium rotations, including the seam")
    W = A/a
    rename = product(C, W.T)/p
    close(product(rename.T, rename), I, "archive isometry")
    close(B0, -p*product(W, rename.T), "the other use of the same names")
    close(D, a*product(rename, W, rename.T), "the whole hidden clock is recovered")
    close(product(D.T, D), p*I, "strict archive contraction")
    wrong = J.copy()
    wrong[:, [0, 1]] = wrong[:, [1, 0]]
    bad = -p*product(W, wrong.T)
    need(np.linalg.norm(product(A.T, bad)+product(A, C.T)) > .5,
         "a different archive frame at entry and exit fails the free equation")
    close(np.trace(full_turn(U)), 2*math.cos(L*ALPHA)*L*np.trace(mon),
          "first harmonic from all clock rows", 2.e-12)
    # Independent direct spectral check. Each unitary phase contributes
    # the full scene and its 359 extra harmonic modes.
    eig = np.linalg.eigvals(U)
    close(abs(eig), 1., "unitary temporal phases")
    eig0 = np.linalg.eigvalsh((np.eye(33)-B)[None, :, :]-2*eig.real[:, None, None]*np.diag(c))
    full = 359*len(U)+2*np.exp(-BETA*eig0).sum()
    close(full/len(U), thermal_sum(mon, coef).real/len(U), "all 425 modes per time coordinate", 1.e-11)
    print("calibrated clock", len(U), "time coordinates", 425*len(U), "modes",
          "full Z", full, "a_L", coef[L], flush=True)
    return coef


def thermal_sum(mon, coef, L=PERIOD):
    Z = (359+2*coef[0])*L*2*len(mon)
    power = np.eye(len(mon))
    for k in range(L, len(coef), L):
        power = product(power, mon)
        Z += 8*coef[k]*L*math.cos(k*ALPHA)*np.trace(power)
    return Z


def calibrated_source(delta, vectors, prefactor, h, coef, report):
    q = anchor+delta
    L = PERIOD
    mon = second_word(q)[0]
    Z = thermal_sum(mon, coef)
    # Differentiate the full logarithm at fixed field centre. Temporal
    # eigenvalues need not be differentiated or ordered. The determinant
    # contributes a constant for all the same calibrated controls.
    slope = 8*coef[L]*L*math.cos(L*ALPHA)*16*(2*a)**2*p*(2*q-1)/(BETA*Z)
    gamma = 4*prefactor*abs(slope)/h**2
    step = 1.e-20
    def value(dq):
        moved = second_word(q+1j*step*dq)[0]
        return np.log(thermal_sum(moved, coef))/BETA-L*len(mon)*np.log1p(-z*p*p)
    out = np.array([value(dq).imag for dq in vectors])/(step*gamma*h**4)
    if report:
        need(abs(value(1).imag/(step*slope)-1) < 2.e-12, "first term and full heat derivative")
        print("calibrated heat gain, block model", gamma, "sign", np.sign(slope), flush=True)
    # Give every column a different independent relative orientation as well
    # as the actual field change. Transfer its measured two-lap response.
    direction = second_word(q+1j*step)[0].imag/step
    rng = np.random.default_rng(7418)
    paired = []
    for dq in vectors:
        R = rng.normal(size=mon.shape)
        R = product(mon, R-R.T)
        # Opposite additive changes on the two seam inputs. Both are skew in
        # their input frames. The centre has one common transfer.
        M = product(mon, direction-R)+product(direction+R, mon)
        # Coarse active density with the intermediate status discarded. The
        # geometric perturbation and the relative one sit at the first seam.
        keep = .5*(1+(p-p*p)**L)
        first = keep*(direction-R)
        twice = keep*(product(mon, first)+product(first, mon))+(1-keep)**2*M
        paired.append(from_active(mon, dq*first, dq*twice, coef, L))
    via_return = np.array(paired)/(gamma*h**4)
    close(via_return, out, "two-lap operator and all 74 full price derivatives", 8.e-11)
    return np.sign(slope)*via_return


def source(h, sample, info, weights, coef, inspect=False):
    # The old transport and adjoint are reused. Only two moving modes
    # remain after summing all translated starts and both measures.
    pts, sizes, nb, spec, edge, opposite, marked = info
    ans = np.zeros(74)
    raw = []
    gain = 4*sum(x for (n, _), x in weights.items() if n == 2)
    for label in (0, 1):
        block, db, ids = scene.links(h, sample, label, spec)
        back, dback = scene.turn(block, db, ids, edge, opposite, sizes)
        state = sample(h*pts/2)
        col, out = named_ends(state, label)
        dcol, dout = (x.imag/scene.tiny for x in named_ends(
            state[0]+1j*scene.tiny*np.eye(74)[scene.rows], label))
        out = out[:sizes[4]]
        v = np.zeros(len(out))
        d = np.zeros((len(out), len(scene.rows)))
        data = sizes, nb, edge, block, db, ids, back, dback, col, dcol
        for (n, powers), weight in weights.items():
            if not n or n % 2:
                continue
            need(n in (2, 4), "no dropped longer even word")
            f, df = scene.transport(powers, data)
            C = scene.TEST[n-1]*weight/gain
            v += np.einsum("xik,xgkj,gij->x", out, f[..., :4, :], C, optimize=True)
            d[:len(df)] += np.einsum("xik,xgrkj,gij->xr", out[:len(df)],
                                     df[..., :4, :], C, optimize=True)
            d[0] += np.einsum("rik,gkj,gij->r", dout, f[0, :, :4], C)
        offset = scene.SLOPE*gain*v
        need(np.max(abs(offset)) < .01, "local reserve")
        raw.append(offset)
        # This time all locations and both marks are controlled BEFORE
        # interference with one old reference. Do not take a pointwise slope.
        dx = scene.SLOPE*gain*d
        ans[scene.rows] += dx[marked == -1].sum(axis=0)
        for axis in scene.AXES:
            start = 16+24*label+6*axis
            ans[start:start+6] += dx[marked == axis, :6].sum(axis=0)
        need(not d[marked >= 0, 6:].any(), "all independent midpoint columns")
    addresses = np.concatenate(raw)
    width = (len(addresses)-1).bit_length()
    first, second = np.ones(1), np.ones(1)
    for _ in range(width):
        first, second = np.kron(first, [a, p]), np.kron(second, [p, a])
    weight = (a*p)**width
    close(first*second, weight, "all addresses and both measures carry one overlap", 1.e-16)
    padded = np.zeros(1 << width)
    padded[:len(addresses)] = addresses
    delta = single_address_output(first, second, padded, width)
    need(abs(delta-weight*math.fsum(float(x) for x in addresses)) < 1.e-32,
         "no address omitted, unused labels have a zero comparison but full clock")
    if inspect:
        print("one answer", len(addresses), "entries", width, "bits, overlap", weight, flush=True)
    complete = calibrated_source(delta, weight*ans, gain*scene.SLOPE*weight, h, coef, inspect)
    close(complete, ans/(4*gain*scene.SLOPE*h**2),
          "the 74 normalized rows on the full price", 2.e-10)
    return complete


def main():
    paid()
    coef = book_clock()
    weights = scaled_weights(scene.HORIZON, p, scene.c0)
    info = scene.lattice()
    state, gradient = scene.fixture()
    target = scene.reference(state, gradient, scene.tiny)
    time = 1.21
    need(scene.independent_euler(time) < 1.e-12, "independent Einstein and matter equations")
    need(abs(target).sum() > 1.e-4, "nonzero off-shell target")
    for label, sample, expected in (
            ("off", lambda x: state+product(x, gradient), target),
            ("solution", lambda x: scene.field(time+np.einsum("ni,i->n", x, scene.P[0])), np.zeros(74))):
        results = []
        for width in (128, 256, 512):
            h = 1/width
            actual = source(h, sample, info, weights, coef, inspect=(width == 128))
            ref = expected.copy()
            ref[16:64] /= h
            omega = sample(np.zeros((1, 4)))[0, 16:64].reshape(8, 6)
            jac = scene.derivative(scene.calibrated(h*omega, True), True)
            error = abs(actual-scene.pull(ref, jac))
            results.append([error[scene.rows].sum(), error[16:64].sum()])
            print(label, width, " ".join("%.10g" % x for x in results[-1]), flush=True)
        ratio = np.array(results[:-1])/np.array(results[1:])
        need(np.all(ratio > (3.5, 1.8)) and np.all(ratio < (4.5, 2.3)), "all 74 rows")


if __name__ == "__main__":
    main()
