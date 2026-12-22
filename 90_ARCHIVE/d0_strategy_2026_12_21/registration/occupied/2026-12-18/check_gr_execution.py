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


def thermal_coefficients(size=72):
    """Positive Laurent coefficients on the original 33 vertices and 30 transverse modes."""
    m = np.array([9., 11., 13.])
    c = 1/(35-m)
    x = np.sqrt(m*c)
    block = np.outer(x, x)-np.diag(x*x)
    close(np.diag(block), 0., "no within-zone edges")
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
        power = mon if k == L else product(power, mon)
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


def source(h, sample, info, weights, coef, inspect=False, separate=False):
    # The old transport and adjoint are reused. Only two moving modes
    # remain after summing all translated starts and both measures.
    pts, sizes, nb, spec, edge, opposite, marked = info
    parts = np.zeros((2, 74))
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
        ans = parts[label]
        ans[scene.rows] += dx[marked == -1].sum(axis=0)
        for axis in scene.AXES:
            start = 16+24*label+6*axis
            ans[start:start+6] += dx[marked == axis, :6].sum(axis=0)
        need(not d[marked >= 0, 6:].any(), "all independent midpoint columns")
    ans = parts.sum(axis=0)
    addresses = np.concatenate(raw)
    width = (len(addresses)-1).bit_length()
    first, second = np.ones(1), np.ones(1)
    for _ in range(width):
        first, second = np.kron(first, [a, p]), np.kron(second, [p, a])
    weight = (a*p)**width
    close(first*second, weight, "all addresses and both measures carry one overlap", 1.e-16)
    padded = np.zeros(1 << width)
    # The leading physical bit is the old measure. Reserve unused places
    # separately in the two halves, leaving the published overlap intact.
    half = 1 << (width-1)
    for i, branch in enumerate(raw):
        need(len(branch) <= half, "capacity of the physical measure bit")
        padded[i*half:i*half+len(branch)] = branch
    delta = single_address_output(first, second, padded, width)
    need(abs(delta-weight*math.fsum(float(x) for x in addresses)) < 1.e-32,
         "no address omitted, unused labels have a zero comparison but full clock")
    if inspect:
        print("one answer", len(addresses), "entries", width, "bits, overlap", weight, flush=True)
    complete = calibrated_source(delta, weight*ans, gain*scene.SLOPE*weight, h, coef, inspect)
    close(complete, ans/(4*gain*scene.SLOPE*h**2),
          "the 74 normalized rows on the full price", 2.e-10)
    if separate:
        offsets = weight*np.array([math.fsum(map(float, v)) for v in raw])
        close(offsets.sum(), delta, "one common question")
        return parts/(4*gain*scene.SLOPE*h*h), offsets, complete
    return complete


def paper_record(q0, q1, bits=1, uniform=False, detail=False):
    """The actual shared reporter and the full active writing operator.
    q_A are contributions above a_*. Use the two real work words of
    dimension two (one active column each). All other columns are paid.
    """
    from scipy.linalg import block_diag
    g = np.array([[a, -p], [p, a]])
    X = np.eye(2)[::-1]
    I2 = np.eye(2)
    mu = np.array([q0, q1])/(2*p**3)
    def prepared(x):
        w = x/(a*p)
        b = np.sqrt(1-w*w)
        return np.array([[w, -b], [b, w]])
    # Address bit and an actual success/failure degree of freedom.
    pr = np.kron(g, I2)
    read = np.kron(X@g, I2)
    R = product(read, block_diag(*map(prepared, mu)), pr)
    I4 = np.eye(4)
    It = np.eye(8)
    old = It[0]
    tag = np.kron(g, I4)
    W = product(np.kron(g.T, I4), block_diag(I4, R), tag)
    C = product(W.T, np.diag([-1]*4+[1]*4), W)
    co = C[:, 0]
    P = np.outer(old, old)
    D = product(It-2*P, It-2*np.outer(co, co))
    port = np.kron(g, It)
    N = product(port.T, block_diag(It, D), port)
    # The index j is the complement of the physical bit e after CX(tag,A).
    Tphys = product(block_diag(I4, np.kron(X, I2)), np.kron(I2, pr), tag)
    T = product(np.kron(I2, np.kron(X, I2)), Tphys)
    J = [product(T.T, np.diag([int(i//2 % 2 == j) for i in range(8)]), T)
         for j in (0, 1)]
    mass = np.array([2*p**3, anchor])
    v = np.array([0., -p**6])-2*np.array([q0, q1])
    close(v.sum(), co[0], "old q, one shared reporter")
    close([A[0, 0] for A in J], mass, "old label masses")
    close([np.sum(A*np.outer(co, co)) for A in J], mass, "tag return cancellation")
    close([A[0]@co for A in J], v, "old address transported twice")
    close([np.trace(A@(D-It)) for A in J], -4*mass+4*v.sum()*v,
          "two diagonal traces of the actual full question")
    # Cell order r,s. Both programs contain the same ten gates with
    # two placements of the existing controlled flips.
    B = np.kron(g.T, g.T)
    flip = np.kron(X, X)
    cs = np.eye(4)[:, [0, 3, 2, 1]]
    gg = np.kron(g@g, I2)
    hidden, gains = [], []
    for e in (0, 1):
        ce = np.kron(X if e else I2, I2)
        if uniform:
            H = I4
        else:
            H = product(ce, cs, gg, cs, gg.T, ce)
        close(H[:, 0], np.eye(4)[:, 0], "exact old blank action")
        hidden.append(H)
        l0 = np.trace(H@B)
        l1 = np.trace(flip@H@B)
        close(l1, 0., "upper status")
        gains.append(p*l0+p*p*l1)
    g0, g1 = gains
    if not uniform:
        close(g0+g1, 2*p**3*g1, "analytic imbalance")
        need(g0 < 0 < g1 and g0+g1 > 0, "two positive different limiting slopes")
    # Explicit paid writer before the shift of n cell pairs.
    record = sum(np.kron(j, h) for j, h in zip(J, hidden))
    V = block_diag(product(np.kron(It, flip), record), record)
    paid = np.eye(16)
    P0 = np.diag([1, 0, 0, 0])
    ready = np.kron(paid, P0)
    wanted = block_diag(np.kron(It, flip), np.eye(32))
    close(product(V, ready), product(wanted, ready), "full work, status, both copies on a fresh pair")
    close(product(V.T, V), np.eye(64), "full writer")
    def shift(value):
        rest = 4**(bits-1)
        return np.kron(value, np.eye(rest)).reshape(16, 4, rest, -1).transpose(
            0, 2, 1, 3).reshape(16*4*rest, -1)
    turn = shift(product(V, np.kron(N, B)))
    t1 = sum(np.trace(f@h@B) for f in (I4, flip) for h in hidden)*4
    t1 += 4*(v.sum()*(v @ gains)-mass @ gains)
    close(np.trace(turn), t1, "all occupied inputs and all shifted pairs")
    first = 8*((-v.sum())*np.array(gains)-(v @ gains))
    if detail:
        return turn, first, N, V, B, P0, shift, J, co
    return turn, first


def paper_test():
    for x, y in ((0., 0.), (.013, -.019), (-.023, .031)):
        for unif in (True, False):
            for n in (1, 2):
                A, g = paper_record(x, y, n, unif)
                for i in range(2):
                    z = 1j*1.e-19
                    M, _ = paper_record(x+(1-i)*z, y+i*z, n, unif)
                    close(np.trace(M).imag/z.imag, g[i], "two independent derivatives")
                if n == 1:
                    print("old work coupling", x, y, unif, g, g[0]/g[1], flush=True)


def exact_paper_writer():
    """Every single step of I4 including preparation and inverse frames.
    Integer coefficients of 1,a,a^2,a^3, a^4=1-a^2.
    """
    from collections import Counter
    def times_a(x):
        u, v, w, d = np.moveaxis(x, -1, 0)
        return np.stack((d, u, v-d, w), axis=-1)
    def command(data, letter):
        gate, i, k = letter
        alt = ids ^ i
        if gate == "X":
            return data[alt]
        if gate == "C":
            return data[np.where(ids & k, alt, ids)]
        low = (ids & i) == 0
        out = times_a(data)
        off = times_a(times_a(data[alt]))
        out[low] -= off[low]
        out[~low] += off[~low]
        return out
    def value(x):
        return np.einsum("...k,k->...", x, a**np.arange(4))
    def g(i):
        return [("G", i, 0)]
    def X(i):
        return [("X", i, 0)]
    def inv(i):
        return X(i)+g(i)+X(i)
    def cx(c, i):
        return [("C", i, c)]
    zc, t, e, r, s = 32, 16, 8, 2, 1
    ids = np.arange(64)
    I = np.zeros((64, 64, 4), dtype=np.int64)
    I[ids, ids, 0] = 1
    seed = I[:, ::4, :]
    for op in g(r)+g(s):
        seed = command(seed, op)
    Y, Z, E = cx(s, r), cx(s, e), cx(e, r)
    T, Tb = g(t)+g(e)+cx(t, e), cx(t, e)+inv(e)+inv(t)
    F = X(zc)+cx(zc, r)+X(zc)+X(zc)+cx(zc, s)+X(zc)
    results = []
    for uniform in (False, True):
        L, M = (Y, Z) if uniform else (Z, Y)
        center = L+E+M+g(r)*2+M+X(r)+g(r)*2+X(r)+E+L
        program = inv(r)+inv(s)+T+center[::-1]+Tb+F
        raw = seed.copy()
        whole = I.copy()
        color = np.array([bin(int(i)).count("1") % 2 for i in ids])
        start = color.copy()
        cost = Counter()
        prefixes = []
        for letter in program:
            gate, i, k = letter
            old = color.copy()
            if gate == "G":
                need(np.array_equal(color[ids ^ i], 1-color), "unit colour on golden target")
                color = 1-color
                ways = ((ids, 1), (ids ^ i, 2))
            else:
                go = ids ^ i if gate == "X" else np.where(ids & k, ids ^ i, ids)
                color = old[go]
                ways = ((go, 0),)
            for go, power in ways:
                twice = 4+old+color[go]+power
                need(not np.any(twice % 2), "integer work on every edge")
                cost.update((int(power), int(c//2)) for c in twice)
            raw = command(raw, letter)
            whole = command(whole, letter)
            prefixes.append(raw)
        need(len(program) == 34 and np.array_equal(start, color), "exact feedback colour")
        out = I[:, np.where(ids[::4] & zc, ids[::4], ids[::4] ^ 3), :]
        need(np.array_equal(raw, out), "writes every old status on both actual wires")
        result = paper_record(.0, .0, 1, uniform, True)
        V, B = result[3:5]
        close(value(whole), product(V, np.kron(np.eye(16), B)), "literal 34-letter word")
        results.append((Counter(program), cost, np.array(prefixes), whole))
    x, y = results
    need(x[:2] == y[:2], "same inventory and same charges on all paid arrows")
    need(np.array_equal(x[2], y[2]), "same state on every prepared prefix")
    need(not np.array_equal(x[3], y[3]), "separation on full inputs")
    print("I4 exact, 34 steps, old work and both copies, arrows",
          sum(x[1].values()), "gross", sum(k*n for (_, k), n in x[1].items()),
          "all 16 prepared columns at all prefixes agree", flush=True)

    # A separate completely literal test of the same missing implication.
    # Here e is the *existing* address bit and not a rotated one. No test
    # of a large field compiler is inferred from this four-state work.
    from fractions import Fraction as Rat
    ids = np.arange(32)
    zc, t, e = 16, 8, 4
    Y, Z, E = cx(s, r), cx(s, e), cx(e, r)
    F = X(zc)+cx(zc, r)+X(zc)+X(zc)+cx(zc, s)+X(zc)
    I = np.zeros((32, 32, 4), dtype=object)
    I[ids, ids, 0] = 1
    seed = command(command(I[:, ::4, :], g(s)[0]), g(r)[0])
    def controlled(i, j):
        # 1+(-1)^j-(-1)^(z+j)-(-1)^z.
        return g(i)+cx(j, i)+g(i)+cx(zc, i)+inv(i)+cx(j, i)+inv(i)+cx(zc, i)
    measured_orders={}
    def run(first, uniform, short=False):
        second = e if first == t else t
        R, U = controlled(first, second), controlled(second, first)
        main_word = g(zc)+(R+U+U+R)*2+inv(zc)
        L, M = (Y, Z) if uniform else (Z, Y)
        hand = (L+E+M+g(r)*2+M+X(r)+g(r)*2+X(r)+E+L)[::-1]
        program = main_word+inv(r)+inv(s)+hand+F
        if short:
            def quarter(sign):
                # Rotate l when z=t=1. Product of four signs =+1.
                R = g if sign > 0 else inv
                S = inv if sign > 0 else g
                return (R(e)+cx(t, e)+S(e)+cx(zc, e)+
                        R(e)+cx(t, e)+S(e)+cx(zc, e))
            main_word = g(zc)+quarter(first)+controlled(t, e)+quarter(-first)+inv(zc)
            if uniform:
                occupied_record_literal(main_word,first,command,seed,I)
                occupied_role_literal(main_word,first,command,seed,I)
                occupied_order_literal(main_word,first,command,seed,I)
                occupied_order_literal(main_word,first,command,seed,I,"I")
                for relative in (False, True):
                    measured_orders[first,relative]=occupied_checked_literal(main_word,first,command,seed,I,relative)
            hand = (X(r)+g(r)+X(s)+g(s)+cx(zc, e)+cx(e, r)
                    +(cx(s, e) if uniform else X(e))+cx(zc, s)+cx(s, e)+cx(e, r))
            program = main_word+hand
            if first == 1:
                # Even deleting several operations at once fails. Test
                # exactly all proper subsequences, retaining the order.
                states = [seed]
                for op in hand:
                    states.extend([command(x, op) for x in states])
                output = I[:, np.where(ids[::4] & zc, ids[::4], ids[::4] ^ 3), :]
                need(np.array_equal(states[-1], output), "both names, all work")
                need(not any(np.array_equal(abs(x), output) for x in states[:-1]),
                     "no proper subword writes both copies")
        cell = np.arange(64)
        start = np.array([bin(int(i)).count("1") % 2 for i in cell])
        color, cost, prefixes = start.copy(), Counter(), []
        data = np.concatenate((I, seed), axis=1)
        for op in program:
            gate, bit, ctrl = op
            data = command(data, op)
            prefixes.append(data[:, 32:])
            choices = [(cell, 1), (cell ^ bit, 2)] if gate == "G" else [
                (cell ^ bit if gate == "X" else np.where(cell & ctrl, cell ^ bit, cell), 0)]
            after = np.full(64, -1)
            for dest, power in choices:
                for d, k in ((dest, power+1), (dest ^ 32, power+2)):
                    col = color ^ (k % 2)
                    need(np.all((after[d] < 0) | (after[d] == col)), "all integer seams")
                    after[d] = col
                    twice = k+4+color+col
                    need((twice % 2 == 0).all(), "both environmental branches charged")
                    cost.update((int(k), int(x//2)) for x in twice)
            color = after
        need(len(program) == (50 if short else 124) and np.array_equal(color, start), "literal feedback seam")
        trace = data[ids, ids, :].sum(axis=0)
        return Counter(program), cost, np.array(prefixes), trace
    both = {(i, u): run(i, u) for i in (t, e) for u in (False, True)}
    for i in (t, e):
        need(np.array_equal(both[i, 0][2], both[i, 1][2]), "all 124 actual prefixes")
    for result in both.values():
        need(result[:2] == both[e, 0][:2], "same complete instruction and cost multisets")
    need(np.array_equal(both[e, 1][3], both[t, 1][3]), "symmetric comparison")
    # In Z[p] the only reduction is p^2=1-p. Use no floating subtraction.
    def mul(x, y):
        i, j = x
        l, m = y
        return i*l+j*m, i*m+j*l-j*m
    def add(x, y):
        return x[0]+y[0], x[1]+y[1]
    def powp(x, n):
        return mul(x, powp(x, n-1)) if n else (1, 0)
    def gt(x, bound):
        c = x[0]-bound
        if not x[1]:
            return c > 0
        q = Rat(-c, x[1])
        above = q < 0 or q*q+q < 1
        return above if x[1] > 0 else not above
    pp = (0, 1)
    cosine = add((-1, 0), mul((2, 0), powp(pp, 6)))
    q = powp(cosine, 4)
    miss = add((1, 0), mul((-1, 0), powp(cosine, 2)))
    delta_g = mul(mul((2, 0), powp(pp, 2)), add((8, -24), mul((16, 0), powp(pp, 2))))
    truth = mul(mul((8, 0), q), mul(delta_g, powp(miss, 2)))
    obs = both[e, 0][3]-both[t, 0][3]
    need(np.array_equal(obs, [truth[0], 0, truth[1], 0]), "ordered first trace in Z[p]")
    need(gt(q, Rat(623, 1000)) and not gt(q, Rat(624, 1000)) and
         gt(truth, Rat(-122, 1000)) and not gt(truth, Rat(-121, 1000)),
         "old q and oriented finite difference")
    n = 124
    ratio = Rat(1, 22*n)**n
    need(2*3**n*64*ratio/(1-ratio) < Rat(1, 10**100), "tail relative to first cosine")
    cost = both[e, 0][1]
    print("124 literal ticks including both environmental outcomes, arrows",
          sum(cost.values()), "gross", sum(c*n for (_, c), n in cost.items()),
          "q in (.623,.624), mixed t1(lt)-t1(tl) =", truth,
          "in Z[p], plain all-moment gap 0", flush=True)

    small = {(i, u): run(i, u, True) for i in (1, -1) for u in (True, False)}
    for k in (1, -1):
        need(np.array_equal(small[k, 0][2], small[k, 1][2]), "50 equal physical states")
        need(small[k, 0][1] == small[k, 1][1], "same prices including the environment")
    for u in (True, False):
        need(small[1, u][:2] == small[-1, u][:2], "same primitive inventory in two orders")
    need(np.array_equal(small[1, 1][3], small[-1, 1][3]), "symmetric short readout")
    # -8*a*p^3*(1-p^6)*sin(8 theta), sin(4 theta)=4*a*p^4.
    delta_short = mul((-64, 0), mul(powp(pp, 8), mul(add((1, 0),
                      mul((-1, 0), powp(pp, 6))), cosine)))
    actual = small[1, 0][3]-small[-1, 0][3]
    def comparison_coefficient_check():
        for relative in (False, True):
            (X,Y),(Z,W)=(measured_orders[v,relative] for v in (1,-1))
            need(np.array_equal(X,Z),"full old comparison at a common return angle")
            delta=2*actual if relative else np.array([-actual[2],0,actual[2]-actual[0],0])
            need(np.array_equal(Y-W,delta),"one control changes the exact first trace")
            first_traces=([48,0,-64,0],[491376,0,-795056,0]) if relative else (
                [352,0,-560,0],[397800,0,-643648,0])
            need(np.array_equal(np.array([X,Y]),first_traces),"absolute scale from all moving names")
            L=54+2*relative
            bound=Rat(1,22*L)**L
            need(2*3**L*64*bound/(1-bound)<Rat(1,10**100),"absolute remainder of this comparison")
    comparison_coefficient_check()
    need(np.array_equal(actual, [delta_short[0], 0, delta_short[1], 0]),
         "nonzero short contrast on the very same question")
    need(gt(delta_short, Rat(1143, 1000)) and not gt(delta_short, Rat(1144, 1000)),
         "exact order interval")
    ratio = Rat(1, 22*50)**50
    need(2*3**50*64*ratio/(1-ratio) < Rat(1, 10**100), "short heat tail")
    cost = small[1, 0][1]
    print("50 literal ticks, no proper writer subword, all 50 prefixes, arrows",
          sum(cost.values()), "gross", sum(c*n for (_, c), n in cost.items()),
          "q=p, unequal delta t1", delta_short, "in Z[p]", flush=True)

    # Independent meet-in-the-middle check on one arbitrary old bit,
    # two copies and one status. No imposed choice of gate placements.
    from itertools import product as tuples
    from collections import defaultdict
    ids = np.arange(16)
    I = np.zeros((16, 16, 4), dtype=np.int64)
    I[ids, ids, 0] = 1
    x0 = command(command(I[:, ::4, :], g(s)[0]), g(r)[0])
    target = I[:, np.where(ids[::4] & 8, ids[::4], ids[::4] ^ 3), :]
    plain = X(r)+g(r)+cx(8, r)+X(s)+g(s)+cx(8, s)
    U0 = I.copy()
    for op in plain:
        U0 = command(U0, op)
    available = [(k, i, 0) for k in ("X", "G") for i in (1, 2, 4, 8)]
    available += [("C", i, j) for i, j in tuples((1, 2, 4, 8), repeat=2) if i != j]
    initial = np.array([bin(i).count("1") % 2 for i in range(16)], dtype=np.int8)
    def half(X0, inverse):
        def walk(data, color, word):
            yield ((data.tobytes(), color.tobytes()), word)
            if len(word) == 3:
                return
            for op in available:
                k, i, j = op
                flip = ids ^ i
                if k == "G":
                    if not np.all(color[flip] != color):
                        continue
                    col = 1-color
                    new = command(data[flip], op)[flip] if inverse else command(data, op)
                else:
                    col = color[flip if k == "X" else np.where(ids & j, flip, ids)]
                    new = command(data, op)
                yield from walk(new, col, word+(op,))
        yield from walk(X0, initial, ())
    forward = defaultdict(list)
    for key, word in half(x0, False):
        forward[key].append(word)
    hits = set()
    for sign in (1, -1):
        for key, end in half(sign*target, True):
            for start_word in forward.get(key, ()):
                item = start_word+end[::-1]
                hits.add(item)
                full = I.copy()
                for op in item:
                    full = command(full, op)
                need(len(item) == 6 and np.array_equal(full, U0), "D2 on all occupied inputs")
    need(len(hits) == 20, "exactly the interleavings of two triples")
    print("D1-D4: all lengths through six, four bits, 20 shortest words,",
          "one full operator, cheapest for arbitrary spectral completions", flush=True)



    # Same initial preparation and all requested intermediate states.
    # At each slot find every single primitive which maps the current
    # prepared columns to the next ones. Track colour on *all* inputs.
    prefixes = [x0]
    opts = []
    reference = (X(2)+g(2)+X(1)+g(1)+cx(8,4)+cx(4,2)
                 +cx(1,4)+cx(8,1)+cx(1,4)+cx(4,2))
    for letter in reference:
        orig = prefixes[-1]
        dest = command(orig, letter)
        need(not np.array_equal(orig, dest), "each prescribed change has a test")
        choices = [gate for gate in available if np.array_equal(command(orig, gate), dest)]
        prefixes.append(dest)
        opts.append(choices)
    need([len(c) for c in opts] == [1,1,2,1,1,1,2,1,1,1], "only two ambiguous steps")
    valid = []
    for w0 in tuples(*opts):
        color = initial.copy()
        for gate, i, j in w0:
            if gate == "G":
                need((color[ids ^ i]+color == 1).all(), "colour on the target")
                color = 1-color
            else:
                color = color[ids ^ i if gate == "X" else np.where(ids & j, ids ^ i, ids)]
        if np.array_equal(color, initial):
            valid.append(w0)
    need(len(valid) == 2 and all(x[2] == ("X", 1, 0) for x in valid)
         and {x[6] for x in valid} == {("C", 4, 1), ("X", 4, 0)},
         "exactly two feasible shortest recorders of the scheduled history")
    # old q=p comparison in each of the two actual orders. A single
    # older pair costs six real swaps' constituent CX gates.
    chart = {0: (1, 0), 1: powp(pp, 3)}
    for j in range(2, 30):
        chart[j] = add(mul(mul((2, 0), chart[1]), chart[j-1]), mul((-1, 0), chart[j-2]))
    need(not gt(chart[25], 0) and gt(chart[28], 0), "exact signs of cos(50theta) and cos(56theta)")
    need(gt(chart[3], Rat(-3,4)) and not gt(chart[3], Rat(-1,2)), "three sizes cover both signs")
    for direction in (1, -1):
        obs = small[direction, True][3]-small[direction, False][3]
        truth = int(obs[0]), int(obs[2])
        need(obs[1] == obs[3] == 0 and gt(truth, Rat(4, 20)),
             "fixed prehistory, minimizer decided at length 50 or 56")
    # General lower bound (use a<4/5, p>618/1000 and p<619/1000).
    need(2*Rat(618,1000)-2*Rat(619,1000)**2-2*Rat(4,5)*Rat(619,1000)**3 > Rat(1,20),
         "uniform gap for d>=4")
    need(160*12**10*Rat(1, 22*10)**10 < Rat(1, 100),
         "all higher harmonics, L>=10 and n<=L")
    print("scheduled shortest words", len(valid), "minimum of the full price",
          "at 50 uniform and at 56 mixed, both signs on every three old depths", flush=True)



def short_record(q0, q1, bits=1, uniform=False, extra=0, detail=False):
    """Joint carrier with a common output reserve before the two old
    registers are compared. No postselection or omitted failure modes.
    """
    from scipy.linalg import block_diag
    g = np.array([[a, -p], [p, a]])
    X = np.eye(2)[::-1]
    K = 2*p**5
    s0, s1 = q0/K, q1/K
    I = np.eye(2+extra)
    def make(t, n):
        c = np.sqrt(1-t*t)
        M = block_diag(np.array([[t, -c], [c, t]]), np.eye(extra))
        if extra:
            rng = np.random.default_rng(152+n)
            for left in (True, False):
                A = block_diag(1., np.linalg.qr(rng.normal(size=(extra+1, extra+1)))[0])
                M = product(A, M) if left else product(M, A)
        return product(np.kron(g, I), block_diag(M, I))
    R = product(np.kron(X@g, np.eye(2*len(I))), block_diag(make(s0, 0), make(s1, 1)),
                np.kron(g, np.eye(2*len(I))))
    tag = np.kron(g, np.eye(len(R)))
    W = product(tag.T, block_diag(np.eye(len(R)), R), tag)
    old = np.eye(len(W))[0]
    u = product(W.T, np.diag([-1]*len(R)+[1]*len(R)), W)[:, 0]
    d = len(u)
    flip_work = np.kron(np.eye(4), np.kron(X, I))
    M = -2*p**3*a*p*p*(s0+s1-2)
    T = 4*p**6*a*p*p*(s0+s1+2) + 8*p**3*a*p*(p*p-p*(p*p*s0+p*s1))
    c = -p**6-2*(q0+q1)
    close([u[0], flip_work[0]@u, np.einsum("i,ij,j", u, flip_work, u)], [c, M, T], "short full Gram data")
    D = product(np.eye(d)-2*np.outer(old, old), np.eye(d)-2*np.outer(u, u))
    E = np.kron(g, np.eye(d))
    N = product(E.T, block_diag(np.eye(d), D), E)
    # Ten individual operations, including the common split and each
    # necessary use of the old wire. Colour tested by exact_paper_writer.
    m = 8*d
    ids = np.arange(m)
    flag = 4*len(I)
    status = 4*d
    U = np.kron(N, np.kron(g@X, g@X))
    for i, ctrl in ((flag, status), (2, flag), (flag, 1 if uniform else 0),
                    (1, status), (flag, 1), (2, flag)):
        U = U[np.where(ids & ctrl, ids ^ i, ids) if ctrl else ids ^ i]
    rest = 4**(bits-1)
    turn = np.kron(U, np.eye(rest)).reshape(2*d, 4, rest, -1).transpose(
        0, 2, 1, 3).reshape(m*rest, -1)
    if uniform:
        t1 = 4*p*(d+4*p*(c*c-1))
        g1 = np.repeat(-64*p*p*c, 2)
    else:
        t1 = 2*p*d+8*p*p*(c*c-1)-2*a*p**3*(-2*T+4*c*M)
        dM = -2*p**3*a*p*p/K
        dT = (4*p**6*a*p*p-8*p**3*a*p*p*np.array([p*p, p]))/K
        g1 = -32*p*p*c-2*a*p**3*(-2*dT+4*c*dM-8*M)
    close(np.trace(turn), t1, "the occupied tape of the short word contributes to heat")
    if detail:
        return N, flip_work, g1
    return turn, g1


def short_test():
    coef = thermal_coefficients(size=96)[0]
    d = (4*math.sqrt(5)+11)/41
    for unif in (False, True):
        for x, y in ((0., 0.), (.00131, -.00197)):
            M, g = short_record(x, y, uniform=unif)
            full, h = short_record(x, y, uniform=unif, extra=2)
            close(h, g, "all failure columns of the output reserve")
            for k, U in enumerate((M, full)):
                close(product(U.T, U), np.eye(len(U)), "whole ten-step implementation")
                for v, target in zip(np.eye(2), g):
                    A, _ = short_record(x+1j*1.e-19*v[0], y+1j*1.e-19*v[1],
                                        uniform=unif, extra=2*k)
                    close(np.trace(A).imag*1.e19, target, "joint short rate")
            if x == 0 and y == 0:
                w, gain = paper_gains(np.zeros(2), coef, unif, record=short_record)
                want = [1, 1] if unif else [1+d, 1-d]
                close(w, want, "minimal under deletion is insufficient")
                if not unif:
                    close(paper_gains(np.zeros(2), coef, unif, bits=2, length=46,
                                      record=short_record)[0], want, "second shifted pair")
                print("10-step write, uniform", unif, "full gain on 40-stage model", gain,
                      "first slopes", g.tolist(), "weights", w.tolist(), flush=True)


def registration_euler(x, dx):
    """Independent continuum density before any internal elimination.
    Duplicate one sector, pull its two copies back by the chain rule,
    then divide by two. This leaves the common coframe in both forms.
    """
    from check_vacuum_source import pullback
    eqs = []
    eps = scene.tiny
    for label in (0, 1):
        mask = np.r_[0:16, np.tile(np.arange(16+24*label, 40+24*label), 2),
                     [64+label]*2, np.tile(np.arange(66+4*label, 70+4*label), 2)]

        def density(y, dy):
            return scene.old.continuum(pullback(y), np.pad(dy, ((0, 0), (0, 88))))

        value, slope = x[mask], dx[:, mask]
        g = np.array([density(value+1j*eps*v, slope).imag/eps for v in np.eye(74)])
        for mu in range(4):
            q = value+1j*eps*slope[mu]
            base = density(q, slope)
            for k in range(66):
                shift = slope.copy()
                shift[mu, k] += 1
                g[k] -= (density(q, shift)-base).imag/eps
        eqs.append(np.bincount(mask, weights=.5*g, minlength=74))
    return np.array(eqs)


def paper_gains(offsets, coef, uniform=False, bits=1, length=40, record=paper_record):
    """Differentiate the full logarithm of a joint two-measure test.
    The small representative has two effective work outcomes per measure.
    The gain ratios use the same whole price, never sector-wise logs.
    """
    M, predicted = record(*offsets, bits, uniform)
    Z = thermal_sum(M, coef, length)
    need(359*2*len(M)*length < Z < 425*2*len(M)*length, "all spatial modes charged")
    dot = []
    eps = 1.e-20
    for direction in np.eye(2):
        N, _ = record(*(offsets+1j*eps*direction), bits, uniform)
        dot.append(np.log(thermal_sum(N, coef, length)).imag/(BETA*eps))
    factor = 8*coef[length]*length*math.cos(length*ALPHA)/(BETA*Z)
    dot = np.array(dot)
    close(dot/factor, predicted, "full heat gain versus the analytic first harmonic")
    need(np.prod(dot/factor) > 0, "both active contributions")
    return dot/np.mean(dot), np.mean(dot)


def paper_field_tests(state, gradient, info, weights, base_coef):
    from types import FunctionType
    # More coefficients for the 40-step effective clock. This is not
    # the synthesis cost of the large family of field words.
    coef = thermal_coefficients(size=96)[0]
    target = scene.reference(state, gradient, scene.tiny)
    need(abs(target).sum() > 1.e-4, "nonzero off-shell target")
    expected_weights = np.array([p*p, 1+p])
    w, g = paper_gains(np.zeros(2), coef)
    close(w, expected_weights, "actual limiting ratio")
    close(paper_gains(np.zeros(2), coef, True)[0], [1, 1], "common reporter")
    close(paper_gains(np.zeros(2), coef, bits=2, length=46)[0], w,
          "all shifted inputs on length two")
    print("full 40-stage matrix model, actual mean gain", g,
          "normalised weights", w.tolist(), flush=True)
    anchors = (np.array([1., 7.])/15,
               np.array([1., 2.])*math.sqrt((1+p**3)/(9*(4+p**3))))
    difference = (11+4*math.sqrt(5))/41
    short_weights = np.array([1+difference, 1-difference])
    anchors += (np.array([1., 2.])*math.sqrt(2/(9*(5-3*difference))),)
    contrast = (13+6*math.sqrt(5))/11
    relay_weights = np.array([1-contrast, 1+contrast])
    anchors += (np.array([1., 2.])*math.sqrt(2/(9*(5+3*contrast))),)
    contacts = [(mode, reg) for reg in (False, True) for mode in (1, 3)]
    lam = [p/(1+3*p*p+4*reg) if mode == 1 else -p/(3+p*p+4*reg)
           for mode, reg in contacts]
    anchors += tuple(np.array([1., 2.])*math.sqrt(2/(9*(5-3*c))) for c in lam)
    lam.extend([1/math.sqrt(5),1/3])
    anchors += tuple(np.array([1., 2.])*math.sqrt(2/(9*(5-3*c))) for c in lam[-2:])
    systems = np.stack((np.ones(2), w, short_weights, relay_weights,
                        *[np.array([1+c, 1-c]) for c in lam]))
    for slope, expected in zip(anchors[:2], ((0, -8*p/25), (p**5, 0))):
        vals = [1/3-1.5*np.dot(k, slope**2) for k in (np.ones(2), w)]
        close(vals, expected, "different metric equations in the original field units")
    close(1/3-1.5*np.dot(short_weights, anchors[0]**2), 8*difference/25,
          "short contrast in fixed field units")
    for c, law, sol in zip(lam,systems[4:],anchors[4:]):
        close(1/3-1.5*np.dot(law,anchors[0]**2),8*c/25,"on the unmodified solution")
        close(1/3-1.5*np.dot(np.ones(2),sol**2),-c/(5-3*c),"on the altered solution")
    t = 1.21
    for name, root in (("off", None), ("solution", 0), ("second-system", 1), ("short-system", 2),
                       ("early-receipt", 3), ("sign-1", 4), ("sign-3", 5),
                       ("regular-1", 6), ("regular-3", 7), ("first-mismatch", 8), ("central-receipt", 9)):
        if root is None:
            def sample(q):
                return state+product(q, gradient)
            x, dx = state, gradient
        else:
            calc = FunctionType(scene.field.__code__, dict(scene.field.__globals__, slope=anchors[root]))
            def sample(q):
                return calc(t+np.einsum("ni,i->n", q, scene.P[0]))
            x = calc(t)[0]
            dx = scene.P[0, :, None]*calc(t+1j*scene.tiny).imag/scene.tiny
        euler = registration_euler(x, dx)
        pair = product(systems, euler)
        if root is None:
            close(pair[0], scene.reference(x, dx, scene.tiny), "original independent continuum rows")
            need(np.min(abs(pair)) > 1.e-8, "ten forms have all 74 active off shell")
        else:
            close(pair[root], 0., "all 74 equations of the corresponding solution")
            other = np.arange(len(systems)) != root
            close(pair[other, 16:], 0., "the other nonmetric equations")
            if root < 8:
                need(np.min(np.max(abs(pair[:8, :16][other[:8]]), axis=1)) > .01, "metric equation separates previous solutions")
            need(np.min(np.max(abs(pair[other, :16]), axis=1)) > .002, "metric equation separates all solutions")
        errors = []
        for width in ((128, 256, 512) if root is None else (128, 256, 512, 1024)):
            h = 1/width
            split, offsets, original = source(h, sample, info, weights, base_coef,
                                              inspect=(width == 128), separate=True)
            current, gain = paper_gains(offsets, coef)
            close(split.sum(axis=0), original, "same old single report, all probes", 4.e-10)
            short, _ = paper_gains(a*offsets, coef, record=short_record)
            receipt, _ = relay_gains(a*offsets, coef, True)
            early, _ = relay_gains(a*offsets, coef, False)
            close(receipt @ split, original, "same clock, ordinary source", 4.e-10)
            signed = [signed_gains(offsets, coef, mode, reg)[0] for mode, reg in contacts]
            mismatched = reflected_gains(offsets,[0,1,1,0],coef)[0]
            central = receipt_price(offsets,coef,central=True)[0]
            signed.extend([gain/np.mean(gain) for gain in (mismatched,central)])
            got = np.stack((original, current @ split, short @ split, early @ split,
                            *[weights_s @ split for weights_s in signed]))
            ref = pair.copy()
            ref[:, 16:64] /= h
            omega = sample(np.zeros((1, 4)))[0, 16:64].reshape(8, 6)
            jac = scene.derivative(scene.calibrated(h*omega, True), True)
            error = abs(got-np.stack([scene.pull(v, jac) for v in ref]))
            err = np.stack((error[:, scene.rows].sum(axis=1),
                            error[:, 16:64].sum(axis=1)), axis=1)
            errors.append(err)
            metric = np.max(abs(got[:, :16]), axis=1)
            print(name, width, "74 original, I4, 10-step, early receipt, signed 1/3, regular 1/3, first mismatch, central receipt, nodes/angles", err.tolist(),
                  "metric norms", metric.tolist(), flush=True)
        ratio = np.asarray(errors[:-1])/errors[1:]
        need(np.all(ratio > (3.5, 1.8)) and np.all(ratio < (4.5, 2.3)),
             "all 74 rows in all ten systems on the old path sum")
        if root is not None:
            if root < 8:
                need(metric[root] < .0002 and min(metric[:8][other[:8]]) > .01, "previous wrong laws rejected")
            need(metric[root] < .0002 and min(metric[other]) > .002, "all wrong laws rejected")
    false_field_test(info,weights,base_coef)


def old_history_certificate():
    """Rigorous bound on b'(c) and r'(c) from the first preparation, all n>=2.
    Integer pairs in Z[p] calculate the moments and their derivatives at p^12.
    Rounded prediction vectors are proposals; exact residuals and a norm
    bound verify them. All inequalities are integer or rational arithmetic.
    """
    from math import isqrt
    from fractions import Fraction as Rat
    N = 64
    prec = 10**512
    S = 10**22
    root = isqrt(5*prec*prec)
    zero, one, phi = (0, 0), (1, 0), (0, 1)
    def mul(u, v):
        return (u[0]*v[0]+u[1]*v[1], u[1]*v[0]+u[0]*v[1]-u[1]*v[1])
    def add(*xs):
        return (sum(x for x, _ in xs), sum(y for _, y in xs))
    def times(k, u):
        return (k*u[0], k*u[1])
    pp = [one, phi]
    for i in range(2, 13):
        pp.append(mul(pp[-1], phi))
    P3, center = pp[3], add(pp[2], pp[4])
    u = add(times(2, pp[12]), (-1, 0))
    def fixed(a):
        x, y = a
        lo = (2*prec*x+(root-prec)*y)*S
        hi = lo+S*y
        f = (lo+prec)//(2*prec)
        need(max(abs(lo-2*prec*f), abs(hi-2*prec*f)) <= 2*prec, "rounding enclosure")
        return f
    # mu_i = A_i + B_i lambda, lambda^2=2 u lambda-1.
    # Differentiate the polynomial recurrence before substitution.
    moments = [(one, zero, zero, zero), (P3, pp[4], zero, zero)]
    while len(moments) <= N:
        A, B, dA, dB = moments[-1]
        U, V, dU, dV = moments[-2]
        def formula(x, y, s, t):
            val = add(mul(center, y), times(-1, mul(P3, t)))
            return (add(times(2, mul(P3, x)), times(-1, val)),
                    add(times(2, mul(P3, y)), mul(center, x),
                        times(-1, mul(P3, s)), times(2, mul(u, val))), val)
        xx, yy, rem = formula(A, B, U, V)
        dx, dy, _ = formula(dA, dB, dU, dV)
        moments.append((xx, yy, dx, add(dy, times(4, rem))))
    k = [fixed(add(A, mul(u, B))) for A, B, _, _ in moments]
    dk = [fixed(add(x, mul(u, y), times(2, B))) for _, B, x, y in moments]
    def residual(m, a, da):
        ea = sum(map(abs, a))
        ed = sum(map(abs, da))
        R = D = 0
        for i in range(1, m+1):
            h = [abs(i-j) for j in range(1, m+1)]
            R += abs(S*k[i]-sum(k[r]*x for r, x in zip(h, a)))+S+ea
            D += abs(S*dk[i]-sum(dk[r]*x+k[r]*y for r, x, y in zip(h, a, da)))+S+ea+ed
        return Rat(R, S*S), Rat(D, S*S)
    arow, drow = [], []
    v, w = S, 0
    margin = 1
    for m in range(1, N+1):
        # Fixed point Levinson recursion, no reliance on rounding accuracy.
        need(v > S//5, "positive predictor pivot")
        r = (k[m]*S-sum(x*k[m-i] for i, x in enumerate(arow, 1)))//v
        dr = (dk[m]*S-sum(y*k[m-i]+x*dk[m-i] for i, (x, y)
                       in enumerate(zip(arow, drow), 1))-w*r)//v
        arow, drow = ([x-r*y//S for x, y in zip(arow, arow[::-1])]+[r],
                      [x-(dr*z+r*y)//S for x, y, z in zip(drow, drow[::-1], arow[::-1])]+[dr])
        v, w = v*(S*S-r*r)//(S*S), (w*(S*S-r*r)-2*v*r*dr)//(S*S)
        err, der = residual(m, arow, drow)
        need(max(err, der) < Rat(1, 10**15), "rigorous finite predictor residuals")
        if m >= 2:
            lower = min(abs(drow[0]+i*drow[-1]) for i in (1, -1))
            if m >= 8:
                need(drow[0]-abs(drow[-1]) == lower, "either sign or any bounded joining entry")
            margin = min(margin, Rat(lower, S))
            need(Rat(lower, S) > Rat(13, 1000), "two critical extensions")
    # Pad this very same proposal with zeros for all larger n.
    t = Rat(619, 1000)
    A = [Rat(1)]+[Rat(abs(q), S) for q in arow]
    D = [Rat(0)]+[Rat(abs(q), S) for q in drow]
    tail = sum(x*t**(N-i) for i, x in enumerate(A))
    d_tail = sum(x*t**(N-i) for i, x in enumerate(D))
    err += tail*t/(1-t)
    der += (d_tail+19*N*tail)*t/(1-t)+19*tail*t/(1-t)**2
    correction = 5*(der+800*err)
    need(correction < Rat(1, 10**6) and
         Rat(drow[0], S)-2*correction > Rat(57, 1000), "bound for all n>64")
    print("old-history exact certificate n>=2; both signs, minimum through N", float(margin),
          "uniform derivative correction above N", float(correction), flush=True)
    return [q/S for q in k], [q/S for q in dk]



def history_moments(q, n):
    """No old input except |0,o,vv,...,vv>. Real 4-d representation."""
    c = (1-2*q)**2
    g = np.array([[a, -p], [p, a]])
    ct, st = 2*c-1, 2*np.sqrt(c*(1-c))
    from scipy.linalg import block_diag
    D = np.array([[ct, -st], [st, ct]])
    R = np.kron(g, np.eye(2))
    M = product(np.diag([p*p, p*p, p, p]), R.T, block_diag(np.eye(2), D), R)
    power = np.eye(4)
    data = [1.]
    for _ in range(n):
        power = product(power, M)
        data.append(power[0, 0])
    return np.array(data)


def history_choice(q, n, sign):
    """The whole moving part of a stationary completion.
    Computations admit a complex step without conjugating tangents."""
    v = history_moments(q, n)
    H = v[abs(np.subtract.outer(np.arange(n+1), np.arange(n+1)))]
    # A frame of unit vectors h_i with Gram matrix H.
    R = np.zeros_like(H)
    for i in range(n+1):
        for j in range(i, n+1):
            x = H[i,j]-np.sum(R[:i, i]*R[:i, j])
            R[i, j] = np.sqrt(x) if j == i else x/R[i, i]
    close(product(R.T, R), H, "physical history Gram")
    first, last, mid = R[:, 0], R[:, -1], R[:, 1:-1]
    past, future = R[:, :-1], R[:, 1:]
    nothing = np.eye(n+1)
    if n > 1:
        nothing = nothing-product(mid, np.linalg.inv(H[1:-1, 1:-1]), mid.T)
    x, y = (np.einsum("ij,j->i", nothing, a) for a in (first, last))
    x, y = x/np.sqrt(x@x), y/np.sqrt(y@y)
    r = x@y
    dz = (y-r*x)/np.sqrt(1-r*r)
    dw = (x-r*y)/np.sqrt(1-r*r)
    fixed = product(future, np.linalg.inv(H[:-1, :-1]), past.T)
    advance = fixed+sign*np.outer(dw, dz)
    close(product(advance.T, advance), np.eye(n+1), "first register extension")
    close(product(advance, past), future, "literal previous history")
    solve = np.einsum("ij,j->i", np.linalg.inv(H[:-1, :-1]), v[1:])
    close(np.trace(advance), solve[0]-sign*solve[-1], "two reflection signs")
    return advance, dz


def old_history_test():
    vals, rates = old_history_certificate()
    eps = 1.e-19
    coef = thermal_coefficients(size=96)[0]
    sample = history_moments(anchor+1j*eps, 64)
    close(sample.real, vals, "moments from a real old comparison")
    close(sample.imag/eps, 4*p**6*np.asarray(rates), "all predicted derivatives")
    for n in range(1, 13):
        for sign in (1, -1):
            U, w = history_choice(anchor, n, sign)
            Uc, _ = history_choice(anchor+1j*eps, n, sign)
            slope = np.trace(Uc).imag/eps
            if n == 1 and sign == 1:
                close(product(U, U), np.eye(2), "one record can be an involution")
                close(slope, 0., "one record does not force a source")
            else:
                need(abs(slope) > .012*4*p**6, "surviving gain in actual q units")
            from scipy.linalg import block_diag
            V = block_diag(U, 1., -1.)
            O = block_diag(Uc, 1., -1.)
            axis = np.r_[w, 0, 0]
            tail = np.column_stack((axis, np.eye(n+3)[:, -2:]))
            Vj = np.eye(n+3)
            for j in range(1, n+4):
                Vj = product(Vj, V)
                test = product(tail.T, Vj, tail)
                close(test, test.T, "stationarity on every unrecorded direction")
            # The unchanged stationary complement may be summed analytically.
            width = 8*4**n
            L = 40
            Z = thermal_sum(O, coef, L)
            rest = width-len(O)
            Z += rest*((359+2*coef[0])*2*L +
                       sum(8*L*coef[k]*math.cos(k*ALPHA) for k in range(L, len(coef), L)))
            gain = 8*L*coef[L]*math.cos(L*ALPHA)/(BETA*Z.real)
            close(np.log(Z).imag/(eps*BETA*gain), slope, "entire stationary price")
    print("single old preparation, both signs, n=1..12, one exact cancellation at n=1",
          "and the full moment certificate beyond", flush=True)


def fixed_spectrum(n, q):
    """Build an extension on exactly the paid memory, unchanged on
    work x status x new pair x arbitrary older pairs. No initial-state
    replacement. Orthogonal real coordinates at the period boundary.
    """
    from scipy.linalg import block_diag, null_space
    def pinv(U):
        left, val, right = np.linalg.svd(U, full_matrices=False)
        take = val > 1.e-10
        return product(right[take].T/val[take], left[:, take].T)
    g = np.array([[a, -p], [p, a]])
    c = (1-2*q)**2
    ht, st = 2*c-1, 2*np.sqrt(c*(1-c))
    D = np.array([[ht, -st], [st, ht]])
    k = 4
    port = np.kron(g, np.eye(2))
    N = product(port.T, block_diag(np.eye(2), D), port)
    rest = 4**(n-1)
    s, full = k*rest, k*4*rest
    B = np.kron(g.T, g.T)
    tape = B[0, :, None]
    J = np.kron(np.kron(np.eye(k), tape), np.eye(rest))
    M = product(np.diag([p*p, p*p, p, p]), N)
    a0 = np.eye(k)
    for _ in range(n-1):
        a0 = np.kron(a0, tape)
    def lap(Q):
        slot = block_diag(np.kron(np.eye(2), B[::-1]), np.kron(np.eye(2), B))
        data = np.kron(product(slot, np.kron(Q, np.eye(4))), np.eye(rest))
        return data.reshape(k, 4, rest, -1).transpose(0, 2, 1, 3).reshape(full, -1)
    old = lap(N)
    target = product(old, J)
    C = product(J.T, target)
    slot = a0
    past = []
    for j in range(n):
        past.append(slot)
        slot = product(C, slot)
    close(slot, product(past[-1], M), "end of compression")
    span = np.hstack(past)
    I = np.eye(s)
    tail = null_space(span.T)
    need(tail.shape[1] == s-n*k, "independent turns")
    nil = product(tail.T, C, tail)
    close(product(tail.T, C, span), 0., "reducing subspace forward")
    close(product(tail.T, C.T, span), 0., "reducing subspace backwards")
    nilpower = np.eye(len(nil))
    for depth in range(1, n):
        nilpower = product(nilpower, nil)
        close(product(nilpower, nilpower.T, nilpower), nilpower, "truncated shifts")
        close(np.sum(nilpower**2), (4**(n-1-depth)-(n-depth))*k, "fixed nil rank")
    I0 = np.eye(len(nil))
    dilation = np.block([[nil, I0-product(nil, nil.T)],
                         [I0-product(nil.T, nil), -nil.T]])

    R = max(6, n)
    m = R+n+1
    blocks, emb = [], []
    for j in range(m//2+1):
        ang = 2*math.pi*j/m
        u = np.exp(1j*ang)
        H, term = np.eye(k, dtype=complex), np.eye(k)
        for _ in range(R):
            term = product(term, M)/u
            H += term+term.T.conj()
        vals, vec = np.linalg.eigh(H)
        need(min(vals) > .05, "positive Fourier weights")
        half = product(vec*np.sqrt(vals/m), vec.T.conj())
        if j == 0 or 2*j == m:
            blocks.append(u.real*np.eye(k))
            emb.append(half.real)
        else:
            blocks.append(np.kron([[u.real, -u.imag], [u.imag, u.real]], np.eye(k)))
            emb.extend([np.sqrt(2.)*half.real, np.sqrt(2.)*half.imag])
    fixed = block_diag(*blocks)
    init = np.vstack(emb)
    generated = [init]
    power = np.eye(k)
    for _ in range(n):
        generated.append(product(fixed, generated[-1]))
        power = product(power, M)
        close(product(init.T, generated[-1]), power, "all finite matrix moments")
    match = product(np.hstack(generated[:-1]), pinv(span))
    free = full-len(fixed)-len(dilation)
    need(free > 0, "no extra physical memory")
    total = block_diag(fixed, dilation, np.eye(free))
    if det(total) < 0:
        total[-1,-1] = -1.
    embed = np.vstack((match, tail.T, np.zeros((len(nil)+free, s))))
    close(product(embed.T, embed), I, "compression embedded isometrically")
    close(product(embed.T, total, embed), C, "prescribed old compression")
    a1 = np.hstack((embed, product(total, embed)))
    a2 = np.hstack((J, target))
    close(product(a1.T, a1), product(a2.T, a2), "joint Gram matches")
    # This is a change of basis in the construction, not of physical data.
    Q = product(a2, pinv(a1))+product(null_space(a2.T), null_space(a1.T).T)
    close(product(Q.T, Q), np.eye(full), "identification of the two bases")
    V = product(Q, total, Q.T)
    close(product(V, J), target, "all physical columns, even previously modified records")
    close(product(V.T, V), np.eye(full), "paid orthogonal completion")
    need(det(V) > .99, "proper correction component")
    # One allowed tangent fixes every condition on those columns.
    eps = 1.e-19
    cq = (1-2*(q+1j*eps))**2
    tq, sq = 2*cq-1, 2*np.sqrt(cq*(1-cq))
    dN = product(port.T, block_diag(np.eye(2), [[tq, -sq], [sq, tq]]), port).imag/eps
    active = product(lap(dN), J, J.T)
    free_change = active-product(V, np.kron(product(N.T, dN), np.eye(4*rest)))
    close(product(free_change, J), 0., "complement tangent keeps prescribed work")
    close(product(V.T, free_change)+product(free_change.T, V), 0.,
          "orthogonal complement tangent")
    close(np.trace(active), 16*anchor*(2*q-1), "universal derivative on the actual histories")
    # Complex eigenvalues are compared via all moments through dimension.
    def traces(A):
        eig = np.linalg.eigvals(A)
        power = np.arange(1, full+1)[:, None]
        return np.sum(eig[None, :]**power, axis=1).real
    return traces(V), traces(old), s, full


def isospectral_test():
    for n in (2, 3):
        S, A, paid, width = fixed_spectrum(n, anchor)
        V, B, _, _ = fixed_spectrum(n, anchor+.026)
        close(S, V, "constant spectrum at the same old preparation", 3.e-8)
        need(abs(A[0]-B[0]) > .01, "standard price does respond")
        print("isospectral extension", n, "pairs", paid, "specified columns", width,
              "paid inputs; full traces gap", np.max(abs(S-V)), flush=True)


def increasing_test():
    """Two paid births at their real widths, with the old G3 return.
    Two independent controls: one-column direction and fixed-q direction.
    """
    from scipy.sparse import csr_matrix
    from scipy.linalg import block_diag
    g = np.array([[a, -p], [p, a]])
    X = np.eye(2)[::-1]
    v, perp = g[:, :1], g[:, 1:]
    pp = product(perp, perp.T)
    k = 8
    I = np.eye(k)
    Xz = np.eye(k)[np.arange(k) ^ (k//2)]
    J1, add = np.kron(I, v), np.kron(np.eye(2*k), v)
    R0 = np.kron(I, np.kron(v.T, v.T))
    R1 = np.kron(I, np.kron(pp, v.T))
    R2 = np.kron(np.eye(2*k), pp)
    m, L = 39, 50
    dims = [k]*m+[2*k]*2+[4*k]*(L-m-2)
    starts = np.r_[0, np.cumsum(dims)]
    size = starts[-1]
    def sl(i):
        return slice(starts[i], starts[i+1])
    def letter(d, gate, axis, control=0):
        ids = np.arange(d)
        if gate in ("C", "X"):
            return np.eye(d)[ids ^ axis if not control else np.where(ids & control, ids ^ axis, ids)]
        o = np.eye(d)
        return a*o+p*np.where((ids & axis)[:, None], 1., -1.)*o[ids ^ axis]
    def old_word(sign):
        def f(i, sig=1):
            return [("G", i, 0)] if sig == 1 else [("X", i, 0), ("G", i, 0), ("X", i, 0)]
        def pulse(i, j, signs):
            block = []
            for s, ctl in zip(signs, (j, 4, j, 4)):
                block.extend(f(i, s)+[("C", i, ctl)])
            return block
        one = [sign, -sign, sign, -sign]
        gates = f(4)+pulse(1, 2, one)+pulse(2, 1, [1, 1, -1, -1])
        gates += pulse(1, 2, [-s for s in one])+f(4, -1)
        need(gates[12] == ("C", 1, 4) and gates[13] == ("G", 2, 0),
             "two disjoint compulsory gates")
        ops = [letter(k, *gate) for gate in gates]
        ops[12:14] = [product(ops[13], ops[12])]
        need(len(ops) == m and np.array_equal(ops[-1], Xz), "last status flip")
        return ops
    def after(uniform):
        ops = [("G", 2), ("X", 1), ("G", 1), ("C", 4, 16), ("C", 2, 4),
               ("C", 4, 1) if uniform else ("X", 4),
               ("C", 1, 16), ("C", 4, 1), ("C", 2, 4)]
        return [letter(4*k, *gate) for gate in ops]
    def assemble(old, hand):
        B = np.zeros((size, size), dtype=old[0].dtype)
        edges = old[:-1]+[J1, np.kron(Xz, X), add]+hand[:-1]
        for i, item in enumerate(edges):
            B[sl(i+1), sl(i)] = item
        for i, block in ((0, R0), (m, R1), (m+2, R2)):
            B[sl(i), sl(-1+L)] = product(block, hand[-1])
        return B
    def charges(H):
        # Both environmental arrows, including the three final destinations.
        start = np.array([bin(i).count("1") % 2 for i in range(2*k)])
        rows = [start]
        total, gross = 0, 0
        for i in range(L):
            dest = (i+1,) if i < L-1 else (0, m, m+2)
            for j in dest:
                A = np.kron(g, H[sl(j), sl(i)])
                b1, b0 = np.nonzero(A)
                power = np.rint(2*np.log(abs(A[b1, b0]))/np.log(p)).astype(int)
                close(abs(A[b1, b0]), a**power, "single oriented arrow")
                out = rows[i][b0] ^ (power % 2)
                delta = np.full(2*dims[j], -1)
                delta[b1] = out
                need(np.all(delta >= 0) and np.all(delta[b1] == out), "integer within rows")
                if j < len(rows):
                    need(np.array_equal(delta, rows[j]), "old and two new detail seams")
                else:
                    rows.append(delta)
                twice = 4+rows[i][b0]+rows[j][b1]+power
                need((twice % 2 == 0).all(), "old and new paid charges")
                total += len(power)
                gross += twice.sum()//2
        return total, gross
    def moments(B, stop):
        powers, values = csr_matrix(np.eye(size)), []
        A = csr_matrix(B)
        for _ in range(stop):
            powers = A @ powers
            values.append(powers.diagonal().sum())
        return np.array(values)
    literal_registered_order(old_word, letter)
    literal_registered_order(old_word, letter, regular=True)
    literal_relay(old_word, letter)
    baseline, columns = None, {}
    for sign in (-1, 1):
        old = old_word(sign)
        N = I
        for op in old:
            N = product(op, N)
        for uniform in (True, False):
            H = assemble(old, after(uniform))
            close(product(H.T, H), np.eye(size), "old stages and the true enlarged return")
            cost = charges(H)
            if baseline is None:
                baseline = cost
            need(cost == baseline, "identical whole edge costs")
            val = moments(H, L+16)
            wanted = L*np.trace(product(np.diag([p**2]*4+[p]*4), N))
            # At L=50 there can also be a field-independent detail cycle.
            columns[sign, uniform] = val, wanted
    for uniform in (True, False):
        x, u = columns[1, uniform]
        y, w = columns[-1, uniform]
        close(x[:L+8]-y[:L+8], 0., "fixed q first trace and first eight additional ticks")
        close(u, w, "the same old test")
    rates = []
    for uniform in (True, False):
        # Only the product of the first m-1 commands varies, as an
        # exact test of the differential on the same stage carrier.
        hand = after(uniform)
        eps = 1.e-19
        unit = I.astype(complex)
        N = second_word(anchor+1j*eps)[2]
        main = [product(Xz, N)]+[unit]*(m-2)+[Xz]
        V = assemble(main, hand)
        dh = moments(V, L+16).imag/eps
        close(dh[:L-1], 0., "details alone have no field derivative")
        close(dh[L-1], L*16*anchor*p**6, "the old cyclic contraction")
        close(dh[L:L+8], 0., "first delay is nine")
        rates.append(dh[L-1])
    print("G3, two literal paid births", L, "stages", size, "work coordinates",
          "arrows, gross", baseline, "same first slopes", rates,
          "first unprotected length at least", L+9, flush=True)


def relay_periods(N, xe, n, uniform):
    """Three exact parts of a clock with two births.
    The oldest status is entered in the n-pair archive after the live
    receipt. The two other parts are in the SAME unitary, with multiplicities.
    """
    d = len(N)//2
    g = np.array([[a, -p], [p, a]])
    flip = np.eye(2)[::-1]
    cnt = 2**n
    ids = np.arange(cnt)
    perm = np.eye(cnt)[:, (2*ids) % cnt+(ids >> (n-1))]
    blocks = []
    for live in (True, False):
        out = []
        for status in (0, 1):
            lane = product(perm, np.kron(product(flip if status else np.eye(2), g,
                                                   flip if live else np.eye(2)), np.eye(cnt//2)))
            out.append(np.kron(N[:, status*d:(status+1)*d], np.kron(lane, lane)))
        blocks.append(np.column_stack(out))
    # The physical r coordinate at entry 2 uses the original basis.
    tail = product(g, flip, g.T) if uniform else np.eye(2)
    turn = product(np.kron(flip, np.eye(d) if uniform else xe), N)
    blocks.append(np.kron(turn, np.kron(np.eye(cnt*cnt), tail)))
    return blocks


def literal_relay(old_word, letter):
    """The original finite-stage G3, no free stage or backward call.
    All matrices up to the terminal split are applied at their actual widths.
    """
    from scipy.sparse import csr_matrix
    from scipy.linalg import block_diag
    g = np.array([[a, -p], [p, a]])
    x = np.eye(2)[::-1]
    v, w = g[:, :1], g[:, 1:]
    # work = status, t, l, archive with two n-bit tapes.
    def run(sign, uniform, n, schedule):
        old = old_word(sign)
        N = np.eye(8)
        for op in old:
            N = product(op, N)
        T = 4**n
        k = 8*T
        Z = k//2
        A = np.eye(k)
        j1, j2 = np.kron(A, v), np.kron(np.eye(2*k), v)
        d1, d2 = np.kron(A, w), np.kron(np.eye(2*k), w)
        r1 = 1 << (2*n-1)
        r2 = 1 << (n-1)

        def perm(dim, mask, ctl=0):
            return letter(dim, "C" if ctl else "X", mask, ctl)

        def pair(dim, action, i, j):
            return product(letter(dim, action, i), letter(dim, action, j))

        tape = [pair(k, "X", r1, r2), j1, pair(2*k, "G", 2*r1, 2*r2),
                perm(2*k, 2*r1, 2*Z), perm(2*k, 2*r2, 2*Z)]
        for first in (2*r1, 2*r2):
            for j in range(n-1):
                left = first >> j
                right = left >> 1
                tape.extend([perm(2*k, right, left), perm(2*k, left, right),
                             perm(2*k, right, left)])
        tape.append(j2)
        i1, i2 = 2, len(tape)
        need(i2 == 6*n, "every previous address retained")
        acts = [np.kron(G, np.eye(T*4)) for G in old]
        D = 4*k
        zbit, e = Z*4, T*4
        if schedule in (1, 2):
            issue = [pair(D, "X", 2, 1), pair(D, "G", 2, 1)]
        else:
            issue = [perm(D, 2), letter(D, "G", 2), perm(D, 1), letter(D, "G", 1)]
        issue += [perm(D, e, zbit), perm(D, 2, e), perm(D, e, 1 if uniform else 0),
                  perm(D, 1, zbit), perm(D, e, 1), perm(D, 2, e)]
        # Status must be read FROM the written s. r+s asks whether they agree.
        read = [perm(D, 2, 1), perm(D, 1, zbit), perm(D, zbit, 1)]
        if schedule == 2:
            read += [pair(D, "X", zbit, 1), pair(D, "G", 2, 1)]
        else:
            read += [perm(D, zbit), perm(D, 1), letter(D, "G", 2), letter(D, "G", 1)]
        if schedule >= 3:
            # The same two simultaneous gates in early and late timetables.
            # Delay only r and s, through operations on disjoint bits.
            lastOld = perm(D, zbit)
            close(acts[-1], lastOld, "compulsory X_z")
            pair_zr = product(lastOld, issue[0])
            pair_rs = product(issue[1], issue[2])
            if schedule == 3:
                start = tape+acts[:-1]+[pair_zr, pair_rs]
            else:
                # X,X ; G,G ; C,C ; swaps, all at actual old width.
                tape0 = [tape[0]]+[w[::2, ::2] for w in tape[2:-1]]
                stage0 = tape0+[np.kron(G, np.eye(T)) for G in old[:-1]]
                i1 = len(stage0)+1
                i2 = i1+2
                start = stage0+[j1, pair_zr[::2, ::2], j2, pair_rs]
            ops = start+issue[3:]+read
            need(len(ops) == 54+6*n, "no retiming cost omitted")
        else:
            ops = tape+acts+issue+read
        L = len(ops)
        lengths = [L, L-i1, L-i2]
        need(lengths[-1] == (15 if schedule == 4 else 54 if schedule == 3
                            else 56-2*schedule), "lengths of the three cycles")
        # The last operation is real. No extra identity or external reset.
        p1, p2 = product(d1, d1.T), product(d2, d2.T)
        last = [product(j1.T, j2.T, ops[-1]), product(p1, j2.T, ops[-1]),
                product(p2, ops[-1])]
        # v^T G = (1,0), (I-vv^T)G = v_perp (0,1), exactly.
        d0, u1 = np.eye(2)[:1], np.eye(2)[1:]
        gg = g if schedule == 2 else np.eye(2)
        fixed = [np.kron(A, np.kron(d0 if schedule == 2 else v.T, d0)),
                 np.kron(A, np.kron(product(w, u1) if schedule == 2 else product(w, w.T), d0)),
                 np.kron(A, np.kron(gg, product(w, u1)))]
        for block, exact in zip(last, fixed):
            close(block, exact, "terminal cancellations are algebraic")
        last = fixed
        seam = np.vstack(last)
        close(product(seam.T, seam), np.eye(D), "complete isometric terminal")
        num = sum(op.shape[1] for op in ops)
        need(num == sum(t*m for t, m in zip(lengths, (k, k, 2*k))),
             "no unused direction omitted in the full trace")
        # Include the environmental gate. Check every incidence and both ports.
        colors = [np.array([bin(i).count("1") % 2 for i in range(2*k)])]
        hist = np.zeros(16, dtype=np.int64)
        for i, op in enumerate(ops):
            edges = [(i+1, op)] if i < L-1 else zip((0, i1, i2), last)
            for j, block in edges:
                rows, cols = np.nonzero(block)
                env = np.arange(4)
                amp = (block[rows, cols, None] * g.reshape(4)).reshape(-1)
                row = (rows[:, None]+block.shape[0]*(env//2)).reshape(-1)
                col = (cols[:, None]+block.shape[1]*(env % 2)).reshape(-1)
                ex = np.rint(2*np.log(np.abs(amp))/np.log(p)).astype(int)
                close(np.abs(amp), a**ex, "powers only")
                cc = colors[i][col] ^ (ex % 2)
                use = np.full(2*len(block), -1)
                use[row] = cc
                need(np.all(use[row] == cc), f"unique parity at {i} to {j}")
                if j < len(colors):
                    need(np.all(colors[j][row] == cc), "closed parity on all three returns")
                else:
                    need(np.all(use >= 0), "uncovered entry")
                    colors.append(use)
                twice = 4+colors[i][col]+colors[j][row]+ex
                need((twice % 2 == 0).all(), "integer Cost-Info")
                hist += np.bincount(twice//2, minlength=len(hist))
        # Transport all three bases through all stages and compare the
        # actual terminal product, not just spectra on selected columns.
        state = A
        all_live = []
        for i, gate in enumerate(ops[:-1]):
            state = csr_matrix(gate) @ state
            if i+1 == i1:
                state = np.column_stack((state, d1))
            if i+1 == i2:
                state = np.column_stack((state, d2))
            all_live.append(state[:, :k].copy())
        reading = L-len(read)-1
        show = all_live[reading]
        live = np.arange(D)
        bad = (live % 4 != np.where(live & zbit, 0, 3))
        close(show[bad], 0., "both real registered copies before the check")
        # Every root name, including arbitrary old tape inputs.
        got = np.vstack((last[0], product(d1.T, last[1]), product(d2.T, last[2])))
        turns = product(got, state)
        # The real terminal stroke BEFORE redirecting any failures.
        pending = product(ops[-1], state)
        passive = product(j2, j1)
        root = product(passive.T, pending)
        close(root, turns[:k], "old overlap before routing the two complements")
        close(pending[:, :k], product(passive, turns[:k, :k]),
              "true old return as an isometry into the last actual width")
        close(root[:, k:], 0., "no part of a new complement overlaps the passive start")
        Xe = np.kron(np.eye(2), x)
        want = relay_periods(N, Xe, n, uniform)
        if schedule == 4:
            want[1] = perm(k, Z)
            u = np.kron(x, np.eye(k//2)) if uniform else np.kron(np.kron(x, Xe), np.eye(T))
            want[2] = np.kron(u, product(g, x, g.T, x) if uniform else x)
        close(turns, block_diag(*want), "whole exact splitting after two real births")
        if n == 1 and schedule == 0 and sign == 1:
            test_reachable_cut(want, lengths, uniform)
        first = np.array(list(map(np.trace, want)))
        close(first[2], 0. if uniform or schedule == 4 else 2*T*np.trace(product(np.kron(x, Xe), N)),
              "shortest orbit on the new bilinear test")
        summary = np.array([num, hist.sum(), hist @ np.arange(len(hist))])
        if schedule >= 3:
            # Weighted path polynomials at two less symmetric arguments.
            # The last row is the actual, directly paid root receipt.
            paths = []
            for t, oriented in ((.741, True), (.577, False)):
                rng = A
                for step in ops[:-1]+last[:1]:
                    piece = csr_matrix(step)
                    indices = np.rint(2*np.log(abs(piece.data))/np.log(p)).astype(int)
                    piece.data = t**indices * (np.sign(piece.data) if oriented else 1.)
                    rng = piece @ rng
                paths.append(rng)
            return summary, hist, all_live[reading:], want, lengths, paths
        return summary, hist, all_live, first

    for n, s in ((1, 0), (1, 1), (1, 2), (2, 0)):
        table, stats, base = {}, [], []
        for sig in (1, -1):
            u, vhist, live, plain = run(sig, True, n, s)
            zed, h, changed, mixed = run(sig, False, n, s)
            need(np.array_equal(u, zed), "same full charges before spectral reduction")
            close(h, vhist, "same histogram on the two completions")
            for p0, p1 in zip(live, changed):
                close(p0, p1, "all intermediate live states, no extra history hypotheses")
            close(plain[:2], mixed[:2], "same active return and first detail")
            base.append(plain)
            table[sig] = mixed
            stats.append(u)
            del live, changed
        close(stats[0], stats[1], "both orders same total payment")
        close(base[0], base[1], "uniform old clock")
        gap = table[1]-table[-1]
        close(gap[:2], 0., "only the second detail moves")
        close(gap[2], 16*a*p*(4**n)*(1-p**6)*math.sin(8*ALPHA),
              "literal mixed gap, fixed same q")
        print("real receipt", n, "pairs, lengths", [56-2*s+6*n, 54-2*s+6*n, 56-2*s],
              "work coordinates, arrows, gross", stats[0].tolist(),
              "delta traces", gap.tolist(), flush=True)

    for n in (1, 2):
        late_ref = {}
        for sig in (1, -1):
            for plain in (True, False):
                early = run(sig, plain, n, 3)
                late = run(sig, plain, n, 4)
                close(early[3][0], late[3][0], "the actual return is unchanged")
                for epath, lpath in zip(early[5], late[5]):
                    close(epath, lpath, "same Cost-Info exponent, direct root histories")
                for e, l in zip(early[2], late[2]):
                    close(e, l, "issued pair and receipt identical")
                if plain in late_ref:
                    for u, later in zip(late_ref[plain][1:], late[3][1:]):
                        close(u, later, "neither late part depends on the order")
                late_ref[plain] = late[3]
                k = 8*4**n
                for m in (early, late):
                    need(m[0][0] == k*np.dot(m[4], [1, 1, 2]), "actual volume")
                need(early[0][0]-late[0][0] == (6*n+37-2+2*39)*k,
                     "saving with both births as late as possible")
                chi = BETA/22
                bound = 32*33*chi*math.exp(chi)*k
                need(2*359*(early[0][0]-late[0][0]) > 2*bound,
                     "strict dominance for the full heat without subtracting logs")
                if plain and sig == 1:
                    print("same slots, early vs late", n, "lengths", early[4], late[4],
                          "volume, arrows, gross", early[0].tolist(), late[0].tolist(),
                          "heat advantage at least", 2*359*(early[0][0]-late[0][0])-2*bound,
                          flush=True)


def relay_gains(offsets, coef, uniform=False, n=1, duration=56, report=False):
    """The price of one unitary, without individual logarithms per cycle.
    All three summands are required. Matrix calibration uses the same
    tag/address computation as D8. The literal G,X,CX check is separate.
    """
    L2 = duration
    L0 = duration+6*n
    L1 = L0-2
    lengths = np.array([L0, L1, L2])
    need(2*L2 >= len(coef) > L0, "analytic tail starts after all first laps")

    def value(point):
        N, Xe, g1 = short_record(*point, detail=True)
        ops = relay_periods(N, Xe, n, uniform)
        zeta = sum(thermal_sum(t, coef, int(ell)) for t, ell in zip(ops, lengths))
        tr = np.array([np.trace(t) for t in ops])
        d = np.dot([len(m) for m in ops], lengths)
        return zeta, tr, g1, d

    eps = 1.e-19
    base, _, slopes, d = value(offsets)
    need(359*2*d < base < 425*2*d, "all real modes in one price")
    diff, tr = [], []
    for direction in np.eye(2):
        Z, s, _, _ = value(offsets+1j*eps*direction)
        diff.append(np.log(Z).imag/(BETA*eps))
        tr.append(s.imag/eps)
    diff = np.array(diff)
    c = 2*(anchor+offsets.sum())-1
    predicted = np.array([[64*p**2*c]*2, [64*p**3*c]*2,
                          np.zeros(2) if uniform else
                          (4*a*p*4**n)*(32*p**2*c-slopes)/(2*a*p**3)])
    close(np.array(tr).T, predicted, "three full derivatives from the actual receipt")
    terms = 8*coef[lengths]*lengths*np.cos(lengths*ALPHA)/(BETA*base)
    close(diff/np.max(abs(diff)), terms @ predicted / np.max(abs(diff)),
          "the actual complete heat including all three first laps")
    need(np.all(diff != 0.) and (np.sign(diff[0]) == np.sign(diff[1])) == uniform,
         "ordinary physical field or a reversed source")
    if report:
        print("computed old receipt, lengths", lengths.tolist(), "uniform", uniform,
              "modes", 425*2*d, "Z", base,
              "scale", diff.mean(), "weights", (diff/diff.mean()).tolist(), flush=True)
    return diff/diff.mean(), diff.mean()


def relay_test():
    coef = thermal_coefficients(size=96)[0]
    contrast = (13+6*math.sqrt(5))/11
    want = [1-contrast, 1+contrast]
    for n in (1, 2):
        for uniform in (True, False):
            w, gain = relay_gains(np.zeros(2), coef, uniform, n=n, report=True)
            close(w, [1., 1.] if uniform else want, "opposite signs with the same archive", 1.e-9)
    for d in (52, 54, 56):
        for uniform in (True, False):
            for v in ((.0012, -.0002), (-.00017, .00038)):
                relay_gains(np.array(v), coef, uniform, duration=d)
    # Check the actual normalized geometric contrast, including real units.
    close(1/3-1.5*np.dot(want, (np.array([1., 7.])/15)**2), -8*contrast/25,
          "unweighted solution fails the active equations of the early clock")


def paper_variations():
    """The actual correction I11, first-lap coefficient and all-harmonic identity.
    No internal direction is erased from the response of a fixed machine.
    """
    from scipy.linalg import block_diag
    eps = 1.e-19
    coef = thermal_coefficients(size=96)[0]
    for bits in (1, 2):
        L = 40+6*(bits-1)
        point = np.array([.0, .0])
        turn, first, N, V, B, blank, shift, J, u = paper_record(*point, bits, False, True)
        old = np.eye(8)[0]
        c = u[0]
        w = (u-c*old)/np.sqrt(1-c*c)
        duq = -2*old+2*c*w/np.sqrt(1-c*c)
        g = np.array([[a, -p], [p, a]])
        spin = np.kron(g, np.eye(8))
        Dq = product(np.eye(8)-2*np.outer(old, old),
                     -2*(np.outer(u, duq)+np.outer(duq, u)))
        Nq = product(spin.T, block_diag(np.zeros((8, 8)), Dq), spin)
        Vq = -product(V, np.kron(product(Nq, N.T), np.eye(4)-blank))
        motion = np.kron(np.eye(16), blank)
        def nstep(A, move):
            return shift(product(A, np.kron(move, B)))
        def on_trace(H, X, power):
            P = H.astype(complex)+1j*eps*X
            Y = P.copy()
            for _ in range(1, power):
                Y = product(Y, P)
            return np.trace(Y).imag/eps
        Q = nstep(V, Nq)+nstep(Vq, N)
        close(Q, shift(product(V, np.kron(Nq, blank@B))), "exact blank-only derivative")
        close(np.trace(Q), 16*anchor*(2*anchor-1), "universal gain in I14")
        Zi = thermal_sum(turn, coef, L)
        def logarithm(X):
            return np.log(thermal_sum(turn+1j*eps*X, coef, L)).imag/(BETA*eps)
        scale = 8*coef[L]*L*math.cos(L*ALPHA)/(BETA*Zi)
        close(logarithm(Q)/scale, 16*anchor*(2*anchor-1), "full gain after internal equation")
        for delta in (np.array([1., -1.]), np.array([1., 0.]), np.array([0., 1.])):
            moved = paper_record(*(point+1j*eps*delta), bits, False, True)
            dturn, dn, du = [moved[k].imag/eps for k in (0, 2, 8)]
            dq = sum(delta)
            dw = (du-duq*dq)/np.sqrt(1-c*c)
            K = np.outer(dw, w)-np.outer(w, dw)
            close(K@old, 0., "fixing the old name")
            Ko = np.kron(np.eye(2), K)
            close(dn, Nq*dq+product(Ko, N)-product(N, Ko), "whole working motion")
            D = np.kron(Ko, np.eye(4))
            Vk = product(D, V)-product(V, D)
            for free in (Vk, Vq):
                close(product(free, motion), 0., "unchanged complete physical input")
                close(product(V.T, free)+product(free.T, V), 0., "orthogonal tangent")
            correction = nstep(Vk+Vq*dq, N)
            H = dturn+correction
            for j in range(1, 5):
                close(on_trace(turn, H, j), dq*on_trace(turn, Q, j),
                      "I13 in each winding", 5.e-10)
            close(logarithm(H)/scale, dq*logarithm(Q)/scale,
                  "full normalised covector on the same clock")
            if dq == 0:
                need(abs(logarithm(correction)/scale) > .1, "fixed unequal writer is not critical")
        print("I11-I15, paid pairs", bits, "first trace at fixed writer", first.tolist(),
              "compensated slope", float(np.trace(Q)), flush=True)

    # Status-preserving completions. Construct the compressed occupied
    # matrix, do not presume an eigenspace dimension in the computation.
    from itertools import product as tuples
    center = 1-2*anchor
    r = np.sqrt(1-4*p**3*(1-center**2))
    for b, alpha in enumerate((p, p*p)):
        offset = 8*(1-b)
        T = N[offset:offset+8, offset:offset+8]
        block = np.delete(B[1:], 3*b, axis=1)
        vals = np.linalg.svd(np.kron(T, block), compute_uv=False)
        want = sorted([1.]*12+[alpha]*6+[r]*4+[r*alpha]*2, reverse=True)
        close(vals, want, "I16 singular values of the occupied part")
    gap = min(abs(4*anchor+2*p**3/r*(k+p*i+p*p*j))
              for k, i, j in tuples(range(-8, 9, 2), range(-2, 3, 2), range(-2, 3, 2)))
    need(gap > .29, "signed trace cannot remove the gain")
    print("I17, all allowed signs at the flat point, lower bound", gap, flush=True)


def paper_edges():
    """Build I18 on all 24 nonblank names of a five-bit example.
    Check both signs on every edge, with all old prepared prefixes.
    """
    from itertools import product as bits_product
    ids = np.arange(32)
    edge_count = 0
    for axis in (1, 2, 4, 8, 16):
        for left in range(32):
            if left & axis or not left & 3:
                continue
            rest = [i for i in (1, 2) if (i & left) and i != axis]
            fixed = rest[0]
            spare = next(i for i in (4, 8) if i != axis)
            others = [i for i in (1, 2, 4, 8, 16) if i not in (fixed, axis)]
            masks = [sum(w*b for w, b in zip(others, bits)) for bits in
                     bits_product((0, 1), repeat=len(others))]
            def pulse(sign):
                U = np.eye(32)
                prefix = []
                color = np.array([bin(x).count("1") % 2 for x in ids])
                start = color.copy()
                for mask in masks:
                    Y, Z = (axis, fixed), (spare, fixed)
                    if (sign < 0) != bool(bin(mask & left).count("1") % 2):
                        Y, Z = Z, Y
                    frame = [(axis, i) for i in others if i & mask]
                    for i, cbit in frame+[Z, (axis, -1), Z, Y, (axis, 0),
                                         (axis, -1), (axis, 0), Y]+frame[::-1]:
                        if cbit == -1:
                            need((color[ids ^ i]+color == 1).all(), "golden target")
                            U = a*U+p*np.where((ids & i)[:, None], 1., -1.)*U[ids ^ i]
                            color = 1-color
                        else:
                            f = ids ^ i if cbit == 0 else np.where(ids & cbit, ids ^ i, ids)
                            U, color = U[f], color[f]
                        prefix.append(U[:, ::4])
                need(np.array_equal(start, color), "closed integral edge word")
                return U, np.stack(prefix)
            U, old = pulse(1)
            V, same = pulse(-1)
            close(old, same, "all prepared prefixes identical", 1.e-14)
            close(V, U.T, "both signs available")
            want = np.eye(32)
            slots = np.ix_([left, left ^ axis], [left, left ^ axis])
            angle = 2*len(masks)*ALPHA
            want[slots] = [[math.cos(angle), -math.sin(angle)],
                           [math.sin(angle), math.cos(angle)]]
            close(U, want, "only the requested edge rotates")
            edge_count += 1
    need(edge_count == 52, "all edges of 24 occupied names")
    print("I18 masks, support verified numerically on", edge_count, "edges", flush=True)


def tower_test():
    """Do not identify a growing history with a unitary endomorphism.
    Directly test the open incidence, the cut equation and loss of a
    whole-level approximation for the actual retained history.
    """
    from scipy.linalg import block_diag
    g = np.array([[a, -p], [p, a]])
    f = np.kron(g[:, :1], g[:, :1])
    # True appending, oldest address first, and a passive cylinder
    # embedding putting a fresh pair in front of the old stack.
    N = second_word(anchor)[2]
    k = len(N)
    M = product(np.diag([p*p]*(k//2)+[p]*(k//2)), N)
    def append(bits):
        four = 4**bits
        block = np.kron(N, np.eye(four))
        eye = np.eye(4)
        body = np.vstack([np.kron(part, eye[:, b:b+1]) for part, b in
                          zip(np.vsplit(block, 2), [3, 0])])
        front = np.kron(np.eye(k), np.kron(f, np.eye(four)))
        return body, front

    last = None
    for bits in range(3):
        V, J = append(bits)
        I = np.eye(len(V.T))
        close(product(V.T, V), I, "actual forward transport, no completion")
        close(product(J.T, J), I, "passive inclusion")
        C = product(J.T, V)
        if last is None:
            close(C, M, "vacuum contraction")
        else:
            old, emb = last
            close(product(V, emb), product(J, old), "one natural growing process")
            P = product(emb, emb.T)
            close(product(C.T, C), P, "only the oldest fresh pair remains in the level")
            # A genuine same-width return on exactly the prepared columns.
            # Construct one extension by the original record rule.
            m0 = 4**(bits-1)
            frame = np.kron(g.T, g.T)
            slot = block_diag(np.kron(np.eye(k//2), frame[::-1]),
                              np.kron(np.eye(k//2), frame))
            H = np.kron(product(slot, np.kron(N, np.eye(4))), np.eye(m0))
            U = H.reshape(k, 4, m0, -1).transpose(0, 2, 1, 3).reshape(len(I), -1)
            close(product(U, P), C, "correct old columns")
            gap = V-product(J, U)
            close(product(gap.T, gap), 2*(I-P), "optimal obstruction on the whole paid level")
            close(np.sum(gap**2)/len(I), 1.5, "normalized square error")
            close(product(V.T, J), C.T, "adjoint maps into the old layer")
        last = V, J
        A, B = I, np.eye(k)
        for c in range(1, 8):
            A, B = product(A, C), product(B, M)
            close(np.trace(A), np.trace(B), "old compression moments at all tested heights")

    # Real retained relay before closing the additional arrows.  In
    # propagated frames its new directions are open path shifts.
    coef, B, C = thermal_coefficients(96)
    def heat(angle):
        return np.exp(-BETA*np.linalg.eigvalsh(np.eye(33)-B-2*math.cos(angle)*np.diag(C))).sum()
    def piece(length):
        # One representative of each occupied path, with both ports.
        T = np.zeros((length+1, length))
        T[1:, :] = np.eye(length)
        J = np.eye(length+1)[:, :-1]
        forward, incoming = np.kron(g, T), np.kron(np.eye(2), J)
        lap = product((incoming-forward).T, incoming-forward)
        angles = math.pi*np.arange(1, length+1)/(length+1)
        close(np.linalg.eigvalsh(lap), np.repeat(2-2*np.cos(angles), 2),
              "full open incidence, both environmental ports")
        a0 = sum(heat(u) for u in angles)
        # Harmonic term 359 per domain plus 33 per additional range
        # coordinate. An open path has one more output than input.
        return 2*359*length+2*33+4*a0
    def rotation(t):
        return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    def env(t):
        return rotation(t)[:, :1]
    P = product(env(0), env(0).T)
    Q = np.eye(2)-P
    # At the first new coordinate there is an outgoing action but no
    # previous temporal input. There is no incoming derivative to cancel it.
    eps = 1.e-18
    leakage = product(env(1j*eps).T, g.T, Q, g, env(1j*eps))[0, 0]
    zdet = 2.**-20
    entry = -np.log(1-zdet*leakage).imag/eps
    close(leakage.real, p**2, "golden split on a fresh coordinate")
    close(entry/(zdet/(1-zdet*p*p)), 2*a*p, "nonzero free entry equation")
    for swap in (False, True):
        # At either true stationary angular branch the contrast is
        # extreme on a new open path. Check both endpoints and internal
        # seams of a whole path.
        j = 17
        move = ALPHA+(math.pi/2 if swap else 0)
        for changed in range(j+1):
            f0 = 0.
            for w in range(j):
                L = env(w*move+1j*eps*(w == changed))
                R = env((w+1)*move+1j*eps*(w+1 == changed))
                t = product(L.T, g.T, np.eye(2)-product(R, R.T), g, L)[0, 0]
                close(t.real, float(swap), "stationary detail exponent")
                f0 -= np.log(1-zdet*t)
            close(f0.imag/(zdet*eps), 0., "all open cut equations on the new path")
    N, Xe, _ = short_record(0., 0., detail=True)
    old = relay_periods(N, Xe, 1, True)[0]
    k = len(old)
    L = 62
    extra = k*(piece(60)+2*piece(56))
    total = 2*k*(62+60+2*56)
    modes = 425*total+33*2*3*k
    Z = thermal_sum(old, coef, L)+extra
    need(359*total < Z < modes, "open heat with additional harmonic modes")
    scale = 8*coef[L]*L*math.cos(L*ALPHA)/(BETA*Z)
    for u in np.eye(2):
        nn, xe, _ = short_record(*(1j*eps*u), detail=True)
        for version in (True, False):
            turn = relay_periods(nn, xe, 1, version)[0]
            rate = np.log(thermal_sum(turn, coef, L)+extra).imag/(BETA*eps)
            close(rate/scale, 64*p**8, "both actual open slopes agree")
    print("open comparator only", "modes", modes, "Z", Z,
          "slope", 64*p**8*scale, "free cut defect", entry,
          "unavoidable normalized square error for retained levels", 1.5, flush=True)


def test_reachable_cut(blocks, lengths, plain):
    """Both clocks in the transported bases already checked on every
    coordinate in literal_relay. No invisible coordinate is discarded.
    """
    from scipy.sparse import block_diag, identity, diags, kron, csr_matrix, vstack, hstack
    g = np.array([[a, -p], [p, a]])
    lines, old, age = [], [], []
    for i, (C, ell) in enumerate(zip(blocks, lengths)):
        need(ell % 2 == 0, "birth phases on both sides of each seam")
        n = len(C)
        lines.append(vstack([hstack([csr_matrix((n, (ell-1)*n)), csr_matrix(C)]),
                             hstack([identity(n*(ell-1)), csr_matrix((n*(ell-1), n))])]))
        old.extend([int(i == 0)]*(n*ell))
        age.extend(np.repeat(np.arange(ell) % 2, n))
    U = kron(csr_matrix(g), block_diag(lines), format="csr")
    old, age = np.array(old), np.array(age)
    K = len(old)
    I = identity(2*K, format="csr")
    def projector(v):
        return diags(v.astype(float), format="csr")
    E = projector(np.r_[old, 0*old])
    inside = projector(np.r_[old, old])
    rest = I-inside
    odd = projector(np.r_[age, age])
    X = rest @ odd
    liveQ = inside-E
    allGold = projector(np.r_[old*0+1, 0*old])
    def zero(A, name):
        if A.nnz:
            need(abs(A.data).max() < 2.e-12, name)
    zero(U.T @ U - I, "all periods in the one actual unitary")
    zero(U @ inside-inside @ U, "reducing reachable space")
    zero(U.T @ odd @ U - (I-odd), "one clock with two alternating classes")
    invisible = int(X.diagonal().sum())
    need(invisible == (K-len(blocks[0])*lengths[0]), "unchanged total rank")
    z0 = 2.**-20
    for full in (False, True):
        P = allGold if full else E+X
        Q = I-P
        hidden = P-E
        B = U.T @ Q @ U
        F = P @ B @ P
        C = hidden @ B @ hidden
        zero(F-p**2*E-(p**2 if full else 1.)*hidden, "complete feedback, including X")
        zero(C-C @ C-(p**3 if full else 0.)*hidden, "exact defect matrix")
        A = Q @ U @ Q
        zero(A.T @ A-p*(Q if full else liveQ), "strict contraction")
        # Check the actual replica statistic, including the whole input.
        R = I-B
        allmass = ((Q @ R @ P).data**2).sum()
        sent = ((Q @ R @ E).data**2).sum()
        moment = p**3*E.diagonal().sum()
        eps = allmass+moment-2*sent
        close(eps, (p**3*invisible if full else 0.), "measured u+w-2v", 2.e-10)
        close((C-C @ C).diagonal().sum(), eps, "measured versus full trace", 2.e-10)
        # First variation of the complete log determinant under any
        # rank-preserving cut rotation. Divide out z0 before checking.
        weight = E/(1-z0*p**2)+hidden/(1-z0*(p**2 if full else 1.))
        grad = B @ weight+weight @ B-U @ weight @ U.T
        zero(Q @ grad @ P, "all rotations of the physical cut")
        # The operator identity on every old address implies the zero
        # for all normalized old vectors, not just an averaged statistic.
        move = I
        for j in range(1, 4):
            move = U @ move
            marked = move.T @ (2*P-I) @ move
            zero(P @ marked @ E-math.cos(2*j*ALPHA)*E, "tag on all old addresses")
        raw = F.diagonal().sum()
        live = (E @ F).diagonal().sum()
        close(live/E.diagonal().sum(), p*p, "calibrated live test, first two events")
        theory = p**2 if full else p**2+p*invisible/K
        close(raw/K, theory, "same full mixture as the earlier replica experiment")
        need(abs(raw-live-p**2*invisible)+2*abs(eps) >= 1/(((3+math.sqrt(5))/2)*invisible),
             "the two premises cannot both hold with hidden cycles")
        print("reachable cut", "a" if plain else "b", "gold on full P", full,
              "active", K, "hidden", invisible, "replica defect", eps,
              "conditional refusal", raw/K, "stationary cut, tag mass 0, strict contraction", flush=True)


def reading_test():
    # Even the full trace Gram separates a return observed for one
    # power from one known on its cyclic span. Compare every old moment
    # on the smallest two alternatives with the same dimensions.
    from scipy.linalg import block_diag
    N, X, _ = short_record(0., 0., detail=True)
    left = relay_periods(N, X, 1, True)
    right = relay_periods(N, X, 1, False)
    A = block_diag(*left)
    B = block_diag(*right)
    J = np.eye(len(A))[:, :len(left[0])]
    x, y = J, J
    for _ in range(7):
        x, y = product(A, x), product(B, y)
        close(x, y, "complete powers on the old entrance agree")
    need(abs(np.trace(A)-np.trace(B)) > 8., "whole first trace witnesses the missing cyclicity")


def paid_test():
    """Independent tests on the real-return carrier: disturbance, full
    covectors, and the effect of varying only the two new complements.
    """
    g = np.array([[a, -p], [p, a]])
    # First question after a read of the formerly unused s, summed over
    # both branches and including all failed deliveries (Вз10).
    for plain in (True, False):
        for z in (0, 1):
            b = 1-z
            mass = np.zeros(3)
            # Each projection takes v to v[j] * |j>; G^T is the old frame.
            for j in (0, 1):
                for s in (0, 1):
                    prob = (g[j, 0]*g[j, s])**2
                    r1 = b ^ (0 if plain else s)
                    s1 = b ^ s
                    mass += prob*np.array([r1 != s1, r1 == s1 != b, r1 == s1 == b])
            close(mass, [2*p**3 if plain else 0., 0. if plain else 2*p**3, 1-2*p**3],
                  "both answers with the new s read before use")
    point = np.zeros(2)
    coef = thermal_coefficients(size=96)[0]
    lengths = [62, 60, 56]
    eps = 1.e-18

    def heat(ops):
        return sum(thermal_sum(t, coef, h) for t, h in zip(ops, lengths))

    N, Xe, _ = short_record(*point, detail=True)
    for plain in (True, False):
        centers = relay_periods(N, Xe, 1, plain)
        Z = heat(centers)
        lit = np.array([8*h*math.cos(ALPHA*h)*coef[h]/(BETA*Z) for h in lengths])
        baseline = lit[0]*(64*p**8)
        for tangent in ((1., -1.), (1., 0.), (0., 1.)):
            q = point+1j*eps*np.array(tangent)
            moved, _, _ = short_record(*q, detail=True)
            change = relay_periods(moved, Xe, 1, plain)
            turns = []
            for j, (E, C) in enumerate(zip(change, centers)):
                # The same old program with a rotation at a single common
                # seam, exactly zero on the live image.
                K = product(C.T, E.imag/eps)
                close(K.T, -K, "skew correction at the unchanged clock")
                if j == 2:
                    # Multiplying the 256-square Kronecker factors as
                    # dense arrays can swamp the first cycle by roundoff.
                    # Keep the exact idle tape and the two opposite
                    # diagonal entries of G X G^T as a tensor factor.
                    single = product(N.T, moved.imag/eps)
                    close(K, np.kron(single, np.eye(8)), "second entrance lift")
                    lift = relay_periods(product(N, single), Xe, 1, plain)[2]
                    close(lift, product(C, K), "factored generator equals the dense insertion")
                else:
                    lift = product(C, K)
                turns.append(C+1j*eps*lift if j else C)
            scale = np.abs(lit[1 if plain else 2])
            total = np.log(heat(change)).imag/(BETA*eps)
            held = np.log(heat(turns)).imag/(BETA*eps)
            close((total-held)/scale, baseline*sum(tangent)/scale,
                  "all visible plus unobserved equations", 1.e-10)
            if (not plain and sum(tangent) == 0) or (plain and sum(tangent) == 1):
                need(abs(held/scale) > .1, "unmet independent equation in the frozen apparatus")
            # Do not subtract a tiny live slope from the much bigger
            # one in floating point. Evaluate its insertion separately.
            direct = np.log(heat([change[0]]+centers[1:])).imag/(BETA*eps)
            close(direct/baseline, sum(tangent), "real denominator in live sector")
            # Choose the inverse monodromies at the last common stage.
            flat = [centers[0]]+[product(C.T, C) for C in centers[1:]]
            for C in flat[1:]:
                close(C, np.eye(len(C)), "stationary completion")
            s = 8*lengths[0]*math.cos(lengths[0]*ALPHA)*coef[lengths[0]]/(BETA*heat(flat))
            direct = np.log(heat([change[0]]+flat[1:])).imag/(BETA*eps)
            close(direct/s, (64*p**8)*sum(tangent), "stationary source on the whole clock")
        # Full price, on the same timeline for either scheduled answer.
        rate = np.trace(centers[-1])
        if plain:
            close(rate, 0., "uniform shortest trace")
        else:
            zero_trace = -16*a*p*(p**5+p**7+p**10)
            close(rate, 4*a*p*4*zero_trace, "center of the strict price comparison")
            need(rate < -1 and math.cos(56*ALPHA) > .9,
                 "strictly lower spectral price in schedule 56")
            # One or two last pairs of swaps after the second birth.
            for u in (0, 1, 2):
                tape = 2**(u+1)
                ids = np.arange(tape)
                R = np.eye(tape)[:, (2*ids) % tape+(ids >> u)]
                count = 4**(3-u-1)*np.trace(np.kron(R, R))
                close(count, 4**(3-u), "two archived tapes still in the shortest path")
            arc = 2*math.pi-6*ALPHA
            need(2*math.pi/3 < arc < math.acos(-.75) and math.cos(arc/2) > .25,
                 "both strict signs for every initial phase")
        print("real return, independent equations, frozen", plain,
              "stationary live slope", (64*p**8)*s, "last trace", rate, flush=True)


def signed_register(order, N, frame, regular=False):
    """True receipt.  The two real spin summands of L_i have eigenvalues
    i,-i on the negative sector and 1,-1 on the positive one.  We
    diagonalize only this known factor, never the working controls.
    """
    from scipy.linalg import block_diag
    d = len(N)//2
    g = np.array([[a, -p], [p, a]])
    flip = np.eye(4)[::-1]
    pair = np.kron(g.T, g.T)
    bare = product(block_diag(np.kron(np.eye(d), flip), np.eye(4*d)), np.kron(N, pair))
    # frame[i] means e = 1-i. order == 1 phases e=0, order == 3 phases e=1.
    j = 1 if order == 1 else 0
    mask = np.kron(np.kron(np.eye(2), frame[j]), np.diag([0., 1., 1., 0.]))
    phased = bare-2*product(mask, bare)
    names = np.arange(8*d)
    flag = (names % 2) ^ (1-(names//(4*d)))
    dest = names ^ (flag*(4*d+3))
    need(len(set(dest)) == len(dest), "bijection on the real receipt")
    def parts(matrix):
        rows = np.empty_like(matrix)
        rows[dest] = matrix
        return rows*(1-flag[:, None]), rows*flag[:, None]
    if regular:
        return [parts(phased), parts(bare)]
    return [parts(phased)]


def rotor_heat(A, B, positive, coef, L):
    # A tensor 1 + B tensor L_i on exactly four spin coordinates.
    # Trace(L_i)=0 on both central sectors. Keeping this pair of real
    # coefficient matrices also protects complex-step derivatives.
    Z = 4*(359+2*coef[0])*L*2*len(A)
    first = 4*np.trace(A)
    X, Y = A, B
    sign = 1 if positive else -1
    for j in range(L, len(coef), L):
        if j > L:
            X, Y = product(X, A)+sign*product(Y, B), product(X, B)+product(Y, A)
        Z += 4*8*coef[j]*L*math.cos(j*ALPHA)*np.trace(X)
    return Z, first


def literal_registered_order(old_word, letter, regular=False):
    """One physical L_i port on s.  All six three-CX exchanges are paid.
    There is no time for a comparison left out from this word.
    """
    from scipy.sparse import csr_matrix
    g = np.array([[a, -p], [p, a]])
    # left(0,1,0,0) from OrderMemoryReadout.lean
    Li = np.array([[0, -1, 0, 0], [1, 0, 0, 0],
                   [0, 0, 0, -1], [0, 0, 1, 0]])
    need(np.array_equal(product(Li, Li), -np.eye(4)), "the sign is a physical quaternion square")
    spin = 8 if regular else 4
    center = -np.eye(spin)
    if regular:
        # g=(-1)^a i^t j^u coded by (a,u,t).  Multiplying by i toggles t
        # and toggles the central bit on carry.  No central class discarded.
        group = np.arange(8)
        Li = np.eye(8)[:, (group ^ 1) ^ (4*(group & 1))]
        center = np.eye(8)[:, group ^ 4]
        close(product(Li, Li), center, "literal left regular square")
    unit = np.eye(spin)
    J = 32*spin  # z,t,l,r,s,spin
    r, s, e, zed = 2*spin, spin, 4*spin, 16*spin
    ids = np.arange(J)
    R, L = letter(J, "C", s, r), letter(J, "C", e, s)
    K = letter(J, "C", s, e)
    zero = np.zeros_like(unit)
    local = np.kron(np.eye(16), np.block([[unit, zero], [zero, Li]]))
    swap = [L, K, L]
    def old_port(count):
        return swap+[local]*count+swap
    B = []
    for bit in (r, s):
        B.extend([letter(J, "X", bit), letter(J, "G", bit), letter(J, "X", bit)])
    write = [letter(J, "X", zed), letter(J, "C", r, zed),
             letter(J, "C", s, zed)]
    receipt = [letter(J, "C", r, s), letter(J, "C", s, zed), local,
               letter(J, "C", r, zed), letter(J, "C", zed, s),
               letter(J, "C", s, zed), letter(J, "X", zed)]
    v = g[:, :1]
    fresh = np.kron(np.kron(np.eye(8), np.kron(v, v)), unit)
    odd = ((ids//r) ^ (ids//s)) % 2
    frame = [np.diag([0., 1., 0., 1.]), np.diag([1., 0., 1., 0.])]
    def run(sigma, mode):
        A, B1 = (L, local) if mode == 1 else (local, L)
        compare = [R, L]+old_port(1)+[A]+old_port(2)+[B1]+old_port(1)+[R]
        parts = old_word(sigma)
        ops = B+[np.kron(op, np.eye(4*spin)) for op in parts]+write+compare+receipt
        need(len(ops) == 82 and len(compare) == 27, "one routed spin port")
        N = np.eye(8)
        for op in parts:
            N = product(op, N)
        I = np.eye(J)
        word = I
        before = fresh
        prefix = []
        hist = np.zeros(16, dtype=int)
        # On eight names we use the parity of t,u.  Equivalently
        # label by (a,u,t xor a) and use ordinary parity on all bits.
        color = np.array([bin(i & (~4 if regular else -1)).count("1") % 2
                          for i in range(2*J)])
        start = color.copy()
        for gate in ops:
            curr = csr_matrix(gate)
            word, before = curr @ word, curr @ before
            prefix.append(before)
            A0 = np.kron(g, gate)
            y, x = np.nonzero(A0)
            powers = np.rint(2*np.log(abs(A0[y, x]))/np.log(p)).astype(int)
            close(abs(A0[y, x]), a**powers, "each signed oriented edge")
            delta = color[x] ^ (powers % 2)
            new = -np.ones_like(color)
            new[y] = delta
            need(np.all(new >= 0) and (new[y] == delta).all(), "full colour at every spin port")
            gross = 4+powers+color[x]+new[y]
            need((gross % 2 == 0).all(), "integral work on the routed gates")
            hist += np.bincount(gross//2, minlength=len(hist))
            color = new
        close(start, color, "routed colour at the seam")
        exact = np.zeros((J, J))
        for i, (A0, A1) in enumerate(signed_register(mode, N, frame, regular)):
            sector = ((unit+(-1 if i == 0 else 1)*center)/2 if regular else unit)
            exact += np.kron(A0, sector)+np.kron(A1, product(Li, sector))
        close(product(word.T, word), I, "full signed implementation")
        close(word, exact, "signed record on every occupied name")
        close(before[(ids//s % 2 != 1-ids//zed) | (odd == 1)], 0., "actual registration")
        return word, hist, prefix

    for sigma in (-1, 1):
        U, hist, head = run(sigma, 1)
        V, same, other = run(sigma, 3)
        close(hist, same, "identical arrow histogram over all paid directions")
        close(np.array(head), np.array(other), "every fresh prefix including intermediate spin")
        parity = (np.arange(32)//2 ^ np.arange(32)) % 2
        relative = np.kron(np.diag(1-parity), unit)+np.kron(np.diag(parity), center)
        close(U, product(relative, V), "same record with a central order change")
        for value in range(4):
            keep = np.diag((np.arange(32) % 4 == value).astype(float))
            for sign in (1, -1):
                obs = np.kron(keep, (unit+sign*center)/2)
                coeff = 1 if value in (0, 3) else sign
                close(product(obs,U), coeff*product(obs,V), "each complete subchannel")
        # Coherently recombining unlike delivered records distinguishes the two.
        v0 = unit[:, 0] if not regular else (unit[:, 0]-unit[:, 4])/math.sqrt(2)
        w = np.kron((np.eye(32)[0]+np.eye(32)[1])/math.sqrt(2), v0)
        start = np.einsum('ij,i->j', U, w)
        close(np.einsum('i,ij,j', w, V, start), 0., "countertest at the very same input")
        if regular:
            # A raw central NAME, unlike the central CHARACTER, retains
            # coherence between the two sectors.
            pick = np.eye(J)[spin]
            clean = np.einsum('ij,i->j', U, pick)
            close(np.einsum('i,ij,j', pick, V, clean), 0., "central name is a stronger observation")
        gap = np.trace(U)-np.trace(V)
        expected = 4*8*(p**2-p**4)*(1-p**6)*math.cos(4*ALPHA)**2
        close(gap, expected, "four original spin copies in the shortest harmonic")
        print("signed complete record", sigma, "dimension", spin, "82 real steps", int(hist.sum()),
              int(hist @ np.arange(len(hist))), "first trace gap", gap, flush=True)


def signed_gains(offsets, coef, order, regular=False, length=82, report=False):
    def value(q):
        _, _, N, _, _, _, _, J, _ = paper_record(*q, detail=True)
        pieces = signed_register(order, N, J, regular)
        return np.sum([rotor_heat(A, B, j == 1, coef, length)
                       for j, (A, B) in enumerate(pieces)], axis=0)
    lo, high = 2*p**4, 2*p**2
    g = np.array([high, lo] if order == 1 else [lo, high])
    if regular:
        g = g+high
    v = np.array([0., -p**6])-2*offsets
    expected = -32*(v.sum()*g+v @ g)
    Z, _ = value(offsets)
    eps = 1.e-18
    w = []
    for i, u in enumerate(np.eye(2)):
        heat, first = value(offsets+1j*eps*u)
        close(first.imag/eps, expected[i], "both whole signs, all fields")
        w.append(np.log(heat).imag/(BETA*eps))
    K = 8*length*coef[length]*math.cos(length*ALPHA)/(BETA*Z)
    w = np.array(w)
    close(w/K, expected, "full heat of the retained-discrepancy reader")
    if report:
        print("one spin port", order, "regular", regular, "first derivatives", expected.tolist(),
              "mean gain", w.mean(), "field weights", (w/w.mean()).tolist(), flush=True)
    return w/w.mean(), w.mean()


def extra_test():
    coef = thermal_coefficients(96)[0]
    for regular in (False, True):
        for mode in (1, 3):
            x, y = signed_gains(np.zeros(2), coef, mode, regular, report=True)
            v = p/(1+3*p*p+(4 if regular else 0)) if mode == 1 else -p/(3+p*p+(4 if regular else 0))
            close(x, [1+v, 1-v], "four-spin and full regular variants")
            need(y != 0., "genuine spectral gain")
            signed_gains(np.array([.0004, -.001]), coef, mode, regular)
    # A direct sum in the actual regular representation.  The central
    # projectors are not an excision of the positive-character sector.
    flip = np.eye(8)[np.arange(8)^4]
    sectors = [(np.eye(8)+sign*flip)/2 for sign in (1, -1)]
    for P, sign in zip(sectors, (1, -1)):
        close(P @ flip, sign*P, "central output of either sign")
        close(P @ P, P, "actual central projectors")
        close(np.trace(P), 4., "retained central multiplicity")
    close(sectors[0] @ sectors[1], 0., "the full regular basis")


def no_unreached_on_reuse():
    """Reachability at one pre-existing pair, without feeding any occupied
    label or inserting a projector. Ring reduction proves nonzero determinants.
    """
    prime = 89
    root = 3
    pr = root**2 % prime
    need((pr*pr+pr-1) % prime == 0 and (34**2+1) % prime == 0, "split prime")
    G = np.array([[root, -pr], [pr, root]], dtype=np.int64)
    v = G[:, :1]
    def det(M):
        K = M.copy() % prime
        size = len(K)
        value = 1
        for j in range(size):
            good = np.flatnonzero(K[j:, j])
            if not len(good):
                return 0
            i = j+good[0]
            if i != j:
                K[[j,i]] = K[[i,j]]
                value *= -1
            coeff = int(K[j,j])
            value = (value*coeff) % prime
            K[j] = (K[j]*pow(coeff,-1,prime)) % prime
            K[j+1:] = (K[j+1:]-K[j+1:,j:j+1]*K[j]) % prime
        return value
    def block(case):
        if case < 2:  # one work direction orthogonal to both o_e,u_e
            return np.eye(2,dtype=np.int64), np.array([case])
        # The basis is (J0 o,J0 u,J1 o,J1 u); phi is the actual Gram form.
        m0, m1, van = 2*pr**3, pr**2+pr**4, -pr**6
        phi = np.array([[m0,0,0,0], [0,m0,0,0], [0,0,m1,van], [0,0,van,m1]],
                       dtype=np.int64) % prime
        need(det(phi) != 0, "nonsingular old Gram frame")
        I = np.eye(4, dtype=np.int64)
        def flip(col):
            return (I-2*col[:,None]*(col@phi)) % prime
        D = (flip(I[0]+I[2]) @ flip(I[1]+I[3])) % prime
        W = np.kron(G,I)
        N = (np.eye(8,dtype=np.int64)+W[4:].T@(D-I)@W[4:]) % prime
        return N, np.array([1,1,0,0])
    final = {}
    def matrix(mode, spin, case):
        N, frame = block(case)
        d = len(frame)
        raw = np.kron(N,np.kron(G.T,G.T)) % prime
        U = np.zeros_like(raw)
        for i in range(8*d):
            z, j = divmod(i,4*d)
            j, pair = divmod(j,4)
            x,y = divmod(pair,2)
            odd = x ^ y
            b = 1-z
            index = (z ^ y)*4*d+4*j+2*(b ^ odd)+b
            power = y+2*odd*int(frame[j] == int(mode == 3))
            U[index] = (pow(spin,power,prime)*raw[i]) % prime
        need(det(U) != 0, "full program after reduction")
        fresh = np.kron(np.eye(2*d,dtype=np.int64),np.kron(v,v)) % prime
        blocks = [fresh]
        for _ in range(3):
            blocks.append(U @ blocks[-1] % prime)
        if case == 2 and abs(spin) == 34:
            # z=0, o=J0 o+J1 o.  Keep 00 at the third return.
            final[mode, spin] = (blocks[3][::4,0]+blocks[3][::4,2]) % prime
        return det(np.hstack(blocks))
    for mode in (1,3):
        witness = [[matrix(mode,spin,case) for case in (0,1,2)] for spin in (1,-1,34,-34)]
        need(np.min(witness)>0,"four uses of fresh work span the whole paid carrier")
        print("three unmeasured turns, all occupied directions, mod",prime, "order",mode,witness,flush=True)

    m0, m1, van = 2*pr**3, pr**2+pr**4, -pr**6
    gram = np.kron(np.eye(2,dtype=np.int64),np.array([
        [m0,0,0,0],[0,m0,0,0],[0,0,m1,van],[0,0,van,m1]],dtype=np.int64) % prime)
    residue = [int(final[mode,-34] @ gram @ final[mode,34]) % prime for mode in (1,3)]
    need(residue[0]!=residue[1],"exact separation before rounding")
    print("00 at the third coherent return, exact residues",residue,flush=True)

    # The first discriminating readout on the standard fresh old input.
    _, _, N, _, _, _, _, J, _ = paper_record(0.,0.,detail=True)
    seed = np.kron(np.eye(16)[0], np.kron([a,p],[a,p]))
    outcomes = []
    for mode in (1,3):
        A,B = signed_register(mode, N, J)[0]
        U = A+1j*B
        w = seed
        obs = []
        for _ in range(3):
            w = np.einsum("ij,j->i", U, w)
            obs.append((abs(w.reshape(-1,4))**2).sum(axis=0))
        outcomes.append(np.array(obs))
    close(outcomes[0][:2], outcomes[1][:2], "first two coherent runs on an old name")
    delta = outcomes[0][2,0]-outcomes[1][2,0]
    need(-.0092<delta<-.0091, "later coherent future detects the order")
    print("unmeasured turns, third read 00, spin",
          [float(row[2,0]) for row in outcomes], "difference", delta, flush=True)


def complete_instruments():
    """All real signs for the full retained conditional outputs in (Zn8).
    Included here even if not synthesizable by the declared alphabet.
    """
    coef = thermal_coefficients(96)[0]
    length = 82
    h0 = p*p+p**4
    eps = 1.e-18
    def dual(direction):
        _, _, N, _, _, _, _, J, _ = paper_record(*direction, detail=True)
        return signed_register(1, N, J, True)
    derivatives = [dual(1j*eps*u) for u in np.eye(2)]
    def sector(pair, flags, positive):
        A,B = pair
        scale = np.tile([1., flags[1], flags[0], 1.], len(A)//4)[:,None]
        return rotor_heat(scale*A, scale*B, positive, coef, length)
    signs = [(u,v) for u in (-1,1) for v in (-1,1)]
    number = 0
    least = 1.
    for minus in signs:
        d = p*p*minus[0]-p**4*minus[1]
        need(abs(d)>=p**3-1.e-14, "gap for both real signs")
        for plus in [None]+signs:
            B = h0 if plus is None else 2*h0+p*p*plus[0]-p**4*plus[1]
            expected = 64*p**6*np.array([B,B-d])
            exact, actual = [], []
            for blocks in derivatives:
                heat, slope = sector(blocks[0],minus,False)
                if plus is not None:
                    zz, ss = sector(blocks[1],plus,True)
                    heat, slope = heat+zz, slope+ss
                exact.append(slope.imag/eps)
                K = 8*length*coef[length]*math.cos(length*ALPHA)/(BETA*heat.real)
                actual.append(np.log(heat).imag/(BETA*eps*K))
            close(exact, expected, "all resolved instruments, whole first trace")
            close(actual, expected, "all resolved instruments, single spectral price")
            contrast = (actual[0]-actual[1])/(actual[0]+actual[1])
            close(contrast, d/(2*B-d),"same unavoidable difference for every implementation")
            least = min(least,abs(contrast))
            number += 1
    need(least>=p**3/(6*h0+p**3)-1.e-14,"one strictly positive lower bound")
    print("every real completion at resolved outcomes", number,
          "least relative contrast", least,flush=True)


def orbit_test():
    no_unreached_on_reuse()
    complete_instruments()


def reflected_columns(q0, q1):
    """Apply the same affine word with complementary old signs only on
    the second measure. Both full unitary columns, not two probabilities.
    """
    from scipy.linalg import block_diag
    g = np.array([[a, -p], [p, a]])
    X = np.eye(2)[::-1]
    def R(x):
        y = x/(2*p**3*a*p)
        f = np.sqrt(1-y*y)
        return np.array([[y, -f], [f, y]])
    I2, I4, I8 = np.eye(2), np.eye(4), np.eye(8)
    Z = np.diag([-1.,1.])
    unit = I8[0]
    Zold = I8-2*np.outer(unit,unit)
    tag = np.kron(g,I4)
    out = []
    mat = R(q1)
    for version in (mat,-product(Z,mat,Z)):
        word = product(np.kron(X@g,I2),block_diag(R(q0),version),np.kron(g,I2))
        W = product(tag.T,block_diag(I4,word),tag)
        u = product(W.T,block_diag(-I4,I4),W)[:,0]
        D = product(Zold,I8-2*np.outer(u,u))
        port = np.kron(g,I8)
        N = product(port.T,block_diag(I8,D),port)
        out.append((u,N))
    (plus,A), (minus,B) = out
    # In the G_t frame the contrast axis has only two nonzero entries.
    k = product(tag.T,np.kron(np.eye(2),np.kron(g.T,I2)),np.array([[-1/p],[0.],[0.],[0.],[0.],[0.],[-1/p**2],[0.]]))[:,0]
    close(k[0],-2, "contrast axis pairing")
    close(k@k, anchor/p**6, "contrast norm")
    close(plus-minus,2*q1*k,"a fixed direction, no motion on the old address at zero")
    close(k@(plus+minus),0.,"orthogonal odd direction")
    close([plus[0],minus[0]],-p**6-2*np.array([q0+q1,q0-q1]),"signed contributions at one 0/10 outcome")
    return A,B


def reflected_turn(A, B, which, n=1):
    """Only the word BEFORE (Sk10) can now see the already present pair
    after B. It never consumes either stored record in its fresh range.
    """
    from scipy.linalg import block_diag
    g = np.array([[a, -p], [p, a]])
    K = len(A)
    flip = np.eye(4)[::-1]
    shift = np.eye(4**n).reshape(4,4**(n-1),-1).transpose(1,0,2).reshape(4**n,-1)
    code = np.diag(np.array(which,dtype=float))
    read = np.kron(g.T,g.T)
    turn = np.kron(A,read)+np.kron(B-A,product(code,read))
    turn = product(block_diag(np.kron(np.eye(K//2),flip),np.eye(2*K)),turn)
    if n == 1:
        return turn
    return product(np.kron(np.eye(K),shift),np.kron(turn,np.eye(4**(n-1))))


def reflected_gains(q, code, coef, n=1, length=40):
    def values(x):
        U = reflected_turn(*reflected_columns(*x),code,n)
        return thermal_sum(U,coef,length),np.trace(U)
    eps = 1.e-18
    data = []
    total,_ = values(q)
    k = 8*length*coef[length]*math.cos(length*ALPHA)/(BETA*total)
    for direction in np.eye(2):
        Z,t1 = values(q+1j*eps*direction)
        data.append((np.log(Z).imag/(BETA*eps),t1.imag/eps))
    weight = np.array([anchor,p**3,p**3,anchor])
    rho = np.dot(1-2*np.asarray(code),weight)/(4*p*p)
    exact = 64*p**2*np.array([p**6+2*q[0]+2*rho*q[1],
                               rho*(p**6+2*q[0])+2*q[1]])
    slopes, first = np.array(data).T
    close(first,exact,"four compressed traces after the true shift")
    close(slopes/k,exact,"entire reflected price, no projection onto a single output")
    return slopes,k


def reflected_test():
    coef = thermal_coefficients(96)[0]
    ordinary = [0,0,0,0]
    stored = [0,1,0,1]
    discrepancy = [0,1,1,0]
    J = np.array([[0.,-1.],[1.,0.]])
    pair = np.kron(J,J)
    g = np.array([[a, -p],[p, a]])
    blank = np.kron(g[:,0],g[:,0])
    offsets = np.array([.00041,-.0007])
    A,B = reflected_columns(*offsets)
    close(A, paper_record(*offsets,detail=True)[2],"exact same work before writing")
    for code in (ordinary,stored,discrepancy):
        U = reflected_turn(A,B,code)
        close(product(U.T,U),np.eye(len(U)),"all true initial names with the same apparatus")
        initial = np.kron(np.eye(16),blank[:,None])
        close(product(U,initial),product(reflected_turn(A,B,ordinary),initial),"fresh states on all names")
        two = reflected_turn(A,B,code,2)
        start = np.kron(initial,blank[:,None])
        other = reflected_turn(A,B,ordinary,2)
        close(product(two,start),product(other,start),"same first reading")
        close(product(two,two,start),product(other,other,start),"same second reading with both shifts")
        if code == stored:
            swap = np.kron(np.eye(16),np.kron(pair,pair))
            close(product(swap.T,two,swap),reflected_turn(B,A,code,2),"exact paired clock symmetry")
        K = reflected_gains(offsets,code,coef)[0]
        M = reflected_gains(offsets,code,coef,n=2,length=46)[0]
        close(K/K[0], M/M[0], "same leading ratio at two tape lengths")
    center = np.array([0.,0.])
    A,B=reflected_columns(*center)
    close(A,B,"center-identical on all paid old states")
    reference = reflected_turn(A,B,ordinary)
    # Actual span after a first writing and a second resolved output.
    row = product(reference,reference,initial)
    for j in range(4):
        K = row[j::4,:]
        need(np.linalg.svd(K,compute_uv=False)[-1]>=p*p-1.e-13,"occupied histories, two readings")
    for code, target in ((ordinary,1.),(stored,0.),(discrepancy,p*p)):
        slopes,k=reflected_gains(center,code,coef)
        close(slopes/slopes[0],np.array([1.,target]),"absolute responses at a common all-column center")
        print("common center, code",code,"whole gains",slopes.tolist(),
              "ratio",slopes[1]/slopes[0],"first reference factor",float(k),flush=True)


def flat_false_data(times):
    t = np.atleast_1d(times)
    val = np.zeros((len(t),74),dtype=t.dtype)
    val[:,:16]=np.eye(4).reshape(-1)
    val[:,65]=a*np.tanh((t+t*t)/4)
    return val


def false_field_test(info, weights, coef):
    def sample(q):
        return flat_false_data(q[:,0])
    initial = flat_false_data(0.)[0]
    gradient = np.zeros((4,74))
    gradient[0] = flat_false_data(1j*scene.tiny)[0].imag/scene.tiny
    equations = registration_euler(initial,gradient)
    close(equations[0],0.,"vacuum first measure")
    need(abs(equations[1,70])>.5,"lost independent affine equation is genuinely active")
    for width in (128,256,512):
        split,off,original = source(1/width,sample,info,weights,coef,inspect=width==128,separate=True)
        close(off,np.zeros(2),"all contributions vanish separately on the flat off-shell fixture",1.e-30)
        need(abs(original[70])>.5,"the original full response rejects the false center")
        small = thermal_coefficients(96)[0]
        x,Z,t1=receipt_price(off,small)
        ref,Zref,tref=receipt_price(off,small,uniform=True)
        close([Z/Zref,t1/tref,x[0]/ref[0]],[1.,1.,1.],"same center value and first coefficient on all eight names")
        close(ref/ref[0],[1.,1.],"uniform receipt retains the two responses")
        close(ref/ref[0] @ split,original,"original covector for the uniform receipt",4.e-10)
        close(x[1]/x[0],0.,"odd sector vanishes without division by its own gain")
        wrong = split[0]+x[1]/x[0]*split[1]
        need(np.max(abs(wrong))<1.e-8,"all 74 retained equations in the wrong full implementation")
        print("flat false center",width,"original y15[0]",original[70],"analytic",equations[1,70],
              "max of all 74 after true registration",np.max(abs(wrong)),flush=True)


def receipt_parts(A, B, n):
    base = reflected_turn(A,B,[0,1,0,1],n)
    ids = np.arange(len(base))
    odd = ((ids//2)^ids) % 2  # latest issued pair
    # Fresh status forgotten at the first XOR, restored by the second.
    rows = base[ids ^ (odd*(len(base)//2))]
    return rows*(1-odd[:,None]), rows*odd[:,None]


def receipt_price(q, coef, n=1, length=40, regular=True, uniform=False, central=False):
    need(not central or regular and not uniform, "the two-sector test retains all eight names")
    def value(pos):
        A,B = reflected_columns(*pos)
        x,y = receipt_parts(A,A if uniform else B,n)
        sums = [rotor_heat(x,y,False,coef,length)]
        if regular:
            if central:
                x,y=receipt_parts(A,A,n)
            sums.append(rotor_heat(x,y,True,coef,length))
        return np.sum(sums,axis=0)
    Z,t1 = value(q)
    mult = 8 if regular else 4
    expected = mult*32*anchor*np.array([p**6+2*q[0],2*q[1]])
    common = mult*32*anchor*(p**6+2*sum(q))
    if uniform:
        expected[:] = common
    if central:
        expected = (expected+common)/2
    eps = 1.e-18
    K = 8*length*coef[length]*math.cos(length*ALPHA)/(BETA*Z)
    dots = []
    for j,dirn in enumerate(np.eye(2)):
        heat, first = value(q+1j*eps*dirn)
        close(first.imag/eps,expected[j],"old sign with physical restoration, full first trace")
        dots.append(np.log(heat).imag/(BETA*eps))
    close(np.array(dots)/K, expected,"old sign with full cost of physical restoration")
    return np.array(dots),Z,t1


def reflected_field_test():
    # Arbitrary perturbations of an aligned pair, including movements of
    # its internal work. Test all 74 components on the same centered map.
    coef=thermal_coefficients(96)[0]
    eps=1.e-18
    q=np.array([.0004,-.00025])
    def value(v,w):
        X,Y=receipt_parts(v,w,1)
        return np.sum([rotor_heat(X,Y,sign,coef,40) for sign in (False,True)],axis=0)
    A = reflected_columns(*q)[0]
    Z,_=value(A,A)
    K=8*40*coef[40]*math.cos(40*ALPHA)/(BETA*Z)
    x,z0=receipt_price(q,coef,uniform=True)[:2]
    close(Z,z0,"unaltered full operator at the center")
    # Arbitrary 74 velocities, no Euler equation is used here.
    T=np.arange(1,75,dtype=float)
    V=np.array([np.sin(T),np.cos(T),np.sin(2*T),np.cos(2*T)]).T
    peaks=[]
    for a0,b0,a1,b1 in V:
        v=reflected_columns(*(q+1j*eps*np.array([a0,b0])))[0]
        w=reflected_columns(*(q+1j*eps*np.array([a1,b1])))[0]
        off=reflected_columns(*(q-1j*eps*np.array([a0,b0])))[0]
        heat,_=value(v,w)
        zero,_=value(v,off)
        slopes=np.array([np.log(t).imag/(eps*BETA*K) for t in (heat,zero)])
        close(slopes,[x[0]/K*(a0+b0+a1+b1)/2,0.],"two opposite physical variations on the same record")
        peaks.append(abs(slopes[1]))
    print("74 controlled velocities at one nonzero center, largest odd component / K",max(peaks),flush=True)


def literal_pair(regular):
    """The original two eight-command words selected by an already
    charged record wire. No program memory, stage or outcome is dropped.
    """
    from scipy.sparse import csr_matrix
    X = np.eye(2)[::-1]
    g = np.array([[a,-p],[p,a]])
    L0 = np.array([[0, -1, 0, 0], [1, 0, 0, 0],
                   [0, 0, 0, -1], [0, 0, 1, 0]])
    L1 = np.array([[0,0,-1,0],[0,0,0,1],[1,0,0,0],[0,-1,0,0]])
    if regular:
        # (-1)^a i^t j^u  -> i g or j g.
        idx = np.arange(8)
        L0 = np.eye(8)[:,(idx ^ 1) ^ (4*(idx&1))]
        L1 = np.eye(8)[:,(idx ^ 2) ^ (4*((idx ^ (idx//2))&1))]
    w = len(L0)
    close(product(L0,L0),product(L1,L1),"same central element")
    close(product(L0,L1),product(L1,L0,L0,L0),"regular quaternion commutation")
    d = 8*w
    zed,r,s=4*w,2*w,w  # z,r,s,spin
    ids=np.arange(d)
    I=np.eye(d)
    def toggle(bit,ctl=None):
        return I[ids^bit] if ctl is None else I[ids^np.where(ids&ctl,bit,0)]
    def gold(bit):
        return a*I+p*np.where((ids&bit)[:,None],1.,-1.)*I[ids^bit]
    def left(bit,L):
        W = np.kron(np.eye(8),L)
        return W if bit is None else np.where((ids&bit)[:,None],W,I)
    def control(x,y):
        return np.where((ids&s)[:,None],y,x)
    Ix=left(zed,L0)
    Iy=left(None,L1)
    A=[Ix]*4+[Iy]*4
    B=[Ix,Iy]+[Ix]*3+[Iy]*3
    def orders(other):
        a1,a2=(B,A) if other else (A,B)
        return [gold(zed)]+[control(*gates) for gates in zip(a1,a2)]+[Ix,Ix,gold(zed),Ix,Ix]
    first=[]
    for bit in (r,s):
        first.extend([toggle(bit),gold(bit),toggle(bit)])
    # The sixth stage executes two independent permutations.
    finish=[toggle(zed),toggle(r,zed),toggle(s,zed),toggle(zed,r),toggle(zed,s),
            product(toggle(zed),toggle(s,r)),left(s,L0),toggle(s,r)]
    v = g[:, :1]
    blank = np.kron(np.kron(np.eye(2)[:,:1],np.kron(v,v)),np.eye(w))
    other_bit = np.kron(np.kron(np.eye(2)[:,:1],np.kron(v,g[:,1:])),np.eye(w))
    if regular:
        other_bit = product(other_bit,(np.eye(8)[:,:4]-np.eye(8)[:,4:])/math.sqrt(2))
        blank = product(blank,(np.eye(8)[:,:4]-np.eye(8)[:,4:])/math.sqrt(2))
    J=np.array([[0,-1],[1,0]])
    switch = np.kron(np.kron(np.eye(2),np.kron(J,J)),np.eye(w))
    products = []
    costs = []
    results = []
    for other in (False,True):
        sequence = first+orders(other)+finish
        need(len(sequence)==28, "six decoding, fourteen old, eight writing and restoration")
        color = np.array([bin(i & (~4 if regular else -1)).count("1")%2 for i in range(2*d)])
        start = color.copy()
        price = np.zeros(16,dtype=int)
        word = I
        for t,gate in enumerate(sequence):
            word = csr_matrix(gate) @ word
            A0 = np.kron(g,gate)
            y,x = np.nonzero(A0)
            powers = np.rint(2*np.log(abs(A0[y,x]))/np.log(p)).astype(int)
            close(abs(A0[y,x]),a**powers,"actual forward arrows, including comparison bit")
            nxt = np.full_like(color,-1)
            nxt[y] = color[x] ^ (powers%2)
            need((nxt>=0).all() and np.array_equal(nxt[y],color[x]^(powers%2)),
                 "payable colour on every order and register name")
            gross = 4+color[x]+nxt[y]+powers
            need((gross%2==0).all(),"no fractional unaccounted work")
            price += np.bincount(gross//2,minlength=16)
            color = nxt
            if t == 23: # after clearing b from the first copy
                close(product(word,blank)[ids>=zed],0.,"status actually cleared by first issued bit")
        close(start,color,"feedback with both true copies")
        close(product(word.T,word),I,"full literal orthogonality")
        final = product(word,blank)
        close(final[(ids//r%2 == ids//zed) | (ids//s%2 == ids//zed)],0.,"both matching copies recovered")
        active = final[ids//s%2 == 0]
        close(product(active.T, active),np.eye(4)*(4*p**3 if other else 0.), "eight-command killing test")
        products.append(word)
        costs.append(price)
        results.append(float((active**2).sum()/4))
    # The second input is a program, not a fresh record. Decode
    # its actual raw status using the receipt, retaining every name.
    raw = ((ids//zed) ^ (ids//r) ^ (ids//s))%2
    coef=thermal_coefficients(96)[0]
    power=products[0]
    Z=thermal_sum(power,coef,28)
    trial=[]
    for pr in (0.,p*p,.5,p,1.):
        prep=math.sqrt(1-pr)*blank+math.sqrt(pr)*other_bit
        out=product(power,prep)[raw==1]
        close(product(out.T,out),np.eye(4)*4*p**3*pr,"one autonomous controlled comparison on every old state")
        trial.append(float(np.sum(out*out)/4))
    close(product(power.T,power),I,"unconditioned response is the identity")
    close(np.sum(raw)/len(raw),.5,"unconditioned trace reading at fixed rank")
    print("same autonomous word, spin",w,"conditioned status",trial,"unconditioned trace",.5,
          "Z independent of input",Z,"dimension",2*28*d,flush=True)
    close(costs[0],costs[1],"same whole charged operations")
    close(product(switch.T,products[0],switch),products[1],"the full prices agree by conjugation")
    need(np.max(abs(products[0]-products[1]))>.1,"the two instructions act differently")
    print("paired physical receipt, 28 operations, spin",w,"arrows",costs[0].sum(),
          "gross",costs[0]@np.arange(16),"read",results,"full spectra conjugate",flush=True)


def paired_test():
    coef=thermal_coefficients(96)[0]
    reflected_field_test()
    q0 = np.array([.0004,0.])
    for regular in (False,True):
        literal_pair(regular)
        for q in (q0,np.array([.0004,-.0003])):
            for n in (1,2):
                length=40+6*(n-1)
                x,Z,t=receipt_price(q,coef,n,length,regular)
                y,Zb,u=receipt_price(q*np.array([1.,-1.]),coef,n,length,regular)
                close(t,u,"both first traces under the actual internal switch")
                close(Z/Zb,1.,"all calculated harmonics, common normalizer")
                close(x/x[0],y/y[0]*[1.,-1.],"odd response at opposite old questions")
                if regular:
                    u2,Z2,t2=receipt_price(q,coef,n,length,regular,central=True)
                if q[1]==0:
                    ref,Z0,t0=receipt_price(q,coef,n,length,regular,uniform=True)
                    close([Z/Z0,t/t0],[1.,1.],"the center apparatus is the same")
                    close(x/ref,[1.,0.],"the full second coefficient vanishes even after receipt")
                    if regular:
                        close([Z2/Z0,t2/t0],[1.,1.],"common center on both Q8 sectors")
                        close(u2/ref,[1.,.5],"second component on four of eight names")
                        print("paired full heat Q8, central switch",n,"relative gains",(u2/ref).tolist(),flush=True)
                    print("paired full heat, spin",8 if regular else 4,"length",length,
                          "first slope",x[0],"second/first",x[1]/x[0], flush=True)


def delayed_turn(blocks):
    """One paid pair, no output selection until AFTER both turns.
    The two matrices multiply I and H on the full spin coordinate.
    """
    g = np.array([[a,-p],[p,a]])
    K = len(blocks[0])
    u = np.zeros((4*K,4*K),dtype=np.result_type(*blocks))
    for name,op in enumerate(blocks):
        u[name::4,name::4] = op
    u = product(u,np.kron(np.eye(K),np.kron(g.T,g.T)))
    ids = np.arange(len(u))
    odd = (ids^(ids//2))%2
    i0 = ids ^ (odd*2*K)
    i1 = i0 ^ (3*(i0<2*K))
    return u[i1]*(1-odd[:,None]),u[i1]*odd[:,None]


def delayed_read(blocks):
    K = len(blocks[0])
    X,Y = delayed_turn(blocks)
    v = np.array([a,p])
    prep = np.kron(np.eye(K),np.kron(v,v)[:,None])
    known = product(X,prep)
    close(product(Y,prep),0.,"not a single spin flip at first writing")
    final = product(X+Y,known)
    # Spin is H^tau with fixed tau on every outcome. It can be omitted from
    # this particular norm. It is included in the price by rotor_heat.
    close(product(final.T,final),np.eye(K),"faithful complete two-turn evolution")
    ans = []
    for name in range(4):
        b = int(name in (1,2))
        rows = final[name::4]
        basis = rows[:K//2] if b else rows[K//2:]
        ans.append(basis[:,0]@basis[:,0])
    return np.asarray(ans),final


def delayed_test():
    coef = thermal_coefficients(96)[0]
    eps = 1.e-19
    for c0 in (0.,.0004,-.0007):
        q = np.array([c0,0.])
        N,M = reflected_columns(*q)
        close(N,M,"both old reflections agree as full matrices at the center")
        C = (p**6+2*c0)**2
        S = 2*(1-p**12)*(1-C)-1
        m = np.array([(S+p**3)/2,-4*p**9*(1-C),-4*p**9*(1-C),(S-p**3)/2])
        need(min(abs(m))>.049 and S>.98, "one-sided bounds on the two-turn measurement")
        P,rows = delayed_read([N]*4)
        close(P,P[::-1],"coherent final pairs at a common full center")
        X,Y = delayed_turn([N]*4)
        X0,Y0 = receipt_parts(N,M,1)
        close(X,X0,"post-receipt even matrix")
        close(Y,Y0,"post-receipt odd matrix")
        Z = np.diag(np.repeat([1.,-1.],len(N)//2))
        for name in range(4):
            block = rows[name::4]
            if name in (1,2):
                block = np.roll(block,len(N)//2,axis=0)
                Kmat = a*p*product(N,Z)
            else:
                Kmat = (N+(1 if name==0 else -1)*p**3*product(Z,N,Z))/2
            close(block,product(Kmat,N),"all old columns on every unmeasured second output")
            need(np.linalg.svd(block,compute_uv=False)[-1]>=p*p-1.e-13,"no output is dark")
        dots = []
        for i in range(4):
            trial = [N]*4
            trial[i] = reflected_columns(c0+1j*eps,0.)[0]
            val,_ = delayed_read(trial)
            dC = 4*(p**6+2*c0)*np.eye(4)[i]
            close(val.imag/eps,4*p**3*(m[::-1]*dC[0]+m*dC),"four separate noncommuting perturbations")
            x,y = delayed_turn(trial)
            Z1,_ = rotor_heat(x,y,False,coef,40)
            Z2,_ = rotor_heat(x,y,True,coef,40)
            norm = 8*coef[40]*40*math.cos(40*ALPHA)/(BETA*(Z1+Z2).real)
            dots.append(np.log(Z1+Z2).imag/(eps*BETA*norm))
        close(dots,dots[::-1],"all paid traces have paired derivatives")
        # Move relative planes without changing the status probabilities.
        for i in range(4):
            tr = np.eye(8,dtype=complex)
            tr[2,4],tr[4,2]=1j*eps,-1j*eps
            tr[2,2]=tr[4,4]=np.sqrt(1+eps*eps)
            tr=np.kron(np.eye(2),tr)
            trial = [N]*4
            trial[i] = product(tr,N,tr.T)
            val,_=delayed_read(trial)
            close(val.imag/eps,0.,"relative plane invisible at first order in the aligned apparatus")
        gain,_,_=receipt_price(q,coef,uniform=True)
        suppressed,_,_=receipt_price(q,coef)
        divided,_,_=receipt_price(q,coef,central=True)
        contrasts=[]
        for which,actual in ((0,gain),(1,suppressed),(.5,divided)):
            restored=[]
            for i in range(2):
                A,B = reflected_columns(*(q+1j*eps*np.eye(2)[i]))
                plus,_=delayed_read([A]*4)
                minus,_=delayed_read([A,B,A,B])
                dP = ((1-which)*plus.imag+which*minus.imag)/eps
                dc = dP[0]/(4*p**3*S)
                diff = (dP[3]-dP[0])/(4*p**3*m[3])
                if i==1:
                    contrasts.append(dP[3]-dP[0])
                restored.append((dc+diff/2)/(4*(p**6+2*c0)))
            close(restored,actual/gain[0],"observed two-turn difference versus the unsplit spectral derivative")
        need(abs(contrasts[1])>.14,"the lost source has a measurable finite discrepancy")
        print("two turns, no interim read, q0",c0,"raw masses",P.tolist(),"d(P111-P100)/dq15",contrasts,
              "four spectral derivatives / K",dots,flush=True)



def retained_test():
    """An untouched long record. Contract the physical path sum using the
    final outcomes z2,...,zn, the actually returned address and its status.
    Add amplitudes from the overwritten first pair, not path probabilities.
    """
    from itertools import product as choices
    q0,q1=.0004,-.0009
    A,B=reflected_columns(q0,q1)
    g = np.array([[a,-p],[p,a]])
    read = np.kron(g.T,g.T)
    d = len(A)//2
    c = (p**6+2*(q0+q1))**2
    om = 2*c-1+2j*math.sqrt(c*(1-c))
    U = g.T@np.diag([1.,om])@g
    def plane(M):
        rot = (M[d:,d:]-p*p*np.eye(d))/p
        return (rot+rot.T-2*np.eye(d))/(2*rot[0,0]-2)
    def work(M,i,j):
        return M[i*d:(i+1)*d,j*d:(j+1)*d]
    w = work(A,1,0)[:,0].copy()
    w[0]=0.
    w/=np.linalg.norm(w)
    for n in (4,5,7):
        for model in ("shared","returned","different"):
            if model=="shared":
                blocks=[A]*4
            if model=="returned":
                blocks=[A,B,A,B]
            if model=="different":
                blocks=[A,B,reflected_columns(.011,-.027)[0],reflected_columns(-.003,.013)[0]]
            data=[]
            for rs,N in enumerate(blocks):
                masses=[]
                for history in choices((0,1),repeat=n-1):
                    v=np.zeros(d)
                    amp=0j
                    h=history[0]
                    for first in (0,1):
                        coeff=read[rs,3*(1-first)]
                        v += coeff*product(work(A,h,first),work(A,first,0)[:,:1])[:,0]
                        amp += coeff*U[h,first]*U[first,0]
                    for j in history[1:]:
                        v=product(work(A,j,h),v[:,None])[:,0]
                        amp=U[j,h]*amp
                        h=j
                    mass = v@v
                    close(mass,abs(amp)**2,"future masses determined from the first rate")
                    change=product(work(N,1-h,h),v[:,None])[:,0]
                    L=(amp.imag**2)/mass
                    close(L,(w@v)**2/mass,"orientation factor from the original history")
                    masses.append((L,mass,(change@change)/(4*p**3)))
                lam,weight,obs=np.asarray(masses).T
                mass=np.sum(weight)
                need(mass>=p**4-1.e-12,"true occupied outcome, bounded conditional denominator")
                x=weight@lam/mass
                var=weight@((lam-x)**2)/mass
                need(var>1.e-6,"separated phase responses")
                beta=-(lam-x)@obs/(mass*var)
                alpha0=np.sum(obs)/mass+x*beta
                c_raw=(1+((N[d,d]-p*p)/p))/2
                close(alpha0,1-c_raw,"constant term recovered from actual outputs")
                close(beta,(1-c_raw)*(1-w@plane(N)@w),"misaligned plane recovered without prior intervention")
                close(obs,weight*(alpha0-beta*lam),"all conditional responses on the same old record")
                data.append((c_raw,beta,mass,var,np.sum(obs)))
            data=np.asarray(data)
            close(np.sum(data[:,2]),1.,"no branch omitted")
            full=2*d-4*anchor*(2-data[0,0]-data[3,0])
            X,_=delayed_turn(blocks)
            close(np.trace(X),full,"first full trace reconstructed at every tape length")
            print("retained occupation",model,"n",n,"full t1/spin",full,"minimum mass",min(data[:,2]),
                  "minimum variance",min(data[:,3]),"max angular loss",max(abs(data[:,1])),flush=True)


def return_sectors(A,B,linear=False,n=1):
    # The two fully addressed orders.  With all 8 Q8 names, H^{-1}
    # is H or -H on the two eigenvalues of the central element.
    blocks = [0,1,1,0] if linear else [0,1,0,1]
    base=reflected_turn(A,B,blocks,n)
    ids=np.arange(len(base))
    odd=((ids//2)^ids)%2
    zbit=len(base)//2
    before=ids^(odd*zbit)
    r0=(ids//2%2)^(1-before//zbit)
    rows=base[before]
    u=rows*(1-odd[:,None])
    v=rows*odd[:,None]
    return [(u,v*(1-2*r0[:,None])),(u,v)]


def two_actual_orders(regular):
    """The same genuine operations. Move just the CNOT constructing
    the comparison and a physical i pulse across the marked work.
    At each time the fresh states agree. All permutations and word
    arrows are charged, with no timing identity.
    """
    from scipy.sparse import csr_matrix
    g=np.array([[a,-p],[p,a]])
    H=np.array([[0,-1,0,0],[1,0,0,0],[0,0,0,-1],[0,0,1,0]])
    if regular:
        ids=np.arange(8)
        H=np.eye(8)[:,(ids^1)^(4*(ids&1))]
    w=len(H)
    size=16*w
    zed,l,r,s=8*w,4*w,2*w,w
    ids=np.arange(size)
    eye=np.eye(size)
    def toggle(bit,ctl=None):
        return eye[ids^bit] if ctl is None else eye[ids^np.where(ids&ctl,bit,0)]
    def gold(bit):
        return a*eye+p*np.where((ids&bit)[:,None],1.,-1.)*eye[ids^bit]
    pulse=np.where((ids&r)[:,None],np.kron(np.eye(16),H),eye)
    change=toggle(s,r)
    swap=[toggle(r,s),change,toggle(r,s)]
    dec=[]
    for bit in (r,s):
        dec.extend([toggle(bit),gold(bit),toggle(bit)])
    first=swap+[pulse]+swap
    C,K,G=toggle(zed,l),toggle(l,s),gold(zed)
    work=[C,G,G,C,K,C,G,G,C,K]
    end=[pulse,product(pulse,toggle(zed)),toggle(r,zed),change,toggle(zed,r),
         toggle(zed,s),toggle(zed)]
    turns=[]
    fields=[]
    records=[]
    for direct in (True,False):
        pre,post=(change,pulse) if direct else (pulse,change)
        stages=dec+first+[pre]+work+[post]+end
        need(len(stages)==32,"ten working letters, six preparation and sixteen paid receipt stages")
        col=np.array([bin(i & (~4 if regular else -1)).count('1')%2 for i in range(2*size)])
        initial=col.copy()
        word=eye
        cost=np.zeros(16,dtype=int)
        fresh=np.kron(np.eye(4),np.kron(np.kron(g[:,:1],g[:,:1]),np.eye(w)))
        status=[]
        for t,gate in enumerate(stages):
            need(not np.array_equal(gate,eye),"no timing identity")
            word=csr_matrix(gate) @ word
            status.append(product(word,fresh))
            layer=np.kron(g,gate)
            v,u=np.nonzero(layer)
            powers=np.rint(2*np.log(abs(layer[v,u]))/np.log(p)).astype(int)
            close(abs(layer[v,u]),a**powers,"literal charge on every nonzero entry")
            after=np.full_like(col,-1)
            after[v]=col[u]^(powers%2)
            need(np.array_equal(after[v],col[u]^(powers%2)) and np.all(after>=0),"integer information on old and returned cells")
            gross=4+col[u]+after[v]+powers
            need(np.all(gross%2==0),"integer full edge work")
            cost+=np.bincount(gross//2,minlength=16)
            col=after
        close(col,initial,"same clock seam on the whole carrier")
        close(product(word.T,word),eye,"complete orthogonal maps")
        close(status[-3][ids>=zed],0.,"actual feedback uses the second copy")
        close(status[-1][((ids//r%2)==(ids//zed)) | ((ids//s%2)==(ids//zed))],0.,"both true outputs")
        A0=np.linalg.matrix_power(g,4)
        U=np.kron(A0,np.diag([1.,0.]))+np.kron(A0.T,np.diag([0.,1.]))
        pos=return_sectors(U,np.eye(4),direct)
        if regular:
            sign=product(H,H)
            lhs=np.zeros_like(word)
            for sector,(R,S) in zip((-1,1),pos):
                P=(np.eye(8)+sector*sign)/2
                lhs+=np.kron(R,P)+np.kron(S,product(H,P))
        else:
            R,S=pos[0]
            lhs=np.kron(R,np.eye(w))+np.kron(S,H)
        close(lhs,word,"physical word agrees with the two sector contractions including the spin phase")
        turns.append(word)
        fields.append(status)
        records.append(cost)
    close(records[0],records[1],"same gross charges on all paid names at both orders")
    close(np.asarray(fields[0]),np.asarray(fields[1]),"fresh states agree at every physical prefix on every old name")
    need(np.max(abs(turns[0]-turns[1]))>.1,"the old pair is actually used")
    d1=np.trace(turns[1])-np.trace(turns[0])
    close(d1,4*w*(1-p**6),"difference of complete first traces")
    print("same charged comparison in two orders, spin",w,"L",len(stages),
          "arrows",sum(records[0]),"gross",records[0]@np.arange(16),"first difference",d1,flush=True)


def schedule_test():
    for reg in (False,True):
        two_actual_orders(reg)
    g=np.array([[a,-p],[p,a]])
    J=np.array([[0.,-1.],[1.,0.]])
    N,P=reflected_columns(.0012,.00045)
    for n in (1,2):
        Q=np.kron(J,J)
        if n==2:
            Q=np.kron(Q,Q)
        S=np.kron(np.eye(len(N)),Q)
        for i,(X,Y) in enumerate(return_sectors(N,P,n=n)):
            V,W=return_sectors(P,N,n=n)[i]
            close(product(S.T,X,S),V,"full 00/11 orbit under complement")
            close(product(S.T,Y,S),(2*i-1)*W,"opposite signed i powers after complement")
            close(product(X.T,X)+product(Y.T,Y),np.eye(len(X)),"whole spectral norm on both signs")
            close(product(X.T,Y),0.,"orthogonal outgoing parity")
    # No relation on unused controls has been assumed.
    close(g@J,J@g,"commutation with the common decoder")


def two_wire_word():
    """No auxiliary representation. Input status literally becomes
    the second record wire. Both four-command maps are shortest for
    their stated bijections on all names.
    """
    from scipy.sparse import csr_matrix
    g=np.array([[a,-p],[p,a]])
    z,l,r,s=8,4,2,1
    ids=np.arange(16)
    I=np.eye(16)
    def toggle(bit,ctl=None):
        return I[ids^bit] if ctl is None else I[ids^np.where(ids&ctl,bit,0)]
    def gold(bit):
        return a*I+p*np.where((ids&bit)[:,None],1.,-1.)*I[ids^bit]
    pre=[toggle(r,s),toggle(z,s),toggle(s,z),toggle(z,s)]
    post=[toggle(s,z),toggle(z,s),toggle(s),toggle(r,s)]
    controls=[toggle(i) for i in (z,r,s)]+[toggle(i,j) for i in (z,r,s) for j in (z,r,s) if i!=j]
    from itertools import product as choices, permutations
    from collections import deque
    # Shortest pair of reversible encoders when all three transmitted
    # names are fixed exactly, but the coding of the two old bits is free.
    # Coordinate masks contain z,r,s,constant, with weights 4,2,1,8.
    dist={(4,2,1):0}
    dq=deque(dist)
    while dq:
        t=dq.popleft()
        for j in range(3):
            for k in (8,)+t[:j]+t[j+1:]:
                v=t[:j]+(t[j]^k,)+t[j+1:]
                if v not in dist:
                    dist[v]=dist[t]+1
                    dq.append(v)
    need(len(dist)==8*7*6*4,"complete group of affine maps")
    candidates=[]
    for x0,y0 in permutations([1,2,3],2):
        def get(m):
            return 4*int(m in (x0,x0^y0))+2*int(m in (y0,x0^y0))
        cost_in=dist[(x0,y0,4)]
        cost_out=dist[(1,get(2)^9,get(1)^9)]
        candidates.append(cost_in+cost_out)
        if (x0,y0)==(1,3):
            need((cost_in,cost_out)==(4,4),"selected intermediate coding reaches minimum")
    need(min(candidates)==8,"no shorter exact transfer by re-encoding the occupied pair")
    for word in (pre,post):
        want=product(*word[::-1])
        for length in range(4):
            for alt in choices(controls,repeat=length):
                need(not np.array_equal(product(I,*alt),want),"minimal transfer of all existing bits")
    dec=[]
    for bit in (r,s):
        dec.extend([toggle(bit),gold(bit),toggle(bit)])
    C,G=toggle(s,l),gold(s)
    v=np.kron(g[:,:1],g[:,:1])
    fresh=np.kron(np.eye(4),v)
    status=[]
    turns=[]
    prices=[]
    for wire,code in [(r,[0,1,1,0]),(z,[0,1,0,1])]:
        K=toggle(l,wire)
        work=[C,G,G,C,K,C,G,G,C,K]
        stages=dec+pre+work+post
        path=[]
        color=np.array([bin(i).count("1")%2 for i in range(32)])
        start=color.copy()
        cost=np.zeros(16,dtype=int)
        M=I
        flow=[]
        for t,gate in enumerate(stages):
            M=csr_matrix(gate) @ M
            path.append(product(M,fresh))
            if 9 <= t < 21:
                close(path[-1][ids>=z],0.,"status completely transferred to the record until the return")
            layer=np.kron(g,gate)
            y,x=np.nonzero(layer)
            powers=np.rint(2*np.log(abs(layer[y,x]))/np.log(p)).astype(int)
            close(abs(layer[y,x]),a**powers,"all arrows of the two-wire clock")
            after=np.full_like(color,-1)
            after[y]=color[x]^(powers%2)
            need(np.array_equal(after[y],color[x]^(powers%2)) and np.all(after>=0),"whole color in the absence of extra spin")
            raw=4+color[x]+after[y]+powers
            need(np.all(raw%2==0),"exact scalar cost")
            cost+=np.bincount(raw//2,minlength=16)
            # Each name of a given input color has the same count of
            # children of each physical cost and color, in both devices.
            profile=np.zeros((32,8,2,10),dtype=int)
            np.add.at(profile,(x,powers,after[y],raw//2),1)
            for cl in (0,1):
                ar=profile[color==cl]
                close(ar,ar[:1],"continuations per charged color, every possible input")
            flow.append([profile[color==cl][0] for cl in (0,1)])
            color=after
        close(color,start,"complete restored color")
        close(path[-1][((ids//r%2)==(ids//z)) | ((ids//s%2)==(ids//z))],0.,"both copies retained")
        close(product(M.T,M),I,"full orthogonality on all names")
        A0=np.linalg.matrix_power(g,4)
        N=np.kron(A0,np.diag([1.,0.]))+np.kron(A0.T,np.diag([0.,1.]))
        close(M,reflected_turn(N,np.eye(4),code),"two-wire full operator literally equals the old registered block law")
        status.append(path)
        turns.append(M)
        prices.append((cost,flow))
    close(np.asarray(status[0]),np.asarray(status[1]),"all 24 actual prefixes, no extra copy")
    for j in (0,1):
        close(np.array(prices[0][j]),np.array(prices[1][j]),"all finite scalar price sequences")
    gap=np.trace(turns[1])-np.trace(turns[0])
    close(gap,2*(1-p**3)*(1-math.cos(4*ALPHA)),"full trace difference without a spin spectator")
    print("no auxiliary spin, shortest 4+4, stages",len(stages),"arrows",sum(prices[0][0]),
          "gross",prices[0][0]@np.arange(16),"full gap",gap,flush=True)


def nospare_price(q,r,dq,dr,coef,direct,length=40):
    code=[0,1,1,0] if direct else [0,1,0,1]
    def value(x,y):
        A,B=reflected_columns(*x)[0],reflected_columns(*y)[0]
        W=reflected_turn(A,B,code)
        return thermal_sum(W,coef,length),np.trace(W)
    Z,t=value(q,r)
    K=8*length*coef[length]*math.cos(length*ALPHA)/(BETA*Z)
    gain=np.array([anchor,p**3]) if direct else np.array([p*p,p*p])
    expected=32*gain*(p**6+2*np.array([sum(q),sum(r)]))
    slopes=[]
    eps=1.e-20
    for velocity in np.eye(4):
        heat,first=value(q+1j*eps*velocity[:2],r+1j*eps*velocity[2:])
        close(first.imag/eps,expected[len(slopes)//2],"two-wire first trace")
        slopes.append(np.log(heat).imag/(eps*BETA))
    dots=np.asarray(slopes).reshape(2,2)
    close(dots/K,expected[:,None],"no extra spin clock, complete spectral derivative")
    mean=dots.sum()/2
    need(abs(mean/K)>1.,"two-wire active normalization")
    return (np.einsum("i,ij->j",dots[0],dq)+np.einsum("i,ij->j",dots[1],dr))/mean,mean,dots/mean


def nospare_test():
    two_wire_word()
    coef=thermal_coefficients(96)[0]
    for q in (np.zeros(2),np.array([.00045,-.00013])):
        for flag in (True,False):
            got,amp,dots=nospare_price(q,q,np.eye(2),-np.eye(2),coef,flag)
            close(got,p*p if flag else 0.,"survival of the relative source without a spare coordinate")
            print("controller on the two genuine record wires, parity",flag,"weights",dots[:,0].tolist(),
                  "relative coefficient",got[0],"full gain",amp,flush=True)



def no_spare_lift(info,weights,base_coef):
    """The right lift for the nonsingular two-wire implementation.
    No rescaling of the observable scalar matter fields."""
    from types import FunctionType
    eta=1/24
    rates=math.sqrt(1/9-eta**2)+np.array([eta,-eta])
    field=FunctionType(scene.field.__code__,dict(scene.field.__globals__,slope=rates))
    t0=1.21
    coef=thermal_coefficients(96)[0]
    def M(v,m):
        return endpoint_mean(v)+m*(v-endpoint_mean(v))
    def sample(x):
        return M(field(t0+np.einsum("ni,i->n",x,scene.P[0])),1/p**2)
    val=field(t0)[0]
    dx=scene.P[0,:,None]*(field(t0+1j*scene.tiny).imag/scene.tiny)
    close(M(M(val,1/p**2),p**2),val,"right lift uses actual inverse of the terminal map")
    close(M(registration_euler(val,dx).sum(axis=0),p**2),0.,"two independent scalar waves")
    need(abs(rates[0]-rates[1])>.08,"observable relative scalar is present")
    wrong=endpoint_mean(registration_euler(endpoint_mean(val),endpoint_mean(dx)).sum(axis=0))
    need(np.max(abs(wrong[16:64]))>.01,"loss of the relative link equation")
    errors=[]
    for width in (128,256,512,1024):
        h=1/width
        z1,q,_=source(h,sample,info,weights,base_coef,separate=True)
        z2,r,_=source(h,lambda x:exchange_endpoints(sample(x)),info,weights,base_coef,separate=True)
        s,amp,_=nospare_price(q,r,z1,exchange_endpoints(z2),coef,True)
        b,amp2,_=nospare_price(q,r,z1,exchange_endpoints(z2),coef,False)
        er=[np.sum(abs(s[scene.rows])),np.sum(abs(s[16:64]))]
        errors.append(er)
        reference=wrong.copy()
        reference[16:64]/=h
        jac=scene.derivative(scene.calibrated(h*val[16:64].reshape(8,6),True),True)
        e2=abs(b-scene.pull(reference,jac))
        # Convert the angular response back to the very same omega units
        # as the continuum lower bound. The chart is not an isometry.
        recovered=np.linalg.solve(jac.swapaxes(1,2),h*b[16:64].reshape(8,6,1)).ravel()
        discrepancy=np.max(abs(recovered-wrong[16:64]))
        need(discrepancy < np.max(abs(wrong[16:64]))/8,
             "wrong link residual quantitatively separated in the native omega units")
        print("two-wire inverse lift",width,"gains",amp,amp2,"74 errors",er,
              "wrong residual in omega",np.max(abs(recovered)),"predicted",np.max(abs(wrong[16:64])),
              "omega error",discrepancy,"angular residual times h",np.max(abs(b[16:64]))*h,
              "error to its own wrong equations",np.max(e2),flush=True)
    ratio=np.asarray(errors[:-1])/np.asarray(errors[1:])
    need(np.all(ratio>(3.4,1.75)) and np.all(ratio<(4.5,2.3)),"all equations of the physical inverse lift")
    need(np.max(abs(s[:16]))<.0003 and np.max(abs(recovered))>.01 and np.max(e2)<.03 and discrepancy<.0001,
         "original two-field solution survives only with the nonsingular connection")


def slot_columns(x,y):
    """The same compulsory flip in W, with a possible internal control.
    The tag and the old measure bit are different coordinates.
    """
    from scipy.linalg import block_diag
    G=np.array([[a,-p],[p,a]])
    F=np.eye(2)[::-1]
    I=np.eye(4)
    unit=np.eye(8)[0]
    tag=np.kron(G,I)
    port=np.kron(G,np.eye(8))
    def transfer(i):
        v=i/(2*p**3*a*p)
        b=np.sqrt(1-v*v)
        return np.array([[v,-b],[b,v]])
    A=block_diag(I,product(block_diag(transfer(x),transfer(y)),np.kron(G,np.eye(2))))
    B=block_diag(I,np.kron(G@F,np.eye(2)))
    X=np.kron(np.eye(2),np.kron(F,np.eye(2)))
    sign=block_diag(-I,I)
    Z=np.eye(8)-2*np.outer(unit,unit)
    axes=[]
    out=[]
    for i,K in enumerate((X,np.eye(8))):
        W=product(tag.T,B,K,A,tag)
        C=product(W.T,sign,W)
        c=C[:,0]
        axes.append(c)
        close(c[0],-p**6-2*(y+(-1)**i*x),"one changed sign in the combined question")
        D=product(Z,C,Z,C)
        N=product(port.T,block_diag(np.eye(8),D),port)
        out.append(N)
    close(axes[0]@axes[1],5*p**6,"both real planes at the controller, all work outputs")
    return out


def slot_gain(q,coef,mode,n=1,length=40):
    def price(arg):
        U=reflected_turn(*slot_columns(*arg),mode,n)
        return thermal_sum(U,coef,length),np.trace(U)
    weight=np.array([anchor,p**3,p**3,anchor])
    rho=np.dot(1-2*np.asarray(mode),weight)/(4*p*p)
    target=64*p*p*np.array([2*q[0]+rho*(p**6+2*q[1]),p**6+2*q[1]+2*rho*q[0]])
    Z,_=price(q)
    K=8*length*coef[length]*math.cos(length*ALPHA)/(BETA*Z)
    slopes=[]
    for v in np.eye(2):
        h=1.e-20
        value,first=price(q+1j*h*v)
        close(first.imag/h,target[len(slopes)],"asymmetric sign of the old address under the spectral trace")
        slopes.append(np.log(value).imag/(h*BETA))
    close(np.array(slopes)/K,target,"full logarithm of the two-wire single-slot operator")
    return np.array(slopes),K


def optimal_routing():
    """Exact lower bound with all 24 affine intermediate codes for r,s.
    Deleting gold rotations gives the necessary permutation. Extra G cost
    is bounded below by support growth of the inverse on a blank input.
    """
    from itertools import permutations, product as binary
    from collections import deque
    dist={(4,2,1):0}
    tasks=deque(dist)
    while tasks:
        w=tasks.popleft()
        for i in range(3):
            for k in (8,)+w[:i]+w[i+1:]:
                v=w[:i]+(w[i]^k,)+w[i+1:]
                if v not in dist:
                    dist[v]=dist[w]+1
                    tasks.append(v)
    need(len(dist)==1344,"every affine three-bit permutation included")
    lower=[]
    for x,y in permutations((1,2,3),2):
        def decode(i,b,c):
            u=int(i in (x,x^y))
            v=int(i in (y,x^y))
            return 4*u+2*v+8*((u*b+v*c)%2)
        for b,c in binary((0,1),repeat=2):
            head=(x+8*b,y+8*c,4)
            tail=(1,decode(2,b,c)^9,decode(1,b,c)^9)
            steps=2+dist[head]+dist[tail]
            if head==(9,10,4):
                need(steps==10 and dist[tail]==3,"attained length for passage with fresh controls equal to one")
            lower.append(steps)
    need(len(lower)==24 and min(lower)==10,"shortest physical transfer, including the two decoders")
    # The gate alphabet on arbitrary work labels. While z and r are
    # fixed to one there are exactly three single-letter implementations.
    accepted=[]
    for n in (4,7):
        names=np.arange(2**n)
        fresh=names[names%4==3]
        hits=[]
        for t in range(n):
            for u in range(-1,n):
                if u==t:
                    continue
                y=fresh^(1<<t) if u<0 else fresh^(((fresh>>u)&1)<<t)
                if np.all(y==fresh^4):
                    hits.append((t,u))
        need(hits==[(2,-1),(2,0),(2,1)],"all one-letter substitutions, all input work names")
        accepted.append(hits)
    return len(lower),len(accepted[0])


def slot_test():
    from scipy.linalg import block_diag
    num,slots=optimal_routing()
    I=np.eye(64)
    ids=np.arange(64)
    z,tag,ell,r,s=32,16,8,2,1
    def toggle(i,j=None):
        return I[ids^i] if j is None else I[ids^np.where(ids&j,i,0)]
    def gold(i):
        return a*I+p*np.where((ids&i)[:,None],1.,-1.)*I[ids^i]
    dec=[toggle(r),gold(r),toggle(s),gold(s)]
    before=dec+[toggle(z,s),toggle(s,z),toggle(z,s)]
    after=[toggle(r,s),toggle(s,z),toggle(z,s)]
    G=np.array([[a,-p],[p,a]])
    fresh=np.kron(np.eye(16),np.kron(G[:,:1],G[:,:1]))
    F=np.eye(2)[::-1]
    I4,I8=np.eye(4),np.eye(8)
    # Completely off-shell real angle pair, no injected price or target slope.
    angles=(1.29,1.96)
    D=block_diag(*(np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]]) for t in angles))
    arg=2*p**3*a*p*np.cos(angles)
    A=block_diag(I4,product(D,np.kron(G,np.eye(2))))
    B=block_diag(I4,np.kron(G@F,np.eye(2)))
    Z=I8-2*np.outer(I8[0],I8[0])
    def work(V):
        return np.kron(np.kron(np.eye(2),V),np.eye(4))
    def branch(V):
        return block_diag(np.kron(I8,np.eye(4)),np.kron(V,np.eye(4)))
    def by_status(V):
        # In the middle, s is the genuine status wire.
        J=product(toggle(z,s),toggle(s,z),toggle(z,s))
        return product(J,branch(V),J)
    def walk(k):
        W=[gold(tag),work(A),k,work(B),gold(tag).T]
        C=W+[by_status(block_diag(-I4,I4))]+[x.T for x in W[::-1]]
        steps=before+[gold(s)]+(C+[by_status(Z)])*2+[gold(s).T]+after
        M=I
        history=[]
        for i,H in enumerate(steps):
            M=product(H,M)
            history.append(product(M,fresh))
            if len(before)-1<=i<len(steps)-len(after):
                close(history[-1][(ids&z==0)|(ids&r==0)],0.,"work gets both old controls, status on the second record only")
        close(product(M.T,M),I,"every column including occupied inputs")
        return M,np.stack(history)
    first,second=slot_columns(*arg)
    close(first,reflected_columns(*arg)[0],"same old C, same N, no relabeling of external matter")
    good,prefix=walk(toggle(ell))
    close(good,reflected_turn(first,second,[0]*4),"actual passage around both old signs")
    for wire,code in ((r,[0,0,1,1]),(z,[0,1,0,1])):
        other,w=walk(toggle(ell,wire))
        close(w,prefix,"all prepared substeps in the same implementation of the old question")
        close(other,reflected_turn(first,second,code),"change in a single slot, no new branch or storage")
    _,empty=walk(I)
    need(np.linalg.norm(empty[-1]-prefix[-1])>.1,"omission really changes the prepared question")
    need(np.linalg.norm(other-good)>1.,"occupied executions really differ")
    print("direct physical transfer, codes",num,"minimum 10, indispensable slot",slots,
          "old work, all prepared prefixes agree, omission gap",np.linalg.norm(empty[-1]-prefix[-1]),flush=True)
    coeff=thermal_coefficients(96)[0]
    for n in (1,2):
        L=40+6*(n-1)
        for q in (np.zeros(2),np.array([.00051,-.00038])):
            ref=reflected_turn(*slot_columns(*q),[0]*4,n)
            for bits,rho in (([0]*4,1.),([0,1,0,1],0.),([0,0,1,1],0.),([0,1,1,0],p*p)):
                test=reflected_turn(*slot_columns(*q),bits,n)
                v,K=slot_gain(q,coeff,bits,n,L)
                first_gap=-64*p*p*(1-rho)*q[0]*(p**6+2*q[1])
                close(np.trace(test)-np.trace(ref),first_gap,"complete first spectral gap from the two record wires")
                if q[0]==0:
                    close(v[0]/v[1],rho,"whole cost at a shared old field, active gain on the other field")
                    weight=0. if rho==1. else ((4*p**6 if rho==0 else -8*p**6) if n%2 else
                                               (8*p**4 if rho==0 else 8*anchor*p**3))
                    exact=-4*(1-5*p**6)*(1+5*p**6-4*p**12)*weight
                    close(np.trace(product(test,test))-np.trace(product(ref,ref)),exact,
                          "difference of second harmonics even when the first harmonics coincide",2.e-10)
                    print("old X slot",L,bits,"full gains",v.tolist(),"first scale",K,"second gap",exact,flush=True)


def slot_field_test(info,weights,base_coef):
    """No timer change or additional probe. Opposite compact variations
    of the same terminal coordinate on a flat profile separate both prices.
    """
    def data(t,sign=1.):
        y=flat_false_data(np.asarray(t))
        y[:,64],y[:,65]=y[:,65].copy(),0.
        y[:,66]=-sign/8
        return y
    val=data(0.)[0]
    dx=np.eye(4)[0,:,None]*(data(1j*scene.tiny).imag/scene.tiny)
    cont=registration_euler(val,dx)
    close(cont[1],0.,"flat single-wave solution on the retained branch")
    close(cont[0,66],-.75,"lost raw equation has a fixed nonzero limit")
    def sample(x):
        return data(x[:,0])
    coef=thermal_coefficients(96)[0]
    for width in (128,256,512,1024):
        h=1/width
        split,q,original=source(h,sample,info,weights,base_coef,separate=True)
        orthogonal_field(q,split,original,width,coef,True)
        if width==128:
            other,negative,_=source(h,lambda x:data(x[:,0],-1),info,weights,base_coef,separate=True)
            close(negative[0]/q[0],-1.,"opposite real terminal data switch the sign")
            close(other[0,66],split[0,66],"same derivative on both actual old fields")
        need(q[0]>0. and abs(q[1])<1.e-30,"true positive first contribution, other field absent")
        # q is much smaller than machine precision. Enforce evenness
        # before evaluating the relative derivatives at this scale.
        bit=2*q[0]/(p**6+2*q[1])
        drops=-64*p*p*q[0]*(p**6+2*q[1])
        branches=[0,1,0,1]
        gains,K=slot_gain(q,coef,branches)
        mean=gains[1]*(1+bit)/2
        close(gains/mean,2*np.array([bit,1])/(1+bit),"full spectral map up to machine errors and the controlled tail")
        actual=np.einsum("a,ai->i",gains/mean,split)
        lead=2*(bit*split[0]+split[1])/(1+bit)
        close(actual,lead,"all 74 slot variations before eliminating any row",3.e-10)
        need(abs(original[66])>.74 and np.max(abs(lead))<1.e-10,"opposite field systems on the true control program")
        # log Z differences cannot be obtained by direct subtraction.
        # K from the second clock uses exactly its Z. Higher terms are
        # controlled by Sk12 with a safe lower bound on |cos(L theta)|.
        L=40
        tail=8*len(slot_columns(*q)[0])*4*3**L*(BETA/(22*L))**L
        if width == 128:
            opposite=-64*p*p*negative[0]*(p**6+2*negative[1])
            need(K*opposite>0. and tail<opposite*1.e-10,"the unmodified branch wins on the other genuine field")
        need(tail<abs(drops)*1.e-10 and K*drops<0,"strict full-price preference and reverse on the opposed terminal input")
        print("same slot actual field",width,"q0",q[0],"t1 difference",drops,
              "higher gap bound",tail,"dB first",K*drops,
              "original y0",original[66],"74 leading max",np.max(abs(lead)),
              "74 direct max",np.max(abs(actual)),flush=True)



def reuse_gap():
    """Only two consecutive final statuses. The n-th one is still
    encoded on the next-to-last pair. No intervention halfway through.
    """
    c=p**12
    alpha=a*p
    omega=2*c-1+2j*math.sqrt(c*(1-c))
    U=np.array([[p+p*p*omega,alpha*(omega-1)],[alpha*(omega-1),p*p+p*omega]])
    z1=4*p**3*(1-c)
    loss=z1*(1-((5*p**6-c)/(1-c))**2)
    det2=4*p**3*c*(1-c)
    close(np.imag(U[0].conj()*U[1])**2,det2,"uniform final two-outcome variance")
    v=np.array([p,p*p])
    mass=v@abs(U[:,0])**2
    T=U**2
    radius=np.linalg.norm(product(T,T),ord=1)
    need(radius<1,"no coherent phase lock upon repeating the common question")
    lower=loss*p**2*det2
    need(lower>.0009,"uniform discrimination by an old public frequency")
    print("two statuses fresh",z1,"guaranteed decrease",lower,"long-tape decrease",.5*loss*mass,
          "two-step norm",radius,flush=True)
    A,B=slot_columns(0.,0.)
    start=np.eye(16)[0]
    for n in range(1,5):
        start=np.kron(start,np.kron([a,p],[a,p]))
        if n==1:
            continue
        Tn=np.linalg.matrix_power(T,n-1)
        gap=.5*loss*(mass-np.sum(np.einsum("ij,j->i",Tn,v*T[:,0])).real)
        need(gap>=lower,"one universal degree of separation")
        if n==4:
            # Higher orders use the two-state contraction only.
            break
        for code in ([0]*4,[0,0,1,1],[0,1,0,1]):
            turn=reflected_turn(A,B,code,n)
            psi=start
            for _ in range(n+1):
                psi=np.einsum("ij,j->i",turn,psi)
            ids=np.arange(len(psi))
            # After cyclic shift the newest pair is last.
            last=ids//(len(psi)//2)
            one_before=1-(ids//4)%2
            observed=np.sum(psi[one_before!=last]**2)
            close(observed,z1-gap*int(any(code)),"charged trajectory measured only at the end")
            print("one old change, no mid-course measurement",n,code,observed,"drop",z1-observed,flush=True)


def effects_test():
    """Old terminal status as an effect, not the unitary for writing.
    Compare it on all incoming names and on the actual initial vector.
    """
    from scipy.sparse import csr_matrix
    N,M=slot_columns(0.,0.)
    k=len(N)
    d=k//2
    c=p**12
    jump=4*p**3*(1-c)
    f=np.kron([a,p],[a,p])[:,None]
    init=np.kron(np.eye(k)[:,0],f[:,0])
    H=np.diag([0.]*d+[1.]*d)
    F=product(N.T,H,N)
    A=product(N.T,np.kron(np.eye(2),np.ones((d,d)))*F,N)
    def final(steps,front,code,verify=False):
        u=csr_matrix(reflected_turn(N,M,code,1+steps))
        path=front
        for _ in range(steps):
            path=u@path
        ids=np.arange(u.shape[0])
        one=ids>=len(ids)//2
        select=((ids%4)==3*(1-one.astype(int))) if verify else one
        z=select[:,None]*path
        for _ in range(steps):
            z=u.T@z
        return z
    old=np.eye(4*k)
    front=np.kron(np.eye(k),np.kron(f,np.eye(4)))
    extra=np.kron(np.eye(k),np.kron(np.kron(f,f),np.eye(4)))
    first=np.kron(F,np.eye(4))
    second=np.kron(A,np.eye(4))
    near=(5*p**6-c)/(1-c)
    for code in ([0]*4,[0,1,0,1],[0,0,1,1]):
        turn=reflected_turn(N,M,code)
        ok=final(0,old,code,True)
        # Apply the actual current turn, not a bare output measurement.
        ok=product(turn.T,ok,turn)
        close(np.trace(ok),k,"only one fourth of the total width is a correct output")
        close(product(front.T,final(1,front,code,True)),old,"with a new pair all inputs yield correct copies")
        read=product(turn.T,np.kron(H,np.eye(4)),turn)
        close(final(1,front,code),product(front,first),"one more blank implements the old one-step comparison")
        defect=np.linalg.norm((read-first)[:4*d,:4*d],ord=2)
        close(defect,jump*math.sqrt(1-near**2)*int(any(code)),
              "an all-input status check sees the wrong physical gate")
        full=final(2,extra,code)
        close(product(extra.T,full),second,"exact central compression with two new real letters per tape")
        leak=full-product(extra,second)
        close(product(leak.T,leak),second-product(second,second),"loss for an old effect on every name")
        lost=np.linalg.norm(np.einsum("ij,j->i",leak,init))
        close(lost**2,jump*(1-jump),"the very same prepared state excludes naturality")
        true_effect=product(turn.T,read,turn)
        close(product(true_effect,true_effect),true_effect,"any closed response is a projection")
        need(np.linalg.norm(true_effect-second,ord=2)>=1-jump-2.e-12,"even compression fails on a full paid level")
        print("old post-read",code,"copy rank ratio",np.trace(ok)/len(ok),"one-step discrepancy",defect,
              "two-step compression gap",np.linalg.norm(true_effect-second,ord=2),
              "leak on actual old vector",lost,"minimum square gap",jump*(1-jump),flush=True)
    # Work and two bits. Verify a basis of compatible old observables,
    # including a coherent alignment of all old labels at a fixed status.
    unit=np.eye(k)
    for i in range(k):
        for j in range(k):
            if i//d!=j//d:
                continue
            Q=np.outer(unit[i],unit[j])
            turn=reflected_turn(N,M,[0]*4)
            close(product(turn.T,np.kron(Q,np.eye(4)),turn),np.kron(product(N.T,Q,N),np.eye(4)),
                  "all conditional old matrix units are preserved on every input")
    # When the writer follows the field without another use on memory,
    # saturation of the overlap on both status rows forces a fixed writer.
    D,E=slot_columns(.0017,-.00032)
    overlap=np.diag(product(N,D.T)).reshape(2,d).sum(axis=1)
    need(np.min(overlap)>d-4.,"positive overlap of corresponding status rows")
    base=reflected_turn(N,M,[0]*4)
    changed=reflected_turn(D,E,[0]*4)
    # This invisible real rotation fixes both writing columns but fails
    # the relative-product identity, even though old tests are unchanged.
    R=np.eye(4)
    R[1:3,1:3]=[[a,-p],[p,a]]
    post=np.kron(np.eye(k),R)
    extra_change=product(post,changed)
    close(product(extra_change,np.kron(np.eye(k),f)),product(changed,np.kron(np.eye(k),f)),
          "postrotation preserves the exact fresh columns")
    for b in (changed,extra_change):
        diff=np.sum((base-b)**2)-4*np.sum((N-D)**2)
        expect=0. if b is changed else overlap.sum()*np.sum((R-np.eye(4))**2)
        close(diff,expect,"identity with both full program overlaps")
        print("same field call",b is changed,"excess square distance",diff,flush=True)
    # Recover both residual two-bit matrices without running or
    # synthesizing an inverse of a separately supplied work program.
    g=np.array([[a,-p],[p,a]])
    add=np.kron(g,g)
    for b in (0,1):
        z=1-b
        clock=product(extra_change,np.kron(np.eye(k),add))
        col=[]
        seed=np.zeros((4*k,1))
        seed[4*z*d+3*b]=1
        for i in range(4):
            change=np.kron(np.eye(k),np.eye(4)[np.arange(4)^i])
            measured=product(clock,change,clock.T,seed).reshape(k,4)
            close(np.delete(measured,z*d,axis=0),0.,"no accidental work-dependent address in the reconstructed writer")
            col.append(measured[z*d])
        recovered=np.stack(col,axis=1)
        close(recovered,product(R,np.eye(4)[np.arange(4)^(3*b)]),
              "all occupied columns from conjugating shifts of the current pair")
    # The entire old status-conditioned set of questions is unchanged
    # even for the disturbed extra postrotation. Its gain need not be.
    moved=reflected_turn(D,E,[0,1,0,1])
    ray=np.array([1.])
    while len(ray)<d:
        ray=np.kron(ray,[a,p])
    tests=[np.outer(v,v) for v in (*np.eye(d),ray)]
    gaps=[]
    for candidate in (changed,extra_change,moved):
        discrepancy=0.
        for status in np.eye(2):
            for proj in tests:
                P=np.kron(np.outer(status,status),proj)
                delta=product(candidate.T,np.kron(P,np.eye(4)),candidate)-np.kron(product(D.T,P,D),np.eye(4))
                discrepancy=max(discrepancy,np.max(abs(delta)))
        gaps.append(discrepancy)
    close(gaps[:2],0.,"both work tests pass, even for data-dependent extra charging")
    need(gaps[2]>.2,"occupied control ruled out by the two old work readings")
    print("old names plus golden ray, good, extra, wrong",gaps,flush=True)
    # A single coherent status superposition cannot meet the same
    # comparison on all paid inputs. The two traces of the square differ.
    v=np.array([a,p])
    read=np.kron(np.outer(v,v),np.eye(d))
    diag=read*np.kron(np.eye(2),np.ones((d,d)))
    close(np.sum(read**2)-np.sum(diag**2),d*2*p**3,"exact missing status coherence")


def exchange_endpoints(v):
    """Swap just the two four-vectors supplied to the last column.
    The links, both orientations, field labels and clock stay put.
    """
    return np.concatenate((v[..., :66], v[..., 70:74], v[..., 66:70]), axis=-1)


def endpoint_mean(v):
    return .5*(v+exchange_endpoints(v))


def exchange_price(q,r,dq,dr,coef,length=40,direct=False):
    """One log partition function on the full regular Q8 carrier.
    Each directional variation moves BOTH controlled blocks, including
    the noncommuting off-plane terms. q and r are contribution pairs.
    """
    def data(i,j):
        A = reflected_columns(*i)[0]
        B = reflected_columns(*j)[0]
        parts=return_sectors(A,B,direct)
        return np.sum([rotor_heat(x,y,bool(i),coef,length) for i,(x,y) in enumerate(parts)],axis=0)
    Z,t1 = data(q,r)
    if not direct:
        Zswap,ts = data(r,q)
        close([Zswap/Z,ts],[1.,t1],"switch all branches on the full paid pair")
    K=8*length*coef[length]*math.cos(length*ALPHA)/(BETA*Z)
    expected = 4*32*anchor*np.array([p**6+2*sum(q),p**6+2*sum(r)])
    if direct:
        expected[:]=[2*expected[0],0.]
    slopes=[]
    eps=1.e-21
    for tangent in np.eye(4):
        heat,first=data(q+1j*eps*tangent[:2],r+1j*eps*tangent[2:])
        slopes.append(np.log(heat).imag/(eps*BETA))
        close(first.imag/eps,expected[int(tangent[2:].sum())],"two equally weighted measures on each address")
    dots=np.asarray(slopes).reshape(2,2)
    close(dots/K,expected[:,None],"whole partition, both older names, no sector-conditional logarithm")
    mean=dots.sum()/2
    need(abs(mean/K) > 1., "nonzero actual common gain including central multiplicity")
    return (np.einsum("i,ij->j",dots[0],dq)+np.einsum("i,ij->j",dots[1],dr))/mean,mean,dots/mean


def exchanged_field_test(state,gradient,info,weights,base_coef):
    from types import FunctionType
    coef=thermal_coefficients(96)[0]
    equal=FunctionType(scene.field.__code__,dict(scene.field.__globals__,slope=np.array([1.,1.])/3))
    def opposite(t):
        y = flat_false_data(t)
        y[:,64] = -y[:,65]
        return y
    def curved(t):
        t = np.atleast_1d(t)
        y = equal(t)
        # Non-harmonic relative scalar on a solution for the mean.
        rel=.27*t+.31*t*t
        y[:,64:66]=a*np.tanh((np.log(t)[:,None]/3+rel[:,None]*np.array([1.,-1.]))/4)
        return y
    for name,profile,t0 in (("free",None,0.),("flat",opposite,0.),("curved",curved,1.21)):
        if profile is None:
            val,dval=state,gradient
            def sample(q):
                return state+product(q,gradient)
        else:
            u = np.eye(4)[0] if name=="flat" else scene.P[0]
            val=profile(t0)[0]
            dval=u[:,None]*(profile(t0+1j*scene.tiny).imag/scene.tiny)
            def sample(q):
                return profile(t0+np.einsum("ni,i->n",q,u))
        eq=registration_euler(val,dval).sum(axis=0)
        eq2=registration_euler(exchange_endpoints(val),exchange_endpoints(dval)).sum(axis=0)
        target=(eq+exchange_endpoints(eq2))/2
        projected=endpoint_mean(registration_euler(endpoint_mean(val),endpoint_mean(dval)).sum(axis=0))
        close(target,projected,"affine scalar columns, independent continuum variation then pullback")
        if profile is not None:
            close(target,0.,"projected continuum equations with unrestricted relative scalar")
            need(np.max(abs(eq[66:])) > .1,"the two unaveraged equations disagree")
        else:
            need(np.min(abs(target))>1.e-9,"74 independent rows tested before removing the four linear dependencies")
        if name=="flat":
            close(eq[[66,70]],[.75,-.75],"genuine loss of relative scalar wave")
        errors=[]
        widths=(128,256,512,1024) if name=="curved" else (128,256,512)
        if name=="flat":
            widths+=(8192,)
        for width in widths:
            h=1/width
            z1,q,ref=source(h,sample,info,weights,base_coef,separate=True)
            orthogonal_field(q,z1,ref,width,coef)
            if profile is None:
                z2,r,_=source(h,lambda xy:exchange_endpoints(sample(xy)),info,weights,base_coef,separate=True)
            else:
                close(val,exchange_endpoints(val),"full center, both old field end columns agree")
                z2,r=z1,q
            got,amp,ratio=exchange_price(q,r,z1,exchange_endpoints(z2),coef)
            correct,gain2,ratio2=exchange_price(q,r,z1,exchange_endpoints(z2),coef,direct=True)
            spareless,amp0,r0=nospare_price(q,r,z1,exchange_endpoints(z2),coef,False)
            close(spareless,got,"loss of the same relative equation with no spare spin",4.e-10)
            preserved,amp1,r1=nospare_price(q,r,z1,exchange_endpoints(z2),coef,True)
            if profile is not None:
                close(r1[:,0],[(1+p**2)/2,(1-p**2)/2],"nonzero relative source on the same old transfer")
                close(r0,.5,"zero relative source on the same old transfer")
                close(amp1/amp0,1.,"one common actual scale on the two-wire apparatus")
                close(preserved,endpoint_mean(ref)+p*p*(ref-endpoint_mean(ref)),
                      "two-wire normal law with an invertible internal scale",5.e-10)
                need(np.max(abs(preserved[66:]))>.05,"nonzero rejection in the true y units")
                print("no spare register",name,width,"common full gain",amp1,
                      "separate y responses",preserved[[66,70]].tolist(),"max after address loss",np.max(abs(spareless)),flush=True)
            close(correct,ref,"ordering A retains all original equations to thermal accuracy",4.e-10)
            close(ratio2,[[1.,1.],[0.,0.]],"order A coefficient before the bounded tail")
            if profile is not None:
                close(gain2/amp,1.,"one actual normalization at the common center")
                close(ratio,.5,"equal full response of both address pairs at fixed point")
                close(got,endpoint_mean(ref),"exact projection of all 74 rows at any h",4.e-10)
            if name=="free" and width==128:
                zmean,rmean,_=source(h,lambda xy:endpoint_mean(sample(xy)),info,weights,base_coef,separate=True)
                close((q+r)/2,rmean,"actual simultaneous mean before taking any log",1.e-27)
                close((z1+exchange_endpoints(z2))/2,endpoint_mean(zmean),"actual independent probes on the two labelings",3.e-10)
            if name=="flat":
                relative_endpoint_read(q,z1,h,weights,info)
            ref74=target.copy()
            ref74[16:64]/=h
            jac=scene.derivative(scene.calibrated(h*val[16:64].reshape(8,6),True),True)
            diff=abs(got-scene.pull(ref74,jac))
            errors.append([diff[scene.rows].sum(),diff[16:64].sum()])
            print("affine endpoint exchange",name,width,"common gain",amp,
                  "directions 66/70",ref[[66,70]].tolist(),"74 errors nodes/angles",errors[-1],
                  "full max",np.max(abs(got)),flush=True)
        if name=="flat":
            ratios = np.array(errors[:-1])/np.array(errors[1:])
            gaps=np.array(widths[1:])/np.array(widths[:-1])
            close(ratios/np.column_stack((gaps**2,gaps)),1.,"first-order angular and second-order node residuals",.05)
            need(np.max(abs(got))<.0004 and min(abs(ref[[66,70]]))>.74,"the lost independent equation")
        else:
            ratio=np.array(errors[:-1])/np.array(errors[1:])
            need(np.all(ratio>(3.4,1.75)) and np.all(ratio<(4.5,2.3)),
                 "endpoint exchange, nodes and actual angle units")
        if name=="curved":
            need(np.max(abs(got[:16])) < .0003 and np.max(abs(ref[66:]))>.1,
                 "curved metric solution rejected by the unmodified scalar equations")


def relative_endpoint_read(q,split,h,weights,info):
    """An old affinely calibrated variation, not a contrast supplied
    by an external source. It changes the two time components oppositely.
    """
    count=4*sum(v for (n,_),v in weights.items() if n==2)
    # 1089 starts per measure in this replay. The leading bit is A.
    nstart=int(info[1][4])
    rho=(a*p)**((2*nstart-1).bit_length())
    dq=rho*scene.SLOPE*count*h*h*(split[:,66]-split[:,70])
    need(dq.sum()>0.,"old nonzero relative terminal trial")
    eps=1.e-19
    A=reflected_columns(*(q+1j*eps*dq))[0]
    B=reflected_columns(*(q-1j*eps*dq))[0]
    C=(p**6+2*sum(q))**2
    S=2*(1-p**12)*(1-C)-1
    # Start with an untouched pair, no measurement until after reuse.
    for orders,exp in (([A,B,B,A],1.),([A,B,A,B],p**3/S)):
        prob,_=delayed_read(orders)
        rows=prob.imag/eps
        close(rows[0]/sum(dq),4*p**3*S*4*(2*(anchor+sum(q))-1),
              "true magnitude, both ruler names, before dividing observations",1.e-11)
        close(rows[3]/rows[0],exp,"two final probabilities identify the physical law")
        print("old signed y[0] field trial",int(1/h),"dP100",rows[0],"dP111",rows[3],
              "ratio",rows[3]/rows[0],flush=True)


def two_readers(A, B):
    """Two actual status operations, with the same nonempty physical return.
    The only difference is an interchange of two work blocks on the still
    unvisited inputs of the SECOND comparison. No conjugation of the data.
    """
    from scipy.linalg import block_diag
    d=len(A)
    k=2*d
    units=np.eye(4)
    g=np.array([[a,-p],[p,a]])
    x=np.eye(2)[::-1]
    dec=np.kron(g.T,product(x,g.T))
    port=np.kron(g,np.eye(d))
    T=np.kron(np.eye(k),dec)
    J=np.kron(np.eye(k),dec[1,:,None])
    K=block_diag(np.kron(np.eye(d),np.kron(x,np.eye(2))),
                 np.kron(np.eye(d),np.kron(np.eye(2),x)))
    P0=np.diag([1.,0.,0.,1.])
    P1=np.eye(4)-P0
    def reading(first,second):
        F=product(port.T,block_diag(first,second),port)
        return np.kron(F,P1)+np.kron(np.kron(np.eye(2),A),P0)
    front=reading(A,B)
    opposite=reading(B,A)
    y=product(front,T)
    Z=product(K,y)
    U=product(y.T,Z)
    V=product(T.T,opposite.T,Z)
    N=product(port.T,block_diag(np.eye(d),product(A,B)),port)
    # An actual old record, on all incoming work and prior histories.
    recorded=np.vstack([np.kron(N[:d],units[:,3:]),np.kron(N[d:],units[:,:1])])
    actual=product(T.T,recorded)
    for R in (front,opposite):
        close(product(R.T,Z,J),recorded,"identical literal bb before the outgoing golden frame")
    for E in (U,V):
        close(product(E,J),actual,"same retained work and both records, on every fresh input")
        close(product(E.T,E),np.eye(len(E)),"whole orthogonality, including the other three names")
    close(product(J.T,actual),0.,"physical empty and recorded sheets are orthogonal")
    close(product(U,U),np.eye(len(U)),"first implementation is an involution")
    return U,V,J,actual,N


def read_trial(q0,q1):
    from scipy.linalg import block_diag
    g=np.array([[a,-p],[p,a]])
    x=np.eye(2)[::-1]
    def transfer(q):
        c=q/(2*p**3*a*p)
        s=np.sqrt(1-c*c)
        return np.array([[c,-s],[s,c]])
    old=product(np.kron(product(x,g),np.eye(2)),block_diag(transfer(q0),transfer(q1)),np.kron(g,np.eye(2)))
    frame=np.kron(g,np.eye(4))
    W=product(frame.T,block_diag(np.eye(4),old),frame)
    J=np.eye(8)-2*np.diag([1.]+[0.]*7)
    C=product(W.T,block_diag(-np.eye(4),np.eye(4)),W)
    result=two_readers(product(J,C,J),C)
    close(result[-1],reflected_columns(q0,q1)[0],"one actual order comparison including the old reference")
    return result


def full_read_word():
    """Literal certificate including switches, 2 reinitialization frames,
    coherent return from the second cell and charges of all arrows.
    Within a stage adjacent tuples denote simultaneous disjoint gates.
    """
    z,i,l,r,s=16,8,4,2,1
    ids=np.arange(32)
    eye=np.eye(32)
    def X(t):
        return (0,t)
    def CX(m,t):
        return (m,t)
    def G(t):
        return (-1,t)
    def inverse(t):
        return [X(t),G(t),X(t)]
    def masked(pivot,inv,controlled=False):
        out=[]
        controls=(z,l,r) if controlled else (z,l)
        masks=range(1<<len(controls))
        for m in (masks if not inv else reversed(masks)):
            factors=[CX(ctl,i) for b,ctl in enumerate(controls) if m&(1<<b)]
            plus=(bin(m&pivot).count('1')%2==0) != inv
            Y,Z=CX(s,i),CX(s,l)
            if plus:
                Y,Z=Z,Y
            out+=factors+[Z]+inverse(i)+[Z,Y,G(i),Y]+factors[::-1]
        return out
    def pulse(pivot):
        return ([G(z),CX(r,s)]+masked(pivot,False)+[X(i)]
                +masked(pivot,True)+[CX(r,s)]+inverse(z))
    def conditional_pulse(pivot):
        # On r=0 the activation of the status z is always at z=1.
        # On r=1 we can use either the same rule or the opposite.
        return ([G(z),CX(r,s)]+masked(3,False,True)+masked(4+pivot,False,True)+[X(i)]
                +masked(4+pivot,True,True)+masked(3,True,True)+[CX(r,s)]+inverse(z))
    decode=inverse(r)+[X(s),G(s)]
    encode=[G(r),X(s),G(s)]
    write=[CX(z,s),CX(s,z),CX(s,r),CX(z,r),(CX(s,z),X(r))]
    def matrix(op):
        if type(op[0]) is tuple:
            need({t for t in op[0] if t>0}.isdisjoint(set(op[1])),"independent simultaneous operations")
            return product(*[matrix(gate) for gate in op])
        m,t=op
        if m==-1:
            return a*eye+p*np.where((ids&t)[:,None],1.,-1.)*eye[ids^t]
        if m:
            return eye[ids^((ids&m)!=0)*t]
        return eye[ids^t]
    g=np.array([[a,-p],[p,a]])
    f=np.kron(g[:,:1],g[:,:1])
    blank=np.kron(np.eye(8),f)
    parity=np.array([bin(j).count("1")%2 for j in range(64)])
    def all_steps(other):
        seq=decode+pulse(1)+write+pulse(0 if other else 1)+encode
        state=eye
        now=parity
        old=[]
        arrows=0
        gross=0
        for t,op in enumerate(seq):
            A=matrix(op)
            state=product(A,state)
            current=product(state,blank)
            old.append(current)
            # The environment is itself a compulsory G at each phase.
            full=np.kron(g,A)
            row,col=np.nonzero(full)
            k=np.rint(2*np.log(abs(full[row,col]))/math.log(p)).astype(int)
            close(abs(full[row,col]),p**(.5*k),"squared amplitudes give the integer exponents")
            nxt=np.zeros(64,dtype=int)
            nxt[row]=(k+now[col])%2
            twice=k+4+now[col]+nxt[row]
            need(not np.any(twice%2),"odd half-cost detected on a physical edge")
            gross+=int(twice.sum()//2)
            arrows+=len(row)
            now=nxt
            if t+1==len(decode)+len(pulse(1))+2:
                close(current[ids&z==0],0.,"during transmission z is a constant, the result is on s")
        close(now,parity,"color closes on the actual odd clock")
        return state,np.stack(old),len(seq),arrows,gross
    U,old,L,count,cost=all_steps(False)
    V,new,L1,num,total=all_steps(True)
    close((L,count,cost),(L1,num,total),"same duration and full work")
    close(old,new,"identical amplitudes on all prepared prefixes")
    close((L,count,cost),(187,29056,102112),"literal three-wire schedule")
    A=np.kron(np.eye(2)[::-1],np.eye(2))
    R=np.eye(4)
    R[::2,::2]=np.linalg.matrix_power(g,8)
    B=product(R.T,A,R)
    test,second,J,record,N=two_readers(A,B)
    close(U,test,"full first schedule, all 32 columns")
    close(V,second,"full second schedule, all 32 columns")
    sign=np.eye(4)-2*np.diag([1.,0.,0.,0.])
    W=np.kron(np.linalg.matrix_power(g,4),np.eye(2))
    C=product(W.T,np.diag([-1.,-1.,1.,1.]),W)
    q=math.cos(4*ALPHA)**2
    c=(1-2*q)**2
    close(product(A,B),product(sign,C,sign,C),"same comparison of two signs as in Sk8")
    Q=product(V,V)
    compare=product(J.T,Q,J)
    close(np.sum(compare[4:,0]**2),16*p**3*c*(1-c),"one old status after two uses distinguishes the devices")
    close(product(U,record),J,"true inverse on every retained name")
    need(np.linalg.norm(compare-np.eye(8))>1,"opposite readout detected on the retained record")
    sequential_read_word(matrix,decode,pulse,write,encode,U,V,q)
    both=R.copy()
    both[::2,::2]=np.linalg.matrix_power(g,16)
    a0,a1,_,_,_=two_readers(A,product(both.T,A,both))
    sequential_read_word(matrix,decode,conditional_pulse,write,encode,a0,a1,math.cos(8*ALPHA)**2,True)
    # Verify costs far below double precision by scaled bounds on the
    # nonconstant spectral coefficients. No subtraction of two heats.
    j=2*L
    v=math.cos(j*ALPHA)
    need(v<-.55,"strict minimum on the parity-exchanging class")
    gap=np.trace(Q)-len(U)
    close(gap,-32*(1-c),"quadratic spectral change")
    ntime=2*L*len(U)
    logterm=j*math.log10(BETA/22)-math.lgamma(j+1)/math.log(10.)
    logs=[logterm+math.log10(8*L*abs(v*gap)*b*t/(BETA*h*ntime))
          for b,h,t in ((13*math.exp(-BETA),425,.99),(33,359,1.01))]
    tail=math.log10(16.)+j*math.log10(BETA/(22*j))-math.log10(abs(v))
    need(tail< -1000 and logs[0]<logs[1]<-1000,"relative error bound includes every higher harmonic")
    print("orthogonal empty name, literal",L,"arrows",count,"gross",cost,"modes",425*ntime,
          "q",q,"t2 difference",gap,"cos",v,"log10 price gap enclosed by",logs,
          "after reuse",np.sum(compare[4:,0]**2),flush=True)


def physical_orthogonal():
    """One terminal readout on a growing record and all hidden actions.
    Arithmetic at modest lengths uses the whole trace. At the literal
    length, compare in units of the first nonzero Fourier coefficient.
    """
    g=np.array([[a,-p],[p,a]])
    x=np.eye(2)[::-1]
    U,V,J,W,N=read_trial(0.,0.)
    d=len(N)//2
    k=len(U)
    eye=np.eye(k)
    c=p**12
    restore=product(V,W)
    close(np.sum(restore[k//2:,0]**2),16*p**3*c*(1-c),"real return on single retained status")
    close(product(U,W),J,"on the other order every incoming name is returned")
    close(product(U.T,U),eye,"involution is a full orthogonal word")
    # All simultaneous variations of a single whole work block, including
    # arbitrary mixing of clear and charged columns.
    P=product(J,J.T)
    hidden=eye-P
    sq=eye
    for power in range(1,12):
        sq=product(sq,U)
        close(sq-sq.T,0.,"all skew directions vanish for this entire harmonic")
        close(np.trace(sq),k*(1-power%2),"whole harmonics of the stationary branch")
    # A conjugation supported only on the initial record realizes the new
    # experiment on every old input. It also acts on the unvisited columns.
    # The same construction works without any symmetry of an extension.
    u0,v0,_,other,newN=read_trial(.002,-.00037)
    R=product(N.T,newN)
    O=hidden+product(J,R.T,J.T)
    close(product(O.T,O),eye,"supported change of old frame")
    close(product(O,W),W,"all delivered records stay fixed")
    for base,changed in ((U,u0),(V,v0)):
        tilted=product(O,base,O.T)
        close(product(tilted,J),other,"all fresh columns after moving the field")
        close(product(tilted.T,changed,J),J,"discrepancy is a hidden variation")
        close(np.trace(product(tilted,tilted)),np.trace(product(base,base)),"same second moment")
    # General no-trace statement has a finite rank obstruction on each step.
    for basis in (W, np.vstack([np.kron(N[:d],np.eye(4)[:,3:]),np.kron(N[d:],np.eye(4)[:,:1])])):
        whole=[]
        for b in range(4):
            dec=np.kron(g.T,product(x,g.T)) if basis is W else np.eye(4)
            shift=product(dec.T,np.eye(4)[np.arange(4)^b],dec)
            whole.append(product(np.kron(np.eye(2*d),shift),basis))
        R=np.hstack(whole)
        close(product(R.T,R),eye,"the four ranges are orthogonal on every old name")
        close(product(R,R.T),eye,"no missing basis direction")
    close(product(U.T,product(W,W.T),U),P,"exact factor four between the two trace normalizations")
    # Genuine finite prefixes. At every extension a new physical pair is
    # appended at the end. Choose the whole earlier unitary as the first
    # controlled operation. Its action on the two flag values is exact.
    dec=np.kron(g.T,product(x,g.T))
    odd=product(dec.T,np.diag([0.,1.,1.,0.]),dec)
    f=dec[1,:,None]
    for forward,previous in ((U,U),(V,V),(V,U),(U,V)):
        size=len(N)
        E=np.eye(len(U))
        charge=np.kron(previous,odd)+np.kron(E,np.eye(4)-odd)
        lifted=forward.reshape(size,4,size,4)
        base=np.einsum("abcd,ij->aibcjd",lifted,np.eye(4)).reshape(4*k,4*k)
        dual=product(charge.T,base,charge)
        newcols=product(dual,np.kron(E,f))
        expected=product(np.einsum("abc,ij->aibcj",W.reshape(size,4,size),np.eye(4)).reshape(4*k,k),
                         previous)
        close(newcols,expected,"retain earlier history and append exactly the same new output")
        close(np.trace(product(dual,dual)),4*np.trace(product(forward,forward)),
              "true new multiplicity, including the unoccupied half")
        if forward is U:
            close(product(dual,dual),np.eye(4*k),"involution on a longer paid prefix")
    # Absolute price and first variation. Do not allow a roundoff error in
    # the identically absent odd harmonics to stand in for a real response.
    coef=thermal_coefficients(96)[0]
    duration=19
    def price(Z0):
        return thermal_sum(product(Z0,Z0),coef,2*duration)/2
    eps=1.e-18
    def calc(q):
        x,y=q
        _,v,J,_,n=read_trial(x,y)
        cost=price(v).real
        K=8*duration*coef[2*duration]*math.cos(2*duration*ALPHA)/(BETA*cost)
        direction=128*(2*(anchor+x+y)-1)
        run=eye
        for power in (1,2,3,4,5,6):
            run=product(run,v)
            moment=np.trace(run)
            val=2*(1-2*(anchor+x+y))**2-1
            expected=0. if power%2 else 8*(d-2+2*math.cos((power//2)*math.acos(val)))
            close(moment,expected,"exact even powers give all the angle dependence")
        for step in np.eye(2):
            a1,b1,_,_,n1=read_trial(*(np.array(q)+1j*eps*step))
            one=np.log(price(a1)).imag/(BETA*eps*K)
            two=np.log(price(b1)).imag/(BETA*eps*K)
            close([one,two],[0.,direction],"normalized absolute derivative, all harmonics included")
            dn=n1.imag/eps
            generator=product(J,dn.T,n,J.T)
            close(generator+generator.T,0.,"physical field in an internal frame")
            delta=b1.imag/eps
            remainder=delta-(product(generator,v)-product(v,generator))
            close(product(remainder,J),0.,"residual variation leaves all verified answers intact")
            close(product(v.T,remainder)+product(remainder.T,v),0.,"tangent on the entire paid space")
            close(2*np.trace(product(v,remainder)),direction,"internal work coincides with the lost field response")
        return K*direction,cost
    gain,cost=calc((0.,0.))
    calc((.0013,-.00047))
    print("second harmonic on the physical question","q",anchor,"representative length",duration,
          "full gains 0 and",gain,"thermal Z",cost,"next status gap",16*p**3*c*(1-c),flush=True)
    full_read_word()
    return gain



def orthogonal_field(q,split,reference,width,coef,show=False):
    """Insert both actual signed sums in the same apparatus.
    Both calculations are compared in the nonzero scale of the second
    apparatus. The zero price derivative is never used as a divisor.
    """
    eps=1.e-18
    def derivative(U):
        Z=thermal_sum(product(U,U),coef,38)/2
        return np.log(Z).imag/(BETA*eps)
    def pair(step):
        u,v,_,_,_=read_trial(*(q+1j*eps*step))
        return derivative(u),derivative(v)
    zero,two=np.asarray([pair(step) for step in np.eye(2)]).T
    nonzero=np.mean(two)
    need(nonzero>0.,"true normalization on the second apparatus at representative duration 19")
    close(two/nonzero,[1.,1.],"one spectral coefficient for both actual questions")
    close(zero/nonzero,[0.,0.],"a stationary readout with no field source")
    out=np.einsum("a,ai->i",two/nonzero,split)
    stationary=np.einsum("a,ai->i",zero/nonzero,split)
    close(out,reference,"full second harmonic price recovers all 74 rows",8.e-10)
    close(stationary,0.,"independent vanishing of all 74 rows, no division by zero",8.e-10)
    if show:
        need(abs(out[66])>.74,"a lost term has nonzero size in the true scale")
        print("orthogonal blank, physical probes",width,"second raw weight",nonzero,
              "first maximum in common units",np.max(abs(stationary)),
              "second y[0] row",out[66],"errors",np.max(abs(out-reference)),flush=True)


def orthogonal_record_bases(k=8):
    """One old status and two empty/distinguishable wires, active and
    complementary. Only the last two starts have the same length.
    """
    g=np.array([[a,-p],[p,a]])
    v,w=g[:,:1],g[:,1:]
    base=np.eye(k)
    H=np.diag([1.]*(k//2)+[0.]*(k//2))
    f,beta,gamma,eta=[np.kron(base,np.kron(i,j)) for (i,j) in ((v,v),(w,v),(v,w),(w,w))]
    Y=product(beta,H)+product(gamma,base-H)
    other=product(gamma,H)+product(beta,base-H)
    return f,beta,gamma,eta,Y,other,H


def renewal_reading(u,minus,turn,lengths,protected=False,probe=True):
    """Use the actual column lengths of the three incoming stages.
    In particular no full-sized clock is substituted at the short stages.
    """
    k=len(turn)//4
    f,b,g,e,y,r,h=orthogonal_record_bases(k)
    E=np.eye(k)
    n=product(y.T,turn,f)
    no=product(y.T,turn.T,f)
    tail=product(r.T,turn.T,e)
    S=product(n,tail.T)
    first=product(n,no.T)
    if protected:
        close(first,E,'same true return on every old reported name')
    expected=(product(y,n,f.T)+product(r,n,e.T)+
              product(f,no.T,y.T)+product(e,tail.T,r.T))
    close(turn,expected,"all four work columns with both comparison words")
    if not minus:
        close(S,E,"the complete first schedule makes an exact reflection")
    a0,a1,a2=lengths
    if probe:
        P=np.column_stack((f,b,g,e))
        T=product(P.T,turn,P)
        D=np.diag(np.repeat(u**np.asarray([a0,a1,a2,a2]),k))
        from scipy.linalg import det
        left=det(np.eye(4*k)-product(T,D))
        right=1.
        for length,j,pair in ((a0,h,first),(a2,E-h,S)):
            shift=u**a1*j+u**a2*(E-j)
            right*=det(E-u**length*product(shift,pair))
        close(left,right,"whole delay determinant, both outputs and every paid work direction",1.e-9)
        if protected:
            from scipy.linalg import solve
            u0=u**a0
            view=product(n.T,u**a1*h+u**a2*(E-h),n)
            old=solve(E-u0*view,E)
            full=solve(np.eye(4*k)-product(T,D),np.eye(4*k))[:k,:k]
            close(old,full,"entire coherent old return series for both completions")
            close(product(turn,y),product(f,n.T),"occupied centered return is still exact")
        # Direct derivative for a fresh-preserving change on one unused
        # edge with different return times. + is not internally stationary
        # if this change is allowed on the staggered clock.
        if not minus:
            front=r[:,k//2:k//2+1]
            rear=product(e,n.T)[:,k//2:k//2+1]
            K=product(rear,front.T)-product(front,rear.T)
            close(product(K,f),0.,"hidden variation is internal")
            close(product(K,y),0.,"also preserves the whole earlier return")
            A=product(g,g.T)+product(e,e.T)
            close(np.trace(product(A,turn,K)),-1.,"first hidden response on unequal durations")
    return S


def sequential_read_word(matrix,decode,pulse,write,encode,U,V,q,protected=False):
    """Literal G1--6 with two separate births, old reversible name
    relabeling and its real inverse. No identity at the seam.
    """
    from scipy.linalg import block_diag
    f,beta,gamma,eta,y,other,H=orthogonal_record_bases()
    g=np.array([[a,-p],[p,a]])
    v,w=g[:,:1],g[:,1:]
    e=np.eye(8)
    active=np.eye(32)
    O=matrix(((0,8),(0,4)))
    O0=O[::4,::4]
    frame=matrix((0,4))
    if protected:
        V=product(U,product(y,y.T))+product(V,active-product(y,y.T))
    V=product(frame,V,frame)
    U=product(frame,U,frame)
    sign=e[:4,:4]-2*np.diag([1.,0.,0.,0.])
    W=np.kron(np.linalg.matrix_power(g.T,8 if protected else 4),np.eye(2))
    C=product(W.T,np.diag([-1.,-1.,1.,1.]),W)
    expected=product(np.kron(g.T,e[:4,:4]),block_diag(e[:4,:4],product(sign,C,sign,C)),np.kron(g,e[:4,:4]))
    close(product(y.T,O,U,O,f),expected,"actual reflected W on original address, opposite angle")
    j1,j2=np.kron(e,v),np.kron(np.eye(16),v)
    d1,d2=np.kron(e,w),np.kron(np.eye(16),w)
    s1=matrix((decode[0],pulse(3)[0]))
    middle=s1[::2,::2]
    close(np.kron(middle,np.eye(2)),s1,"no operation on an unborn cell")
    # On the last starting space use the same orthonormal convention as
    # the other two paths. This changes no direction, start, price or time.
    b2=product(s1,O,np.column_stack((gamma,eta)))
    close(product(b2,b2.T),product(d2,d2.T),"every last detail and no first detail")
    def run(minus):
        seq=[O0,j1,middle,j2]+[matrix(op) for op in (
            decode[1:]+pulse(3)[1:]+write[:-1]+list(write[-1])+
            pulse(2 if minus else 3)+[((0,8),(0,4))]+encode)]
        L=len(seq)
        lengths=L,L-2,L-4
        close(lengths,[735,733,731] if protected else [191,189,187],"actual three lengths")
        # Resolving the real final G against the passive return v* and
        # w w* avoids making the analytically zero overlaps into new edges.
        last=[np.kron(np.kron(e,v.T),np.eye(2)[:1]),
              np.kron(np.kron(e,product(w,w.T)),np.eye(2)[:1]),
              np.kron(np.eye(16),product(w,np.eye(2)[1:]))]
        for block,exact in zip((f.T,product(d1,d1.T,j2.T),product(d2,d2.T)), last):
            close(product(block,seq[-1]),exact,"actual last step and canonical G3 with both complements")
        seam=np.vstack(last)
        close(product(seam.T,seam),active,"no discarded column")
        # The old labels are flipped together before and after comparison.
        root=[bin(b).count("1")%2 for b in range(16)]
        colors=[np.array(root)]
        arrows,gross,entries=0,0,0
        state=e
        prefixes=[]
        for t,op in enumerate(seq):
            entries+=op.shape[1]
            for dst,gate in ([(t+1,op)] if t+1<L else zip([0,2,4],last)):
                full=np.kron(g,gate)
                row,col=np.nonzero(full)
                power=np.rint(2*np.log(abs(full[row,col]))/math.log(p)).astype(int)
                close(abs(full[row,col]),p**(.5*power),"literal positive exponents on every orientation")
                now=colors[t][col]
                target=now^(power%2)
                nxt=np.full(len(full),-1)
                nxt[row]=target
                need(np.all(nxt[row]==target) and np.all(nxt>=0),"valid color at every incoming address")
                if dst<len(colors):
                    close(colors[dst][row],target,"all three old and new seams paid at %d to %d, expected %s got %s" % (t,dst,colors[dst][:16],nxt[:16]))
                else:
                    colors.append(nxt)
                twice=4+now+nxt[row]+power
                need(not np.any(twice%2),"integer work on the same two births")
                gross+=int(twice.sum()//2)
                arrows+=len(row)
            state=product(op,state)
            if t+1==2:
                state=np.column_stack((state,product(d1,O0)))
            if t+1==4:
                state=np.column_stack((state,b2))
            prefixes.append(state[:,:8].copy())
        P=np.column_stack((f,beta,gamma,eta))
        reference=product(O,V if minus else U,O)
        close(state,product(reference,P),"same actual old comparison on all three lengths")
        close(product(state.T,state),np.eye(32),"all stages included, square terminal matrix")
        close(product(y.T,state[:,:8]),product(y.T,reference,f),"direct registration")
        close(product(f.T,state[:,:8]),0.,"the root really is absent at the first return")
        close(entries,8*sum((L,L-2,2*(L-4))),"dimension of actual history")
        S=renewal_reading(.998+.003j,minus,reference,lengths,protected)
        first=2*lengths[2]
        H2=product(gamma,gamma.T)+product(eta,eta.T)
        term=lengths[2]*np.trace(product(H2,reference,H2,reference))
        close(term/first,np.trace(product(H,S)),"shortest real trace, all other lengths excluded")
        c=(1-2*q)**2
        close(term/first,4-4*(1-c) if minus else 4,"real absolute first moment")
        return prefixes,(arrows,gross,entries),term,lengths
    left,cost,t0,lengths=run(False)
    right,price,t1,_=run(True)
    for x,z in zip(left,right):
        close(x,z,"same work on every literal prefix from the same installation")
    close(price,cost,"two genuine births paid equally")
    sequential_price_gap(lengths,cost[-1],t1-t0,q)
    print("G3 orthogonal blank","all old returns protected",protected,"lengths",lengths,"arrows, gross, work",cost,
          "modes",850*cost[-1],"first changed trace",2*lengths[-1],t1-t0,flush=True)



def sequential_price_gap(lengths,weight,delta,q):
    s=lengths[-1]
    j=2*s
    c=(1-2*q)**2
    close(delta/j,-4*(1-c),"true delayed trace difference in dimension-free units")
    theta=math.cos(j*ALPHA)
    chi=BETA/22.
    need(abs(theta)>.55 and abs(math.cos(s*ALPHA))>.46,"true two phase factors")
    # At j+1 no return. Nuclear norm of the difference of the
    # two scattering matrices is at most 8 (four real directions).
    # Sum the full positive majorant starting at j+2.
    r=chi/j
    err=8*r*r*((j+2)/(1-r)+r/(1-r)**2)/abs(theta*delta)
    need(err<2.e-7,"higher returns cannot cancel on the actual two calendars")
    # The same test for the earlier internal variation (s rather than 2s).
    r=chi/s
    internal=2*r*r*((s+2)/(1-r)+r/(1-r)**2)/(s*abs(math.cos(s*ALPHA)))
    need(internal<2.e-6,"a nonzero hidden equation on the genuine growing clock")
    logterm=j*math.log10(chi)-math.lgamma(j+1)/math.log(10.)
    logs=[logterm+math.log10(8*abs(theta*delta)*b*t/(BETA*h*2*weight))
          for b,h,t in ((13*math.exp(-BETA),425,.99),(33,359,1.01))]
    print("G3 price change",j,"sign",int(np.sign(theta*delta)),
          "log10 absolute value enclosed by",logs,"relative bounds price and hidden",err,internal,flush=True)


def protected_read(q0,q1):
    """The prepared input and every occupied old return are protected.
    Only the complement of the reached component moves.
    """
    first,alternate,J,issued,n=read_trial(q0,q1)
    f,b,g,e,y,r,h=orthogonal_record_bases(len(n))
    P=product(f,f.T)+product(y,y.T)
    Q=np.eye(len(P))-P
    last=product(first,P)+product(alternate,Q)
    close(product(last,f),issued,"actual common physical issuance")
    close(product(last,issued),f,"actual physical recovery from the same pair")
    close(product(last,P),product(P,first),"the complete accessible component agrees")
    close(product(last.T,last),np.eye(len(last)),"the whole system is orthogonal")
    return first,last,n


def delay_series(scatters,lengths,coef):
    """Independent renewal sum for the whole price at moderate
    representative durations. All terms through the precision of the
    positive recurrence, in work units before division by the weight.
    """
    dim=len(scatters[0])
    h=orthogonal_record_bases(dim)[-1]
    L,r1,r2=lengths
    E=np.eye(dim)
    size=dim*(L+r1+2*r2)
    v=(359+2*coef[0])*2*size
    for length,j,S in ((L,h,scatters[0]),(r2,E-h,scatters[1])):
        legs={r1+length:product(j,S),r2+length:product(E-j,S)}
        word={0:E}
        for k in range(1,(len(coef)-1)//min(legs)+1):
            new={}
            for old,A in word.items():
                for delay,B in legs.items():
                    t=old+delay
                    if t<len(coef):
                        new[t]=new.get(t,0.)+product(A,B)
            for t,A in new.items():
                v+=8*coef[t]*math.cos(t*ALPHA)*np.trace(A)*t/k
            word=new
    return v


def protected_slope(q,coef,all_directions=False):
    # At these moderate durations a direct power comparison of the
    # entire clock is possible. Do not use a zero derivative to calibrate.
    eps=1.e-18
    lens=23,21,19
    dim=16
    f,b,g,e,y,r,h=orthogonal_record_bases(dim)
    eye=np.eye(dim)
    P=np.column_stack((f,b,g,e))
    a0,a1,a2=lens
    m=2*a2
    def compute(point,testing):
        first,other,n=protected_read(*point)
        S=renewal_reading(.981+.021j,True,other,lens,True,probe=testing)
        out=[]
        # The first scatterer on the live component is exactly I for
        # either rule. The original and the reversed spectral terms are
        # both evaluated in the same units.
        for Y,T in ((eye,first),(S,other)):
            Z=delay_series((eye,Y),lens,coef)
            out.append(Z)
            if testing:
                order=np.repeat([a0,a1,a2,a2],dim)
                M=product(P.T,T,P)
                # Eliminate each shift along the true clock independently.
                C=np.zeros((len(coef),4*dim,4*dim),dtype=T.dtype)
                C[0]=np.eye(4*dim)
                check=(359+2*coef[0])*2*sum(order)
                for j in range(1,len(coef)):
                    for step in lens:
                        if step>j:
                            continue
                        match=order==step
                        C[j]+=product(M[:,match],C[j-step,match,:])
                    moment=np.sum(order*np.diag(C[j]))
                    check+=8*coef[j]*math.cos(j*ALPHA)*moment
                    if j==m:
                        short=dim/2-4*(1-(1-2*(anchor+sum(point)))**2) if Y is S else dim/2
                        close(moment/j,short,"first full moment by actual path lengths")
                close(Z/check,1.,"whole delayed heat by two unrelated recurrences")
        return np.array(out)
    if all_directions:
        base=compute(q,True)
        close(base[0]/base[1],1.,"unresolved unscaled price at this precision")
    raw=np.asarray([np.log(compute(q+1j*eps*u,False)).imag/(BETA*eps)
                    for u in np.eye(2)]).T
    gain=np.mean(raw[1])
    need(gain>0.,"nonzero common physical response of the hidden component")
    close(raw/gain,[[0.,0.],[1.,1.]],"the entire response arises outside the old return")
    if all_directions:
        scaled=gain*BETA*base[1]/(8*m*coef[m]*math.cos(m*ALPHA))
        leading=16*(2*(anchor+sum(q))-1)
        need(abs(scaled/leading-1)<1.e-4,"all returns versus the first delayed term")
        print("G3 protected field, representative",lens,"absolute Z",base[1],
              "raw weights",raw.tolist(),"scaled",scaled,"first",leading,flush=True)
    return raw,gain


def paired_links(d):
    """Frames for the three symmetric columns and the one antisymmetric
    column of a paid pair of records. Used for analysis, not for preparation.
    """
    g=np.array([[a,-p],[p,a]])
    flip=np.eye(2)[::-1]
    Q=np.kron(g.T,g.T)
    x=np.kron(flip,flip)
    j=np.eye(4)
    skew=(j[:,1:2]-j[:,2:3])/math.sqrt(2.)
    sym=np.column_stack((j[:,0],(j[:,1]+j[:,2])/math.sqrt(2.),j[:,3]))
    units=np.eye(2*d)
    return Q,x,np.kron(units,skew),np.kron(units,sym)


def paired_receipt_letters(d,N,controlled,physical=True,old_word=None,allow_detail=False):
    """The status is on s at comparison. Exactly one instruction differs.
    No old address, work or status is assumed diagonal in the comparison.
    """
    k=8*d
    z,t,l,r,s=4*d,2*d,d,2,1
    I=np.eye(k)
    ids=np.arange(k)
    def gate(op):
        control,target=op
        if control==-1:
            return a*I+p*np.where(ids&target,1.,-1.)[:,None]*I[ids^target]
        if control:
            return I[ids^np.where(ids&control,target,0)]
        return I[ids^target]
    def rev(t):
        return [(0,t),(-1,t),(0,t)]
    # Pair r is decoded with one reversal, s is decoded without one.
    before=[(0,r),(-1,r)]+rev(s)+[(s,z),(z,s),(s,z)]
    if old_word is None:
        labels=(ids&~(z|s))//4+(ids&s)*(z//4)
        left=N[labels[:,None],labels[None,:]]*((ids[:,None]&(z|r))==(ids[None,:]&(z|r)))
        middle=[left]
    else:
        middle=[gate(a) for a in old_word]
    slot=(r,z) if controlled else (0,z)
    code=[(z,r),slot,(0,r)]
    frame=[(-1,t),(-1,l),(t,l)] if physical else []
    undo=[(t,l)]+rev(l)+rev(t) if physical else []
    # In the odd sector this rotates status by +2 theta, or -2 theta
    # when the old ruler address is one. On agreeing bits it is I.
    half=[(l,s),(r,s)]+rev(s)+[(r,s),(r,l),(-1,s),(r,l),(l,s)]
    inv=[(l,s),(r,l)]+rev(s)+[(r,l),(r,s),(-1,s),(r,s),(l,s)]
    tail=[(z,r),(s,z),(z,s),(s,z)]
    after=code+frame+half+[(s,z)]+inv+undo+tail
    word=[gate(op) for op in before]+middle+[gate(op) for op in after]
    hit=len(before)+len(middle)+1
    B,X,anti,sym=paired_links(d)
    state=I
    all_actual=[]
    for i,G in enumerate(word):
        state=product(G,state)
        all_actual.append(product(state,sym))
        if i+1==len(word)-2:
            g=np.array([[a,-p],[p,a]])
            fresh=np.kron(np.eye(2*d),np.kron(g[:,0:1],g[:,0:1]))
            current=product(state,fresh)
            close(current[ids&z==0],0.,"old z is constant just before its restoration from s")
    if allow_detail:
        return state,np.stack(all_actual),hit,word
    return state


def paired_receipt(N,J,controlled):
    """Direct whole matrix: the plus sign corresponds to the single X.
    Every symmetric name carries exactly the book program (Sk10)."""
    from scipy.linalg import block_diag
    d=len(N)//2
    B,X,anti,sym=paired_links(d)
    W=product(block_diag(np.kron(np.eye(d),X),np.eye(4*d)),np.kron(N,B))
    G=np.array([[a,-p],[p,a]])
    Z=np.diag([-1.,1.])
    # e=1 for i=0. G^{-4(-1)^e} is the status reflection axis change.
    R=sum(np.kron(product(np.linalg.matrix_power(G,k),Z),j) for k,j in zip((4,-4),J))
    factor=-1 if controlled else 1
    A=factor*product(R,N)
    P=product(sym,sym.T)
    M=product(W,P)+product(anti,A,anti.T)
    close(product(W,sym),product(M,sym),"identical return on every symmetric input")
    close(product(M.T,M),np.eye(8*d),"complete orthogonal extension")
    close(product(M,anti),product(anti,A),"exact antisymmetric sector")
    return M


def twin_block(q0,q1,controlled,detail=False):
    old=paper_record(q0,q1,1,True,True)
    N,J=old[2],old[-2]
    M=paired_receipt(N,J,controlled)
    k=p**6
    c1=-k-2*(q0+q1)
    m=np.array([2*p**3,anchor])
    v=np.array([-2*q0,-k-2*q1])
    h=4*p*p-p**3
    factors=h+(-1 if controlled else 1)*np.cos(ALPHA*np.array([6.,-2.]))
    t1=4*p*8+np.dot(factors,-4*m+4*c1*v)
    # Traces of the two controlled status reflections vanish. The entire
    # constant 4p*d is the (three-dimensional) symmetric one.
    close(np.trace(M),t1,"singlet and symmetric terms of the full price")
    grad=-8*(c1*factors+np.dot(factors,v))
    if detail:
        return M,grad,N
    return M,grad


def exact_paid_bit_laws(ops,marks,n,values,hit,controlled):
    """Independent replay with signed amplitudes in Z[a]. No reduction
    until after the sum over all interfering paths and the Born square.
    Only one earlier mark is made in each of the nontrivial trials."""
    size=len(ops[0])
    m=3+2*n
    indicators=[np.arange(size)&(1<<j)!=0 for j in range(m)]
    def times_a(v):
        p0,p1,p2,p3=np.moveaxis(v,-1,0)
        return np.stack((p3,p0,p1-p3,p2),axis=-1)
    def squared(v):
        c0,c1,c2,c3=np.moveaxis(v,-1,0)
        c4=2*c1*c3+c2*c2
        c5=2*c2*c3
        c6=c3*c3
        return np.stack((c0*c0+c4-c6,2*c0*c1+c5,
                         2*c0*c2+c1*c1-c4+2*c6,
                         2*(c0*c3+c1*c2)-c5),axis=-1)
    def advance(A,v):
        i,j=np.nonzero(A)
        if len(i)==size:
            need(np.all(A[i,j]==1.),"classical letters have their actual positive sign")
            return v[j]
        diag=np.arange(size)
        flip=j[i!=j]
        need(np.all(A[diag,diag]==a) and np.all(abs(A[diag,flip])==p),"same signed G")
        t=times_a(v)
        return t+np.sign(A[diag,flip]).astype(int)[:,None,None]*times_a(t[flip])
    def reduce(v):
        # a^3 = 1 after reduction in F4, a^2 = p.
        c=np.asarray(v%2,dtype=np.uint8)
        return c[...,0]^c[...,3]^(2*c[...,1])^(3*c[...,2])
    def toss(v):
        sq=squared(v)
        total=reduce(sq.sum(axis=0))
        y=reduce(np.stack([sq[s].sum(axis=0) for s in indicators]))
        table=np.array([[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]],dtype=np.uint8)
        return y[:,0],y[:,1:]^table[y[:,0,None],total[None,1:]]
    # The one actual all-zero old address and the n prepared vv.
    q=np.zeros((size,m+1,4),dtype=object)
    v=np.array([1,0,0,0],dtype=object)
    for k in range(4*n+1):
        for j in range(4**n):
            if 2*n+bin(j).count("1")==k:
                q[j,0]=v
        v=times_a(v)
    for gate in ops*n:
        q=advance(gate,q)
    if hit is not None:
        v=q[:,:1]
        for gate in ops[:2]:
            v=advance(gate,v)
        mass=np.zeros(4,dtype=object)
        for ans in (0,1):
            w=v.copy()
            w[indicators[1]!=ans]=0
            for gate in ops[2:hit+1]:
                w=advance(gate,w)
            mass+=squared(w[indicators[4]!=ans,0]).sum(axis=0)
        need(mass.tolist()==([0,0,0,0] if controlled else [-2,0,4,0]),
             "literal signed Z[a] probabilities are zero or 2 p^3")
    for t,gate in enumerate(ops*n):
        for k,(j,i) in enumerate(marks):
            if t==j:
                mask=indicators[i]
                q[mask,k+1]=q[mask,0]
        q=advance(gate,q)
    for k,pair in enumerate(values):
        x,V=toss(q)
        need(np.array_equal(x,pair[0]) and np.array_equal(V,pair[1]),
             "complete signed amplitudes give the same later one-bit tests")
        if k<len(ops):
            q=advance(ops[k],q)
    need(squared(q[:,0]).sum(axis=0).tolist()==[1,0,0,0],"signed final old mass exactly one")


# The input is one literal run and its actual consecutive powers. A trial
# may retain ONE earlier bit. Never condition on a chosen archive column.
# Work with the reduction of the amplitudes themselves, agree on both
# branches of a measurement, and infer each letter from the outputs only.
def paid_readback(ops,hit,controlled,reference,n=1):
    """F4 images of the one-bit laws and two-time joint probabilities.
    0, 1, a, p are encoded as 0, 1, 2, 3. Input gates are used in
    generating observations, never as constraints on the decoder."""
    mul=np.array([[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]],dtype=np.uint8)
    square=mul.diagonal()
    dim=len(reference)
    m=dim.bit_length()-1
    need(dim==2**(3+2*n),"three old wires, all actual pairs")
    ids=np.arange(dim)
    mask=(1<<np.arange(m))
    bits=((ids[None,:]&mask[:,None])!=0).astype(np.uint8)
    def reduce_matrix(A):
        v=np.abs(A)
        classes=[np.isclose(v,val,rtol=0,atol=1.e-14) for val in (0.,1.,a,p)]
        need(np.all(np.sum(classes,axis=0)==1),"literal golden instruction only")
        return np.argmax(classes,axis=0).astype(np.uint8)
    def advance(M,X):
        # Sum in characteristic two, before the final square.
        row,col=np.nonzero(M)
        result=np.zeros_like(X)
        np.bitwise_xor.at(result,row,mul[M[row,col,None],X[col]])
        return result
    def probabilities(X):
        return np.bitwise_xor.reduce(bits[:,:,None]*square[X][None,:,:],axis=1)
    def cov(X):
        z=probabilities(X)
        total=np.bitwise_xor.reduce(square[X],axis=0)
        need(total[0]==1,"the original unobserved input has unit weight")
        return z[:,0],z[:,1:] ^ mul[z[:,0,None],total[None,1:]]
    def pivots(arr):
        R=arr.copy()
        n=0
        out=[]
        for j in range(R.shape[1]):
            v=np.nonzero(R[n:,j])[0]
            if not len(v):
                continue
            i=n+int(v[0])
            R[[n,i]]=R[[i,n]]
            R[n]=mul[square[R[n,j]],R[n]]
            for i in range(R.shape[0]):
                if i!=n:
                    R[i]^=mul[R[i,j],R[n]]
            n+=1
            out.append(j)
            if n==R.shape[0]:
                break
        return out
    def decode(data):
        # No matrix or gate from the run is consulted here.
        recovered=[]
        for (x,V),(y,W) in zip(data,data[1:]):
            i=np.nonzero((x!=y)|np.any(V!=W,axis=1))[0]
            need(len(i)==1,"exactly one elementary target is visible")
            j=int(i[0])
            diff=V[j]^W[j]
            if np.any(diff):
                labels=np.nonzero(np.all(V==diff,axis=1))[0]
                need(len(labels)==1 and labels[0]!=j,"the earlier trials fix the control")
                k=int(labels[0])
                need(x[k]==(x[j]^y[j]),"control and data have the same observed increment")
                source=1<<k
            else:
                inc=int(x[j]^y[j])
                need(inc in (1,2),"the absolute increment identifies X or G")
                source=0 if inc==1 else -1
            recovered.append((source,1<<j))
        return recovered
    def matrix(tag):
        s,t=tag
        eye=np.eye(dim)
        if s==-1:
            return a*eye+p*np.where(ids&t,1.,-1.)[:,None]*eye[ids^t]
        return eye[ids^(np.where(ids&s,t,0) if s else t)]
    red=[reduce_matrix(gate) for gate in ops]
    # One old sharp head, n actual pairs. No external full-rank input.
    start=np.zeros((dim,1),dtype=np.uint8)
    init=np.ones(1,dtype=np.uint8)
    for _ in range(n):
        init=mul[init[:,None],np.array([3,1,1,2])[None,:]].reshape(-1)
    start[:len(init),0]=init
    X=start
    for _ in range(n):
        for M in red:
            X=advance(M,X)
    # Only after the first complete filling. Capture alternatives to
    # reading ONE wire at different earlier phases, never both at once.
    marks=[]
    for t,M in enumerate(red*n):
        for j in range(m):
            marks.append((t,j))
        X=np.column_stack((X,X[:,:1]*bits.T))
        X=advance(M,X)
    _,Q=cov(X)
    # Restrict to distinct earlier and later times (the current time
    # lies in the NEXT turn). Cancellations are performed on probabilities.
    selected=pivots(Q)
    need(len(selected)==m,"readings on the occupied pairs expose the entire actual writer")
    refs=[marks[j] for j in selected]
    need(len(pivots(Q[:,:m]))<m,"a comparison of completed copies alone misses paid directions")
    # All possible earlier marks and the later unmeasured boundary are
    # on the same physical overflow run.
    if hit is not None:
        need(np.all(Q[0,:m]==Q[1,:m]),"no independent disagreeing input at the old boundary")
    generated=[]
    for t,M in enumerate(red*n):
        if np.count_nonzero(M)==dim:
            continue
        anchor=next(j for j in range(m) if np.any(
            (bits[j,np.nonzero(M)[0]]^bits[j,np.nonzero(M)[1]])!=0))
        if t+1<len(ops)*n:
            v=Q[:,m*t+anchor]^Q[:,m*(t+1)+anchor]
            need(np.all(v<2) and np.any(v),"transported binary direction at the actual measured gate")
            generated.append(v)
    need(len(pivots(np.column_stack(generated)))==m,
         "the actual golden transitions alone generate the entire binary name space")
    # Keep only one untouched column and the raw joint events of the m
    # single-bit marks. The input at each trial is independently the same.
    X=X[:,[0]+[i+1 for i in selected]]
    values=[cov(X)]
    for M in red:
        X=advance(M,X)
        values.append(cov(X))
    exact_paid_bit_laws(ops,refs,n,values,hit,controlled)
    plan=decode(values)
    restored=np.eye(dim)
    for tag,gate in zip(plan,ops):
        A=matrix(tag)
        close(A,gate,"recovered literal paid letter at its true time")
        restored=product(A,restored)
    close(restored,reference,"all paid columns reconstructed without supplying any other old input")
    if hit is None:
        print("Sk10 exact readback",n,"pairs",len(ops),"letters, retained bit choices",refs,flush=True)
        return
    need(plan[hit]==((2 if controlled else 0),16),"the hidden decision recovered from old readings")
    # Direct real-amplitude verification of the short discriminator. Stop
    # at the two indicated instants of a repeat on the SAME occupied pair.
    G=np.array([[a,-p],[p,a]])
    y=np.zeros(dim)
    y[:4]=np.kron(G[:,0],G[:,0])
    y=product(restored,y[:,None])
    for gate in ops[:2]:
        y=product(gate,y)
    miss=0.
    total=0.
    for value in (0,1):
        r=y*(bits[1,:,None]==value)
        for gate in ops[2:hit+1]:
            r=product(gate,r)
        miss+=np.sum(r[bits[4]!=value]**2)
        total+=np.sum(r*r)
    close(total,1.,"keep both actual answers and all other wires")
    close(miss,0. if controlled else 2*p**3,"one occupied bit reveals the entire change")
    print("one earlier bit",len(ops),"marks (elapsed, wire)",refs,
          "whole plan recovered; gate",hit+1,plan[hit],"mismatch",miss,flush=True)



def original_readback(old_word,N,n):
    """The unmodified cyclic Book writer, including actual swaps.
    The active port has the same old four names and one status."""
    from scipy.linalg import block_diag
    width=4**n
    dim=8*width
    z=4*width
    index=np.arange(dim)
    eye=np.eye(dim)
    def rename(i):
        return i if i<=0 else (z if i==1 else i*width//4)
    labels=[(rename(c),rename(t)) for c,t in old_word]
    for bit in (2,1):
        labels.extend([(0,bit),(-1,bit),(0,bit),(0,z),(z,bit),(0,z)])
        for j in range(n-1):
            x=bit*4**j
            labels.extend([(x,4*x),(4*x,x),(x,4*x)])
    def elem(u,t):
        if u==-1:
            return a*eye+p*np.where(index&t,1.,-1.)[:,None]*eye[index^t]
        return eye[index^(np.where(index&u,t,0) if u else t)]
    # Direct Sk10 without the physical decomposition into instructions.
    B,F=paired_links(1)[:2]
    T=block_diag(np.kron(np.eye(4),product(F,B)),np.kron(np.eye(4),B))
    compact=product(T,np.kron(N,np.eye(4)))
    if n==1:
        matrix=compact
    else:
        # The pair immediately in use has the two least significant
        # bits. The old pairs keep their order through the shift.
        matrix=compact.reshape(8,4,8,4)
        matrix=np.einsum("aibj,kl->aikblj",matrix,np.eye(width//4)).reshape(dim,dim)
    ops=[elem(*spec) for spec in labels]
    need(len(ops)==100+12+6*(n-1),"unchanged two-tape duration")
    paid_readback(ops,None,None,matrix,n)


def twin_literal():
    """Physical Sk8 witness on a literal four-address world. Separate
    the two real questions at exactly equal q. All stages including G
    on both environmental ports are charged at every tick."""
    from scipy.linalg import block_diag
    G=np.array([[a,-p],[p,a]])
    t,l,s=8,4,1
    phi=4*ALPHA
    q=math.cos(phi)**4
    def inv(i):
        return [(0,i),(-1,i),(0,i)]
    def pulse(i,j):
        return [(-1,i),(j,i),(-1,i),(s,i)]+inv(i)+[(j,i)]+inv(i)+[(s,i)]
    J=[np.diag([0.,1.,0.,1.]),np.diag([1.,0.,1.,0.])]
    d=4
    f=np.kron(np.eye(8),np.kron(G[:,:1],G[:,:1]))
    _,_,anti,sym=paired_links(d)
    occupied_axes=[]
    def run(axis):
        other=t+l-axis
        pair=[axis,other,other,axis]*2
        word=[(-1,s)]+sum((pulse(i,t+l-i) for i in pair),[])+inv(s)
        def spin(axis):
            Q=np.eye(4)
            idx=[0,axis//4]
            Q[np.ix_(idx,idx)]=np.linalg.matrix_power(G,4)
            return Q
        U=product(spin(other),spin(axis))
        C=product(U.T,np.diag([-1.,1.,1.,-1.]),U)
        sign=np.diag([-1.,1.,1.,1.])
        D=product(sign,C,sign,C)
        close(C[0,0],1-2*q,"same literal q on both real comparisons")
        frame=np.kron(G,np.eye(4))
        N=product(frame.T,block_diag(np.eye(4),D),frame)
        compatible_literal(word,N,J,axis)
        sharp_literal(word,N,axis)
        occupied_axes.append((occupied_literal(word,N,axis),occupied_contact_literal(word,N,axis)))
        if axis==l:
            for n in (1,2):
                original_readback(word,N,n)
        out=[]
        for flag in (False,True):
            M,live,hit,ops=paired_receipt_letters(d,N,flag,False,word,True)
            expect=paired_receipt(N,J,flag)
            close(M,expect,"absolute letter comparison on all paid directions")
            paid_readback(ops,hit,flag,M)
            golden_gate_readback(ops,f[:,:1],hit,flag)
            literal_difference(M,flag,pair,axis)
            clocks=[]
            for b in range(1,5):
                clocks.append(product(M,sym if not clocks else clocks[-1]))
            old=product(sym,sym.T)
            close(product(M,old),product(old,M),"the prepared component is invariant")
            close(product(M,f),product(expect,f),"every work input with one actual pair")
            colors=np.array([bin(n).count("1")%2 for n in range(64)])
            start=colors.copy()
            hist=np.zeros(16,dtype=int)
            for op in ops:
                block=np.kron(G,op)
                row,col=np.nonzero(block)
                kp=np.rint(2*np.log(abs(block[row,col]))/math.log(p)).astype(int)
                close(abs(block[row,col]),p**(.5*kp),"integer exponents on this true letter")
                nxt=np.full(64,-1)
                nxt[row]=colors[col]^(kp%2)
                need(np.all(nxt>=0) and np.all((colors[col]^nxt[row])==kp%2),"both ports on every edge")
                twice=kp+4+colors[col]+nxt[row]
                need(not np.any(twice%2),"integer gross edge work")
                hist+=np.bincount(twice//2,minlength=len(hist))
                colors=nxt
            close(colors,start,"legal coloring of the clock seam")
            cost=(len(ops),int(sum(hist)),int(hist@np.arange(len(hist))))
            # No consecutive block can be deleted on this one old
            # preparation if its coherent returns are to be retained.
            # This does not assert a global shortest program.
            from scipy.spatial.distance import pdist
            cur=f[:,:1]
            for k in range(10):
                cur=np.column_stack((cur,product(M,cur[:,-1:])))
            turns=[cur]
            for gate in ops:
                turns.append(product(gate,turns[-1]))
            flat=np.array(turns).reshape(len(turns),-1)
            gap=np.min(pdist(flat,"chebyshev"))
            need(gap>.07,"a contiguous deletion changes a required end state of the eleven tests")
            out.append((np.trace(M),live,hit,ops,cost,np.stack(clocks)))
        u,v=out
        close(u[1],v[1],"identical partial products at every stage, full triplet of each pair")
        close(u[5],v[5],"all future unperturbed work, beyond overwrite as well")
        close(u[4],v[4],"the same paid clock and total work")
        diff=[i for i,(A,B) in enumerate(zip(u[3],v[3])) if np.any(A!=B)]
        need(diff==[u[2]],"only one instruction differs over the entire run")
        return np.array([u[0],v[0]]),u[4],diff
    first,cost,diff=run(l)
    last,cost1,_=run(t)
    occupied_literal_contrast(occupied_axes)
    close(cost,cost1,"same time for the two actual questions")
    gap=first-last
    change=8*q*math.sin(phi)**4*(math.cos(6*ALPHA)-math.cos(2*ALPHA))
    close(gap,[change,-change],"opposite first harmonic at fixed old q in the two apparatuses")
    L=cost[0]
    v=math.cos(L*ALPHA)
    need(v<-.87,"absolute sign on the original ruler probes")
    logtail=math.log10(128/abs(v*change))+L*math.log10(BETA/(22*L))
    need(logtail < -470,"every subsequent return is included")
    logterm=L*math.log10(BETA/22)-math.lgamma(L+1)/math.log(10.)
    logs=[logterm+math.log10(8*L*abs(v*change)*b*t0/(BETA*h*64*L))
          for b,h,t0 in ((13*math.exp(-BETA),425,.99),(33,359,1.01))]
    need(logs[0]>-435 and logs[1]<-433,"strictly opposite full-price signs")
    print("Sk10 literal all-mode signs + -",logs,"log10 relative bound",logtail,
          "all contiguous deletions detected",flush=True)
    print("Sk10 literal actual return","duration, arrows, work",cost,"changed gate at zero-based",diff,
          "same q",q,"two real trace contrasts",gap.tolist(),flush=True)


def twin_test():
    f,b,g,e,y,r,h0=orthogonal_record_bases(16)
    B,X,anti,sym=paired_links(8)
    for point in ((0.,0.),(.003,-.0014)):
        out=[]
        for flag in (False,True):
            M,grad,N=twin_block(*point,flag,True)
            literal,live,hit,ops=paired_receipt_letters(8,N,flag,True,None,True)
            close(literal,M,"genuine status path, one N, actual t,l, whole address")
            out.append(live)
            # Returning unmarked old work through the same program twice
            # would force commutation with the two blank weights.
            Q=product(f.T,M,f)
            W=np.diag([p*p]*8+[p]*8)
            close(Q,product(W,N),"old blank overlap sees the two unequal eigenvalues")
            need(np.linalg.norm(product(N,W,W)-product(W,W,N))>.25,"two-step blank restoration is forbidden")
        close(out[0],out[1],"amplitudes on all symmetric states, every intermediate stage")
        print("Sk10 symmetric old record",point,"all stages agree, already on",sym.shape[1],"columns",flush=True)
    twin_literal()



def twin_slope(q,coef,controlled,n=1,check=False):
    """One actual sweep, n pairs and its real duration in a block model.
    Only the part through the old turn is independent of the choice of
    implementation. Full costs have an extra contribution on odd inputs.
    """
    L=48+6*(n-1)
    step=1.e-18
    sym=paired_links(8)[-1]
    def full(q):
        U,grad=twin_block(*q,controlled)
        P=product(sym,sym.T)
        # Insert the SAME single change at every use. The first-trace
        # identities hold through an arbitrary genuine cyclic buffer.
        def shift(M):
            rest=4**(n-1)
            return np.kron(M,np.eye(rest)).reshape(16,4,rest,-1).transpose(
                0,2,1,3).reshape(16*4*rest,-1)
        A=shift(U)
        cost=thermal_sum(A,coef,L)
        close(np.trace(A),np.trace(U),"all moved cells in one real n-pair trace")
        E=thermal_sum(product(P,U,P),coef,L) if n==1 else 0.
        return cost,E,grad
    base,_,pred=full(q)
    K=8*L*coef[L]*math.cos(L*ALPHA)/(BETA*base)
    ans=[]
    for v in np.eye(2):
        Z,vis,_=full(q+1j*step*v)
        raw=np.log(Z).imag/(BETA*step)
        if n==1:
            old=vis.imag/(BETA*step*base)
            close(old/K,16*(4*p*p-p**3)*(2*(anchor+sum(q))-1),
                  "all symmetric orders, full denominator")
        ans.append(raw)
    ans=np.array(ans)
    close(ans/K,pred,"actual 359, both Hodge degrees, including singlets")
    ratio=ans/np.mean(ans)
    if check:
        c=.5-3*math.sqrt(5)/10 if not controlled else (14-4*math.sqrt(5))/29
        close(ratio,[1+c,1-c],"analytic ratio in the same old field units")
        print("Sk10 full slopes","gate",controlled,"pairs",n,"duration",L,
              "mean",np.mean(ans),"ratio",ratio.tolist(),flush=True)
    return ratio,np.mean(ans)


def twin_extra():
    coef=thermal_coefficients(96)[0]
    for flag in (False,True):
        for n0 in (1,2):
            twin_slope(np.zeros(2),coef,flag,n0,True)
        twin_slope(np.array([.0017,-.0011]),coef,flag)
    for n in (1,2):
        extra_arm_slope(np.zeros(2),coef,n,True)
        second_old_slope(np.zeros(2),coef,n,True)
    protected_slope(np.zeros(2),coef,True)
    protected_slope(np.array([.0017,-.0011]),coef,True)
    eleven_transfer()



def twin_field_test(state,gradient,info,weights,base_coef,compatible=False):
    """Same original independent columns, off shell and in both
    directions of the physical solution test. Never tune a field
    normalization to make an incorrect metric law agree.
    """
    from types import FunctionType
    coef=thermal_coefficients(96)[0]
    change=4/(p**2*a*p)
    c=np.array([.5-3*math.sqrt(5)/10,(14-4*math.sqrt(5))/29,
                change/(128*p**8+change),-1/(1+2*anchor**2)])
    if compatible:
        c=compatible_factors()[1][[0,3]]
        profile=reserve_check()
        reserve_derivative(np.zeros(2),profile,report=True)
        repeated_centres(np.zeros(2),coef,report=True)
        for n in (1,2):
            sharp_access(n)
        sharp_field(np.zeros(2),coef,report=True)
    systems=np.array([[1.,1.]]+[[1+d,1-d] for d in c])
    slopes=[np.array([1.,7.])/15]+[np.array([1.,2.])*math.sqrt(2/(9*(5-3*u))) for u in c]
    for j in range(len(c)):
        close(1/3-1.5*np.dot(systems[j+1],slopes[0]**2),8*c[j]/25,"wrong law on the original solution")
        close(1/3-1.5*np.dot(systems[0],slopes[j+1]**2),-c[j]/(5-3*c[j]),"old law on the new solution")
    t=1.21
    for root in range(-1,len(systems)):
        if root<0:
            def sample(q):
                return state+product(q,gradient)
            x,dx=state,gradient
        else:
            calc=FunctionType(scene.field.__code__,dict(scene.field.__globals__,slope=slopes[root]))
            def sample(q):
                return calc(t+np.einsum("ni,i->n",q,scene.P[0]))
            x=calc(t)[0]
            dx=scene.P[0,:,None]*calc(t+1j*scene.tiny).imag/scene.tiny
        force=registration_euler(x,dx)
        trial=product(systems,force)
        if root<0:
            need(np.min(abs(trial))>1.e-8,"all 74 old-address equations active")
        else:
            close(trial[root],0.,"74 independent equations of the matching solution")
            other=np.arange(len(systems))!=root
            close(trial[other,16:],0.,"nonmetric equations agree on that solution")
            need(np.min(np.max(abs(trial[other,:16]),axis=1))>.009,"metric distinguishes all other systems")
        errors=[]
        for w in ((128,256,512) if root<0 else (128,256,512,1024)):
            h=1/w
            split,q,original=source(h,sample,info,weights,base_coef,separate=True)
            reads=[twin_slope(q,coef,k)[0] for k in (False,True)]
            reads.extend([extra_arm_slope(q,coef),second_old_slope(q,coef)])
            got=np.vstack((original,product(np.array(reads),split)))
            via_old=old_return_gains(q,coef)
            result=product(via_old/via_old.mean(axis=1)[:,None],split)
            close(result,got[:3],"both field directions from two old differences on all 74 independent rows",1.e-8)
            raw,gain=protected_slope(q,coef)
            full=product(raw/gain,split)
            close(full[0],0.,"physical field on the truly empty program")
            close(full[1],original,"same law from the paid but unreached sector",7.e-10)
            if compatible:
                recovered=product(old_full_name_probe(q,coef)[None,:],split)[0]
                close(recovered,original,"all 74 equations from returned oriented-name probabilities",1.e-8)
                tworeads=product(repeated_centres(q,coef)[None,:],split)[0]
                scaled=product(reserve_derivative(q,profile)[None,:],split)[0]
                close(tworeads,original,"all 74 rows with two calls on the same retained old status",1.e-8)
                close(scaled,original,"all 74 rows on the genuine nonuniform clock",1.e-8)
                sharp_rows=product(sharp_field(q,coef),split)
                close(sharp_rows,original[None,:],"all 74 rows for both sharp-record laws",1.e-8)
                weights4=compatible_slope(q,coef)
                projected=product(weights4,split)
                close(projected[[1,2]],original[None,:],"two complete compatible prices reproduce the original form",1.e-8)
                got=np.vstack((original,projected[[0,3]]))
            ref=trial.copy()
            ref[:,16:64]/=h
            omega=sample(np.zeros((1,4)))[0,16:64].reshape(8,6)
            jac=scene.derivative(scene.calibrated(h*omega,True),True)
            delta=abs(got-np.stack([scene.pull(v,jac) for v in ref]))
            error=np.stack((delta[:,scene.rows].sum(axis=1),delta[:,16:64].sum(axis=1)),axis=1)
            errors.append(error)
            metric=np.max(abs(got[:,:16]),axis=1)
            print("Compatible field" if compatible else "Sk10 field",root,w,"74 independent errors (nodes, angles)",error.tolist(),
                  "metric",metric.tolist(),flush=True)
        ratios=np.array(errors[:-1])/errors[1:]
        need(np.all(ratios>(3.5,1.8)) and np.all(ratios<(4.5,2.3)),
             "all independent rows converge on all equations of the selected family")
        if root>=0:
            need(metric[root]<.0002 and min(metric[other])>.009,"each law separates every other solution")


def eleven_exact():
    """Probabilities of ONE old return at eleven different numbers of
    applications, no free phase observations. Integer arithmetic in
    Z[p], including every discarded Gram determinant.
    """
    from math import isqrt
    zero,one,w=(0,0),(1,0),(0,1)
    def add(*args):
        return sum(x for x,_ in args),sum(y for _,y in args)
    def neg(x):
        return -x[0],-x[1]
    def mul(*args):
        x,y=one
        for a0,b0 in args:
            x,y=x*a0+y*b0,x*b0+y*a0-y*b0
        return x,y
    def sign(t):
        a0,b0=t
        d=2*a0-b0
        number=d+isqrt(5*b0*b0) if b0>=0 else d-isqrt(5*b0*b0)-1
        return 0 if t==zero else (1 if number>=0 else -1)
    def value(t):
        a0,b0=t
        prec=10**(max(len(str(abs(b0)))+25,32))
        return ((2*a0-b0)*prec+b0*isqrt(5*prec*prec))/(2*prec)
    def apply(A,x):
        return [add(*(mul(t,v) for t,v in zip(row,x))) for row in A]
    def tensor(A,scalar):
        return [[mul(scalar,A[i//2][j//2],A[i%2][j%2]) for j in range(4)]
                for i in range(4)]
    # Conjugate each wire by diag(1,a). G -> a [[1,-p],[1,1]],
    # G* -> a [[1,p],[-1,1]]. The head has blank status zero.
    upper=tensor([[neg(w),w],[one,w]],one)
    lower=tensor([[one,w],[neg(one),one]],w)
    p2=mul(w,w)
    cos=add(mul((2,0),*([w]*12)),neg(one))
    sin2=add(one,neg(mul(cos,cos)))
    # y + i sin(angle) z. The other eigenspace gives the conjugate.
    y=[w]*4+[zero]*4
    im=[zero]*8
    steps=[]
    def incoming(x):
        return ([add(i,neg(mul(w,j))) for i,j in zip(x[:4],x[4:])],
                [add(i,j) for i,j in zip(x[:4],x[4:])])
    def back(x,r):
        m=[mul(w,add(i,mul(w,j))) for i,j in zip(x,r)]
        n=[mul(w,add(neg(i),j)) for i,j in zip(x,r)]
        return apply(upper,m)+apply(lower,n)
    for k in range(12):
        steps.append(mul(w,apply([[one,w,w,p2]],y[:4])[0]))
        a0,b=incoming(y)
        a1,c=incoming(im)
        y=back(a0,[add(mul(cos,h),neg(mul(sin2,j))) for h,j in zip(b,c)])
        im=back(a1,[add(h,mul(cos,j)) for h,j in zip(b,c)])
    need(all(sign(v)==1 for v in steps),"the original amplitudes are nonzero and positive on one open neighborhood")
    need(sign(add(mul((20,0),steps[4]),(-19,0)))==1,"fourth old return exceeds 19/20")
    def det(kappa):
        # Signed column subsets. Avoid division and numerical rank.
        full=(1<<len(kappa))-1
        cache={0:one}
        for mask in range(full):
            i=bin(mask).count("1")
            available=full ^ mask
            while available:
                bit=available & -available
                j=bit.bit_length()-1
                available^=bit
                term=mul(cache[mask],kappa[abs(i-j)])
                if bin(mask>>(j+1)).count("1")%2:
                    term=neg(term)
                cache[mask|bit]=add(cache.get(mask|bit,zero),term)
        return cache[full]
    # Normalize the arbitrary global sign by k1>0. Positive lower-order
    # minors have already been enforced on each surviving prefix.
    possible=[steps[:2]]
    counts=[]
    for end in range(2,12):
        trial=[]
        for path in possible:
            for v in (steps[end],neg(steps[end])):
                new=path+[v]
                D=det(new)
                if D==zero:
                    need(end==11 and new==steps,"only the true last rank relation may vanish")
                if sign(D)>=0:
                    trial.append(new)
        possible=trial
        counts.append(len(possible))
    need(counts==[2,4,4,8,4,4,1,1,1,1] and possible==[steps],"unique signs up to reversing the entire turn")
    D=det(steps[:-1])
    need(sign(D)==1 and (D[0]+3*D[1])%11==8,"nonsingular 11-column Gram")
    need(det(steps)==zero,"rank is exactly eleven")
    vals=np.array([value(x) for x in steps])
    print("one old name, exact Z[p]", "k0..11",vals.tolist(),"det11",value(D),
          "det12=0, sign prefixes",counts,flush=True)
    return vals



def eleven_transfer():
    """Rebuild only the old part using scalar probabilities. Check
    the exact differential split on the entire actual two-wire pair.
    """
    from scipy.linalg import solve
    f=orthogonal_record_bases(16)[0][:,:1]
    _,_,anti,sym=paired_links(8)
    exact=eleven_exact()
    eps=1.e-18
    def one_read(T):
        now=f
        ks=[]
        vectors=[]
        for power in range(12):
            vectors.append(now)
            ks.append(np.sum(now*f))
            now=product(T,now)
        return np.asarray(ks),np.column_stack(vectors)
    def recovery(M,dM,expect):
        ks,vectors=one_read(M+1j*eps*dM)
        # Only squared responses to the one initial state are supplied
        # to this reconstruction. Positive signs were proved exactly.
        squares=ks*ks
        mag=np.sqrt(squares.real)
        diff=squares.imag/(2*eps*mag)
        close(mag,expect,"one true old probability at each turn")
        i=np.arange(11)
        loc=abs(i[:,None]-i[None,:])
        shift=abs(i[:,None]-1-i[None,:])
        K=mag[loc]
        A=solve(K,mag[shift])
        dA=solve(K,diff[shift]-product(diff[loc],A))
        root=vectors[:,:11].real
        # The reachability coordinates need not be orthonormal.
        close(product(root,A),product(M,root),"last column determined by the first eleven",1.e-10)
        P=product(root,solve(K,root.T))
        Q=np.eye(64)-P
        close(product(P,P),P,"cyclic projector",4.e-9)
        close(product(M,P),product(P,M),"reduction by the one old name",4.e-9)
        hidden=product(Q,dM,Q)
        close(product(hidden.T,M)+product(M.T,hidden),0.,"complement is tangent",2.e-8)
        # A stronger accessibility bound has not been put into the model.
        close(product(hidden,root),0.,"does not alter a future real column",2.e-8)
        B=np.eye(11)
        W=np.eye(64)
        for j in range(1,7):
            old=j*np.trace(product(B,dA))
            whole=j*np.trace(product(W,dM))
            outside=j*np.trace(product(W,hidden))
            close(old+outside,whole,"entire old/hidden trace decomposition",3.e-5)
            if j==1:
                first=16*(4*p*p-p**3)*p**6
                close(old,first,"visible part is fixed by the same old probabilities",3.e-6)
            B=product(B,A)
            W=product(W,M)
        return np.trace(dA),np.trace(hidden)
    for flag in (False,True):
        M,_=twin_block(0.,0.,flag)
        rows=[]
        for dq in np.eye(2):
            X,G=twin_block(*(1j*eps*dq),flag)
            old,hidden=recovery(M,X.imag/eps,exact)
            rows.append((old,hidden))
        print("Sk10 spectral transfer","one changed gate",flag,
              "old and hidden contributions to dt1",rows,flush=True)
    # Same prepared inputs in a genuinely growing history (no empty
    # slot is declared to have already been used).
    N=read_trial(0.,0.)[-1]
    D=np.diag([p*p]*8+[p]*8)
    value=product(D,N,D,N)
    v4=product(value,value)[0,0]
    need(abs(v4)<=p**4 and exact[4]>.95,"cyclic and growing returns separate on the old state")
    print("Sk10 fourth return, amplitude and probability",exact[4],exact[4]**2,
          "fresh growing",v4,v4*v4,flush=True)


def old_difference_inputs(U,n,room):
    """Two genuine recorded histories per final tape in 2n+2 turns.
    No mismatch is injected. All projections are at completed outputs.
    The first n yield 11. On two more turns hold each newly issued pair
    at 11, with the restored status respectively i and 0. In the last
    pass keep status 0 and record every outcome. This computes the
    subnormalised columns, without preparing unknown work states.
    """
    f=np.kron([a,p],[a,p])
    h=np.eye(room)[0]
    for _ in range(n):
        h=np.kron(h,f)
    idx=np.arange(U.shape[0])
    def taken(x,bit,read):
        return product(U,x)*(((idx&3)==read)&(idx//(U.shape[0]//2)==bit))[:,None]
    h=h[:,None]
    for _ in range(n):
        h=taken(h,0,3)
    x=np.hstack((taken(h,0,3),taken(h,1,3)))
    x=taken(x,0,3)
    for _ in range(n):
        x=np.hstack([taken(x,0,j) for j in range(4)])
    return x


def observed_returns(U,Y,X,count):
    """C_j from inner products of old calls. Transposes implement
    the analytic continuation of real polynomials for complex steps.
    """
    Q=U-Y
    W=product(Q,X)
    # Independent positive column scalings amount to similarity.
    col=np.linalg.norm(W,axis=0)
    need(np.min(col)>0.,"no zero-weight comparison histories")
    W=W/col
    gram=product(W.T,W)
    need(np.linalg.cond(gram)<3.e4,"recorded differences span the changing range")
    first=product(Q,W)
    C=[]
    D=[]
    state=W
    for j in range(count):
        comp=product(Q,state)
        obs=product(W.T,comp)
        pair=np.sum((a*a*W[:,:,None]+p*p*comp[:,None,:])**2,axis=0)
        from_prob=(pair-a**4*np.diag(gram)[:,None]-p**4*np.sum(comp**2,axis=0)[None,:])/(2*p**3)
        close(from_prob,obs,"polarization of subnormalized coherent comparisons")
        coeff=np.linalg.solve(gram,obs)
        close(product(W,coeff),comp,"the old range sees every Y return",3.e-11)
        C.append(coeff)
        D.append((j+1)*coeff+sum(product(C[i],D[j-1-i]) for i in range(j)))
        state=product(Y,state)
    close(product(W,C[0]),first,"second difference through the actual old deviations")
    return np.array([np.trace(d) for d in D])


def real_return_pair(q,kind,n):
    """kind 0 is Sk10 and 1,2 are Pa4. Y is the same fixed apparatus
    with N=I. The old selector T and the assignment of both rulers stay put.
    """
    old=paper_record(*q,n,True,True)
    N,shift,J=old[2],old[6],old[7]
    if kind==0:
        U=old[0]
        Y=shift(product(old[3],np.kron(np.eye(16),old[4])))
    else:
        U=shift(paired_receipt(N,J,kind==2))
        Y=shift(paired_receipt(np.eye(len(N)),J,kind==2))
    return U,Y,N


def price_from_old(q,kind,n,coef,check=False):
    """Compare the old range and the literal full trace at the same
    real length in each matrix model. Check further coefficients
    independently of the thermal truncation.
    """
    U,Y,N=real_return_pair(q,kind,n)
    X=old_difference_inputs(U,n,len(N))
    L=(40 if kind==0 else 48)+6*(n-1)
    count=7 if check else (len(coef)-1)//L
    gap=observed_returns(U,Y,X,count)
    if check:
        r=2*4**n
        W=product(U-Y,X)
        need(np.linalg.matrix_rank(W)==r and np.linalg.matrix_rank(U-Y)==r,
             "full rank through output histories, including both orientations of a disagreement")
        need(np.linalg.matrix_rank(W[:,:-1])==r-1,"missing last old trial loses rank")
        need(np.linalg.matrix_rank(X)<len(U),"no request for the entire apparatus")
        close(X,old_difference_inputs(real_return_pair(q,0,n)[0],n,len(N)),
              "the very same old histories up to their comparison")
        states=np.eye(len(U))
        control=states.copy()
        for j in range(count):
            states=product(U,states)
            control=product(Y,control)
            close(gap[j],np.trace(states)-np.trace(control),"all paid components of the trace difference",2.e-9)
        measured=KMAX*(1-(1-2*(anchor+np.sum(q)))**2)
        close(measured,np.sum(N[8:,0]**2),"the first old status, before reuse")
        if kind==0:
            close(gap[0],-4*measured/p,"two actual difference calls determine the leading Sk10 trace")
        else:
            need(abs(gap[0]+4*measured/p)>.06,"same first question fails the Sk10 return test")
        print("full-price return","program",kind,"pairs",n,"paid work axes",len(U),
              "measured rank",r,"smallest history mass",np.min(np.sum(X**2,axis=0)),
              "first return",gap[0],"old equality defect",gap[0]+4*measured/p,flush=True)
    ref=thermal_sum(Y,coef,L)
    delta=sum(8*L*coef[k]*math.cos(k*ALPHA)*gap[k//L-1] for k in range(L,len(coef),L))
    # Work with the relative increment before adding it to the large
    # field-independent positive heat partition.
    return np.log1p(delta/ref)/BETA,L


def old_return_gains(q,coef,n=1,check=False):
    values=[]
    eps=1.e-18
    for kind in (0,1,2):
        if check:
            price_from_old(q,kind,n,coef,True)
        increments=[]
        for j in range(2):
            x=np.array(q,dtype=complex)
            x[j]+=1j*eps
            change,L=price_from_old(x,kind,n,coef)
            direct=np.log(thermal_sum(real_return_pair(x,kind,n)[0],coef,L))/BETA
            ratio=change.imag/direct.imag
            close(ratio,1.,"old projections reproduce the derivative of the whole spectral price",5.e-9)
            increments.append(change.imag/eps)
        values.append(np.array(increments))
    return np.stack(values)


def two_completed_answers():
    """One old preparation. After a first mismatch there is only one
    further turn to read. No query in the middle of the program.
    """
    for q in [(0.,0.),(.003,-.0014)]:
        status=[]
        for kind in (0,1,2):
            U,Y,N=real_return_pair(q,kind,1)
            idx=np.arange(len(U))
            orientation=(idx%4==1).astype(float)-(idx%4==2)
            Z=2*(idx>=len(U)//2).astype(float)-1
            state=np.kron(np.eye(len(N))[0],np.kron([a,p],[a,p]))
            t=product(U,U,state[:,None])[:,0]
            # The joint probabilities use the early projection, not a
            # mixture replacing the unmarked observation.
            tilt=0.
            for sign in [1,-1]:
                g=t*(orientation==sign)
                close(g@g,p**3,"each first ordered mismatch is available with positive mass")
                if sign==1:
                    status.append(g)
                follow=product(U,g[:,None])[:,0]
                tilt+=sign*np.sum((Z*orientation)*follow**2)
            expected=[1.,math.cos(4*ALPHA),-math.cos(4*ALPHA)][kind]
            close(tilt/(2*p**6),expected,"two completed reports including returned status")
            if q==(0.,0.):
                print("ordered disagreement",kind,"joint signed mean",tilt,
                      "conditional",tilt/(2*p**3),"relative",tilt/(2*p**6),flush=True)
        close(np.array(status),status[0],"same state at the first outcome on all three devices")


def old_difference_test():
    two_completed_answers()
    coef=thermal_coefficients(96)[0]
    for n in (1,2):
        raw=old_return_gains(np.array([0.,0.]),coef,n,True)
        signs=np.array([0.,(5-3*math.sqrt(5))/10,(14-4*math.sqrt(5))/29])
        close(raw/raw.mean(axis=1)[:,None],np.column_stack((1+signs,1-signs)),
              "the two old deviations recover both nonuniform weights and the uniform one",5.e-9)
    # Vary the field and use a genuinely different old reference
    # from a noncommuting work frame rather than a fixed spectator block.
    old_return_gains(np.array([.002,-.0013]),coef)
    rng=np.random.default_rng(25449)
    A=np.linalg.qr(rng.normal(size=(64,64)))[0]
    B=np.linalg.qr(rng.normal(size=(64,64)))[0]
    data=paper_record(0.,0.,1,True,True)
    U=product(A,np.kron(data[2],np.eye(4)),B)
    Y=product(A,B)
    X=old_difference_inputs(U,1,16)
    need(np.linalg.matrix_rank(product(U-Y,X))==8,"the test does not presuppose a reducing subspace")
    obs=observed_returns(U,Y,X,7)
    first,zero=np.eye(64),np.eye(64)
    for i in range(1,8):
        first,zero=product(U,first),product(Y,zero)
        close(obs[i-1],np.trace(first)-np.trace(zero),
              "finite recurrence with unresolved work channels",1.e-7)



def literal_difference(M,flag,halves,axis):
    """The unaltered comparison is made on the very same wires.
    Change the signs of the four conjugate pulses in the second half.
    The first four and the second four now test the same order.
    """
    s=1
    def inv(i):
        return [(0,i),(-1,i),(0,i)]
    def block(i,opposite):
        j=12-i
        f,r=[(-1,i)],inv(i)
        if opposite:
            f,r=r,f
        return f+[(j,i)]+f+[(s,i)]+r+[(j,i)]+r+[(s,i)]
    word=[(-1,s)]+sum((block(i,h>=4) for h,i in enumerate(halves)),[])+inv(s)
    Y,_,_,ops=paired_receipt_letters(4,np.eye(8),flag,False,word,True)
    J=[np.diag([0.,1.,0.,1.]),np.diag([1.,0.,1.,0.])]
    close(Y,paired_receipt(np.eye(8),J,flag),"the actual unchanged question, not an unpaid identity")
    colors=np.array([bin(i).count("1")%2 for i in range(64)])
    original=colors.copy()
    G=np.array([[a,-p],[p,a]])
    charges=arrows=0
    for gate in ops:
        A=np.kron(G,gate)
        h,k=np.nonzero(A)
        weight=np.rint(2*np.log(abs(A[h,k]))/math.log(p)).astype(int)
        close(abs(A[h,k]),p**(.5*weight),"actual control weights")
        nxt=np.full(64,-1)
        nxt[h]=colors[k]^(weight%2)
        work=4+weight+colors[k]+nxt[h]
        need(np.all(nxt>=0) and np.all(work%2==0),"absolute work at the unchanged comparison")
        arrows+=len(h)
        charges+=sum(work//2)
        colors=nxt
    close(original,colors,"same seam and duration as the changed question")
    need((len(ops),arrows,charges)==(136,22528,80896),"pay for every stage of the old control")
    X=old_difference_inputs(M,1,8)
    Q=M-Y
    W=product(Q,X)
    need(np.linalg.matrix_rank(W)==np.linalg.matrix_rank(Q)==8,"actual eight response directions, no injected name")
    obs=observed_returns(M,Y,X,7)
    m,y=np.eye(32),np.eye(32)
    for j in range(7):
        m,y=product(M,m),product(Y,y)
        close(obs[j],np.trace(m)-np.trace(y),"four real addresses, all paid harmonics",3.e-9)
    print("literal old differences",axis,flag,"working axes",len(M),
          "full rank",int(np.linalg.matrix_rank(W)),"paid control",len(ops),arrows,charges,
          "first return",obs[0],flush=True)



def registered_order_gap(U,N,word_sign=0):
    """No intermediate test in a command. Record the two output wires
    at k=2..11, then both wires and the returned status at k+1. The
    unmarked histories are checked separately, including their sign.
    """
    work=len(N)
    idx=np.arange(4*work)
    eye=np.eye(work)
    g=np.array([[a,-p],[p,a]])
    start=np.kron(eye[:,0:1],np.kron(g[:,:1],g[:,:1]))
    B,X,skew,sym=paired_links(work//2)
    standard=product(np.kron(np.diag([1.,0.]),np.kron(np.eye(work//2),X@B))
                     +np.kron(np.diag([0.,1.]),np.kron(np.eye(work//2),B)),
                     np.kron(N,np.eye(4)))
    h=start
    v=start
    sign=(idx%4==1).astype(float)-(idx%4==2)
    z=2.*(idx//(len(idx)//2))-1.
    status=2.*(np.arange(work)//(work//2))-1.
    outputs=[]
    den=num=0.
    for step in range(1,12):
        h=product(U,h)
        v=product(standard,v)
        close(h,v,"signed unmarked old trajectory at issuance")
        if step==1:
            continue
        u=h[1::4]
        close(u,h[2::4],"both orders occur with the same vector")
        outputs.append(u)
        m=sum(t*np.dot(z*sign,product(U,h*(sign==t)[:,None])[:,0]**2) for t in (1,-1))
        delta=product(U,skew,u)-product(skew,status[:,None]*product(N,u))
        weight=2*np.sum(u**2)
        close(p**3*weight-m,p**3*np.sum(delta**2),"endpoint deficit is the entire missing squared norm")
        den+=weight
        num+=m
    span=np.column_stack(outputs)
    need(np.linalg.matrix_rank(span,tol=1.e-10)==4,"ten time choices cover the four active work directions")
    need(np.linalg.svd(span,compute_uv=False)[3]>.01,"conditioning of actual input directions")
    target=p**3 * (1. if not word_sign else word_sign*math.cos(4*ALPHA))
    close(num/den,target,"observed signed conditional probability, all terminal times")
    return num/den


def single_invocation_test():
    """A true nontrivial invisible extension and its exact active source.
    Both surrounding matrices are fixed. There is no requirement that
    the whole ambient operator or the full value of Z coincide.
    """
    g=np.array([[a,-p],[p,a]])
    fixed=np.kron(g.T[:,0:1],np.eye(8)[:,1:2])
    bell=np.array([1.,0.,0.,1.])[:,None]/math.sqrt(2.)
    spectator=np.kron(fixed,bell)
    S=np.eye(64)-2*product(spectator,spectator.T)
    values=[]
    for q0,q1 in ((0.,0.),(.002,-.002),(.003,-.001)):
        U,Y,N=real_return_pair((q0,q1),0,1)
        D=product(S,U)
        close(product(U,spectator),spectator,"field-independent missing fixed direction")
        # The test is on orthogonal matrices; no primitive gate is inferred.
        delta=registered_order_gap(D,N)
        all_read=[delta]
        for sig in (1,-1):
            candidate=twin_block(q0,q1,sig<0)[0]
            all_read.append(registered_order_gap(candidate,N,sig))
        first=np.eye(len(U))
        second=first.copy()
        diffs=[]
        for k in range(1,8):
            first=product(first,U)
            second=product(second,D)
            diffs.append(np.trace(first)-np.trace(second))
            close(diffs[-1],1-(-1)**k,"unknown constant on unprobed part of the whole trace")
        values.append(diffs)
    print("endpoint reading standard and two alternatives",all_read,
          "different paid constant, all trace increments agree",values[-1][:4],flush=True)
    # For the actual two ruler family verify the finite hypotheses.
    # Holding gamma fixed, only the signed address split is varied.
    levels=[]
    for total in np.linspace(-.01,.01,9):
        xs=[]
        for q0 in np.linspace(-.014,.014,9):
            data=paper_record(q0,total-q0,1,True,True)
            x=data[-1]
            close(x[0],-p**6-2*total,"a fixed nonzero old overlap on each level")
            xs.append(x)
        from scipy.spatial.distance import pdist
        need(min(pdist(xs))>.01,"nine distinct columns, no duplicate old response")
        levels.append(xs)
    need(len(set(round(x[0][0]**2,10) for x in levels))==9,"nine distinct absolute old overlaps")
    print("single invocation","work dimension 8, levels/columns",len(levels),len(levels[0]),
          "smallest unsigned separation within a level",min(min(pdist(x)) for x in levels),flush=True)



def golden_gate_readback(operations,h,hit,controlled):
    """One fresh inspection per run. Two local golden outcomes and a
    final ordinary bit distribution suffice for every gate, regardless
    of which unmarked histories were reachable at the entrance.
    """
    d=len(h)
    eye=np.eye(d)
    wires=[1<<j for j in range(d.bit_length()-1)]
    need(2**len(wires)==d and len(wires)>=2,"binary paid wires")
    idx=np.arange(d)
    Z={bit:np.where(idx&bit,-1.,1.) for bit in wires}
    g={bit:a*eye-p*Z[bit][:,None]*eye[idx^bit] for bit in wires}
    signed=p**3
    one=2*signed**2-1
    masks=[]
    # These arrays describe hypothetical independent interventions,
    # applied to a fresh copy of the same actual prefix each time.
    for i in wires:
        for j in wires:
            if i>=j:
                continue
            rot=product(g[i],g[j])
            cuts=np.array([(idx&(i|j))==k for k in (0,i,j,i|j)])
            masks.append((i,j,rot,cuts))
    def observe(U,v):
        ans={}
        for i,j,change,cuts in masks:
            x=product(change.T,v)
            values=x*x if not np.iscomplexobj(x) else abs(x)**2
            weights=np.sum(cuts*np.sum(values,axis=1),axis=1)
            pos=int(np.argmax(weights))
            need(weights[pos]>.249999999,"no small-probability hypothesis about the two marked bits")
            raw=product(U,change,x*cuts[pos][:,None])
            prob=np.sum(abs(raw)**2,axis=1)/weights[pos]
            close(prob.sum(),1.,"the two-wire probe retains all outputs")
            b=1-2*(pos%2)
            c=1-2*(pos//2)
            mi,mj,mij=[float(np.sum(prob*z0)) for z0 in (Z[i],Z[j],Z[i]*Z[j])]
            ans[i,j]=b,c,mi,mij
            ans[j,i]=c,b,mj,mij
        return ans
    def read(ans):
        decoded=[]
        margins=[]
        for i in wires:
            candidates=[]
            for j in wires:
                if j==i:
                    continue
                b,c,mi,mij=ans[i,j]
                discrepancy=max(abs(mi-b*c*signed**2),abs(mij-b*signed))
                if discrepancy<1.e-9:
                    candidates.append(j)
                else:
                    margins.append(discrepancy)
            if candidates:
                need(len(candidates)==1,"one bit controls this target")
                decoded.append((candidates[0],i))
            else:
                alt=[]
                for t,expected in ((-1,one),(0,-signed),(None,signed)):
                    mismatch=max(abs(obs[0]*obs[2]-expected) for (x0,y0),obs in ans.items() if x0==i)
                    if mismatch<1.e-9:
                        alt.append(t)
                need(len(alt)==1,"uncontrolled, idle and golden target laws are distinct")
                if alt[0] is not None:
                    decoded.append((alt[0],i))
        need(min(margins)>2*signed**3-1.e-11,"fixed gap for every incorrect control")
        return decoded,min(margins)
    def build(decoded):
        out=eye.copy()
        for c,b in decoded:
            if c==-1:
                out=product(g[b],out)
            elif c==0:
                out=out[idx^b]
            else:
                out=out[idx^np.where(idx&c,b,0)]
        return out
    norms=[]
    old=h.copy()
    full=eye.copy()
    recovered=eye.copy()
    for k0,gate0 in enumerate(operations):
        dec,sep=read(observe(gate0,old))
        need(len(dec)==1,"a single actual command at each tick")
        new=build(dec)
        close(new,gate0,"every signed column of the real old step")
        full=product(gate0,full)
        recovered=product(new,recovered)
        old=product(gate0,old)
        norms.append(sep)
        if k0==hit:
            need(dec==[(2 if controlled else 0,16)],"the disputed command is identified from the output pair")
    close(full,recovered,"literal operator, signed rather than projective, from an arbitrary actual prefix")
    # Test mixtures and entanglement with unmarked wires as well as
    # unknown external work and independent simultaneous commands.
    state=np.random.default_rng(9127).normal(size=(d,d+1))
    state=state/np.linalg.norm(state)
    for jobs in [[(2,1),(8,4)],[(4,2),(-1,8),(0,1)],[],[(-1,1),(-1,2)]]:
        A=build(jobs)
        dec,_=read(observe(A,state))
        close(build(dec),A,"no control confusion in a layer on a mixed input")
    print("golden checks one pair before one command",len(operations),
          "true slot",hit+1,"controlled",controlled,"minimum false-control gap",min(norms),flush=True)


def actual_receipt_rows(U,n,back=False,read=False):
    """2n+2 true emissions, not free initial memory.
    Transpose propagation describes the probability of a FORWARD
    suffix ending with the same old question. Nothing physical is
    run backwards. Only the status and tape cells are inspected.
    """
    d=len(U)
    idx=np.arange(d)
    z=idx//(d//2)
    cell=idx//(4**(n-1))%4 if back else idx%4
    turn=U.T if back else U
    old=np.eye(d//4**n)[:,:1]
    f=np.kron([a,p],[a,p])[:,None]
    for _ in range(n):
        old=np.kron(old,f)
    # Each row of a mask is one possible question at a completed turn.
    def apply(inputs,masks,choices):
        states=[]
        histories=[]
        for goal in choices:
            for h0,hist in zip(inputs,masks):
                states.append(product(turn,h0)*goal)
                histories.append(hist+[goal])
        return states,histories
    first=[old]
    paths=[[]]
    keep=[((z==i)&(cell==3))[:,None] for i in range(2)]
    for _ in range(n):
        first,paths=apply(first,paths,keep[:1])
    for _ in range(2):
        first,paths=apply(first,paths,keep)
    for _ in range(n):
        first,paths=apply(first,paths,[(cell==b)[:,None] for b in range(4)])
    return (np.hstack(first),paths,old) if read else np.hstack(first)


def basis_by_rows(A,count):
    from scipy.linalg import qr
    return qr(A.T,mode="economic",pivoting=True)[2][:count]


def calibrated_relative_receipt(U,Y,n,old=False,report=True,steps=6):
    """Real measurements use the same preparation on all input
    and output histories. All reported traces are compared against
    the complete matrices AFTER reconstruction. Column rescaling
    is harmless in both rectangular bases and their minors.
    """
    X=actual_receipt_rows(U,n)
    L=actual_receipt_rows(U,n,True)
    X=X/np.linalg.norm(X,axis=0)
    L=L/np.linalg.norm(L,axis=0)
    rank=2*4**n
    Q=U-Y
    D=product(L.T,Q,X)
    other=product(L.T,U+Y,X)
    cut=1.e-8
    def num(B):
        return int(np.linalg.matrix_rank(B,tol=cut))
    need(num(X)==num(L)==num(product(L.T,X))==2*rank,"both histories cover four active work coordinates per cell")
    need(num(Q)==num(D)==rank,"saturation on two actual preparations of the same old name")
    need(num(other)>rank,"a false relative choice of sign is detectable")
    cols=basis_by_rows(D.T,rank)
    rows=basis_by_rows(D[:,cols],rank)
    A=L[:,rows].T
    B=X[:,cols]
    M=D[rows,:][:,cols]
    need(np.linalg.cond(M)<1.e7,"resolved return minor")
    inv=np.linalg.inv(M)
    first=product(inv,A,Q,Q,B)
    result=[np.trace(first)]
    close(result[0],np.trace(Q),"first full difference only from two calls",3.e-8)
    close(product(Q,B,inv,A,Q),Q,"full change saturated by actual history responses",2.e-8)
    # All higher relative moments, with every passive axis retained.
    powers=[np.eye(len(U))]
    controls=[np.eye(len(U))]
    for j in range(1,steps+1):
        powers.append(product(powers[-1],U))
        controls.append(product(controls[-1],Y))
    for j in range(2,steps+1):
        items=[np.trace(product(inv,A,Q,controls[i],powers[j-1-i],Q,B)) for i in range(j)]
        result.append(sum(items))
        close(result[-1],np.trace(powers[j]-controls[j]),"actual relative higher harmonics",3.e-7)
    if report:
        print("rank saturation from same old data",n,"pairs, control" if old else "pairs, two fields",
              "axes",len(U),"rank, opposite rank",rank,num(other),
              "minimum cross singular",np.linalg.svd(M,compute_uv=False)[-1],
              "first relative moment",result[0],"harmonics",steps,flush=True)
    return np.array(result)


def genuine_two_field_test():
    """Never feed a mismatch, never insert free stages. Compare a
    true neighboring field, the old unchanged question, and an
    independent hidden action in a case where the bound is violated.
    """
    for n in (1,2):
        U,Y,N=real_return_pair((0.,0.),0,n)
        R,_,_=real_return_pair((.012,.009),0,n)
        calibrated_relative_receipt(U,Y,n,old=True)
        nums=calibrated_relative_receipt(U,R,n)
        close(nums[0],16*p**2*((p**6)**2-(p**6+.042)**2),
              "actual field change and first moment",3.e-8)
        paired=real_return_pair((.03,-.03),0,n)[0]
        same=calibrated_relative_receipt(U,paired,n)
        close(same,np.zeros_like(same),"unchanged sum, six true moments",1.e-9)
        if n==1:
            num=probability_cross(U,R)
            close(num,nums[0],"all rows versus probability only")
            close(probability_cross(-U,-R),num,"real global phase is not resolved by the old returns")
            arm=[probability_cross(U,real_return_pair(what,0,1)[0]) for what in ((.012,0.),(0.,.012))]
            direct=16*p*p*(p**12-(p**6+.024)**2)
            close(arm,[direct,direct],"same true first comparison from both raw distributions")
            close(arm[0],arm[1],"actual two address sensitivities from return probabilities")
            close(probability_cross(U,paired),0.,"opposite probe reconstructed from all probabilities",3.e-10)
            print("measured equal single-arm increments",arm,flush=True)
    unseen_address_test()


def recover_signed_history(squared,k,size):
    dim=2*k
    # Sum at every selected position the absent and matching
    # probabilities and subtract the opposite one (twice-polarized).
    r=squared.reshape((3,)*k+(size,)+(3,)*k+(size,))
    r=r.transpose(*range(k),*range(k+1,2*k+1),k,2*k+1)
    magnitude=r
    for i in range(dim):
        magnitude=np.take(magnitude,[0,1],axis=i)
    magnitude=np.sqrt(magnitude.reshape(2**dim,size,size))
    for i in range(dim):
        t=np.moveaxis(r,i,0)
        r=np.moveaxis(np.stack([t[0],t[0]+t[1]-t[2]]),0,i)
    r=r.reshape(2**dim,size,size)
    # Only the modulus of the unmarked return is used.
    ans=np.zeros_like(r)
    ans[0]=np.sqrt(r[0])
    need(np.min(ans[0])>1.e-3,"nonzero unmarked answer for the probability reconstruction")
    for mask in range(1,len(ans)):
        t=(mask-1)&mask
        z=r[mask].copy()
        while t:
            z-=ans[t]*ans[t^mask]
            t=(t-1)&mask
        # Keep each measured modulus. Only the sign is needed
        # from the polarized identity, avoiding repeated divisions.
        amp=z/(2*ans[0])
        close(abs(amp),magnitude[mask],"every polarization has its measured magnitude",1.e-11)
        ans[mask]=np.where(amp<0,-1.,1.)*magnitude[mask]
    return ans[-1]


def probability_cross(U,Y,n=1):
    """Reconstruct the complete 16 x 16 matrices L* A X from scalar
    probabilities. The exact proof works for arbitrary n. In this check
    every mask combination is used, with n=1 and no auxiliary reference.
    """
    from itertools import product as alphabet
    X,before,h=actual_receipt_rows(U,n,False,True)
    L,after,_=actual_receipt_rows(U,n,True,True)
    k=2*n+2
    dim=2*k
    size=4**(n+1)
    def variants(A,paths):
        # All omissions and complements. Results stay subnormalized.
        t=np.repeat(h,len(paths),axis=1)
        q=1
        for step in range(k):
            t=product(A,t)
            bit=np.concatenate([path[step] for path in paths],axis=1)
            part=t*np.tile(bit,q)
            t=np.hstack([t,part,t-part])
            q*=3
        return t
    XL=variants(U,before)
    LL=variants(U.T,after)
    need(XL.shape==(len(U),size*3**k)==LL.shape,"three choices at every observation")
    def phase(ops):
        # Joint observations of h after one letter and at the end
        # versus the same word with this early observation omitted.
        row=h.T
        e=1
        for A in ops[::-1]:
            full=product(row,A,h)[0,0]
            seen=product(row,h)[0,0]*product(h.T,A,h)[0,0]
            p_full=full**2
            p_yes=seen**2
            p_no=(full-seen)**2
            diff=p_full+p_yes-p_no
            need(abs(diff)>1.e-10,"visible old sign through an intermediate return")
            e*=np.sign(diff)
            row=product(row,A)
        return e
    mats={}
    for j in (1,2):
        for letters in alphabet(range(2),repeat=j):
            mid=[(U,Y)[item] for item in letters]
            probs=product(LL.T,*mid,XL)**2
            val=recover_signed_history(probs,k,size)
            val*=phase([U]*k+mid[::-1]+[U]*k)
            # Independent comparison with the literal matrix, only after reconstruction.
            normsign=np.prod([np.sign(product(h.T,A,h)[0,0]) for A in mid])
            close(val,normsign*product(L.T,*mid,X),"all mixed entries from absolute return probabilities",1.e-9)
            mats[letters]=val
    D=mats[0,]-mats[1,]
    bad=mats[0,]+mats[1,]
    rank=size//2
    # D may be very small on opposite probes even if it has full
    # intended rank. Compare the measured gap to its own scale.
    sv=np.linalg.svd(D,compute_uv=False)
    wrong=np.linalg.svd(bad,compute_uv=False)
    need(sv[rank-1]>.001*sv[0] and sv[rank]<1.e-8*sv[rank-1],
         "resolved eight-dimensional return, including the small opposite probe")
    need(wrong[rank]>.001*wrong[0],"opposite orientation exceeds the rank bound")
    cols=basis_by_rows(D.T,rank)
    rows=basis_by_rows(D[:,cols],rank)
    d2=mats[0,0]+mats[1,1]-mats[0,1]-mats[1,0]
    ix=np.ix_(rows,cols)
    result=np.trace(np.linalg.solve(D[ix],d2[ix]))
    print("from probabilities, two fields, 16x16, one minor selected from observations",
          "terms",6*size**2*3**dim,"inferred",result,
          "normalized direct trace",np.sign(product(h.T,U,h)[0,0])*np.trace(U-Y),flush=True)
    return result



def gold_full_matrix(U,n):
    """Every element with its relative sign from ONE appeal to U.
    Square amplitudes at the old yes question for four optional
    projectors. No preparatory basis state is supplied and the
    amplitudes themselves are not passed to the recovery.
    """
    d=len(U)
    m=d.bit_length()-1
    need(2**m==d and 2*n<=m,"binary working address and actual tapes")
    g=np.ones((1,1))
    h=g.copy()
    for t in range(m):
        g=np.kron(g,np.array([a,p])[:,None])
        h=np.kron(h,np.array([a,p] if t>=m-2*n else [1.,0.])[:,None])
    def ends(v):
        hit=product(v,v.T,h)
        all_ends=[]
        for x in (h,hit,h-hit):
            none=np.repeat(x,d,axis=1)
            yes=np.diag(x[:,0])
            all_ends.extend([none,yes,none-yes])
        return np.hstack(all_ends)
    right=ends(g)
    left=ends(g[::-1])
    counts=product(left.T,U,right)**2
    columns=recover_signed_history(counts,2,d)
    scale=(a*p)**(m-2*n)*(2*a*p)**(2*n)
    reconstructed=columns/(scale*g[::-1]*g.T)
    # Every diagonal has exactly the same gold amplitude.
    t=np.trace(columns)/(scale*(a*p)**m)
    close(t,np.trace(reconstructed),"same physical name selects the full trace")
    sign=np.sign(product(h.T,U,h)[0,0])
    close(reconstructed,sign*U,"all-element reconstruction, including every dormant entry",2.e-10)
    close(product(reconstructed.T,reconstructed),np.eye(d),"no loss by dropping off-diagonal signs",4.e-10)
    return reconstructed,t


def gold_full_test():
    old=real_return_pair((0.,0.),0,1)[0]
    extra=uncovered_arm_operator((0.,0.))[1]
    peer=uncovered_arm_operator((.03,-.03))[1]
    first,t=gold_full_matrix(extra,1)
    inv,ti=gold_full_matrix(-extra,1)
    close(first,inv,"ordinary probabilities cannot distinguish the common sign")
    close(t,ti,"positive return convention")
    other,u=gold_full_matrix(peer,1)
    close(t-u,np.trace(extra-peer),"extra field contribution recovered from the four readings")
    close(t-u,-4*.03/(p**2*a*p),"full unobserved second call is visible on the whole address")
    delta=0.
    for W in [old]+[real_return_pair((0.,0.),j,1)[0] for j in [1,2]]:
        A,d=gold_full_matrix(W,1)
        close(d,np.trace(W),"correct signed trace with original orientation")
        delta=max(delta,float(np.max(abs(A-W))))
    for W in second_old_name((.003,-.003)):
        A,d=gold_full_matrix(W,1)
        delta=max(delta,float(np.max(abs(A-W))))
    print("one full old question, four binary readings, largest entry error",delta,
          "recovered extra first trace",t-u,"same sign-normalized answer on its negative",flush=True)


def uncovered_arm_operator(q,n=1):
    """Use the same first address rotation as a second physical change
    on two actual work axes. The known one-call rank bound is then false.
    No empty extra wire and no externally supplied program index.
    """
    data=paper_record(*q,n,True,True)
    U=data[0]
    # Rotate xi to eta inside each of the old J_i components.
    # The old orientation is the SAME on every probe.
    marks=data[7]
    turn=np.eye(2)[::-1]
    columns=np.column_stack([product(np.kron(np.eye(4),turn),A[:,0:1])/math.sqrt(w)
                      for A,w in zip(marks,(2*p**3,anchor))])
    close(product(columns.T,columns),np.eye(2),"two fixed real names of unused work")
    close(columns[0],0.,"no overlap with the old name")
    close(product(columns.T,data[-1][:,None]),0.,"no overlap with any of the true field columns")
    m=4**n
    E=product(columns,columns.T)
    P=np.kron(np.eye(2),np.kron(np.eye(8)-E,np.eye(m)))
    co=q[0]/(2*p**3*a*p)
    sn=np.sqrt(1.-co*co)
    R=np.array([[co,-sn],[sn,co]])
    H=np.eye(len(U))+np.kron(np.diag([0.,1.]),np.kron(product(columns,R-np.eye(2),columns.T),np.eye(m)))
    W=product(H,U)
    close(product(W.T,W),np.eye(len(W)),"real orthogonality, continued polynomially in the derivative")
    close(product(P,W),product(W,P),"active planes and every unobserved direction are accounted for")
    close(product(W,P),product(U,P),"all old reports agree with the ordinary rule")
    close(np.trace(W-U),4*p*(np.trace(R)-2),"a price-dependent change outside every old marked history")
    return U,W


def unseen_address_test():
    U,T=uncovered_arm_operator((0.,0.))
    R,W=uncovered_arm_operator((.03,-.03))
    close(probability_cross(T,W),0.,"identical return data on the wrong source",3.e-10)
    real=np.trace(T-W)
    close(real,-4*.03/(p**2*a*p),"a second address call violates the relative law")
    need(np.linalg.matrix_rank(T-W,tol=1.e-9)==16,"the full comparison has twice the visible rank")
    print("unobserved old-address call, rank 16 versus 8, apparent zero, actual first moment",real,flush=True)


def extra_arm_slope(q,coef,n=1,show=False):
    """The complete spectral derivative of the altered and ordinary
    operators at the same chosen length in the block calculation.
    No synthesis claim for the new conditional hidden rotation.
    """
    L=48+6*(n-1)
    eps=1.e-18
    unit=64*p*p*(2*(anchor+sum(q))-1)
    change=4/(p**2*a*p)
    T=uncovered_arm_operator(q,n)[1]
    Z=thermal_sum(T,coef,L)
    gain=8*L*coef[L]*math.cos(L*ALPHA)/(BETA*Z)
    raw=[]
    for v0 in np.eye(2):
        A=uncovered_arm_operator(q+1j*eps*v0,n)[1]
        raw.append(np.log(thermal_sum(A,coef,L)).imag/(BETA*eps))
    raw=np.array(raw)
    close(raw/gain,[unit+change,unit],"full operator slopes with an extra physical change")
    if show:
        c=change/(2*unit+change)
        close(raw/raw.mean(),[1+c,1-c],"altered leading coefficient after full trace")
        print("extra call full heat response",n,"pairs",Z,"gain",raw.mean(),
              "limiting ratios",(raw/raw.mean()).tolist(),"metric residual",8*c/25,flush=True)
    return raw/raw.mean()


def second_old_name(q,n=1):
    """Same computation, same fields, same paid extra label on BOTH
    instruments. Replace its empty-address question by the second
    aligned old name. No extra evaluation of the field itself.
    """
    from scipy.linalg import block_diag
    data=paper_record(*q,n,True,True)
    V=data[6](product(data[3],np.kron(np.eye(16),data[4])))
    G=np.array([[a,-p],[p,a]])
    J=data[7][1]
    old=J[:,:1]/math.sqrt(anchor)
    u=product(J,data[-1][:,None])/math.sqrt(anchor)
    close(np.sum(u*u),1.,"the additional address has unit norm")
    close(np.sum(old*u),(-p**6-2*q[1])/anchor,"second projector sees only the second ruler")
    # Verify C on the new column directly from the complete two rotors.
    rotations=[]
    for t in q:
        w=t/(2*p**3*a*p)
        z0=np.sqrt(1-w*w)
        rotations.append(np.array([[w,-z0],[z0,w]]))
    R=product(np.kron(G[::-1],np.eye(2)),block_diag(*rotations),np.kron(G,np.eye(2)))
    W=product(np.kron(G.T,np.eye(4)),block_diag(np.eye(4),R),np.kron(G,np.eye(4)))
    C=product(W.T,np.diag([-1.]*4+[1.]*4),W)
    close(product(C,J),product(J,C),"address commutes with every returned sign")
    close(product(C,old),u,"same full C applied on the extra old name")
    D=product(np.eye(8)-2*product(old,old.T),np.eye(8)-2*product(u,u.T))
    M=np.kron(G,np.eye(8))
    N=product(M.T,block_diag(np.eye(8),D),M)
    Z=product(V,np.kron(N,np.eye(4**n)))
    return block_diag(data[0],V),block_diag(data[0],Z)


def second_old_slope(q,coef,n=1,show=False):
    eps=1.e-18
    L=48+6*(n-1)
    raw=[]
    C,T=second_old_name(q,n)
    Z=thermal_sum(T,coef,L)
    K=8*L*coef[L]*math.cos(L*ALPHA)/(BETA*Z)
    for direction in np.eye(2):
        U,W=second_old_name(q+1j*eps*direction,n)
        raw.append(np.log(thermal_sum(W,coef,L)).imag/(BETA*eps))
    raw=np.array(raw)
    u=64*p**2*(2*(anchor+sum(q))-1)
    extra=64*p**2*(p**6+2*q[1])/anchor**2
    close(raw/K,[u,u+extra],"full two-address trace with the same field call")
    if show:
        J=second_old_name((.003,-.003),n)
        r=len(T)//2
        close(C[:r,:r],T[:r,:r],"the entire issued old block is unchanged")
        close(J[0][:r,:r],J[1][:r,:r],"all substitutions at the measured address agree")
        need(np.linalg.matrix_rank(T-J[1],tol=1.e-9)==4*4**n,"two genuine physical comparisons on the same field word")
        need(np.linalg.matrix_rank(C-J[0],tol=1.e-9)==2*4**n,"only one address charged in the response")
        print("same field call, extra name",n,"pairs",Z,"gain",raw.mean(),
              "limiting ratios",(raw/raw.mean()).tolist(),"metric residual",-8/(25*(1+2*anchor**2)),flush=True)
    return raw/raw.mean()


def trace_by_agreement(U,n,j=1,keep=False):
    """The answer is read only on the original h after comparing
    the address to itself. There is a single coherent complement of
    equality. Auxiliary comparison gates are external to U.
    """
    N=len(U)
    m=N.bit_length()-1
    need(2**m==N and m>=2*n,"whole binary old name")
    g=np.ones((1,1))
    h=g.copy()
    # Exact per-wire comparison: d -> ancillary X^d v,
    # then an ordinary zero and a complementary golden zero.
    row=np.array([p,a])*np.array([a,p])
    close(row,[a*p,a*p],"erasure with a genuine golden ancillary bit")
    uniform=np.array([1.])
    for i in range(m):
        g=np.kron(g,np.array([a,p])[:,None])
        h=np.kron(h,np.array([a,p] if i>=m-2*n else [1.,0.])[:,None])
        uniform=np.kron(uniform,row)
    v=g[::-1]
    def takes(x,r):
        u=product(x,x.T,r)
        return np.hstack([r,u,r-u])
    before=takes(g,h)
    after=takes(v,h)
    A=np.eye(N)
    for _ in range(j):
        A=product(A,U)
    # s is the final work address; d holds input xor s. None of
    # these labels are read individually in the equality experiment.
    s=np.arange(N)[:,None]
    d=np.arange(N)[None,:]
    first=s^d
    state=A[s,first,None]*before[first,:]
    yes=state*(d==0)[:,:,None]
    responses=[]
    for part in (state,yes,state-yes):
        pieces=np.einsum("stb,sa,t->abst",part,after,uniform)
        if keep:
            # A complete earlier record of the input name makes these
            # amplitudes orthogonal. Trace it out at the end.
            by_input=pieces[:,:,s,first].sum(axis=2)
            responses.append(np.sum(by_input**2,axis=2))
        else:
            responses.append(np.sum(pieces,axis=(2,3))**2)
    probs=np.stack(responses,axis=1)
    mass0=float(probs[0,0,0])
    if keep:
        return probs
    # Polarize one optional binary comparison at a time. Intermediate
    # masses are never divided by the success of an individual branch.
    marked={0:math.sqrt(mass0)}
    need(marked[0]>1.e-12,"use the old return as a sign in this run")
    from itertools import product as choices
    for mask in range(1,8):
        set0=[i for i in range(3) if mask>>i&1]
        total=0.
        for signs in choices(range(3),repeat=len(set0)):
            idx=[0,0,0]
            for k,slot in enumerate(set0):
                idx[slot]=signs[k]
            total+=(-1)**signs.count(2)*probs[tuple(idx)]
        q0=(mask-1)&mask
        while q0:
            total-=marked[q0]*marked[mask^q0]
            q0=(q0-1)&mask
        root=math.sqrt(probs[tuple((mask>>k)&1 for k in range(3))])
        close(abs(total/(2*marked[0])),root,"joint yes, no and omitted returns",1.e-12)
        marked[mask]=math.copysign(root,total)
    common=(a*p)**(m-2*n)*(2*a*p)**(2*n)
    recovered=marked[7]/((a*p)**(2*m)*common)
    # Changes of sign from one number of turns to another are fixed by
    # comparing an unmarked return with a real intervening old test.
    pref=np.eye(N)
    sign=1
    for _ in range(j):
        previous=product(h.T,pref,h)[0,0]
        pref=product(pref,U)
        now=product(h.T,pref,h)[0,0]
        selected=previous*product(h.T,U,h)[0,0]
        signed_cross=now**2+selected**2-(now-selected)**2
        need(abs(signed_cross)>1.e-10,"positive phase calibration scale in this check")
        sign*=np.sign(signed_cross)
    result=sign*recovered
    close(result,np.sign(product(h.T,U,h)[0,0])**j*np.trace(A),
          "one coherent matching question measures the full signed trace",5.e-11)
    return result,probs


def single_agreement_test():
    # The negative control has exactly the same unmarked histories,
    # yet its first spectral difference is substantial.
    d0,d1=uncovered_arm_operator((0.,0.))
    e0,e1=uncovered_arm_operator((.03,-.03))
    bad=trace_by_agreement(d1,1,keep=True)
    first=[]
    for v0 in (d0,d1,e0,e1,-e1):
        r,P=trace_by_agreement(v0,1)
        first.append(float(r))
        if v0 is d1:
            need(abs(P[1,1,1]-bad[1,1,1])>1.e-7*P[1,1,1],
                 "unretired extra copy spoils the sum even on the equality branch")
    close(first[0],first[2],"ordinary opposite trace unchanged")
    close(first[1]-first[3],-4*.03/(p**2*a*p),"one golden address equality recovers the invisible change")
    close(first[3],first[4],"orientation remains a separate question")
    for T in [real_return_pair((0.,0.),kind,1)[0] for kind in (0,1,2)]+[d1,-d1]:
        for j in range(2,7):
            trace_by_agreement(T,1,j)
    for V in second_old_name((.003,-.003)):
        trace_by_agreement(V,1)
    for n0 in (1,2):
        trace_by_agreement(real_return_pair((.004,-.003),0,n0)[0],n0)
    print("twenty-seven returns, recovered first trace",first,"opposite difference",first[1]-first[3],flush=True)


    # Feedback term at a general finite cut, not inferred from matching
    # the heat. Intersect a straight and a complementary golden source.
    m=6
    g=np.ones(1)
    for _ in range(m):
        g=np.kron(g,[a,p])
    bell=np.diag(g*g[::-1])
    close(bell,(a*p)**m*np.eye(len(g)),"equal two-register branch, no success renormalization")
    for T in (d0,d1):
        kept=np.diag((np.arange(len(T))%5<2).astype(float))
        lost=np.eye(len(T))-kept
        A=product(lost,T,kept)
        F=product(A.T,A)
        x=bell
        f=np.eye(len(F))
        for j in range(1,7):
            x=product(A if j%2 else A.T,x)
            f=product(f,F)
            close(np.sum(x*x)/(a*p)**(2*m),np.trace(f),
                  "response of retained name and feedback determinant powers")
    # Convergent in the domain of Sk3, compare separately with a full
    # dense determinant at a deliberately nonconstant test cut.
    test=.125
    res=0.
    f=np.eye(len(F))
    for j in range(1,22):
        f=product(f,F)
        res+=test**j*np.trace(f)/j
    close(res,-math.log(det(np.eye(len(F))-test*F)),
          "unrelated check of the full feedback prescription",1.e-12)


def three_mass_probe(U,n,signed_target=None):
    """Prepare two independent, oppositely oriented golden registers.
    The old return, its single coherent complement and omission are
    the only variants. No individual address is observed."""
    M=len(U)
    m=M.bit_length()-1
    need(2**m==M,"binary paid memory")
    g=np.ones(1)
    h=g.copy()
    for i in range(m):
        g=np.kron(g,[a,p])
        h=np.kron(h,[a,p] if i>=m-2*n else [1.,0.])
    raw=np.outer(g,g[::-1])
    name=np.arange(M)
    i,j=np.meshgrid(name,name,indexing="ij")
    diff=i^j
    decoded=raw[i,diff]
    hit=decoded*(j==0)
    matched=hit[i,diff]
    k=(a*p)**(2*m)
    close(np.sum(matched**2),M*k,"retained weight of all successful comparisons",1.e-12)
    selected=product(np.outer(h,h),matched)
    out=[product(U,t) for t in (matched,selected,matched-selected)]
    masses=[np.sum(t*matched)**2 for t in out]
    tagged=[np.sum((t*matched)**2) for t in out]
    m0,mp,mm=masses
    need(mp>0,"an old return is visible")
    result=(m0+mp-mm)/(2*k*math.sqrt(mp))
    scale=float(np.sum(h*product(U,h[:,None])[:,0]))
    close(result,np.sign(scale)*np.trace(U),"three joint probabilities give signed first harmonic",2.e-10)
    if signed_target is not None:
        close(result,signed_target,"alternative reconstruction of the full signed first trace",2.e-10)
    # No global normalization from one successful branch is used.
    close(np.array(masses),k*k*np.array([np.trace(U),scale,np.trace(U)-scale])**2,
          "joint old, absent, other probabilities",1.e-13)
    return result,np.array(masses),np.array(tagged)


def three_mass_check():
    old,extra=uncovered_arm_operator((0.,0.))
    other,peer=uncovered_arm_operator((.03,-.03))
    r0,coin,recorded=three_mass_probe(extra,1)
    r1,coin2,_=three_mass_probe(peer,1)
    close(r0-r1,-.03*4/(p**2*a*p),"hidden action is detected by the three masses")
    need(abs(recorded[0]-coin[0])>coin[0]/2,"extra input label spoils the trace")
    close(three_mass_probe(-extra,1)[1],coin,"common sign cancels in every probability")
    close(three_mass_probe(old,1)[0],three_mass_probe(other,1)[0],"the target has no opposite change")
    for n in (1,2):
        for flag in (0,1,2):
            W=real_return_pair((.004,-.003),flag,n)[0]
            three_mass_probe(W,n,trace_by_agreement(W,n)[0])
        for T in second_old_name((.003,-.003),n):
            three_mass_probe(T,n)
    # A two-turn instance with zero ordinary two-turn overlap.
    # Probe every branch of the joint old test instead.
    s=math.sqrt(.5)
    U=np.eye(4)
    U[:2,:2]=np.array([[s,-s],[s,s]])
    h=np.array([1.,0.,0.,0.])
    R=np.outer(h,h)
    masks=[np.eye(4),R,np.eye(4)-R]
    close(product(U,U)[0,0],0.,"an unobserved old return really vanishes")
    g=np.kron([a,p],[a,p])
    omega=np.diag(g*g[::-1])
    vals=np.array([[np.sum(product(U,x,U,y,omega)*omega)**2 for x in masks] for y in masks])
    ref=np.array([[np.trace(product(U,x,U,y)) for x in masks] for y in masks])
    close(vals,(a*p)**8*ref**2,"matched pair retains all second moments even at an old zero")
    # Real polarization with the known positive all-hit reference.
    # a0=both tested, a1,a2=one omitted, a3=both omitted.
    t=vals[np.ix_([1,0,2],[1,0,2])]
    a0=math.sqrt(t[0,0])
    a1=(t[0,0]+t[0,1]-t[0,2])/(2*a0)
    a2=(t[0,0]+t[1,0]-t[2,0])/(2*a0)
    signs=np.array([1.,1.,-1.])
    a3=(np.sum(t*np.outer(signs,signs))-2*a1*a2)/(2*a0)
    close(np.trace(product(U,U)),2.,"nonzero second trace")
    close(a3/(a*p)**4,np.trace(product(U,U)),"recovery without nonzero second overlap")
    print("three raw masses, first trace of 64 paid names",coin.tolist(),r0,
          "other",coin2.tolist(),r1,"opposite",r0-r1,"stored copy",recorded[0],flush=True)


def paid_report_span(progs,n):
    """Reachability AND observability from the one old preparation,
    using only actual next turns, optional readings of the reported
    status and pair, and the final question about the old state.
    """
    from scipy.linalg import qr
    width=len(progs[0])
    h=np.eye(width//(4**n))[:,0:1]
    for _ in range(2*n):
        h=np.kron(h,np.array([a,p])[:,None])
    idx=np.arange(width)
    gates=[((idx&3)==i)[:,None]*(idx//(width//2)==z)[:,None]
           for z in range(2) for i in range(4)]
    def directions(back):
        states=h
        previous=np.zeros_like(h)[:,:0]
        for length in range(width+1):
            candidates=[]
            for U in progs:
                if back:
                    # Adjoint traversal of a forward word with a final h.
                    cols=np.hstack([g*states for g in gates])
                    candidates.append(product(U.T,cols))
                else:
                    active=product(U,states)
                    candidates.extend([g*active for g in gates])
            previous=np.hstack([previous,states])
            if previous.shape[1]==width:
                return previous,length
            B=np.hstack(candidates)
            for _ in range(2):
                B-=product(previous,previous.T,B)
            Q,R,_=qr(B,mode="economic",pivoting=True)
            scales=np.abs(np.diag(R))
            need(np.all((scales<1.e-9)|(scales>5.e-8)),"test has a resolved spectral gap")
            count=int(np.sum(scales>1.e-9))
            if not count:
                return previous,length
            states=Q[:,:count]
        raise ValueError("finite span must stabilize")
    X,steps=directions(False)
    L,exits=directions(True)
    P=product(X,X.T)
    close(product(L,L.T),P,"forward and backward reachable through the issued names",1.e-8)
    cross=product(L.T,X)
    close(product(cross.T,cross),np.eye(len(cross)),"reachable space also observed by the same questions",1.e-8)
    for U in progs:
        close(product(P,U),product(U,P),"reduction of all actual turns",1.e-8)
        phone=product(L.T,U,X)
        A=np.linalg.solve(cross,phone)
        B=product(X.T,U,X)
        close(A,B,"matrix on the minimal history space",2.e-8)
    return X,P,steps,exits


def probe_quotient_instance(q,branch,extra=False):
    """Two addressed real rotors. The additional option uses the other
    determinant component of O(2) while keeping the same old scalar.
    """
    from scipy.linalg import block_diag
    if not extra:
        return real_return_pair(q,branch,1)[0]
    G=np.array([[a,-p],[p,a]])
    rots=[]
    for i,v in enumerate(q):
        t=v/(2*p**3*a*p)
        b=np.sqrt(1-t*t)
        H=np.array([[t,-b],[b,t]])
        if i+1==extra:
            H=H*np.array([1.,-1.])
        rots.append(H)
    R=product(np.kron(G[::-1],np.eye(2)),block_diag(*rots),np.kron(G,np.eye(2)))
    W=product(np.kron(G.T,np.eye(4)),block_diag(np.eye(4),R),np.kron(G,np.eye(4)))
    C=product(W.T,np.diag([-1.]*4+[1.]*4),W)
    o=np.eye(8)[:,:1]
    u=C[:,:1]
    D=product(np.eye(8)-2*product(o,o.T),np.eye(8)-2*product(u,u.T))
    N=product(np.kron(G.T,np.eye(8)),block_diag(np.eye(8),D),np.kron(G,np.eye(8)))
    usual=paper_record(*q,1,True,True)
    if branch==0:
        U=product(usual[3],np.kron(N,usual[4]))
    else:
        U=paired_receipt(N,usual[7],branch==2)
    check=real_return_pair(q,branch,1)[0]
    close(u[0],1-2*(anchor+sum(q)),"old calibration unchanged")
    close(np.trace(U),np.trace(check),"same first trace at the same physical address")
    return U


def paid_report_quotient():
    """Unobservable directions contribute a constant to Z. Removing
    them does not make the two normalized field coefficients equal."""
    eps=1.e-18
    probes=np.array([[0.,0.],[p**6,0.],[2*p**6,0.],[0.,p**6],[0.,2*p**6]])
    for branch in (0,1,2):
        progs=[probe_quotient_instance(q,branch) for q in probes]
        others=[probe_quotient_instance(probes[0],branch,i) for i in (1,2)]
        first,_,_,_=paid_report_span(progs[:1],1)
        need(first.shape[1]==(16 if branch==0 else 32),"minimal real dimension for one field")
        X,P,before,after=paid_report_span(progs,1)
        Z,Pall,steps,exits=paid_report_span(progs+others,1)
        need(X.shape==(64,48) and Z.shape==(64,64),"same minimum for the three observable laws")
        off=np.eye(64)-P
        for U in progs[1:]:
            close(product(off,U-progs[0]),0.,"the truly inaccessible action is a constant",2.e-8)
        unit=64*p**8
        whole=[]
        part=[]
        for direction in np.eye(2):
            U=probe_quotient_instance(1j*eps*direction,branch)
            dU=U.imag/eps
            close(product(P,dU,P),dU,"no first variation left outside all possible old reports",1.e-8)
            M=product(X.T,U,X)
            full=U
            visible=M
            for j in range(1,7):
                close(np.trace(full).imag/eps,np.trace(visible).imag/eps,
                      "same actual relative harmonic derivatives",2.e-7)
                if j==1:
                    whole.append(np.trace(full).imag/eps)
                    part.append(np.trace(visible).imag/eps)
                full=product(full,U)
                visible=product(visible,M)
        coef=np.array(part)/np.mean(part)
        tilt=[0.,.5-3*math.sqrt(5)/10,(14-4*math.sqrt(5))/29][branch]
        close(coef,[1+tilt,1-tilt],"the mismatch is in the minimal measured system itself",2.e-8)
        close(whole,part,"unchanged field coefficients before division by the actual Z",2.e-8)
        if branch==0:
            close(whole,[unit,unit],"original leading slope")
        print("all reported changes on the accessible space",branch,
              "one/five/seven ranks",first.shape[1],X.shape[1],Z.shape[1],
              "word lengths",before,after,steps,exits,"slopes",coef.tolist(),flush=True)
        measured_minimum(progs,branch,48)
        measured_minimum(progs+others,branch,64)
        if branch==0:
            # Independent two-tape control for the invariant-span argument.
            U=real_return_pair(probes[0],branch,2)[0]
            long,_,_,_=paid_report_span([U],2)
            need(long.shape==(256,64),"all 4^2 tapes are attainable in the old work plane")


def measured_minimum(progs,branch,r):
    """Choose actual diagnostic histories, then use only their squared
    readings for the rank witness and the visible first harmonic.
    Two turns on each side suffice on this finite test."""
    from scipy.linalg import qr
    from itertools import product as words
    width=len(progs[0])
    h=np.kron(np.eye(width//4)[:,0],np.kron([a,p],[a,p]))[:,None]
    indices=np.arange(width)
    masks=[((indices&3)==i)[:,None]*(indices//(width//2)==s)[:,None]
           for s in range(2) for i in range(4)]
    specs=list(words(range(len(progs)),range(8)))
    def basis(back):
        paths=[()]
        states=[h]
        for i,d0 in specs:
            q=progs[i]
            def apply0(v):
                return product(q.T,v*masks[d0]) if back else product(q,v)*masks[d0]
            w=apply0(h)
            paths.append(((i,d0),))
            states.append(w)
            for j,e in specs:
                val=product(progs[j].T,w*masks[e]) if back else product(progs[j],w)*masks[e]
                paths.append(((i,d0),(j,e)))
                states.append(val)
        raw=np.hstack(states)
        norms=np.linalg.norm(raw,axis=0)
        Q,R,ix=qr(raw/np.maximum(norms[None,:],1.e-6),mode="economic",pivoting=True)
        s=np.abs(np.diag(R))
        need(s[r-1]>1.e-6 and (r==width or s[r]<1.e-8),"chosen real histories span their actual dimension")
        chosen=[paths[j] for j in ix[:r]]
        def take(path,choices):
            x=h
            if 2 in choices[len(path):]:
                return np.zeros_like(x)
            for (i,mask),opt in zip(path,choices):
                gate=[1.,masks[mask],~masks[mask]][opt]
                x=product(progs[i].T,x*gate) if back else product(progs[i],x)*gate
            return x
        columns=np.hstack([take(path,choices) for choices in words(range(3),repeat=2) for path in chosen])
        return [[i for i,k in path] for path in chosen],columns
    left,L=basis(True)
    right,X=basis(False)
    # The direct controls below transmit only three squared masses for
    # each old split, even when a programme is called more than once.
    from functools import lru_cache
    @lru_cache(None)
    def unmarked(word):
        if len(word)==0:
            return h
        return product(progs[word[-1]],unmarked(word[:-1]))
    @lru_cache(None)
    def joint(word):
        if len(word)<2:
            return 1.
        x=product(h.T,unmarked(word))[0,0]
        y=product(h.T,unmarked(word[:-1]))[0,0]*product(h.T,unmarked(word[-1:]))[0,0]
        old=x*x+y*y-(x-y)**2
        need(abs(old)>1.e-14,"nonzero sign control for this finite list of actual mixed histories")
        return np.sign(old)*joint(word[:-1])
    def measured(mid):
        ticks=() if mid is None else (mid,)
        rates=product(L.T,X if mid is None else product(progs[mid],X))**2
        sign=np.array([[joint(tuple(y)+ticks+tuple(reversed(x))) for y in right] for x in left])
        return sign*signed_probability_box(rates,r)
    matrix=measured(None)
    scaling=np.sqrt(np.maximum(np.sum(matrix**2,axis=1),1.e-200))
    matrix=matrix/scaling[:,None]
    scale2=np.sqrt(np.maximum(np.sum(matrix**2,axis=0),1.e-200))
    matrix=matrix/scale2[None,:]
    sv=np.linalg.svd(matrix,compute_uv=False)
    need(sv[-1]>1.e-8,"an actually measured full rank minor")
    result=[]
    for j in range(len(progs)):
        req=measured(j)/scaling[:,None]/scale2[None,:]
        result.append(np.trace(np.linalg.solve(matrix,req)))
        if r==width:
            close(result[-1],np.trace(progs[j]),"complete signed trace from probabilities after five actual turns",2.e-7)
    fresh=np.array(result)-result[0]
    true=np.array([np.trace(A-progs[0]) for A in progs])
    close(fresh,true,"every field increment recovered without any rank premise on changes",2.e-7)
    print("history minimum from probabilities",branch,r,"normalized min singular",sv[-1],
          "center trace",result[0],"increments",fresh.tolist(),"max error",max(abs(fresh-true)),flush=True)



def signed_probability_box(rates,r):
    """No division by a small unmarked history. Align the reconstructed
    subarrays by the minimal maximum residual of whole = yes + no."""
    b=rates.reshape(3,3,r,3,3,r).transpose(0,1,3,4,2,5)
    # At level j each node contains 3^j real numbers up to one sign.
    t=np.sqrt(b).reshape(81,1,r,r)
    for level in range(4):
        u=t.reshape(-1,3,3**level,r,r)
        s,x,y=u[:,0],u[:,1],u[:,2]
        opt=np.full_like(s[:,:1],np.inf)
        v=np.zeros_like(x)
        w=np.zeros_like(y)
        for e,d in [(1,1),(1,-1),(-1,1),(-1,-1)]:
            loss=np.max(np.abs(s-e*x-d*y),axis=1,keepdims=True)
            new=loss<opt
            v=np.where(new,e*x,v)
            w=np.where(new,d*y,w)
            opt=np.minimum(loss,opt)
        need(np.max(opt)<3.e-12,"unpartitioned amplitude agrees with both signed children on the whole box")
        t=np.concatenate([s,v,w],axis=1)
    t=t.reshape(3,3,3,3,r,r)
    close(t*t,b,"recovered real box reproduces every probability",1.e-13)
    for j in range(4):
        u=np.moveaxis(t,j,0)
        close(u[0],u[1]+u[2],"all omissions and complements are consistent",3.e-12)
    reference=t[0,0,0,0]
    need(np.min(np.abs(reference))>1.e-10,"nonzero reference in the ordinary calibration word")
    return t[1,1,1,1]*np.sign(reference)


def compatible_factors():
    """First coefficients in the four fixed clocks, per four-fold
    multiplicity.  No four-name component is omitted on a regular clock.
    """
    delta = p**3
    c4 = 2*delta**2-1
    g = np.array([4*delta**3-3*delta, delta])
    bare = 4*p**2-delta-g
    first = 4*p**4+delta+g
    last = np.full(2,4*p**4-1-c4)
    ab = np.stack([first,last,first+bare,last+bare])
    c = (ab[:,0]-ab[:,1])/(ab[:,0]+3*ab[:,1])
    close(c, [(6-4*math.sqrt(5))/11,0.,0.,.5-math.sqrt(5)/6],
          "the two different laws which agree on all compatible readings")
    need(np.min(ab)>0., "nondegenerate field gains on all four clocks")
    return ab,c


def compatible_matrices(q,n):
    """Status is z. On the two physical spin realizations, the
    pre-contact operator is the SAME paid minus word of Pa4.
    """
    data = paper_record(*q,n,True,True)
    N,frame,shift = data[2],data[7],data[6]
    W = paired_receipt(N,frame,True)
    names = np.arange(64)
    z = (names >> 5)
    parity = (names ^ (names >> 1)) & 1
    one = (1-2*parity)[:,None]*W
    two = (1-2*z)[:,None]*one
    actual = [shift(M) for M in (one,two,W)]
    v = np.array([0.,-p**6])-2*q
    ab = compatible_factors()[0]
    constant0 = 4*p**2
    constant1 = constant0-2-2*math.cos(4*ALPHA)
    const = np.array([constant0,constant1,constant0+4*p,constant1+4*p])*8
    t = np.array([np.trace(A) for A in actual])
    allfour = np.r_[t[:2],t[:2]+t[2]]
    expected = const+ab@(-4*np.array([2*p**3,anchor])+4*v.sum()*v)
    close(allfour,expected,"actual unnormalised first traces on all names")
    return actual,allfour


def compatible_slope(q,coef,n=1,report=False):
    """All clock modes in the displayed truncation.  Analytical control
    of higher terms is in (Co9). L here is the block model only.
    """
    q = np.asarray(q)
    L = 42+6*(n-1)
    eps = 1.e-18
    def value(v):
        actual,t = compatible_matrices(v,n)
        h = np.array([thermal_sum(A,coef,L) for A in actual])
        return 4*np.r_[h[:2],h[:2]+h[2]],4*t
    Z,first = value(q)
    dfirst,deriv = [],[]
    for e in np.eye(2):
        hot,f = value(q+1j*eps*e)
        dfirst.append(f.imag/eps)
        deriv.append(np.log(hot).imag/(BETA*eps))
    grad = np.array(deriv).T
    v = np.array([0.,-p**6])-2*q
    b,c = compatible_factors()
    target = -32*(v.sum()*b+(b@v)[:,None])
    close(np.array(dfirst).T,target,"derivatives on both actual ruler addresses")
    K = 8*L*coef[L]*math.cos(L*ALPHA)/(BETA*Z)
    close(grad/K[:,None],target,"log of the whole partition including both sectors")
    gain = grad.mean(axis=1)
    need(np.min(abs(gain))>0., "actual compatible gains are invertible")
    answer = grad/gain[:,None]
    if not np.any(q):
        close(answer[:,0],1+c,"four normalized limits with a common calibration")
    if report:
        print("Compatible returns: n,L",n,L,"t1",first.tolist(),"gains",gain.tolist(),
              "weights",answer.tolist(),flush=True)
    return answer


def compatible_quaternion(regular):
    """Left i,j in the two actual representations, not formal controls."""
    if regular:
        ids=np.arange(8)  # (-1)^a i^t j^u coded by (a,u,t)
        I=np.eye(8)[:,(ids^1)^(4*(ids&1))]
        J=np.eye(8)[:,(ids^2)^(4*((ids^(ids>>1))&1))]
        C=np.eye(8)[:,ids^4]
    else:
        I=np.array([[0,-1,0,0],[1,0,0,0],[0,0,0,-1],[0,0,1,0]],float)
        J=np.array([[0,0,-1,0],[0,0,0,1],[1,0,0,0],[0,-1,0,0]],float)
        C=-np.eye(4)
    unit=np.eye(len(I))
    close(product(I,I),C,"central square, physical spin space")
    close(product(J,J),C,"second central square")
    for z in (0,1):
        words=[]
        for command in ("XXXXYYYY","XYXXXYYY"):
            M=unit
            for op in command:
                M=product(J if op=="Y" else I if z else unit,M)
            words.append(M)
        close(words[0],unit,"eight first operations, on both controls")
        close(words[1],C if z else unit,"eight second operations: relative operation")
    return I,C


def compatible_readout_test():
    """Optimal joint effects see no chronological choice.  A single
    erasing interference distinguishes them; it loses the old bit.
    """
    coef=thermal_coefficients(96)[0]
    for n in (1,2):
        compatible_slope(np.zeros(2),coef,n,True)
    for q in (np.array([.011,-.013]),np.array([-.009,.017])):
        compatible_slope(q,coef)
    A,B,W=compatible_matrices(np.array([.011,-.013]),1)[0]
    for turn in (A,B,W):
        close(product(turn.T,turn),np.eye(64),"complete turn")
    close(B[:32],A[:32],"every joint input, status zero")
    close(B[32:],-A[32:],"every joint input, status one")
    # A maximal reference.  Both possibilities for either status
    # have probability one half including every occupied direction.
    u=A.ravel()/8
    v=B.ravel()/8
    close(np.sum(u*v),0.,"the erasing comparison distinguishes the two turns perfectly")
    T=np.array([np.sum(u[:2048]**2),np.sum(u[2048:]**2)])
    close(T,[.5,.5],"two old status masses")
    for sign in (1,-1):
        chi=np.array([math.sqrt(.5),sign*math.sqrt(.5)])
        close(chi**2,T,"a sharp interference outcome cannot recover the old bit")
    for e in (0.,1.e-6,.071,.5):
        sa,ca=math.sqrt(e),math.sqrt(1-e)
        # Binary noisy status followed by a complementary observation.
        effects=np.array([[ca,sa],[ca,-sa],[sa,ca],[sa,-ca]])/math.sqrt(2.)
        close(product(effects.T,effects),np.eye(2),"joint measurement including both mistakes")
        probs=product(effects,np.array([[1.,1.],[1.,-1.]])/math.sqrt(2.))**2
        close(abs(probs[:,0]-probs[:,1]).sum()/2,2*math.sqrt(e*(1-e)),
              "tight tradeoff for a balanced old input")
    print("Compatible effects: four clocks, erasing vs retained status verified",flush=True)


def compatible_literal(word,N,frame,axis):
    """One actual four-work-address word. Apply all forward letters
    and the two spin contacts in physical time. Track both environment
    ports and every gross arrow. No eight-letter stage is inserted.
    """
    from scipy.sparse import csr_matrix
    G=np.array([[a,-p],[p,a]])
    z,t,l,r,s=16,8,4,2,1
    names=np.arange(32)
    status=names//z
    parity=(names^(names>>1))&1
    def inv(i):
        return [(0,i),(-1,i),(0,i)]
    # Decode. On distinct addressable wires execute the two first
    # flips together. Both permutations are paid on every arrow.
    pre=[(0,r+s),(-1,r),(-1,s),(0,s),(s,z),(z,s),(s,z)]
    code=[(z,r),(r,z),(0,r)]
    half=[(l,s),(r,s)]+inv(s)+[(r,s),(-1,s),(l,s)]
    back=[(l,s)]+inv(s)+[(r,s),(-1,s),(r,s),(l,s)]
    head=pre+word+code+half+[(s,z)]+back+[(s,z)]
    tail=[(z,r),(z,s),(s,z)]
    W=paired_receipt(N,frame,True)
    fresh=np.kron(np.eye(8),np.kron(G[:,0:1],G[:,0:1]))
    for regular in (False,True):
        H,C=compatible_quaternion(regular)
        k=len(H)
        unit=np.eye(k)
        dim=32*k
        base=np.eye(32)
        def gate(op):
            i,j=op
            if i==-2:
                return np.where((np.arange(dim)//k&j)[:,None],
                                np.kron(base,H),np.eye(dim))
            if i==-1:
                A=a*base+p*np.where((names&j)[:,None],1.,-1.)*base[names^j]
            elif i==0:
                A=base[names^j]
            else:
                A=base[names^np.where(names&i,j,0)]
            return np.kron(A,unit)
        U0=np.kron(W,unit)
        old=np.kron(fresh,unit)
        matrices=[]
        prices=[]
        for variant in (0,1):
            change=[(s,r)]
            pulses=[(-2,r)]*2
            order=head+(change+pulses if variant else pulses+change)+tail
            need(len(order)==len(word)+34 and len(order)%2==0,"exact compatible contact clock")
            seed=np.array([bin(j//k).count("1")%2 for j in range(2*dim)])
            color=seed.copy()
            hist=np.zeros(16,dtype=int)
            M=np.eye(dim)
            for i,operation in enumerate(order):
                A=csr_matrix(gate(operation))
                M=A.dot(M)
                if i==len(order)-2:
                    present=product(M,old)
                    close(present[:dim//2],0.,"the old status wire really is blank")
                row,col=A.nonzero()
                amp=A.data
                need(np.array_equal(amp,A.toarray()[row,col]),"one arrow per cell")
                row,col,amp=np.concatenate([np.stack((row+x*dim,col+y*dim,
                              abs(amp)*abs(G[x,y]))) for x in range(2) for y in range(2)],axis=1)
                row=row.astype(int)
                col=col.astype(int)
                powers=np.rint(2*np.log(amp)/math.log(p)).astype(int)
                close(amp,p**(.5*powers),"all arrow exponents")
                new=np.full(2*dim,-1)
                new[row]=color[col]^(powers%2)
                need(np.all(new>=0) and np.all((color[col]^new[row])==powers%2),
                     "both ports, including spin and every occupied address")
                twice=powers+4+color[col]+new[row]
                need(not np.any(twice%2),"integer work per processed arrow")
                hist+=np.bincount(twice//2,minlength=len(hist))
                color=new
            close(color,seed,"the color closes on this actual clock")
            pulse=np.where((parity^(variant*status))[:,None,None],C,unit)
            want=np.einsum("nij,njp->nip",pulse,U0.reshape(32,k,dim)).reshape(dim,dim)
            close(M,want,"all occupied inputs after two actual contacts")
            matrices.append(M)
            prices.append((len(order),int(hist.sum()),int(hist@np.arange(len(hist)))))
        close(prices[0],prices[1],"same duration, number of arrows, gross work")
        relative=np.where(status[:,None,None],C,unit)
        close(matrices[1],np.einsum("nij,njp->nip",relative,
                  matrices[0].reshape(32,k,dim)).reshape(dim,dim),"eight commands only as a test")
        if regular:
            # All eight central names may be read if chi need not survive.
            y=matrices[0][dim//2]
            close(np.sum(matrices[1][dim//2]*y),0.,"one sharp oriented name distinguishes")
        else:
            close(matrices[0][:dim//2],matrices[1][:dim//2],"old block zero")
            close(matrices[0][dim//2:],-matrices[1][dim//2:],"old block one")
        print("Compatible literal",axis,k,"clock, arrows, gross",prices[0],
              "first traces",list(map(float,map(np.trace,matrices))),flush=True)


def golden_shift_mod4(data,u,mask,inverse=False):
    """Act on columns, in the free basis 1,a,p,ap.  The final axis
    holds the four integral coefficients throughout, with a^4=1-a^2.
    """
    row=np.arange(len(data))
    sign=np.array([(-1)**(bin(int(i)&mask).count("1")+int(inverse)) for i in row])
    need(bin(u&mask).count("1")%2==1,"a genuine conjugate of a G letter")
    def times_a(v):
        i,j,k,l=np.moveaxis(v,-1,0)
        return np.stack([l,i,j-l,k],axis=-1)
    return (times_a(data)+times_a(times_a(data*sign.reshape(
            (len(row),)+(1,)*(data.ndim-1))))[row^u])%4


def absolute_golden_row(row):
    """Choose between the two signs of a complete row.  Its sum is
    sufficient.  No supplied clock length, membership search or trajectory.
    """
    s=row.sum(axis=0)%4
    parity=s[1]%2
    need(np.array_equal(s%2,[1-parity,parity,parity,0]),"parity of the true sum")
    def times_a(t):
        i,j,k,l=t
        return np.array([l,i,j-l,k])
    t=times_a(s)+times_a(times_a(s)) if parity else s
    result=(t[0]+t[2])%4
    need(result in (1,3),"total sign against the mod four identity")
    return 1 if result==1 else -1


def absolute_golden_test():
    """Exact residue replay. Independently multiply physical letters
    (no affine stripping, no parity lists supplied to the recovery).
    """
    rng=np.random.default_rng(672914)
    count=0
    for m in range(1,6):
        k=2**m
        ids=np.arange(k)
        gold=np.zeros((k,k,4),dtype=np.int64)
        gold[:,:,0]=np.eye(k,dtype=np.int64)
        def check(data):
            nonlocal count
            for r in data:
                need(absolute_golden_row(r)==1 and absolute_golden_row((-r)%4)==-1,
                     "recover the actual sign of every row and reject its opposite")
                count+=1
        check(gold)
        for step in range(1,122):
            bit=1<<int(rng.integers(m))
            gate=int(rng.integers(6))
            if gate<3:
                i,j,h,l=np.moveaxis(gold,-1,0)
                # Separate physical G, evaluated directly at a^4=1-p.
                left=np.stack([l,i,j-l,h],axis=-1)
                right=np.stack([h,l,i-h,j-l],axis=-1)
                sign=np.where(ids&bit,1,-1)
                gold=(left+sign[:,None,None]*right[ids^bit])%4
            elif gate==3 or m==1:
                gold=gold[ids^bit]
            else:
                other=1<<int(rng.integers(m))
                if other==bit:
                    other=1 if bit>1 else 2
                gold=gold[ids^np.where(ids&other,bit,0)]
            if step in (1,2,5,9,15,20,33,58,76,120,121):
                check(gold)
                check(gold.transpose(1,0,2))
    # All affine polarities on all seven shift directions contribute
    # simultaneously. These physical conjugates need not commute.
    work=np.zeros((8,8,4),dtype=np.int64)
    work[:,:,0]=np.eye(8,dtype=np.int64)
    for u in range(1,8):
        for mask in range(1,8):
            if bin(mask&u).count("1")%2:
                for reverse in (True,False,False):
                    work=golden_shift_mod4(work,u,mask,reverse)
                    check(work)
    print("Absolute sign mod four: rows and their negatives",count,
          "including every shift and both orientations",flush=True)


def read_absolute_eight():
    """Recover the actual two-port 14-command operator, including ALL
    regular names, from exact probabilities.  No matrix entries or input
    signs are given to the inversion. Application 15 is a known bijection.
    """
    from math import isqrt
    I,J=np.eye(8,dtype=int),np.arange(8)
    left_i=I[:,(J^1)^(4*(J&1))]
    left_j=I[:,(J^2)^(4*((J^(J>>1))&1))]
    X=np.block([[I,0*I],[0*I,left_i]])
    Y=np.kron(np.eye(2,dtype=int),left_j)
    # Integral arithmetic, never reduce the measured probabilities
    # modulo four. Only the final choice of the common sign uses residues.
    one=np.array([1,0,0,0],dtype=np.int64)
    aa=np.roll(one,1)
    pp=np.roll(one,2)
    def mul(a,b):
        out=np.zeros(np.broadcast_shapes(a.shape[:-1],b.shape[:-1])+(7,),dtype=np.int64)
        for i in range(4):
            out[...,i:i+4]+=a[...,i,None]*b
        for k in (6,5,4):
            out[...,k-4]+=out[...,k]
            out[...,k-2]-=out[...,k]
        return out[...,:4]
    def golden(u,v):
        return np.stack([mul(aa,u)-mul(pp,v),mul(pp,u)+mul(aa,v)])
    def sqrt_lift(r):
        # For these calibrated arrows, a coefficient is even or odd in a.
        # Recover an unoriented root via the norm down to the integers.
        need(not r[1] and not r[3],"pure parity at a basis endpoint")
        for odd in (0,1):
            u,v=(int(r[0]),int(r[2])) if not odd else (int(r[0]+r[2]),int(r[0]))
            n=u*u-u*v-v*v
            if n<0 or isqrt(n)**2!=n:
                continue
            for norm in (isqrt(n),-isqrt(n)):
                top=2*u-v-2*norm
                if top<0 or top%5 or isqrt(top//5)**2!=top//5:
                    continue
                y=isqrt(top//5)
                if y:
                    x=(v+y*y)//(2*y)
                elif u>=0:
                    x=isqrt(u)
                else:
                    continue
                w=np.roll(one*x+pp*y,odd)
                if np.array_equal(mul(w,w),r):
                    return w
        raise AssertionError("no exact square root for the measured basis name")
    def right(g,k):
        # g i^k, with g=(-1)^a i^t j^u and i^4=1.
        return (g&2)|(((2*(g//4)+(g&1)+(-k if g&2 else k))%4)//2*4)|((g+k)&1)
    def recover(prob):
        # Read y,g on a definite work wire or on its first two turns,
        # then link the four possible g's with only a controlled i.
        P0,P1,P2=prob[0,0]
        double=4*mul(pp,P1)+P0-P2
        need(not np.any(double%2),"exact double product from the first three preparations")
        Q=mul(mul(one+pp,one+pp),P1+mul(pp,P0)-double//2)
        out=np.zeros((2,8,2,4),dtype=np.int64)
        sizes=[]
        for y in range(2):
            support=[]
            for g in range(8):
                r,t=sqrt_lift(P0[y,g]),sqrt_lift(Q[y,g])
                def rowfit(t):
                    b=mul(aa,r)+mul(pp,t)
                    return np.array_equal(mul(b,b),P1[y,g])
                if not rowfit(t):
                    t=-t
                need(rowfit(t),"two absolute components define a signed row up to sign")
                out[y,g]=np.stack([r,t])
                if np.any(out[y,g]):
                    support.append(g)
            need(len(support)>0,"no absent work row")
            sizes.append(len(support))
            first=support[0]
            for other in support[1:]:
                found=False
                for g,h in ((first,other),(other,first)):
                    k=next(i for i in range(1,4) if right(h,i)==g)
                    for e in (0,1):
                        l,r=out[y,g],out[y,h]
                        f=mul(aa,l[0])+mul(pp,l[1]) if e else l[0]
                        u=-mul(pp,r[0])+mul(aa,r[1]) if e else r[1]
                        if not (np.any(f) and np.any(u)):
                            continue
                        matches=[]
                        for sign in (1,-1):
                            branch=mul(aa,f)+sign*mul(pp,u)
                            if np.array_equal(mul(branch,branch),prob[k,e,1,y,g]):
                                matches.append(sign)
                        need(len(matches)==1,"one measured sign between spin addresses")
                        out[y,other]*=matches[0]
                        found=True
                        break
                    if found:
                        break
                need(found,"fixed bit and one optional golden rotation link the old names")
            out[y]*=absolute_golden_row(out[y].sum(axis=0))
        return out,sizes
    for program in ("XXXXYYYY","XYXXXYYY"):
        clock=np.eye(16,dtype=np.int64).reshape(2,8,16,1)*one
        for op in "G"+program+"XXGXX":
            if op=="G":
                clock=golden(*clock)
            else:
                clock=np.einsum("ij,jkl->ikl",X if op=="X" else Y,clock.reshape(16,16,4)).reshape(2,8,16,4)
        prob=np.zeros((4,2,3,2,8,4),dtype=np.int64)
        for k in range(4):
            g=int(np.argmax(np.linalg.matrix_power(left_i,k)[:,0]))
            for e in (0,1):
                w=np.stack([one,0*one])
                for t in range(3):
                    state=np.zeros((2,8,4),dtype=np.int64)
                    state[0,0],state[1,g]=w
                    if e:
                        state=golden(*state)
                    out=mul(clock,state.reshape(16,4)).sum(axis=2)
                    prob[k,e,t]=mul(out,out)
                    w=golden(*w)
        ans,sizes=recover(prob)
        need(sizes==([2,2] if program=="XXXXYYYY" else [1,1]),
             "first order requires linking spin signs, second has a single class per row")
        whole=np.zeros_like(clock)
        for g in range(8):
            # One measured initial spin name determines every column.
            # The output value g acts by LEFT multiplication on the input.
            shift=np.linalg.matrix_power(left_i,(g&1)+2*(g//4))@np.linalg.matrix_power(left_j,(g//2)&1)
            whole+=np.einsum("yia,gh->ygiha",ans[:,g],shift).reshape(2,8,16,4)
        need(np.array_equal(whole,clock),"all 256 signed entries from oriented probabilities")
        need(int(np.max(abs(prob)))<10**6,"small exact coefficients for this 14-action replay")
        print("Absolute full-name reading",program,"all 256 amplitudes incl empty branches",flush=True)



def old_full_name_probe(q,coef,length=42,report=False):
    """Diagnose an entire old turn with an oriented initial name.
    No second copy of the programme, coherent output erasure or
    interference between different reported statuses. Work-only
    motions of all occupied inputs are included in this derivative.
    """
    q=np.asarray(q)
    W=paper_record(*q,1,True)[0]
    d=len(W)
    m=d.bit_length()-1
    count=2*d-1
    grid=np.ones((count,1))
    # Start with actual fresh G|0>,G|0> on the two tape wires.
    for j in range(m-1,-1,-1):
        t=(2**j*np.arange(count)+int(j<2))*ALPHA
        grid=np.einsum("ti,tj->tij",grid,np.array([np.cos(t),np.sin(t)]).T).reshape(count,-1)
    close(np.sum(grid*grid,axis=1),1.,"all input settings have unit mass")
    A=product(W,grid.T)
    eps=1.e-18
    shifts=[paper_record(*(q+1j*eps*e),1,True)[0] for e in np.eye(2)]
    delta=np.stack([product(X,grid.T) for X in shifts])
    # Measured derivatives of squared real amplitudes, never |analytic|^2.
    prob=(delta**2).imag/eps
    # On a differentiated sign-resolved row, 2 f df is a linear map.
    measurement=2*A[:,:,None]*grid[None,:,:]
    U,s,V=np.linalg.svd(measurement,full_matrices=False)
    need(np.min(s)>1.e-9,"all signed rows admit the measured derivative inversion")
    inv=np.einsum("ykj,ytk->yjt",V/s[:,:,None],U)
    tangent=np.einsum("yjt,iyt->iyj",inv,prob)
    close(tangent,np.stack(shifts).imag/eps,"both measured covectors on every paid work direction",3.e-9)
    # Deliberately add a nonzero orthogonal displacement into the
    # nonidentity regular class.  It is invisible to exactly these
    # first-order readings AND to all heat moments at this center.
    H,_=compatible_quaternion(True)
    J=H-H.T
    need(np.max(abs(J))>0 and not np.any(np.diag(J)),"a real disjoint orientation tangent")
    close(J.T,-J,"orthogonal spin displacement")
    first=np.array([np.trace(T) for T in tangent])
    close(first,np.full(2,64*p**2*(p**6+2*q.sum())),"same first derivatives from names")
    def price(U):
        return 8*thermal_sum(U,coef,length)
    Z=price(W)
    K=8*length*coef[length]*math.cos(length*ALPHA)/(BETA*Z)
    full=np.array([np.log(price(W+1j*eps*T)).imag/(eps*BETA) for T in tangent])
    close(full/K,8*first,"actual spin multiplicity in the full heat price",1.e-8)
    if report:
        # Full regular off-class tangent at the same real centre.
        U=np.kron(np.eye(8),W)
        V=np.kron(np.eye(8),tangent[0])+np.kron(J,W)
        zh=thermal_sum(U+1j*eps*V,coef,length)
        close(zh.real/Z,1.,"all eight names, absolute denominator")
        close(np.log(zh).imag/(eps*BETA*K),full[0]/K,
              "no source change on the nonidentity class",1.e-8)
        print("Old oriented name",count,"settings",d,"work coordinates",
              "full measured gains",full.tolist(),"other-spin tangent norm",np.linalg.norm(J),flush=True)
    return full/full.mean()


def repeated_centres(q,coef,report=False):
    """One real old preparation, two complete calls, no controlled
    omission. The middle result is repeated without changing its
    labels. All measurement vectors are old bits or their G images.
    """
    from scipy.linalg import qr
    G=np.array([[a,-p],[p,a]])
    def basis(n):
        b=np.ones((1,1))
        one=np.vstack((np.eye(2),G.T))
        for _ in range(n):
            b=np.kron(b,one)
        return b
    data=paper_record(*q,1,True,True)
    target=data[0]
    d=len(target)//2
    m=d.bit_length()-1
    xgrid=basis(m)
    f=np.kron(G[:,0],G[:,0])
    h=np.kron(np.eye(16)[0],f)
    start=product(target,h[:,None])[:,0]
    Z=np.r_[np.ones(d),-np.ones(d)]
    phase=Z[:,None]*Z[None,:]
    candidate=phase*target
    live=product(candidate,h[:,None])[:,0]
    close(live,Z*start,"same old preparation and saved status masses")
    need(d==32 and len(xgrid)==1024,"two recorded bases on each of five other bits")
    inv=product(target.T,target)
    close(inv,np.eye(2*d),"complete joint paid space")
    cross=product(target[:d,:d].T,target[:d,d:])
    need(np.max(abs(cross))>.005,"the two conditional signs cannot be chosen independently")
    # Four factored choices remain up to overall sign. Exactly the
    # two rephasings survive the common golden alphabet sign test.
    q1l=[]
    for s00 in (1,-1):
        for s01 in (1,-1):
            for s10 in (1,-1):
                for s11 in (1,-1):
                    a0=np.array([[s00,s01],[s10,s11]])
                    v=target*np.kron(a0,np.ones((d,d)))
                    if s00*s01!=s10*s11:
                        need(np.max(abs(product(v.T,v)-inv))>.01,"nonfactored signs violate an actual cross equation")
                        continue
                    close(product(v.T,v),inv,"factored sign arrays are orthogonal")
                    close(np.trace(v),s11*np.trace(target),"first complete harmonic with the actual sign")
                    if s00==s11==1:
                        pv=pu=np.eye(2*d)
                        for _ in (1,2,3):
                            pv,pu=product(pv,v),product(pu,target)
                            close(np.trace(pv),np.trace(pu),"all representative moments are preserved")
                    q1l.append(s11)
    need(len(q1l)==8,"all orthogonal sign choices")
    def choose(grid,scale):
        # Select only full-probability rows of ambient rank. No basis
        # is programmed as a function of the perturbed field.
        _,_,idx=qr((grid*scale[:,None]).T,pivoting=True,mode="economic")
        sel=grid[idx[:d]]
        need(np.min(scale[idx[:d]])>1.e-8 and np.linalg.cond(sel)<1.e4,"accessible actual output coordinates")
        return sel
    eps=1.e-18
    changes=np.stack([paper_record(*(q+1j*eps*e),1,True,True)[0] for e in np.eye(2)])
    physical=changes*phase[None,:,:]
    # Reconstruct derivatives directly from the unconditioned joint
    # and marginal probabilities. All sectors in the clock are kept.
    found=np.zeros_like(changes.real)
    smallest=1.
    for c in (0,1):
        old=slice(d*c,d*(c+1))
        alpha=product(xgrid,start[old,None])[:,0]
        alpha2=product(xgrid,live[old,None])[:,0]
        close(alpha**2,alpha2**2,"all first effects keep the prior status")
        need(np.sum(alpha**2)>0.,"old status branch is not empty")
        for b in (0,1):
            new=slice(d*b,d*(b+1))
            W=target[new,old]
            weights=np.abs(alpha)*np.linalg.norm(product(xgrid,W.T),axis=1)
            x=choose(xgrid,weights)
            incoming=product(x,start[old,None])[:,0]
            proj=product(W,x.T)
            selected=[]
            for col in proj.T:
                selected.append(choose(xgrid,abs(product(xgrid,col[:,None])[:,0])))
            y=np.stack(selected)
            beta=np.einsum("ijk,ki->ij",y,proj)
            minimum=np.min((incoming[:,None]*beta)**2)
            smallest=min(smallest,minimum)
            need(minimum>1.e-18,"invert the transfer only where the measured mass is nonzero")
            # No uncontrolled sign has been attached to the candidate.
            # The old frame below means we recover its derivative up
            # to the same diagonal rephasing, sufficient for every trace.
            for r in range(2):
                pulse=physical[r]
                first=product(x,product(pulse,h[:,None])[old])[:,0]
                joint=first[:,None]*np.einsum("ijk,ki->ij",y,product(pulse[new,old],x.T))
                mass,joint_mass=first**2,joint**2
                close(mass.real,incoming**2,"actual middle raw probability")
                close(joint_mass.real,(incoming[:,None]*beta)**2,"actual joint raw probability")
                db=(joint_mass.imag/eps-(mass.imag/eps)[:,None]*beta**2)/(2*incoming[:,None]**2*beta)
                temp=np.linalg.solve(y,db[...,None])[:,:,0]
                block=np.linalg.solve(x,temp).T
                found[r,new,old]=block
    close(found,changes.imag/eps,"all four derivative blocks from the actual two-call probabilities",5.e-9)
    length=42
    Z0=thermal_sum(target,coef,length)
    K=8*length*coef[length]*math.cos(length*ALPHA)/(BETA*Z0)
    raw=np.array([np.log(thermal_sum(target+1j*eps*t,coef,length)).imag/(eps*BETA) for t in found])
    close(raw/K,np.full(2,64*p**2*(p**6+2*q.sum())),"measured covectors of the full two-call test",1.e-8)
    if report:
        print("Two calls, same h, preserved bit: minimum selected raw mass",smallest,
              "all four blocks error",np.max(abs(found-changes.imag/eps)),
              "absolute field gains",raw.tolist(),flush=True)
        common=[]
        for trial in (target,paired_receipt(data[2],data[7],False),
                      paired_receipt(data[2],data[7],True)):
            cur=product(trial,h[:,None])[:,0]
            close(cur,start,"identical unaltered first registration")
            simple=(trial*cur[None,:])**2
            # Gold read of ONE issued wire only.  Leave all remaining
            # labels in their old basis.  The last reading is classical.
            rotate=np.kron(np.eye(16),np.kron(G,np.eye(2)))
            first=product(rotate.T,cur[:,None])[:,0]
            extra=(product(trial,rotate)*first[None,:])**2
            close(np.sum(extra),1.,"no rejected name lost")
            common.append((simple,extra))
        for j in (1,2):
            close(common[j][0],common[0][0],"classical first names alone cannot select these actions")
            gap=.5*np.sum(abs(common[j][1]-common[0][1]))
            need(gap>.001,"one usable golden basis separates the wrong registered action")
            print("Two calls: TV of one issued-wire change",j,float(gap),flush=True)
    return raw/raw.mean()


def common_gold_mask():
    """Finite implementation of a common time profile. Real G and
    two choices of a non-mixing letter. No idle or identity block.
    """
    from fractions import Fraction as F
    from math import isqrt
    scale=10**23
    def root(x):
        t=isqrt(x.numerator*scale**2//x.denominator)
        return F(t,scale),F(t+1,scale)
    def arc(x):
        # Strict lower and upper rational bounds for atan(0<x<1).
        t=sum((-1)**k*x**(2*k+1)/(2*k+1) for k in range(24))
        return t,t+x**49/49
    l,h=root(F(5))
    b,c=(l-1)/2,(h-1)/2
    u,v=root(b)[0],root(c)[1]
    t0,t1=2*arc(b/(1+v))[0],2*arc(c/(1+u))[1]
    x,y=arc(F(1,5))
    z0,z1=arc(F(1,239))
    pi0,pi1=16*x-4*z1,16*y-4*z0
    den=10**15
    numerator=212070597927845
    need(F(numerator,den)<t0/pi1<t1/pi0<F(numerator+1,den),"certified golden angle")
    residue=sorted(i*numerator%den for i in range(1,2001))
    maxgap=F(max(y-x for x,y in zip(residue,residue[1:]+[residue[0]+den])),den)
    need(3*pi1*(maxgap+F(4000,den))<F(1,144),"three-plane rotation net including endpoint gap")
    N=4012
    skip=(1,N-3,N-2,N)
    sw=np.array([int(i not in skip) for i in range(1,N+1)])
    series=np.cumsum(1-2*(np.r_[0,np.cumsum(sw)[:-1]]%2))
    need(np.array_equal(np.flatnonzero(series==0)+1,[N-2,N]),"all repeated partial sums at the two edges")
    need(sum(sw)==4008 and sum(sw)%2==0 and N%2==0,"color and common stage profile")
    for i in range(1,2001):
        end=2+N//2+i
        need(sw[1]==sw[end-1]==1,"both alternative X are real slots")
        need(N-2*(end-2)==-2*i and 2*(end-2)>N,"direct action has no zero window on the two internal flips")
        need(series[3]!=0 and series[2*end-N-1]!=0,
             "neither end of the actual inverse has a removable interval")
    for i in (1,1000,2000):
        for s in (0,1):
            # G angle and reflection parity on the two actual controls.
            e=hbit=0
            for j in range(1,N+1):
                e+=1
                if sw[j-1] and (s or j in (2,2+N//2+i)):
                    e=-e
                    hbit^=1
            need(not hbit and e==(-2*i if not s else 0),"chronological action from the actual mask")
    print("Fixed mixing times: direct 8020, inverse 8022, maximum certified 3-plane error",
          float(3*pi1*(maxgap+F(4000,den))),flush=True)


def reserve_spectrum(shift,limit):
    """Per-stage winding coefficients on K(9,11,13) from G12 itself,
    with non-unitary scalar multipliers. Includes all 33 spatial modes.
    """
    m=np.array([9.,11.,13.])
    C=1/(35-m)
    v=np.sqrt(m*C)
    B=np.outer(v,v)-np.diag(v*v)
    s=p**np.asarray(shift,dtype=float)
    need(sum(shift)==0 and min(s)>0,"admissible fixed nonuniform schedule")
    L=len(s)
    # One matrix for the three means; three scalar transverse matrices
    # are the diagonal block of a second three-dimensional evolution.
    T=np.zeros((2,2*limit+1,L,3,3))
    T[:,limit,:,:,:]=np.eye(3)
    spatial=np.stack([B,np.zeros((3,3))])
    total=T.copy()
    y=(np.arange(-limit,limit+1)[:,None]+np.arange(L))%L
    here=s[y]
    prior=s[(y-1)%L]
    for n in range(1,limit+1):
        step=(1-here**2)[None,:,:,None,None]*T
        step+=prior[None,:,:,None,None]*np.roll(T,1,axis=1)
        step+=here[None,:,:,None,None]*np.roll(T,-1,axis=1)
        T=BETA/n*(step*C[None,None,None,:,None]+np.einsum("nij,nysjk->nysik",spatial,T))
        total+=T
    coeff=math.exp(-BETA)*(np.einsum("ytii->y",total[0])+
                                      np.einsum("ytii,i->y",total[1],m-1))/L
    close(coeff,coeff[::-1],"two orientations of the weighted clock")
    out=coeff[limit::L]
    need(min(out[:3])>0,"zero winding and first and second positive harmonics")
    return out


def reserve_direct(shift,mon):
    """Independent 33-mode check on a small nonnormal temporal matrix.
    No Fourier reduction, and no use of a unitary Hodge formula.
    """
    L=len(shift)
    b=p**np.asarray(shift,dtype=float)
    M=len(mon)
    c=2*L*M
    T=np.zeros((c,c))
    G=np.array([[a,-p],[p,a]])
    for t in range(L):
        target=(t+1)%L
        V=mon if t==L-1 else np.eye(M)
        T[2*M*target:2*M*(target+1),2*M*t:2*M*(t+1)]=b[t]*np.kron(G,V)
    W=np.eye(c)-T
    temporal=np.linalg.eigvalsh(product(W.T,W))
    m=np.array([9.,11.,13.])
    t=np.repeat(np.arange(3),m.astype(int))
    C=np.diag(1/(35-m[t]))
    B=(t[:,None]!=t[None,:])*np.sqrt(np.outer(np.diag(C),np.diag(C)))
    Ls=np.eye(33)-B-2*C
    zeta=2.**-20
    Z=359*c+2*sum(np.exp(-BETA*np.linalg.eigvalsh(Ls+x*C)).sum() for x in temporal)
    keep=np.arange(c)%int(2*M)<M
    R=T[~keep][:,keep]
    F=product(R.T,R)
    close(F,np.diag(np.repeat(b*b*p*p,M)),"raw cut retention including the stage factors")
    return Z,np.log(Z)/BETA-np.linalg.slogdet(np.eye(L*M)-zeta*F)[1]


def reserve_price(shift,coef,mon):
    L=len(shift)
    M=len(mon)
    zeta=2.**-20
    Z=2*L*M*(359+2*coef[0])
    power=np.eye(M)
    for j,r in enumerate(coef[1:],1):
        power=mon if j==1 else product(power,mon)
        Z+=8*L*r*math.cos(j*L*ALPHA)*np.trace(power)
    g=p**(2*np.asarray(shift,dtype=float))
    return Z,np.log(Z)/BETA-M*sum(np.log1p(-zeta*p*p*g))


def reserve_check():
    common_gold_mask()
    G=np.array([[a,-p],[p,a]])
    U=np.linalg.matrix_power(G,3)
    old=thermal_coefficients(56)[0]
    prices=[]
    for shift in ((0,)*4,(1,-1,0,0),(0,1,-1,0),(0,0,-1,1),(1,0,-1,0)):
        coef=reserve_spectrum(shift,56)
        direct=reserve_direct(shift,U)
        Z,B=reserve_price(shift,coef,U)
        close(Z/direct[0],1.,"non-unitary G12 and all 425 modes at once")
        close(B,direct[1],"complete weighted heat and feedback determinant")
        if shift==(0,)*4:
            close(coef,old[::4],"old normalization recovered")
            close(coef[1]/old[4],1.,"absolute first harmonic at the old clock")
        prices.append(B)
    close(prices[1:4],prices[1],"cyclic and reversed common profiles cost the same")
    need(abs(prices[0]-prices[1])>1.e-6,"the initial reserve distribution matters for absolute price")
    need(abs(prices[-1]-prices[1])>1.e-11,"even the histogram alone need not fix the price")
    print("G12 direct and cycle expansion: absolute prices",prices,flush=True)
    shifts=np.array([0,1,-1,0,0,0,0]*6,dtype=int)
    return shifts,reserve_spectrum(shifts,96)


def reserve_derivative(q,profile,report=False):
    """Lift the real field probes through the same non-uniform profile."""
    q=np.asarray(q)
    shift,coef=profile
    L=len(shift)
    Z,_=reserve_price(shift,coef,paper_record(*q,1,True)[0])
    eps=1.e-18
    K=8*L*coef[1]*math.cos(L*ALPHA)/(BETA*Z)
    raw=[]
    for e in np.eye(2):
        U=paper_record(*(q+1j*eps*e),1,True)[0]
        _,price=reserve_price(shift,coef,U)
        raw.append(price.imag/eps)
    raw=np.asarray(raw)
    close(raw/K,np.full(2,64*p**2*(p**6+2*q.sum())),"both non-uniform gains are nonzero and equal")
    if report:
        print("G12 fixed nonuniform profile, first two winding coefficients",coef[1:3].tolist(),
              "raw gains",raw.tolist(),flush=True)
    return raw/raw.mean()


def sharp_writer(N,variant,n=1):
    """Both copies stay sharp at the inspection. The second writer
    reverses the orientation of G on the other decoded value of r.
    """
    G=np.array([[a,-p],[p,a]])
    I=np.eye(2)
    X=I[::-1]
    flip=np.kron(X,X)
    C=np.eye(4)[[0,1,3,2]]
    B=np.kron(G.T,G.T)
    A=product(C,np.kron(I,G.T),C,np.kron(G.T,I)) if variant else B
    d=len(N)//2
    V=np.kron(N,A)
    V[:4*d]=product(np.kron(np.eye(d),flip),V[:4*d])
    k=4**(n-1)
    return np.kron(V,np.eye(k)).reshape(2*d,4,k,-1).transpose(0,2,1,3).reshape(8*d*k,-1)


def sharp_harmonics(N,n=1):
    d=len(N)//2
    K=[sharp_writer(N,flag,n) for flag in (False,True)]
    close(abs(K[0]),abs(K[1]),"ordinary names coincide for all occupied inputs")
    close(np.trace(K[0]),np.trace(K[1]),"first trace is fixed by sharp names")
    if n==1:
        a0,a1=N[:d,:d],N[d:,d:]
        e=(8-16*p)*np.trace(product(a0,a0))+(24*p-16)*np.trace(product(a1,a1))
        got=np.trace(product(K[1],K[1]))-np.trace(product(K[0],K[0]))
        close(got,e,"second trace on exactly the same old record")
        need(got<-.1,"different complete spectra even though the first moment is unchanged")
    return K


def sharp_literal(word,N,axis):
    """Full controller and actual unmodified old comparison on s.
    The last CX reconstructs the old status from the occupied pair.
    """
    d=4
    z,r,s=16,2,1
    ids=np.arange(8*d)
    E=np.eye(len(ids))
    G=np.array([[a,-p],[p,a]])
    fresh=np.kron(np.eye(2*d),np.kron(G[:,:1],G[:,:1]))
    def gate(i,t):
        if i==-1:
            return a*E+p*np.where(ids&t,1.,-1.)[:,None]*E[ids^t]
        return E[ids^(np.where(ids&i,t,0) if i else t)]
    targets=sharp_harmonics(N)
    trails=[]
    costs=[]
    controls=[]
    for flag in (False,True):
        flip=(r if flag else 0,s)
        letters=[(0,r),(-1,r),flip,(-1,s),flip,(0,r),(s,z),(z,s),(s,z)]
        letters+=word+[(0,z),(0,r),(s,r),(z,s),(s,z)]
        T=E
        gold=np.zeros((len(ids),len(ids),4),dtype=int)
        gold[:,:,0]=E.astype(int)
        color=np.array([bin(i).count("1")%2 for i in range(16*d)])
        old=color.copy()
        costs_total=np.zeros(16,dtype=int)
        states=[]
        for i,t in letters:
            A=gate(i,t)
            T=product(A,T)
            states.append(product(T,fresh))
            if i==-1:
                gold=golden_shift_mod4(gold,t,t)
            else:
                gold=gold[A.argmax(axis=1)]
            full=np.kron(G,A)
            rows,cols=full.nonzero()
            u=np.rint(2*np.log(abs(full[rows,cols]))/math.log(p)).astype(int)
            close(abs(full[rows,cols]),p**(.5*u),"golden two-port masses")
            nxt=np.full_like(color,-1)
            nxt[rows]=color[cols]^(u%2)
            need(np.all(nxt>=0) and np.all((nxt[rows]^color[cols])==u%2),"both color equations")
            twice=u+4+color[cols]+nxt[rows]
            need(np.all(twice%2==0) and min(twice)>0,"integer charged arrows")
            costs_total+=np.bincount(twice//2,minlength=len(costs_total))
            color=nxt
        close(T,targets[int(flag)],"all paid columns of the restored action")
        close(states[-2][ids&z==0],0.,"status is one before the actual restoration")
        close(color,old,"charged seam, both ports")
        trails.append(np.stack(states))
        costs.append((len(letters),int(sum(costs_total)),int(costs_total@np.arange(len(costs_total)))))
        # Remove the common last permutation. The leading bit of
        # the sign test is per-column, not per accepted trajectory.
        order=ids^np.where(ids&z,0,3)
        controls.append(gold[order])
        need(all(absolute_golden_row(col)==1 for col in gold.swapaxes(0,1)),
             "absolute orientations on both programs")
    close(trails[0],trails[1],"same physical vector at every fresh prefix")
    close(costs[0],costs[1],"same duration, number of transitions, gross work")
    U,V=controls
    need(np.all((V-U)%2==0),"the two words agree modulo two")
    D=(V-U)//2%2
    for k in range(len(ids)):
        delta=D[ids^k,ids]
        for i in (1,2,4,8,16):
            need(np.all((delta^delta[ids^i])==(delta[0]^delta[i])),
                 "displacement of each differential coefficient is independent of the old name")
    need(not np.any(D[ids,ids]),"golden letter fixes the leading sign in every column")
    need(np.any(D[ids^3,ids]),"sharp signs on the opposite entries genuinely change")
    need(all(np.any(U[i,i]) for i in ids),"dominant prescribed entry never removed")
    for v in (U,V):
        for i in range(d):
            rows=4*i+np.arange(4)
            need((v[rows^3,rows].sum(axis=0)%4==0).all(),"sharp upper block trace vanishes modulo four")
    l=costs[0][0]
    e=[np.trace(product(M,M)) for M in targets]
    m=2*l
    # Each higher winding carries <= 2*dim, against |cos(m theta)|>=3^-m/2.
    loss=math.log(4*len(ids)/abs(e[1]-e[0]))+m*math.log(3)+l*math.log(BETA/(22*(m+1)))
    need(loss<-100,"no cancellation by the higher terms of the physical heat")
    print("Sharp names, literal",axis,"clock, arrows, gross",costs[0],"second traces",e,
          "log bound higher/leading before geometric sum",loss,flush=True)


def sharp_access(n):
    """Reach every paid classical column from h in 2n calls.
    At most one work reading may change its basis, no tape rotation.
    """
    q=(0.,0.)
    target,_,N=paper_record(*q,n,True,True)[:3]
    K=sharp_harmonics(N,n)
    close(K[0],target,"book clock on the same n pairs")
    d=len(N)//2
    count=4**n
    G=np.array([[a,-p],[p,a]])
    bases=np.array([[1.]])
    for _ in range(d.bit_length()-1):
        bases=np.kron(bases,np.vstack([np.eye(2),G.T]))
    f=np.kron(G[:,0],G[:,0])
    prepared=np.array([1.])
    for _ in range(n):
        prepared=np.kron(prepared,f)
    h=np.kron(np.eye(2*d)[0],prepared)
    shape=(2,d,count)
    old=[]
    for U in K:
        # Keep z and the last pair at each read, no preloading of
        # arbitrary work names. Every retained prefix has its raw mass.
        scores=np.zeros(shape)
        for j in (0,1):
            v=h.copy()
            for t in range(n):
                b=j if t==2*n-2 else 0
                v=product(U,v[:,None]).reshape(2,d,count)
                v[1-b]=0.
                v[:,:,np.arange(count)%4!=3*(1-b)]=0.
                v=v.reshape(-1)
            for history in range(4**(n-1)):
                w=v.copy()
                for t in range(n,2*n-1):
                    b=j if t==2*n-2 else 0
                    w=product(U,w[:,None]).reshape(2,d,count)
                    w[1-b]=0.
                    w[:,:,np.arange(count)%4!=((history//(4**(2*n-2-t)))%4)]=0.
                    w=w.reshape(-1)
                read=w.reshape(2,d,count)[j]
                pos=int(np.argmax(np.sum(read**2,axis=0)))
                close(np.sum(read**2),np.sum(read[:,pos]**2),"previous names are all definite")
                i=(j*d+np.arange(d))*count+pos
                first=product(bases,read[:,pos:pos+1])[:,0]
                second=product(U[:,i],bases.T)
                joint=((first[None,:]*second)**2).reshape(2,d,count,-1)
                # This is an existence test over settings. Masses
                # in different experiments are never added as one.
                scores[j]=np.maximum(scores[j],joint[j].max(axis=2))
        old.append(scores)
    close(old[0],old[1],"same attainable recorded histories on the two programs")
    need(np.min(old)>1.e-20,"every sharp paid name actually occurs on a positive history")
    close(K[0]**2*old[0].reshape(1,-1),K[1]**2*old[1].reshape(1,-1),
          "all raw next-registered masses, including refusals")
    X=np.arange(2*d*count)
    for M in K:
        # The diagonal with z=0 is a sum over the four constant tapes.
        for k in range(d):
            index=k*count+(count-1)//3*np.arange(4)
            close(M[index,index].sum(),0.,"signed upper trace per individual work name")
        snap=M[X,X]
        close(snap[X>=d*count].sum(),4*p*np.trace(N[d:,d:]),"lower diagonal response")
    print("Sharp names: pairs",n,"actual calls",2*n+1,"paid names",2*d*count,
          "minimum best intermediate mass",np.min(old),flush=True)


def sharp_field(q,coef,report=False):
    """Absolute heat response at fixed cut, including the full seam.
    Both implementations use the same working N on the same probes.
    """
    L=42
    eps=1.e-18
    target,_,N=paper_record(*q,1,True,True)[:3]
    both=sharp_harmonics(N)
    close(both[0],target,"restored Sk10 on actual field data")
    raw=np.empty((2,2))
    for i,M in enumerate(both):
        Z=thermal_sum(M,coef,L)
        K=8*L*coef[L]*math.cos(L*ALPHA)/(BETA*Z)
        for j in range(2):
            A=paper_record(*(q+1j*eps*np.eye(2)[j]),1,True,True)[2]
            whole=sharp_writer(A,i)
            raw[i,j]=np.log(thermal_sum(whole,coef,L)).imag/(eps*BETA)
        close(raw[i]/K,64*p**2*(p**6+2*q.sum()),"correct absolute first gain on both sharp programs",1.e-8)
    if report:
        print("Sharp names: genuine gains",raw.tolist(),"second traces",
              [float(np.trace(product(M,M))) for M in both],flush=True)
    return raw/raw.mean(axis=1)[:,None]


# Section 7.7b, outcomes on occupied records and both field channels.
def occupied_coefficients(q,sigma,cos_omega):
    """First trace from the old four returned names, not from the two gains."""
    q=np.asarray(q)
    R=np.array([2.,-math.sqrt(5.)])
    al=a*p
    S,C=math.sin(6*ALPHA),math.cos(6*ALPHA)
    v=np.array([-p**6-2*sum(q),-al*sum(q),al*(2*p**3-sum(q)),R@q])
    row=S*v[2]+C*v[3]
    M=v[1]**2+row**2
    dM=-2*al*v[1]+2*row*(-al*S+C*R)
    b=4*p**2-p**3+sigma*p**3
    delta=1-cos_omega
    value=-4*b*(1-v[0]**2)-2*sigma*delta*(1-p*M)
    grad=-16*b*v[0]+2*sigma*delta*p*dM
    return v,M,value,grad


def occupied_receipt(N,sigma,angle):
    """Independent formula on *all* directions. Status and P remain unchanged."""
    from scipy.linalg import block_diag
    d=len(N)//2
    g=np.array([[a,-p],[p,a]])
    B,X,anti,sym=paired_links(d)
    ordinary=product(block_diag(np.kron(np.eye(d),X),np.eye(4*d)),np.kron(N,B))
    u=np.eye(d)
    u[np.ix_([d//2,3*d//4],[d//2,3*d//4])]=np.linalg.matrix_power(g,6)
    # On the xi=0 component the work rotation only touches l=1. Q may
    # also act on all the other xi components, where it cancels out.
    r=np.eye(d)
    c,s=math.cos(angle),math.sin(angle)
    r[np.ix_([d//4,3*d//4],[d//4,3*d//4])]=[[c,s],[-s,c]]
    phase=block_diag(-np.eye(d),product(u.T,r,u))
    return product(ordinary,sym,sym.T)+sigma*product(anti,phase,N,anti.T)


def occupied_family(q,sigma,angle,n=1):
    old,_,N,_,_,_,shift,_,u=paper_record(*q,n,True,True)
    m=shift(occupied_receipt(N,sigma,angle))
    v,M,t,g=occupied_coefficients(q,sigma,math.cos(angle))
    close(u[::2],v,"four returned amplitudes of the original field word")
    close(np.trace(m),4*8*p+t,"trace including every pair of the occupied tape")
    return m,g,N,u,old


def occupied_gates(d,sigma,repeat):
    """Only X, CX and G. Prefix/suffix surround one complete call on s."""
    z,t,l,r,s=4*d,2*d,d,2,1
    xi=[1<<i for i in range(2,d.bit_length()-1)]
    def multiplex(target,controls,value,power):
        # A closed Gray cycle visits every parity once and restores the target.
        out=[]
        for i in range(1<<len(controls)):
            gray=i^(i>>1)
            j=(i+1)%(1<<len(controls))
            diff=gray^j^(j>>1)
            inv=power*(-1)**(bin(gray&value).count("1"))<0
            if inv:
                out.append((0,target))
            out.extend([(-1,target)]*abs(power))
            if inv:
                out.append((0,target))
            out.append((controls[diff.bit_length()-1],target))
        return out
    pre=[(0,r),(-1,r),(0,s),(-1,s),(0,s),(s,z),(z,s),(s,z)]
    pair=[(z,r),(0 if sigma==1 else r,z),(0,r)]
    def Q(sign):
        return multiplex(l,[t],1,sign*3)
    def D(sign):
        return multiplex(t,[r,s,l]+xi,7,sign*repeat)
    post=pair+Q(1)+[(t,z)]+D(1)+[(t,z)]+D(-1)+Q(-1)
    post.extend([(s,z),(z,r),(s,z),(z,s),(s,z)])
    need(len(pre+post)==38+2*(repeat+2)*(2*d),"actual length of the two multiplexed rotations")
    return pre,post,4*d*repeat*ALPHA


def occupied_letters(N,sigma,repeat,word=None):
    """No rotation at a chosen angle is passed as a primitive."""
    d=len(N)//2
    pre,post,angle=occupied_gates(d,sigma,repeat)
    z,r,s=4*d,2,1
    size=8*d
    I=np.eye(size)
    ids=np.arange(size)
    def gate(key):
        control,i=key
        if control==-1:
            return a*I+p*np.where(ids&i,1.,-1.)[:,None]*I[ids^i]
        return I[ids^np.where(ids&control,i,0)] if control else I[ids^i]
    if word is None:
        labels=(ids&~(z|s))//4+(ids&s)*(z//4)
        middle=[N[labels[:,None],labels[None,:]]*((ids[:,None]&(z|r))==(ids[None,:]&(z|r)))]
    else:
        middle=[gate(key) for key in word]
    ops=[gate(key) for key in pre]+middle+[gate(key) for key in post]
    U=I.copy()
    symmetric=paired_links(d)[3]
    prefix=[]
    g=np.array([[a,-p],[p,a]])
    f=np.kron(np.eye(2*d),np.kron(g[:,:1],g[:,:1]))
    for j,op in enumerate(ops):
        U=product(op,U)
        prefix.append(product(U,symmetric))
        if j==len(ops)-3:
            close(product(U,f)[(ids&z)==0],0.,"the old status is a constant before being restored from the issued wire")
    close(U,occupied_receipt(N,sigma,angle),"entire word on filled and free cells",2.e-10)
    close(product(U.T,U),I,"orthogonality on the full memory",3.e-10)
    if word is None:
        return U,np.array(prefix),None
    return U,np.array(prefix),occupied_count(ops)


def occupied_count(ops,order_mask=0):
    size=len(ops[0])
    g=np.array([[a,-p],[p,a]])
    # Validate the gross work and the two port colors for every nonzero arrow.
    colors=np.array([bin(i&~order_mask).count("1")%2 for i in range(size*2)])
    initial=colors.copy()
    hist=np.zeros(16,dtype=int)
    total=0
    quads=0
    for slot,op in enumerate(ops):
        step=np.kron(g,op)
        row,col=np.nonzero(step)
        power=np.rint(2*np.log(abs(step[row,col]))/math.log(p)).astype(int)
        close(abs(step[row,col]),p**(.5*power),"two-port golden weights")
        nxt=np.full(2*size,-1)
        nxt[row]=colors[col]^(power%2)
        need(np.all(nxt>=0) and np.all((colors[col]^nxt[row])==power%2),"all occupied arrows")
        twice=power+4+colors[col]+nxt[row]
        need(not np.any(twice%2),"integer work")
        hist+=np.bincount(twice//2,minlength=len(hist))
        # Sections 63-69: the two individual remainders and the
        # four-crossing comparison before terminal frames are removed.
        b=(col//size)^(slot%2)
        env=1+((col^row)//size)
        work=power-env
        d=b^colors[col]
        f=(b+env)%2
        e=(d+work)%2
        need(not np.any((f^e)^nxt[row]),"separate frame, same arrow")
        ne=(env+f-b)//2
        nw=(work+e-d)//2
        need(min(ne)>=0 and min(nw)>=0,"no refund on any paid position")
        ce=1+b+ne
        cw=1+d+nw
        C=ce+cw
        J=2+f+e
        raw=C-(2+b+d)-J
        close(C,twice//2+b*d+f*e,"joint and separate calibrations on the same graph")
        close(2*C-(2+b+d)-J,power,"same unnormalized exponent after gluing")
        width=len(row)//len(colors)
        if width==4:
            perm=np.lexsort((e,f,col))
            close((2*f+e)[perm].reshape(-1,4),np.array([0,1,2,3]),"every elementary two-bit question")
            for bills in [C,J,raw]:
                close(bills[perm].reshape(-1,4)@np.array([1,-1,-1,1]),0,
                      "separate four-output criterion: no mixed charge in raw amplitude")
            quads+=len(colors)
        total+=int(C.sum())
        colors=nxt
    close(colors,initial,"two-port seam")
    counts=(len(ops),int(sum(hist)),int(hist@np.arange(len(hist))),total,quads)
    return counts


def occupied_effects(program,other=None):
    """Effects with the first status really recorded, not U^2 at the last readout."""
    size=len(program)
    H0=np.diag((np.arange(size)<size//2)*1.)
    H=[H0,np.eye(size)-H0]
    P=np.diag((np.arange(size)%(size//2)<size//16)*1.)
    V=program if other is None else other
    def pull(U,A):
        return product(U.T,A,U)
    def flip(D):
        return pull(program,sum(product(H[j],pull(V,product(H[1-j],D)),H[j]) for j in range(2)))
    return (pull(program,H0),pull(program,P),flip(np.eye(size)),flip(P))


def occupied_laurent(top):
    """a_j j!/chi^j. A positive recurrence, even when a_j underflows.
    No new precision package is needed for an exponentially small gain."""
    m=np.array([9.,11.,13.])
    c=1/(35-m)
    chi=BETA/22
    roots=np.sqrt(c*m)
    A=np.outer(roots,roots)-np.diag(roots**2)
    x=np.zeros((top+42,3,4))
    x[0,:,:3]=np.eye(3)
    x[0,:,3]=1.
    totals=np.zeros(top+42)
    k=np.arange(1,len(totals))[:,None,None]
    lo,hi=c[None,:,None]*(k/chi),c[None,:,None]*(chi/k)
    for j in range(top+41):
        totals+=np.trace(x[:,:,:3],axis1=1,axis2=2)+np.sum(x[:,:,3]*(m-1),axis=1)
        z=np.zeros_like(x)
        z[:,:,:3]=np.einsum('ij,njk->nik',A,x[:,:,:3])
        z[1:]+=lo*x[:-1]
        z[:-1]+=hi*x[1:]
        z[0]+=hi[0]*x[1]
        x=(BETA/(j+1))*z
    res=math.exp(-BETA)*totals[:top+1]
    ref=thermal_coefficients()[0]
    for j in [0,1,7,18,35]:
        close(res[j],ref[j]*math.factorial(j)/chi**j,"scaled and ordinary heat recurrence",2.e-10)
    need(min(res)>=13*math.exp(-BETA)-1.e-8,"positive original 13-mode lower bound")
    return res


def occupied_gain_log(U,L,coeff):
    """Log10 of |K_L| for nu=1. Bound the error *before* rescaling."""
    chi=BETA/22
    log_a=math.log(coeff[L])+L*math.log(chi)-math.lgamma(L+1)
    dim=2*len(U)*L
    Z=(359+2*coeff[0])*dim
    relative=math.log(8*L*len(U)/Z)+log_a+math.log(2)
    need(L>=100 and relative<-100,"proven negligible change in denominator Z")
    cL=math.cos(L*ALPHA)
    need(abs(cL)>.0001,"resolved clock phase")
    return (math.log(8*L*abs(cL)/(BETA*Z))+log_a)/math.log(10.)


def occupied_hostile():
    """One commuting old name is insufficient. The two runs agree even
    on the whole algebra of old questions and interleaved work operations."""
    g=np.array([[a,-p],[p,a]])
    f=np.kron(g[:,:1],g[:,:1])
    z=np.zeros(2)
    Y=np.array([.011,-.008])
    n=1
    repeat=9
    gamma=32*repeat*ALPHA
    pre,post,_=occupied_gates(8,1,repeat)
    # N is one changeable comparison block in this test of the continuous model.
    # The fully split G/X/CX witness below counts every letter of N separately.
    L=len(pre+post)+1
    coeff=occupied_laurent(L)
    first,prefix,refs=[],[],[]
    for sigma in [1,-1]:
        M,slopes,N,u,ref=occupied_family(z,sigma,gamma)
        U,pref,_=occupied_letters(N,sigma,repeat)
        close(M,U,"occupied-price branch calculated from the same word")
        X,_,NT,v,_=occupied_family(Y,sigma,gamma)
        T=np.kron(N,np.eye(4))
        TY=np.kron(NT,np.eye(4))
        old=occupied_effects(T)
        hit=occupied_effects(M)
        close(np.array(hit[:2]),np.array(old[:2]),"every one-turn status and old-name effect")
        close(product(M,T.T),product(X,TY.T),"one fixed wiring for the whole changed comparison")
        need(np.linalg.matrix_rank(X-M,tol=1.e-9)==8,"one-call bound on full memory")
        close(product(M,np.kron(np.eye(16),f)),product(ref,np.kron(np.eye(16),f)),
              "same fresh execution on every old address")
        gap=np.linalg.norm(hit[2]-old[2],ord=2)
        need(gap>.1,"two-step change is not one old detector after switching to free cells")
        # Adding two more *free* slots yields the calibrated second answer.
        _,_,_,_,ref2=occupied_family(z,sigma,gamma,2)
        close(occupied_effects(ref2)[2],occupied_effects(np.kron(N,np.eye(16)))[2],
              "ideal status change on the old tape")
        close(occupied_effects(ref2)[3],occupied_effects(np.kron(N,np.eye(16)))[3],
              "ideal switch and return on the old tape")
        op2=occupied_family(z,sigma,gamma,2)[0]
        j=np.kron(np.eye(16),np.kron(f,np.eye(4)))
        close(product(j.T,occupied_effects(op2)[2],j),old[2],"two nominal slots restore the free change law")
        close(product(j.T,occupied_effects(op2)[3],j),old[3],"two nominal slots restore the free return law")
        # Independently differentiate the actual trace, before any division.
        step=1.e-18
        for n in [1,2]:
            for q in [z,Y]:
                grad=[]
                for unit in np.eye(2):
                    m=occupied_family(q+1j*step*unit,sigma,gamma,n)[0]
                    grad.append(np.trace(m).imag/step)
                close(grad,occupied_coefficients(q,sigma,math.cos(gamma))[-1],
                      "two derivatives, no independent normalization or idealized completion")
        first.append(M)
        prefix.append(pref)
        refs.append(np.stack(hit+occupied_effects(M,X)))
        print("Occupied one-call comparator",sigma,"clock",L,
              "log10 |K|",occupied_gain_log(M,L,coeff),"raw/K",slopes.tolist(),
              "two-step gap",gap,flush=True)
    close(prefix[0],prefix[1],"all prefixes on the full symmetric sector")
    S=np.kron(np.eye(16),np.eye(4)[[0,2,1,3]])
    close(product(S,first[0]),first[1],"same status intervention at every depth")
    close(product(first[0],S),first[1],"record exchange on the input")
    close(refs[0],refs[1],"all tested outcomes including old P and two-step effects agree between programs")
    close(product(first[0],first[0]),product(first[1],first[1]),"even full coherent return agrees")
    need(np.linalg.norm(first[0]-first[1])>1,"the complete matrices must differ")


def occupied_literal(word,N,axis):
    """The same two exact old tests as twin_literal. No free call or extra port."""
    reference=[]
    counts=[]
    costs=[]
    gains=occupied_laurent(250)
    for sigma in [1,-1]:
        U,run,count=occupied_letters(N,sigma,5,word)
        reference.append(run)
        counts.append(count)
        costs.append(np.trace(U))
        need(count[0]==250,"actual length of the paid reference example")
        k=occupied_gain_log(U,count[0],gains)
        need(k<-500,"underflow must be handled in log scale")
    close(reference[0],reference[1],"same states at every tick of both literal prefixes",2.e-10)
    need(counts[0]==counts[1],"same time and gross work")
    print("Occupied absolute letters, axis",axis,"length/edges/work",counts[0],
          "trace",costs,"log10 |K|",k,flush=True)
    return np.asarray(costs)


def occupied_field_test(state,gradient,info,weights,base_coef,relative=None):
    """Both non-zero gains in the same units, on all rows before elimination."""
    from types import FunctionType
    system=[np.ones(2)]
    if relative is None:
        for sigma in [1,-1]:
            g=occupied_coefficients(np.zeros(2),sigma,-1.)[-1]
            system.append(g/g.mean())
        for powers in [(16,0),(0,-16)]:
            g=occupied_contact_formula(np.zeros(2),powers)[3]
            system.append(g/g.mean())
        g=occupied_stationary_formula(np.zeros(2),(1,0))
        system.append(g/g.mean())
        system=np.asarray(system)
        need(system[1,1]<-.2 and system[2,0]>.09 and system[2,0]<.11,
             "opposite signatures of the real kinetic matrices")
    elif relative in ("moving","transmit"):
        law=occupied_clock_slopes if relative=="moving" else occupied_transmitted_slopes
        system=law(np.zeros(2))
        need(system.shape==(4,2) and system[1,0]<0 and system[2,0]<-.88 and system[3,0]>1.035,
             "the literal clock, a joint saddle and a joint local minimum")
    elif relative=="marked":
        law=occupied_mark_slopes
        system=law(np.zeros(2))
        need(system.shape==(3,2) and system[1,1]<0 and min(system[2])>0.,
             "different kinetic signatures despite all reachable histories")
    elif relative=="record":
        law=occupied_record_slopes
        system=law(np.zeros(2))
        need(system.shape==(3,2) and system[2,0]<-.2 and min(system[1])>0.,
             "opposite determinants for the same complete eight comparison outcomes")
    elif relative in ("retained","order"):
        law=occupied_order_slopes if relative=="order" else occupied_sector_slopes
        system=law(np.zeros(2))
        need(system.shape==(3,2) and system[1,0]<-3. and min(system[2])>0.,
             "opposite determinants persist on the actual work flags")
    else:
        system=occupied_checked_slopes(np.zeros(2),relative)
        need(system.shape==(4,2) and system[2,0]<0. and system[3,1]>0.,
             "one sign changes even when the public status is perfectly retained")
    b=[np.array([1.,7.])/15]
    for i,row in enumerate(system[1:],1):
        direction=np.array([2.,1.]) if i==3 and relative is None else np.array([1.,2.])
        if relative in ("moving","transmit"):
            # Keep the (1,2) comparison. The positive minimum is close
            # enough to flat weighting to need the exact residual here.
            test=direction*math.sqrt(2/(9*(row@(direction**2))))
            mismatch=1/3-1.5*product(system,(test**2)[:,None])[:,0]
            close(mismatch,(system[:,0]-row[0])/(8-3*row[0]),"analytic cross-test at 1:2")
            if i==3:
                lo=-.007253 if relative=="moving" else -.007695
                need(lo<mismatch[0]<lo+1.e-6,"strict gap at the verified local minimum")
                print("Clock, local minimum vs original, 1:2",mismatch.tolist(),flush=True)
            direction=np.array([1.,7.])
        b.append(direction*math.sqrt(2/(9*(row@(direction**2)))))
    residual=1/3-1.5*product(system,(np.array(b)**2).T)
    close(np.diag(residual),0.,"each logarithmic solution solves its own equation")
    close(residual[:,0],8*(system[:,0]-1)/25,"physical mismatch at fixed scalar units")
    need(np.min(abs(residual[~np.eye(len(system),dtype=bool)]))>.01,"no off-diagonal solution")
    print("Occupied continuum systems",relative,system.tolist(),"metric discrepancy",residual.tolist(),flush=True)
    step=1.e-18
    for root in range(-1,len(system)):
        if root<0:
            def sample(q):
                return state+product(q,gradient)
            x,dx=state,gradient
        else:
            calc=FunctionType(scene.field.__code__,dict(scene.field.__globals__,slope=b[root]))
            def sample(q):
                return calc(1.21+np.einsum("ni,i->n",q,scene.P[0]))
            x=calc(1.21)[0]
            dx=scene.P[0,:,None]*calc(1.21+1j*scene.tiny).imag/scene.tiny
        rows=product(system,registration_euler(x,dx))
        if root<0:
            need(np.min(abs(rows))>1.e-9,"none of the 74 off-shell rows is dropped")
        else:
            close(rows[root],0.,"all independent continuum equations on the matching solution")
            close(rows[:,16:],0.,"same 58 nonmetric equations at the solutions")
            other=np.arange(len(system))!=root
            need(np.min(np.max(abs(rows[other,:16]),axis=1))>.003,"physical metric check")
        errors=[]
        for w in [128,256,512,1024]:
            h=1/w
            split,q,ordinary=source(h,sample,info,weights,base_coef,separate=True)
            if relative is None:
                slopes=[]
                for sigma in [1,-1]:
                    # The limiting two-plane action for the ideal field word.
                    # Only four returned amplitudes enter its first harmonic.
                    raw=np.array([np.trace(occupied_family(q+1j*step*u,sigma,math.pi)[0]).imag/step
                                  for u in np.eye(2)])
                    close(raw,occupied_coefficients(q,sigma,-1.)[-1],"absolute field harmonic on the actual two probes")
                    slopes.append(raw/raw.mean())
                for powers in [(16,0),(0,-16)]:
                    raw=np.array([np.trace(occupied_contact_field(q+1j*step*u,powers)[0]).imag/step
                                  for u in np.eye(2)])
                    close(raw,occupied_contact_formula(q,powers)[3],"reserve and actual field rows")
                    slopes.append(raw/raw.mean())
                raw=np.array([np.trace(occupied_stationary_matrix(q+1j*step*u,(1,0))).imag/step
                              for u in np.eye(2)])
                close(raw,occupied_stationary_formula(q,(1,0)),"all free sharp-name angles and both fields")
                slopes.append(raw/raw.mean())
            elif relative in ("retained","order","record","moving","transmit","marked"):
                slopes=law(q)[1:]
            else:
                slopes=occupied_checked_slopes(q,relative)[1:]
            got=np.vstack((ordinary,product(np.array(slopes),split)))
            expected=rows.copy()
            expected[:,16:64]/=h
            omega=sample(np.zeros((1,4)))[0,16:64].reshape(8,6)
            jac=scene.derivative(scene.calibrated(h*omega,True),True)
            delta=abs(got-np.stack([scene.pull(v,jac) for v in expected]))
            error=np.stack((delta[:,scene.rows].sum(axis=1),delta[:,16:64].sum(axis=1)),axis=1)
            errors.append(error)
            metric=np.max(abs(got[:,:16]),axis=1)
        ratios=np.array(errors[:-1])/errors[1:]
        print("Occupied 74 rows, trial",relative,root,"errors at 1/1024",error.tolist(),
              "ratio range",ratios.min(axis=(0,1)).tolist(),ratios.max(axis=(0,1)).tolist(),
              "metric",metric.tolist(),flush=True)
        need(np.all(ratios>(3.45,1.75)) and np.all(ratios<(4.6,2.4)),"convergence of the independent equations")
        if root>=0:
            need(metric[root]<.0003 and min(metric[other])>.003,"each field law excludes the other lifted solutions")


def occupied_ordinary_gaps(U):
    """Equation (Vh1) as two effects for every corresponding old name.
    Output on a hit and on a refusal. Row tensors include all old inputs.
    The first pair on the left has become the final pair on the right."""
    d=len(U)//4
    rows=U.reshape(d,4,d,4)
    raw=np.einsum("asit,asjt->atsij",rows,rows)
    r=raw[:,:,0:2].sum(axis=2)
    s=raw[:,:,[0,2]].sum(axis=2)
    all_out=raw.sum(axis=2)
    diff=[]
    for m,i,j in [(r,[0,2],[1,3]),(s,[0,1],[2,3])]:
        for A in (m,all_out-m):
            diff.append(np.max(abs(A[:,i]-A[:,j])))
    return np.array(diff)


def occupied_record_check(U,N,agrees,private):
    """Every amplitude of the two honest records, on the filled tape as well."""
    g=np.array([[a,-p],[p,a]])
    dim=len(N)
    f=np.kron(g[:,:1],g[:,:1])
    J=np.kron(np.eye(dim),f)
    ids=np.arange(4*dim)
    b=1-ids//(2*dim)
    reads=[np.diag((ids//2%2==b)*1.),np.diag((ids%2==b)*1.)]
    Y=np.zeros((4*dim,dim))
    Y[4*np.arange(dim)+3*(np.arange(dim)<dim//2)]=N
    Q=product(*reads)
    close(product(U,J),Y,"unconditional correct issuance with a fully fresh pair")
    close(product(Q,U),product(Y,J.T),"complete unnormalized correct channel for all inputs")
    hit=product(U.T,Q,U)
    close(hit,product(J,J.T),"forced joint effect")
    close(np.linalg.norm(hit-np.eye(4*dim),2),1.,"cannot treat old and switched records as the same question")
    close(hit.diagonal()[:4],[p**2,p**3,p**3,p**4],"occupied probabilities on the same current wires")
    priv=[]
    for i in range(2):
        mask=np.kron(g[:,:1],np.eye(2)) if i==0 else np.kron(np.eye(2),g[:,:1])
        K=np.kron(np.eye(dim),mask)
        response=product(U.T,reads[i],U)
        reject=np.eye(len(U))-response
        close(np.linalg.matrix_rank(response),2*dim,"one line has exactly rank half")
        error=np.linalg.norm(product(reject,K),2)
        close(np.linalg.norm(response-product(K,K.T),2),error,"principal angle of two equal-rank projections")
        # Failure on the other old letter in the one-fresh experiment.
        failure=product(K.T,reject,K).reshape(dim,2,dim,2)
        close(failure[:,0,:,0],p*failure[:,1,:,1],"the golden imbalance detects hidden one-wire errors")
        priv.append(error)
    gaps=occupied_ordinary_gaps(U)
    if agrees:
        close(gaps,0.,"both occupied ordinary input comparisons")
        if private:
            close(priv,0.,"both single blanks are protected")
        else:
            need(max(priv)>.2,"phases survive the classical experiment")
    else:
        need(max(gaps)>.001 and max(priv)>.1,"two distinct tests for the altered law")


def occupied_algebra():
    """Exact elimination, including the coherent alternatives excluded by the alphabet."""
    import sympy as sp
    X,u=sp.symbols("p u")
    A,B,C,D=X**2*(u-X**2),X**3*(u-X**3),X**3*(1-u-X**3),X**4*(1-u-X**4)
    poly=((A+B-C-D)**2-4*(A*B+C*D))**2-64*A*B*C*D
    need(sp.rem(sp.expand(poly-X**12*(u-X)**3*(17*u-8-X)),X**2+X-1,X)==0,
         "eliminate the four signed components over the golden field")
    other=(8+X)/17
    need(sp.simplify(other+other.subs(X,-1-X))==sp.Rational(15,17),
         "other root cannot be an algebraic integer")
    # Check the exact rational brackets used for both matter signatures.
    from fractions import Fraction as F
    def box(lo,hi=None):
        return F(lo),F(lo if hi is None else hi)
    def add(x,y):
        return x[0]+y[0],x[1]+y[1]
    def times(x,y):
        t=[i*j for i in x for j in y]
        return min(t),max(t)
    def power(x,n):
        t=box(1)
        for _ in range(n):
            t=times(t,x)
        return t
    def diff(x,y):
        return add(x,times(box(-1),y))
    P=box("0.61803398","0.61803400")
    al=box("0.48586826","0.48586829")
    need(P[0]**2+P[0]<1<P[1]**2+P[1],"rational enclosure for p")
    d=power(P,3)
    need(al[0]**2<d[0] and d[1]<al[1]**2,"rational enclosure for alpha")
    s=diff(times(box(6),al),times(box(32),power(al,3)))
    c=diff(times(box(4),power(d,3)),times(box(3),d))
    for sig,target in [(1,[(217,218),(-21,-20)]),(-1,[(13,14),(251,252)])]:
        b=add(times(box(4),power(P,2)),times(box(sig-1),d))
        for ri,(lo,hi) in zip([box(2),diff(box(-1),times(box(2),P))],target):
            di=times(times(times(box(4),al),d),times(s,diff(times(c,ri),times(al,s))))
            base=times(times(box(16),power(d,2)),b)
            grad=add(base,times(times(box(4*sig),P),di))
            need(F(lo,100)<grad[0] and grad[1]<F(hi,100),"two matter signatures over exact intervals")
            broad=add(base,times(times(times(box("3.9","4"),box(sig)),P),di))
            need(broad[0]>0 or broad[1]<0,"no tuning to a zero")
    print("Occupied ordinary readings: p^12 (u-p)^3 (17u-8-p), trace of spurious root 15/17. Both inertia signs enclosed.",flush=True)


def occupied_ordinary_test():
    from scipy.linalg import block_diag
    occupied_algebra()
    G=np.array([[a,-p],[p,a]])
    B,X,w,s=paired_links(8)
    I=np.eye(4)
    C=I.copy()
    C[np.ix_([1,3],[1,3])]=product(G,G)
    swap=I[[0,2,1,3]]
    q=np.zeros(2)
    M,_,N,_,_,_,_,_,_=paper_record(*q,1,True,True)
    V=block_diag(np.kron(np.eye(8),X),np.eye(32))
    tr=[]
    for O in [I,C,product(swap,C,swap)]:
        A=product(O,B)
        close([np.trace(A),np.trace(product(X,A))],[4*p,0.],"absolute complete first harmonic")
        U=product(V,np.kron(N,A))
        close(abs(U),abs(M),"forced joint response, with both ordered failures retained")
        occupied_record_check(U,N,True,np.array_equal(O,I))
        tr.append(np.trace(product(U,U)))
    need(abs(tr[0]-tr[1])>1,"the second harmonic is not a probability observable")
    close(tr[1],tr[2],"exchanging both names is a change of frame")
    # One genuinely orthogonal rival at the non-integral root.
    u=(8+p)/17
    f=B[0]
    v=np.sqrt(np.array([u,u,1-u,1-u])-f*f)*[1.,1.,-1.,-1.]
    z=np.array([-a*p,p*p,p,-a*p])
    rows=np.array([f,v,z])
    close(product(rows,rows.T),np.eye(3),"the exceptional root really admits both nonsignalling rows")
    other=np.linalg.svd(rows)[2][-1]
    ctl=np.vstack((rows,other))
    rival=product(V,np.kron(N,ctl))
    close(occupied_ordinary_gaps(rival),0.,"classical independence alone in the unrestricted real class")
    need(np.max(abs(abs(rival)-abs(M)))>.04,"the golden integer condition is used")
    gamma=32*9*ALPHA
    for sigma in [1,-1]:
        U=occupied_receipt(N,sigma,gamma)
        occupied_record_check(U,N,False,False)
        f=np.kron(G[:,0],G[:,0])
        initial=np.kron(np.eye(16)[0],f)
        result=product(U,initial[:,None])[:,0]
        A=1-2*p**2*(1-p**12)
        close([result[3]**2,U[1,3]**2,U[33,1]**2],
              [A**2,p**3*A**2,4*p**3*(1-p**12)**2*p**(3-sigma)],
              "ordinary reachable histories: 0,o,11 -> 0,o,01 -> 1,o,01")
        need(U[0,3]**2>0,"the other real old bit is also reached")
        prob=(U.reshape(2,8,2,2,64)[1,:,0,:,:]**2).sum(axis=(0,1))
        M0=occupied_coefficients(q,sigma,math.cos(gamma))[1]
        expected=p**3/2*((1-sigma)*4*p**3*(1-p**12)+sigma*(1-math.cos(gamma))*4*p**3*p**12*M0)
        close(prob[0]-prob[1],expected,"a real old bit changes the local report")
        need(expected>1.e-6,"the already occupied bit is not a dummy catalogue")
        print("Occupied measured path",sigma,"first two",result[3]**2,U[1,3]**2,
              "third",U[33,1]**2,"change from the other line",expected,flush=True)
    # One change of the clock on the admitted sector is still too much.
    # A double failure can rotate two old names and keep both success effects.
    T=np.eye(64)
    T[np.ix_([0,4],[0,4])]=G  # j=0, both issued names wrong
    wrong=product(T,M)
    gaps=occupied_ordinary_gaps(wrong)
    # Here the gap helper uses raw bit positions, so compare success directly.
    close(wrong.reshape(2,8,4,64)[0,:,1:],M.reshape(2,8,4,64)[0,:,1:],
          "both true marks and either singly true mark are unchanged")
    need(max(gaps)>.01,"one cannot simply drop all failed-response tests")
    print("Occupied column choices: trace of square",tr,"two real no-signalling roots checked",flush=True)


def occupied_contact_formula(q,powers):
    """The full D8 work reserve, with a diagonal controller on the two
    already existing bits t and e. No scalar amplitude is fed to a gate."""
    q=np.asarray(q)
    gamma=-p**6-2*sum(q)
    var=(q[0]+p*q[1])/(2*p**4)
    M=np.array([8*p**8*(1-var),4*p**5*(p**4+p**2+2*p**3*var)])
    dM=4*p**4*np.array([[-1.,-p],[1.,p]])
    angle=np.asarray(powers)*ALPHA
    delta=2*a*np.cos(angle-ALPHA)-2*p
    g=-64*p**2*gamma-2*p*(delta@dM)
    return gamma,M,delta,g


def occupied_contact_matrix(N,powers,n=1,by_status=False):
    d=len(N)//2
    g=np.array([[a,-p],[p,a]])
    B=np.kron(g.T,g.T)
    cells=[]
    for k in (0,*powers):
        R=np.eye(4)
        R[np.ix_([1,3],[1,3])]=np.linalg.matrix_power(g,int(k))
        cells.append(product(R,B))
        close([np.trace(cells[-1]),np.trace(cells[-1][::-1])],
              [2*p+2*a*math.cos((k-1)*ALPHA),0.],"both ordinary and flipped cell traces")
    i=np.arange(2*d)
    code=i//d if by_status else (i//(d//2)%2)
    v=(i//(d//8)%2)*(1+code)
    blocks=np.array(cells)[v]
    blocks[:d]=blocks[:d,::-1]
    op=np.einsum("ijk,il->ijlk",blocks,N).reshape(8*d,8*d)
    rest=4**(n-1)
    return np.kron(op,np.eye(rest)).reshape(2*d,4,rest,-1).transpose(
        0,2,1,3).reshape(8*d*rest,-1)


def occupied_contact_field(q,powers,n=1,extra=0):
    N=short_record(*q,uniform=True,extra=extra,detail=True)[0]
    U=occupied_contact_matrix(N,powers,n)
    d=len(N)//2
    gamma,M,delta,g=occupied_contact_formula(q,powers)
    # The old reference is o. Its first column of the 10 status block
    # independently measures the two components in the charged reserve.
    col=(N[d:,0]**2).reshape(2,2,2,-1)
    close(col[:,:,1].sum(axis=(1,2)),4*p**3*gamma**2*M,"reachable old names on both t branches")
    tr=4*p*d-16*p**2*(1-gamma**2)+sum(delta*(d/4-2*p*M))
    close(np.trace(U),tr,"same field inputs and every occupied register")
    return U,N,g


def occupied_contact_word(N,sign,word=None,by_status=False):
    """One lookup of N on s, restorable z, both r,s actually issued.
    t,l,e are work bits. In the small literal check use l as e."""
    d=len(N)//2
    z,t,e,r,s=4*d,2*d,max(d//2,4),2,1
    pre=[(0,r),(-1,r),(0,s),(-1,s),(0,s),(s,z),(z,s),(s,z)]
    switch=(z,t if sign==1 else r)
    controls=[e,s if by_status else t,z]
    pulse=[]
    for i in range(8):
        gray=i^(i>>1)
        j=(i+1)%8
        ix=(gray^j^(j>>1)).bit_length()-1
        inv=bin(gray).count("1")%2==0
        if inv:
            pulse.append((0,r))
        pulse.extend([(-1,r),(-1,r)])
        if inv:
            pulse.append((0,r))
        pulse.append((controls[ix],r))
    post=[switch]+pulse+[switch,(s,r),(0,z),(z,s),(s,z)]
    need(len(post)+len(pre)==46,"every control and inverse charged")
    I=np.eye(8*d)
    ids=np.arange(8*d)
    def gate(key):
        control,i=key
        if control==-1:
            return a*I+p*np.where(ids&i,1.,-1.)[:,None]*I[ids^i]
        return I[ids^np.where(ids&control,i,0)] if control else I[ids^i]
    if word is None:
        labels=(ids&~(z|s))//4+(ids&s)*(z//4)
        mid=[N[labels[:,None],labels[None,:]]*((ids[:,None]&(z|r))==(ids[None,:]&(z|r)))]
    else:
        mid=[gate(key) for key in word]
    g=np.array([[a,-p],[p,a]])
    J=np.kron(np.eye(2*d),np.kron(np.eye(2),g[:,:1]))
    ops=[gate(key) for key in pre]+mid+[gate(key) for key in post]
    U=I
    prefix=[]
    for j,op in enumerate(ops):
        U=product(op,U)
        prefix.append(product(U,J))
        if j==len(ops)-2:
            close(prefix[-1][(ids&z)==0],0.,"a constant before restoration from s alone")
    powers=(16,0) if sign==1 else (0,-16)
    if d==4:
        # The second work bit plays the role of the reserve in this
        # separate exact check, so the axis partition has width one.
        B=np.kron(g.T,g.T)
        test=np.kron(N,B)
        active=1 if sign==1 else 3
        axes=[4*(d+1),4*(d+3)] if by_status else [4*active,4*(d+active)]
        for base in axes:
            pos=[base+1,base+3]
            test[pos]=product(np.linalg.matrix_power(g,sign*16),test[pos])
        test[:4*d]=test[:4*d].reshape(-1,4,8*d)[:,::-1].reshape(4*d,-1)
    else:
        test=occupied_contact_matrix(N,powers,by_status=by_status)
    close(U,test,"actual occupied outcome word, including every error",3.e-10)
    close(product(U.T,U),I,"restorable full record",4.e-10)
    counts=occupied_count(ops) if word is not None else None
    return U,np.array(prefix),counts


def occupied_coincidence(joint):
    """Book 00.3c on a pair of real reported names, both columns occupied."""
    P=joint/joint.sum()
    u,v=P.sum(axis=1),P.sum(axis=0)
    J=(P**2).sum()
    M=(P*np.outer(u,v)).sum()
    K=(u**2).sum()*(v**2).sum()
    d=J-2*M+K
    close(d,((P-np.outer(u,v))**2).sum(),"collision law")
    close(d,2*(v[0]*v[1])**2*((P[:,0]/v[0]-P[:,1]/v[1])**2).sum(),"operational tag test")
    return d


def occupied_contact_test():
    Q=np.array([.009,-.005])
    g=np.array([[a,-p],[p,a]])
    h=1.e-18
    prefixes=[]
    for powers in [(16,0),(0,-16),(0,0),(8,8)]:
        gamma,M,delta,gain=occupied_contact_formula(np.zeros(2),powers)
        U,N,_=occupied_contact_field(np.zeros(2),powers)
        d=len(N)//2
        same=powers[0]==powers[1]
        if not same:
            sign=1 if powers[0] else -1
            word,pre,_=occupied_contact_word(N,sign)
            close(word,U,"same reserve and old address")
            prefixes.append(pre)
        ref=occupied_contact_matrix(N,(0,0))
        occupied_record_check(U,N,powers==(0,0),powers==(0,0))
        # Check each complete ordinary old work name on arbitrary inputs.
        rows=U.reshape(2*d,4,-1)
        old=ref.reshape(2*d,4,-1)
        close(np.einsum("aij,aik->ajk",rows,rows),np.einsum("aij,aik->ajk",old,old),"every former sharp record")
        # One zero-discrepancy single blank extends the passive one-wire test.
        j=np.kron(np.eye(2*d),np.kron(np.eye(2),g[:,:1]))
        close(product(U,j),product(ref,j),"own old r and a free s")
        b=1-np.arange(8*d)//(4*d)
        sbit=np.diag(((np.arange(8*d)%2)==b)*1.)
        close(product(U.T,sbit,U),product(ref.T,sbit,ref),"second line has its own exact effect")
        # Reach 00 on the first call from the fresh state. The 00
        # confirmed old input of the next call needs z=1, not z=0.
        fresh=np.kron(np.eye(2*d)[:,0:1],np.kron(g[:,:1],g[:,:1]))
        need(product(U,fresh)[4*d,0]**2>.1,"reachable fully registered old status")
        # From z=1,o use the 11 status-preserving block to see t,e.
        col=U[4*d:,4*d].reshape(2,2,2,-1,2,2)
        joint=(col[:,:,1]**2).sum(axis=(1,2,4)).T
        close(joint.sum(axis=0),4*p**2*gamma**2*M,"two occupied paths from a single origin")
        pred=p**2+p**2*np.cos((np.asarray(powers)-1)*ALPHA)**2
        close(joint[0]/joint.sum(axis=0),pred,"local first-line failure detects the other bit")
        defect=occupied_coincidence(joint)
        if same:
            close([gain[0]-gain[1],defect],0.,"identical tag responses give equal weights")
        else:
            need(abs(gain[0]-gain[1])>.15 and defect>1.e-5,"two occupied controllers give unequal weights")
        for q in [np.zeros(2),Q]:
            for n,extra in [(1,0),(1,2),(2,0)]:
                raw=np.array([np.trace(occupied_contact_field(q+1j*h*v,powers,n,extra)[0]).imag/h
                              for v in np.eye(2)])
                close(raw,occupied_contact_formula(q,powers)[3],"both derivatives on actual full work")
        print("Occupied tag",powers,"first-yes",pred.tolist(),"defect",defect,
              "raw/K",gain.tolist(),"relative", (gain/gain.mean()).tolist(),flush=True)
    close(prefixes[0],prefixes[1],"all intermediate states, even when only s is blank")


def occupied_contact_literal(word,N,axis):
    runs=[]
    data=[]
    for sign in (1,-1):
        U,trail,cost=occupied_contact_word(N,sign,word)
        runs.append(trail)
        data.append((np.trace(U),cost))
    close(runs[0],runs[1],"all old names, same fresh prehistory even if only s is free",2.e-10)
    need(data[0][1]==data[1][1],"actual time and gross price of the two controls")
    middle,_,mc=occupied_contact_word(N,-1,word,True)
    need(mc==data[0][1],"same charge as the intervening equal-weight controller")
    data.append((np.trace(middle),mc))
    print("Occupied preserving every name, literal",axis,data,flush=True)
    return np.array([t for t,_ in data[:2]])


def occupied_literal_contrast(both):
    """A change in a leading trace gives a nonzero change of the whole price."""
    need(len(both)==2,"both independent equal-q field questions")
    v=np.asarray(both[0])-np.asarray(both[1])
    leading=8*p*(math.cos(4*ALPHA)*math.sin(4*ALPHA))**4
    old=leading*(1-math.cos(80*ALPHA))*math.cos(6*ALPHA)**2
    new=leading*(2*a*math.cos(15*ALPHA)-2*p)
    close(v[0],[-old,old],"old name contrast with opposite signs")
    close(v[1,0],new,"different complete returns while every work name stays fixed")
    for L,val in [(250,old),(146,new)]:
        need(abs(val)>.1 and abs(math.cos(L*ALPHA))>.05,"nonzero marked leading response")
        need(math.log10(128/abs(val*math.cos(L*ALPHA)))+
             L*math.log10(BETA/(22*L))< -450,"every remaining harmonic is negligible")
    close(v[1,1],0.,"the other control acts on an orthogonal unused work axis")
    print("Occupied literal trace contrasts",v.tolist(),flush=True)


def occupied_intermediate():
    """Actual adjacent price alternatives at the same gross clock cost."""
    h=1.e-18
    for q in [np.zeros(2),np.array([.009,-.005])]:
        m,N,_=occupied_contact_field(q,(16,0))
        z=occupied_contact_field(q,(0,-16))[0]
        mid=occupied_contact_word(N,-1,by_status=True)[0]
        gamma,M,Delta,_=occupied_contact_formula(q,(0,-16))
        d=len(N)//2
        close(np.trace(mid),4*p*d-16*p**2*(1-gamma**2)+Delta[1]*(d/2-2*p*sum(M)),
              "exact heat harmonics on the comparator that uses the new status")
        result=np.array([np.trace(v) for v in (m,mid,z)])
        need(min(np.diff(result))>d/10,"same-length balanced price is strictly in the middle")
        for n in [1,2]:
            def trace(q):
                N=short_record(*q,uniform=True,detail=True)[0]
                return np.trace(occupied_contact_matrix(N,(0,-16),n,True))
            slope=[trace(q+1j*h*v).imag/h for v in np.eye(2)]
            close(slope,-64*p**2*gamma,"same weights at actual middle wiring")
        print("Occupied three first traces",result.tolist(),"balanced",slope,flush=True)


def occupied_stationary_formula(q,profile):
    """The full-block stationary limits before normalization."""
    gamma,M,_,_=occupied_contact_formula(q,(0,0))
    eps,choice=profile
    if choice==0:
        return np.array([-16*gamma*(2+2*anchor)]*2)-32*p**5*np.array([1.,p])
    return np.array([-16*gamma*((1+eps)*anchor+2*choice*p*p)]*2)


def occupied_stationary_matrix(q,profile,extra=0,raw=False):
    from scipy.linalg import block_diag
    eps,choice=profile
    N=short_record(*q,uniform=True,extra=extra,detail=True)[0]
    d=len(N)//2
    f=np.array([p,a*p,a*p,p*p])
    blocks=[]
    proj=[]
    for j in [0,1]:
        h=np.eye(4)[3*(1-j)]
        lam=h@f
        b=math.sqrt(1-lam**2)
        u=(f-lam*h)/b
        H=np.outer(h,h)
        D=np.outer(u,u)
        for w in range(d):
            if choice==0:
                need(eps==1,"chosen orientation of the stationary adversary")
                r=-1 if j==1 and w<d//2 and w//(d//8)%2 else 1
            else:
                r=choice*(-1 if j==1 and w==0 else 1)
            W=lam*(H+eps*D)+b*(np.outer(h,u)-eps*np.outer(u,h))+r*(np.eye(4)-H-D)
            blocks.append(W)
            proj.append(np.eye(4)-H)
    W=np.array(blocks)
    U=product(block_diag(*W),np.kron(N,np.eye(4)))
    if raw:
        return U,N,W,np.array(proj)
    return U


def occupied_stationary_residues():
    """Exact three skew entries of both physical status blocks."""
    import sympy as sy
    t=sy.symbols("t")
    def div(u,n):
        v=sy.Poly(sy.rem(sy.expand(u),t**4+t**2-1,t),t)
        return all(int(c)%n==0 for c in v.all_coeffs())
    G=sy.Matrix([[t,-t**2],[t**2,t]])
    B=sy.kronecker_product(G.T,G.T)
    I=sy.eye(4)
    F=I[::-1,:]
    R=[]
    for i in (1,2):
        M=I.copy()
        M[i,i]=M[3,3]=2*t**2-1
        M[i,3]=-2*t**3
        M[3,i]=2*t**3
        R.append(M)
    for swap in [0,1]:
        for x in [0,1]:
            for y in [0,1]:
                U=I[[0,1+swap,2-swap,3],:]*R[0]**x*R[1]**y*B
                V=F*U
                A=U-U.T
                H=V-V.T
                vals=[A[1,3],H[0,1],H[0,2]]
                ref=[2*t**3*s for s in (1+swap*(x+y),x,y)]
                need(all(div(r-s,4) for r,s in zip(vals,ref)),"three simultaneous failure directions")
                need(not div(vals[0],4) or not div(sum(vals[1:]),4),"literal stationarity obstruction")
                need(not any(div(entry,2) for entry in U),"every occupied input can create every ordered pair")
    # The signs of the first derivatives do not rely on floating point.
    # Remainders are in Z[p]. Bracket p using a strict rational interval.
    v=sy.symbols("p")
    a2=lambda x:sy.rem(sy.expand(x),v**2+v-1,v)
    def bounds(r,lo,hi):
        s=a2(r)
        for num in [61803398874989484820,61803398874989484821]:
            z=s.subs(v,sy.Rational(num,10**20))
            need(lo<z*10**6<hi,"exact bounds for the signed coefficients")
    need(61803398874989484820**2+61803398874989484820*10**20<10**40<
         61803398874989484821**2+61803398874989484821*10**20,"enclosure of the unique positive root")
    c,d=1,t
    cos=[c,d]
    for j in range(2,18):
        c,d=d,sy.rem(sy.expand(2*t*d-c),t**4+t**2-1,t)
        cos.append(d)
    def delta(k):
        return sy.expand(2*t*cos[k]-2*t**2).subs(t**2,v)
    base=16*v**6*(2+2*(v**2+v**4))
    for r,lo,hi in [(64*v**8+8*v**5*delta(15),-484937,-484936),
                    (64*v**8+8*v**6*delta(15),220652,220653),
                    (64*v**8-8*v**5*delta(17),1885908,1885909),
                    (64*v**8-8*v**6*delta(17),1685914,1685915),
                    (base-32*v**5,-160800,-160799),
                    (base-32*v**6,941339,941340)]:
        bounds(r,lo,hi)


def occupied_stationary_test():
    occupied_stationary_residues()
    h=1.e-18
    L=146
    # Sum j^k sigma^(j-1) for k<=3, using j^3<=8*4^(j-2) at j>=2.
    log_tail=math.log10(16)+L*math.log10(3*BETA/(22*L))
    need(log_tail< -450 and log_tail<-12-(4*L+12)*math.log10(3),
         "the whole priced tail lies below the nonzero algebraic obstruction")
    for q in [np.zeros(2),np.array([.015,-.007])]:
        for eps,s in [(1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
            profile=(eps,s)
            U,N,W,Q=occupied_stationary_matrix(q,profile,raw=True)
            d=len(N)//2
            n=np.diag(N)
            need(n[d]<-.2 and min(np.delete(n,d))>.2,"only one negative entry of the old block")
            close(np.linalg.det(W),eps,"one orientation for the full register")
            close(product(U.T,U),np.eye(len(U)),"orthogonal continuation in the given component")
            f=np.array([p,a*p,a*p,p**2])
            close(np.einsum('wij,j->wi',W,f),np.eye(4)[[3]*d+[0]*d],"honest pair for all old work")
            # All 6d tangential equations and the 6d eigenvalues of the Hessian.
            S=np.einsum("wij,wjk,wkl,w->wil",Q,W,Q,n)
            close(S,S.transpose(0,2,1),"all skew equations including the old working record")
            hess=[]
            for i,A in enumerate(S):
                idx=[0,1,2] if i<d else [1,2,3]
                vals=np.linalg.eigvalsh(A[np.ix_(idx,idx)])
                hess.extend(vals-vals.sum())
            signs=np.sign(hess)
            need(np.min(abs(np.array(hess)))>.07,"uniform gap of the angular roots")
            if s==0:
                need(min(signs)<0<max(signs),"internal saddle survives every first-order condition")
            else:
                close(signs,-s,"all local signs at a stable extremum")
            # Contract all elements of the two derivatives, including failures.
            for extra in [0,2]:
                g=np.array([np.trace(occupied_stationary_matrix(q+1j*h*v,profile,extra)).imag/h
                            for v in np.eye(2)])
                close(g,occupied_stationary_formula(q,profile),"independent field variations at the stationary branch")
            if not np.any(q):
                print("Occupied stationary",profile,"Hessian + / -",sum(signs>0),sum(signs<0),
                      "raw/K",g.tolist(),"relative",(g/g.mean()).tolist(),flush=True)


def occupied_status_test():
    """One call, actual repeated status interrogation, two different
    order questions. Check the saturation ranks before factoring."""
    N=[]
    u=[]
    for q in [np.array([.028,-.017]),np.array([-.014,.016]),np.array([-.017,.028])]:
        _,_,F,_,_,_,_,_,v=paper_record(*q,1,True,True)
        N.append(F)
        u.append(v)
    d=len(u[0])
    eye=np.eye(d)
    o=eye[0]
    def P(x):
        return np.outer(x,x)
    def w(x):
        return (x-x[0]*o)/math.sqrt(1-x[0]**2)
    def plane(x):
        return P(o)+P(w(x))
    def eta(x):
        return 4*p**3*(1-x[0]**2)
    def duplicate(t):
        return np.kron(t,np.eye(4))
    X=duplicate(N[0])
    Y=duplicate(N[1])
    R=product(X.T,Y)
    H=np.diag([0.]*(4*d)+[1.]*(4*d))
    F=product(X.T,H,X)
    diff=F-product(Y.T,H,Y)
    need(np.linalg.matrix_rank(R-np.eye(len(X)),tol=1.e-10)==8 and
         np.linalg.matrix_rank(diff,tol=1.e-10)==16,"the two sharp status ranks are saturated")
    M=np.column_stack([R-np.eye(len(X)),product(F,R-np.eye(len(X)))])
    U,spec,_=np.linalg.svd(M,full_matrices=False)
    basis=U[:,spec>1.e-10]
    need(basis.shape[1]==16,"two saturated support images")
    close(product(basis,basis.T,diff),diff,"defect lies exactly in the two occupied images",1.e-9)
    a0,b0=u[:2]
    angle=w(a0)@w(b0)
    for step in [N[0][d:,:d],N[0][:d,d:]]:
        close(product(step.T,step),eta(a0)*plane(a0),"two actual status changes")
        close(product(step.T,plane(b0),step),angle**2*eta(a0)*plane(a0)+
              4*p**3*(1-angle**2)*P(o-a0[0]*a0),"two changes, the last one on a different question")
    # Align the full corrected output on the cyclic work plane but
    # freely rotate an unused part. Both responses must be conjugate.
    from scipy.linalg import null_space
    rest=null_space(np.stack([o,*u]))
    B=np.eye(4)
    B[1:3,1:3]=np.array([[a,-p],[p,a]])
    T=np.kron(np.eye(2),np.eye(4*d)+np.kron(product(rest,rest.T),B-np.eye(4)))
    K=sharp_writer(np.eye(2*d),0)
    first=product(T,K,X)
    second=product(T,K,duplicate(N[2]))
    z=a0-u[2]
    O=eye-2*P(z)/(z@z)
    change=np.kron(np.eye(2),duplicate(O))
    close(product(change,first,change.T),second,"every moment, including the hidden complement")
    close(occupied_effects(first)[2],occupied_effects(X)[2],"natural repeated status at fixed input")
    close(occupied_effects(first)[3],occupied_effects(X)[3],"natural repeated status with actual old return")
    # Exact repeated-archive control with a genuine occupied discrepancy.
    for n in [1,2]:
        target,_,N0,_,_,_,shift,_,_=paper_record(0.,0.,n,True,True)
        U=shift(occupied_receipt(N0,1,32*9*ALPHA))
        gap=occupied_return_defect(U,N0,n)
        need(np.max(gap)>1.e-5,"altering only occupied evolution changes the coherent return")
        close(occupied_return_defect(target,N0,n),0.,"old return on the undisturbed archive")
    print("Occupied status, ranks 8/16; all old effects, one changed question and unitary conjugacy",flush=True)


def occupied_return_defect(U,N,n):
    """Two calls, a single status measurement between them. No reset,
    no question on the intervening work or on the archive."""
    d=len(N)//2
    l=4**n
    eye=np.eye(l)
    K=product(U,np.kron(N.T,eye)).reshape(2,d,l,2,d,l)
    # Select the same w on the two status blocks from the first column.
    w=N[d+1:,0].copy()
    w/=np.linalg.norm(w)
    out=[]
    for j in range(2):
        for k in range(2):
            col=U[:,j*d*l:j*d*l+l].reshape(2,d,l,l)[k]
            a0=N[k*d,j*d]
            b0=w@N[k*d+1:(k+1)*d,j*d]
            A,B=a0**2,b0**2
            m=A-B
            need(m>.04 and B>0.,"coherent return has strict positive coefficients")
            V=K[k,0,:,k,0,:]
            W=np.einsum(
                "itsr,s->itr",K[k,1:,:,k,1:,:],w)
            y=np.einsum("i,itr->tr",w,W)
            close(col[0],a0*V,"old direction before coherent return")
            close(col[1:],b0*W,"complement before coherent return")
            actual=product(U[j*d*l:j*d*l+l,k*d*l:(k+1)*d*l],col.reshape(d*l,l))
            # Equality of quadratic forms tests real and complex tapes.
            lhs=product(actual.T,actual)-m**2*eye
            z=(W-np.einsum('i,tr->itr',w,V)).reshape(-1,l)
            rhs=m*B*product(z.T,z)+B**2*product((V-y).T,V-y)
            close(lhs,rhs,"joint mass minus the squared measured difference")
            out.append(np.diag(lhs))
    return np.array(out).reshape(2,2,l)


def occupied_return_test():
    q=np.zeros(2)
    for powers in [(16,0),(0,-16),(0,0),(8,8)]:
        U,N,_=occupied_contact_field(q,powers)
        gap=occupied_return_defect(U,N,1)
        if powers==(0,0):
            close(gap,0.,"no dependence of the writer on the old direction")
        else:
            need(gap[0,1,3]>.0005,"coherent return on an actual 11 record")
        print("Occupied coherent return",powers,"joint excess at j,k,x = 0,1,11",gap[0,1,3],flush=True)
    for sigma in [1,-1]:
        U,_,N,_,_=occupied_family(q,sigma,32*9*ALPHA)
        gap=occupied_return_defect(U,N,1)
        close(gap[:,:,[0,3]],0.,"two agreeing first receipts are blind without sharp names")
        need(gap[0,1,1]>1.e-5,"the actually reached split receipt is decisive")
        print("Occupied coherent return, mixed record",sigma,gap[0,1,1],flush=True)


def occupied_checked_links(flag):
    """The one switch is the return of e from r or z. Not a choice of price."""
    return [(3,2),(1,0),(0,2),(2,1),(1,3),(0 if flag else 2,1),
            (2,0),(1,2),(2,0),(0,2),(3,2)]


def occupied_checked_truth():
    from itertools import product as tuples
    from fractions import Fraction as F
    import sympy as sy
    old=list(tuples(range(2),repeat=4))
    def step(table,gate):
        i,j=gate
        new=table.copy()
        new[:,j]^=table[:,i]
        return new
    stamps=[]
    for flag in [False,True]:
        ops=occupied_checked_links(flag)
        A=np.array(old)
        j,e,r,s=A.T.copy()
        agree=(r==s)
        dis=r^s
        hist=[A]
        for g in ops:
            hist.append(step(hist[-1],g))
        close(hist[7][:,0],dis,"the intermediate status is precisely the mismatch test")
        close(hist[8][agree,2],j[agree],"before readback r is the old calculated status")
        close(hist[8][agree,0],0,"the original status is cleared on every good history")
        close(hist[9][agree,0],j[agree],"recovered from a physical record bit")
        close(hist[-1].T,[j^(flag*dis),e^(flag*dis),s^j,r^j],"ordered comparison on every bit pattern")
        stamps.append(np.array(hist)[:,agree])
        good=A[agree]
        want=hist[-1][agree]
        # Include every simultaneous deletion. The earlier receipt and
        # the field comparison themselves are fixed stages of this test.
        images=good[None]
        for i,k in ops:
            new=images.copy()
            new[:,:,k]^=new[:,:,i]
            images=np.concatenate((images,new),axis=0)
        valid=np.where(np.all(images==want,axis=(1,2)))[0]
        need(valid.tolist()==[2047],"no comparison subsequence on the eight actual input names")
        oldstates=hist[8][agree]
        for cue in tuples(range(2),repeat=2):
            need(set(oldstates[(oldstates[:,1]==cue[0])&(oldstates[:,3]==cue[1]),2])=={0,1},
                 "nothing outside r recovers j on the good subspace")
    close(stamps[0],stamps[1],"all physical prefixes on the code, hence all their coherences")
    # Recompute the two gradients from the full D8 factors over Q[a].
    w,x,y=sy.symbols('a x y')
    mod=w**4+w**2-1
    def red(t):
        return sy.rem(sy.cancel(sy.expand(t)),mod,w)
    P=w*w
    k=2*P**5
    u=-P**6-2*k*(x+y)
    M=-2*P**3*w*P*P*(x+y-2)
    J=4*P**6*w*P*P*(x+y+2)+8*P**3*w*P*(P*P-P*(P*P*x+P*y))
    T=-2*J+4*u*M
    ta=2*(-4*(1-u*u))
    tb=2*P**2*(-4*(1-u*u))-4*w*P**3*T
    deriv=lambda t: [red(t.diff(v).subs({x:0,y:0})) for v in (x,y)]
    goal=[red(2*z-32*P**8) for z in (1088*(1+2*P)-2432,984*(1+2*P)-2200)]
    need(deriv(ta)==[red(k*32*P**6)]*2 and deriv(tb)==[red(k*d) for d in goal],
         "checked signs in the algebraic ring including the reserve")
    # Bound exact linear forms using rational brackets, before dividing.
    lo=F("0.6180339887498948")
    hi=F("0.6180339887498949")
    need(lo*lo+lo<1<hi*hi+hi,"exact enclosure for the two new sensitivities")
    def endpoint(z,r):
        return int(z.coeff(w,0))+int(z.coeff(w,2))*r
    for r in (lo,hi):
        g0,g1=(endpoint(z,r) for z in goal)
        ratio=2*g0/(g0+g1)
        need(F("1.00275")<g0<F("1.00277") and F("-.09939")<g1<F("-.09937")
             and F("2.2200")<ratio<F("2.2201"),"signed limit, positive common gain")
    tbb=2*(P**2*P**2+P*P)*(-4*(1-u*u))+2*w*P**4*T
    need(deriv(tbb)==[red(k*z) for z in (2176*P-1344,1840*P-1136)],
         "absolute comparison, same two old names")
    lo=F("0.61803398874989484820458683436563811772")
    hi=lo+F(1,10**38)
    need(lo*lo+lo<1<hi*hi+hi,"rational boundary for both literal alarms")
    for relative in [False,True]:
        dC=red(sy.chebyshevt(16 if relative else 32,w)-1)
        base=32*P**6*(1 if relative else P**2+P**4)
        for side in [0,1]:
            X=[red(base+(1-2*side)*16*P**(5 if relative else 7)*dC*v) for v in (1,P)]
            for r in [lo,hi]:
                r0,r1=(endpoint(z,r) for z in X)
                need(r0+r1>F(1,4) and r1>F(3,10) and (r0>1 if side else r0<F(-1,25)),
                     "the sign of the determinant is not a rounding effect")
    print("Both physical comparisons, every prefix, both readbacks, no deletion, signed second row",goal,flush=True)


def occupied_checked_matrix(N,flag,n=1,return_prefixes=False,relative=True):
    """Fresh preparation, genuine retention of the input status,
    the old question, two comparisons and readback in one clock."""
    d=len(N)//2
    X=np.eye(2)[::-1]
    I=np.eye(2)
    g=np.array([[a,-p],[p,a]])
    j,e,r,s=4*d,max(d//2,4),2,1
    ids=np.arange(8*d)
    def cx(A,target,control):
        return A[np.where(ids&control,ids^target,ids)]
    A=np.kron(np.eye(2*d),np.kron(product(g,X),product(g,X)))
    if relative:
        A=cx(cx(A,r,j),s,j)
    U=product(np.kron(N,np.eye(4)),A)
    old=U.copy()
    bits=j,e,r,s
    if return_prefixes:
        cols=np.kron(np.eye(2*d),np.kron(g[:,:1],g[:,:1]))
        capture=[product(A,cols),product(U,cols)]
    for i,(c,t) in enumerate(occupied_checked_links(flag)):
        U=cx(U,bits[t],bits[c])
        if return_prefixes:
            capture.append(product(U,cols))
    # Independent construction from the actual terminal labels.
    b=(ids//j)
    parity=(ids%2)^((ids//2)%2)
    out=ids^((parity^b)*3)^((flag*parity)*(j+e))
    close(U[out],old,"same two reported comparisons, including a mismatch")
    if return_prefixes:
        return U,np.array(capture)
    rest=4**(n-1)
    return np.kron(U,np.eye(rest)).reshape(2*d,4,rest,-1).transpose(0,2,1,3).reshape(8*d*rest,-1)


def occupied_checked_field(q,flag,n=1,extra=0,relative=True):
    N,xe,old=short_record(*q,extra=extra,detail=True)
    A=occupied_checked_matrix(N,flag,n,relative=relative)
    u=-p**6-2*sum(q)
    d=len(xe)
    J=np.trace(product(xe,N[d:,d:]))/p
    t=2*p**2*np.trace(N)-4*a*p**3*J if flag else 2*np.trace(N)
    g=2*old+32*p**2*u if flag else np.repeat(-32*u,2)
    if not relative:
        t=2*p**2*np.trace(N[:d,:d])+2*p*np.trace(N[d:,d:])
        g=np.repeat(-32*u*(p**2+p**4),2)
        if flag:
            g+=p*(-32*p**2*u-old)
            t+=2*a*p**4*J
        else:
            t+=2*p**3*d
    close(np.trace(A),t,"full trace when both old and new data are read")
    return A,g


def occupied_checked_test(relative):
    for q in (np.zeros(2),np.array([.007,-.002])):
        N=short_record(*q,detail=True)[0]
        d=len(N)//2
        u,h=occupied_checked_matrix(N,False,return_prefixes=True,relative=relative)
        v,k=occupied_checked_matrix(N,True,return_prefixes=True,relative=relative)
        close(h,k,"identical at each stage, every work input and current source")
        close(h[8,4*d:],0,"alarm off on the freshly recorded comparison")
        close(h[9,4*d:],0,"alarm is still clear before the only readback")
        close(h[10],h[9][np.arange(8*d)^(((np.arange(8*d)//2)%2)*4*d)],
              "z recovered exclusively from r")
        # Rotate both outputs into the same names by their declared readout.
        ids=np.arange(8*d)
        dis=(ids%2)^((ids//2)%2)
        corr=ids^(dis*(4*d+d//2))
        close(v[corr],u,"exact physical charge changes when restoration is made coherent")
        for col in (0,3):
            trace=np.kron(np.eye(2*d),np.eye(4)[:,[col]])
            close(np.sum(product(u,trace)[dis==1]**2,axis=0),2*p**3,
                  "joint mismatch in the first genuinely occupied turnover")
        rr=u.reshape(2*d,4,-1)
        ss=v.reshape(2*d,4,-1)
        close(np.einsum('kwi,kwj->wij',rr,rr),np.einsum('kwi,kwj->wij',ss,ss),
              "the effects of all four ordered final records on every occupied input")
        need(np.max(abs(v-u))>.1,"different paid work on the remaining ordinary inputs")
        for variant in [False,True]:
            for n,extra in ((1,0),(2,0),(1,2)):
                W,g=occupied_checked_field(q,variant,n,extra,relative)
                dx=np.array([np.trace(occupied_checked_field(q+1j*1.e-18*x,variant,n,extra,relative)[0]).imag/1.e-18
                             for x in np.eye(2)])
                close(dx,g,"actual signed source with every reserve column and every old cell")
                if n==1 and not extra and not np.any(q):
                    need((g.prod()<0)==(variant and relative),"opposite determinants on the very same current record")
                    print("Actual comparisons",relative,variant,"trace",np.trace(W),"raw/K",g.tolist(),
                          "relative",(g/g.mean()).tolist(),"residual",8*(g[0]/g.mean()-1)/25,flush=True)



def occupied_checked_literal(main_word,sign,command,seed,identity,relative=True):
    """On the four-dimensional old example, compute every prefix as
    an integer polynomial; evaluate only for an independent cost check."""
    z,e,r,s=16,4,2,1
    bits=z,e,r,s
    def cx(control,target):
        return ("C",target,control)
    front=[("X",r,0),("G",r,0),("X",s,0),("G",s,0)]
    if relative:
        front.extend([cx(z,r),cx(z,s)])
    def ev(X):
        return np.einsum('...k,k->...',np.asarray(X,dtype=float),a**np.arange(4))
    N=identity.copy()
    for op in main_word:
        N=command(N,op)
    N=ev(N[::4,::4])
    outcomes=[]
    for flag in [False,True]:
        tails=[cx(bits[i],bits[j]) for i,j in occupied_checked_links(flag)]
        word=[[op] for op in front+main_word]+[tails[:2]]+[[op] for op in tails[2:]]
        whole=np.concatenate((identity,seed),axis=1)
        matrices=[]
        prefixes=[]
        for stage in word:
            step=identity.copy()
            for op in stage:
                whole=command(whole,op)
                step=command(step,op)
            matrices.append(ev(step))
            prefixes.append(whole[:,len(whole):].copy())
        U=whole[:,:len(whole)]
        t1=U[np.arange(len(U)),np.arange(len(U))].sum(axis=0)
        close(ev(U),occupied_checked_matrix(N,flag,relative=relative),"exact polynomial word versus ordered comparison",5.e-10)
        cost=occupied_count(matrices)
        need(cost[0]==54+2*relative,"the comparison actually completes at stage 56")
        outcomes.append((np.array(prefixes),t1,cost,ev(t1)))
    X,Y=outcomes
    need(np.array_equal(X[0],Y[0]),"the two paid checks agree at every registered prefix")
    need(X[2]==Y[2] and abs(X[3]-Y[3])>.1 and abs(math.cos(X[2][0]*ALPHA))>.1,"strict price gap at the same length")
    print("Literal comparison with actual readback",relative,sign,X[2],"first traces",X[3],Y[3],flush=True)
    return X[1],Y[1]


def occupied_checked_coverage(n,damage,relative):
    """Density matrices of actual trajectories. The only work used
    here is a two-plane and one direction for the negative control."""
    u=-p**6
    eta=4*p**3*(1-u*u)
    o=np.eye(3)[0]
    Pi=np.diag([1.,1.,0.])
    eye=np.eye(3)
    S=-2*u*math.sqrt(1-u*u)
    C=2*u*u-1
    D=np.array([[C,-S,0],[S,C,0],[0,0,1.]])
    e=(p,a)
    R=np.array([[(j==i)*eye+e[j]*e[i]*(D-eye) for i in (0,1)] for j in (0,1)])
    data={(0,(-1,)*n):np.outer(o,o)}
    total=0.
    cov={}
    for step in range(1,2*n+2):
        nxt={}
        prob=0.
        leak=0.
        for (i,tape),rho in data.items():
            letter,rest=tape[0],tape[1:]
            leak+=np.trace(rho)-np.trace(product(Pi,rho))
            if letter<0:
                options=[(3*(1-i*relative),1.)]
            else:
                options=[(z^3*i*relative,p**(2+bin(z^letter).count("1"))) for z in range(4)]
            for j in (0,1):
                block=R[j,i]
                arr=product(block,rho,block.T)
                if j!=i:
                    prob+=np.trace(arr)
                for z,weight in options:
                    rec=(2*(z%2)+z//2)^(3*j)
                    pre=weight*arr
                    if step==2*n:
                        key=(j,z,rest)
                        cov[key]=cov.get(key,0.)+pre
                    # All orientations on the active plane are allowed
                    # to depend on the complete ordinary archive.
                    turn=eye
                    if z in (1,2):
                        mode=(sum(rest)+z+j)%2
                        turn=np.diag([1.,(-1.)**mode,1.])
                        if damage and j==1 and z==2:
                            turn=eye[[0,2,1]]
                    key=(j,rest+(rec,))
                    nxt[key]=nxt.get(key,0.)+product(turn,pre,turn.T)
        close(sum(map(np.trace,nxt.values())),1.,"all actual histories paid in the comparison test")
        close(eta-prob,eta*leak,"saturation uses the first observed change rate")
        if step>=n+2:
            total+=eta-prob
        data=nxt
    if damage:
        need(total>1.e-6,"a live direction can be lost despite both honest conversions")
    else:
        close(total,0.,"all rechecks keep the original transition rate")
        need(len(cov)==8*4**(n-1),"every combination of both named outcomes and the rest of the tape")
        ratios=[np.linalg.eigvalsh(x[:2,:2]/np.trace(x))[0] for x in cov.values()]
        need(min(ratios)>1.e-12,"every archive address is reached in two independent work directions")
        print("Active comparison",relative,n,"pairs",2*n+1,"calls",len(cov),"blocks",min(ratios),flush=True)
    return total



def occupied_checked_geometry(q,relative=True):
    """The two reported answers are fixed. Compute the part contested
    by independent variations of the work after a discrepancy."""
    from scipy.linalg import block_diag
    N=short_record(*q,detail=True)[0]
    d=len(N)//2
    gamma=-p**6-2*sum(q)
    c=gamma**2
    D=(N[d:,d:]-np.eye(d))/p
    plane=product(D.T,D)/(4*(1-c))
    H=np.array([[p**2,-a*p**2],[-a*p**2,p]])
    eye=np.eye(2*d)
    M=eye+np.kron(H,D)
    proj=np.kron(np.eye(2),plane)
    tau=np.sqrt(1-4*p**4*(1-c))
    Q=product(M,eye+(1/tau-1)*proj)
    close(product(H,H),H-p**4*np.eye(2),"the two previous statuses and their opposite signs")
    close(product(M.T,M),eye+(tau*tau-1)*proj,"all four charged moving singular values")
    close(product(Q.T,Q),eye,"orthogonal polar motion at finite resolution")
    # Correctly indexed contraction, not a prescribed independence assumption.
    U=occupied_checked_matrix(N,False,relative=relative)
    contract=p*M if relative else np.repeat([p,-p**2],d)[:,None]*N
    for name in (1,2):
        close(U[name::4,name::4],contract,"each of the two directions of disagreement")
    agree=2*p**2*np.trace(N) if relative else 2*(p**2*np.trace(N[:d,:d])+p*np.trace(N[d:,d:]))
    close(np.trace(U[0::4,0::4])+np.trace(U[3::4,3::4]),
          agree,"agreement sector, the physical status is already witnessed")
    t=np.sqrt(1-4*p**3*(1-c))
    proj0=np.eye(d)+(1/t-1)*plane
    Q0=block_diag(product(N[:d,:d],proj0),product(N[d:,d:],proj0))
    close(product(Q0.T,Q0),eye,"status retained on either line, independently variable work")
    return U,N,proj,Q,Q0


def occupied_checked_polar_test(relative):
    # Rotate the origin-free part of the work back to its measured
    # direction. This is a change of frame in the test, not a gate.
    def align(N,P0):
        d=len(N)//2
        v=N[d+1:,0]
        w=v/np.sqrt(v@v)
        x=P0[1:,0]
        x=x/np.sqrt(x@x)
        K=np.outer(w,x)-np.outer(x,w)
        B=np.eye(d,dtype=N.dtype)
        B[1:,1:]+=K+product(K,K)/(1+x@w)
        return np.kron(np.eye(2),B)
    # Coordinate-free central vector of the real rotation plane.
    for q in [np.zeros(2),np.array([.006,-.005])]:
        U,N,proj,Q,Q0=occupied_checked_geometry(q,relative)
        d=len(N)//2
        w=N[d:,0]
        target=np.outer(w,np.eye(d)[0])
        eye=np.eye(len(N))
        gamma=-p**6-2*sum(q)
        for keep in (False,True):
            polar=Q0 if keep else Q
            tau=np.sqrt(1-4*p**(3 if keep else 4)*(1-gamma**2))
            for mode in (-1,0,1):
                # The trace on the active work is -4, 0 or 4 in each cell.
                sign=eye+(mode-1)*proj if mode else eye-2*np.kron(np.diag([1,0]),proj[:d,:d])
                old=product(sign,polar.T) if keep or relative else product(N.T,sign)
                if keep:
                    for start in (0,d):
                        B=product(old[start:start+d,start:start+d],U[1::4,1::4][start:start+d,start:start+d])
                        close(B,B.T,"every independent skew derivative with the status fixed")
                else:
                    matrix=product(old,U[1::4,1::4])
                    close(matrix,matrix.T,"all skew equations on the two failure outputs")
                def first(s):
                    A,M,_,P,P0=occupied_checked_geometry(s,relative)
                    B=align(M,target)
                    V=product(B,old,polar,B.T,(P0 if keep else P).T)
                    if not (keep or relative):
                        V=product(M.T,B,sign,B.T)
                    T=A.copy()
                    for z in [1,2]:
                        T[z::4]=product(V,A[z::4])
                    return np.trace(T)
                eps=1.e-18
                deriv=np.array([first(q+1j*eps*x).imag/eps for x in np.eye(2)])
                y=-8*p**2*gamma*(4+p**(2 if keep else 3)*(8*mode)/tau)
                if not relative:
                    S0,S1=(4*mode,4*mode) if mode else (-4,4)
                    y=-32*gamma*(p*p+p**4)
                    if keep:
                        y-=8*p**3*gamma*(p*S0-p*p*S1)/tau
                close(deriv,y,"differentiating the actual paid comparison on a rotating plane",3.e-9)
            allowed=4+p**(2 if keep else 3)*np.arange(-8,9,2)/tau
            need(np.min(abs(allowed))>(.4 if keep else 1.),
                 "no cancellation of the leading common gain for any inertia")
            if not relative:
                allowed=4*(p**2+p**4)+np.array([
                    p**3*(p*I-p*p*J)/tau if keep else 0.
                    for I in range(-4,5,2) for J in range(-4,5,2)])
                need(np.min(abs(allowed))>.13,"the two signed orientations cannot cancel at the old status")
            print("Comparison polar gap",relative,keep,tau,"min",np.min(abs(allowed)),flush=True)



def occupied_alarm_work(d,side,relative=True):
    """Work transformation driven by the ACTUAL disagreement.
    The status and both reports are untouched, on all inputs."""
    r=np.eye(d)
    g=np.array([[a,-p],[p,a]])
    move=np.linalg.matrix_power(g,(16 if relative else 32)*(2*side-1))
    for i in range(d//8):
        ix=np.array([1,3])*(d//8)+side*(d//2)+i
        r[np.ix_(ix,ix)]=move
    return r


def occupied_alarm_field(q,side,n=1,extra=0,relative=True):
    N=short_record(*q,extra=extra,detail=True)[0]
    d=len(N)//2
    W=occupied_checked_matrix(N,False,relative=relative)
    guard=np.diag([1.,float(relative)])
    T=np.eye(2*d)+np.kron(guard,occupied_alarm_work(d,side,relative)-np.eye(d))
    for i in [1,2]:
        W[i::4]=product(T,W[i::4])
    rest=4**(n-1)
    W=np.kron(W,np.eye(rest)).reshape(2*d,4,rest,-1).transpose(0,2,1,3).reshape(8*d*rest,-1)
    gamma,M,*_=occupied_contact_formula(q,(0,0))
    C=math.cos(16*ALPHA)-1
    grad=-32*gamma+(1-2*side)*16*p**5*C*np.array([1.,p])
    tr=2*np.trace(N)+2*p*C*(d/2-2*M[side])
    if not relative:
        C=math.cos(32*ALPHA)-1
        grad=-32*gamma*(p**2+p**4)+(1-2*side)*16*p**7*C*np.array([1.,p])
        tr=2*np.trace(N[:d,:d])+2*p**3*np.trace(N[d:,d:])+2*p*C*(d/4-2*p**2*M[side])
    close(np.trace(W),tr,"physical alarm and every reserve column")
    return W,grad


def occupied_alarm_controls(side,relative):
    """Small legal switch on the physical flag z while it is still present."""
    b,z,t,l,e=16,8,4,2,1
    size=8 if relative else 16
    def cx(k):
        return k,l
    gate=(z,l if side else t)
    word=[gate]
    for i in range(size):
        h=i^(i>>1)
        j=(i+1)%size
        c=(h^j^(j>>1)).bit_length()-1
        inv=bin(h).count("1")%2==0
        if inv:
            word.append((0,l))
        word.extend([(-1,l),(-1,l)])
        if inv:
            word.append((0,l))
        word.append(cx((e,t,z,b)[c]))
    word.append(gate)
    need(len(word)==4*size+2,"two physical toggles and the full parity sum")
    U=np.eye(2*size)
    ids=np.arange(2*size)
    samples=[]
    for c,r in word:
        if c==-1:
            U=a*U+p*np.where(ids&r,1.,-1.)[:,None]*U[ids^r]
        else:
            U=U[ids^(np.where(ids&c,r,0) if c else r)]
        samples.append(U[:,(ids&z)==0])
    offset=2*size-8
    close(U[:offset,:offset],np.eye(offset),"no intervention on the agreement code")
    close(U[offset:,offset:],occupied_alarm_work(8,side,relative),"the flag drives only the declared old register")
    return np.array(samples)


def occupied_late_test():
    G=np.array([[a,-p],[p,a]])
    B=np.kron(G.T,G.T)
    S=np.eye(4)[[0,2,1,3]]
    C=np.eye(4)
    C[np.ix_([1,3],[1,3])]=product(G,G)
    F=np.eye(4)[::-1]
    for i,V in enumerate((B,product(S,B),product(C,B),product(S,C,S,B))):
        w=V[:,0]*V[:,3]
        first=np.array([w[0]+w[1],w[0]+w[2]])
        det=np.linalg.det(V[:,0].reshape(2,2))
        if i<2:
            close([*first,det],[0.,0.,0.],"either reader is still entitled to check")
            close(p*np.trace(V)+p**2*np.trace(product(F,V)),[4*p*p,2*(p**4+p**2)][i],
                  "a verified old pair leaves two absolute gains")
        else:
            close(det,-2*p**3,"the two rotated ordinary laws do not retain one old local bit")
            need(np.max(abs(first))>.4,"one of the two late checks fails")
    V=np.eye(4)
    V[np.ix_([1,3],[1,3])]=np.linalg.matrix_power(G,16)
    V=product(V,B)
    w=V[:,0]*V[:,3]
    close(w[0]+w[2],0.,"old bit is recoverable when s reports first")
    need(abs(w[0]+w[1])>.01,"reading r first can lose the old bit")
    # The pre-existing work label is not available as a second copy.
    for n in (1,2):
        _,_,N,_,_,_,_,_,_=paper_record(0.,0.,n,True,True)
        d=len(N)//2
        U=occupied_contact_matrix(N,(16,0),n)
        size=4**n
        i=3
        j=d*size if n==1 else 0
        if n==2: i=3*4
        overlap=[]
        for k in (0,1):
            mask=np.arange(len(U))
            mask=(mask//(d*size)==k)&(mask%4==3*(1-k))
            overlap.append(U[mask,i]@U[mask,j])
        if n==2:
            close(sum(overlap),p**3,"first reused cell, all current work still available")
        else:
            close(overlap,2*a*p**7*(1-p**12)*np.array([-1.,1.]),
                  "both confirmations on the same retained verdict")
    print("Two delayed readers, two actual orders and the loss after joint confirmation pass",flush=True)


def occupied_checked_both(relative):
    occupied_checked_test(relative)
    occupied_checked_polar_test(relative)
    for n in (1,2,3,4):
        for corrupt in [False,True]:
            occupied_checked_coverage(n,corrupt,relative)
    close(occupied_alarm_controls(0,relative),occupied_alarm_controls(1,relative),"identical prefixes with a clear alarm")
    q=np.zeros(2)
    U,N,proj,_,_=occupied_checked_geometry(q,relative)
    for side in (0,1):
        for n,extra in ((1,0),(1,2),(2,0)):
            W,g=occupied_alarm_field(q,side,n,extra,relative)
            dx=np.array([np.trace(occupied_alarm_field(q+1j*1.e-18*x,side,n,extra,relative)[0]).imag/1.e-18
                         for x in np.eye(2)])
            close(dx,g,"the alarm is on the same clock as the two field probes")
            if n==1 and extra==0:
                # Joint sharp observations of status and both issued results.
                shape=(2,len(N)//2,4,-1)
                X,Y=W.reshape(shape),U.reshape(shape)
                close(np.einsum("jari,jark->jrik",X,X),np.einsum("jari,jark->jrik",Y,Y),
                      "every sharp status and ordered receipt effect, for arbitrary occupied inputs")
                d=len(N)//2
                plane=proj[:d,:d]
                leak=product(np.eye(d)-plane,occupied_alarm_work(d,side,relative),plane)
                need(np.linalg.norm(leak)>.1,"the old active plane can be lost despite a fully honest current status")
                need((g.prod()<0)==(side==0),"a signed change even with an independent status readout")
                print("Actual alarm",relative,side,"trace",np.trace(W),"raw/K",g.tolist(),
                      "relative",(g/g.mean()).tolist(),"residual",8*(g[0]/g.mean()-1)/25,flush=True)
    for W in [U,occupied_checked_matrix(N,True,relative=relative),occupied_alarm_field(q,0,relative=relative)[0],
              occupied_alarm_field(q,1,relative=relative)[0]]:
        X=W[1::4,1::4]
        need(np.max(abs(X-X.T))>.02,"stationarity does not follow from honest comparison")

def occupied_checked_all():
    occupied_checked_truth()
    occupied_late_test()
    for relative in [False,True]:
        occupied_checked_both(relative)

def occupied_checked_slopes(q,relative):
    cases=[(occupied_checked_field,False),(occupied_checked_field,True),
           (occupied_alarm_field,0),(occupied_alarm_field,1)]
    system=[]
    for calc,choice in cases:
        raw=np.array([np.trace(calc(q+1j*1.e-18*x,choice,relative=relative)[0]).imag/1.e-18
                      for x in np.eye(2)])
        close(raw,calc(q,choice,relative=relative)[1],"field derivatives on this very occupied comparison")
        need(min(abs(raw))>1.e-4 and abs(raw.mean())>.05,"absolute first gains before normalization")
        system.append(raw/raw.mean())
    close(system[0],np.ones(2),"reference case with a common physical unit")
    return np.array(system)


def occupied_tower_alarm(n,soft,side,number=1):
    """Index bits at entry j,t,l,e,r,s and the n-1 archive cells.
    The exponent tracks G^k X^b on l exactly. It is not a floating angle.
    No named archive rows are prepared by the experiment."""
    need(n>soft,"a second slot is needed for the relaxed orientation check")
    z,t,l,e,r,s=32,16,8,4,2,1
    ids=np.arange(64*4**(n-1),dtype=np.int64)
    image=ids.copy()
    angle=np.zeros_like(ids)
    def bit(a,u):
        return ((a&u)!=0).astype(np.int64)
    def cx(c,v):
        on=bit(image,c) if c else 1
        image[:]^=v*on
        if v==l:
            angle[:]*=1-2*on
    archive=[]
    controls=[e,t,z,r]
    for i in range(n-1):
        y=64*4**i
        x=2*y
        if soft and i==0:
            archive.append((x,y))
            controls.append(y)
        else:
            archive.extend([(s,x),(s,y),(0,y)])
            controls.extend([x,y])
    links=[(int((z,e,r,s)[a]),int((z,e,r,s)[b]))
           for a,b in occupied_checked_links(False)]
    for c,v in links[:8]:
        cx(c,v)
    for c,v in archive:
        cx(c,v)
    outer=(z,l if side else t)
    cx(*outer)
    size=2**len(controls)
    count=2*len(archive)+2
    for i in range(size):
        gray=i^(i>>1)
        nxt=(i+1)%size
        k=(gray^nxt^(nxt>>1)).bit_length()-1
        reverse=bin(gray).count('1')%2==0
        if reverse:cx(0,l)
        angle+=2*number
        if reverse:cx(0,l)
        cx(controls[k],l)
        count+=2*number+1+2*reverse
    cx(*outer)
    for c,v in archive[::-1]:
        cx(c,v)
    for c,v in links[8:]:
        cx(c,v)
    j=bit(ids,z)
    h0=bit(ids,s)^j
    h1=bit(ids,r)^j
    eligible=(h0!=h1)
    for i in range(n-1):
        y=64*4**i
        u,w=bit(ids,2*y),bit(ids,y)
        eligible&=(u!=w) if soft and i==0 else ((u==h0)&(w==h1))
    eligible&=(j==0)&(bit(ids,e)==1)&(bit(ids,t)==side)
    power=2**(2*n+3-soft)
    close(angle,(2*side-1)*power*number*eligible,"all and only the actual matching histories")
    close(image,ids^((j^bit(ids,r)^bit(ids,s))*3),"both occupied words and the full old address")
    need(int(eligible.sum())==2**(2+soft),"the two orientations include one optional order")
    ticks=16+12*(n-1)-4*soft+(1+number)*power
    need(count+14+6*(n-1)==ticks,"all restore and shift operations")
    return number*power,ticks


def occupied_tower_matrix(q,n,soft,side):
    """Before closing the cycle the archive is never silently dropped."""
    from scipy.linalg import block_diag
    N=short_record(*q,detail=True)[0]
    U=occupied_checked_matrix(N,False,relative=False)
    d=len(N)//2
    power=2**(2*n+3-soft)
    turn=occupied_alarm_work(d,side,False)
    for _ in range(2*n-2-soft):turn=product(turn,turn)
    A=U.copy()
    gate=block_diag(turn,np.eye(d))
    for column in (1,2):
        A[column::4]=product(gate,U[column::4])
    slots=4**(n-1)
    W=np.kron(U,np.eye(slots))
    for slot in range(slots):
        digits=[(slot//(4**i))%4 for i in range(n-1)]
        for h in (1,2):
            if all((u in (1,2) if soft and k==0 else u==h) for k,u in enumerate(digits)):
                W[h*slots+slot::4*slots,slot::slots]=A[h::4]
    W=W.reshape(2*d,4,slots,-1).transpose(0,2,1,3).reshape(8*d*slots,-1)
    gamma,M,*_=occupied_contact_formula(q,(0,0))
    co=math.cos(power*ALPHA)-1
    grad=-32*gamma*(p**2+p**4)+(1-2*side)*16*p**7*co*np.array([1.,p])
    target=2*np.trace(N[:d,:d])+2*p**3*np.trace(N[d:,d:])+2*p*co*(d/4-2*p**2*M[side])
    close(np.trace(W),target,"first trace selects both constant tapes only",1.e-9)
    return W,grad


def occupied_tower_statistics(n,soft,side):
    """Sum the records from one true preparation. The second passage
    over the original names is conditioned on neither status nor work."""
    gamma=-p**6
    eta=4*p**3*(1-gamma**2)
    N=short_record(0.,0.,detail=True)[0]
    d=len(N)//2
    w=N[d:,0].copy()
    w[0]=0.
    w/=np.linalg.norm(w)
    o=np.eye(d)[0]
    Pi=np.outer(o,o)+np.outer(w,w)
    power=2**(2*n+3-soft)
    R=occupied_alarm_work(d,side,False)
    for _ in range(2*n-2-soft):R=product(R,R)
    data={(0,(-1,)*n):np.outer(o,o)}
    aggregate=[np.outer(o,o),np.zeros((d,d))]
    gaps=[]
    for step in range(1,2*n+2):
        nxt={}
        average=[np.zeros((d,d)) for _ in range(2)]
        for i in [0,1]:
            for j in [0,1]:
                C=N[d*j:d*(j+1),d*i:d*(i+1)]
                average[j]+=product(C,aggregate[i],C.T)
        aggregate=average
        change=0.
        for (i,tape),rho in data.items():
            letter,rest=tape[0],tape[1:]
            for j in [0,1]:
                C=N[d*j:d*(j+1),d*i:d*(i+1)]
                post=product(C,rho,C.T)
                if j!=i:
                    change+=float(np.trace(post))
                if step==2*n+1:continue
                options=[(3*(1-j),1.)] if letter<0 else [
                    (h,p**(2+bin((3*j)^letter^((h%2)*2+h//2)).count("1"))) for h in range(4)]
                for h,weight in options:
                    rotate=(j==0 and h in [1,2] and all(
                        (v in [1,2] if soft and k==0 else v==h) for k,v in enumerate(rest)))
                    block=product(R,post,R.T) if rotate else post
                    label=(j,rest+(h,))
                    nxt[label]=nxt.get(label,0.)+weight*block
        gaps.append(eta-change)
        data=nxt
        if step==2*n:
            factor=np.einsum("i,ij,j",w,aggregate[0],w)
    close(gaps[:-1],0.,"the whole first possible loss occurs just before the final probe",1.e-10)
    D=1-math.cos(power*ALPHA)
    frac=occupied_contact_formula(np.zeros(2),(0,0))[1][side]/(1-gamma**2)
    leak=2*D*frac-(D*frac)**2
    close(np.linalg.norm(product(np.eye(d)-Pi,R,Pi))**2,leak,"active mismatch loss",1.e-10)
    scale=eta*p**(3*n)
    close(gaps[-1]/scale,(2**(1+soft))*factor*leak,"scale forced by the paid trace addresses",3.e-9)
    need(gaps[-1]>0.,"a nonzero late test survives despite equality at every earlier time")
    return gaps[-1],gaps[-1]/scale


def occupied_tower_uniform(n):
    """The normalized last deficit controls the four trace blocks.
    Test coherent deviations which may rotate the plane back later."""
    gamma=-p**6
    eta=4*p**3*(1-gamma**2)
    C=2*gamma**2-1
    S=-2*gamma*math.sqrt(1-gamma**2)
    D=np.array([[C,-S,0],[S,C,0],[0,0,1.]])
    e=(p,a)
    eye=np.eye(3)
    N=np.array([[(i==j)*eye+e[i]*e[j]*(D-eye) for i in [0,1]] for j in [0,1]])
    P=np.outer(eye[0],eye[0])
    block=[sum(product(N[j,i],N[i,0],P,N[i,0].T,N[j,i].T) for i in [0,1]) for j in [0,1]]
    alpha=min(np.linalg.eigvalsh(x[:2,:2])[0] for x in block)
    need(alpha>1.e-5,"uniform two-history lower bound at the centre")
    data={(0,(-1,)*n):P}
    cond={h:[] for h in [1,2]}
    scale=2.e-4
    pure={}
    rng=np.random.default_rng(38156+n)
    def action(j,rest,h):
        key=(j,rest,h)
        if key not in pure:
            phi,u=rng.random(2)*2*np.pi
            v=rng.normal()*scale
            c,s=np.cos(phi),np.sin(phi)
            x=np.array([np.cos(u),np.sin(u),0.])
            A=np.outer(x,eye[2])-np.outer(eye[2],x)
            pure[key]=product(eye+np.sin(v)*A+(1-np.cos(v))*product(A,A),
                              np.array([[c,s,0.],[-s,c,0.],[0.,0.,1.]])) if h in (1,2) else eye
        return pure[key]
    gaps=[0.]
    for step in range(1,2*n+1):
        nxt={}
        for (i,tape),rho in data.items():
            b,rest=tape[0],tape[1:]
            for j in [0,1]:
                work=product(N[j,i],rho,N[j,i].T)
                options=[(3*(1-j),1.)] if b<0 else [
                    (h,p**(2+bin((3*j)^b^((h%2)*2+h//2)).count("1"))) for h in range(4)]
                for h,weight in options:
                    V=action(j,rest,h)
                    key=(j,rest+(h,))
                    nxt[key]=nxt.get(key,0.)+weight*product(V,work,V.T)
        data=nxt
        gap=sum(Y[2,2] for Y in data.values())
        need(gap>=2*p**3*gaps[-1]-1.e-15,"agreement paths carry every earlier loss")
        gaps.append(gap)
        if step>n:
            k=step-n
            for h in [1,2]:
                states=[Y for (_,tape),Y in data.items() if tape[-k:]==(h,)*k]
                close(sum(map(np.trace,states)),p**(3*k),"mass of the forced first-trace history")
                cond[h].append(sum(Y[2,2] for Y in states)/p**(3*k))
    scaled=gaps[-1]/p**(3*n)
    need(0.<scaled<alpha/2,"small last loss in units of an actual matching word")
    lower=alpha-scaled
    blocks=[]
    for h in [1,2]:
        need(sum(cond[h])<=2*scaled,"no hidden dependence on the number of archived pairs")
        for j in [0,1]:
            Y=data[j,(h,)*n]/p**(3*n)
            V=action(j,(h,)*(n-1),h)
            X=product(V.T,Y,V)
            need(np.linalg.eigvalsh(X[:2,:2])[0]>=lower-1.e-14,"coverage survives imperfect transfers")
            blocks.append(np.linalg.norm(V[2,:2])**2)
    need(max(blocks)*lower<3*scaled,"loss bound controls all four charged blocks")
    print("Paid repeat bound",n,"two-step minimum",alpha,"last/word",scaled,
          "largest squared loss",max(blocks),flush=True)


def occupied_tower_test():
    from fractions import Fraction as F
    lo=F("0.61803398")
    hi=F("0.618034")
    need(lo**2+lo<1<hi**2+hi,"golden interval")
    need(2*(hi+hi**3)<1+(1+lo)/2 and 2*lo**2+2*lo**4>1,
         "strictly opposite determinants for the two orientations of the same comparison")
    found=[]
    for n in range(1,5):
        occupied_tower_uniform(n)
        for soft in range(min(n,2)):
            for side in (0,1):
                power,ticks=occupied_tower_alarm(n,soft,side)
                if n<=3:
                    loss,ratio=occupied_tower_statistics(n,soft,side)
                    print("Full-rate witness",n,soft,side,"extra ticks",ticks,
                          "loss",loss,"loss / (eta p^(3n))",ratio,flush=True)
                if n<=2:
                    q=np.zeros(2)
                    A,g=occupied_tower_matrix(q,n,soft,side)
                    dx=np.array([np.trace(occupied_tower_matrix(q+1j*1.e-18*x,n,soft,side)[0]).imag/
                                  1.e-18 for x in np.eye(2)])
                    close(dx,g,"the conditional experiment controls the full trace on the occupied clock")
                    if 1-math.cos(power*ALPHA)>1+(1+p)/2 and n>=2:
                        need((g[0]<0)==(side==0) and g[1]>0 and g.mean()>.04,
                             "different signatures at this very size")
                        found.append((n,soft,side))
    need(len(found)>=2,"nonvacuous sign check on a genuinely occupied archive")


def occupied_sector_matrices(q,side,n=1,extra=0,number=None,guard=True):
    """Sectors of the actual paid work after the calculation.
    number=None is the exact orthogonal stationary point, not a literal word.
    number=r uses 2*r golden rotations at every parity in the literal schedule.
    """
    N=short_record(*q,extra=extra,detail=True)[0]
    U=occupied_checked_matrix(N,False,n,relative=False)
    d=len(N)//2
    names=4**n
    idx=np.arange(len(U))
    j,work,tape=idx//(d*names),(idx//names)%d,idx%names
    head=(work//(d//2))%2
    e=(work//(d//8))%2
    sector=np.where(e,head,np.where(work==0,2,3))
    used=np.isin(tape%4,[1,2])
    if guard:
        used&=(tape==((tape%4)*((names-1)//3)))
    touched=used&(j==0)&(sector==side)
    W=U.copy()
    gamma,mass,*_=occupied_contact_formula(q,(0,0))
    base=np.repeat(-32*gamma*(p**2+p**4),2)
    trace=2*np.trace(N[:d,:d])+2*p**3*np.trace(N[d:,d:])
    if side is not None:
        need(int(touched.sum())==d//4*(2 if guard else names//2),"two orientations on the retained reserve")
        if number is None:
            W[touched]*=-1.
            co=-1.
        else:
            l=(work//(d//4))%2
            lo,hi=[np.nonzero(touched&(l==k))[0] for k in (0,1)]
            angle=(2*side-1)*(2**(2*(n if guard else 1)+3))*number*ALPHA
            co=math.cos(angle)
            sn=math.sin(angle)
            W[lo]=co*U[lo]-sn*U[hi]
            W[hi]=co*U[hi]+sn*U[lo]
        base=base+(1-2*side)*16*p**7*(co-1)*np.array([1.,p])
        trace=trace+2*p*(co-1)*(d/4-2*p**2*mass[side])
    close(np.trace(W),trace,"entire work and the two constant tapes at the stationary comparison")
    return W,base,sector,tape,j


def occupied_sector_slopes(q):
    system=[]
    for side in (None,0,1):
        raw=np.array([np.trace(occupied_sector_matrices(q+1j*1.e-18*x,side)[0]).imag/1.e-18
                      for x in np.eye(2)])
        close(raw,occupied_sector_matrices(q,side)[1],"both field derivatives at a full internal critical point")
        need(min(abs(raw))>.08 and abs(raw.mean())>.04,"gains before division at critical points")
        system.append(raw/raw.mean())
    return np.asarray(system)


def occupied_sector_critical(q,side,n=1,extra=0,number=None,guard=True,orders=6):
    W,g,s,b,j=occupied_sector_matrices(q,side,n,extra,number,guard)
    U=occupied_checked_matrix(short_record(*q,extra=extra,detail=True)[0],False,n,relative=False)
    # Every sharp flag effect as an operator, including entangled inputs.
    # Summing the following checks one effect at a time would be expensive.
    # Check a single separating observable with simple spectrum of labels.
    tag=4*(4**n*j+b)+s
    Z=product(W,U.T)
    close(product(Z,Z.T),np.eye(len(Z)),"full orthogonal continuation")
    close(Z*(tag[None,:]-tag[:,None]),0.,"all retained observable projectors on every work input")
    if number is None:
        close(abs(Z),np.eye(len(Z)),"every individual ordinary label has the same effect")
    out=np.isin(b%4,[1,2])
    same=(tag[:,None]==tag[None,:])&out[:,None]
    joint=(s<=1)&out
    old=4**n*j+b
    # If one stops keeping the old head t on e=1, these infinitesimal
    # rotations are precisely the newly released cross terms.
    lost=joint[:,None]&joint[None,:]&(old[:,None]==old[None,:])&(~same)
    T=W
    first=[]
    more=[]
    for k in range(1,orders+1):
        grad=k*(T-T.T)
        first.append(float(np.max(abs(grad[same]))))
        more.append(float(np.max(abs(grad[lost]))))
        if k<orders:
            T=product(T,W)
    if number is None:
        close(first,0.,"all skew directions, including those invisible to the first trace")
        if side is not None:
            need(more[0]>1.e-4,"one released work equation really separates the actions")
    return np.asarray(first),np.asarray(more),g


def occupied_sector_test():
    gamma=-p**6
    bb=32*p**6
    q=np.zeros(2)
    system=occupied_sector_slopes(q)
    close(system[1],[-2/p,2/p**2],"unequal signs after common normalization")
    need(np.all(system[2]>0.),"the second reading has two positive signs")
    g0=occupied_sector_matrices(q,0)[1]
    g1=occupied_sector_matrices(q,1)[1]
    close(g0,bb*np.array([-p**5,p**4]),"exact negative and positive components")
    close(g1,bb*(p**2+p**4+np.array([p,p**2])),"second comparison with positive determinant")
    close(g0.mean(),16*p**12,"nonvanishing common scale of the reversed sector")
    for n,extra,guard in [(1,0,True),(1,2,False),(2,0,True),(2,0,False)]:
        for side in (0,1):
            point=q if n==1 and not extra else np.array([.00017,-.00021])
            exact,new,grad=occupied_sector_critical(point,side,n,extra,guard=guard)
            print("Occupied critical comparison",n,extra,guard,side,
                  "within",max(exact),"release",new[0],"raw",grad.tolist(),flush=True)
    # Successively tighter literal approximations. No tangent is used
    # in compiling the comparison and all original flag readings are exact.
    for n in (1,2):
        power=2**(2*n+3)
        r=np.arange(1,50001)
        dist=2*abs(np.cos(power*r*ALPHA/2))
        for tol in (.03,.001):
            valid=np.flatnonzero(dist<tol)
            need(len(valid)>0,"nonempty finite literal approximation")
            number=int(r[valid[0]])
            err=float(dist[number-1])
            for side in (0,1):
                angle_units,ticks=occupied_tower_alarm(n,0,side,number)
                need(angle_units==number*power and ticks==16+12*(n-1)+power*(number+1),
                     "all controls including occupied history, signs and duration")
                order=np.arange(1,4)
                first,more,grad=occupied_sector_critical(q,side,n,number=number,orders=len(order))
                need(np.all(first<=2*order**2*err+2.e-9),"operator-norm continuity of every checked skew derivative")
                need(first[0]>.05*err and more[0]>.001,"approximate internal critical point is not exact")
                close(grad,(g0,g1)[side],"second order change of field coefficients",err**2+1.e-10)
            print("Occupied literal residual",n,number,"error",err,"first skew",first[0],
                  "additional stages",16+12*(n-1)+power*(number+1),flush=True)
    # A class-wide control independent of the number of flags.  In a
    # retained sector the symmetric compression has one unequal eigenvalue t.
    rng=np.random.default_rng(713)
    for d in (2,5,27):
        for t in (-p**3,0.,.38,.99999999,1.):
            R=np.linalg.qr(rng.normal(size=(d,d)))[0]
            J=np.ones(d)
            J[0]=t
            Y=R*J[None,:]
            need(np.linalg.norm(R-R.T,2)<=(1+1/p)*np.linalg.norm(Y-Y.T,2)+1.e-12,
                 "uniform control of skew R, even at a singular compression")
    close(-8*gamma*(4*(p**2+p**4)-8*p**3),32*p**12,"lower gain when the reserve does not resolve its head")


def occupied_role_program(late,bit,compact):
    """On (z,t,Omega8) itself. First letter is the target of a
    controlled binary addition. I is controlled left multiplication
    by B on the old role. No orientation bit outside Omega8.
    """
    if compact:
        middle={(False,0):"rz Iz rt",(False,1):"Iz rz rt",
                (True,0):"rt rz Iz",(True,1):"rt Iz rz"}
        return ("ts zt rz ts zs zr "+middle[late,bit]+" zr rs sz").split()
    a0,b0=late^bit,late
    a,b=("rs"[int(v)] for v in (a0,b0))
    c,d=("sr"[int(v)] for v in (a0,b0))
    return ("tz z"+a+" tr zt Iz Iz z"+c+" Iz ts z"+b+" It Iz ts It tz z"+d).split()


def occupied_role_letter(gate):
    """Sixteen binary names in each of the two orientations.
    Use Q8.mul 2 from D0.Claims.Q8DedekindMinimality directly,
    in the order +1,-1,+i,-i,+j,-j,+k,-k. Tested again in Lean.
    """
    x=np.arange(32,dtype=np.uint8)
    mask={"z":8,"t":4,"r":2,"s":1}
    if gate=="Xz":
        return x^8
    t,c=gate
    active=(x&mask[c])!=0
    if t!="I":
        return np.where(active,x^mask[t],x).astype(np.uint8)
    role=np.array([0,4,6,2],dtype=np.uint8)[x&3]+(x>>4)
    left=np.array([2,3,1,0,6,7,5,4],dtype=np.uint8)[role]
    out=(x&12)|((left&1)<<4)|np.array([0,3,1,2],dtype=np.uint8)[left>>1]
    close(out,(x^3)^(16*((x>>1)&1)),"source B toggles the actual role and its orientation")
    return np.where(active,out,x).astype(np.uint8)


def occupied_role_all():
    from collections import Counter
    import itertools
    old=np.arange(32,dtype=np.uint8)
    j,t,r,s=[((old//i)&1) for i in (8,4,2,1)]
    split=r^s
    target=8*j+4*t+2*(s^j)+(r^j)
    for compact in (True,False):
        before={}
        bill=None
        sequences=[]
        if compact:
            for middle in itertools.permutations(("rt","rz","Iz")):
                late=middle.index("rt")<middle.index("Iz")
                bit=middle.index("rz")>middle.index("Iz")
                sequences.append((late,bit,["ts","zt","rz","ts","zs","zr",*middle,"zr","rs","sz"]))
        else:
            sequences=[(l,b,occupied_role_program(l,b,False)) for l,b in itertools.product((False,True),repeat=2)]
        for late,bit,word in sequences:
            x=old
            history=[]
            subs=old[:16][None,:]
            for k,g in enumerate(word,1):
                perm=occupied_role_letter(g)
                x=perm[x]
                history.append(x[split==0])
                subs=np.concatenate((subs,perm[subs]),axis=0)
                if (compact and k==6) or (not compact and k in (13,14,15)):
                    close(x&12,x[old^8]&12,"no current status outside the ordered role")
                    need(np.all((x&19)!=(x[old^8]&19)),"the mark itself carries the old distinction")
                if compact and k==6:
                    close((x^x[old^8]),2,"one physical wire carries the entire status change")
                    close((x>>3)&1,split,"the discrepancy controls the genuine B turn")
            out=(target+(old&16))^(16*(split&(j^bit^(0*t if late else t))))
            close(x,out,"all 32 inputs of the two wires and the minimal eight roles")
            need(len(set(map(int,x)))==32,"cycle on the entire occupied support")
            if bill is None:
                bill=Counter(word)
            key=word.index("rt") if compact else 0
            before.setdefault(key,np.array(history))
            need(bill==Counter(word),"the same paid instructions, with their true control addresses")
            close(np.array(history),before[key],"each prefix on the whole agreement space")
            raw=np.all((subs&15)==target[:16],axis=1)
            hits=np.where(raw)[0]
            if compact:
                need(hits.tolist()==[4095],"the unsigned answer alone already needs every stage")
            else:
                # Require a status decoder of (old t, relative orientation)
                # at a split, without access to which of r,s appeared.
                # Its convention for t=0 and t=1 is unrestricted.
                good=set()
                for i,b in itertools.product((0,1),repeat=2):
                    orient=16*(split&(j^b^(i*t)))
                    good.update(map(int,hits[np.all((subs[hits]&16)==orient[:16],axis=1)]))
                need(good=={65535},"joint verification needs every stage of the B-only realization")
        print("Same Omega8 comparison",len(word),"commands and all deletions on 32 names",
              sorted(bill.items()),flush=True)


def occupied_role_literal(main_word,sign,command,seed,identity):
    """A full arrow check for the original literal D7 word, including
    every unobserved entry of the eight-state role. No copied spin.
    """
    ids=np.arange(64)
    pack=((ids>>1)&28)|(ids&3)
    def unpacked(x):
        return ((x&28)<<1)|(ids&4)|(x&3)
    def value(x):
        return np.einsum("...i,i->...",np.asarray(x,dtype=float),a**np.arange(4))
    previous=np.concatenate((identity,seed),axis=1)
    stages=[]
    for op in [("X",2,0),("G",2,0),("X",1,0),("G",1,0)]+main_word:
        previous=command(previous,op)
        stages.append(np.kron(np.eye(2),value(command(identity,op))))
    idx=np.arange(32)
    start=np.zeros((64,80,4),dtype=object)
    for i in (0,1):
        start[32*i+idx,32*i:32*i+32]=previous[:,:32]
        start[32*i+idx,64+8*i:72+8*i]=previous[:,32:]
    for compact in (True,False):
        before={}
        for late in (False,True):
            for bit in (0,1):
                U=start
                ops=stages.copy()
                records=[]
                for gate in occupied_role_program(late,bit,compact):
                    targets=unpacked(occupied_role_letter(gate)[pack].astype(int))
                    src=np.argsort(targets)
                    U=U[src]
                    ops.append(np.eye(64)[src])
                    records.append(U[:,64:])
                key=late if compact else 0
                before.setdefault(key,np.array(records))
                need(np.array_equal(before[key],np.array(records)),"all prepared columns, every prefix and both orientations")
                paid=occupied_count(ops,order_mask=32)
                expected=(56,18432,66048,75264,2048) if compact else (60,19456,69376,79104,2048)
                need(paid==expected,"all occupied arrows and the same two cost conventions")
                first=U[ids,ids].sum(axis=0)
                goal=([1024,0,-1648,0] if bit else [400,0,-624,0]) if late else [712,0,-1136,0]
                need(np.array_equal(first,goal),"absolute first trace with no supplementary group register")
                print("Actual Omega8",sign,late,bit,paid,"t1",first.tolist(),value(first),flush=True)


def occupied_record_word(flip,bit):
    """In this word t is the existing reserve e in D8, u is the
    existing head t in I2. No new work bit. u and t move together.
    """
    sel="sr"[int(flip)^int(bit)]
    b="rs"[int(bit)]
    c="sr"[int(bit)]
    return ("zt tz uz zu ut zu Xz z"+sel+" Iz zs Iz z"+b+" Iz t"+c+
            " zr It Xz Iz ts z"+c+" It ut").split()


def occupied_record_letter(gate):
    x=np.arange(64,dtype=np.uint8)
    if 'u' not in gate:
        name=occupied_role_letter(gate)[(x&15)|((x&32)>>1)]
        return (name&15)|((name&16)<<1)|(x&16)
    a0,b0=[16>>"uztrs".index(char) for char in gate]
    return np.where(x&b0,x^a0,x).astype(np.uint8)


def occupied_record_subwords(word):
    """Compare all deletions by composing the first half forward
    with the last half backward. Even shifts fixing a fresh pair may
    be independent on the two wires. Keep track of the older 00 too.
    """
    import itertools
    y=np.arange(32,dtype=np.uint8)
    j,e,u,r,s=[(y//k)%2 for k in (8,4,16,2,1)]
    h=2*(s^j)+(r^j)
    goals=[]
    tags=[]
    for i,l,aa,bb in itertools.product((0,1),(0,1),(0,20),(0,20)):
        flags=(u*16+e*4)^((1-r)*aa)^((1-s)*bb)
        goals.append(8*j+h+flags+32*(j^np.array([1,i,l,0],dtype=np.uint8)[h]))
        tags.append((i,l,aa,bb))
    def part(word,value,reverse=False):
        for g in (word[::-1] if reverse else word):
            perm=occupied_record_letter(g)
            if reverse:
                perm=np.argsort(perm).astype(np.uint8)
            value=np.concatenate((value,perm[value]))
        return value
    k=len(word)//2
    A=part(word[:k],y[None,:])
    B=part(word[k:],np.array(goals,dtype=np.uint8),True).reshape((-1,len(goals),32))
    key=np.dtype("V32")
    left=A.view(key).reshape(-1)
    order=np.argsort(left)
    data=left[order]
    right=B.view(key)[:,:,0]
    lo=np.searchsorted(data,right)
    hi=np.searchsorted(data,right,"right")
    hits=[]
    for r,u in zip(*np.where(lo!=hi)):
        for idx in range(lo[r,u],hi[r,u]):
            deleted=[i+1 for i in range(k) if not order[idx]>>i&1]
            deleted.extend(i+1 for i in range(k,len(word)) if not r>>(len(word)-1-i)&1)
            hits.append((tags[u],deleted))
    return hits


def occupied_record_test():
    import itertools
    before=None
    past={}
    labels=np.arange(64,dtype=np.uint8)
    j,e,u,r,s=[(labels//k)&1 for k in (8,4,16,2,1)]
    delta=r^s
    answer=2*(s^j)+(r^j)
    for flip,bit in itertools.product((False,True),repeat=2):
        word=occupied_record_word(flip,bit)
        hist=[]
        x=labels
        for k,g in enumerate(word,1):
            x=occupied_record_letter(g)[x]
            hist.append(x[delta==0])
            if k==6:
                close(x&28,e*8+j*4+(u^e)*16,"the two old wires share the task")
            if k==19:
                close(x&28,((e^r^((flip^bit)*delta))*8+4*(e^(flip*delta))+16*(u^e)),
                      "old status cleared on all occupied wires")
                close(x&28,x[labels^8]&28,"nothing outside the one role")
                need(np.all((x&35)!=(x[labels^8]&35)),"the role itself has the distinction")
        target=np.array([1,bit,bit,0],dtype=np.uint8)[answer]^j
        need(np.array_equal(x,(labels&32)^(target*32+8*j+4*e+16*u+answer)^(20*flip*delta)),
             "actual output, both work flags and addressable eight-state label")
        close(((x>>5)^(labels>>5))^np.array([1,bit,bit,0],dtype=np.uint8)[x&3],j,
              "both yes and no responses with one previous orientation")
        need(set(map(int,(x[:32]&35)))=={0,1,2,3,32,33,34,35},
             "sharp answers exhaust the one signed role")
        close((x&20)^(20*flip*delta),4*e+16*u,"recoverability on every occupied input")
        if before is None:
            before=np.array(hist)
        need(np.array_equal(hist,before),"all histories coincide until a disagreement")
        if flip:
            old=past[bit]
            close(x^old[1],20*delta,"a paired change in the work return, none on the signed answer")
            need([k for k in range(22) if word[k]!=old[0][k]]==[7],"only command eight changed")
        else:
            past[bit]=word,x.copy()
        cases=occupied_record_subwords(word)
        need([(state,deleted) for state,deleted in cases if state[2]==state[3]]
             ==[((bit,bit,20*flip,20*flip),[])],"no deletions with work retained at both agreements")
        need(len(cases)==2 and any(pair[1]==[7,8] for pair in cases),"if only 11 is retained a shorter return exists")
        print("Occupied Omega8, 22 operations",flip,bit,"all legal subwords with only 11 fixed",cases,flush=True)


def occupied_record_literal(main_word,sign,command,seed,identity):
    """Full D7 cycle on the existing wires with their old coloring.
    The role contains the only orientation. Include all eight names.
    """
    ids=np.arange(64)
    def pack(x):
        return (x&39)|((x&16)>>1)|((x&8)<<1)
    base=np.concatenate((identity,seed),axis=1)
    steps=[]
    for op in [("X",2,0),("G",2,0),("X",1,0),("G",1,0)]+main_word:
        base=command(base,op)
        opmat=np.einsum("...i,i->...",np.asarray(command(identity,op),dtype=float),a**np.arange(4))
        steps.append(np.kron(np.eye(2),opmat))
    U0=np.zeros((64,80,4),dtype=object)
    for k in (0,1):
        U0[32*k:32*k+32,32*k:32*k+32]=base[:,:32]
        U0[32*k:32*k+32,64+8*k:72+8*k]=base[:,32:]
    records=None
    for flip in (False,True):
        for bit in (False,True):
            ops=steps.copy()
            W=U0
            actual=[]
            for gate in occupied_record_word(flip,bit):
                dest=pack(occupied_record_letter(gate)[pack(ids)].astype(int))
                src=np.argsort(dest)
                W=W[src]
                ops.append(np.eye(64)[src])
                actual.append(W[:,64:])
            if records is None:
                records=np.asarray(actual)
            need(np.array_equal(records,np.asarray(actual)),"identical prepared prefixes in the complete word")
            first=W[ids,ids].sum(axis=0)
            cost=occupied_count(ops,order_mask=32)
            expected=[360,0,-576,0] if flip else ([664,0,-1072,0] if bit else [40,0,-48,0])
            need(cost==(66,20992,74368,84864,2048),"both colors on the full D7 seam, no wire omitted")
            need(np.array_equal(first,expected),"full old comparison trace on both literal D7 inputs")
            print("Old role with full outcome",sign,flip,bit,"bill",cost,"moment",first.tolist(),flush=True)

def occupied_record_matrix(N,flip,bit,partial=None):
    """Apply V, including the same old rotated role before the issue."""
    d=len(N)//2
    C=np.array([[-p,a],[a,p]])
    P=np.kron(N,np.kron(np.eye(2),np.kron(C,C)))
    ids=np.arange(len(P))
    j=ids//(8*d)
    w=(ids//8)%d
    t,e=[(w//k)%2 for k in (d//2,d//8)]
    sigma=(ids//4)%2
    r,s=(ids//2)%2,ids%2
    change=r^s
    h=2*(s^j)+(r^j)
    if partial is None:
        target=j^np.array([1,bit,bit,0])[h]
        raw=32*sigma+16*t+8*j+4*e+2*r+s
        for gate in occupied_record_word(flip,bit):
            raw=occupied_record_letter(gate)[raw].astype(int)
        wp=w^(((raw//16)%2^t)*(d//2))^(((raw//4)%2^e)*(d//8))
        out=8*(d*((raw//8)%2)+wp)+4*(raw//32)+raw%4
    else:
        late,compact=partial
        target=change&(j^bit^(0 if late else t))
        raw=16*sigma+8*j+4*t+2*r+s
        for gate in occupied_role_program(late,bit,compact):
            raw=occupied_role_letter(gate)[raw].astype(int)
        out=8*(d*((raw//8)%2)+w)+4*(raw//16)+raw%4
    moved=w^((d//2+d//8)*flip*change)
    close(out,8*(d*j+moved)+4*(sigma^target)+h,"full reassembly from the actual role commands")
    return P[np.argsort(out)]


def occupied_record_trace(q,flip,bit,extra=0,check=False):
    N,gamma,m=occupied_order_field(q,extra=extra)
    d=len(N)//2
    Q=occupied_checked_matrix(N,False,relative=False)
    ids=np.arange(len(Q))
    j=ids//(4*d)
    h=ids%4
    mark=j^np.array([1,bit,bit,0])[h]
    diff=(h//2)^(h%2)
    shift=(d//2)^(d//8)
    other=ids^(4*shift*flip*diff)
    half=Q[ids[mark==0],other[mark==0]].sum()
    X,Y=q
    r=math.sqrt(5)
    M=-22+10*r+p*(X+Y)
    J=1404-628*r+(45-21*r)*X+(31-15*r)*Y+(1+r)*X*Y
    T=-2*J+4*gamma*M
    S=4*(gamma**2-1)
    target=d+(p*p+p**4)*S+2*((-1)**bit)*(p**3*(T if flip else S)+(1-flip)*d*(p if not bit else p*p))
    close(half,target,"every return contributes to the absolute moment")
    if check:
        W=occupied_record_matrix(N,flip,bit)
        close(np.trace(W),2*half,"both orientations are paid in the eight-name action")
        n0=np.arange(d)
        o=np.eye(d)[0]
        v=N[d:,0]/np.sqrt(4*p**3*(1-gamma**2))
        if v[0]<0:
            v=-v
        w=(v-v[0]*o)/gamma
        u=gamma*o+math.sqrt(1-gamma**2)*w
        close([u[shift],u@u[n0^shift]],[M,J],"physical shift, full cross term")
        R=np.eye(d)[n0^(shift*flip)]
        change=N[:d,d:]
        eta=4*p**3*(1-gamma**2)
        cross=np.array([[0.,M],[M,(J-2*gamma*M)/math.sqrt(1-gamma**2)]])/math.sqrt(1-gamma**2)
        v0=np.array([math.sqrt(1-gamma**2),gamma])
        prob=eta*np.linalg.norm(cross@v0)**2 if flip else eta
        close(np.linalg.norm(np.einsum("ij,jk,k->i",change,R,v))**2,prob,
              "next readout after the transition with unequal verdicts")
        need((prob<.2)==flip,"one future status distinguishes the conventions")
        # Direct replay of the old preparation until a real split.
        old=np.zeros(len(W))
        old[:4]=np.kron([a,p],[a,p])
        initial=np.einsum("ij,j->i",W,old)
        ready=np.zeros_like(old)
        ready[3]=initial[3]
        need(ready[3]**2>.04,"one real preparation reaches the old 11 at this address")
        old=ready/np.linalg.norm(ready)
        next_out=np.einsum("ij,j->i",W,old)
        keeper=(8*np.arange(d)+8*d+4*(1^bit)+1)
        ready=np.zeros_like(old)
        ready[keeper]=next_out[keeper]
        close(np.linalg.norm(ready)**2,p**3*eta,"actual h=01 with recovered status one")
        issued=np.einsum("ij,j->i",W,ready/np.linalg.norm(ready))
        close(np.linalg.norm(issued[:8*d])**2,prob,"three actual readings including the paid return")
        print("Old work and Omega8",flip,bit,"tr/2",half,"next flip",prob,flush=True)
        # All rotations preserving the two old flags at their two
        # offered golden readings and the original zero, with a fixed decoder.
        # Also check the larger centralizer of just R and the old zero.
        P=np.eye(d)-np.outer(o,o)-np.outer(R[:,0],R[:,0])
        if not flip:
            P+=np.outer(o,o)
        Z=np.eye(d)-np.outer(R[:,0],R[:,0])
        shifts=[(np.eye(d)+sign*R)/2 for sign in [1,-1]]
        fields=[product(E,P) for E in shifts]
        kept=n0&shift
        F=W
        for step in range(1,4):
            loose=0.
            raw=0.
            for j0,ori,h0 in np.ndindex((2,2,2)):
                ix=8*(j0*d+n0)+4*ori+1+h0
                block=F[np.ix_(ix,ix)]
                skew=block-block.T
                for B in fields:
                    close(product(B,skew,B),0.,"all old zero and order commuting vertical equations")
                general=product(Z,skew,Z)
                loose=max(loose,np.linalg.norm(general))
                raw=max(raw,np.linalg.norm(general*(kept[:,None]==kept[None,:])))
            if step==1:
                need((loose>1.e-4)==flip and (raw>1.e-4)==flip,"releasing the order permits a real first variation")
            if step<3:
                F=product(F,W)
    return half


def occupied_record_slopes(q,check=False):
    rows=[]
    r=math.sqrt(5)
    gamma=-p**6-2*sum(q)
    M=-22+10*r+p*sum(q)
    DJ=np.array([45-21*r,31-15*r])+(1+r)*np.asarray(q)[::-1]
    for flip,bit in [(0,0),(0,1),(1,0),(1,1)]:
        g=np.array([occupied_record_trace(q+1j*1.e-18*e,flip,bit).imag/1.e-18 for e in np.eye(2)])
        T=-2*DJ-8*M+4*gamma*p if flip else -16*gamma
        target=-16*(p**2+p**4)*gamma+(1-2*bit)*2*p**3*T
        close(g,target,"full field differentiation, neither outcome nor work selected")
        need(np.min(abs(g))>.03 and abs(g.mean())>.03,"both calibrated weights survive")
        rows.append(g/g.mean())
        if check:
            occupied_record_trace(q,flip,bit,check=True)
            occupied_record_trace(q,flip,bit,extra=2)
            print("Two jointly verified answers, actual gradient/2",g.tolist(),"weights",rows[-1].tolist(),flush=True)
    close(rows[:2],1.,"both retained returns preserve the two equal weights")
    return np.array([rows[0],rows[2],rows[3]])


def occupied_record_field_test():
    q=np.zeros(2)
    r=math.sqrt(5)
    known=[[1.,1.],[3-r,r-1],[(7-5*r)/19,(31+5*r)/19]]
    close(occupied_record_slopes(q,True),known,"real matter signature changes with the same orientation convention")
    occupied_record_slopes(np.array([.00011,-.00017]),True)
    for late,bit in np.ndindex((2,2)):
        for point in (q,np.array([.00011,-.00017])):
            N,_,_=occupied_order_field(point)
            U=occupied_record_matrix(N,0,bit,(late,True))
            close(U,occupied_record_matrix(N,0,bit,(late,False)),"same full action in both direct eight-name circuits")
            close(np.trace(U)/2,occupied_order_trace(point,late,bit),"first moment on the eight names without an extra group")
    print("Both full-status and restricted role circuits tested on field data",flush=True)


def occupied_order_program(late,bit,form="Q"):
    """z,t,r,s have masks 8,4,2,1. Keep every stage. For Q
    the controls are read as soon as both live masks exist.
    Form I uses powers of the first generator only. Form D
    keeps both time orders on the old controlled-addition slot.
    """
    z,t,r,s=8,4,2,1
    pair=(z,t,r,s)
    gates=[("C",pair[j],pair[i]) for i,j in occupied_checked_links(False)]
    ir=("I",0,r)
    iz=("I",0,z)
    if form=="D":
        add=("C",r,z)
        block=[ir,add if bit else iz,ir,ir,iz if bit else add,ir,add]
        n=7+int(late)
        return gates[:n]+block+gates[n:]
    J=("J",0,0)
    first,last=(ir,iz) if bit else (iz,ir)
    block=[first,J,last,J,J,J] if form=="Q" else [first]+3*[last]
    slots={7:[iz],9 if late else 3:block}
    return [gate for i,C in enumerate(gates,1) for gate in [C]+slots.get(i,[])]


def occupied_order_truth():
    """Check the regular permutation on all 128 inputs, the prefixes
    and the obstruction after arbitrary multiple deletions. The 11
    binary controls were separately checked in occupied_checked_truth.
    """
    from collections import Counter
    inp=np.arange(128)
    w=inp//8
    def b(x,i):
        return (x//i)%2
    z,t,r,s=8,4,2,1
    status,head,u,v=[b(w,k) for k in (z,t,r,s)]
    delta=u^v
    finish=8*status+4*head+2*(v^status)+(u^status)
    def left_i(g):
        return (g^1)^(4*(g&1))
    def left_j(g):
        return (g^2)^(4*((g^(g>>1))&1))
    for form in ("Q","I","D"):
        profiles={}
        bills=[]
        if form!="D":
            count=7 if form=="Q" else 5
            keep=np.arange(1<<count)[:,None]
        for late in (False,True):
            for bit in (0,1):
                program=occupied_order_program(late,bit,form)
                bills.append(Counter(program))
                history=[]
                x=w.copy()
                g=inp%8
                if form!="D":
                    partial=np.broadcast_to(g,(1<<count,len(inp))).copy()
                index=0
                for kind,target,control in program:
                    if kind=="C":
                        x=x^(target*b(x,control))
                    else:
                        def step(y):
                            if kind=="J":
                                return left_j(y)
                            return np.where(b(x,control),left_i(y),y)
                        g=step(g)
                        if form!="D":
                            partial=np.where((keep>>index)&1,step(partial),partial)
                        index+=1
                    history.append(x*8+g)
                toggle=delta&(status^bit^(0 if late else head))
                close(x,finish,"both ordered answers, ordinary work and status")
                close(g,(inp%8)^(4*toggle),"every old order name, both orientations")
                need(len(np.unique(history[-1]))==128,"reversible on every old name")
                profiles[late,bit]=np.array(history)
                if form!="D":
                    # Test only preservation on matches, centrality, and
                    # the ability to distinguish j on a disagreement at
                    # fixed head. Do not stipulate which orientation is j.
                    change=partial^(inp%8)
                    ok=np.all(change[:,delta==0]==0,axis=1)
                    ok&=np.all((change==0)|(change==4),axis=1)
                    j0=np.where((delta==1)&(status==0))[0]
                    ok&=np.all(change[:,j0]!=change[:,j0^64],axis=1)
                    need(np.where(ok)[0].tolist()==[(1<<count)-1],
                         "no proper subword implements even an unlabelled comparison of both statuses")
        need(len(program)==(16 if form=="I" else 18),"real comparison length")
        if form!="I":
            need(all(c==bills[0] for c in bills),"same multiset of actual commands")
        for late in (False,True):
            A,B=profiles[late,0],profiles[late,1]
            close(A[:,delta==0],B[:,delta==0],"no prefix change on the fresh code")
            close(A[-1]^B[-1],4*delta,"central action on exactly the actual disagreement")
        for bit in (0,1):
            close(profiles[False,bit][-1]^profiles[True,bit][-1],4*(head&delta),
                  "same order comparison across the return of the working bit")
        print("Old-name comparison",form,"on all 128 joint names",sorted(bills[0].items()),flush=True)
    ids=np.arange(16)
    X=np.where(ids//8,left_i(ids),ids)
    Y=left_j(ids)
    def act(word):
        a0=ids.copy()
        for c in word:
            a0=(X if c=="X" else Y)[a0]
        return a0
    close(act("XXXXYYYY"),ids,"first order loop")
    close(act("XYXXXYYY"),ids^(4*(ids//8)),"second order loop")



def occupied_order_literal(main_word,sign,command,seed,identity,form="Q"):
    """Exact chronological products on the two old, fully compiled D7 inputs.
    The binary prefix is expanded once before the final permutation of
    8 copies. Each I step pays all eight arrows on every binary name.
    """
    f=[("X",2,0),("G",2,0),("X",1,0),("G",1,0)]+main_word
    y=np.concatenate([identity,seed],axis=1)
    def value(a0):
        return np.einsum("...i,i->...",np.asarray(a0,dtype=float),a**np.arange(4))
    costs=[]
    for op in f:
        y=command(y,op)
        costs.append(value(command(identity,op)))
    out={}
    ids=np.arange(len(identity))
    for late in (False,True):
        for b in (0,1):
            U=y.copy()
            perm=np.zeros(len(identity),dtype=np.int64)
            stages=costs.copy()
            for gate,i,k in occupied_order_program(late,b,form):
                data=gate,2*i if i>2 else i,2*k if k>2 else k
                if gate in ("I","J"):
                    if gate=="I":
                        val=(perm^1)^(4*(perm&1))
                        perm=np.where((ids&data[2])!=0,val,perm)
                    else:
                        perm=(perm^2)^(4*((perm^(perm>>1))&1))
                    stages.append(np.eye(len(identity)))
                else:
                    perm=command(perm,data)
                    U=command(U,data)
                    stages.append(value(command(identity,data)))
            delta=(ids%2)^((ids//2)%2)
            enabled=delta&((ids//16)^b^(0 if late else (ids//8)%2))
            close(perm,4*enabled,"all eight columns are charged, the central shift has zero trace")
            cost=occupied_count(stages)
            cost=(cost[0],*(8*x for x in cost[1:]))
            diag=U[ids,ids]
            matrix=8*diag[perm==0].sum(axis=0)
            out[late,b]=cost,matrix,U
            print("Full eight-name literal",sign,late,b,cost,"first trace",matrix.tolist(),value(matrix),flush=True)
    need(len(costs)==44,"four fresh operations and the original 40 physical field stages")
    need(all(w[0]==out[True,0][0] and np.array_equal(w[2],out[True,0][2]) for w in out.values()),
         "the complete binary action and both gross accounts agree")
    target=(62,79872,284160,324096,8192) if form=="Q" else (60,77824,277504,316416,8192)
    need(out[True,0][0]==target,"both physical ledgers")
    first=np.array([out[k][1] for k in out])
    need(np.array_equal(first,[[2848,0,-4544,0],[2848,0,-4544,0],
                               [1600,0,-2496,0],[4096,0,-6592,0]]),"all four exact order traces")


def occupied_order_field(q,extra=0,shared=False):
    """One calculation with a real reserve and two full calls.
    The two controlled questions act on their own work factors.
    The shared case tests the uncontracted overlap formula.
    """
    from scipy.linalg import block_diag
    g=np.array([[a,-p],[p,a]])
    X=np.eye(2)[::-1]
    q=np.asarray(q)
    x0,x1=q/(2*p**5)
    def rot(t,k):
        v=np.sqrt(1-t*t)
        M=block_diag(np.array([[t,-v],[v,t]]),np.eye(extra))
        if extra:
            rng=np.random.default_rng(1231+k)
            A=[block_diag(1.,np.linalg.qr(rng.normal(size=(extra+1,extra+1)))[0]) for _ in range(2)]
            M=product(A[0],M,A[1])
        return M
    I=np.eye(2+extra)
    U,V=rot(x0,0),rot(x1,1)
    if not shared:
        U,V=np.kron(U,I),np.kron(I,V)
    prod0=U[:,0]@V[0,:]
    prod1=V[:,0]@U[0,:]
    joint=p*prod0+p**2*prod1
    if not shared:
        close([prod0,prod1],x0*x1,"different working factors, with no postselection")
    eye=np.eye(len(U))
    R0,R1=[product(np.kron(g,eye),block_diag(A,eye)) for A in (U,V)]
    R=product(np.kron(X@g,np.eye(len(R0))),block_diag(R0,R1),np.kron(g,np.eye(len(R0))))
    idr=np.eye(len(R))
    B=np.kron(g,idr)
    W=product(B.T,block_diag(idr,R),B)
    u=product(W.T,block_diag(-idr,idr),W)[:,0]
    d=len(u)
    old=np.eye(d)[0]
    D=product(np.eye(d)-2*np.outer(old,old),np.eye(d)-2*np.outer(u,u))
    port=np.kron(g,np.eye(d))
    N=product(port.T,block_diag(np.eye(d),D),port)
    gamma=-p**6-2*sum(q)
    m=p**12+4*p**6*sum(q)+8*p**6*(1+p*joint-p**2*(p*x0+p**2*x1))
    close([u[0],u[:d//2]@u[:d//2]],[gamma,m],"retained head on the full occupied work")
    return N,gamma,m


def occupied_order_signs(n,d,late,bit):
    names=4**n
    ar=np.arange(2*d*names)
    label=ar//names
    work=label%d
    split=(ar%2)^((ar//2)%2)
    flags=split&((label//d)^bit^(0 if late else (work//(d//2))))
    return flags


def occupied_order_trace(q,late,bit,n=1,extra=0,shared=False,check=False):
    N,gamma,m=occupied_order_field(q,extra,shared)
    d=len(N)//2
    A=occupied_checked_matrix(N,False,n,relative=False)
    mask=occupied_order_signs(n,d,late,bit)
    neg=(1-2*mask[:,None])*A
    t=(np.trace(neg)+np.trace(A))/2
    fixed=2*p**2*np.trace(N[:d,:d])+2*p*np.trace(N[d:,d:])+p**3*d
    s=1-2*bit
    target=fixed+(s*d if late else 0)+8*s*p**3*(gamma**2-(1 if late else m))
    close(t,target,"mean trace over all eight names before the logarithm")
    if check:
        need(not np.iscomplexobj(A),"verify a real action and the complete variation groups")
        # The complete diagonal compression at each old label is
        # 1/2*(A^l+B^l)*I_8 + 1/2*(A^l-B^l)*C_*. Off-diagonal
        # elements between the central sectors vanish identically.
        ids=np.arange(len(A))
        w=(ids//4**n)%d
        sector=np.where(w==0,2,w//(d//2))
        code=3*(ids%(4**n)+(4**n)*(ids//(d*4**n)))+sector
        allowed=np.isin(ids%4,[1,2])[:,None]&(code[:,None]==code[None,:])
        free=(w[:,None]!=0)&(w[None,:]!=0)&(code[:,None]//3==code[None,:]//3)&(
            code[:,None]!=code[None,:])&np.isin(ids%4,[1,2])[:,None]
        for M in (A,neg):
            Y=M.copy()
            for power in range(1,5):
                close((Y-Y.T)[allowed],0.,"all retained-sector and regular-memory gradients")
                if power==1 and M is neg:
                    norm=np.linalg.norm((Y-Y.T)[free])
                    need((norm<1.e-11)==late,"one old reading decides the extended work equation")
                if power<4:
                    Y=product(Y,M)
    return t


def occupied_order_slopes(q,extra=0,check=False):
    rows=[]
    gamma=-p**6-2*sum(q)
    dq=8*sum(q)-2/p**3*np.asarray(q)[::-1]+4*p**4*np.array([1.,p])
    for late,bit in [(True,0),(True,1),(False,1),(False,0)]:
        g=np.array([occupied_order_trace(q+1j*1.e-18*e,late,bit,extra=extra).imag/1.e-18
                    for e in np.eye(2)])
        target=-32*(p**2+p**4)*gamma+(1-2*bit)*8*p**3*(-4*gamma if late else dq)
        close(g,target,"order and real work differentiated before common scaling")
        need(np.min(abs(g))>.06 and abs(g.mean())>.04,"nonzero order coupling on every field probe")
        rows.append(g/g.mean())
        if check:
            t=occupied_order_trace(q,late,bit,extra=extra,check=True)
            print("Full-order action",late,bit,"d",8*(2+extra)**2,"tr / 8",t,
                  "g / 8",g.tolist(),"lambda",rows[-1].tolist(),flush=True)
    close(rows[:2],1.,"either placement after step eight gives equal calibrated weights")
    return np.array([rows[0],rows[2],rows[3]])


def occupied_order_test():
    occupied_order_truth()
    occupied_order_quotient()
    q=np.zeros(2)
    small=occupied_order_slopes(q,check=True)
    close(small,occupied_sector_slopes(q),"literal carry realizes the two different limiting field signatures")
    for n in (1,2,3,7,20):
        occupied_order_readback(n,q)
    occupied_order_readback(2,np.array([.00011,-.00017]),shared=True)
    for point in (q,np.array([.00019,-.00027])):
        for late in (True,False):
            for bit in (0,1):
                occupied_order_trace(point,late,bit,n=2,shared=True,check=True)
                occupied_order_trace(point,late,bit,n=1,extra=2,shared=True,check=True)
                occupied_order_trace(point,late,bit,n=1,extra=2)


def occupied_order_readback(n,q,shared=False):
    """Measure orientation on the actual constant histories, then repeat
    without measuring the work or the oriented group name. The first
    spin input is the ordinary name 1, never a selected sign sector.
    """
    N,gamma,m=occupied_order_field(q,shared=shared)
    c=gamma**2
    eta=4*p**3*(1-c)
    d=len(N)//2
    r=(1-m)/(1-c)
    head=(np.arange(d)//(d//2))%2
    Z=1-2*head
    # Direction w in the real work plane from the current word.
    w=N[d:,0].copy()
    w[0]=0.
    w/=np.linalg.norm(w)
    close(w[head==1]@w[head==1],r,"amount of the live direction in the exceptional parity")
    A=np.zeros((d,d))
    A[0,0]=1.
    Y=[A,np.zeros_like(A)]
    def step(i,j):
        return N[j*d:(j+1)*d,i*d:(i+1)*d]
    for _ in range(n+1):
        Y=[sum(product(step(i,j),Y[i],step(i,j).T) for i in (0,1)) for j in (0,1)]
    amount=sum(np.einsum("i,ij,j",w,V,w) for V in Y)
    # For an ordinary initial group name, the two central spectral
    # weights are 1/2. Direct tracing on the two oriented outputs
    # instead dephases the work precisely across the measured parity.
    dec=[v*((head[:,None]==head[None,:])) for v in Y]
    prob=sum(float(np.trace(product(step(j,1-j),dec[j],step(j,1-j).T))) for j in (0,1))
    deficit=2*p**3*(eta-prob)
    close(deficit,4*p**3*eta*amount*r*(1-r),"unconditional first deficit after touching an occupied record")
    need(deficit>0.,"the working flag matters, even without orienting the spin")
    # At either status, a no-change step followed by a potential
    # disagreement brings the only inactive direction back into play.
    o=np.eye(d)[0]
    w0=w*(head==0)
    w1=w*(head==1)
    basis=np.stack((o,w0/np.linalg.norm(w0),w1/np.linalg.norm(w1)),axis=1)
    minimum=1.
    for j in (0,1):
        first=product(step(j,1-j),basis)
        then=product(step(j,1-j),Z[:,None]*step(j,j),basis)
        lower=product(first.T,first)+2*p**3*product(then.T,then)
        minimum=min(minimum,float(np.linalg.eigvalsh(lower)[0]))
    need(minimum>.12,"indefinite renewal is possible in both unequal cases")
    # Reaching each of the four rows from the same 0,o initial
    # preparation, under the separate protocol with work readout.
    # One fixed incoming status for both possible j. At the first
    # disagreement the old group name is still the starting one.
    for i in (0,1):
        mass=np.zeros((2,2))
        for j in (0,1):
            vec=step(i,j)[:,0]
            for t in (0,1):
                v=vec*(head==t)
                mass[j,t]=v@v
                if i!=j:
                    wj=np.einsum("ij,j->i",step(j,i),v)
                    actual=(wj@wj)/(v@v)
                    expected=eta*(r if t else ((1-c)+c*(1-r)**2)/(1-c*r))
                    close(actual,expected,"old t predicts the next change on a true split")
        ell=(p*p,p)[i]
        V=eta*(1-r)*(1-2*c*r)/(1-c*r)
        need(V>0.,"distinct predictive records require the old distinction")
        close(mass[1-i],[eta*(1-c*r),eta*c*r],"same incoming status on both branches")
        close(mass[i,1],4*ell**2*c*(1-c)*r,"the unchanged status also has two outputs")
        need(np.min(mass)>0.,"all four verification inputs are actually occupied")
        for b in (0,1):
            for late in (False,True):
                channel=np.zeros((2,2))
                tested=set()
                for j,t in np.ndindex((2,2)):
                    val=j^b^(0 if late else t)
                    channel[j,val]+=mass[j,t]
                    tested.add((val,t))
                    for k,u in np.ndindex((2,2)):
                        nxt=k^b^(0 if late else u)
                        need(((j,t)==(k,u))==((val,t)==(nxt,u)),"second verifier uses only its own two bits")
                need(len(tested)==4,"both minimal four-name records")
                risk=np.minimum(*channel).sum()
                close(risk,0. if late else 4*ell*c*(1-c)*r,
                      "operational decision error for one bare orientation")
    if n==1:
        print("First split: old-head predictive gap",V,"orientation-only errors",
              (4*np.array([p*p,p])*c*(1-c)*r).tolist(),flush=True)
    rows={}
    for target in [1,2]:
        for j in (0,1):
            status=0
            tape=[None]*n
            weight=1.
            for h in range(1,2*n):
                next_status=(1-status) if h!=1 or j==0 else status
                weight*=step(status,next_status)[0,0]**2
                status=next_status
                old=tape.pop(0)
                if h<=n:
                    need(old is None,"first real use of a new pair")
                    tape.append(3*(1-status))
                else:
                    need(old in (0,3),"true first use of an occupied pair")
                    tape.append(target)
                    weight*=p**3
            need(status==1-j and tuple(tape[1:])==(target,)*(n-1) and tape[0] in (0,3),
                 "same first state, no external preparation of a repeated mismatch")
            issued=step(status,j)[:,0]
            close(issued@issued,eta,"conditional status-flip weight")
            need(weight*p**3*eta>0.,"positive mass for actual verification of the price addresses")
            for late in (True,False):
                for bit in (0,1):
                    # Only the observed equality of the old and new
                    # oriented names is needed for the compressed trace.
                    returned=(((head if not late else 0*head)^j^bit)==0)
                    mass=np.sum(issued[returned]**2)/eta
                    indicator=float(mass>.5)
                    rest=(mass-(1-c)*indicator)/c
                    direct=np.sum((np.diag(step(j,j))-1.)[returned])
                    ell=(p**2,p)[j]
                    close(direct,-2*ell*(1-c)*(indicator+rest),
                          "actual readback determines the field-dependent trace without a catalogue")
                    close(min(mass,1-mass),c*(0 if late else r),"one sharp test of the charged transition")
                    rows[late,bit,j,target]=mass
    print("Occupied price readback n",n,"base",q.tolist(),"gap",deficit,
          "two-call lower",minimum,"old-name tests",[rows[k,b,0,1] for k in (True,False) for b in (0,1)],flush=True)


def occupied_order_quotient():
    """The only table needed for a physical orientation on disagreement.
    Check both retained schedules including an arbitrary entangled input;
    preparing a hidden external orientation is unnecessary.
    """
    N,gamma,m=occupied_order_field(np.zeros(2))
    d=len(N)//2
    U=occupied_checked_matrix(N,False,relative=False)
    row=np.arange(len(U))
    j=row//(4*d)
    t=(row//(2*d))%2
    delta=(row%2)^((row//2)%2)
    # A direct eight-name state, including a spectator, entangled
    # across all tape, spin and work labels before the intervention.
    rng=np.random.default_rng(73193)
    V=rng.normal(size=(len(U),8,2))
    V/=np.linalg.norm(V)
    def execute(V,late,bit):
        r=np.einsum("ij,jgp->igp",U,V)
        z=delta&(j^bit^(0 if late else t))
        return r[row[:,None],np.arange(8)[None,:]^(4*z[:,None])]
    A,B=V.copy(),V.copy()
    mu=0
    for y in (1,0,2,1):
        A=execute(A,False,0)
        B=execute(B,False,1)
        mu^=(y&1)^(y//2)
        A[(row%4)!=y]=0
        B[(row%4)!=y]=0
        close(A,B[:,np.arange(8)^(4*mu)],"all retained oriented effects through a true history")
        A/=np.linalg.norm(A)
        B/=np.linalg.norm(B)
    C,D=execute(V,False,1),execute(V,True,1)
    close(C,D[row[:,None],np.arange(8)[None,:]^(4*(t*delta)[:,None])],
          "moving one paid command changes only an oriented shift at fixed retained head")
    # For a noninterfered true preparation no input spin ambiguity
    # is needed to distinguish the alternatives.
    for late in (True,False):
        W=occupied_order_signs(1,d,late,1)
        V=np.zeros((len(U),8,1))
        V[0,0,0]=a*a
        V[[1,2],0,0]=a*p
        V[3,0,0]=p*p
        V=execute(V,late,1)
        need(np.sum(V[:,1:,:]**2)<1.e-20,"no extra control on the actual fresh input")
        need(np.array_equal(W,delta&(j^1^(0 if late else t))),"central phase on every binary output")
    # One nonconstant orientation dependence can kill the whole first
    # harmonic contrast without killing later harmonics.
    contrast=[]
    for k in (1,2):
        grad=[]
        for v in np.eye(2):
            U0=occupied_checked_matrix(occupied_order_field(1j*1.e-18*v)[0],False,relative=False)
            U1=(1-2*(delta*t))[:,None]*U0
            if k==2:
                U0,U1=product(U0,U0),product(U1,U1)
            grad.append(np.trace(U0+U1).imag/(2.e-18))
        contrast.append(grad[0]-grad[1])
    close(contrast[0],0.,"status-independent shift has exact leading equality")
    need(abs(contrast[1])>.01,"the higher traces cannot be silently discarded")
    print("Without stored t, order differences by moment",contrast,flush=True)


def occupied_clock_contacts(flip,relative=False):
    """First character is the target. d is the very next empty environmental
    site to be used after this operation. Both l and e belong to the field word.
    """
    if relative:
        return ("dz ur vs rl ld rl se ed se "+("lr er" if flip else "ld ed")+" uz ur vz vs dz").split()
    return ("dz rl ld rl se ed se "+("ls er" if flip else "lr es")+" uz ur vz vs dz").split()


def occupied_clock_tangent(flip,word):
    """Exact tangent calculation. The Pauli words X^a Z^b form a REAL
    basis. The skew ones have a.b=1 mod 2. Transport every infinitesimal
    two-site change to the common initial frame. No graph scan.
    """
    import itertools
    bit={v:1 << i for i,v in enumerate("dzlersuv")}
    groups={}
    for i,pair in enumerate(word):
        a1,a2=map(bit.get,pair)
        for X,Z in itertools.product((a1,a2,a1+a2),repeat=2):
            if bin(X&Z).count("1")!=1:
                continue
            u,v=X,Z
            for g in word[:i][::-1]:
                t,c=map(bit.get,g)
                if u&c:
                    u^=t
                if v&t:
                    v^=c
            groups.setdefault((u,v),[]).append((i+1,X,Z))
    dx=set(groups)
    # The two physical flags are the only invisible targets. Their
    # actions must also disappear on a fresh pair r=s=0. Equal signs
    # there mean a difference supported only on r,s.
    pairs={}
    for u,v in dx:
        if u&~12==0:
            pairs.setdefault((u,v&~48),set()).add(v&48)
    moves={(u,v):s for (u,v),s in pairs.items() if len(s)>1}
    expect={(4,4):{0,16},(8,8):{0,32}}
    relative=len(word)==16
    if flip:
        if not relative:
            expect[(4,4)].add(32)
        expect[(8,8)].add(16)
    need(moves==expect,"all hidden infinitesimal actions at the two axes")
    dim=sum(len(s)-1 for s in moves.values())
    ranks=[(54,62),(68,66)]
    need(len(dx)==ranks[relative][flip],"all real two-contact derivatives")
    need(6*len(word)-len(dx)==[(30,22),(28,30)][relative][flip],"independent frame dimensions")
    # The kernel of the gate multiplication consists of relabellings
    # along single wires, two more rotations across 3 and 6, and (for
    # a straight route) full SO(4) on the two pairs used twice in a row.
    edges=[]
    def incoming(i,u,v):
        t,c=map(bit.get,word[i-1])
        return i,u^(t if u&c else 0),v^(c if v&t else 0)
    wire={}
    for k,g in enumerate(word,1):
        for label in g:
            if label in wire:
                H=bit[label]
                edges.append((incoming(wire[label],H,H),(k,H,H)))
            wire[label]=k
    need(len(edges)==2*len(word)-8,"all intermediate single-wire changes")
    for line,(t,c) in enumerate(((16,4),(32,8))):
        i=2+3*line+2*relative
        later=8+line+2*relative
        edges.append(((i,c,c+t),(i+2,c+t,t)))
        if relative and not flip:
            edges.append(((i,c,c),(later,c,c+1)))
        if (not relative and not flip) or (relative and flip and line==0):
            for u,v in itertools.product((t,c,t+c),repeat=2):
                if u!=v and bin(u&v).count("1")==1:
                    edges.append((incoming(i+2,u,v),(later,u,v)))
    # Each comparison of two equal generators must join two previously
    # disjoint vertices in its own class. This is exact column elimination.
    components=[{w} for same in groups.values() for w in same]
    for w,z in edges:
        need(any(w in same and z in same for same in groups.values()),"actual wire identity")
        x,y=[next(c0 for c0 in components if pt in c0) for pt in (w,z)]
        need(x is not y,"linear independence of the inserted changes")
        components.remove(y)
        x.update(y)
    need(len(components)==len(dx),"the whole kernel has been attained")
    return len(dx),len(dx)-dim,dim


def occupied_clock_truth():
    labels=np.arange(256,dtype=np.uint8)
    bit={v:1<<i for i,v in enumerate("dzlersuv")}
    d,b,l,e,r,s,u,v=[(labels//b0)&1 for b0 in bit.values()]
    for relative in (False,True):
        histories=None
        for f in (False,True):
            w=occupied_clock_contacts(f,relative)
            dims=occupied_clock_tangent(f,w)
            x=labels
            trace=[]
            y=x[None,:]
            for k,g in enumerate(w,1):
                t,c=map(bit.get,g)
                x=x^(((x//c)&1)*t)
                y=np.concatenate((y,y^(((y//c)&1)*t)))
                trace.append(x[(r==0)&(s==0)] if relative else x[r==s])
                if k<len(w):
                    close((x&1)^((x//2)&1),d,"the old parity is still readable")
            if histories is None:
                histories=np.array(trace)
            need(np.array_equal(histories,trace),"even intermediate prepared states coincide")
            if relative:
                old_l=old_e=r*int(f)
            else:
                old_l,old_e=(s,r) if f else (r,s)
            answer0,answer1=(d,d) if relative else (d^r,d^s)
            close(x,labels^(48*(b^d))^(4*old_l)^(8*old_e)^(64*answer0)^(128*answer1),
                  "restored prospective register, all occupied inputs")
            for i,(old,ver) in enumerate([(r,u),(s,v)]):
                got=(x//(16<<i))&1
                answer=(x//(64<<i))&1
                close(answer^ver,(got^b^old) if relative else (got^b),
                      "the actual update tested against the expected one")
            hits=np.flatnonzero(np.all(y==x,axis=1))
            need(hits.tolist()==[(1<<len(w))-1],"no proper subword retains the entire task")
            print("Golden record and occupied work",relative,f,"joint ranks",dims,"contacts",len(w),flush=True)


def occupied_clock_coefficients(q,a=a,p=p):
    """Rows of the work contraction for X,Z on l. Columns for X,Z on e.
    Coefficients in order 1, x, y, x^2, xy, y^2. No fitted amplitudes.
    Also evaluated below on rational intervals.
    """
    x,y=q
    cells=[
        [-48*(89*p-55), -32*(5*p-3), -8*(25*p-16), 8, -8*(2*p-1), -8*p],
        [0,16*a*(3*p-2),8*a*(7*p-4),8*a*p,8*a*(2*p-1),8*a*p],
        [-16*a*(212*p-131),-16*a*(8*p-5),-8*a*(18*p-11),8*a,-16*a*p,8*a],
        [-48*(13*p-8),-16*(8*p-5),-16*(8*p-5),16,16*(1-p),16]]
    return [(c+u*x+v*y+r*x*x+s*x*y+t*y*y,u+2*r*x+s*y,v+s*x+2*t*y)
            for c,u,v,r,s,t in cells]


def occupied_clock_data(q,relative=False):
    H=np.array(occupied_clock_coefficients(q)).T.reshape(3,2,2)
    left,sv,right=np.linalg.svd(H[0])
    slopes=np.array([np.diag(product(left.T,d,right.T)) for d in H[1:]]).T
    S1=-16*(-p**6-2*sum(q))
    locked=(p*p+p**4)*S1
    diff=2*p**3
    if relative:
        locked=S1
        diff=1.
    grad=np.array([np.ones(2)*S1,
                   locked+diff*H[1:,0,0],
                   locked-diff*slopes[1],locked-diff*slopes[0]])
    return H,left,sv,right,grad


def occupied_clock_slopes(q):
    g=occupied_clock_data(q)[-1]
    return g/g.mean(axis=1)[:,None]


def occupied_transmitted_slopes(q):
    g=occupied_clock_data(q,True)[-1]
    return g/g.mean(axis=1)[:,None]


def occupied_clock_algebra():
    """Derive the contraction over the *actual* two controlled maps,
    before normalising either derivative. Check the polynomial for
    arbitrary overlaps and both signs by rational enclosure.
    """
    import sympy as sp
    from fractions import Fraction as F
    sx,sy,h=sp.symbols("s0 s1 a")
    k=h*h
    x,y=2*k**5*sx,2*k**5*sy
    gram=sp.Matrix([[1,sx,sy],[sx,1,sx*sy],[sy,sx*sy,1]])
    v,u,w=[sp.eye(3)[:,i] for i in range(3)]
    def pair(*vs):
        return sp.Matrix.vstack(*vs)
    a0,a1=pair(h*u,k*u),pair(h*w,k*w)
    b0,b1=pair(h*u,-k*v),pair(h*w,-k*v)
    r=pair(h*k*(a0+a1),k*a0-k**2*a1)
    b=pair(h*k*(b0+b1),-k**2*b0+k*b1)
    o=pair(v,0*v,0*v,0*v)
    X,Z=sp.Matrix([[0,1],[1,0]]),sp.diag(1,-1)
    entries=occupied_clock_coefficients((x,y),h,k)
    for i,L in enumerate((X,Z)):
        for j,E in enumerate((X,Z)):
            mat=sp.kronecker_product(L,E,gram)
            def dot(s,t):
                return (s.T*mat*t)[0]
            B,H,H1=dot(o,o),dot(r,r),dot(b,b)
            U,V=dot(o,r),dot(o,b)
            M=-k**6*B-2*k**3*(U+V)
            J=k**6*B+4*k**6*(U-V)+4*k**3*(k**2*H+k*H1)
            T=-2*(B+J)+4*(-k**6-2*x-2*y)*M
            C,gx,gy=entries[2*i+j]
            for difference in (T-C,T.diff(sx)-2*k**5*gx,T.diff(sy)-2*k**5*gy):
                need(sp.rem(sp.expand(difference),h**4+h**2-1,h)==0,
                     "exact two-factor trace identity and both physical derivatives")

    class Box:
        def __init__(self,x,y=None):
            if isinstance(x,Box):
                self.lo,self.hi=x.lo,x.hi
            else:
                self.lo,self.hi=F(x),F(x if y is None else y)
        def __add__(self,b):
            b=Box(b)
            return Box(self.lo+b.lo,self.hi+b.hi)
        __radd__=__add__
        def __neg__(self):
            return Box(-self.hi,-self.lo)
        def __sub__(self,b):
            return self+(-Box(b))
        def __rsub__(self,b):
            return -self+b
        def __mul__(self,b):
            b=Box(b)
            v=[i*j for i in (self.lo,self.hi) for j in (b.lo,b.hi)]
            return Box(min(v),max(v))
        __rmul__=__mul__
        def __truediv__(self,b):
            b=Box(b)
            need(b.lo*b.hi>0,"division separated from zero")
            return self*Box(1/b.hi,1/b.lo)
        def root(self):
            def lr(x):
                z=x*10**90
                return math.isqrt(z.numerator//z.denominator)
            need(self.lo>0,"strictly positive radicand")
            return Box(F(lr(self.lo),10**45),F(lr(self.hi)+1,10**45))
        def tight(self,lo,hi):
            need(F(lo)<self.lo<=self.hi<F(hi),"directed rational sign check")
    P=(Box(5).root()-1)/2
    A=P.root()
    vec=occupied_clock_coefficients((0,0),A,P)
    (e,_,_),(f,_,_),(g,_,_),(h,_,_)=vec
    norm=e*e+f*f+g*g+h*h
    det=e*h-f*g
    det.tight(".39",".41")
    disc=(norm*norm-4*det*det).root()
    plus=((norm+disc)/2).root()
    minus=det/plus
    plus.tight("1.67931","1.67932")
    minus.tight(".23745",".23746")
    d0=2*P*P*P
    base=Box(16)*(1-d0)
    for _ in range(6):
        base=base*P
    flows=[]
    for i in (1,2):
        u,v,w,j=[entry[i] for entry in vec]
        dn=2*(e*u+f*v+g*w+h*j)
        dd=u*h+e*j-v*g-f*w
        up=(dn+(norm*dn-4*det*dd)/disc)/(4*plus)
        down=(dd-minus*up)/plus
        src=base/(1-d0)
        flows.append([base+d0*u,base-d0*down,base-d0*up,
                      src+u,src-down,src-up,src+down,src+up])
    bounds=[("-1.07869","-1.07868"),("-.88720","-.88719"),("1.03549","1.03550"),
            ("-1.21164","-1.21163"),("-1.00986","-1.00985"),("1.03760","1.03761"),
            ("20.83","20.84"),("-3.25","-3.24")]
    for (X0,X1),(l,r) in zip(zip(*flows),bounds):
        need((X0+X1).lo>0,"positive effective gains")
        (2*X0/(X0+X1)).tight(l,r)
    print("Golden clock H and two derivatives exact. Checked gains and weight intervals including both minima.",flush=True)

    # Uniform rate gap for ALL reserve lengths n >= 3. Four unobserved
    # status updates suffice for a lower bound on the two live densities.
    eps=F(1,10**7)
    P2=P*P
    P3=P2*P
    gamma=-P3*P3+4*P2*P3*Box(-2*eps,2*eps)
    cc=gamma*gamma
    eta=4*P3*(1-cc)
    eta.tight(".94",".95")
    P2.tight(".381",".383")
    def mm(A,B):
        return [[sum(A[i][k]*B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    def add(A,B):
        return [[x+y for x,y in zip(r,s)] for r,s in zip(A,B)]
    def operator_diagonal(a,b):
        return [[a,-b],[b,a]]
    def push(N,Y):
        return mm(mm(N,Y),list(zip(*N)))
    s=2*gamma*(1-cc).root()
    L=[operator_diagonal(1+q*(2*cc-2),q*s) for q in [P2,P]]
    K=operator_diagonal(A*P*(2*cc-2),A*P*s)
    def lower(Y):
        return (Y[0][0]*Y[1][1]-Y[1][0]*Y[0][1])/(Y[0][0]+Y[1][1])
    Gstar=[[A,P],[-P,A]]
    paths=[[L[0],K],[K,L[1]]]
    floors=[]
    for x in range(2):
        for y in range(2):
            # Coherent sum over the first entry. Names 2 and 3
            # have already been stored on two orthogonal lines.
            rho=[]
            for j in range(2):
                v=[sum(Gstar[x][1-i]*Gstar[y][1-i]*mm(paths[j][i],paths[i][0])[h][0]
                       for i in range(2)) for h in range(2)]
                rho.append([[a0*b0 for b0 in v] for a0 in v])
            for _ in range(2):
                rho=[add(push(L[j],rho[j]),push(K,rho[1-j])) for j in range(2)]
            floors.append(lower(rho[0])+lower(rho[1]))
    for k,(l,h) in enumerate([(".00473",".00474"),(".00153",".00154"),
                              (".00153",".00154"),(".00289",".00290")]):
        floors[k].tight(l,h)
    # Outside the old factor the two pairs of columns are interchanged.
    # Gram tensor B B^T x [p^2 vv^T + p^2 |0><0|]. B has min singular value p.
    per_axis=4*P3*P2*P2*(1-A)*(1-eps*eps)
    per_axis.tight(".029",".030")
    (eta*4*per_axis*sum(floors[2:])).tight(".00047",".00051")
    (P2*P2*P2*P2*P2*P2*P2*P2).tight(".00045",".00046")
    print("After the first occupied return, loss > 0.00047 on the pair of traceless sectors. Uniform for n >= 3.",flush=True)


def occupied_clock_hidden():
    """The hidden plane leaves all actual records fixed. Even a
    spectator changes nothing in the cut obstruction.
    """
    G=np.array([[a,-p],[p,a]])
    I=np.eye(2)
    inp=np.array([bin(j).count("1")%2==0 for j in range(8)])
    ids=np.eye(8)
    act,off=ids[:,inp],ids[:,~inp]
    prev=np.kron(G,np.eye(4))
    curr=np.kron(I,np.kron(G,I))
    P=product(act,act.T)
    A=ids[:,0]
    B=ids[:,4]
    J=-product(off.T,curr.T,P,curr,act)/(a*p)
    K=product(off.T,prev,P,prev.T,act)/(a*p)
    close(product(J.T,J),np.eye(4),"next isometry")
    close(product(K.T,K),np.eye(4),"previous isometry")
    X=product(act,J.T,off.T,B[:,None])
    Y=product(off,K,act.T,X)
    old=np.column_stack((A,B))
    close(product(old.T,np.hstack((X,Y))),0.,"rotation kills both incoming histories")
    middle=product(prev,ids[:,0:1])
    final0=product(P,curr,P,middle)
    final1=product(P,curr,np.eye(8)-P,middle)
    close(product(final0.T,final1),0.,"the P and Q pasts are readable on return")
    close([np.linalg.norm(final0),np.linalg.norm(final1)],[p,p*p],"true amplitudes")
    deriv=product(X,Y.T)+product(Y,X.T)
    cut=np.eye(8)-product(curr.T,P,curr)-product(prev,P,prev.T)
    close(np.sum(deriv*cut),-2*a*p,"calibrated cut derivative on a hidden direction")
    def varied(t):
        vec=math.cos(t)*X+math.sin(t)*Y
        T=P+product(vec,vec.T)-product(X,X.T)
        close(product(T,old),product(P,old),"no change even at finite rotation")
        u=act+product(vec-X,X.T,act)
        close(product(u,u.T),T,"actual perturbed basis")
        val=0.
        for V,A0,B0 in [(prev,act,T),(curr,u,P)]:
            F=product(A0.T,V.T,np.eye(8)-B0,V,A0)
            val-=sum(math.log1p(-z*w) for w in np.linalg.eigvalsh(F))
        return val
    h=2.e-5
    close((varied(h)-varied(-h))/(2*h*z),-2*a*p/(1-z*p*p),"direct determinant in the moving plane",2.e-8)
    print("Hidden cut derivative", -2*a*p*z/(1-z*p*p),"on an unchanged actual record",flush=True)


def occupied_clock_fifo(n):
    """Six time slots with genuine exchanges. No free cyclic reindexing."""
    names=list(range(n))
    count=0
    for parity in (1,0):
        for i in range(parity,n-1,2):
            x,y=1<<names[i],1<<names[i+1]
            x^=y
            y^=x
            x^=y
            names[i],names[i+1]=x.bit_length()-1,y.bit_length()-1
            count+=3
    path=[]
    j=0
    while j not in path:
        path.append(j)
        j=names[j]
    need(count==3*(n-1) and j==0 and len(path)==n,"true closed line, no dropped memory")
    need(path==[0]+list(range(2,n,2))+list(reversed(range(1,n,2))),
         "the two rays of the same growing line")
    return names


def occupied_clock_terms(N,change,relative=False):
    """Keep both old cells even when the same word controls both work
    axes. d is decoded by G* and restored by G before its own issuance.
    """
    G=np.array([[a,-p],[p,a]])
    I=np.eye(2)
    X=I[::-1]
    out=[]
    for d0 in (0,1):
        D=G*I[d0]
        for i in (0,1):
            b=1-i
            def wire(x):
                store=product(np.outer(I[x^d0^b],I[x]),G.T)
                flip=d0 if relative else (x^d0)
                verdict=product(X,G.T) if flip else G.T
                return np.kron(store,verdict)
            for x in range(2):
                for y in range(2):
                    gate=product(np.kron(np.diag(I[i]),change[x,y]),N)
                    out.append((gate,D,wire(x),wire(y)))
    return out


def occupied_clock_trace(terms,n,k):
    """Fold the five circulating registers through k returns.
    Keep every path of the full trace, including failed checks.
    """
    from itertools import product as cartesian
    ans=0.
    g=math.gcd(n,k)
    for choice in cartesian(terms,repeat=k):
        v=np.trace(product(*(op[0] for op in choice[::-1])))
        for r in range(g):
            cyc=[choice[(r+i*n)%k] for i in reversed(range(k//g))]
            for u in (1,2,3):
                v*=np.trace(product(*(op[u] for op in cyc)))
        ans+=v
    return ans


def occupied_clock_direct(terms,n,turns):
    """Unfold all n old inputs of an entire register for each history.
    Compare directly to the whole-word contraction, one wire type at a
    time. No restriction to the initially actually populated words.
    """
    names=occupied_clock_fifo(n)
    def full(size,op):
        win=np.kron(op,np.eye(size**(n-1)))
        return win.reshape([size]*n+[-1]).transpose(names+[n]).reshape(len(win),-1)
    full_terms=[(A,full(2,D),full(4,W),full(4,V)) for A,D,W,V in terms]
    def expand(k,u,P,S,T):
        got[k]+=np.trace(u)*np.trace(P)*np.trace(S)*np.trace(T)
        if k<turns:
            for A,R,W,V in full_terms:
                expand(k+1,product(A,u),product(R,P),product(W,S),product(V,T))
    got=np.zeros(turns+1)
    expand(0,np.eye(len(terms[0][0])),np.eye(2**n),np.eye(4**n),np.eye(4**n))
    for k in range(1,turns+1):
        close(got[k],occupied_clock_trace(terms,n,k),
              "unfolded power with all five physical queues",2.e-10)


def occupied_clock_rotation(t):
    return np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])


def occupied_clock_work(d,L,E):
    return np.kron(np.eye(2),np.kron(L,np.kron(E,np.eye(d//8))))


def occupied_clock_stationary(q,extra=0):
    """Compute gradients from the actual unfolded clock, not from the
    singular values. Parameters of the stationary gauges are held fixed
    during the field variation.
    """
    from scipy.optimize import brentq,root
    N,gamma,_=occupied_order_field(q,extra)
    d=len(N)//2
    D=(N[:d,:d]-np.eye(d))/(p*p)
    H,U,sv,V,grad=occupied_clock_data(q)
    I=np.eye(2)
    X,Z=I[::-1],np.diag([1.,-1.])
    J=np.array([[0.,-1.],[1.,0.]])
    def work(v,w):
        return occupied_clock_work(d,v,w)
    def axis(v):
        return v[0]*X+v[1]*Z
    for i in (0,1):
        for j in (0,1):
            close(np.trace(product(work(axis(I[i]),axis(I[j])),D)),H[0,i,j],
                  "Pauli contraction on the actual returned vector")
    S=4*(gamma*gamma-1)
    A=p*p+p**4
    B=p**3
    step=1.e-19
    R=occupied_clock_rotation
    trJ=np.trace(product(work(I,J),D))
    trials=[]
    for e in np.eye(2):
        perturbed=occupied_order_field(np.array(q)+1j*step*e,extra)[0]
        D1=perturbed[:d,:d].imag/(step*p*p)
        trials.append((perturbed,np.trace(product(work(I,J),D1))))
    for mode in ("read","signal","clear"):
        def setup(z):
            if mode=="clear":
                return {(x,y):work(R(x*z[0]),R(y*z[1])) for x in (0,1) for y in (0,1)}
            L,E=axis(R(z[0])[:,0]),axis(R(z[1])[:,0])
            if mode=="read":
                return {(x,y):work(L if x else I,E if y else I) for x in (0,1) for y in (0,1)}
            return {(x,y):work(L if x else I,product(E if x else I,R(z[2]*y)))
                    for x in (0,1) for y in (0,1)}
        def response(z,off=N):
            T=occupied_clock_terms(off,setup(z),mode!="read")
            return occupied_clock_trace(T,17,1)/(a*(2*a)**2)
        def deriv(z):
            return np.array([response(z+1j*step*e).imag/step for e in np.eye(len(z))])
        def check(z,minimum):
            close(deriv(z),0.,"all independent hidden variations",5.e-11)
            eps=1.e-5
            M=np.column_stack([(deriv(z+e*eps)-deriv(z-e*eps))/(2*eps) for e in np.eye(len(z))])
            close(M,M.T,"symmetric contact Hessian",3.e-8)
            eig=np.linalg.eigvalsh(M)
            need(np.min(abs(eig))>.10,"nonsingular joint stationary chart")
            if minimum:
                need(np.min(eig)>0.,"hidden local minimum up to relabelling")
            else:
                need(eig[0]<0,"at least one negative direction")
        def field(z):
            return np.array([response(z,off).imag/step for off,_ in trials])
        if mode=="clear":
            close(response(np.zeros(2)),4*p*(d+p*S),"absolute unshifted price of the clear word")
            close(field(np.zeros(2)),4*p*p*grad[0],"same two actual field coefficients")
            sol=root(deriv,np.zeros(2),tol=1.e-11)
            check(sol.x,False)
            continue
        literal=np.zeros(2+(mode=="signal"))
        value=d+A*S+2*B*H[0,0,0]
        target=grad[1]
        if mode=="signal":
            value=2*p*(d+p*(S+H[0,0,0]))
            target=2*p*p*occupied_clock_data(q,True)[-1][1]
        close(response(literal),value,"first harmonic on the literal contacts")
        close(field(literal),target,"price derivatives on the literal contacts")
        for i in (1,0):
            left=-U[:,i]
            right=V[i]
            z=np.array([math.atan2(*v[::-1]) for v in (left,right)])
            value=d+A*S-2*B*sv[i]
            target=grad[3-i]
            if mode=="signal":
                def scale(t):
                    return math.sqrt(A*A+B*B+2*A*B*math.cos(t))
                def equation(t):
                    return -(d+S-A*sv[i]/scale(t))*math.sin(t)+trJ*math.cos(t)
                t=brentq(equation,math.pi-.5,math.pi+.5,xtol=1.e-15)
                z[1]-=math.atan2(A*math.sin(t),B+A*math.cos(t))
                z=np.append(z,t)
                value=d+A*S+B*((d+S)*math.cos(t)+trJ*math.sin(t))-scale(t)*sv[i]
                ds=np.array([product(left[None,:],h,right[:,None])[0,0] for h in H[1:]])
                target=(A+B*math.cos(t))*grad[0]+scale(t)*ds
                target+=B*math.sin(t)*np.array([t1 for _,t1 in trials])
            close(response(z),value,"optimised first harmonic before taking any limit")
            close(field(z),target,"actual field derivative at frozen controls")
            check(z,i==0)
            if mode=="signal" and not any(q):
                print("True finite stationary weight, d",d,"axis",i,target/target.mean(),flush=True)



def occupied_clock_test():
    occupied_clock_truth()
    occupied_clock_algebra()
    occupied_clock_hidden()
    occupied_clock_bill()
    occupied_clock_rates()
    for n in (3,4,7,24,75):
        occupied_clock_fifo(n)
        for m,extra in ((40,0),(40,2),(124,0),(124,2)):
            # Slot b is the first operation of the first reporting shift.
            L=m+56+extra
            b=m+32+extra
            for k in range(L):
                busy={(k-j)%L for j in range(1,7)}
                need(k not in busy,"no write to the wire being rotated")
                if m+12<=k<b:
                    need(b not in busy and b!=k,"forecast bit available until all contacts finish")
    # Chronological memory identity checked against full powers. n=2
    # is an algebraic check only. n=3 also has nonempty layers throughout.
    Q=occupied_clock_rotation(.32)
    change={(x,y):np.eye(1)*(-1)**(x+y) for x in (0,1) for y in (0,1)}
    for n in (2,3):
        for mode in (False,True):
            occupied_clock_direct(occupied_clock_terms(Q,change,mode),n,3 if n==2 else 2)
    for q in [(0.,0.),(.002,-.003)]:
        occupied_clock_stationary(q)
        occupied_clock_stationary(q,1)
    print("Folded clock moments and unfolded full returns. Two actual line verdicts, two moving work axes, full real Hessian and two field columns.",flush=True)



def occupied_clock_rates():
    """Single forward preparation, real occupation by the first letter,
    the old marker is not prepared in a separate experiment.
    """
    G=np.array([[a,-p],[p,a]])
    I=np.eye(2)
    X,Z=I[::-1],np.diag([1.,-1.])
    v=G[:,0]
    close(product(X,G,X,v[:,None])[:,0],[1.,0.],"actual empty input by the three paid letters")
    close(product(G.T,G,G),G,"sharp frame of the issued environmental bit")
    for q in [(0.,0.),(.001,-.002)]:
        N,gamma,_=occupied_order_field(q)
        _,U,sv,V,_=occupied_clock_data(q)
        d=len(N)//2
        scale=4*p**3*(1-gamma**2)
        def B(i,j):
            return N[d*i:d*(i+1),d*j:d*(j+1)]
        Pi=product(B(1,0).T,B(1,0))/scale
        close(product(Pi,Pi),Pi,"the actual rank two projector")
        # A projector onto an old complete tape is never applied. At
        # the first occupied head the two amplitudes of the first
        # written bit must be added before taking the square.
        proj=np.eye(d)[:,0:1]
        rates=[]
        for t,r in [([1.,0.],[1.,0.]),(-U[:,0],V[0]),(-U[:,1],V[1])]:
            L=t[0]*X+t[1]*Z
            E=r[0]*X+r[1]*Z
            for relative in (False,True):
                responses={(x,y):occupied_clock_work(d,L if x else I,E if (x if relative else y) else I)
                           for x in (0,1) for y in (0,1)}
                rates.append(responses)
        rates.insert(0,{name:np.eye(d) for name in rates[0]})
        # (I-Pi) leakage lower bound for all actions on the two
        # working axes. Compute the actual four singular values.
        u=product(B(1,0),proj)[:,0]/(a*p)
        u=(u+2*proj[:,0]*(1-2*gamma*gamma))/( -2*gamma)
        # (D-I)o=(-2+4*gamma^2)o-2*gamma*u
        close(u@u,1.,"returned unit column")
        out=u.reshape(2,4,d//8)[:,:,1:].transpose(1,0,2).reshape(4,-1)
        need(np.min(np.linalg.svd(out,compute_uv=False))**2>.029,"four independent actual work labels")
        states={}
        for x,y in rates[0]:
            states[x,y]=[]
            for j in range(2):
                v=sum(G[1-i,x]*G[1-i,y]*product(B(j,i),B(i,0),proj) for i in range(2))
                states[x,y].append(product(v,v.T))
        old={key:0. for key in states}
        for k in range(3,34):
            for key in states:
                state=states[key]
                state=[sum(product(B(j,i),state[i],B(j,i).T) for i in range(2)) for j in range(2)]
                states[key]=state
                lower=sum(np.linalg.eigvalsh(S)[-2] for S in state)
                need(lower>old[key]-1.e-12,"the two lower populations cannot decrease")
                old[key]=lower
            if k not in (4,9,33):
                continue
            close(sum(np.trace(x) for pair in states.values() for x in pair),1.,"normalisation on all old names")
            lost=[]
            for table in rates:
                value=diff=0.
                for key,(Y,Z0) in states.items():
                    R=table[key]
                    for j,S in enumerate((Y,Z0)):
                        changed=product(R,S,R.T)
                        value+=np.trace(product(B(1-j,j),changed,B(1-j,j).T))
                        diff+=scale*np.trace(product(np.eye(d)-Pi,changed))
                close(value+diff,scale,"exact loss in the next actual status")
                lost.append(scale-value)
            close(lost[0],0.,"the unchanged execution is not rejected")
            if not any(q):
                need(min(lost[1:])>.00047,"all tilted completions are physically seen at the next comparison")
                print("First occupied record, n",k-1,"rate",scale,"defect",lost,flush=True)


def occupied_clock_bill():
    # Four raw v inputs, the old status and the one pending environmental
    # bit. Validate on every name, including unprepared ones. For sweep
    # layers use the same affine colour transport on every actual wire.
    G=np.array([[a,-p],[p,a]])
    I=np.eye(2)
    X=I[::-1]
    ids=np.arange(256)
    def one(op,i):
        return np.kron(np.kron(np.eye(128>>i),op),np.eye(1<<i))
    bit={v:1<<i for i,v in enumerate("dzlersuv")}
    bills=[]
    for relative,flip in ((False,False),(False,True),(True,False),(True,True)):
        ops=[]
        for target in (4,5,6,7,0):
            ops.extend(one(M,target) for M in (X,G,X))
        ops.append(one(X,1))
        for cmd in occupied_clock_contacts(flip,relative):
            t,c=map(bit.get,cmd)
            ops.append(np.eye(256)[ids^(((ids//c)&1)*t)])
        ops.extend([one(X,1),one(G,0)])
        bills.append(occupied_count(ops))
    need(bills[0]==bills[1] and bills[2]==bills[3],"fixed letter counts, both port calibrations and all names")
    print("Occupied comparison, 32 and 34 layers excluding sweeps and field word",bills[0],bills[2],flush=True)


def occupied_rigid_questions():
    """Construct the three physical R inputs on the old selector.
    Verify the controls literally, then insert them in the ideal N.
    """
    import sympy as sp
    from scipy.linalg import block_diag
    sr=sp.Symbol("a")
    av=sp.sqrt((sp.sqrt(5)-1)/2)
    rel=sr**4+sr**2-1
    def red(x):
        return sp.rem(sp.expand(x),rel,sr)
    c=[1,sr]
    for i in range(6):
        c.append(red(2*sr*c[-1]-c[-2]))
    t=red(sr**12+4*sr**6*c[1]*c[2]*c[3])
    g=red(-sr**12-8*sr**9*c[1]*c[3]*c[4])
    g7=red(-sr**12-8*sr**9*c[1]*c[3]*c[4]*c[7])
    def bound(x,lo,hi):
        # Directed rational evaluation, with no floating powers.
        L=sp.Rational(78615137775742,10**14)
        U=L+sp.Rational(1,10**14)
        need(rel.subs(sr,L)<0<rel.subs(sr,U),"golden root bracket")
        h=k=sp.Integer(0)
        for (e,),z0 in sp.Poly(x,sr).terms():
            h+=z0*((U if z0<0 else L)**e)
            k+=z0*((L if z0<0 else U)**e)
        need(sp.Rational(lo)<h<=k<sp.Rational(hi),"three physical probe angles")
    bound(t,"-.0170","-.0169")
    bound(g,"-.322","-.321")
    bound(g7,"-.043","-.042")
    G=np.array([[a,-p],[p,a]])
    X=np.eye(2)[::-1]
    for reverse in (False,True):
        for extra in ((),(7,)):
            count=3+len(extra)
            m=2**count
            I=np.eye(m)
            ids=np.arange(2*m)
            letters=[]
            vectors=[]
            for shift in range(3):
                ks=list(np.roll([1,3,4],shift))+list(extra)
                parts=[np.linalg.matrix_power(G,k) for k in ks]
                op=np.eye(2*m)
                R0=np.eye(1)
                cost=0
                for i,(k,source) in enumerate(zip(ks,parts)):
                    t0=1<<(count-1-i)
                    cx=np.eye(2*m)[ids^((ids//m)*t0)]
                    raw=np.kron(np.kron(np.eye(m//t0),G),np.eye(t0))
                    op=product(cx,op)
                    for _ in range(k):
                        op=product(raw,op)
                    op=product(cx,op)
                    R0=np.kron(R0,source)
                    cost+=k+2
                close(op,block_diag(R0,R0.T),"literal controlled inverse on the other ruler")
                if reverse:
                    swap=np.kron(X,I)
                    op=product(swap,op,swap)
                    cost+=2
                R=product(np.kron(X@G,I),op,np.kron(G,I))
                eye=np.eye(2*m)
                start=np.kron(G,eye)
                W=product(start.T,block_diag(eye,R),start)
                col=product(W.T,block_diag(-eye,eye),W)[:,0]
                close(col[0],float((g7 if extra else g).subs(sr,av).evalf(40)),"measured overlap")
                v=np.eye(len(col))[:,0]
                D=product(np.eye(len(v))-2*np.outer(v,v),np.eye(len(v))-2*np.outer(col,col))
                zport=np.kron(G,np.eye(len(v)))
                N=product(zport.T,block_diag(np.eye(len(v)),D),zport)
                hit=N[len(v):,0]
                close(hit@hit,4*p**3*(1-col[0]**2),"the same returned status response")
                vectors.append(col)
                letters.append(int(cost+3))
            need(len(set(letters))==1,"no omitted letters in a change of question")
            V=np.stack(vectors)
            overlap=product(V,V.T)
            close(overlap,np.eye(3)+float(t.subs(sr,av).evalf(40))*(1-np.eye(3)),
                  "three full N inputs on each orientation")
            print("One-call tests, reversed",reverse,"literal R lengths",letters,
                  "gamma",V[0,0],"pair",overlap[0,1],flush=True)


def occupied_rigid_span(n,hidden):
    """Exact lower rank on histories actually obtained from one start.
    All matrix identities have algebraic or rational coefficients. Reduce
    at a prime where a and the chosen plane sine have the following images.
    hidden = 0 for the reference, 1 for an isometric hidden mixer outside
    the active plane and 2 for genuine active mixing of all the old names.
    """
    prime=3001
    a=109
    p=a*a%prime
    g,u=2012,338
    need((p*p+p-1)%prime==0 and (g+p**6)%prime==0 and (g*g+u*u-1)%prime==0,
         "algebraic reduction of the golden plane")
    I=lambda d:np.eye(d,dtype=np.int64)
    d=3
    T=4**n
    m=2*d*T
    def mat(x,y):
        return (x@y)%prime
    v=np.array([a,p],dtype=np.int64)
    f=np.kron(v,v)%prime
    F=np.array([g,u,0],dtype=np.int64)
    C=np.diag([-1,1,1])
    D=mat(C,I(3)-2*np.outer(F,F))
    G=np.array([[a,-p],[p,a]],dtype=np.int64)
    H=mat(np.kron(G.T,I(d)),mat(np.kron(I(2)[0:1].T@I(2)[0:1],I(d))+
       np.kron(I(2)[1:2].T@I(2)[1:2],D),np.kron(G,I(d))))
    B=np.kron(G.T,G.T)%prime
    Z=np.arange(m)
    lab=Z//(d*T)
    work=(Z//T)%d
    first=(Z%T)//(T//4)
    last=Z%4
    rest=Z%(T//4)
    reg=(Z//T)*T+4*rest+(first^((1-lab)*3))
    U0=mat(I(m)[:,reg],np.kron(H,np.kron(B,I(T//4))))
    # The columns of this permutation send an input name to reg[name].
    fresh=np.kron(f[:,None],I(T//4))
    J=np.kron(I(2*d),fresh)
    U=U0
    if hidden:
        # A reflection orthogonal to the fresh domain. In variant 1
        # both statuses and all old names can still move on the complement.
        data=np.arange(1,m+1,dtype=np.int64)
        data=(data**2+data*37+11)%prime
        if hidden==1:
            data[work!=2]=0
        data=(data-mat(J,mat(J.T,data)))%prime
        norm=int(data@data%prime)
        need(norm!=0,"nonzero reflecting vector")
        U=(U0-2*pow(norm,-1,prime)*np.outer(mat(U0,data),data))%prime
    need(np.array_equal(mat(U.T,U),I(m)) and np.array_equal(mat(U,J),mat(U0,J)),
         "all columns really unitary and exactly the same fresh operation")
    if hidden:
        need(np.any((U%prime)[np.ix_(lab==0,lab==1)]!=(U0%prime)[np.ix_(lab==0,lab==1)]),
             "literal preservation of the full work was removed")
    available=np.kron(I(2*d)[:,0],f)
    for _ in range(n-1):
        available=np.kron(available,f)%prime
    available=(available%prime)[:,None]
    def branch(words,values):
        out=[]
        for tag in sorted(set(values)):
            proj=words*(values==tag)[:,None]
            mask=np.any(proj,axis=0)
            if np.any(mask):
                out.append(proj[:,mask])
        return np.concatenate(out,axis=1)
    for _ in range(n-1):
        available=branch(mat(U,available),lab*4+last)
    labels=lab*16+4*first+last
    available=branch(mat(U,available),labels)
    basis={}
    rounds=0
    while len(available.T):
        new=[]
        for v in available.T:
            for pivot,b in basis.items():
                if v[pivot]:
                    v=(v-v[pivot]*b)%prime
            if not np.any(v):
                continue
            j=np.flatnonzero(v)[0]
            v=(v*pow(int(v[j]),-1,prime))%prime
            basis[j]=v
            new.append(v)
        rounds+=1
        if not new:
            break
        available=branch(mat(U,np.stack(new).T),labels)
    target=m if hidden==2 else 4*T
    need(len(basis)==target,"exact active-plane span at every old label")
    print("Two ends only, n",n,"mixer",hidden,"actual span",len(basis),
          "ambient",m,"rounds",rounds,flush=True)




def occupied_rigid_test():
    occupied_rigid_questions()
    for n in (1,2,3):
        for hidden in (0,1,2):
            occupied_rigid_span(n,hidden)


def occupied_mark_data(q,p=p,a=a):
    x,y=q
    h=a*p
    # Change the old projected class, while keeping all field calls.
    A=2*p**6-1
    B=4*a*p**4
    nom=-p**6-2*(x+y)
    u0,u1=B*B-a*A*B,B*B+A*B/a
    ctr=-p**6*(A*A-B*B)-4*h*(2*h*p*p*A*A+p*p*A*B*(p*p-p**3))
    alt=ctr-2*(u0*x+u1*y)
    g=-16*4*p*p*nom
    out=[(g,g)]
    for k in (1,-1):
        scale=-16*(p*p+k*p**4)*alt
        out.append((g+scale*u0,g+scale*u1))
    return nom,alt,out


def occupied_mark_slopes(q):
    data=np.array(occupied_mark_data(q)[2])
    return data/data.mean(axis=1)[:,None]


def occupied_mark_C(q):
    """Two distinct calls on separate working factors, with equal
    diagonal entries on the two selected local inputs.
    """
    from scipy.linalg import block_diag
    G=np.array([[a,-p],[p,a]])
    X=np.eye(2)[::-1]
    def rot(s):
        return np.array([[s,-np.sqrt(1-s*s)],[np.sqrt(1-s*s),s]])
    s0,s1=np.asarray(q)/(2*p**5)
    calls=[np.kron(rot(s0),np.eye(2)),np.kron(np.eye(2),rot(s1))]
    Rs=[product(np.kron(G,np.eye(4)),block_diag(T,np.eye(4))) for T in calls]
    R=product(np.kron(X@G,np.eye(8)),block_diag(*Rs),np.kron(G,np.eye(8)))
    W=product(np.kron(G.T,np.eye(16)),block_diag(np.eye(16),R),np.kron(G,np.eye(16)))
    return product(W.T,block_diag(-np.eye(16),np.eye(16)),W)


def occupied_mark_letters():
    """Prepare the second projector in the existing five-bit space.
    The only ideal signs needed here are the two full membership signs.
    """
    G=np.array([[a,-p],[p,a]])
    I=np.eye(32)
    ids=np.arange(32)
    def cx(t,c):
        return I[ids^(t*((ids//c)%2))]
    X=I[ids^8]
    g=np.kron(np.eye(2),np.kron(G,np.eye(8)))
    path=[cx(8,2),X,g,g,X,cx(8,2),g,g,cx(4,8),cx(16,8)]
    back=[cx(16,8),cx(4,8),X,g,g,X,cx(8,2),g,g,cx(8,2)]
    H=product(*path[::-1])
    close(product(*back[::-1]),H.T,"actual paid inverse")
    close(H[:,0],I[:,0],"the old zero is fixed by the marker basis")
    w=H[:,7]
    close(w,(2*p**6-1)*I[:,7]+(4*a*p**4)*I[:,27],"three correlated old flags")
    counts=[]
    for h in (3,1):
        pos=np.arange(128)
        sign=np.diag(1-2*((pos//4==0)|(pos==28+h)))
        ops=[np.kron(A,np.eye(4)) for A in back]+[sign]+[np.kron(A,np.eye(4)) for A in path]
        gate=product(*ops[::-1])
        E=np.kron(np.outer(I[:,0],I[:,0]),np.eye(4))+np.kron(np.outer(w,w),np.diag(np.eye(4)[h]))
        close(gate,np.eye(128)-2*E,"one equal-rank membership sign")
        counts.append(occupied_count(ops+ops))
    need(counts[0]==counts[1],"both old signs on equal time and gross work")
    print("The two enlarged signs in one work port, at ideal diagonal marking cost",counts[0],flush=True)
    return w


def occupied_mark_turn(q,k,w):
    """Each sign selects the old name and one extra direction in a
    nonempty decoded branch, implemented before the final registration.
    k=0 denotes the original registration with no additional marking.
    """
    from scipy.linalg import block_diag
    G=np.array([[a,-p],[p,a]])
    X=np.eye(2)[::-1]
    B=np.kron(G.T,G.T)
    C=occupied_mark_C(q)
    o=np.eye(32)[0]
    P=np.kron(np.outer(o,o),np.eye(4))
    if k:
        P+=np.kron(np.outer(w,w),np.diag(np.eye(4)[k]))
    R=np.kron(C,np.eye(4))
    I=np.eye(len(P))
    Z=I-2*P
    D=product(Z,R,Z,R)
    gt=np.kron(G,I)
    work=product(gt.T,block_diag(I,D),gt)
    reading=block_diag(np.kron(np.eye(32),np.kron(X,X)),I)
    U=product(reading,work,np.kron(np.eye(64),B))
    return U


def occupied_mark_sym():
    """Compute the diagonal entry using both literal orientations
    and certify the change of determinant sign without rounding.
    """
    import sympy as sp
    x,y,h=sp.symbols("x y a")
    k=h*h
    rel=h**4+h**2-1
    def mod(p):
        return sp.rem(sp.expand(p),rel,h)
    def check(p):
        need(mod(p)==0,"exact diagonal identity on both underlying field registers")
    A,B=2*k**6-1,4*h*k**4
    s0,s1=sp.symbols("s0 s1")
    X,Y=2*k**5*s0,2*k**5*s1
    nom,alt,grad=occupied_mark_data((X,Y),k,h)
    small=sp.Matrix([[2*k**2,-k**3*s0+k**2*s1],[-k**2+k**3,-k**2*(s0+s1)]])
    v=sp.Matrix([h*A,-k*B])
    z=sp.Matrix([k*A,h*B])
    d0=-k**3*(v.dot(v)-z.dot(z))-4*h*k*v.dot(small*z)
    check(alt-d0)
    check(A*A+B*B-1)
    # For signs with markers 11 and 01.
    intervals=[("2.0469","2.0470"),("1.5532","1.5533")]
    for l,sign in enumerate((1,-1)):
        val=16*k*k*(nom**2-1)+4*(k*k+sign*k**4)*(alt**2-1)
        for variable,target in zip((s0,s1),grad[l+1]):
            check(val.diff(variable)-2*k**5*target)
        c,d=map(lambda q:mod(q.subs({s0:0,s1:0})),grad[l+1])
        lo,hi=map(sp.Rational,intervals[l])
        for poly in [c+d,2*c-lo*(c+d),hi*(c+d)-2*c]:
            down=sp.Rational(78615137775742328606955858584295,10**32)
            up=down+sp.Rational(1,10**32)
            need(rel.subs(h,down)<0<rel.subs(h,up),"rational enclosure of the primitive letter")
            lower=sum(q*(down if q>0 else up)**e for (e,),q in sp.Poly(poly,h).terms())
            need(lower>0,"positive gain, disjoint intervals for the field weights")




def occupied_mark_test():
    occupied_mark_sym()
    w=occupied_mark_letters()
    o=np.eye(32)[0]
    G=np.array([[a,-p],[p,a]])
    f=np.kron(G[:,0],G[:,0])
    fresh=np.kron(np.eye(64),f[:,None])
    qs=[np.array([0.,0.]),np.array([.002,-.003]),np.array([.003,-.003])]
    cs=[occupied_mark_C(q) for q in qs]
    space=np.stack([o]+[np.einsum('ij,j->i',C,o) for C in cs],axis=1)
    other=np.stack([w]+[np.einsum('ij,j->i',C,w) for C in cs],axis=1)
    close(product(space.T,other),0.,"common orthogonal supports across settings")
    K=np.kron(np.kron(np.eye(2),space),np.eye(4))
    ref=[occupied_mark_turn(q,0,w) for q in qs]
    for idx,k in enumerate((0,3,1)):
        turns=[]
        for i,q in enumerate(qs):
            U=occupied_mark_turn(q,k,w)
            turns.append(U)
            close(product(U.T,U),np.eye(len(U)),"actual return unitarity")
            close(product(U-ref[i],fresh),0.,"all fresh work columns identical")
            close(product(U-ref[i],K),0.,"all old inputs on the entire reachable span")
            gamma,alt,grad=occupied_mark_data(q)
            close(np.diag(product(np.stack([o,w]),cs[i],np.stack([o,w]).T)),[gamma,alt],
                  "the two active planes of the same C")
            first=4*p*(len(o)+p*4*(gamma**2-1))
            if k:
                first+=4*(p*p+(1 if k==3 else -1)*p**4)*(alt**2-1)
                need(np.linalg.norm(U-ref[i])>1,"the full operators must actually differ")
            close(np.trace(U),first,"absolute first trace including untouched columns")
            for e,t in zip(np.eye(2),grad[idx]):
                D=occupied_mark_turn(q+1j*1.e-20*e,k,w).imag/1.e-20
                close(np.trace(D),t,"both derivatives from the full differentiable clock")
        r=int(np.linalg.matrix_rank(turns[0]-turns[1],tol=1.e-12))
        need(r==8+(2 if k else 0),"switch exhausts the true rank budget")
        print("Full return, visible late histories unchanged, extra decoded name",k,
              "switch rank",r,"unscaled derivative",occupied_mark_data(qs[0])[-1][idx],flush=True)
        if k:
            need(abs(np.trace(turns[0]-turns[2]))>1.e-3,
                 "the sum of the two field reports has not changed")


def main():
    paid()
    coef = book_clock()
    weights = scaled_weights(scene.HORIZON, p, scene.c0)
    info = scene.lattice()
    state, gradient = scene.fixture()
    time = 1.21
    need(scene.independent_euler(time) < 1.e-12, "independent Einstein and matter equations")
    exact_paper_writer()
    paper_test()
    paper_variations()
    paper_edges()
    short_test()
    old_history_test()
    isospectral_test()
    increasing_test()
    relay_test()
    effects_test()
    slot_test()
    physical_orthogonal()
    twin_test()
    occupied_ordinary_test()
    occupied_hostile()
    occupied_contact_test()
    occupied_intermediate()
    occupied_return_test()
    occupied_status_test()
    occupied_stationary_test()
    occupied_checked_all()
    occupied_tower_test()
    occupied_sector_test()
    occupied_order_test()
    occupied_role_all()
    occupied_record_test()
    occupied_record_field_test()
    occupied_clock_test()
    occupied_rigid_test()
    occupied_mark_test()
    twin_extra()
    old_difference_test()
    single_invocation_test()
    genuine_two_field_test()
    gold_full_test()
    single_agreement_test()
    three_mass_check()
    paid_report_quotient()
    compatible_readout_test()
    absolute_golden_test()
    read_absolute_eight()
    old_full_name_probe(np.zeros(2),thermal_coefficients(96)[0],report=True)
    reuse_gap()
    nospare_test()
    schedule_test()
    delayed_test()
    retained_test()
    paired_test()
    reflected_test()
    orbit_test()
    extra_test()
    paid_test()
    reading_test()
    tower_test()
    twin_field_test(state,gradient,info,weights,coef)
    twin_field_test(state,gradient,info,weights,coef,compatible=True)
    paper_field_tests(state, gradient, info, weights, coef)
    exchanged_field_test(state, gradient, info, weights, coef)
    no_spare_lift(info,weights,coef)
    for response in (None,False,True,"retained","order","record","moving","transmit","marked"):
        occupied_field_test(state,gradient,info,weights,coef,response)
    slot_field_test(info,weights,coef)


if __name__ == "__main__":
    main()
