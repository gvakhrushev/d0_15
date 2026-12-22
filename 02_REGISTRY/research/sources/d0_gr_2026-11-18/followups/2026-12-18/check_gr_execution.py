"""One finite D0 -> GR execution, including negative controls.

The field word is contracted using the original ordered scene calculation.
For explicit clock matrices we use the invariance of the two moving eigenvalues
under orthogonal changes of the two head bases. No full circuit synthesis
or physical precision budget is inferred from that first calculation.
The second calculation uses occupied old receipts and exact integer
thresholds under one actual correction in either direction.
"""
from collections import Counter
from functools import lru_cache
from itertools import permutations, product as tuples
from math import prod
from pathlib import Path
import math
import sys

import numpy as np
from scipy.linalg import det

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-17"))
import check_q8_source as scene
import check_q8_exchange as issued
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


def missing(corners, lost):
    """The two completions from the surviving three locations, in the old order."""
    a0, c, d, _ = (corners[i ^ lost ^ 3] for i in range(4))
    inv = a0 if abs(a0) == 1 else -a0
    return (issued.mul(issued.mul(c, inv), d), issued.mul(issued.mul(d, inv), c))


def lost_place(u, v):
    """The signed difference of all equality answers. No query is preferred."""
    need(u == v or u == -v, "not a loss within one old class")
    return 0 if u == v else u


def late_marker_table():
    """Read both old addresses, without imposing the sign of an exchange."""
    letters = issued.LETTERS
    out = {}
    for memory in ("XXX", "ZZZ"):
        U = issued.matrix(memory)
        lookup = {val: key for key, val in U.items()}
        for r, t in tuples(letters, repeat=2):
            step = issued.comp(U[r], U[t])
            for i in range(4):
                early = issued.comp(step, U[i, 1])
                late = issued.comp(U[i, 1], step)
                key = r, t, i
                if early == late:
                    result = None
                else:
                    j, sign = lookup[early]
                    need(late == U[j, -sign], "both old names")
                    result = j, sign
                need(out.setdefault(key, result) == result, "two registers disagree")
    routes = issued.routes(6)
    need(routes[6, "++"] == 11*13*(11+13), "multiplicity on the actual scene")
    need(not any(level < 6 and word.count("+") > 1 for level, word in routes),
         "earlier two crossings")
    return out


def all_claims(d, e):
    # For either old sense b, the unique admissible corrected sense keeps
    # the result of the old comparison on the new reading.
    changed = 0
    for c in (0, *issued.OCTET):
        for b in (False, True):
            new = [u for u in (False, True) if (b == (c == d)) == (u == (c == e))]
            need(new == [b ^ (c == d) ^ (c == e)], "old assertion carried on either answer")
            changed += int(new[0] != b)
    return changed//2  # b multiplicity enters in the physical gain.


def literal_retention():
    states = (0, *issued.OCTET)
    count = {(d, e): all_claims(d, e) for d, e in tuples(states, repeat=2)}
    need(all(n == 2*(d != e) for (d, e), n in count.items()), "actual admissions")
    # No extra comparison function, all candidate answers and all fourth roles.
    for i in range(4):
        census = Counter()
        for x in tuples(issued.OCTET, repeat=4):
            r = lost_place(*missing(x, i))
            q = [issued.Q.index(abs(t)) for t in x]
            sign = 0 if len(set(q)) < 4 else prod(1 if t > 0 else -1 for t in x)
            for k in range(4):
                sign *= (-1)**sum(t < q[k] for t in q[k+1:])
            need(count[-x[i], r] - count[x[i], r] == 2*sign, "oriented loss")
            census[count[x[i], r], count[0, r]] += 1
        need(census == {(2, 0): 2560, (2, 2): 1344, (0, 2): 192}, "all old inputs")
    print("two deliveries, all old addresses", count[0, 0], count[-1, 1], dict(census))
    markers = late_marker_table()
    for ((r, s), (t, u), i), val in markers.items():
        expect = None
        if r != t and i in (r, t):
            expect = (t, s*u) if i == r else (r, -s*u)
        need(val == expect, "old signs in both orders, including repetitions")
    return markers


def count_unreduced():
    """Independent sum over submitted signs and the complete register of claims."""
    L = 16
    M = np.array([[2*(1+3*r-2*s)+(2 if r == s else 0) for s in range(4)] for r in range(4)],
                 dtype=object)
    M[3, 0] = 12
    M[3, 1] = -14
    M[2, 0] = 8
    # Count every integer threshold of either orientation, not just a mean.
    for k in range(-L+2, L-1):
        born = [1 if 2*i-L+1 <= k else -1 for i in range(L)]
        need(sum(born) == 2*((k+1)//2), "half thresholds and ties")

    def det4(matrix):
        value = 0
        for order in permutations(range(4)):
            inv = sum(i > j for k, i in enumerate(order) for j in order[k+1:])
            value += (-1)**inv*prod(matrix[row, col] for col, row in enumerate(order))
        return value
    expected = det4(M)
    need(expected != 0 and max(abs(v) for v in M.flat) < L, "nontrivial census")
    by_sign = {(d, e): all_claims(d, e) for d, e in tuples((0, *issued.OCTET), repeat=2)}

    def weight(j, g):
        return (L+(1 if g > 0 else -1)*M[issued.Q.index(abs(g)), j])//2

    for lost in range(4):
        old = Counter()
        total = 0
        for x in tuples(issued.OCTET, repeat=4):
            paid = prod(weight(j, g) for j, g in enumerate(x))
            e = lost_place(*missing(x, lost))
            total += paid
            for turn in (-1, 0, 1):
                old[turn] += paid*by_sign[turn*x[lost], e]
        need(total == (4*L)**4 and old[0] == 192*L**4, "no change")
        for turn in (-1, 1):
            need(old[turn] == 488*L**4-turn*expected, "four measured counts")
    print("signed submissions", total, dict(old), expected)


def actual_orders():
    """Orders, rather than an initial content, change the old central sign."""
    center = tuple(issued.NAMES.index((a0, -g)) for a0, g in issued.NAMES)
    for profile in ("XXX", "ZZZ"):
        U = issued.matrix(profile)
        for (r, s), (t, u) in tuples(issued.LETTERS, repeat=2):
            if r == t:
                continue
            x, y, inv, back = U[r, s], U[t, u], U[r, -s], U[t, -u]
            for word, want in (((x, inv, y, back), issued.I), ((x, y, inv, back), center)):
                now = issued.I
                for g in word:
                    now = issued.comp(g, now)
                need(now == want, "same letters and displacements on all occupied names")

    # Change only the order of the connections, keeping the same four
    # old devices. All starts and every intermediate filling are live.
    words = np.indices((16,)*4).reshape(4, -1).T
    for profile in ("XXX", "ZZZ"):
        U = issued.matrix(profile)
        ports = np.array([U[0, 1], U[0, -1], U[2, 1], U[2, -1]])
        reached = ports[np.arange(4), words]
        for order, same in (((0, 1, 2, 3), 16), ((0, 2, 1, 3), 0)):
            successor = np.empty(4, dtype=int)
            successor[list(order)] = np.roll(order, -1)
            delivered = np.empty_like(words)
            delivered[:, successor] = reached
            need(np.count_nonzero(np.all(words == delivered, axis=1)) == same,
                 "the permutation of occupied cells changes the measured response")

    # Changing either internal coding conjugates the lap, even for noncommuting maps.
    h = np.arange(4)
    perm = np.array(list(permutations(h)))
    for q, r in tuples(range(2), repeat=2):
        for u, v in tuples(perm, repeat=2):
            first, second, third = u[h ^ q], v[np.argsort(u) ^ r], np.argsort(v)
            final = third[second[first]]
            need(np.array_equal(final, h ^ q ^ r), "actual verdict and every old name")

    # Every offered displacement and every starting value of the bit are present.
    states = (0, *issued.OCTET)
    width = range(16)
    trials = np.arange(16)
    z0 = trials[None, :, None, None]
    guess = trials[:, None, None, None]
    sense = np.arange(2)[None, None, None, :]
    c = np.arange(9)[None, None, :, None]
    blind, truthful, hidden = set(), [], set()
    for tau in width:
        z1 = z0 ^ tau ^ guess
        claimed = sense ^ (c == guess % 9) ^ (c == 0)
        blind.add(int(np.sum((z1 == 0) & (claimed == sense))))
        truthful.append(int(np.sum((z1 == z0) & (claimed == sense))))
        for first, second in tuples(range(9), repeat=2):
            # Changing the result on an incorrect claim cannot affect the price.
            d, e = (first+guess-tau) % 9, (second+3*(guess-tau)) % 9
            q, r = c == d, c == e
            z1, end = z0 ^ tau ^ guess, sense ^ q ^ r
            expected = len(width)*2*(9-all_claims(states[first], states[second]))
            for echo in (end, end ^ (guess != tau)):
                actual = np.sum((z1 == z0) & (echo == sense))
                need(actual == expected, "one use of the old measurement")
    need(len(blind) == 1 and len(set(truthful)) == 2, "the old origin cannot be dropped")
    for tau in width:
        hidden.add(sum(truthful[tau ^ j] for j in width))
        failed = sum((z ^ tau ^ j ^ tau) != z for j, z in tuples(width, repeat=2))
        need(failed == 240, "hidden programmer fails the old challenge even for true version")
    need(len(hidden) == 1, "control over all old order bits would erase the source")


def complete_birth(local, turn, past=None, alternate=None):
    """Append a whole issue. Only the current last exchange closes the clock."""
    from scipy import sparse as sp
    alphabet = 4
    length = 2*len(local)
    size = alphabet**len(local)
    records = size**2
    m = records.bit_length()-1
    ticks = m+length+2
    states = np.arange(records)
    history = (states[:, None] >> np.arange(m-1, -1, -1)) & 1
    costs = m+np.sum(history, axis=1)
    old = past["g"].shape[0]-1 if past is not None else 1
    # Entire alphabet including AA, BB. AB and BA carry the assertion.
    x, y = np.unravel_index(states, (size, size))
    xs = np.array(list(tuples(range(4), repeat=len(local))))
    ident = sp.eye(records, format="csr")
    mu = p**costs

    def step(commands, changed):
        updated = np.column_stack([g[xs[:, i]] for i, g in enumerate(commands)])
        shift = np.ravel_multi_index(np.roll(updated, 1, axis=1).T, (alphabet,)*len(local))
        recovered = np.arange(alphabet)
        for g in commands:
            recovered = g[recovered]
        need(np.array_equal(recovered, [0, 1+changed, 2-changed, 3]), "only old correction")
        dest = size*shift[x]+y
        exponent = 2*costs-costs-costs[dest]
        need(np.all(exponent == 0), "no unpaid permutation of unequal-depth records")
        move = sp.csr_matrix((p**(exponent*.5), (dest, states)), shape=ident.shape)
        need((move.T @ move-ident).nnz == 0, "complete clockwise work")
        close(mu[dest], mu, "both complete names retain their prices")
        return move

    blocks = [step(local, turn)]*old
    turns = [turn]*old
    if alternate is not None:
        # A genuine independent alteration on just one old address.
        index, commands, changed = alternate
        blocks[index], turns[index] = step(commands, changed), changed
    movement = sp.block_diag(blocks, format="csr")
    close(mu.sum(), 1., "occupied Kraft code")
    # The first A recorded a completed answer which still has to be delivered.
    # B started the longer queue. Both remain in the same absolute comparison.
    mix = np.r_[p, p*p*mu]
    close(mix.sum(), 1., "one first answer")
    excess = np.r_[1., p*p*np.ones(records)]
    altered = mix*excess/(mix @ excess)
    need(abs(altered[0]-mix[0]) > .05, "one extra work unit is detectable")
    close(altered[1:]/sum(altered[1:]), mu, "conditioning on the queue loses scale")
    # A compensating shortening on a single address overfills that cut.
    damaged = mix.copy()
    damaged[-1] /= p
    need(damaged.sum() > 1., "one shorter code does not fit")
    urgent = sp.eye(1, format="csr")

    def with_receipt(matrix):
        return sp.block_diag((urgent, matrix), format="csr")

    def err(matrix):
        return np.max(np.abs(matrix.data), initial=0.)

    # Real, increasing dimensions. The held preliminary answer travels at
    # every stage. It is present in all of the following operators.
    transfer, cuts, rows = [], [], []

    def on_old(matrix):
        return sp.kron(sp.eye(old, format="csr"), matrix, format="csr")

    for r in range(m+1):
        ids = states[:2**r]
        index = states >> (m-r)
        c = r + history[:, :r].sum(axis=1)
        V = sp.csr_matrix((p**((costs-c)*.5), (states, index)), shape=(records, len(ids)))
        close(err(V.T @ V-sp.eye(len(ids))), 0., "all old prefixes")
        if not r:
            cuts.append(sp.eye(old+1, format="csr"))
            back = with_receipt(on_old(V.T))
            if past is None:
                rows.append(back)
            else:
                # In the forward direction the old exchange is an ordinary
                # handoff. In the passive frame use its actual inverse.
                rows.extend((past["R"] @ past["g"].T @ back, sp.csr_matrix(back.shape)))
        else:
            short = r-1+history[::2**(m-r), :r-1].sum(axis=1)
            long = c[::2**(m-r)]
            W = sp.csr_matrix((p**(long-short), (ids, ids//2)), shape=(len(ids), len(ids)//2))
            T = sp.csr_matrix((p**((2*long-short-long)*.5), (ids, ids//2)), shape=W.shape)
            close(W.toarray().sum(axis=0), 1., "raw price at every old address")
            close(err(V @ T-previous), 0., "birth and passive inclusion")
            # Weights distributed to the final names. Normalized column
            # power on this edge must be relative to its recorded split.
            rf = p**(long[index]+costs-c)
            sf = p**(short[index]+costs-(r-1+history[:, :r-1].sum(axis=1)))
            close(rf, mu, "gross codes at changing width")
            close(sf, mu, "old code at changing width")
            cuts.append(with_receipt(on_old(sp.diags(1-ids % 2, format="csr"))))
            transfer.append(with_receipt(on_old(T)))
            detail = (sp.eye(len(ids), format="csr")-T @ T.T) @ V.T
            rows.append(sp.block_diag((sp.csr_matrix((1, 1)), on_old(detail)), format="csr"))
        previous = V

    # Actual handoff to the two issuers. No conditional branch discarded.
    unit = with_receipt(on_old(ident))
    same = with_receipt(on_old(sp.diags((x == y).astype(int), format="csr")))
    cuts += [unit]+[same]*(length-1)+[unit]
    # The second line checks the actual inverse including hidden failure names.
    forward = with_receipt(movement)
    transfer += [unit]+[forward]*len(local)+[forward.T]*len(local)
    need(len(cuts) == ticks and len(transfer)+1 == ticks, "one ledger")
    # Last address exchange and incidence identifications (G1)-(G6).
    swap = sp.csr_matrix((np.ones(records), (size*y+x, states)), shape=ident.shape)
    handoff = with_receipt(on_old(swap))
    R = sp.vstack(rows+[sp.csr_matrix(unit.shape)]*(length+1), format="csr")
    gauges = [sp.eye(cut.shape[0], format="csr") for cut in cuts[:m+1]]
    gauges.extend(forward**min(k, length-k) for k in range(length+1))
    if past is None:
        before, neutral = [sp.csr_matrix((2, 0))], [sp.csr_matrix((2, 0))]
    else:
        ticks += past["ticks"]
        cuts.insert(0, past["P"])
        gauges.insert(0, past["gauge"])
        before, neutral = [past["S"], past["g"]], [past["bare"], past["g"]]
    P = sp.block_diag(cuts, format="csr")
    full = sp.eye(P.shape[0], format="csr")
    Q = full-P
    S = sp.block_diag([*before, *transfer], format="csr")
    bare = sp.block_diag([*neutral, *transfer[:m+1], *([unit]*length)], format="csr")
    closing = R @ handoff
    U = sp.hstack([S, closing], format="csr")
    U0 = sp.hstack([bare, closing], format="csr")
    G = sp.block_diag(gauges, format="csr")
    close(err(G @ U0-U @ G), 0., "field-independent heat on the same clock")
    need(U.shape == full.shape, "no lost columns")
    # Row Gram avoids the large dense intermediate at the last full issue.
    close(err(U @ U.T-full), 0., "unitary including earlier records")
    leave = Q @ U @ P
    if past is None:
        close(err(U.T @ U-full), 0., "whole update is an isometry")
        front = P @ U @ P
        F = leave.T @ leave
        close(err(F+front.T @ front-P), 0., "actual D0 identity")
        damaged = U @ (P+p*Q)
        close(err((Q @ damaged @ P).T @ (Q @ damaged @ P)-F), 0., "only paid inputs enter")
        need(err(damaged.T @ damaged-full) > .5, "hidden loss fails full delivery")
    # The old and new growth details overlap on the same delayed outputs.
    gram = leave @ leave.T
    delay = Q @ U @ Q
    close(err(gram+delay @ delay.T-Q), 0., "all exits from delayed transfers alone")
    if past is None:
        # Change the last completion only. Interchange orthogonal
        # records by a non-monomial rotation, keeping the first A.
        mix = sp.block_diag((urgent, np.array([[.6, -.8], [.8, .6]]),
                             sp.eye(records-2, format="csr")), format="csr")
        other = sp.hstack([S, closing @ mix], format="csr")
        alternative = Q @ other @ P
        close(err(other @ other.T-full), 0., "another full completion")
        close(err(alternative @ alternative.T-gram), 0., "same feedback spectrum")
        need(err(alternative-leave) > .1, "genuinely different final handoff")
        neutral_alt = sp.hstack([bare, closing @ mix], format="csr")
        close(err(G @ neutral_alt-other @ G), 0., "heat still conjugates with fixed completion")
    values = gram.diagonal()
    close(err(gram-sp.diags(values)), 0., "old and terminal details together")
    ones = old*(records//2+records-size)+(length-2)*sum(size-(4-2*v) for v in turns)
    middle = old*(records//2-1)
    if past is not None:
        ones += past["ones"]
        middle += past["middle"]
    close(values.sum()/old, (ones+middle*p)/old, "all spectral weights")
    need(np.sum(abs(values-1) < 1.e-11) == ones and np.sum(abs(values-p) < 1.e-11) == middle,
         "all exits with the growth correction")
    need(np.sum(abs(values) > 1.e-11) == ones+middle, "no missing modes")
    need((delay**ticks).nnz == 0, "all delayed names are reached")
    return dict(ones=ones, middle=middle, g=handoff, P=P, R=R, S=S, bare=bare,
                ticks=ticks, gauge=G, size=full.shape[0])


def actual_birth():
    one, exchange = np.arange(4), np.array([0, 2, 1, 3])
    table = {}
    for q, r in tuples(range(2), repeat=2):
        schedule = [[one, exchange][q], [one, exchange][r]]
        clock = complete_birth(schedule, q ^ r)
        table[q, r] = clock['ones']
        if (q, r) == (1, 0):
            first = clock
    for d, e in tuples((0, *issued.OCTET), repeat=2):
        charged = sum(table[int(c == d), int(c == e)] for c in (0, *issued.OCTET))
        need(charged == 9*table[0, 0]+4*all_claims(d, e), "density with all claims")
    print("old receipt, occupied states, partial and full exits", clock['size'], clock['middle'], table)
    two = complete_birth([one, one], 0, first, (11, [one, exchange], 1))
    need(two['middle'] == 257*clock['middle'], "old and new partial exits")
    need(two['ones'] == table[1, 0]+255*table[0, 0]+table[0, 1], "independent past slots")
    print("two successive issues", two['size'], two['middle'], two['ones'])
    return table[0, 1]-table[0, 0]


@lru_cache(4096)
def adjugate4(entries):
    m = np.array(entries, dtype=object).reshape(4, 4)
    # Use unbounded integers all the way from the retained counts to the final rank.
    def minor(i, j):
        rows = [k for k in range(4) if k != i]
        cols = [k for k in range(4) if k != j]
        x, y, w = [[m[k, l] for l in cols] for k in rows]
        return (-1)**(i+j) * (
            x[0]*(y[1]*w[2]-y[2]*w[1]) - x[1]*(y[0]*w[2]-y[2]*w[0])
            + x[2]*(y[0]*w[1]-y[1]*w[0]))
    adj = np.array([[minor(i, j) for i in range(4)] for j in range(4)], dtype=object)
    det_m = sum(m[0, j]*adj[j, 0] for j in range(4))
    need(det_m > 0 and np.array_equal(m @ adj, np.eye(4, dtype=object)*det_m),
         "oriented independent frame")
    return adj, det_m


def move(site, axis, length):
    return tuple(x + length*(k == axis) for k, x in enumerate(site))


def issued_source(n, sample, markers, together=None):
    """One real lattice. The 48 link readings are on the four positive outgoing links.
    Perturb *one* original binary receipt in either direction, before any re-reading.
    """
    origin = (0,)*4
    m, scale = n**6, n**12
    axes = range(4)
    identity = np.eye(4, dtype=object)
    eta = np.diag([1, -1, -1, -1]).astype(object)
    bases = np.array(scene.old.bases, dtype=int).astype(object)
    zero = np.zeros((5, 5), dtype=object)

    @lru_cache(None)
    def base(x):
        point = sample(np.array(x, dtype=float)[None, :]/(2*n))[0].copy()
        point[16:64] /= n
        point[64:66] = scene.old.odds(point[64:66])
        return tuple(round(float(v)*m) for v in point)

    central = {}

    def experiment(k, inc):
        node = k not in range(16, 64)
        direction = None if node else ((k-16)//6) % 4
        site = origin if node else move(origin, direction, 1)

        @lru_cache(None)
        def old(x):
            values = list(base(x))
            if k is None:
                if x in together:
                    values = [v+inc*int(w) for v, w in zip(values, together[x])]
            elif x == site:
                values[k] += inc
            return np.array(values, dtype=object)

        @lru_cache(None)
        def frame(x):
            E = old(x)[:16].reshape(4, 4)
            b, D = adjugate4(tuple(E.flat))
            return E, b, D

        @lru_cache(None)
        def edge(x, r, s, A):
            y = move(x, r, 2*s)
            first = 16+24*A+6*r
            coeff = old(move(x, r, s))[first:first+6]
            omega = sum((v*B for v, B in zip(coeff, bases)), start=np.zeros((4, 4), dtype=object))
            a0, a1 = old(x)[64+A], old(y)[64+A]
            adj, den = adjugate4(tuple((2*m*identity-s*omega).flat))
            N = a1*(adj @ (2*m*identity+s*omega))
            D = a0*den
            g = zero.copy()
            g[:4, :4] = (2*n*m)*N
            g[:4, 4] = s*(D*frame(x)[0][:, r]+N @ frame(y)[0][:, r])
            g[4, 4] = 2*n*m*D
            return g, y

        def term(x, r, s, t, u, A):
            key = x, r, s, t, u, A
            if not inc and key in central:
                return central[key]
            E, b, D = frame(x)
            y = old(x)[66+4*A:70+4*A]
            inlet = np.vstack([m*eta @ b.T, y @ b.T])
            v = x
            g = np.eye(5, dtype=object)
            for j, o in ((r, s), (t, u), (r, -s), (t, -u)):
                a0, v = edge(v, j, o, A)
                g = g @ a0
            need(v == x, "return to the same address")
            top = g[:4] @ inlet
            den = D*g[4, 4]
            # Fixed half-up threshold, applied to the positive name first.
            column = (2*scale*top+den)//(2*den)
            need(max(abs(v) for v in column.flat) < 8*scale, "threshold reserve")
            gain = 0
            for i in (r, t):
                j, sign = markers[(r, s), (t, u), i]
                gain += sign*(b[i] @ column[:, j])
            if not inc:
                central[key] = gain
            return gain

        # Exactly the bases whose two orders can change under this one correction.
        total = 0
        for r, t in scene.old.ordered:
            if not node and direction not in (r, t):
                continue
            for s, u in tuples((-1, 1), repeat=2):
                if node:
                    starts = [move(move(origin, r, -2*s*a0), t, -2*u*a1)
                              for a0, a1 in tuples((0, 1), repeat=2)]
                elif direction == r:
                    starts = [move(move(origin, r, 1-s), t, -2*u*c) for c in (0, 1)]
                else:
                    starts = [move(move(origin, t, 1-u), r, -2*s*c) for c in (0, 1)]
                sectors = (0, 1) if k is None or k < 16 else ((k-16)//24,) if k < 64 else (k-64,) if k < 66 else ((k-66)//4,)
                for x, A in tuples(starts, sectors):
                    total += term(x, r, s, t, u, A)
        # Minus the variable part of the number of entries in the archive.
        return 2*(2*scale//m)**3*total

    den = 32*(2*scale)**4
    if together is not None:
        # The union of the supports is precisely the loops through the
        # origin. Each affected incoming or outgoing link meets that node.
        return (experiment(None, 1)-experiment(None, 0))*n**5/den
    result = []
    for k in range(74):
        centre = experiment(k, 0)
        # Two actual different sign corrections. The common part of J,
        # j(1), all physical copies and the l-station multiplicity cancel
        # against the full gain before converting the rational to a float.
        result.append([(experiment(k, i)-centre)*i*m*n*n/den for i in (-1, 1)])
    return np.array(result)


def off_shell_stress(exponent):
    """Independent Einstein tensor and two wave operators, on and off flat
    geometry. No use of the affine source or its 74-variable gradient."""
    P = scene.P
    eta = np.diag([1., -1., -1., -1.])
    time = 1.21
    base = np.array([.203, -.112])
    slope = np.array([.213, -.176])
    wave = np.array([[-.19, .13, -.07], [.08, .09, .11]])
    hess = np.array([np.diag([.18, -.13, .14]), np.diag([-.11, .12, -.10])])
    i, j = np.triu_indices(4, 1)

    def sample(pts):
        state = np.zeros((len(pts), 74))
        for row, x in enumerate(pts):
            point = P @ x
            t, y = time+point[0], point[1:]
            scale = t**exponent
            frame = np.diag([1., scale, scale, scale]) @ P
            gi = np.linalg.inv(frame.T @ eta @ frame)
            state[row, :16] = frame.reshape(-1)
            for b in (0, 1):
                phi = base[b]+slope[b]*math.log(t/time)+y @ wave[b]+.5*y @ hess[b] @ y
                u = P.T @ np.r_[slope[b]/t, wave[b]+hess[b] @ y]
                v = frame @ gi @ u
                state[row, 64+b] = a*np.tanh(phi/4)
                state[row, 66+4*b:70+4*b] = 4*v
                for r in range(4):
                    k = 16+24*b+6*r
                    axis = frame[:, r]
                    C = (np.outer(axis, v)-np.outer(v, axis)) @ eta
                    state[row, k:k+6] = (eta @ C)[i, j]
                    state[row, k:k+3] += exponent*scale/t*P[1:, r]
        return state

    # Direct variation of EH/2 - 3 sum |dPhi|^2/2 after the internal equations.
    # The 24 connection rows vanish by zero torsion at the section centre.
    scale = time**exponent
    frame = np.diag([1., scale, scale, scale]) @ P
    metric = frame.T @ eta @ frame
    gi = np.linalg.inv(metric)
    spatial = exponent*(2-3*exponent)*scale**2
    einstein = P.T @ np.diag([3*exponent**2]+[spatial]*3) @ P/time**2
    area = np.linalg.det(frame)
    expected = np.zeros(74)
    rhs = np.zeros((4, 4))
    for b in (0, 1):
        w = P.T @ np.r_[slope[b]/time, wave[b]]
        rhs += 1.5*(2*np.outer(w, w)-metric*(w @ gi @ w))
        box = slope[b]*(3*exponent-1)/time**2-np.trace(hess[b])/scale**2
        expected[64+b] = 3*area*box/np.exp(base[b])
    expected[:16] = (-area*eta @ frame @ gi @ (einstein-rhs) @ gi).reshape(-1)
    need(np.all(abs(expected[np.r_[:16, 64:66]]) > 1.e-5), "18 independent field rows")
    return sample, expected


def lifted_price(markers):
    """One simultaneous physical change. The independent target is the
    Palatini variation with free constant connection and nonzero torsion."""
    frame = scene.fixture()[0][:16].reshape(4, 4)
    eta = np.diag([1., -1., -1., -1.])
    gi = np.linalg.inv(frame.T @ eta @ frame)
    b = np.linalg.inv(frame)
    area = np.linalg.det(frame)
    co = .17*np.cos(np.arange(24)+.3).reshape(4, 6)
    generators = scene.old.bases
    omega = np.einsum("ik,kab->iab", co, generators)
    phi = np.array([.21, -.13])
    slope = np.array([[.16, .12, -.17, .11], [.09, -.18, .14, -.21]])
    hess = np.array([np.diag([.17, -.13, .07, -.1]), np.diag([-.14, .13, .09, -.03])])
    pairs = np.triu_indices(4, 1)

    def compare(e, y):
        # C_e(v_a), v_a = -g e^-1 y_a / 4, in the six old link coordinates.
        z0 = -y/4
        c = [eta @ (np.outer(col, z0)-np.outer(z0, col)) @ eta for col in e.T]
        return np.array([mat[pairs] for mat in c])

    def sample(pts):
        answers = []
        for x in pts:
            raw = np.zeros(74)
            raw[:16] = frame.ravel()
            for j in range(2):
                f = phi[j]+slope[j] @ x+.5*x @ hess[j] @ x
                raw[64+j] = a*np.tanh(f/4)
                y = 4*frame @ gi @ (slope[j]+hess[j] @ x)
                raw[66+4*j:70+4*j] = y
                raw[16+24*j:40+24*j] = (co-compare(frame, y)).ravel()
            answers.append(raw)
        return np.array(answers)

    def bracket(u, v):
        return u @ v-v @ u

    def target(direction):
        de = direction[:16].reshape(4, 4)
        dc = np.einsum("ik,kab->iab", direction[16:40].reshape(4, 6), generators)
        db = -b @ de @ b
        # Frame and connection are constant. All derivative terms in the
        # variation of curvature integrate away, leaving their commutators.
        value, change = 0., 0.
        for r, t in scene.old.ordered:
            rt = bracket(omega[r], omega[t]) @ eta
            drt = (bracket(dc[r], omega[t])+bracket(omega[r], dc[t])) @ eta
            value += .5*b[r] @ rt @ b[t]
            change += .5*((db[r] @ rt+b[r] @ drt) @ b[t]+b[r] @ rt @ db[t])
        for j, w in enumerate(slope):
            value -= 1.5*w @ gi @ w
            change -= 3*w @ db @ eta @ b.T @ w
            change += 3*np.trace(gi @ hess[j])*direction[40+j]
        return area*(change+np.trace(b @ de)*value)

    origin = (0,)*4
    center = sample(np.zeros((1, 4)))[0]
    rows = np.array([target(v) for v in np.eye(42)])
    need(min(abs(rows)) > 1.e-6, "all 42 reduced rows respond")

    def execute(n, direction):
        de = direction[:16].reshape(4, 4)
        goal = direction[16:40].reshape(4, 6)
        link = np.mean([compare(de, y) for y in center[66:].reshape(2, 4)], axis=0)/2
        # t=h^3, M=h^-6. Set the independent inputs simultaneously,
        # including incoming links and both copies of every connection.
        changes = {origin: np.zeros(74, dtype=int)}
        changes[origin][:16] = np.rint(n**3*direction[:16])
        changes[origin][64:66] = np.rint(n**3*np.exp(phi)*direction[40:])
        realized = changes[origin][:16].reshape(4, 4)/n**3
        decoded = np.mean([compare(realized, y) for y in center[66:].reshape(2, 4)], axis=0)/2
        error = np.max(abs(realized-de))
        error = max(error, np.max(abs(changes[origin][64:66]/n**3/np.exp(phi)-direction[40:])))
        for r, sign in tuples(range(4), (-1, 1)):
            address = move(origin, r, sign)
            desired = goal[r] if sign == 1 else np.zeros(6)
            delta = np.rint(n**2*(desired-link[r])).astype(int)
            changes[address] = np.zeros(74, dtype=int)
            for j in range(2):
                start = 16+24*j+6*r
                changes[address][start:start+6] = delta
            error = max(error, np.max(abs(delta/n**2+decoded[r]-desired)))
        need(error < 1/n**2, "actual rounded right lift")
        measured = issued_source(n, sample, markers, changes)
        return error, measured

    direction = .4*np.sign(rows)
    expected = target(direction)
    close(expected, rows @ direction, "independent joint first variation")
    for n in (16, 32, 64, 128):
        error, measured = execute(n, direction)
        actual = np.array([execute(n, unit)[1] for unit in np.eye(42)])
        spread = np.sum(abs(actual-rows))
        need(abs(measured-expected) < .05/n and spread < .2/n, "actual lift and all 42 rows")
        print("joint lift", n, error, measured, expected, abs(measured-expected), spread, flush=True)


def verdict_probes():
    markers = literal_retention()
    actual_orders()
    delta = actual_birth()
    count_unreduced()
    lifted_price(markers)
    need(delta == 4, "two direct addresses per changed name on the small clock")
    state, gradient = scene.fixture()
    time = 1.21
    for label, sample, target in (
            ("off", lambda x: state+product(x, gradient), np.zeros(74)),
            ("flat", *off_shell_stress(0.)),
            ("curved", *off_shell_stress(.47)),
            ("solution", lambda x: scene.field(time+np.einsum("ni,i->n", x, scene.P[0])), np.zeros(74))):
        errors_by_size = []
        for n in (16, 32, 64):
            actual = issued_source(n, sample, markers)
            expected = target.copy()
            if label == "off":
                expected[:] = scene.reference(state, gradient, scene.tiny)
                ell = scene.old.odds(state[64:66])
                expected[64:66] *= (p-state[64:66]**2)/(4*a*ell)
                for j in range(4):
                    mid = scene.reference(state+gradient[j]/(2*n), gradient, scene.tiny)
                    for A in (0, 1):
                        k = 16+24*A+6*j
                        expected[k:k+6] = n*mid[k:k+6]
                need(min(abs(expected)) > 1.e-5, "all 74 independent rows respond")
            errors = np.max(abs(actual-expected[:, None]), axis=1)
            spread = abs(actual[:, 0]-actual[:, 1]).max()
            need(spread < 2.5/n**4, "one actual displacement in each direction")
            errors_by_size.append([errors[scene.rows].sum(), errors[16:64].sum()])
            print("issued", label, n, *errors_by_size[-1], spread, flush=True)
        if label in ("flat", "curved"):
            need(errors_by_size[-1][0] < 7.e-4 and errors_by_size[-1][1] < .06,
                 "absolute stress and scalar waves")
        ratio = np.array(errors_by_size[:-1])/np.array(errors_by_size[1:])
        need(np.all(ratio > (3.4, 1.75)) and np.all(ratio < (4.6, 2.3)), "unrestricted 74")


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
    verdict_probes()


if __name__ == "__main__":
    main()
