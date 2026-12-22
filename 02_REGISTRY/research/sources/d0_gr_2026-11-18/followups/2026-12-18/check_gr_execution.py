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


def paid_local_program():
    """Compile the lap on the literal AA,AB,BA,BB alphabet. No test of
    an entire word is a primitive. Bit six may have any initial value.
    """
    d = 7
    def split(target, controls):
        if len(controls) <= 2:
            # A validity test is the disjoint union of two old names.
            names = [[(k,1),(k,2)] if s is None else [(k,1+s)] for k,s in controls]
            return [(target,v) for v in tuples(*names)]
        busy = {target} | {i for i,_ in controls}
        spare = next(k for k in range(d) if k not in busy)
        m = (len(controls)+1)//2
        left = split(spare, controls[:m])
        right = split(target, [(spare,1)]+controls[m:])
        return (left+right)*2

    def guarded(target, signs):
        # Slot six is omitted here. The first borrowed toggle checks it.
        need(target < d-1 and target not in signs, "separate control and old symbol")
        return split(target, [(i,signs.get(i)) for i in range(d-1) if i!=target])

    def transposition(i,j):
        path = []
        for k in range(4):
            if (i^j)>>k & 1:
                path.append(guarded(k,{u:i>>u & 1 for u in range(4) if u!=k}))
                i ^= 1<<k
        need(path and i==j, "adjacent names on the occupied cube")
        return sum(path+path[-2::-1],[])

    def permutation(g):
        seen,word = set(),[]
        for i in range(16):
            if i not in seen:
                seen.add(i)
                j=g[i]
                while j!=i:
                    word.extend(transposition(i,j))
                    seen.add(j)
                    j=g[j]
        return word

    start = np.arange(4**d,dtype=np.int32)
    digit = lambda k: (start>>(2*k)) & 3
    valid = np.logical_and.reduce([(digit(k)==1)|(digit(k)==2) for k in range(d)])
    @lru_cache(None)
    def local(k,controls):
        need(len(controls)<=2 and all(i!=k for i,_ in controls), "local comparisons only")
        applies = (digit(k)==1)|(digit(k)==2)
        for i,letter in controls:
            applies &= digit(i)==letter
        return np.where(applies,start^(3<<(2*k)),start)
    def apply(word):
        out=start
        for gate in word:
            out=local(*gate)[out]
        return out
    key=sum((digit(k)-1)<<k for k in range(4))
    def restore(idx):
        return sum((1+((idx>>k)&1))<<(2*k) for k in range(4))
    U=issued.matrix("XXX")
    programs = [permutation(U[k,s]) for k,s in ((0,1),(0,-1),(2,1),(2,-1))]
    perms=[apply(p) for p in programs]
    for (k,s),g in zip(((0,1),(0,-1),(2,1),(2,-1)),perms):
        expected = (start&~255) | restore(np.array(U[k,s])[key&15])
        need(np.array_equal(g,np.where(valid,expected,start)), "actual occupied name gate")
    tail = guarded(0,{4:1}) + guarded(5,{4:1})
    version = digit(4)==2
    whole,exits = [],[]
    for tau,order in enumerate(((0,1,2,3),(0,2,1,3))):
        word=sum([programs[i] for i in order],[])+tail
        end=apply(word)
        wanted=start^((version^tau)*3)^(version*(3<<10))
        need(np.array_equal(end,np.where(valid,wanted,start)), "no phase flag or empty scratch")
        need(np.array_equal(apply(word[::-1])[end],start), "return all names on the same seams")
        whole.append(len(word))
        exits.append(int(np.count_nonzero(end==start)))
    need(whole[0]==whole[1] and exits==[4**d-2**(d-1),4**d-2**d],
         "actual lap including every rejected input")
    print("two commanded orders, counts of local gates, fixed inputs",whole,exits)


    # Add a protected tag as pair 7. The recursion may use its format
    # but it is never a target or a borrowed position, even in subcalls.
    local.cache_clear()
    start = np.arange(4**(d+1),dtype=np.int32)
    word=split(0,[(1,0),(2,1),(3,None),(4,None),(5,None),(7,None)])
    need(all(k<d for k,_ in word),"protected tag")
    valid=np.logical_and.reduce([(digit(k)==1)|(digit(k)==2) for k in range(d+1)])
    hits=valid & (digit(1)==1) & (digit(2)==2)
    need(int(hits.sum())==64,"all valid tag and spare polarities")
    need(np.array_equal(apply(word),np.where(hits,start^3,start)),
         "including all invalid tags and borrowed positions")
    print("protected tag, raw inputs, gates, toggles",len(start),len(word),hits.sum())


def complementary_questions():
    """Stationarity in a measured orientation, not a derivative of a
    permutation. Both copies use the same question. The transfer is fixed.
    """
    import scipy.sparse as sp
    from fractions import Fraction as Q
    # Two arms, a classical verdict and two old test bits. A seventeenth
    # symbol is a held address. Only payloads with three ready tags meet.
    s,valid,radix=2,16,17
    turns=3
    size=radix**turns
    words=np.arange(size)
    first,rest=words//(radix**2),words%(radix**2)
    eligible=((first<valid)&(rest//radix<valid)&(words%radix<valid))
    labels=words[eligible]
    R=len(labels)
    need(R==valid**turns and R<size,"held words have not been discarded")
    def basis(t):
        # Columns are states of the common early question in the old basis.
        wt=np.array([[1,1],[1,-1]])/math.sqrt(2)
        eye,flip=np.eye(2),np.eye(2)[::-1]
        zero=np.zeros((valid,valid),complex)
        V,dV=zero.copy(),zero.copy()
        signs=[]
        for r in range(2):
            tr=t if not r else 1-t
            phi=math.acos(math.sqrt(tr))*(-1 if r else 1)
            dphi=-1/(2*math.sqrt(t*(1-t)))
            c,d=math.cos(phi/2),math.sin(phi/2)
            B=c*eye+1j*d*flip
            dB=(-d*eye+1j*c*flip)*(dphi/2)
            A=product(B,np.diag([1,-1]),B.conj().T)
            close(product(flip,A,flip),-A,"old flip exchanges answers")
            # Differentiate the actual two-holder equality projection in phi.
            # The second tag bit is also read. Include a moving phase on it.
            for drift in (0,1):
                W=np.kron(B,wt)
                dW=np.kron(dB/dphi,wt)+np.kron(B,1j*drift*product(np.diag([1,-1]),wt))
                def both(A,B):
                    return np.column_stack([np.kron(x,y) for x,y in zip(A.T,B.T)])
                C=both(W,W)
                dC=both(dW,W)+both(W,dW)
                dP=product(dC,C.conj().T)+product(C,dC.conj().T)
                if not drift:
                    close(np.linalg.svd(dP,compute_uv=False)[0],1.,"unscaled joint angular speed")
                    fixed=dP
                else:
                    pin=product(fixed,fixed)
                    close(product(pin,pin),pin,"support of the angular derivative")
                    close(product(pin,dP,pin),fixed,"other questions cannot screen the angle")
                    need(np.linalg.svd(dP,compute_uv=False)[0]>=1-1.e-12,
                         "changing the other tag cannot slow the measured question")
            signs.append(B)
            for bit in (0,1):
                u=(2*r+bit)*4
                V[u:u+4,u:u+4]=np.kron(B,wt)
                dV[u:u+4,u:u+4]=np.kron(dB,wt)
                close(np.sum(np.abs(V[u,u:u+4])**4),(1+tr)/(2*s),"raw repeated agreement")
        close(np.abs(product(signs[0].conj().T,signs[1]))**2,.5,"complementary answers")
        close(product(V.conj().T,V),np.eye(valid),"same complete name in each basis")
        # A classical comparison on all the old tags cannot give these answers.
        need(np.max(np.sum(np.abs(V)**4,axis=1))<.5,"incompatible sharp re-read")
        return V,dV

    def run(t,exchange,charges):
        V,dV=basis(t)
        # Full rank-R isometry from an accepted address to the two-list
        # space. Coordinates outside the union of its two supports are zero.
        x=first[labels]
        rows,cols,values,rates=[],[],[],[]
        for a,b in tuples(range(4),repeat=2):
            i,j=x//4*4+a,x//4*4+b
            rows.append((i*radix**2+rest[labels])*size+j*radix**2+rest[labels])
            cols.append(np.arange(R))
            values.append(V[i,x]*V[j,x])
            rates.append(dV[i,x]*V[j,x]+V[i,x]*dV[j,x])
        rows,cols,values,rates=map(np.concatenate,(rows,cols,values,rates))
        last=words%radix
        bit=np.zeros(radix,dtype=int)
        bit[:8],bit[8:16]=exchange
        perm=(last^(4*bit[last]))*radix**2+words//radix
        need(np.array_equal(np.sort(perm),words),"actual reversible step")
        # The held address is acted on by the same transfer, without a gate
        # at the comparison. Both end cuts have their full rank size**2.
        def sparse(index,data):
            return sp.csc_matrix((data,(index,cols)),shape=(size**2,R))

        def small(M):
            return np.abs(M.data).max(initial=0)
        C,dC=sparse(rows,values),sparse(rows,rates)
        need(small(C.conj().T@C-sp.eye(R,format="csc"))<2.e-14,"common isometry")
        total = gain = 0.
        for gamma,transfer in zip(charges,(perm,np.argsort(perm))):
            seen=transfer[rows//size]*size+rows%size
            U,dU=sparse(seen,gamma*values),sparse(seen,gamma*rates)
            H=C.conj().T@U
            dH=dC.conj().T@U+C.conj().T@dU
            # Differentiate both copies of the same physical projector.
            F=U.conj().T@U-H.conj().T@H
            dF=dU.conj().T@U+U.conj().T@dU-dH.conj().T@H-H.conj().T@dH
            need(small(F-sp.diags(F.diagonal(),format="csc"))<1.e-13,
                 "all delayed modes of the actual transfer")
            loss=F.diagonal().real
            unit=-math.log1p(-z*gamma**2)
            theta=math.expm1(unit)
            k=theta/(4*s*s)

            def value(r):
                return 2*s*s*math.log1p(2*k*(1+r)+k*k*(1-r)**2)

            def rate(r):
                return theta*(1-k*(1-r))/(1+2*k*(1+r)+k*k*(1-r)**2)

            actual=(np.log1p(-z*loss)+unit).sum()
            derivative=-np.sum(dF.diagonal().real/(1-z*loss))*z
            K=[2*(1-a) for a in exchange]
            expected=K[0]*value(t)+K[1]*value(1-t)
            delta=K[0]*rate(t)-K[1]*rate(1-t)
            close(actual/theta,expected/theta,"all overlaps counted",2.e-10)
            close(derivative/theta,delta/theta,"both derivatives",2.e-10)
            need((derivative>0)==(delta>0) or abs(delta)<1.e-16,"true sign")
            total+=derivative
            gain+=rate(.5)
            # Include the actual loss on admission, with the same tariff here.
            cost=(size**2-R)*unit+(turns-2)*(R*unit-actual)
            close(cost,(size**2-R)*unit+(turns-2)*(R*unit-expected),"one pass")
        if t==.5:
            close(total/gain,K[0]-K[1],"two actual rates in the gain",2.e-10)
    for t in (.25,.5,.75):
        for change in ((0,0),(0,1),(1,0),(1,1)):
            run(t,change,(1.,1.))
            run(t,change,(p,p*p))

    def ratio(t,d):
        return (1-d*(1-t))/(1+2*d*(1+t)+d*d*(1-t)**2)
    m=Q(1,2**20-1)
    for s0 in (1,2,64,2**80):
        d=m/(4*s0**2)
        for t in (Q(0),Q(1,7),Q(1,2),Q(9,10),Q(1)):
            lhs,rhs=ratio(t,d),ratio(1-t,d)
            need(Q(0)<=1-lhs<=6*d and 6*d*s0**2<1,"derivative budget")
            need((s0**2)*min(lhs,rhs)>(s0**2-1)*max(lhs,rhs),"one missing agreement")
            need((lhs==rhs)==(t==Q(1,2)),"the only balanced point")
    # Without enough distinct tag space the angle can hide one error.
    d=m/4
    k0=10*2**20
    row=lambda t:k0*ratio(t,d)-(k0-1)*ratio(1-t,d)
    need(row(Q(1,2))>0>row(Q(9,10)),"nonstationary count hidden by an unscaled reader")
    print("two arms, actual full pairs and active pairs, two passes",size**2,R,flush=True)


def early_weights():
    """Two actual early uses before the role and version are read out.
    Keep AB throughout. In the last control the second contact also
    receives the final old sign. Neither port takes a field value.
    """
    from fractions import Fraction as Q
    # Each row contains the actual signs, including the two validation
    # bits (application b, version z). All are initially occupied.
    w = np.array(list(tuples((0,1), repeat=11)),dtype=np.int64)
    beta, r, s, u, j, k, b, h, v, S, old = w.T
    role, claim = beta^r^s, u^j^k
    first = S ^ (beta & h)
    # A partner may toggle h only at the first contact, v at the next.
    # The middle rule also reads one of two old signs, chosen by b.
    touches = (r,np.where(b,r,u),r^s)
    visits = np.array([(1+(S==0))*(1+(first==(h & t))) for t in touches])
    multiplicity = len(w)//4
    raw = np.array([[visits[:,(role==i)&(claim==c)].sum(axis=1)
                     for c in (0,1)] for i in (0,1)])
    need((raw[:,0]==raw[:,1]).all(),"literal claim not selected by a contact")
    gain = [[Q(int(x),multiplicity) for x in pair] for pair in raw[:,0].T]
    need(gain==[[Q(19,8)]*2,[Q(19,8)]*2,[Q(5,2),Q(9,4)]],
         "one missing old sign, then a complete read")
    # All Boolean tables on the role and the declared version.
    # The unmodified service word of (СкП4) uses the early beta wire.
    for base,f,d,e,tau in tuples((0,1), repeat=5):
        H, K, X, B = h.copy(),v.copy(),S.copy(),b.copy()
        for command in "ABCDABCDLACACL":
            if command=="A":
                X ^= beta & H
            elif command=="B":
                B ^= beta & K
            elif command=="C":
                H ^= e
            elif command=="D":
                K ^= d
            else:
                B ^= X & claim
        start = base ^ (f & claim)
        B ^= start ^ ((r^s) & (d ^ (claim & e)))
        Z = old ^ claim ^ tau
        need(np.array_equal([X,H,K],[S,h,v]),"return the borrowed places")
        keep = (B==b) & (Z==old)
        need(np.array_equal(keep,(claim==tau) & ((start^(role&(d^(claim&e))))==0)),
             "actual fixing equations including the failed version")
        for i in (0,1):
            measured = visits[:,keep & (role==i)].sum(axis=1)
            expected = 0 if base^(f&tau)^(i&(d^(tau&e))) else raw[i,tau]
            need((measured==expected).all(),"all charged continuations, by role")
    print("paired delivery before the third sign, then after",len(w),gain,flush=True)
    return gain[1],gain[2]


def public_names():
    """Keep the same c, verdict, and both public missing-name states
    through the second delivery. The five bits are all occupied.
    """
    from functools import lru_cache
    Q,O=issued.Q,issued.OCTET
    names=(0,)+O

    @lru_cache(None)
    def carriers(d,f,whole):
        out=Counter()
        for l,r in tuples(Q if whole else (1,),O):
            def label(u):
                return issued.mul(issued.mul(l,u),r) if u else 0
            out[label(d),label(f)]+=1
        return out

    # Each test has four occupied addresses per unsigned axis. Entries
    # of X are the differences of the two sign counts in each column.
    def packet(X,lost,boundary=False):
        pairs=Counter()
        for x in tuples(O,repeat=4):
            n=1
            for j,t in enumerate(x):
                cut=(4+int(X[Q.index(abs(t)),j]))//2
                if boundary and j==lost:
                    n*=sum((i<cut)==(t>0) and any((k<cut)!=(i<cut)
                           for k in range(4) if abs(k-i)==1) for i in range(4))
                else:
                    n*=cut if t>0 else 4-cut
            pairs[x[lost],lost_place(*missing(x,lost))]+=n
        return pairs

    def pack(raw,whole=True):
        delta=Counter()
        for key,n in raw.items():
            for pair,k in carriers(*key,whole).items():
                delta[pair]+=n*k
        return delta

    # Equal determinant, different distribution before checking every frame.
    M=np.array([[4,2,0,2],[0,4,2,0],[2,2,4,2],[0,0,4,0]])
    Z=np.zeros((4,4),dtype=int)
    for lost in range(4):
        ref=pack(packet(Z,lost))
        alone=[]
        for X in (2*np.eye(4,dtype=int), M, np.roll(M,1,axis=0), np.roll(M,2,axis=0)):
            raw=packet(X,lost)
            alone.append(pack(raw,False))
            live=pack(raw)
            D=sum((-1)**sum(h[i]>h[j] for i in range(4) for j in range(i+1,4))
                  *prod(int(X[h[i],i]) for i in range(4)) for h in permutations(range(4)))
            tickets=Counter()
            for d,f,c in tuples(names,repeat=3):
                if (d==c)==(f==c):
                    tickets[d,f,c]=live[d,f]-ref[d,f]
                    need(tickets[d,f,c]==2*D*((d==f)-(d==-f)),
                         "unreduced early signatures at the same public question")
            need(Counter(v for v in tickets.values() if v)=={2*D:72,-2*D:56} and
                 sum(tickets.values())==32*D,"all 128 separate capacities, one total price")
            for c,f in tuples(names,repeat=2):
                delta=sum(tickets[d,f,c] for d in names)
                need(16*delta==32*D*int(bool(f) and abs(c)==abs(f)),
                     "sixteen changing questions among all eighty-one")
        need(alone[1]!=alone[3],"the old right origin alone can lose the claimed pairing")
    # Change the old ordinal of the reported lost column by one.
    # Enumerate every ordinal at L=4, including its actual two neighbours.
    for cut in range(1,4):
        hit=[i for i in range(4) if any((j<cut)!=(i<cut)
             for j in range(4) if abs(i-j)==1)]
        need(hit==[cut-1,cut],"one old threshold of each sign can be overturned")

    # The two determinants vanish. At these exact individual ordinals,
    # the first surviving letter changes sign, and only one reply repeats.
    Y=np.diag([-2,0,0,0])
    def exact(X,k):
        return tuple(u if b<(4+X[j,j])//2 else -u for j,(u,b) in enumerate(zip(Q,k)))
    for i in (0,1):
        x=exact(Z,(1,0,0,i))
        y=exact(Y,(1,0,0,i))
        need(x[3]==y[3]==lost_place(*missing(x,3))==-lost_place(*missing(y,3)),
             "fixing every ordinal prevents the second signature even with equal totals")
    need(pack(packet(Z,3))==pack(packet(Y,3)),
         "all public answers agree after reversible relabelling")
    # One lost sign per boundary, for every nonzero pair d = ±f.
    # Only actual interior columns are tested against this formula.
    for loss in range(4):
        for X in (Z,Y,2*np.eye(4,dtype=int),np.roll(2*np.eye(4,dtype=int),1,axis=0)):
            boundary=pack(packet(X,loss,True))
            for d in O:
                for f in (d,-d):
                    need(boundary[d,f]==96*4**3,"number of adjacent old thresholds")
        edge=Z.copy()
        edge[:,loss]=4
        need(not any(packet(edge,loss,True).values()),"no margin at a saturated edge")
    # A common provisional bit before the reader is chosen. Its
    # constraints use the possible *return*, not the lost name itself.
    # Fix the question c. Only the eight old right origins are used.
    for loss in range(4):
        ref=pack(packet(Z,loss),False)
        for X,det in ((Z,0),(Y,0),(2*np.eye(4,dtype=int),16),
                      (np.roll(2*np.eye(4,dtype=int),1,axis=0),-16)):
            tab=pack(packet(X,loss),False)
            edge=pack(packet(X,loss,True),False)
            for c in names:
                delta=sum((tab[u]-ref[u]) for u in ref if (c==u[0])==(c==u[1]))
                need(delta==det*(c!=0),"one question, eight right origins")
                if c:
                    # The recipient is calibrated on the very same pair
                    # (c,-c). One yes and one no are undecided at a threshold.
                    need(sum(q for (d,f),q in tab.items() if f==c)
                         ==sum(q for (d,f),q in ref.items() if f==c)
                         ==24*(4*4**4),"same full registration of surviving triples")
                    need(2*(tab[c,c]-ref[c,c])==delta,
                         "one sixteenth of the net change across all public questions")
                    need(edge[c,c]==edge[-c,c]==24*4**3,
                         "both losses of precision at the same public setting")
                    # If the new pair can vary, match the old signature
                    # instead. This bijection is available on every field.
                    need(sum(q for (d,f),q in tab.items() if d==c)
                         ==sum(q for (d,f),q in ref.items() if d==c),
                         "the marginal old signature has no field information")
                pair=[0,0]
                for (d,f),num in edge.items():
                    if c==d or c==-d:
                        pair[int((d==c)==(f==c))]+=num
                need(pair==[8*64*4**3*int(c!=0)]*2,
                     "exact numbers of undecided positive and negative names")

    # A real polarity is read on the old comparator. If f is allowed
    # to change, matching d alone lets the receiver invert the correction.
    for m,d,c,f1,f2 in tuples((0,1),names,names,names,names):
        sent=m^(d==c)
        wires=[sent^(d==c)^(f==c) for f in (f1,f2)]
        need(all((w^(f==c))==m for f,w in zip((f1,f2),wires)),
             "the recipient knows the current pair")
    # Occupied message positions. With fixed (c,-c), the two possible
    # sharp responses are complementary, even with a private old memory.
    # Each preparation steers a different decomposition of the same prior.
    from fractions import Fraction as Fr
    R=Fr(1,2)
    D=np.array([[1,0],[0,0]],dtype=object)
    E=np.array([[R,R],[R,R]],dtype=object)
    a,b=D*R,(np.eye(2,dtype=object)-D)*R
    c,d=E*R,(np.eye(2,dtype=object)-E)*R
    need(np.array_equal(a+b,c+d),"no signal in the previous memory")
    def response(u,v):
        return np.trace(D@u+E@v)
    direct=response(c,d)-response(a,b)
    hidden=response(d,c)-response(b,a)
    need(direct==-hidden and direct,"opposite contrasts, unnormalised memory")
    # Without the sharp reading, changing to the other basis transmits
    # a sign through both routes. The two sharp distributions then coincide.
    flip=np.array([[0,1],[1,0]])
    for eta in (-1,1):
        vec=np.array([1,eta])
        need(np.array_equal(flip@vec,eta*vec) and np.all(vec*vec==1),
             "the cut must rule out the alternative phase reading")
    print("current pair can be seen, private memory contrasts and two phase encodings",
          direct,hidden,flush=True)

    # Decide before the reader. At a fixed rank, a prompt reply
    # need not disambiguate a threshold. Both exact readings are kept.
    # Compare this rank construction to every possible assignment.
    total=0
    for size in range(1,6):
        allrows=[(2,)*m+(1,)*(n-m)+(0,)*(size-n)
                 for m in range(size+1) for n in range(m,size+1)]
        perms=list(permutations(range(size)))
        for left,right in tuples(allrows,repeat=2):
            yes=max(left.count(2),right.count(2))
            need_yes=(yes<=min(size-left.count(0),size-right.count(0)))
            trial=any(all(abs(v-right[order[j]])<=1 for j,v in enumerate(left))
                      for order in perms)
            need(need_yes==trial,"exact interval intersection")
            if need_yes:
                need(all(x==1 or (x==2)==(rank<yes)
                         for row in (left,right) for rank,x in enumerate(row)),
                     "one reply agrees with every decided reading")
            total+=1
    print("provisional bit, opposite orientations and pairs of intervals",4*4*9,total,flush=True)

    # Construct the pairing by priority. A presorted absolute rank
    # alone would strand compulsory requests on the larger side.
    tested=0
    for l,r in tuples(range(9),repeat=2):
        for a,b in tuples(range(l+1),range(r+1)):
            n=l+r
            target=list(range(n))
            left,right=list(range(l)),list(range(l,n))
            urgent=set(left[l-a:]+right[r-b:])
            for x,y in zip(sorted(left,key=lambda i:i not in urgent),
                           sorted(right,key=lambda i:i not in urgent)):
                target[x],target[y]=y,x
            need(all(target[target[j]]==j for j in range(n)) and
                 sum(target[j]==j for j in urgent)==max(0,a-r,b-l),
                 "minimum failures on both sides with one reversible transfer")
            tested+=1
    print("adjacent tests per signed group and challenges",96*4**3,tested,flush=True)
    print("both public names, lost corners and eligible nonconstant types",4,72,56,flush=True)


def local_box(n, signed):
    """For each of the 74 fields measure the least number of starts in
    a patch containing its entire stencil. No extra address is issued.
    """
    from fractions import Fraction as Q
    need(n>1 and n&(n-1)==0 and len(signed)==74,"dyadic clock and all variations")
    T=n**12
    branches=3432
    # One sign change under an adjacent challenge. Two rulers, 48 orders,
    # two effective losses per order, 24 triples, four old origins.
    per_start=branches*(2*48*2)*(24*4)*(16*T)**3
    unit=128*branches*(2*T)**4//n**8
    need(Q(per_start,unit)==Q(36864,n**4),"volume of one actual cell")
    required=[]
    resident=[]
    values=[]
    for j,(minus,plus) in enumerate(signed):
        # Two signed public classes. Only one of the two can receive
        # a given question. Every required spot has its own address.
        demand=abs(2*branches*(plus-minus))
        starts=(demand+per_start-1)//per_start
        need((starts-1)*per_start<demand<=starts*per_start,"least area")
        # 1+8+24 plaquette bases at a node, 2*(1+6) at a link.
        # A translation reading occurs only in the initial column.
        base=1 if j>=66 else 14 if 16<=j<64 else 33
        resident.append(base)
        required.append(max(base,starts))
        values.append(Q(demand,unit))
        need(Q(max(0,starts-1),n**4)<=values[-1]/36864<=Q(starts,n**4),
             "finite bound in both directions")
    return max(values),required,[j for j in range(74) if required[j]>resident[j]]


def relayed_transfers(n, demand):
    """A nonzero old row can be moved by one mesh spacing at a time.
    Count in units per old signature, context and path. Actual addresses
    at each unchanged start are used for every intermediate relay.
    """
    from fractions import Fraction as Q
    T=n**12
    L=16*T
    full=(2*48*2)*96*L**3
    unit=128*(2*T)**4//n**8
    need(Q(demand,unit)==Q(3,16),"literal affine row")
    # Use a connected four-dimensional box in lexicographic order.
    # One path to each sink, along a spanning tree rooted at the origin.
    side=n//8
    need(side**4*full >= demand,"a reservoir inside the window")
    # In this box the two changed columns and all the others have
    # magnitude below 7. At least T-1 stable choices per sign.
    need((T-1)*full>demand,"every intermediate site supplies distinct stable pairs")
    moved=0
    relays=Counter()
    for address in tuples(range(side),repeat=4):
        if not any(address):
            continue
        s=min(full,demand-moved)
        if not s:
            break
        moved+=s
        a=list(address)
        while any(a):
            pos=next(j for j in range(4) if a[j])
            old=tuple(a)
            a[pos]-=1
            need(sum(abs(x-y) for x,y in zip(a,old))==1,"one step")
            relays[tuple(a),old]+=s
    need(moved==demand,"all surplus requests moved to spare exact words")
    net=Counter()
    for (v,w),k in relays.items():
        net[v]+=k
        net[w]-=k
    need(net[(0,)*4]==demand and all(-full<=k<=0 for a,k in net.items() if any(a)),
         "incoming matches outgoing except for the last word at each sink")
    need(sum(k<0 for k in net.values())*full>=demand,"short trips can have extensive support")
    print("one-step reallocation 3/16, n, receiving sites",n,sum(k<0 for k in net.values()),flush=True)


def field_arms(markers):
    """An address on which verification and the total first variation
    differ. The measured half-and-half slope is a real derivative in
    the same units as the historical signed trial.
    """
    from fractions import Fraction as Q
    weights=early_weights()
    for n in (8,16,32,64,128):
        m,T=n**6,n**12
        def read(x):
            v=[0]*74
            for k in (0,5,10,15,64,65):
                v[k]=m
            v[64]+=x[0]*n**5//8
            return tuple(v)
        # Keep both rulers until the two actual early-use multiplicities
        # have been applied. The full gain contains their arithmetic mean.
        parts=issued_differences(n,read,markers,separate=True)
        signed=[[sum(v) for v in pair] for pair in parts]
        for (g0,g15),threshold in zip(weights,(Q(3,16),Q(15,76))):
            responses=[[(2*(g0*x+g15*y))/(g0+g15) for x,y in pair] for pair in parts]
            if g0==g15:
                need(responses==signed,"all 148 individual comparisons at measured gain")
            centre=[Q((u-v)*n**8,64*(2*T)**4) for u,v in responses]
            need(centre==[threshold if j==66 else 0 for j in range(74)],
                 "actual normalized changes under two deadline rules")
        # Count a rectangular address space including unused binary indices.
        # One sample block for every starting point, ruler, chronological
        # pair and location of the lost sign. Test the bound for the whole
        # envelope of K, without selecting only successful versions.
        D2=3432
        H=n**4 * 2 * len(markers) * D2 * (4*16*T)**4
        cap=1<<(H-1).bit_length()
        unit=16*(T//m)**3
        need(all(v%unit==0 for pair in signed for v in pair),"three exact old columns")
        step=D2*unit
        cap*=16
        s=n**2
        while s*s*step<cap:
            s*=2
        need(s==n**2 or (s//2)**2*step<cap,"first sufficient power of two")
        theta=Q(1,2**20-1)
        lam=theta/(4*s*s)
        need(6*lam*cap<step,"worst possible defect at the two reads")
        # An arbitrary common multiplicity cancels. Test both endpoints of
        # the measured interval against the smallest possible unequal pair.
        for t in (Q(0),Q(1,3),Q(1,2),Q(1)):
            def rate(r):
                return (1-lam*(1-r))/(1+2*lam*(1+r)+lam**2*(1-r)**2)
            need(cap*min(rate(t),rate(1-t))>(cap-step)*max(rate(t),rate(1-t)),
                 "one full determinant step visible despite maximal padding")
        print("protected labels n, bits, integer gain step before copies",n,s.bit_length()-1,step)
        # K+ - K- in units q D_2. At the midpoint f'(1/2)
        # cancels the very same derivative in the measured gain.
        row=[Q((u-v)*n**8,64*(2*T)**4) for u,v in signed]
        need(row==[Q(3,16) if j==66 else 0 for j in range(74)],
             "same affine obstruction as #461 in a differential equation")
        # The sharp permutation end would be stationary for every address.
        need(signed[66]==[96*n**40,-96*n**40],"integer endpoints")
        peak,area,missing=local_box(n,signed)
        need(peak==Q(3,16) and missing==([66] if n>=32 else []),
             "the nonzero response requires an increasing number of actual sites")
        need(area[66]==(n**4+196607)//196608,"positive limiting volume")
        if n>=32:
            relayed_transfers(n,2*abs(signed[66][0]-signed[66][1]))
        print("full turn 3/16, n, minimum number of starts",n,area[66],flush=True)
    print("complementary differential on the affine record, row 66",row[66],"after the final sign",centre[66],flush=True)


def visible_tally():
    """One comparison on occupied letters signals a universal finite test.
    The five-cycle changes precisely the nonconstant proper patterns.
    """
    from fractions import Fraction as Q
    from math import comb
    target=(1,2,3,4,0)
    other=(1,4,3,0,2)
    relabel=(0,2,1,4,3)
    def inverse(u):
        return tuple(u.index(i) for i in range(5))
    def route(*words):
        p=tuple(range(5))
        for word in words:
            p=tuple(word[j] for j in p)
        return p
    I=route()
    change=(0,1,3,4,2)
    need(route(change,target,inverse(change))==other,"same five positions in a different order")
    for v,w in tuples((0,1),repeat=2):
        a,b=(target if v else I),(other if w else I)
        gate=route(relabel,a,b,inverse(a),inverse(b),inverse(relabel))
        need(gate==(target if v*w else I),"conjunction uses no clean bit")
        need(route(a,inverse(target))==(I if v else inverse(target)),"negation")

    # A controlled transposition using a sign read on the actual register.
    # First, test all command orders on the 16 possible old states.
    U=issued.matrix("XXX")
    sign0=np.array([int(g<0) for _,g in issued.NAMES])
    for flag in (0,1):
        begin=np.arange(16)
        after=begin
        letters=((0,1),(0,-1),(2,1),(2,-1))
        if flag:
            letters=(letters[0],letters[2],letters[1],letters[3])
        for letter in letters:
            after=np.array(U[letter])[after]
        control=sign0[begin]^sign0[after]
        need(np.all(control==flag),"same control from either starting orientation")
        for letter,sgn in reversed(letters):
            after=np.array(U[letter,-sgn])[after]
        need(np.array_equal(after,begin),"all borrowed signs returned")

    # Every raw word with five pairs. A controlled transposition between
    # two binary positions leaves a pair outside AB,BA untouched.
    words=np.array(list(tuples(range(4),repeat=5)))
    ordinary=((words==1)|(words==2)).all(axis=1)
    old_depth=(words//2+words%2).sum(axis=1)
    for flag in (0,1):
        state=words.copy()
        for i in (3,2,1,0):
            j=i+1
            both=((state[:,i]==1)|(state[:,i]==2)) & ((state[:,j]==1)|(state[:,j]==2))
            for s,t in ((i,j),(j,i),(i,j)):
                mask=both & (state[:,s]==2) & bool(flag)
                state[mask,t]=3-state[mask,t]
        need(len(set(map(tuple,state)))==4**5 and
             np.all(old_depth==(state//2+state%2).sum(axis=1)),
             "all 1024 names and their unconditioned weights")
        if flag:
            need(np.array_equal(np.roll(words[ordinary],1,axis=1),state[ordinary]),
                 "the physical five-cycle")
        joint=ordinary&(words!=state).any(axis=1)
        need(joint.sum()==30*flag,"an order comparison before and after the actual read")
        # A single late marginal cannot tell whether the act succeeded.
        need(set(map(tuple,state[ordinary]))==set(map(tuple,words[ordinary])),"late names alone")
    # 16 proper old sign states. The leading B and all raw assignments
    # contribute in addition to the nine pairs. No divisions by success.
    unit=16*30*p**29
    close(unit,p*p*(2*p**3)**4*(30*p**15),"full response, not conditional on proper spelling")
    for r in range(1,13):
        masses=Counter()
        for word in tuples((0,1),repeat=r):
            b=sum(word)
            masses[r-2*b]+=p**(r+b)
        close(sum(masses.values()),1.,"all assignment histories")
        for k in range(r+1):
            good=sum(v for s,v in masses.items() if abs(s)<=k)
            need(good**2*p**k <= (4*p**3)**r+1.e-12,"bounded imbalance")
            close(good,sum(comb(r,b)*p**(r+b) for b in range(r+1) if abs(r-2*b)<=k),
                  "unabridged mass before the old verdict")
    upper=Q(618034,10**6)
    need(upper+upper**2>1 and 2**129*upper**186<1,"strict algebraic exclusion")
    # Allow the sign convention to depend on the preceding letters,
    # but never on the next one. A tends to reduce the absolute gap.
    low=Q(618,1000)
    need(low+low*low<1 and Q(5,4)-Q(9,20)*low<Q(39,40) and
         Q(5,4)**24>2*51,"feedback moment bound")
    law=Counter({0:1.})
    for depth in range(1,129):
        follow=Counter()
        for z,weight in law.items():
            for sign,rho in ((-1,p),(1,p*p)):
                follow[abs(z+sign)]+=rho*weight
        law=follow
        close(sum(law.values()),1.,"all causal assignments")
        need(sum(v*1.25**k for k,v in law.items())<51,
             "an adaptive assignment can hold the running total near zero")
        if depth>=24 and depth%2==0:
            need(law[0]>=.5*p**24,"balanced tests alone cannot select a centre")
    for size in range(1,9):
        for length in range(1,7):
            for prior in range(-size,size+1):
                start=prior
                prob=1.
                for _ in range(length):
                    # At least one continuation escapes at each step.
                    start+=1 if start>=0 else -1
                    prob*=p*p if start not in (-1,1) else p
                need(abs(start)==abs(prior)+length and prob>=p**(2*length)-1.e-15,
                     "an unrestricted future cannot be secretly balanced")
    print("adaptive assignment, depth and raw balanced probability",128,law[0],flush=True)
    print("five pairs, retained sign, whole B mass and contraction",30,16,unit,4*p**3,flush=True)


def one_answer(markers, fixed_pair=False):
    """All 74 rows at every free vertex in the same four-dimensional window.
    Integer receipts from the actual sign amendments, with a collar.
    """
    from fractions import Fraction as Q
    n=64 if fixed_pair else 128
    L=16*n**12
    starts=4**4
    # q0 times the common path multiplicity cancels in these integers.
    margin=192*(16*3 if fixed_pair else 512)*L**3*starts
    gain=64*(2*n**12)**4//n**8
    if fixed_pair:
        need(Q(2*margin,gain)==Q(73728*starts,n**4)==Q(9,8),
             "the actual visible pair used on both deliveries")
    else:
        need(Q(2*margin,gain)==Q(786432*starts,n**4)==Q(3,4),
             "two independently undecided sides")
    # Bases -1..2. All touched plaquettes are paid, including those whose
    # far corner is on the fixed exterior. Each vertex has four outgoing links.
    vertices=list(tuples((0,1),repeat=4))

    def affine(x):
        v=[0]*74
        for k in (0,5,10,15,64,65):
            v[k]=n**6
        v[64]+=x[0]*n**5//8
        return tuple(v)

    def check(read,t,constant=False):
        @lru_cache(None)
        def counts(centre):
            def at(x):
                return read(tuple(2*i+j for i,j in zip(centre,x)))
            return issued_differences(n,at,markers,jump=t)
        peak=0
        fails=Counter()
        for node in vertices:
            # The affine data only depend on the time coordinate.
            data=counts((node[0],0,0,0) if constant else node)
            for j,(left,right) in enumerate(data):
                excess=abs(left-right)-2*margin
                need((max(left-margin,right-margin)<=min(left+margin,right+margin))
                     ==(excess<=0),"signed intervals at one real node")
                if excess>0:
                    fails[j]+=1
                peak=max(peak,abs(left-right))
        return Q(peak,gain),fails

    k,trial=(6,8) if fixed_pair else (4,11)
    lower,ok=check(affine,k,True)
    upper,miss=check(affine,k+1,True)
    need(not ok and lower==Q(3*k,16)==Q(2*margin,gain)
         and upper==Q(3*(k+1),16) and miss=={66:16},
         "the extra earlier mark is detectable at every interior origin")
    print("one early answer, pair, marks, peak, failing rows",
          fixed_pair,k,k+1,lower,upper,sorted(miss.items()),flush=True)
    results=[]
    for vac in (False,True):
        read=material_wave(n,[Q(1,5),-Q(1,7)],(0,0,0),vac)
        peak,fail=check(read,trial)
        if vac:
            need(set(fail)=={1,5} and fail[1]==fail[5]==16,
                 "all and only the two uncancelled rows")
        else:
            need(not fail and 0<peak<Q(1,10000),"all old questions have an early reply")
        results.append((float(peak),sorted(fail.items())))
    print("one bit, all 16 origins, contacts, two waves and removed",trial,results,flush=True)


def repeated_answer(markers):
    """Two actual apertures in a window of side 1/32. Group only histories
    on which the two-time reading and the extension coefficients agree.
    """
    from fractions import Fraction as Q
    c=480*p**27
    def issued_table(n,t):
        def read(site):
            v=[0]*74
            for k in (0,5,10,15,64,65):
                v[k]=n**6
            v[64]+=site[0]*n**5//8
            return tuple(v)
        capacity=(n//32)**4
        need(n//32>=8,"the centred stencil lies inside the window")
        for gap in range(2,t+1,2):
            diff=issued_differences(n,read,markers,jump=gap)
            peak,area,_=local_box(n,diff)
            need(peak==Q(3*gap,16) and area[66]>capacity,
                 "one missed receipt at the actual aperture")
        # With equal counts, both lists on every row are identical. With
        # unequal counts row 66 alone proves failure on the entire window.
        table=[]
        for word in tuples((0,1),repeat=t):
            yes=2*sum(word)==t
            mass=p**(t+sum(word))
            for enabled,weight in ((True,c),(False,1-c)):
                table.append((enabled and yes,enabled and not yes,weight*mass))
        close(sum(w for _,_,w in table),1.,"including every unilluminated name")
        return table
    old,new=issued_table(256,2),issued_table(512,4)
    yes,no,base=(np.array(seq) for seq in zip(*old))
    hit,ref,weight=(np.array(seq) for seq in zip(*new))
    # Conjugate the old names by the delivered swap. It is common to
    # all old reports. Each column has its own disjoint group of children.
    need(np.all(weight>0.) and np.all(base>0.),"every physical extension has support")
    T=np.kron(np.eye(len(old)),np.sqrt(weight)[:,None])
    C,F=np.diag(yes.astype(float)),np.diag(no.astype(float))
    H,N=(np.diag(np.tile(bits.astype(float),len(old))) for bits in (hit,ref))
    close(product(T.T,T)-np.eye(len(old)),0.,"paid extension")
    W=product(H,T,F)
    V=product(N,T,C)
    close(product(W.T,W)-c*6*p**6*F,0.,"new affirmative child above each refusal")
    close(product(V.T,V)-c*(1-6*p**6)*C,0.,"loss on each old affirmative child")
    close(np.sum(base*np.diag(product(W.T,W))),c*c*(1-2*p**3)*6*p**6,"negative to affirmative, all histories")
    close(np.sum(base*np.diag(product(V.T,V))),c*c*2*p**3*(1-6*p**6),"affirmative to negative, all histories")
    # The literal old event is still accessible. The new outcome need
    # not have the same meaning, even with both old projectors preserved.
    for obj in (C,F):
        lifted=np.kron(obj,np.eye(len(new)))
        close(product(lifted,T)-product(T,obj),0.,"old name still present")
        close(product(T.T,lifted.T,lifted)-product(obj.T,obj,T.T),0.,"old positive response")
    # No completion at the unnamed places can remove either product.
    for b in (0.,.5,1.):
        a=C+b*(np.eye(len(old))-C-F)
        A=H+(1.-b)*(np.eye(len(H))-H-N)
        delta=product(A,T)-product(T,a)
        close(product(H,delta,F)-W,0.,"one bit with unreported positions")
        close(product(N,delta,C)+V,0.,"opposite active conflict")
    need(np.count_nonzero(W) and np.count_nonzero(V),"two different true reissues")
    print("old and new report classes, conflicts, full B masses",len(old),len(new),
          np.count_nonzero(W),np.count_nonzero(V),
          p*p*np.sum(base*np.diag(product(W.T,W))),p*p*np.sum(base*np.diag(product(V.T,V))),flush=True)


def allocation_test(markers):
    """B births choose the assignment, not the field. The same armed ruler
    has r cancelling pairs for every address. No census of field solutions.
    """
    from fractions import Fraction as Q
    n=2**42
    r=2**21
    m=n**6
    def read(site):
        v=[0]*74
        for k in (0,5,10,15,64,65):
            v[k]=m
        v[64]+=site[0]*n**5//8
        return tuple(v)
    # Sample the actual unary changes at and across the exact cutoff.
    # At this aperture the affine identity applies to every imbalance.
    for gap in (2,196608,196610,r):
        diff=issued_differences(n,read,markers,jump=gap)
        need(diff[66]==[96*n**40*gap,-96*n**40*gap],"whole count at the assignment scale")
        peak,area,_=local_box(n,diff)
        need(peak==Q(3*gap,16) and ((max(area)<=n**4)==(gap<=196608)),
             "joint service and first refusal in the complete unit window")
    need(r==64*32768 and 196608==6*32768,"bound less than two to the minus 16384")
    print("raw assignments, affine n, pairs, last complete and first impossible",n,r,196608,196610,flush=True)

    # Both scalar profiles retained. Independent integer tests at all
    # possible imbalances of the selected small releases.
    for n,r in ((16,4),(32,5)):
        sample=material_wave(n,[Q(1,5),-Q(1,7)],(n//16+1,n//16-1,-n//16))
        peak=0
        for gap in range(2-r%2,r+1,2):
            diff=issued_differences(n,sample,markers,jump=gap)
            val,area,_=local_box(n,diff)
            need(max(area)<=n**4,"all registered questions can be served")
            peak=max(val,peak)
        print("two fields, n, assignments and peak before division by imbalance",
              n,2**r,float(peak),flush=True)


def whole_turn(markers):
    """Every old sign changes all tests at once. Use complete recenterings,
    not 74 unrelated instruments. The free data consist of one site and
    its own outgoing links. The spatial and temporal collars are kept.
    """
    from fractions import Fraction as Q
    n=8
    m=n**6
    @lru_cache(None)
    def read(site):
        v=[0]*74
        for k in (0,5,10,15,64,65):
            v[k]=m
        v[64]+=site[0]*n**5//8
        return tuple(v)
    enc=issued_differences(n,read,markers)
    def shifted(k,sign):
        site=(0,)*4
        if 16<=k<64:
            site=move(site,((k-16)//6)%4,1)
        def inc(x):
            if x!=site:
                return read(x)
            w=list(read(x))
            w[k]+=sign
            return tuple(w)
        return issued_differences(n,inc,markers)
    denom=64*(2*n**12)**4
    fold=lambda s:sum(a+b for a,b in s)
    origin=fold(enc)
    for k in (0,16,46,64,66):
        arm=[]
        for j,sign in enumerate((-1,1)):
            # Every one of the 148 shadow centres moves. Multiply by
            # the old multiplicity only after forming the exact difference.
            step=148*enc[k][j]+fold(shifted(k,sign))-origin
            arm.append(step)
        raw=Q(n**8*(arm[0]-arm[1]),148*denom)
        first=Q(n**8*(enc[k][0]-enc[k][1]),denom)
        need(first==(Q(3,16) if k==66 else Q(0)),"signed first-use result")
        need(abs(raw-first)<Q(1,n**4),"true recentered gain at full width")
        print("whole handover, raw index, normalized orientation and full bill",
              k, first, float(raw), flush=True)

    # Both orientations of each assignment occur in the bill, with
    # the actual unitary trace multiplicity. The raw mass of reading an
    # assignment is used in a separate observation.
    row=66
    r=2
    controls=list(tuples((-1,1),repeat=r))
    @lru_cache(None)
    def arrows(shift,gap):
        def inc(x):
            v=list(read(x))
            if x==(0,)*4:
                v[row]+=shift
            return tuple(v)
        out=issued_differences(n,inc,markers,jump=gap)
        return tuple(map(tuple,out))
    for change in (-1,1):
        free=reserved=0
        for word in controls:
            for side in (-1,1):
                s=side*sum(word)
                def trial(k,shift,q):
                    if not q:
                        return 0
                    return arrows(shift,abs(q))[k][int(q>0)]
                for k in range(len(enc)):
                    old=trial(k,0,s)
                    # Difference from the same underlying unshifted value.
                    start=enc[row][int(change>0)]
                    take=start+trial(k,change,s)-old
                    free+=take
                    if k==row and side*word[0]==change:
                        # This sign swaps into its original position under
                        # the probe. Its endpoint displacement is reversed.
                        take=trial(k,0,s-change)-old
                    reserved+=take
        den=32*(2*n**12)**4*2*len(controls)*len(enc)
        norm=Q(-change*n**8,den)
        need(abs(norm*free-Q(3,16))<Q(1,n**4),"an independent old centre under every assignment")
        need(norm*(free-reserved)==Q(3,16*74),"the reference sign is not fixed by hand")
        print("two choices per pair, signed direction, free and referred changes",
              change,float(norm*free),float(norm*reserved),flush=True)


def unscaled_angles(markers):
    """Independently varied instrument angles, in the operator norm of
    the joint readout. Read the original integer source at unequal scales.
    """
    from fractions import Fraction as Q
    state,slope=scene.fixture()
    for n in (8,16,32):
        frame=n**6
        m=frame*n
        T=m*n**6

        @lru_cache(None)
        def raw(x):
            point=state+np.einsum("i,ij->j",np.array(x)/(2*n),slope)
            point[16:64]/=n
            point[64:66]=scene.old.odds(point[64:66])
            return tuple(round(float(v)*(frame if i<16 else m)) for i,v in enumerate(point))
        diff=issued_differences(n,raw,markers,widths=(m,T),frame_width=frame)
        nu=[1]*16+[m//frame]*58
        seat=[frame]*16+[m]*58
        # The 74 raw responses in the same angular gain, without dividing
        # individual rows by the time, multiplicity or observer contrast.
        def slope_at_centre(weights):
            return [Q((dp-dm)*n**2*frame*w,64*(2*T)**4)
                    for (dm,dp),w in zip(diff,weights)]
        out=slope_at_centre(nu)
        expect=[Q((dp-dm)*n**2*base,64*(2*T)**4)
                for (dm,dp),base in zip(diff,seat)]
        bare=slope_at_centre([1]*74)
        need(out==expect and all(out),"the common instrument gain sees all 74 directions")
        need(bare[:16]==out[:16] and [n*v for v in bare[16:]]==out[16:],
             "dropping the repeated addresses hides a factor n")
        span=Q(2,3*frame*sum(nu))
        need(all(Q(2*r,3*sum(nu)*u)==span for r,u in zip(nu,seat)),
             "one raw position per coordinate")
        # The contrast can collapse even at fixed raw operator speed.
        t=Q(1,n**4)
        sine2=4*t*(1-t)
        need(0<sine2<Q(4,n**4),"the unbalanced boundary")
        print("unscaled angles, n, repeats, responding rows, inverse scale, weak speed^2",
              n,n,len(out),float(1/span),float(sine2),flush=True)


def coherent_seam():
    """The same lap and undo can lose the entire field dependence.
    Check with the full two-list operator, then the single-circle formula.
    """
    eye = np.eye(2)
    flip = eye[::-1]
    theta = z/(1-z)
    j = -math.log1p(-z)
    letters = np.indices((2,)*4).reshape(4,-1).T
    def lap(gates):
        shift = np.ones((16,16),dtype=complex)
        for i,gate in enumerate(gates):
            shift *= gate[letters[:,(i+1)%4,None], letters[None,:,i]]
        return shift
    def mix(e):
        return np.sqrt(1-e)*eye + 1j*np.sqrt(e)*flip
    def gram(sh):
        full = np.kron(sh,np.eye(16))
        pair = np.arange(16)*17
        delayed = np.delete(full[:,pair],pair,axis=0)
        return product(delayed.conj().T,delayed)
    def leak(sh):
        return -np.log1p(-z*np.linalg.eigvalsh(gram(sh))).sum()
    for e in (0.,.125,.25,.5,.875,1.):
        V = mix(e)
        price=[]
        for target in (eye,flip):
            g = (V.conj().T,target,eye,V)
            actual = lap(g)
            old = lap((eye,target,eye,eye))
            close(product(actual.conj().T,actual),np.eye(16),"same list returned")
            close(product(*[actual]*4),product(*[old]*4),"same lap at all four starts")
            paths = np.abs(np.diag(actual))**2
            close(gram(actual), np.diag(1-paths),"full loss on the joint contact")
            close(leak(actual),16*j-np.log1p(theta*paths).sum(),"loop feedback")
            close(leak(actual.conj().T),leak(actual),"inverse comparison")
            price.append(leak(actual))
            if e==.5:
                close(np.sort(paths),[0]*12+[.25]*4,"erasure without a late error")
        ratio = math.log1p(theta*(1-2*e)**2/(1+theta*e*(1-e))**2)/j
        close((price[1]-price[0])/(2*j),ratio,"exact gain without phase counting")
        print("coherent seam, error and fraction of source",e,ratio)
    # Perturb each of the four maps freely, also outside the seam family.
    generators = (1j*eye,1j*flip,1j*np.diag([1,-1]),np.array([[0,1],[-1,0]]))
    for target in (eye,flip):
        v = mix(.5)
        gates = (v.conj().T,target,eye,v)
        U = lap(gates)
        F = gram(U)
        P = np.diag(U)
        for i,B in tuples(range(4),generators):
            varied = list(gates)
            varied[i] = B @ gates[i]
            dU = lap(varied)
            dF = -2*np.diag(np.real(P.conj()*np.diag(dU)))
            grad = np.linalg.solve(np.eye(16)-z*F,dF).trace()
            close(grad,0.,"stationary dark response in each independent local direction")
    # No assumption of a common basis, phase, or binary noise here.
    rng = np.random.default_rng(614)
    for size in (2,3,4):
        k=4
        tuples0 = np.indices((size,)*k).reshape(k,-1).T
        exact = np.ones(size**k)
        seen = exact.copy()
        cost = 0.
        for i in range(k):
            perm = np.eye(size)[rng.permutation(size)]
            A = rng.normal(size=(size,size))+1j*rng.normal(size=(size,size))
            Q = np.linalg.qr(np.eye(size)+.23*A)[0]
            B = np.abs(product(Q,perm))**2
            cost += size-(B*perm).sum()
            ids = tuples0[:,(i+1)%k],tuples0[:,i]
            seen *= B[ids]
            exact *= perm[ids]
        need(abs(seen-exact).sum() <= cost+1.e-12,"total local error controls the loop")
        need(abs(np.log1p(theta*seen).sum()/j-exact.sum()) <= theta*cost/j+1.e-12,
             "same bound on the determinant")


def memory_gain():
    """Keep a whole old memory in a common intermediate operation.
    All four cyclic starts must still return the certified answer.
    """
    th = z/(1-z)
    unit = math.log1p(th)
    flip = np.eye(2)[::-1]
    rng = np.random.default_rng(229)
    for case,s in (("literal",2),("real-balanced",2),("memory",2),
                   ("memory",3),("coded",2)):
        eye = np.eye(2*s)
        X = np.kron(flip,np.eye(s))
        U = W = np.eye(s)
        if case=="real-balanced":
            W = np.array([[0,1],[-1,0]])
        if case=="coded":
            W = np.diag([1,-1])
        if case=="memory":
            U,W = [np.linalg.qr(rng.normal(size=(s,s)))[0] for _ in range(2)]
        V = .5*(np.kron(np.eye(2)+flip,U)+np.kron(np.eye(2)-flip,W))
        close(product(V,V.T),eye,"occupy all memory values")
        close(product(V,X),product(X,V),"the lap at the changed seam")
        B = V**2
        left,right = B[:,:s],B[:,s:]
        d = left-right
        gain = np.log1p(th*d*d/(1+th*left*right)**2).sum()/(2*s)
        contrast = abs(d[:s].sum())/s
        best = np.abs(d.sum(axis=1)).sum()/(2*s)
        need(gain+1.e-20 >= th/(1+th)**3*best**2/s and gain<=unit+1.e-20,
             "one old contrast lower bounds the actual gain")
        need((gain==0)==np.array_equal(left,right), "exact loss criterion")
        # This check sums the original closed paths, including zeros.
        cost=[]
        path = np.indices((2*s,)*4).reshape(4,-1)
        for decision in (eye,X):
            p0=np.ones(path.shape[1])
            gates=[V.T,eye,decision,V]
            for i in range(4):
                p0 *= gates[i][path[(i+1)%4],path[i]]**2
                close(product(*(gates[i:]+gates[:i])[::-1]),decision,
                      "every starting address and the complete old mark")
            cost.append(-np.log1p(-z*(1-p0)).sum())
        close((cost[1]-cost[0])/(2*s*unit),gain/unit,
              "price from the actual paths and from the original signed marks")
        if case=="real-balanced":
            need(gain==0 and np.all(B==.25),"no complex phase required")
        if case=="coded":
            need(contrast==0 and best==1 and abs(gain/unit-1)<1.e-14,"a pooled answer can miss a true difference")
        print("common occupied operation, memory, old contrast, relative gain",
              case,s,contrast,best,gain/unit)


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


def old_contact(mode, length, x, y, costs, mu, size):
    """The same unfiltered occupied state, with or without a late audit."""
    from scipy.linalg import hadamard
    need(size == 16 and length == 4 and mode in ("ordinary", "unknown", "timed"),
         "two occupied slots in this clock")
    match = np.arange(size)
    other = match.copy()
    # 5=(AB,AB), 6=(AB,BA). No change of depth, even per marginal.
    other[5], other[6] = 6, 5
    masks = [(other if mode == "unknown" or (mode == "timed" and k % 2 == 0)
              else match)[x] == y for k in range(1, length)]
    labels = np.flatnonzero(np.logical_or.reduce(masks))
    dim = len(labels)
    need(dim == size+2*(mode == "timed"), "joint room of both uses")
    # This is a representation of the successful outputs, not a second
    # transfer in the clock. One fixed decoder for every late question.
    basis = np.eye(dim)
    basis[:size, :size] = hadamard(size)/4.
    tests = [product(basis*((labels >> bit) & 1), basis.T) for bit in range(8)]
    sample = np.sqrt(mu)
    collision = (p**2+p**4)**4
    reference = (mu*(x == y)).reshape(size, size)
    failed = []
    for k, usable in enumerate(masks, start=1):
        arrive = np.flatnonzero(usable)
        need(len(arrive) == size and np.array_equal(usable, masks[-k]),
             "the full return reuses the same physical contacts")
        depth = costs[arrive]
        need(np.array_equal(depth, costs[np.flatnonzero(x == y)]), "same paid depth per name")
        for axis in (0, 1):
            close((mu*usable).reshape(size, size).sum(axis), reference.sum(axis),
                  "all one-list early marginals")
        delivery = np.zeros((dim, size**2))
        # The same pair may arrive with a different phase at a later use.
        signs = 1-2*((k*arrive) % 3 == 1)
        delivery[:, arrive] = basis[:, np.searchsorted(labels, arrive)]*signs
        effect = product(delivery.T, delivery)
        close(effect, np.diag(usable), "projection from actual successful columns")
        close(np.einsum("i,ij,j->", sample, effect, sample), collision, "unfiltered absolute early rate")
        for bit, test in enumerate(tests):
            close(product(test, delivery), delivery*(((size*x+y) >> bit) & 1),
                  "every old bit selectable from the successful message")
        # A single verdict, already issued before choosing either auditor.
        bad = np.count_nonzero(x[arrive] != y[arrive])
        failed.append(bad)
        need(bad == 2*int(not np.array_equal(usable, x == y)), "late choice of auditor")
    need(sum(failed) == {"ordinary": 0, "unknown": 6, "timed": 2}[mode],
         "distinguish a common verdict from holder-specific answers")
    return masks


def opposite_pass(motion, slots, owner, x, xs):
    """V acts on the returned word in the distinguished seat only.
    No order is imposed on the remaining inputs, including the other list.
    Both orientations test the entire lap with no intermediate observation.
    """
    import scipy.sparse as sp
    source = np.arange(len(owner))
    positions = source.copy()
    for _ in range(slots):
        positions = motion[positions]
    before = xs[x,0]
    valid = ((before==1)|(before==2)) & ((owner==1)|(owner==2))
    grant = valid & (xs[x[positions],0]==before)
    copies = len(source)//16
    # The toy test has no marginal grades. Seek exact confirmations.
    one,two = (np.flatnonzero(grant & (owner==s)) for s in (1,2))
    a,b = len(one),len(two)
    k=min(a,b)
    target = source.copy()
    target[one[:k]],target[two[:k]]=two[:k],one[:k]
    need(np.array_equal(target[target],source),"all old names are retrievable")
    need(np.array_equal(target % (len(source)//4),source % (len(source)//4)),
         "only the actual choice of contact is exchanged in this clock")
    inverse=np.argsort(motion)
    hand=target[positions]
    back=hand.copy()
    for _ in range(slots):
        back=inverse[back]
    confirmed = (owner[back]!=owner) & (xs[x[back],0]==before)
    missing=np.count_nonzero(grant & ~confirmed)
    need(missing==abs(a-b) and a%copies==b%copies==0,
         "injective handover on the actual whole turns")
    complete=back.copy()
    for _ in range(slots):
        complete=motion[complete]
    need(np.array_equal(complete,hand),"original addresses at receipt")
    complete=target[complete]
    for _ in range(slots):
        complete=inverse[complete]
    need(np.array_equal(complete,source),"chronological restoration on every output")
    if missing:
        lifted=np.r_[source+len(source)*grant,source+len(source)*(~grant)]
        need(np.array_equal(lifted[lifted],np.arange(2*len(source))) and
             np.all(owner[lifted[:len(source)]%len(source)]==owner),
             "switching an extra flag leaves the old order unchanged")
    gate=sp.csr_matrix((np.ones(len(source)),(target,source)),shape=(len(source),)*2)
    return gate, (a//copies,b//copies,missing//copies)


def relay_check():
    one=np.arange(4)
    found={}
    for plus,minus in tuples((0,1),repeat=2):
        result=complete_birth([one]*3,0,renewal=((plus,minus),))
        counts=result["flow"][0]
        need(counts==(2-2*plus,2-2*minus,2*abs(plus-minus)),
             "full word, opposite old mark, all spectator contexts")
        found[plus,minus]=(result["ones"],counts)
    baseline=found[0,0][0]
    need(all(v[0]-baseline==4*(i+j) for (i,j),v in found.items()),
         "all charges even for unsuccessful handovers")
    print("full turns, occupied states and exact confirmations",result["size"],found,flush=True)


    for u,v in tuples((0,1),repeat=2):
        test=complete_birth([one]*3,0,mode="one answer",renewal=((u,v),))
        need(test["ones"]==found[u,v][0],"same payment for the old test and the added control")
        print("answer before reading, two verdicts, total states, paid modes, coverage and misses",
              u,v,test["size"],test["ones"],test["flow"],flush=True)

    # When the leading bit is forgotten the two opposite deficits cancel.
    # Its two values are actual new B births with different raw masses.
    split=complete_birth([one]*3,0,renewal=((0,1),(1,0)))
    need(split["flow"]==[(2,0,2),(0,2,2)] and split["ones"]==2*found[0,1][0],
         "two independent assignment registers, no cancellation")
    print("one raw prefix, states, p modes, unit modes and unmet questions",
          split["size"],split["middle"],split["ones"],split["flow"],flush=True)


def complete_birth(local, turn, past=None, alternate=None, mode="ordinary", renewal=None):
    """Append a whole issue. Only the current last exchange closes the clock."""
    from scipy import sparse as sp
    alphabet = 4
    length = 2*len(local)
    size = alphabet**len(local)
    records = size**2 * (4*len(renewal) if renewal else 1)
    m = records.bit_length()-1
    ticks = m+length+2
    states = np.arange(records)
    history = (states[:, None] >> np.arange(m-1, -1, -1)) & 1
    costs = m+np.sum(history, axis=1)
    old = past["g"].shape[0]-1 if past is not None else 1
    # Entire alphabet including AA, BB. AB and BA carry the assertion.
    owner,x,y = np.unravel_index(states,(records//size**2,size,size))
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
        dx = shift[x].copy()
        if renewal:
            need(past is None and len(local)==3 and not changed,"the paid two-role control")
            # An extra pair AB/BA names the previous holder. Keep AA,BB too.
            turn_bit=np.array([[0,i,j,0] for i,j in renewal]).reshape(-1)
            swap=turn_bit[owner].astype(bool)
            digit=xs[x,-1]
            dx += (size//4)*np.where(swap&((digit==1)|(digit==2)),3-2*digit,0)
        dest = owner*size**2+size*dx+y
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
    altered = mix*excess/np.sum(mix*excess)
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
                # handoff. The passive identification only appends births.
                rows.extend((past["R"] @ back, sp.csr_matrix(back.shape)))
        else:
            short = r-1+history[::2**(m-r), :r-1].sum(axis=1)
            long = c[::2**(m-r)]
            W = sp.csr_matrix((p**(long-short), (ids, ids//2)), shape=(len(ids), len(ids)//2))
            T = sp.csr_matrix((p**((2*long-short-long)*.5), (ids, ids//2)), shape=W.shape)
            close(np.asarray(W.sum(axis=0)), 1., "raw price at every old address")
            close(err(V @ T-previous), 0., "birth and passive inclusion")
            # Weights distributed to the final names. Normalized column
            # power on this edge must be relative to its recorded split.
            rf = p**(long[index]+costs-c)
            sf = p**(short[index]+costs-(r-1+history[:, :r-1].sum(axis=1)))
            close(rf, mu, "gross codes at changing width")
            close(sf, mu, "old code at changing width")
            cuts.append(with_receipt(on_old(sp.diags(1-ids % 2, dtype=float, format="csr"))))
            transfer.append(with_receipt(on_old(T)))
            detail = (sp.eye(len(ids), format="csr")-T @ T.T) @ V.T
            rows.append(sp.block_diag((sp.csr_matrix((1, 1)), on_old(detail)), format="csr"))
        previous = V

    # Actual handoff to the two issuers. No conditional branch discarded.
    unit = with_receipt(on_old(ident))
    release = mode == "released"
    locked = mode in ("locked","initial","port")
    masks = ([x==y for _ in range(length-1)] if (release or renewal or locked) and length>4 else
             old_contact("ordinary" if release else mode, length, x, y, costs, mu, size))
    if release or renewal or locked:
        masks[length//2-1] = np.ones_like(x,dtype=bool)
    cuts += [unit]+[with_receipt(on_old(sp.diags(mask.astype(int), dtype=float, format="csr")))
                    for mask in masks]+[unit]
    # The second line checks the actual inverse including hidden failure names.
    forward = with_receipt(movement)
    transfer += [unit]+[forward]*len(local)+[forward.T]*len(local)
    if locked:
        # One true order per clock. Test the open preparation on fully
        # occupied pairs, with a late digit and an independently held choice.
        need(len(local)==3 and past is None and not renewal,"one release")
        def flip(slot,control):
            b=xs[x,slot]
            addr=states+np.where((control==2)&((b==1)|(b==2)),
                                 (3-2*b)*4**(2-slot)*size,0)
            need(np.array_equal(addr[addr],states) and np.array_equal(costs[addr],costs),
                 "each assignment is reversible with all raw weights")
            return with_receipt(sp.csr_matrix((np.ones(records),(addr,states)),shape=ident.shape))
        pre=[flip(0,xs[x,1]),flip(1,xs[y,0]),flip(1,xs[x,2])]
        if mode=="port":
            # Two actual contacts at different owners. The holder of the
            # late digit never supplied the polarity. The second receiver
            # gets the polarity pair itself at the open turn.
            def exchange(i,j,live_only=False):
                u,v=xs[x,i],xs[y,j]
                delta=(v-u)*(size*4**(2-i)-4**(2-j))
                if live_only:
                    delta*=np.isin(u,[1,2])&np.isin(v,[1,2])
                addr=states+delta
                need(np.array_equal(addr[addr],states) and np.array_equal(costs[addr],costs),
                     "physical pair exchange, including AA and BB")
                return with_receipt(sp.csr_matrix((np.ones(records),(addr,states)),shape=ident.shape))
            # This small tariff test uses three positions per list. The
            # independent rank allocation is exercised in early_measurement.
            # The old j, not the late digit or either borrowed
            # payload, can influence the first polarity.
            pre=[flip(0,xs[x,2]),exchange(2,0,True),flip(1,xs[x,2])]
            give=exchange(0,1)
            at=m+1+len(local)
            # Use the delivered pair at the receiver. Two non-blank
            # positions are borrowed at this open contact. Neither h
            # decides which one is written. Include all format failures.
            h0,h1,reply=xs[x,1],xs[y,2],xs[y,1]
            live=np.isin(h0,[1,2])&np.isin(h1,[1,2])
            addr=states+np.where(live&(reply==2),(3-2*h0)*size*4,0)
            addr+=np.where(live&(reply==1),3-2*h1,0)
            need(np.array_equal(addr[addr],states) and np.any(addr!=states) and
                 np.array_equal(costs[addr],costs),"nontrivial involution on two occupied pairs")
            mark=with_receipt(sp.csr_matrix((np.ones(records),(addr,states)),shape=ident.shape))
            transfer[at:at]=[give,mark,give.T]
            cuts[at+1:at+1]=[unit]*3
            ticks+=3
        if mode=="initial":
            # Two raw deliveries to the same predictor before the comparison.
            # The unwritten slots (AA, BB) are retained as real rejections.
            addr=xs[y,:2]
            live=((addr==1)|(addr==2)).all(axis=1)
            good=live&((xs[x,:2]==1)|(xs[x,:2]==2)).all(axis=1)
            pick0=2*(live&(addr[:,0]==1))
            pick1=2*(live&((addr[:,1]==2)|bool(turn)))
            open_read=[flip(0,pick0),flip(1,pick1)]
            joint=(open_read[1]@open_read[0]).tocsc()
            dest=joint.indices[1:]-1
            output=np.where(good,(-1)**np.sum(xs[dest//size,:2]!=xs[x,:2],axis=1),0)
            for j in range(2):
                first=(pick0,pick1)[j]
                changed=(xs[dest//size,j]!=xs[x,j])
                need(np.array_equal(changed[good],first[good]==2),"retained old prediction")
            # Sum on B of the whole clock, no conditional postselection.
            close(p*p*np.sum(mu*output),0.,"balanced first slot")
            close(p*p*np.sum(mu*good),p*p*(2*p**3)**4,"address and old slots")
            close(p*p*np.sum(mu*good*(1-pick1)),-turn*p*p*(2*p**3)**4,"second observed sign")
            pre=open_read+list(reversed(open_read))+pre
        transfer[m+1:m+1]=pre
        transfer.extend(reversed(pre))
        cuts[m+2:m+2]=[unit]*len(pre)
        cuts.extend([unit]*len(pre))
        ticks+=2*len(pre)
        if mode=="port":
            # Expose the actual answer first. Return the borrowed cells
            # by a second, separately charged traversal of the same word.
            body=transfer[m+1:]
            need(len(body)==15 and len(cuts[m+2:])==len(body),"receipt is due after the first word")
            transfer.extend(body)
            cuts.extend(cuts[m+2:])
            ticks+=len(body)
    flow=None
    if renewal and mode=="one answer":
        # A provisional return bit, issued on one occupied pair before
        # its reader is chosen. Verify both readers at the same address.
        # The short control has exact marks, no unsettled ordinal.
        need(len(renewal)==1,"one pair of actual contacts")
        u,v=renewal[0]
        seam=len(local)
        enabled=(owner==1)|(owner==2)
        b=xs[x,0]
        readable=enabled&((b==1)|(b==2))
        before=np.arange(records)
        reply=before+np.where(readable&(u==1),(3-2*b)*(size//4)*size,0)
        other=before+np.where(enabled,(3-2*owner)*size**2,0)
        def paid(address):
            need(np.array_equal(address[address],before) and np.array_equal(costs[address],costs),
                 "return with the same gross code")
            return with_receipt(sp.csr_matrix((np.ones(records),(address,before)),shape=ident.shape))
        answer=paid(reply)
        switch=paid(other)
        tour=[forward]*seam+[forward.T]*seam
        checks=[answer]+tour+[switch]+tour+[switch,answer]
        transfer.extend(checks)
        cuts.extend([unit]*len(checks))
        ticks+=len(checks)
        motion=movement.tocsc().indices
        declared=b==xs[x[reply],0]
        count=[]
        for start in (reply,other[reply]):
            end=start
            for _ in range(seam):
                end=motion[end]
            same=xs[x[end],0]==xs[x[start],0]
            delivered=xs[x[end],0]
            need(np.array_equal((same!=declared)[readable],(delivered!=b)[readable]),
                 "return the pre-existing polarity on the visible sign, not in extra memory")
            count.append(int(np.sum(readable&(delivered!=b))))
        need(count==[int(readable.sum()//2)*(u!=v)]*2,
             "each committed bit is checked on both holders")
        flow=(int(readable.sum()),count)
    elif renewal:
        seam=len(local)
        motion=movement.tocsc().indices
        gates,flow=[],[]
        stride=records//len(renewal)
        for j in range(len(renewal)):
            where=slice(j*stride,(j+1)*stride)
            hand,passed=opposite_pass(motion[where]-j*stride,seam,owner[where]-4*j,x[where],xs)
            gates.append(hand)
            flow.append(passed)
        hand=sp.block_diag(gates,format="csr")
        close(hand@mu,mu,"no handover between unequal-depth words")
        exchange=with_receipt(hand)
        at=m+1+seam
        transfer.insert(at,exchange)
        cuts.insert(at+1,unit)
        # The inverse really runs on the new holder. Restore the original
        # packet afterwards, on fully open and individually billed steps.
        transfer.extend([forward]*seam+[exchange.T]+[forward.T]*seam)
        cuts.extend([unit]*(2*seam+1))
        ticks+=2*seam+2
    need(len(cuts) == ticks and len(transfer)+1 == ticks, "one ledger")
    # Last address exchange and incidence identifications (G1)-(G6).
    swap = sp.csr_matrix((np.ones(records), (owner*size**2+size*y+x, states)), shape=ident.shape)
    handoff = with_receipt(on_old(swap))
    R = sp.vstack(rows+[sp.csr_matrix(unit.shape)]*(ticks-m-1), format="csr")
    gauges = [sp.eye(cut.shape[0], format="csr") for cut in cuts[:m+1]]
    gauges.append(unit)
    for gate in transfer[m+1:]:
        gauges.append(gate@gauges[-1])
    if mode=="port":
        need((gauges[m+1+15]-unit).nnz>0,"first answer precedes return of the borrowed cells")
    need((gauges[-1]-unit).nnz==0,"full return before the final exchange")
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
    bare = sp.block_diag([*neutral, *transfer[:m+1], *([unit]*(len(transfer)-m-1))], format="csr")
    closing = R @ handoff
    U = sp.hstack([S, closing], format="csr")
    U0 = sp.hstack([bare, closing], format="csr")
    G = sp.block_diag(gauges, format="csr")
    close(err(G @ U0-U @ G), 0., "field-independent heat on the same clock")
    need(U.shape == full.shape, "no lost columns")
    # Row Gram avoids the large dense intermediate at the last full issue.
    close(err(U @ U.T-full), 0., "unitary including earlier records")
    leave = Q @ U @ P
    if past is not None:
        # On inputs that previously ended an issue, continue with the real
        # paid exchange and append the fresh letters. On outputs leave the
        # old time positions intact. The two embeddings coincide on delays.
        dim = past["size"]
        f = past["g"].shape[0]
        prev = sp.hstack([past["S"], past["R"] @ past["g"]],format="csr")
        oldQ = sp.eye(dim,format="csr")-past["P"]
        oldD = oldQ @ prev @ past["P"]
        literal = sp.eye(full.shape[0],dim,format="csr")
        span = full.shape[0]-unit.shape[0]
        last = back.T @ past["g"]
        T = sp.block_diag((sp.eye(span,dim-f,format="csr"),last),format="csr")
        close(err(T.T@T-sp.eye(dim)),0.,"coherent continuation on all old inputs")
        close(err(U@T-literal@prev),0.,"the new transfer after the actual old exchange")
        close(err(Q@T-literal@oldQ),0.,"delay has the literal old label")
        close(err(leave@T-T@oldD),0.,"one projection for the delayed amplitude")
        close(err(leave.T@T-T@oldD.T),0.,"one projection for the adjoint")
        close(err(leave.T@(leave@T)-T@(oldD.T@oldD)),0.,"old feedback is a reducing part")
        # Undoing the old swap a second time is invisible to the output
        # Gram matrix, but it fails for the actual held input.
        wanted = oldQ @ past["R"] @ past["g"]
        twice = oldQ @ past["R"] @ past["g"].T @ back @ last
        close(err(wanted@wanted.T-twice@twice.T),0.,"the outgoing counts alone miss this")
        need(err(twice-wanted)>.1 and err(leave@literal-literal@oldD)>.1,
             "old phase and transported input are different")
        if mode=="released":
            print("full chronological projection and double-swap defect",
                  full.shape[0],err(twice-wanted),err(leave@literal-literal@oldD))
    # All original columns stay in the price, including the final one.
    # Compose an alternative integral tariff at each stage. No declaration
    # that this raw transfer is unitary. Its polar part is checked separately.
    rate = None
    if release:
        power = np.array([i%3 for i in range(m+length+2)])
        power[-1]=power[m+2]=1
        stage = [c.shape[0] for c in cuts[int(past is not None):]]
        rate = np.repeat(p**power,stage)
        if past is not None:
            rate = np.r_[past["rate"],rate]
        weight = sp.diags(rate,format="csr")
        billed = U @ weight
        raw = Q @ billed @ P
        close(err(G @ U0 @ weight-billed @ G),0.,"charged heat before polar normalization")
        close(err(billed.T@billed-weight@weight) if past is None else
              err(G@weight-weight@G),0.,"stage powers on the actual support")
        close(err(billed@sp.diags(1/rate)-U),0.,"normalized full clocks")
        if past is not None:
            oldBill = oldD @ sp.diags(past["rate"])
            close(err(raw @ T-T @ oldBill),0.,"continued raw detector")
            close(err(raw.T @ T-T @ oldBill.T),0.,"continued raw adjoint")
            other = rate.copy()
            other[-last.shape[0]:] *= p
            not_same = Q @ U @ sp.diags(other) @ P
            need(err(not_same@T-T@oldBill)>.02,"shift of the terminal debit is visible")
        else:
            # Each normalized prefix distribution is correct. Keep the
            # unnormalized yields in the temporal incidence and feedback.
            offset=np.r_[0,np.cumsum(stage)]
            psi=np.zeros(U.shape[0])
            psi[:2]=math.sqrt(p),p
            for j0 in range(len(stage)-1):
                next_psi=billed@psi
                close(np.sum(next_psi**2),p**(2*power[j0]),"one measured normalizer")
                psi=next_psi/p**power[j0]
                close(psi[offset[j0+1]]**2,p,"same issued A at every age")
            close((billed@psi)[0]**2,p**(2*power[-1]+1),"old receipt at closure")
            orbit = billed[offset[:-1],:][:,offset[:-1]].toarray()
            directed = np.eye(len(stage))-orbit
            close(np.linalg.det(directed),1-p**power.sum(),"one cycle defect")
            need(np.linalg.norm(directed@np.ones(len(stage)))>.5,
                 "the price fails comparison as an ordinary incidence on A")
            close(np.linalg.norm((np.eye(len(stage))-
                  U[offset[:-1],:][:,offset[:-1]].toarray())@np.ones(len(stage))),
                  0.,"same comparison at the absolute scale")
            gram0 = raw@raw.T
            diag = gram0.diagonal()
            close(err(gram0-sp.diags(diag)),0.,"charged birth and last columns together")
            predicted = np.zeros_like(diag)
            for i in range(1,m+1):
                delayed = offset[i]+2+2*np.arange(2**(i-1))
                predicted[delayed] = p*p**(2*power[-1])
                predicted[delayed[::2]] += p**(2+2*power[i-1])
            L = len(local)
            gain_raw = 0.
            for i in range(length):
                column=m+1+i
                handed = i%L==0
                width = records-size if handed else 0 if i%L==L-1 else size-4+2*turn
                slice0 = slice(offset[column+1],offset[column+2])
                lost = np.flatnonzero(diag[slice0]>1.e-10)
                need(len(lost)==width,"full turn, count migrations before normalization")
                predicted[offset[column+1]+lost] = p**(2*power[column])
                if not handed and width:
                    gain_raw -= math.log1p(-z*p**(2*power[column]))
            close(diag,predicted,"all terms of the unnormalized archive")
            if L>2:
                # One free scalar multiplying the entire billed word would
                # have an independent, strictly nonzero price derivative.
                s0 = .5
                slope = np.sum(2*s0*z*diag/(1-s0*s0*z*diag))
                need(33*slope>2*(1+s0)/22,"archive beats the full heat derivative bound")
                return dict(j=-np.log1p(-z*diag).sum(),gain=gain_raw,size=full.shape[0])
    # Column-side corruption controls use the shorter single-issue clock.
    # The full row identity and the delayed Gram are checked on every clock.
    if past is None and not renewal:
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
    if past is None and not renewal:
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
    # Swap two equally weighted addresses only on the middle comparison.
    # One of four matches is lost or one of two is gained at each end.
    internal = (old*(size-3) if mode == "timed" else
                sum(size-(4-2*v) for v in turns))
    ones = old*(records//2+records-size)+(length-2)*internal
    if release:
        need(length == 4, "two isolated joint contacts in this short control")
        ones = old*(records//2+2*(records-size))
    if locked:
        passes=2 if mode=="port" else 1
        ones=records//2+passes*(2*(records-size)+(length-4)*internal)
    if renewal:
        entry=records-4*len(renewal)*size
        between=sum(4*size-(4*4-2*(u+v)) for u,v in renewal)
        ones=records//2+2*entry+(length-4)*between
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
                ticks=ticks, gauge=G, size=full.shape[0], rate=rate, flow=flow)


def early_receipt(clock):
    """Both samplings on the same retained open record. No appeal to the
    passive closing map or the completed unitary. The extra charge is a
    hostile control on the data *before* the absolute audit.
    """
    S,g=clock["S"],clock["g"]
    length=clock["ticks"]
    end=g.shape[0]
    v=np.zeros(S.shape[0])
    v[:2]=math.sqrt(p),p
    at_entry=v[0]**2
    need(S.shape[1]+end==len(v),"paid last transfer counted once")
    for _ in range(length-1):
        v=S@v[:S.shape[1]]
    close(np.sum(v[:-end]**2),0.,"all positions at the delivery")
    data=g@v[-end:]
    mu=data**2
    close(mu.sum(),1.,"all old and late names")
    need(np.all(mu>0) and np.count_nonzero(mu)==end,"no discarded terminal comparisons")
    close(mu[0],p,"the old first answer")
    for extra in (0,1):
        # One extra compulsory old letter on the final paid transfer
        # gives r'=p*r and power'=p^2*power there on *all* names.
        raw=(p**extra*data)**2
        total=raw.sum()
        close(raw/total,mu,"simultaneous final questions are blind to the scale")
        late=raw[1:].sum()
        early=at_entry/(at_entry+late)
        close(early,p/(p+(1-p)*p**(2*extra)),"single mixed read")
        close(p*(1-early)/((1-p)*early),total,"raw sum from a ratio")
        need((early>p+1.e-5)==bool(extra),"detect one extra paid letter")
        # Endpoint-specific gain can simulate correct transmission.
        hidden=p**(2*extra)*at_entry
        close(hidden/(hidden+late),p,"independent gain conceals the same loss")
    print("early vs final, stages, terminal names, usual, hidden charge",
          length,end,round(p,10),round(early,10),flush=True)


def repeated_header():
    """Common loss is invisible to normalized delivery. A second whole
    invocation gives a conditional prefix obstruction, even if individual
    prices can change. The Lean proof does not assume a unitary step."""
    from fractions import Fraction as Q
    # Variables are conditional on membership in the respective branches.
    # The argument is independent of the positive relative frequency of A.
    for a0 in (Q(1),Q(2,3),Q(1,5)):
        for alpha in (Q(1,2),Q(3,5)):
            suffix = [Q(1,5),Q(3,10),Q(1,2)]
            both = sum((1-alpha)*s*a0**2 for s in suffix)
            shared = sum((1-alpha)*s*a0 for s in suffix)
            need(both == (1-alpha)*a0**2 and (both == shared) == (a0 == 1),
                 "a common overhead is not two disjoint paid checks")
            need((alpha*a0+both)/a0 == alpha+(1-alpha)*a0,
                 "scaled total prefix bound")
            need(alpha*a0**2/(alpha*a0**2+(1-alpha)*a0**2) == alpha,
                 "one common payment is invisible after normalization")
            need((alpha*a0**2/(alpha*a0**2+(1-alpha)*a0**4) == alpha) == (a0==1),
                 "only full payment preserves the old header under repetition")


def first_receipts():
    """One renewal after each already certified address. Include complex
    unnamed ports and soft returns; do not assume a diagonal working cut.
    """
    p0=p
    I=np.eye(16,dtype=complex)
    D=np.diag([int(i//4==i%4) for i in range(16)])
    angle=.31
    rotation=np.array([[math.cos(angle),1j*math.sin(angle)],
                       [1j*math.sin(angle),math.cos(angle)]])
    U=np.kron(np.kron(rotation,rotation),np.eye(4))

    def weight(A):
        need(abs(np.trace(A).imag)<1.e-11,"real total loss")
        return np.trace(A).real

    def run(P,tests):
        # The launch at every old success is independent of the choice
        # of the next bit. Project only when the next use actually arrives.
        lost=[]
        for start in range(len(P)-1):
            v=I if start==0 else D
            mass=weight(v)
            for j in range(start+1,len(P)):
                v=product(U,v)
                mass -=weight(product(v.conj().T,tests[j],v))
                v=product(I-P[j],v)
            lost.append(mass)
        # Reuse precisely the current readable outputs.  Independent
        # traces of the surviving branches and their full history agree.
        live=I.copy()
        branches=[I]
        deficit=serial=0.
        G=I.copy()
        errors=[]
        J=0.
        bad=clipped=worst=0.
        for j in range(1,len(P)):
            p,q=P[j],I-P[j]
            close(product(p,p),p,"projector")
            close(product(p,D),D,"every old address has a partner")
            prev=P[j-1]
            L=product(q,U,prev)
            J-=np.linalg.slogdet(I-z*product(L.conj().T,L))[1]
            if j==len(P)-1:
                break
            # Current clock test. C may rephase the address but must
            # return the same old word and fixes the next use of that word.
            C=np.diag(np.sqrt(np.diag(tests[j]))*(1j**np.arange(16)))
            close(product(C.conj().T,C),tests[j],"success instrument")
            reuse=product(C,live,C.conj().T)
            wait=product(q,live,q)
            serial+=weight(product(p-tests[j],live))
            branches=[product(U,L,b) for b in branches for L in (C,q)]
            live=product(U,reuse+wait,U.conj().T)
            close(live,sum(product(b,b.conj().T) for b in branches),"complete transcripts")
            deficit=weight(I-live)
            close(deficit,serial,"absolute missing mass in one pass")
            need(weight(p-tests[j])<=serial+1.e-11,"rank and clipping at the same time")
            err=weight(product(p-tests[j],G))
            errors.append(err)
            extra=weight(p-D)
            worst=max(worst,extra)
            bad+=extra
            clipped+=weight(D-tests[j])
            gap=weight(I-G)
            G=product(U,D+product(q,G,q),U.conj().T)
            need(extra-1.e-11<=weight(I-G)<=gap+err+1.e-11,"one step of the deficit")
        close(sum(errors),sum(lost),"next usable answer on the actual first return")
        need(max(clipped,worst)<=sum(lost)+1.e-11,'total clipping and each extra range')
        need(min(lost)>-1.e-11 and bad<=(len(P)-2)*sum(lost)+1.e-10,"total excess rank")
        need(max(worst,clipped/(len(P)-2))<=deficit+1.e-11,"no fresh old word")
        mu=np.diag(np.array([p0**(4+bin(i).count('1')) for i in range(16)]))
        close(weight(mu),1.,"old input masses")
        absolute=1.-sum(weight(product(b,mu,b.conj().T)) for b in branches)
        need(absolute>=deficit*p0**8-1.e-11,"rarest old input")
        return sum(lost),bad,J,deficit

    clean=[I,D,D,D,I]
    loss,bad,val,solid=run(clean,clean)
    close(solid,0.,"entire pass")
    close(loss,0.,"complete first answers")
    soft=D.copy().astype(float)
    soft[0,0]=.4
    excess=run(clean,[I,D,soft,D,I])
    close(excess[0],.6,"one clipped answer")
    twice=run(clean,[I,soft,soft,soft,I])
    need(twice[3]<twice[0] and twice[3]>=.6,"a previous failure never launches again")
    v=(I[:,1]+1j*I[:,3])/math.sqrt(2.)
    E=np.outer(v,v.conj())
    altered=run([I,D+E,D+E,D+E,I],clean)
    j=-math.log1p(-z)
    need(altered[0]>0 and abs(altered[2]-val)<=j*altered[1]+1.e-11,
         "a coherent silent return cannot be counted as a continuation")
    print("first paid use, incomplete, hidden, price difference",
          loss,excess[0],altered[0],altered[2]-val,flush=True)
    print("single passage vs reissued inputs",twice[3],twice[0],altered[3],altered[0])


def delivered_turn():
    """Four actual stations. Enumerate the entire joint working support.
    Earlier birth multiplicities are kept separate, as in (Ск33).
    """
    alphabet = np.arange(4)
    exchange = np.array([0,2,1,3])
    words = np.array(list(tuples(range(4), repeat=4)))
    size = len(words)
    addresses = np.arange(size)
    stationary = np.arange(size)
    swapped = stationary.copy()
    hot = np.ravel_multi_index(((1,1),(1,2),(1,1),(1,1)),(4,)*4)
    swapped[hot] = hot[::-1]
    mass = np.array([bin(int(i)).count('1') for i in addresses])
    need(np.array_equal(mass[swapped],mass), "same early marginal even on the return")
    left, right = np.indices((size,size)).reshape(2,-1)
    table, wrong, hidden, quiet = {}, {}, {}, {}
    for q,r in tuples(range(2),repeat=2):
        local = np.array([(alphabet,exchange)[q],(alphabet,exchange)[r],alphabet,alphabet])
        moved = np.roll(local[alphabet,words],1,axis=1)
        step = np.ravel_multi_index(moved.T,(4,)*4)
        inverse = np.argsort(step)
        need(np.array_equal(step[inverse],addresses) and
             np.array_equal(mass[step],mass), "all occupied transfers already paid")
        progress = [left]
        for link in [step]*4+[inverse]*4:
            progress.append(link[progress[-1]])
        # The actual bit must arrive before it is undone by the inverse.
        need(np.array_equal(words[progress[4]],(alphabet,exchange)[q^r][words[left]])
             and np.array_equal(progress[8],left), "entire turnover and handback")
        missed = (left == right) & (progress[4] != right)
        need(int(missed.sum()) == (240 if q ^ r else 0),
             "a joint-only turn cannot deliver every correction")
        full = np.ones_like(left, dtype=bool)
        for mode, counts in (("issued",table),("fixed",wrong),("timed",hidden)):
            ready = [full]
            for k in range(1,8):
                use = swapped if mode == "fixed" or (mode == "timed" and k%2 == 0) else stationary
                ready.append(full if k == 4 else use[progress[k]] == right)
            ready.append(full)
            need(ready[4][missed].all(), "changed answers reach the second holder in time")
            exits = [np.count_nonzero(x & ~y) for x,y in zip(ready,ready[1:])]
            lost = size-(3 if mode=="timed" else 4-2*(q ^ r))
            need(exits == [size**2-size,lost,lost,0]*2, "two actual working passages")
            counts[q,r] = int(size**2//2 + sum(exits))
            if mode=="issued":
                # Insert a silent active return between two legal returns.
                # From either full release the *first* one is unchanged.
                # A request renewed after it detects all of the hidden mass.
                silent=ready.copy()
                lost_count=0
                for start in (0,4):
                    extra=ready[start+1] & ready[start+3] & ~ready[start+2]
                    silent[start+2]=ready[start+2] | extra
                    need(np.array_equal(extra,
                         (progress[start+2]!=right) & (progress[start+1]==right)
                         & (progress[start+3]==right)), "a two-cycle of the ordered shift")
                    for offset in (1,2,3):
                        todo=ready[start+offset-1].copy()
                        bad=0
                        for stage in range(start+offset,start+5):
                            bad+=int(np.count_nonzero(todo & silent[stage] & ~ready[stage]))
                            todo &= ~silent[stage]
                        need(not todo.any(),"full handover")
                        need(bad==((12 if q==r else 2) if offset==2 else 0),
                             "one first answer misses an entire class of interruptions")
                        lost_count+=bad
                quiet[q,r]=int(size**2//2 + sum(np.count_nonzero(x & ~y)
                    for x,y in zip(silent,silent[1:])))
                need(counts[q,r]-quiet[q,r]==lost_count,
                     "an extra use changes the feedback by its actual rank")
    need(quiet[0,1]-quiet[0,0]==28, "wrong actual source despite all first arrivals")
    print("untested renewal", quiet)
    need(wrong == table and len(set(hidden.values())) == 1, "late audit and timing control")
    for d,e in tuples((0,*issued.OCTET), repeat=2):
        delivery = sum(table[int(c==d),int(c==e)] for c in (0,*issued.OCTET))
        need(delivery == 9*table[0,0]+8*all_claims(d,e), "positive open-turn gain")
    print("every answer on the open turn, fixed matching, timed control", table, wrong, hidden)
    return table[0,1]-table[0,0]


def actual_birth():
    one, exchange = np.arange(4), np.array([0, 2, 1, 3])
    first = complete_birth([one,one,one],0,mode="released")
    second = complete_birth([one,one,exchange],1,mode="released")
    gain = first["gain"]
    close(second["gain"],gain,"measured gain before looking at the answer")
    measured = (second["j"]-first["j"])/gain
    close(measured,2.,"unscaled price differences on complete clocks",2.e-9)
    print("charged temporal and feedback blocks",first["size"],gain,measured,flush=True)
    # Turn disabled and variable decoding are controls, not the delivery schedule.
    for turn in (0,1):
        clock = complete_birth([one,(one,exchange)[turn]],turn,mode="released")
        need((clock["ones"],clock["middle"]) == (608,127), "isolated cuts have zero gain")
    grown=complete_birth([one, one],0,clock,(11, [one,exchange],1),"released")
    need((grown["ones"],grown["middle"])==(608*257,127*257),"complete released stack")
    early_receipt(clock)
    early_receipt(grown)
    ordered_calls(clock)
    ordered_calls(grown,clock["ticks"])
    del grown
    modes = ("ordinary", "unknown", "timed")
    def same_work(c, base):
        need(c["ticks"] == base["ticks"] and c["middle"] == base["middle"]
             and all((c[k]-base[k]).nnz == 0 for k in ("S", "R", "g", "bare", "gauge")),
             "same full paid movement, heat, preparation, return and failure names")
        need((c["P"]-base["P"]).nnz, "the contact really changed")

    tables = {mode: {} for mode in modes}
    first = {}
    for q, r in tuples(range(2), repeat=2):
        schedule = [[one, exchange][q], [one, exchange][r]]
        for mode in modes:
            clock = complete_birth(schedule, q ^ r, mode=mode)
            tables[mode][q,r] = clock["ones"]
            if mode == "ordinary":
                base = clock
            else:
                same_work(clock, base)
            if (q,r) == (1,0):
                first[mode] = clock
    table = tables["ordinary"]
    timed = tables["timed"]
    need(table == tables["unknown"] and len(set(table.values())) == 2, "fixed unknown matching")
    need(len(set(timed.values())) == 1, "timed switch erases the whole field variation")
    for d, e in tuples((0, *issued.OCTET), repeat=2):
        charged = sum(table[int(c == d), int(c == e)] for c in (0, *issued.OCTET))
        erased = sum(timed[int(c == d), int(c == e)] for c in (0, *issued.OCTET))
        need(charged == 9*table[0, 0]+4*all_claims(d, e), "density with all claims")
        need(erased == 9*timed[0,0], "lost signed source with every old claim still delivered")
    print("old receipt, occupied states, partial and full exits", clock["size"], clock["middle"], tables)
    for mode in modes:
        two = complete_birth([one, one], 0, first[mode], (11, [one, exchange], 1), mode)
        t = tables[mode]
        need(two["middle"] == 257*clock["middle"], "old and new partial exits")
        need(two["ones"] == t[1,0]+255*t[0,0]+t[0,1], "independent past slots")
        if mode == "ordinary":
            base = two
        else:
            same_work(two, base)
        print("two successive issues", mode, two["size"], two["middle"], two["ones"])
    return delivered_turn()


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


@lru_cache(8192)
def move(site, axis, length):
    return tuple(x + length*(k == axis) for k, x in enumerate(site))


def issued_source(n, sample, markers, together=None):
    """Convert smooth data to the actual counts, normalize only after subtraction."""
    m, den = n**6, 32*(2*n**12)**4

    @lru_cache(None)
    def base(x):
        point = sample(np.array(x, dtype=float)[None, :]/(2*n))[0].copy()
        point[16:64] /= n
        point[64:66] = scene.old.odds(point[64:66])
        return tuple(round(float(v)*m) for v in point)

    count = issued_differences(n, base, markers, together)
    if together is not None:
        return count*n**5/den
    return np.array([[a*i*m*n*n/den for a, i in zip(row, (-1, 1))] for row in count])


def issued_differences(n, base, markers, together=None, *, widths=None, frame_width=None,
                       separate=False, jump=1, delivery=None, turn_axes=False):
    """Integer differences before division by the gain. The 48 link readings
    are on the four positive outgoing links. Perturb the old bit first.
    The frame can have its own denominator. Its 16 coordinates stay independent.
    """
    origin = (0,)*4
    m, scale = (n**6,n**12) if widths is None else widths
    a = m if frame_width is None else frame_width
    need(n**6 <= a <= m and m % a == 0 and scale >= m*n**6 and scale % m == 0,
         "frame, internal and threshold resolution")
    identity = np.eye(4, dtype=object)
    eta = np.diag([1, -1, -1, -1]).astype(object)
    bases = np.array(scene.old.bases, dtype=int).astype(object)
    zero = np.zeros((5, 5), dtype=object)

    central = {}

    wide = int(scale).bit_length() > 1024
    need(not (wide and turn_axes),"turned probe uses exact integer thresholds")
    bits = int(scale).bit_length()+64
    unit = 1 << bits

    # Intern equal physical transports inside this one experiment. Matrix
    # entries are Python integers. Only identifiers, never hashes of an
    # approximate value, serve as keys for products at the same resolution.
    steps=[]
    starts=[]

    @lru_cache(None)
    def step(coeff, a0, a1, u, v, sign):
        omega = sum((v*B for v, B in zip(coeff, bases)), start=np.zeros((4, 4), dtype=object))
        adj, den = adjugate4(tuple((2*m*identity-sign*omega).flat))
        N = a1*(adj @ (2*m*identity+sign*omega))
        D = a0*den
        g = zero.copy()
        g[:4, :4] = (2*n*a)*N
        g[:4, 4] = sign*(D*np.array(u, dtype=object)+N @ np.array(v, dtype=object))
        g[4, 4] = 2*n*a*D
        if wide:
            g = unit*g//g[4,4]
            need(max(abs(x) for x in g.flat) < 8*unit, 'edge bound')
        else:
            # Homogeneous numerator and denominator have the same divisor.
            g = g//math.gcd(*g.flat)
        steps.append(g)
        return len(steps)-1

    @lru_cache(None)
    def start(entries, y):
        b,D=adjugate4(entries)
        inlet=np.vstack([m*eta @ b.T,np.array(y,dtype=object) @ b.T])
        den=D*(m//a)
        if wide:
            inlet=unit*inlet//den
            need(max(abs(x) for x in inlet.flat)<8*unit, 'inlet bound')
        else:
            common=math.gcd(den,*inlet.flat)
            inlet,den=inlet//common,den//common
        starts.append((b,inlet,den))
        return len(starts)-1

    @lru_cache(2048)
    def half(i,j):
        return steps[i] @ steps[j]

    @lru_cache(4096)
    def report(idx, w1,w2,w3,w4,r,t):
        b,inlet,den=starts[idx]
        # In the wide case all five inputs have errors below 1/unit.
        # Each factor has norm by entries <8; the true column after j
        # products is bounded by 8*40^j. The total error is below 2^30
        # units in four steps. The interval cannot cross a used threshold.
        if wide:
            z=inlet
            for edge_id in (w4,w3,w2,w1):
                z=(steps[edge_id] @ z)>>bits
            col=z[:4]*scale
            column=(col+unit//2)>>bits
            if max(abs(x) for x in (col-unit*column).flat)>=unit//2-(1<<30)*scale:
                for j,i in ((t,r),(r,t)):
                    for pos in range(4):
                        if b[i,pos]:
                            need(abs(col[pos,j]-unit*column[pos,j]) < unit//2-(1<<30)*scale,
                                 'weighted threshold')
        else:
            g=half(w1,w2) @ half(w3,w4)
            top=g[:4] @ inlet
            den*=g[4,4]
            # Conjugate the tie rule as well as the actual signed axes.
            column=oriented_threshold(scale*top,den,turn_axes)
        need(max(abs(v) for v in column.flat) < 8*scale-int(wide), "threshold reserve")
        return b,column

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
            a0, a1 = old(x)[64+A], old(y)[64+A]
            return step(tuple(coeff),a0,a1,tuple(frame(x)[0][:,r]),tuple(frame(y)[0][:,r]),s),y

        @lru_cache(None)
        def inlet_index(x,A):
            return start(tuple(old(x)[:16]),tuple(old(x)[66+4*A:70+4*A]))

        def term(x, r, s, t, u, A):
            key = x, r, s, t, u, A
            if not inc and key in central:
                return central[key]
            w1,x1=edge(x,r,s,A)
            w2,x2=edge(x1,t,u,A)
            w3,x3=edge(x2,r,-s,A)
            w4,x4=edge(x3,t,-u,A)
            need(x4==x,"return to the same address")
            if delivery is not None and not inc and x==origin and {r,t}=={0,1}:
                need(not wide,"exact delivered displacement")
                delivery[A,r,s,t,u]=half(w1,w2)
            b,column=report(inlet_index(x,A),w1,w2,w3,w4,r,t)
            gain = 0
            for i in (r, t):
                j, sign = markers[(r, s), (t, u), i]
                gain += sign*(b[i] @ column[:, j])
            if not inc:
                central[key] = gain
            return gain

        # Exactly the bases whose two orders can change under this one correction.
        total = np.zeros(2,dtype=object) if separate else 0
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
                    if separate:
                        total[A] += term(x, r, s, t, u, A)
                    else:
                        total += term(x, r, s, t, u, A)
        # Minus the variable part of the number of entries in the archive.
        return 2*(2*scale//a)**3*total

    if together is not None:
        need(not separate,"use separate totals for individual probes only")
        # Every changed link meets the origin.
        return experiment(None, 1)-experiment(None, 0)
    result = []
    for k in range(74):
        centre = experiment(k, 0)
        result.append([experiment(k, i*jump)-centre for i in (-1, 1)])
    return result


def mixed_wave(n, i, j, defect=0, *, centres=False):
    """Exact stored integers at a node, link midpoint or boundary in (Ск44).
    defect adds x^2 to f and its own connection. No threshold or test changes.
    """
    m = n**6
    need(n % 2 == 0, "even grid")

    @lru_cache(None)
    def read(x):
        # X,Y are in half steps. The wave is independent of both null axes.
        X,Y=2*i+x[2]+int(centres),2*j+x[3]+int(centres)
        k=2 if centres else 1
        value = (2*k*X*Y+defect*X*X)*(n**4//4)
        v = [0]*74
        v[0], v[4] = m//2+value, -m//2+value
        v[1] = v[5] = v[10] = v[15] = m
        v[64] = v[65] = m
        for start in (16, 40):
            gx, gy = (k*Y+defect*X)*n**4, k*X*n**4
            v[start+1:start+5] = [gx, gy, -gx, -gy]
        return tuple(v)
    return read


def exact_wave(markers):
    for n, i, j, defect in ((64, 0, 0, 0), (64, 2, -3, 0), (128, -3, 5, 0),
                            (256, 9, -11, 0), (64, 2, -3, 1)):
        count = issued_differences(n, mixed_wave(n, i, j, defect), markers)
        nonzero = {(k, side) for k, row in enumerate(count)
                   for side, delta in zip((-1, 1), row) if delta}
        need(len(count) == 74 and all(len(row) == 2 and all(isinstance(v, int) for v in row)
                                      for row in count), "all 148 exact comparisons")
        need(nonzero == (set(tuples((1, 5), (-1, 1))) if defect else set()),
             "curved exact finite solution and broken transverse trace")
        peak,area,missing=local_box(n,count)
        need((peak==0 and not missing) if not defect else missing==[1,5] and area[1]==area[5]==911,
             "the trace defect leaves two unmatched independent requests")
        if defect:
            unit=64*(2*n**12)**4//n**8
            need({k:(b-a) for k,(a,b) in enumerate(count) if a!=b}=={1:-2*unit,5:2*unit},
                 "forgetting which reading was requested hides two opposite defects")
        print("exact wave, node, defect, number of nonzero signed differences",
              n, i, j, defect, len(nonzero), flush=True)

    # The actual joint scale in (Ск86я.5), with f=4xy on the
    # transverse cell centres. Check both signs as integers, including
    # a longitudinal rounding test close to a half-integer.
    for n,i,j,defect in ((1024,-1,0,0),(1024,4,-3,0),(4096,-33,59,0),
                         (16384,190,130,0),(4194304,32767,65531,0),(16384,21,-125,1)):
        T=n**12*math.isqrt(n)
        read=mixed_wave(n,i,j,defect,centres=True)
        count=issued_differences(n,read,markers,widths=(n**6,T))
        nz={(k,sign):v for k,row in enumerate(count) for sign,v in zip((-1,1),row) if v}
        unit=64*(2*T)**4//n**8
        want={(k,sign):sign*unit*orientation for k,orientation in ((1,-1),(5,1)) for sign in (-1,1)}
        need(len(count)==74 and all(len(row)==2 and all(isinstance(v,int) for v in row)
                                    for row in count) and
             set(nz)==(set(want) if defect else set()) and all(v*want[key]>0 for key,v in nz.items()),
             "all charged signed differences, including the signs of the four trace defects")
        need({k:b-a for k,(a,b) in enumerate(count) if a!=b}==({1:-2*unit,5:2*unit} if defect else {}),
             "all 148 integer requests at the joint widths, including a deliberate trace defect")
        print("exact wave at joint widths, node, defect, nonzero signed differences",
              n,i,j,defect,len(nz),flush=True)


def exact_matter_counts(markers):
    """Both signs at one free node, including 48 independent outgoing links.
    Two fixed widths specify the witness. Numbers for the old readouts are
    generated from the seven equations; verification uses integers alone.
    """
    from mpmath import mp
    n, a = 8, 8**6
    m = int(
        "4fa7259b17c3af8f1928995a0be8c09a64500181c564c2547ceb4c88a74f3c1aed7bd92ed325315d376849d9"
        "ca77b60247b954e6e15527264a49ab6ce04121b44ee8a939a63adc6405ecc6b1020ee70ac5575b9bfb82c9c0"
        "a0756ac286bb74061be6f643ac699fed88a05a15b20546c4387d5140c3b8d66b7574a52ec8191fe4483ebb2b"
        "aaecea1b810b2ac64a5b4a08a3b58f58d1d597340a9a77b61bee9e78e02d5101d8f7fbcb3cdfeacedc9fcbd4"
        "a8bc36d9f55bc4e53774fe8019c50383b07cf2f37323119930ca82bfe96d122197f0971df6283cfa5bb1d493"
        "3531ddc1e1aebe7e260168d39a73514ccd8ca2d3a84c1d0a6691c68b638a1e248ae5ccfa21d218c0eeecb4bb"
        "fff492adfcb214eb21ce05d0147dab6e2c8fbf5bd184921b2c24ec46a26f8bb8be3734951c132645ac9a8183"
        "dc2127b52390386d2a3286b47571702406bd2ce022b028f9a4c3846e23b8943e77d93833d99d9e51e274659f"
        "299ee35f97dbb2c849d50b6bff1f88cb82c8e368394ec4771ad7fc6a22d0b4f4672af8cb5fabd98c157b517f"
        "48d559bd8c85f48276716e95add8f547867f87c472b5dcd59d241439db18d089f36a570b816303bf31a9b6e5"
        "b686fd0c0cec306cd1603a05379656552f9730afdae2042d9e6fa249d40ea1df1ec7bf9fd43e2aadb1d4f524"
        "e805e7ed95b3c425f20bcfbfd96b5eac2b43809d6ef32a1c80908c7d2e273d6195de0b20ac8fddfde887a5c2"
        "8e7744dcabcb0f27bc2c39e9ed9fc6e9a536be37fe50e29b7a71aeb5e89bedc0e40e5381880f81cf46af7757"
        "c11bba1f6cd637dfa70a620ce7e9088a4d5a8f3d70c33e4ee771e2f13e9d78656b1036ce66a0b357a03d6784"
        "a0e6ec46d019f414f6a1e22270086f31602dbb634d503f477140e926e7611459afb716ace4bfe4d7ce296c26"
        "f0917cf1381953594b0189fc9976d2e7bcf5125295b4c69e363ef2de77fe97beec90a3d76d2aae7781648dcc"
        "acf59da9be2859405285178a053efd07864e9900bcc3b98132a40570780b99e3e0ebfdf1011b496cb39e52ed"
        "4af0ef7de17ce29c7a23c832439a179327d861bd510ecf09e10e073d23d379703c83b6d27c356c9063436b5b"
        "158cb6e9caa66599c1d9ec07ae2590be0145451a155726ef40eaaba96a4f0d892cd0cf83891ce154639bd848"
        "7edc81ee26ea3aed180ab111b0b740ce9ad8540ed4faa33e13639d7c78b84eec3c853c359dc7f7aa83af8e9a"
        "e144848f3e79ccc4a3e67590e6a5c1340c4e3a1c4300f48f9923fe66b1eabf29528e9ff610d7b02302eef0c7"
        "f97b227db75fa8f23728524f4680ac09597d14cc3bcc5cf9ecd3517b92cced5eeffd2065d5976dc4cbf3c098"
        "09a8745c8a88229bfc93a7f100294126367b70b4271674737144f3cefa4ef8d9b26c62ee2b0a86de5cef5de1"
        "6e40900daf3ea5928295b0c0710dbc67296a7edf7c327c5be73e20326f7728ca5b2364fe0e86721c09ef6dc0"
        "3bbe9bbd7916d5e7c2f16ab64caef5e118cdba063e3b30bcb075b6d07546c1145effc7ecf64c2748eeba6d03"
        "c3ab65f405e76a732be7e45dc3714e4509284be3c2032841c7ac64e1a30d3e07492758368b46f6082ae8f797"
        "57ccf2ff84efb7f0182b161cb55ac05ab07e142b56a5d5f39d35180000", 16)
    R = int(
        "8a4a188238fba1a7c2f334c12e69aad274aff94b0761105defa7e6ca1d816aba7221648a6a7568b9b8569454"
        "20902dcca0b64377f9c47f57925d22a0022dd8bf639f6a0f3b1a3ede1f539de616be2ba175b56a669578b044"
        "62e9b0d9eb916b0690bea52e081efb6b71d39495ff10459ce24213bd9a28fde311df27e5c7191212c81e5fd4"
        "955ceb2dadb63ce8856ec2b0c7cd9b5cba1698bdf74efea946ad800", 16)

    def readings(P, r):
        v = (P+r)**2/(16*P*r)
        c = -(r-1/r)/(1-2*v)
        b = v*c
        D = (2*b*(P+1/P+r+1/r)-2*(P*r-1/(P*r))-4*(P-1/P))/(r-1/r)
        _, e, scale = null_rows(P,r,b,c,D)
        return e, D*scale/2 - mp.mpf(1)/1024, (P,1/P,b,n*c,D,2*(r-1)/(r+1))

    with mp.workprec(m.bit_length()+200):
        P, r = mp.findroot(lambda P,r: readings(P,r)[:2], (mp.mpf('1.026'),mp.mpf('.975')), maxsteps=24)
        need(max(map(abs,readings(P,r)[:2]))*m < mp.ldexp(1,-80), "generator precision")
        w = tuple(int(mp.nint(m*x)) for x in readings(P,r)[2])
    p0, pm, b, c, D, k = w
    need(0 < pm < m < p0 and c > m//2 and b > 0 and D > 0 and k < 0,
         "both fields vary, and the independent connection and origins are nonzero")

    def run(vacuum=False, shifted=False):
        @lru_cache(None)
        def read(x):
            i, j = x[2]//2,x[3]//2
            f = (i*i+j*j)*(a//1024)
            z = [0]*74
            z[0],z[4] = a//2+f,-a//2+f
            z[1]=z[5]=z[10]=z[15]=a
            for A in range(2):
                first=16+24*A
                dy,dx=((m//512)*j,(m//512)*i) if vacuum else (D*j,D*i)
                z[first:first+5]=[0 if vacuum else k,dx,dy,-dx,-dy]
                z[64+A] = m
                if not vacuum:
                    z[first+13],z[first+15]=b,-b
                    z[first+20],z[first+22]=b,-b
                    z[64+A]={1:p0,0:m,-1:pm}[x[0]//2]
                    z[66+4*A]=z[67+4*A]=c
            if shifted and x==(1,0,0,0):
                z[16]+=1
            return tuple(z)
        def issue(move=None):
            return issued_differences(n,read,markers,move,widths=(m,m*R),frame_width=a)
        if not (vacuum or shifted):
            return issue()
        rows=[]
        for z in (1,5):
            row=[]
            for side in (-1,1):
                d=[0]*74
                d[z]=side
                row.append(issue({(0,)*4:d}))
            rows.append(row)
        return rows

    count = run()
    need(count == [[0,0]]*74, "all 148 actual prices, with matter")
    bare = run(vacuum=True)
    unit = 32*(2*m*R)**4
    for expected,row in zip((-1,1),bare):
        for s,d in zip((-1,1),row):
            need(abs(4*s*d*a*n*n-expected*unit)*10**12 < unit,
                 "changing matter must change the comparison")
    wrong = run(shifted=True)
    need(all(x for row in wrong for x in row), "one wrong sign at one outgoing link")
    print("both matter columns, bits, exact endpoints, two controls",
          m.bit_length(),R.bit_length(),148,4,4,flush=True)


def separated_scales(markers):
    """Check the same integer issuer at separated input and output resolutions.
    Run an exact rational wave and change its transverse trace. The much larger
    simultaneous approximations for matter are proved, not enumerated here.
    """
    n, i, j = 64, 2, -3
    M, R = n**32, n**14
    for defect in (0,1):
        x = mixed_wave(n,i,j,defect)
        def read(site):
            return tuple(v*(M//n**6) for v in x(site))
        def collect(move=None):
            return issued_differences(n, read, markers, move, widths=(M,M*R))
        count = collect()
        v = read((0,)*4)
        tests = [(1,1),(v[0]*n*n//M,v[4]*n*n//M)]
        need(tests[1][0]-tests[1][1]==n*n, "independent v directions")
        joint=[]
        for a,b in tests:
            for sign in (-1,1):
                row = [0]*74
                row[1],row[5] = sign*a,sign*b
                joint.append(collect({(0,)*4:row}))
        single = {(p,s) for p,row in enumerate(count) for s,z in zip((-1,1),row) if z}
        need(single==(set(tuples((1,5),(-1,1))) if defect else set()), "separate scales")
        need(not any(joint[:2]) and all(bool(z)==bool(defect) for z in joint[2:]),
             "the relative v probe still sees an unsupported Ricci component")
        if defect:
            need(count[1][0] != count[1][1] and count[5][0] != count[5][1],
                 "unbalanced signed comparisons outside the solution")
        print("independent v moves, changed trace, nonzero endpoints",
              defect, len(single),sum(map(bool,joint)))


def null_rows(P, r, b, c, D):
    """Three independent rows per ruler, one contribution to the frame row,
    and the common coefficient relating the link to the two transverse slopes.
    D is the mean transverse derivative of the *input link*, before elimination.
    """
    dp, dr = P-1/P, r-1/r
    sp, sr = P+1/P, r+1/r
    A = 4*(sr+2)
    row = [-b+c*(P+r)**2/(16*P*r), (c-2*b+dr)/4,
           -(D*dr-2*b*(sp+sr)+2*(P*r-1/(P*r))+4*dp)/16]
    e = -(D*(A-c*dr)+2*b*c*(sp+sr-4)-8*b*dr-4*c*dp-2*c*(P/r-r/P))/16
    return row, e, (A+c*dr)/16


def closed_rows(P, r, b, c, F):
    scale = null_rows(P, r, b, c, 0)[2]
    rows, e, _ = null_rows(P, r, b, c, 2*F/scale)
    return rows, e, 1/scale


def layer_rows(old, now, future):
    """b and c live at vertices, positive longitudinal links carry P,r
    and the transverse gradient. w=(1+r) tr(gradient)/4."""
    Pm,rm,bm,cm,wm=old
    P,r,b,c,w=now
    bn,cn=future[2:4]
    v=wm/rm
    B=-b+(cm*(1+Pm/rm)+cn*(1+r/P))/16
    C=c-2*b+r-1/rm
    Y=-w+v+bm*(1/rm+1/Pm)+bn*(P+r)-P*r-2*P+2/Pm+1/(Pm*rm)
    E=-4*(w+v)+4*b*c+4*(bn*r-bm/rm)+cm*Pm/rm-cn*r/P+c*(1/(Pm*rm)-P*r)
    F=((4+cn)*w+(4-cm)*v)/16
    return B,C,Y,E,F


def wave_jets():
    import sympy as sy
    h=sy.symbols('h')
    def base(t):
        a,d,bb,cc,rr,ww=sy.symbols(f"a{t} d{t} b{t} c{t} r{t} w{t}")
        def v(j):
            P=1+h*a+h**2*(a*a/2+(j+sy.Rational(1,2))*d)
            r=1-h*a+h**2*(rr-j*d)
            b=h*a+h**2*(bb+j*d)
            c=4*h*a+h**2*(cc+4*j*d)
            w=h**2*ww
            return P,r,b,c,w
        out=layer_rows(v(-1),v(0),v(1))
        coeffs=[]
        for item in out:
            poly=sy.series(item,h,0,3).removeO().expand()
            need(poly.subs(h,0)==0 and poly.coeff(h)==0,"no zeroth/first order row")
            coeffs.append(poly.coeff(h,2))
        return [bb,cc,rr,ww],coeffs
    s,f=base("a")
    t,g=base("b")
    A,d,B,e=sy.symbols("aa da ab db")
    curvature=sy.Rational(3,2)*(A**2+B**2)
    free=[0,0,(A**2-d)/2,curvature,0,0,(B**2-e)/2,curvature]
    folds=f[:3]+g[:3]+[f[3]+g[3],f[4]-g[4]]
    need(all(sy.expand(item.subs(dict(zip(s+t,free))))==0 for item in folds),
         "all terms through the second order, including independent time derivatives")
    need(sy.Matrix(folds).jacobian(s+t).det()!=0,"higher orders use this same matrix")


def layer_symbol():
    import sympy as sy
    z=sy.symbols('z',nonzero=True)
    h=sy.Symbol('h')
    r,p,b,c,w=sy.symbols('s p b c w')
    cols=[r,b,c,w,p]
    vectors=lambda y:[1+h+y*p,1-h+y*r,h+y*b,4*h+y*c,y*w]
    # expansion linearized at the exact uniform solution modulo h²
    vals=layer_rows(vectors(1/z),vectors(1),vectors(z))
    J=sy.Matrix(vals).jacobian(cols).subs({x:0 for x in cols})
    Z=sy.Matrix.vstack(sy.Matrix.hstack(J[:3,:4],sy.zeros(3,4),J[:3,4:]),sy.Matrix.hstack(sy.zeros(3,4),J[:3,:4].subs(h,0),sy.zeros(3,1)),sy.Matrix.hstack(J[3:4,:4],J[3:4,:4].subs(h,0),J[3:4,4:]),sy.Matrix.hstack(J[4:,:4],-J[4:,:4].subs(h,0),J[4:,4:]))
    L=Z.subs(h,0)
    M=L[:,:8]
    X=(z+1/z)/2
    A=1+1/z
    L1=1+X**2-X/2
    L2=(1+X+X**2)/2
    need(sy.cancel(M.det()+2*A**4*L1*L2)==0,"odd cyclic null system")
    even=M.subs(z,-1)
    need(even.rank()<8,"the alternating mode must not be inverted")
    u0=(-M.inv()*L[:,8]).applyfunc(sy.factor)
    u1=(-M.inv()*Z.diff(h).subs(h,0)*u0.col_join(sy.ones(1,1))).applyfunc(sy.factor)
    v=(J[4:,:4].subs(h,0)*u1[:4,:]+J[4:,:].diff(h).subs(h,0)*u0[:4,:].col_join(sy.ones(1,1)))[0]
    # Input P in one field, derivative of the full trace profile.
    # For any odd auxiliary period the inverse at zero exists.
    v=sy.factor(v)
    nv,dv=sy.fraction(v)
    coeff=sy.Poly(sy.cancel(nv/(z+1)),z).all_coeffs()
    total=sum(map(abs,coeff))
    large=max(map(abs,coeff))
    need(large>total-large and sy.cancel(v.subs(z,1)-sy.Rational(3,2))==0,
         "one nonzero response on every odd mode")
    # The denominator comes from the same nonsingular linear system.
    detpoly=z**8*M.det()
    need(sy.rem(sy.expand(sy.cancel(detpoly)**2),dv,z)==0,"all denominator roots covered")
    print("profile numerator, dominant and all other coefficients",large,total-large,flush=True)


def varying_wave(markers):
    """The actual moving layer equations on an auxiliary odd cycle.
    Full roots converge to two moving fields and a changing free polarisation.
    Use the even-cycle negative control in layer_symbol, not a mode cutoff.
    """
    def simulate(n):
        h=1/n
        count=n//4+1
        u=np.arange(count)*h
        phase=2*math.pi*np.arange(count)/count
        slope=np.array([.10+.03*np.sin(phase),-.07+.04*np.cos(phase)])
        Phi=np.array([.10*u-(.03*h*count/(2*math.pi))*np.cos(phase),
                      -.07*u+(.04*h*count/(2*math.pi))*np.sin(phase)])
        P=np.exp(np.roll(Phi,-1,axis=1)-Phi)
        P[:,-1]*=np.exp(h*count*np.array([.1,-.07]))
        F=.75*np.sum(slope**2,axis=0)
        def left(z): return np.roll(z,1,axis=-1)
        def right(z): return np.roll(z,-1,axis=-1)

        # Only A=1+shift^{-1} depends on the length of the cycle.
        def alternate(z,coef=1.):
            if np.isscalar(coef): coef=np.ones_like(z)
            q=0.
            d=1
            for j in range(count):
                q=z[...,j]-coef[...,j]*q
                d=-coef[...,j]*d
            ans=np.empty_like(z)
            prev=q/(1-d)
            for j in range(count):
                prev=z[...,j]-coef[...,j]*prev
                ans[...,j]=prev
            return ans

        def linv(z,role):
            # Laurent inverse via the two uniformly summable powers.
            def T(x):
                v=right(right(x))+left(left(x))
                if role==0:
                    return .125*(v+2*(right(x)+left(x)-x))
                return (v-right(x)-left(x))/6
            x=z
            for _ in range(66):
                x=z-T(x)
            return x if role==0 else (2/3)*x

        def solve(rhs):
            d,k,y,energy,frame=rhs
            X=lambda v: .5*(left(v)+right(v))
            inner=y+k+4*X(d)-2*d
            def modes(v):return np.array([(v[0]+v[1])/2,(v[0]-v[1])/2])
            def sectors(v):return np.array([v[0]+v[1],v[0]-v[1]])
            m=modes(d)
            w0=alternate(np.array([-energy/8,2*frame]))
            w0[0]+=m[0]-right(m[0])
            off=modes(inner)+w0-left(w0)
            coord=np.array([linv(off[j],j) for j in range(2)])
            diff=X(coord[0])-coord[0]
            w0[0]+=(right(diff)-diff)/4
            w=sectors(w0)
            c=sectors(coord)
            b=X(c)/4-d
            s=alternate(k+2*b-c)
            return np.array([s,b,c,w])

        def remainder(sol):
            r,b,c,w=sol
            records=np.array([P,r,b,c,w])
            d,k,y,energy,frame=layer_rows(left(records),records,right(records))
            return d,k,y,sum(energy-c*y),frame[0]-frame[1]

        sol=np.array([1-h*slope,h*slope,4*h*slope,np.array([2*h*h*F]*2)])
        for _ in range(8):
            rem=remainder(sol)
            sol-=solve(rem)
        rem=remainder(sol)
        err=max(np.abs(row).max() for row in rem)
        r,b,c,w=sol
        records=np.array([P,r,b,c,w])
        got=layer_rows(left(records),records,right(records))[4]
        rel=np.abs(got/h**2-F).max()
        # For any two independent trace-free transverse coefficients.
        data=np.array([.12+.02*np.sin(2*phase),.41-.07*np.cos(phase)])
        form=(4+right(c))/16
        mix=(4-left(c))/(16*left(r)*form)
        free=[]
        for ask in data:
            fill=alternate(ask*h**2/form,mix)
            free.append(fill)
            close(form*(fill+mix*left(fill)),ask*h**2,"free moving metric")
        need(err < 3.e-14 and np.ptp(got[0]/h**2)>.003,"all moving equations at once")
        if n<=128:
            from fractions import Fraction as Q
            # Read these actual three neighbouring slices as integer
            # settings. No real arithmetic enters the final comparisons.
            m=n**6
            centre=(count//3,-n//16,n//16)
            @lru_cache(None)
            def read(x):
                j=centre[0]+x[0]//2
                X,Y=(centre[i-1]+x[i]/2 for i in (2,3))
                f=(got[0,j]*(X**2+Y**2)+h*h*(data[0,j]*(X**2-Y**2)+2*data[1,j]*X*Y))
                val=[0.]*74
                val[0],val[4]=.5+f,-.5+f
                val[1]=val[5]=val[10]=val[15]=1.
                for a in range(2):
                    k=16+24*a
                    rho=r[a,j]
                    d=w[a,j]
                    v0,v1=(term[a,j] for term in free)
                    gx=2*((d+v0)*X+v1*Y)/(1+rho)
                    gy=2*((d-v0)*Y+v1*X)/(1+rho)
                    val[k:k+5]=[2*(rho-1)/(rho+1),gx,gy,-gx,-gy]
                    val[k+13],val[k+15]=b[a,j],-b[a,j]
                    val[k+20],val[k+22]=b[a,j],-b[a,j]
                    val[64+a]=math.exp(Phi[a,j])
                    val[66+4*a]=val[67+4*a]=c[a,j]*n
                return tuple(round(float(v)*m) for v in val)
            d=issued_differences(n,read,markers)
            largest=max(Q(abs(x)*n**8,32*(2*n**12)**4) for pair in d for x in pair)
            need(0<largest<8*Q(1,n**4),"all 148 actual changes for moving profiles")
            print("moving layer signed comparisons",n,float(largest),flush=True)
        return float(err),float(rel)

    out=[simulate(n) for n in (64,128,256,512)]
    need(out[3][1]<out[2][1]<out[1][1]<out[0][1],"moving curvature converges")
    print("odd layers, unrounded defect, curvature error",out,flush=True)


def wave_variation():
    """Vary before restricting. The loop product transports to its first corner.
    Work in a null basis, in lattice units, with a free transverse quadratic
    and a free two by two transverse connection gradient. Check every row.
    """
    from sympy.polys.rings import ring
    from sympy.polys.domains import QQ
    import sympy as sy
    media="r,ri,p,pi,D,E,U,V".split(",")
    site="b,c,F,G,W".split(",")
    layers={-1:"m",0:"",1:"n"}
    names = ["X","Y"]+[v+suffix for k,suffix in layers.items() for v in site+(media if k<1 else [])]
    R,*syms=ring(",".join(names),QQ)
    letter=dict(zip(names,syms))
    X,Y=letter["X"],letter["Y"]
    def layer(u,fields):
        return [letter[v+layers[u]] for v in fields]
    metric = np.array([[0,1,0,0],[1,0,0,0],[0,0,-1,0],[0,0,0,-1]], dtype=object)
    eye = np.eye(4, dtype=object)
    origin = (0,)*4
    half = R.one/2

    @lru_cache(None)
    def node(x):
        i, j = X+x[2], Y+x[3]
        b,c,F,G,W=layer(x[0],site)
        f = F*i*i+G*j*j+W*i*j
        frame, inv = eye.copy(), eye.copy()
        frame[1,0], inv[1,0] = f, -f
        Z = np.vstack((metric, [0,c,0,0])) @ inv.T
        return frame, inv, Z, i, j

    @lru_cache(None)
    def edge(x, k, sign):
        y = move(x, k, sign)
        frame, _, _, i,j = node(x)
        b=layer(x[0],['b'])[0]
        a, ai, fx, fy, ratio = 1, 1, 0, 0, 1
        if k == 0:
            r,ri,p0,pi,D,E,U,V=layer(min(x[0],y[0]),media)
            dx,dy=D*i+U*j,E*j+V*i
            a, ai, ratio = (r, ri, p0) if sign == 1 else (ri, r, pi)
            fx, fy = sign*dx*(1+a)*half, sign*dy*(1+a)*half
        elif k == 2:
            fx = sign*b
        elif k == 3:
            fy = sign*b
        rot = np.array([[ai,0,0,0], [ai*(fx*fx+fy*fy)*half,a,fx,fy],
                        [ai*fx,0,1,0], [ai*fy,0,0,1]], dtype=object)
        top = rot*ratio
        g = np.eye(5, dtype=object)
        g[:4,:4] = top
        g[:4,4] = (frame[:,k]+top @ node(y)[0][:,k])*(sign*half)
        return x, y, k, sign, g

    frame = np.zeros((4,4), dtype=object)
    shift = np.zeros(4, dtype=object)
    log_scale = 0
    link = np.zeros((4,4,4), dtype=object)
    # All four possible corners for the site. This includes every loop
    # incident at any of the four independent positive links, once.
    for (i,j),(s,t),(m,n) in tuples(permutations(range(4),2), tuples((-1,1),repeat=2),
                                     tuples((0,1),repeat=2)):
        x = move(move(origin, i, -s*m), j, -t*n)
        _, B, Z, _, _ = node(x)
        J = np.zeros_like(frame)
        J[i,j], J[j,i] = s*t, -s*t
        path, products, y = [], [np.eye(5,dtype=object)], x
        for k, sign in ((i,s),(j,t),(i,-s),(j,-t)):
            line = edge(y, k, sign)
            path.append(line)
            y = line[1]
            products.append(products[-1] @ line[-1])
        need(x == y, "both orders start and end at the same place")
        H = products[-1]
        A = B @ H[:4] @ Z
        if x == origin:
            # Both occurrences of the inverse frame, as well as its determinant.
            frame += B.T @ (eye*(A*J).sum()+J @ (A-A.T))
            shift += B.T @ J.T @ B @ H[:4,4]
        grad = np.zeros_like(H)
        grad[:4] = B.T @ J @ Z.T
        suffix = np.eye(5,dtype=object)
        for pos in reversed(range(4)):
            x0, x1, k, sign, g = path[pos]
            if origin in (x0,x1):
                top = g[:4,:4]
                d = products[pos].T @ grad @ suffix.T
                z = d[:4,4]*(sign*half)
                q = d[:4,:4]+np.outer(z, node(x1)[0][:,k])
                if x0 == origin:
                    frame[:,k] += z
                if x1 == origin:
                    frame[:,k] += top.T @ z
                log_scale += (q*top).sum()*(1 if x1 == origin else -1)
                # Left variations in all six independent directions.
                # Differentiate the inverse traversal of this same link.
                if (x0 if sign == 1 else x1) == origin:
                    link[k] += metric @ (q @ top.T if sign == 1 else -top.T @ q)
            suffix = g @ suffix
    link = link-link.transpose(0,2,1)
    # Compare polynomial identities, including the zero entries. Only the
    # two inverse ratios have so far been treated as separate symbols.
    # The gradient and the transverse frame profile may change on each
    # layer. In particular neither neighbour is silently identified.
    s=dict(zip(names,sy.symbols(names)))
    swaps={s[v+'i'+suffix]:1/s[v+suffix] for v in ('p','r') for suffix in ("","m")}

    def record(end):
        P,r,b,c,d,e=(s[k+end] for k in ("p","r","b","c","D","E"))
        return P,r,b,c,(1+r)*(d+e)/4

    rows=layer_rows(record("m"),record(""),(0,0,s["bn"],s["cn"]))
    first,second,third,energy,mean=rows

    def carried(k):
        return ((4+s["cn"])*(1+s["r"])*s[k]+
                (4-s["cm"])*(1+1/s["rm"])*s[k+"m"])/32

    x,y=s["X"],s["Y"]
    need(sy.cancel(2*mean-carried("D")-carried("E"))==0,"trace of the moving link")
    expected = {(0,1): (energy-s["c"]*third)/8, (0,): third/8, (1,0,1): first,
                (2,1,2): second/4, (3,1,3): second/4,
                (1,1,2): (s["F"]-carried("D"))*x+(s["W"]/2-carried("U"))*y,
                (1,1,3): (s["G"]-carried("E"))*y+(s["W"]/2-carried("V"))*x}
    total = 0
    for array in (frame, shift, link, np.array(log_scale,dtype=object)):
        for pos in np.ndindex(array.shape):
            if len(pos)==3 and pos[1]>=pos[2]:
                continue
            val=sy.cancel((R.one*array[pos]/32).as_expr().subs(swaps))
            diff=sy.cancel(val-expected.get(pos,0))
            need(diff==0, f"independent moving layers {pos}: {diff}")
            total+=1
    need(total == 45 and 2*total-16 == 74, "a common frame and two independent sectors")

    P,r0,bb,cc,A=(s[v] for v in ("p","r","b","c","D"))
    w=(1+r0)*A/2
    layer=(P,r0,bb,cc,w)
    first,second,third,energy,mean=layer_rows(layer,layer,layer)
    rr,ee,scale=null_rows(P,r0,bb,cc,A)
    for v,q in zip([first,second/4,third/8,(energy-cc*third)/8,2*mean],rr+[ee,scale*A]):
        need(sy.cancel(v-q)==0,"constant limit of three distinct layers")
    print("moving layers, all site, link and matter equations",2*total-16,flush=True)

    # Now and only now add the frame equations. The two source amplitudes
    # can differ. Compute the first two derivatives of the implicit solution.
    a0, a1 = sy.symbols("a0 a1")
    p1, p2, r1, b1, c1, r2, b2, c2, f = sy.symbols("p1 p2 r1 b1 c1 r2 b2 c2 f")
    free = [r1,b1,c1,r2,b2,c2,f]
    base = {p1:1,p2:1,r1:1,r2:1,b1:0,b2:0,c1:0,c2:0,f:0}
    one, e1, _ = closed_rows(p1,r1,b1,c1,f)
    two, e2, _ = closed_rows(p2,r2,b2,c2,f)
    eq = sy.Matrix(one+two+[e1+e2])
    jac = eq.jacobian(free).subs(base)
    need(eq.subs(base).is_zero_matrix and jac.det() == -sy.Rational(9,256),
         "joint implicit branch")
    force = eq.jacobian([p1,p2]).subs(base)
    first = -jac.inv()*force*sy.Matrix([a0,a1])
    vel = sy.Matrix([a0,a1,*first])
    second = sy.Matrix([(vel.T*sy.hessian(t,[p1,p2,*free])*vel)[0] for t in eq]).subs(base)
    second = -jac.inv()*(second+force*sy.Matrix([a0**2,a1**2]))
    need(list(first) == [-a0,a0,4*a0,-a1,a1,4*a1,0] and
         list(second) == [a0**2,0,0,a1**2,0,0,3*(a0**2+a1**2)/2],
         "the transverse source follows from the common frame equation")


def center_rows(h):
    # All ordered marked loops incident to a chosen node, including the
    # starts other than the node. The same loops cover all outgoing links.
    e = np.eye(4,dtype=int)
    words = np.array([(r,t,s,u,i,j,a) for r,t in permutations(range(4),2)
                      for s,u in tuples((-1,1),repeat=2)
                      for i,j,a in tuples((0,1),repeat=3)])
    r,t,s,u,i,j,label=words.T
    rows=np.arange(len(label))
    dx,dy=s[:,None]*e[r],u[:,None]*e[t]
    x=-i[:,None]*dx-j[:,None]*dy
    nodes=np.stack((x,x+dx,x+dx+dy,x+dy),axis=1)
    nodes2=2*nodes
    mids=nodes+np.roll(nodes,-1,axis=1)
    # Do all contractions on the very same samples, even at an attachment
    # or outgoing edge used by several shifted loops.
    pt,inv=np.unique(np.vstack((nodes2.reshape(-1,4),mids.reshape(-1,4))),axis=0,return_inverse=True)
    vi,mi=inv.reshape(2,-1,4)
    node=vi.reshape(-1)
    nxt=np.roll(vi,-1,axis=1).reshape(-1)
    mid=mi.reshape(-1)
    ax=np.stack((r,t,r,t),axis=1).ravel()
    sign=np.stack((s,u,-s,-u),axis=1).ravel()
    scalar=64+label.repeat(4)
    cols=16+(scalar-64)*24+6*ax
    old=np.flatnonzero((pt==0).all(axis=1))[0]
    enter=node==old
    leave=nxt==old
    use=(pt[mid]==e[ax]).all(axis=1)
    start=vi[:,0]==old
    basis=np.array(scene.old.bases)
    eta=np.diag([1.,-1.,-1.,-1.])
    def tr(m):
        return m.swapaxes(-1,-2)
    def dot(a,b):
        return np.einsum("...ij,...jk->...ik",a,b)
    def outer(a,b):
        return a[...,None]*b[...,None,:]
    def grad(Y):
        # Direct first variation of the signed pre-threshold sum. Omega
        # is in physical units here. The two scalars are the ratios ell.
        y=np.zeros(74,dtype=Y.dtype)
        E=Y[:,:16].reshape(-1,4,4)
        b=np.linalg.inv(E)
        x0=vi[:,0]
        C=outer(b[x0,r],b[x0,t])
        C=(C-tr(C))*((s*u)*np.linalg.det(E[x0]))[:,None,None]
        B=np.empty((len(r),5,4),dtype=Y.dtype)
        B[:,:4]=eta
        B[:,4]=Y[x0[:,None],66+4*label[:,None]+np.arange(4)]
        coeff=Y[mid[:,None],cols[:,None]+np.arange(6)]
        shift=sign*h/2
        inv=np.linalg.inv(e-shift[:,None,None]*np.einsum("na,aij->nij",coeff,basis))
        ratio=Y[nxt,scalar]/Y[node,scalar]
        linear=(2*inv-e)*ratio[:,None,None]
        a0,a1=E[node,:,ax],E[nxt,:,ax]
        g=np.zeros((len(node),5,5),dtype=Y.dtype)
        g[:,:4,:4]=linear
        g[:,:4,4]=shift[:,None]*(a0+np.einsum("nij,nj->ni",linear,a1))
        g[:,4,4]=1
        gs=g.reshape(-1,4,5,5)
        pre=[np.eye(5)]
        for a in range(4):
            pre.append(dot(pre[-1],gs[:,a]))
        diff=(pre[-1]-np.eye(5))[:,:4]
        D=dot(diff,B)
        adj=np.zeros_like(pre[-1])
        adj[:,:4]=dot(C,tr(B))
        base=np.einsum("nij,nij->n",C,D)[:,None,None]*e-dot(C,tr(D))-dot(tr(C),D)
        eg=dot(base[start].sum(axis=0),b[old].T)
        dy=np.einsum("ni,nij->nj",diff[:,:,4],C)
        for a in (0,1):
            y[66+4*a:70+4*a]=dy[start&(label==a)].sum(axis=0)
        dg=np.empty_like(gs)
        for a in (3,2,1,0):
            dg[:,a]=dot(tr(pre[a]),adj)
            adj=dot(adj,tr(gs[:,a]))
        dg=dg.reshape(-1,5,5)
        dp=dg[:,:4,4]*shift[:,None]
        dt=dg[:,:4,:4]+outer(dp,a1)
        dl=np.einsum("nij,nij->n",dt,linear)
        np.add.at(y,scalar[leave],dl[leave]/Y[old,scalar[leave]])
        np.add.at(y,scalar[enter],-dl[enter]/Y[old,scalar[enter]])
        np.add.at(eg.T,ax[enter],dp[enter])
        np.add.at(eg.T,ax[leave],np.einsum("nji,nj->ni",linear[leave],dp[leave]))
        y[:16]=eg.ravel()
        vv=tr(inv[use])
        dw=dot(vv,dot(dt[use],vv))
        rates=np.einsum("nij,aij->na",dw,basis)*(sign[use]*h*ratio[use])[:,None]
        np.add.at(y,cols[use,None]+np.arange(6),rates)
        return y/(32*h*h)

    return h*pt/2,grad


def eager_correction(n,markers):
    h=1/n
    points,grad=center_rows(h)
    sample=initial_field()
    data=sample(points)
    data[:,64:66]=scene.old.odds(data[:,64:66])
    before=grad(data)
    actual=issued_source(n,sample,markers).mean(axis=1)
    actual[16:64]*=h
    need(np.max(abs(before-actual))<1/n**4,
         "the 74 off-shell rows use the original ordered transports")
    # No perturbation of any frame or scalar reading. First allow the 56
    # values of omega and y. The other 18 columns change only first jets.
    F=data[np.flatnonzero((points==0).all(axis=1))[0],:16].reshape(4,4)
    eta=np.diag([1.,-1.,-1.,-1.])
    ans=np.zeros((74,)+data.shape)
    ans[np.arange(56),:,np.r_[16:64,66:74]]=1
    I=np.eye(4)
    for i,j in tuples(range(4),repeat=2):
        X=np.outer(I[i],I[j])
        r0=np.einsum("ia,jb->ijab",I,X)
        raw=r0-r0.swapaxes(0,1)
        curvature=(raw-raw.swapaxes(2,3))
        raise_lower=np.einsum("ia,jb,uvij,uk,vl->klab",eta,eta,curvature,F,F)
        change=np.einsum("xi,ijab->xjab",points,raise_lower)/2
        a,b=np.triu_indices(4,1)
        for p0 in (16,40):
            ans[56+4*i+j,:,p0:p0+24]=change[:,:,a,b].reshape(len(points),24)
    for i in (0,1):
        ans[72+i,:,66+i*4:70+i*4]=points[:,0,None]*F[:,0]
    def jac(Y):
        return np.array([grad(Y+1.e-24j*direction).imag/1.e-24 for direction in ans]).T
    J=jac(data)
    w=np.linalg.svd(J,compute_uv=False)
    need(w[-1]>.1 and w[0]<7,"regular block on the old initial test")
    fac=np.linalg.inv(J)
    delta=np.zeros(74)
    for k in range(4):
        curr=data+np.einsum("i,ijk->jk",delta,ans)
        value=grad(curr)
        delta-=np.einsum("ij,j->i",fac,value)
    need(np.max(abs(value))<1.e-10 and np.max(abs(delta))<h*h,
         "simultaneous calibration of all 74 variations")
    # A smooth off-shell perturbation with V=0 at the node can still
    # destroy a metric row through its derivative just to one side.
    omitted=delta.copy()
    omitted[56:]=0
    left=grad(data+np.einsum("i,ijk->jk",omitted,ans))
    def measured(Y):
        M=n**12
        T=n**19
        raw=Y.copy()
        raw[:,16:64]*=h
        samples={tuple(round(float(v)) for v in x*2*n):tuple(round(float(v)*M) for v in y)
                 for x,y in zip(points,raw)}
        counts=issued_differences(n,samples.__getitem__,markers,widths=(M,T))
        den=32*(2*T)**4
        out=np.array([[abs(v)*M*n*n/den for v in row] for row in counts])
        out[16:64]*=h
        return np.max(out),np.count_nonzero(out)
    now,nonzero=measured(curr)
    need(np.max(abs(left[:16]))>.1*h*h and np.max(abs(left[64:66]))>.1*h*h,
         "retuning the 56 values alone leaves both kinds of defect")
    need(0<nonzero and now<2.e-3*h**2,
         "a single common trial width is still not simultaneous integer calibration")
    print("correction",n,*["%.7g" % np.max(abs(o)) for o in
          (before,delta,value,left[:16],left[64:66],now)],nonzero,flush=True)


def correction_words():
    """Can a finite record refute the named old input? The suffix may be
    chosen independently on every submission. No prescribed early bit.
    A full input is usable with both assignments, even the wrong one.
    """
    fillings=list(permutations(range(4)))
    words={pair:set(tuples(pair,repeat=3)) for pair in tuples((0,1),repeat=2)}
    games=nonconstant=0
    for cut0,cut1 in tuples(tuples((0,1),repeat=2),repeat=2):
        # Here the two polarities and the two ranks can both be assigned
        # *after* the late choice, quite unlike retention_game.
        both=len(set(cut0+cut1))==2
        best=4
        for u,v in tuples(fillings,repeat=2):
            events=[(1-cut0[a%2],1-cut1[b%2]) for a,b in zip(u,v)]
            possible=set().union(*(words[z] for z in events))
            blind=sum(words[z]==possible for z in events)
            games+=1
            if not both:
                need(blind==4,"an inoperative detector is no witness")
                continue
            nonconstant+=1
            need(blind==sum(a!=b for a,b in events),"three observations, all eight words")
            need(blind>=2*abs(sum(cut0)-sum(cut1)),"price forces unfalsifiable inputs")
            best=min(best,blind)
        if both:
            need(best==2*abs(sum(cut0)-sum(cut1)),"sharp even if the early bit can change")

    # One d=f and one d!=f, each with the nine real questions and both
    # polarities. Reveal just the tested version as a negative control.
    def hits(d,f):
        return [int((c==d)==(c==f)) for c in range(9) for _ in range(2)]
    a=hits(1,1)+hits(1,0)
    b=hits(1,0)+hits(1,2)
    def missed(a,b):
        return sum(len(words[pair])==8 for pair in zip(a,b))
    loss=abs(sum(a)-sum(b))
    need(loss==4 and missed(a,b)==8,"the original rank order need not be optimal")
    a,b=sorted(a),sorted(b)
    need(missed(a,b)==loss,"attaining the four genuinely unavoidable losses")
    flags=[{(0,x),(1,y)} for x,y in zip(a,b)]
    all_answers=set().union(*flags)
    need(len(all_answers)==4 and all(row<all_answers for row in flags),
         "publishing the last letter permits every name to be refuted at a positive price gap")
    print("correction only, late assignments, nonconstant, nine questions",games,nonconstant,loss,flush=True)


def ordered_pair():
    """All two-line answer pairs at distinct old numbers, independently
    chosen versions. Compare with the stronger order requirement and
    the minimum worst number of ambiguous positions per row."""
    for length,rows in ((3,2),(2,3)):
        width=length*rows
        layouts=list(tuples((0,1),repeat=width))
        adjacent=[(i,i+rows) for i in range(width-rows)]
        best={}
        for a,b in tuples(layouts,repeat=2):
            event=list(zip(a,b))
            peak=max(sum(x!=y for x,y in event[i::rows]) for i in range(rows))
            if peak>1:
                # One old row and two numbers with all four responses.
                bad=next(row for row in (event[i::rows] for i in range(rows))
                         if sum(x!=y for x,y in row)>1)
                u,v=[z for z in bad if z[0]!=z[1]][:2]
                need(len(set(tuples(u,v)))==4,"independent challenges see all four pairs")
            ordered=all(min(event[i])>=max(event[j]) for i,j in adjacent)
            k=sum(a),sum(b)
            gap=abs(k[0]-k[1])
            need(peak*rows>=gap and (not ordered or peak<=1),"necessary order bound")
            best[k]=min(best.get(k,width),peak)
            if a==tuple(sorted(a,reverse=True)) and b==tuple(sorted(b,reverse=True)):
                need(peak==(gap+rows-1)//rows and ordered==(gap<=rows),
                     "fill one old threshold across all rows before the next")
        need(len(best)==(width+1)**2 and all(
             d==(abs(a-b)+rows-1)//rows for (a,b),d in best.items()),"exact row minimum")
    # With the same version on both lines, the four-pair test is vacuous.
    need(len(set(zip((0,1),(0,1))))==2,"reusing a hidden letter loses independent trials")


def old_dial(markers):
    from fractions import Fraction as Q
    for n in (64,256):
        m,t=n**6, n**12*math.isqrt(n)
        h0=(n//16)**4
        gain=32*(2*t)**4//n**8
        capacity=16*192*3*(16*t)**3*h0
        need(Q(capacity,gain)==Q(9,8*math.isqrt(n)), "single-f threshold")

        def affine(x):
            v=[0]*74
            for k in (0,5,10,15,64,65):
                v[k]=m
            v[64]+=x[0]*n**5//8
            return tuple(v)

        for name,read in [("affine",affine)]+[
                (label,material_wave(n,[Q(1,5),-Q(1,7)],(0,0,0),vac))
                for label,vac in (("sourced",False),("removed",True))]:
            clocks={}
            odds=issued_differences(n,read,markers,widths=(m,t),delivery=clocks)
            for col in (0,1):
                vals=[Q(abs(pair[col]),gain) for pair in odds]
                missed=[i for i,pair in enumerate(odds) if abs(pair[col])>capacity]
                # q includes 32 starts and both polarities. Quote registration
                # errors per block of q*D2, before converting to price.
                final=capacity//16
                excesses=[]
                for i,pair in enumerate(odds):
                    marks,rem=divmod(abs(pair[col]),16)
                    need(rem==0,"whole group of paid sign changes")
                    bad=max(0,marks-final)
                    need((bad==0)==(i not in missed) and
                         Q(bad,final)==max(0,vals[i]/Q(capacity,gain)-1),
                         "old bit failures and full price in the same units")
                    if bad:
                        excesses.append((i,Q(bad,final)))
                if name=="affine":
                    need(excesses==[(66,Q(1 if n==64 else 5,3))],
                         "the missing receipt is an actual occupied input")
                peak=max((abs(pair[col])+capacity-1)//capacity for pair in odds)
                expected={"affine":[66],"sourced":[],"removed":[1,5]}[name]
                need(missed==expected and peak==(1 if not expected else (2 if n==64 else 3)),
                     "single ordered group, both directions of all 74 readings")
                if name=="affine":
                    need(max(vals)==Q(3,16) and gain*3<=16*math.isqrt(n)*capacity,
                         "T=n^12 alone would not expose this gap on the full box")
            if name!="affine":
                # The two actual ordered deliveries have a common pair
                # of endpoints. The inverse computation is not a new
                # forward delivery. Retain both rulers and all four signs.
                need(len(clocks)==16,"both real paths at both rulers, including reverse signs")
                for (A,r,s,t0,u),pair in clocks.items():
                    delta=pair[:4,4]
                    num=delta[0]**2-sum(x*x for x in delta[1:])
                    span=Q(n*n*num,pair[4,4]**2)
                    need(abs(span-2*s*u)<Q(2,n),"same causal quadratic form from either order")
                    if s==u:
                        need(s*delta[0]*pair[4,4]>0 and span>0,"orientation of the time reading")
                    else:
                        need(span<0,"a spatial comparison has no proper time reading")
                # The same signed integers, after the actual doubled
                # price and gain have cancelled. Never fit a source.
                # Read d Phi directly from the two scalar columns.
                centre=read((0,0,0,0))
                minus,plus=read((-2,0,0,0)),read((2,0,0,0))
                stress=3*sum(Q(n*(plus[k]-minus[k]),2*centre[k])**2 for k in (64,65))
                true=3*(Q(1,5)**2+Q(1,7)**2)
                need((stress==0 if name=="removed" else abs(stress-true)<Q(1,n**2)),
                     "independent material reading at the time of the contrast")
                frame=np.array([Q(x,m) for x in centre[:16]],dtype=object).reshape(4,4)
                gram=frame.T@np.diag([1,-1,-1,-1]).astype(object)@frame
                basis=np.eye(4,dtype=object)
                basis[:,1]=1
                need(np.array_equal(gram@gram,np.eye(4)) and adjugate4(tuple(basis.flat))[1]==1,
                     "null centre and an invertible change of the four test covectors")
                errors=[]
                for i,j in zip(*np.triu_indices(4)):
                    V=np.outer(basis[i],basis[j])
                    if i!=j:
                        V=V+V.T
                    de=frame@gram@V*Q(1,2)
                    tensor=frame.T@np.diag([1,-1,-1,-1]).astype(object)@de
                    need(np.array_equal(tensor+tensor.T,V),"actual Gram lift, all ten metric slots")
                    # At the centre G_uu=3 sum alpha^2. Raising both
                    # indices gives the vv response of this plane wave.
                    star=V[1,1]*true/2
                    matter=V[1,1]*stress/2
                    for sign in (-1,1):
                        bill=-sum(Q(sign*abs(u)*odds[r][int(sign*u>0)],gain)
                                  for r,u in enumerate(de.flat) if u)
                        errors.append(abs(bill+matter-star))
                        need(abs(bill+matter+star)>Q(1,8),
                             "an unconverted curvature sign is detected on each probe")
                need(len(errors)==20 and max(errors)<Q(1,n*n),
                     "signed metric comparisons and independent matter at the same resolution")
                print("same bill to ten metric probes, n, assignment, max error",
                      n,name,float(max(errors)),flush=True)
            print("one ordered group, n, centre, threshold, maximum, missed rows",
                  n,name,float(Q(capacity,gain)),peak,missed,flush=True)


def early_measurement():
    """Deliver an old difference on the existing polarity at the turn.
    Each ordered unit has both input labels. On the final mark there is
    no next mark, but both old names still participate at full price.
    """
    length=3
    places=tuple(range(length))
    alphabet=(0,1)
    flags=list(tuples(alphabet,repeat=length))
    assignments=list(permutations(range(2*length)))
    tests,attained=0,0

    def group(chart):
        # Independent readdressings, constrained only by the bit
        # presented before the last letter. Order old inputs by (u,m).
        options={}
        for perm in assignments:
            early=tuple(i%2 for i in perm)
            seen=tuple((i%2)^1^chart[i//2] for i in perm)
            options.setdefault(early,Counter())[seen]+=1
        return options

    data={a:group(a) for a in flags}
    names=list(tuples(range(4),alphabet,alphabet,alphabet))
    number={x:i for i,x in enumerate(names)}
    N=len(names)**3
    A=np.arange(N)
    for chart in tuples(flags,repeat=2):
        counts=tuple(map(sum,chart))
        excess=max(0,abs(counts[0]-counts[1])-1)
        best=2*length
        feasible=False
        for early,first in data[chart[0]].items():
            for (x,i),(y,j) in tuples(first.items(),data[chart[1]][early].items()):
                tests+=i*j
                failures=sum(x[k]!=k%2 or y[k]!=k%2 for k in range(2*(length-1)))
                best=min(best,failures)
                # Even with separate decoders per mark, both values of
                # the old input must have disjoint received supports.
                if all(x[k:k+2]==y[k:k+2] and x[k]!=x[k+1]
                       for k in range(0,2*(length-1),2)):
                    feasible=True
        need(best==2*excess and feasible==(excess==0),"arbitrary readdressing and reader")

        # One early encoding for both versions. Fill the terminal mark last.
        d=min(min(counts),length-1)
        reserve=tuple(tuple(int(u < max(d,n-1)) for u in places[:-1])
                      +(int(n>d),) for n in counts)
        need(tuple(map(sum,reserve))==counts,"both capacities")
        def ranks(seq):
            return sorted(places,key=lambda u:(seq[u],u))
        p=[dict(zip(ranks(reserve[s]),ranks(chart[s]))) for s in alphabet]
        def prepare(u,m,s,z0):
            if u==length:
                return (u,m,s,z0)  # unused binary code stays in the clock
            b=m^int(u>=d and u<length-1)
            return p[s][u],b,s,z0

        before={v:prepare(*v) for v in names}
        undo={v:k for k,v in before.items()}
        need(set(undo)==set(names),"full input is still occupied")
        fixed=[]
        signed=[]
        for true in alphabet:
            def update(v):
                r,b,s,z0=v
                if r==length:
                    return v
                return r,b^1^chart[s][r],s,z0^s^true

            bad=set()
            joint=0
            for x,inlet in before.items():
                u,m,s,z0=x
                out=update(inlet)
                need(undo[update(out)]==x,"inverse through the same addresses")
                if u==length:
                    continue
                r,b,_,_=inlet
                need((out[3]==z0)==(s==true) and (out[1]==b)==bool(chart[s][r]),
                     "later check and actual sign")
                need(b==before[u,m,1-s,z0][1],"issued before the last letter")
                joint+=(2*(out[3]==z0)-1)*(2*(out[1]==b)-1)
                y=(u+m)%length
                for prefix,actual,z1 in tuples(alphabet,repeat=3):
                    second=z1^prefix^actual
                    old_answer=(prefix==actual and y-u==1)
                    received=(second==z1 and u+1<length and out[1]==1)
                    if old_answer!=received:
                        need(u+1<length and prefix==actual and m!=out[1],
                             "a real earlier question is lost")
                        bad.add((u,m))
                    if u+1==length:
                        need(not old_answer and not received,"both end labels answer no")
                # Later access to the submitted version and address
                # recovers b even if the early distinction was lost.
                need(out[1]^1^chart[s][r]==b,"a later comparison has more information")
                actual_mark=chart[true][p[true][u]]
                submitted=chart[s][r]
                changed=chart[0][p[0][u]]!=chart[1][p[1][u]]
                need(actual_mark==(submitted^((out[3]!=z0) and changed)),
                     "the later return bit repairs the answer even off the solution")
            signed.append(joint)
            need((abs(joint)<=8)==feasible,"one fixed order, joint answers only")
            need(len(bad)==best,"first measurement with all late letters")
            perm=np.array([number[update(x)] for x in names])
            # Three working places. Every equal pair enters a contact.
            # Direct count after cycling the three places, not an average
            # over the late versions or over open paths.
            after=perm[A%len(names)]*len(names)**2+A//len(names)
            K=int(np.count_nonzero(after==A))
            need(K==8+4*counts[true],"true rank return with the unused code")
            fixed.append(2*(N*N-N)+2*(N-K))
        need(fixed[1]-fixed[0]==signed[0]==-signed[1]==-8*(counts[1]-counts[0]),
             "two adjacent pairs in the full price")
        attained+=int(feasible)

        # Negative control. If the intake bit can be rewritten after s
        # then every chart can transmit both old labels, even at the end.
        for s in alphabet:
            late=[(u,m^1^chart[s][u]) for u,m in tuples(places,alphabet)]
            need(len(set(late))==2*length and
                 all((b^1^chart[s][u])==i%2 for i,(u,b) in enumerate(late)),
                 "replacing a filed answer loses the obstruction")

    need(tests==64*720*36 and attained==50,"all ordered unit presentations")
    print("old unit, permutations, feasible chart pairs, signed price",
          tests,attained,"checked",flush=True)


def retention_game():
    """An earlier polarity, a subsequent one, no fixed decoder. Search all
    saturated reassignments at the two times, preserving only the early
    registered bit. Independent proof does not need the physical task to
    forbid any specified pair in advance.
    """
    old=(0,0,1,1)
    fillings=list(permutations(range(4)))
    tested=0
    for cut0,cut1 in tuples(tuples((0,1),repeat=2),repeat=2):
        def table(cut):
            out={}
            for assign in fillings:
                b=tuple(a//2 for a in assign)
                late=tuple((a//2)^cut[a%2] for a in assign)
                out.setdefault(b,[]).append(late)
            return out
        left=table(cut0)
        right=table(cut1)
        best=8
        for b in left:
            for early,late in tuples(left[b],right[b]):
                h=Counter(zip(old+old,early+late))
                count=min(h[m,t] for m,t in tuples((0,1),repeat=2))
                best=min(best,count)
                tested+=1
                if count==0:
                    need(early==late and (late==old or all(r!=s for r,s in zip(old,late))),
                         "one exclusion is enough")
        delta=abs(sum(cut0)-sum(cut1))
        need(best==delta,"exact obstruction even without a preferred decoder")
        # Giving the encoder the last digit too soon defeats the statement.
        for cut in (cut0,cut1):
            both=tuple(2*(m^cut[r%2])+r%2 for r,m in enumerate(old))
            need(both in fillings and all(((a//2)^cut[a%2])==m for a,m in zip(both,old)),
                 "same occupied addresses, late reading of both polarities")
    print("two registered signs, all compatible pairs of reassignments",tested,flush=True)


def delivered_prediction():
    """One spatially flat two-scalar solution in coordinates normal at t=1.
    Evaluate (1+T-|X|^2/6)^(+/-7/15) by integer comparisons before rounding.
    The old answers must be served at one of two consecutive positions of
    the genuine later register. The wrong future changes only that register.
    """
    from fractions import Fraction as Q

    def rounded(u):
        return (2*u.numerator+u.denominator)//(2*u.denominator)

    def issued(u,count,sign):
        w=u**(7*sign)
        def high(a):
            return (2*a+1)**15*w.denominator>(2*count)**15*w.numerator
        lo,hi=0,8*count
        need(not high(lo) and high(hi),"relative unit inside format")
        while hi>lo+1:
            m=(lo+hi)//2
            if high(m):
                hi=m
            else:
                lo=m
        need(not high(hi-1) and high(hi),"exact two-sided rounding")
        return Q(hi,count)

    def serves(forecast,late,width,scale):
        U=rounded(width*(1+late/scale)/2)
        need(0<U<width,"live threshold")
        return abs(width*forecast/scale-(2*U-width))<=2

    # Once the early shift has been chosen the two openings remain
    # independent even for an adaptive choice of the second address.
    bits=list(tuples((1,-1),repeat=4))
    for old,other in tuples(bits,repeat=2):
        for addr in range(4):
            t=sum(old[(addr+i)%4]*other[(addr+old[(addr+i)%4]+j)%4]
                  for i,j in tuples(range(4),repeat=2))
            need(t==sum(old)*sum(other),"independent shifts with an adaptive recipient")
    last=[]
    for sign in (-1,1):
        for k in (4,6,8,12,16,24,32,36,40):
            n=2**k
            h=Q(1,n)
            M=n**6
            width=2**(5*k//2)
            def f(layer,space=0):
                return issued(1-layer*h-space*h*h/6,M,sign)
            old=f(1)
            far=f(2)
            plus=f(-1)
            fv=2*(3-4*old+far)
            y=h*Q(rounded(Q(28*sign,15)*M),M)
            # All three first spatial differences vanish by reflection.
            fh=6*(f(2,1)-far)
            def later(q):
                return q+old-2-((q-old)/2)**2
            true=later(plus)
            wrong=later(plus+Q(3,16)*h*h)
            need(abs(y-fv)<3*h**3 and abs(true-fh)<4*h**3,"recovery in the visible word")
            need(serves(fv,y,width,128) and serves(fh,true,width,8192),
                 "first and second order predictions before actual disclosure")
            if k>=6:
                need(not serves(fv,-y,width,128),"opposite velocity cannot be readdressed")
            if k==40:
                need(not serves(fh,wrong,width,8192),"unchanged past, false wave")
                last.append([float(v) for v in (fv/h,fh/h**2,(wrong-true)/h**2)])
    print("two sign votes, rescaled velocities and waves, wrong future at 2^40",last,flush=True)


def first_slice():
    """Initial controls alone. K is the second fundamental form, J=K-tr(K)I.
    No future values are used to check the five rows or the three gradients."""
    import sympy as sy
    x,y,z0=xyz=sy.symbols("x y z")
    origin=dict.fromkeys(xyz,0)
    u=sy.Matrix([4+z0,x])
    W=sy.Matrix([x,y+y*y/2]).jacobian(xyz)
    def J(a,b,c,d):
        return sy.Matrix([[-6,z0,b],[z0,a,c],[b,c,d]])
    def ham(j):
        return sy.trace(j)**2/2-sy.trace(j*j)-3*(u.dot(u)+sy.trace(W*W.T))
    # Solve the actual equations for the first derivatives.
    a=sy.Symbol("a")
    need(ham(J(a,0,0,-6)).diff(a).subs(a,-6)==-6,"Cauchy surface of the initial constraints")
    coeff=sy.symbols("a0:6")
    aa,ab,ac,b,c,d=coeff
    j=J(-6+aa*x+ab*y+ac*z0,b*z0,c*z0,-6+d*z0)
    energy=ham(j)
    flux=sy.Matrix([sum(j[i,k].diff(xyz[k]) for k in range(3)) for i in range(3)])-3*W.T*u
    eq=[energy.diff(v) for v in xyz]+list(flux)
    sol=sy.solve([v.subs(origin) for v in eq],coeff,dict=True)
    need(energy.subs(origin)==0 and len(sol)==1,"all four initial constraints")
    j=j.subs(sol[0])
    K=j-sy.eye(3)*sy.trace(j)/2
    magnetic=(K[0,1].diff(z0)-(K[0,2].diff(y)+K[1,2].diff(x))/2)
    G=u*u.T-W*W.T
    grad=sy.Matrix([G[0,0],G[0,1],G[1,1]]).jacobian(xyz).subs(origin)
    H=u.jacobian(xyz)-W*K
    L=sy.Matrix.vstack(u[0]*W[0,:],u[0]*W[1,:]+u[1]*W[0,:],u[1]*W[1,:],H).T
    flow=sy.Matrix.vstack(L,L.diff(x)[:2,:]).subs(origin)
    need(magnetic==1 and grad.det()==-64 and W[:,:2].subs(origin).det()==1,
         "old magnetic control and independent two-field measurements")
    need(abs(flow.det())==12 and L.subs(origin).rank()==3,
         "taking the flux only at the centre loses two coefficients")
    need(K.subs(origin)==3*sy.eye(3) and K.diff(x)==sy.zeros(3)
         and K.diff(y)==sy.diag(1,-1,1)/2
         and K.diff(z0)==sy.Matrix([[2,1,12],[1,-2,1],[12,1,2]]),
         "metric jet used on the original price")
    r=sy.Symbol("r")
    weights=(r**5,r**6,r**8)
    terms=sy.Matrix([1,*weights,weights[0]**2,weights[0]*weights[1],weights[1]**2,
                     weights[0]*weights[2],weights[1]*weights[2]])
    need([sy.degree(v,r) for v in terms]==[0,5,6,8,10,11,12,13,14]
         and min(sy.degree(w,r) for w in (weights[2]**2,*(a*b*c for a,b,c in tuples(weights,repeat=3))))==15,
         "extract the measured derivatives at one old node per release")

    # Rotate the physical pair plane, then tilt the normal. The pure pair
    # and the scalar projection are extracted without a dimension census.
    c,s=sy.Rational(5,4),sy.Rational(3,4)
    U=sy.Matrix([[c*c+s*s,2*c*s],[2*c*s,c*c+s*s]])
    swap=sy.Matrix([[0,1],[1,0]])
    need((U+U.inv())/2-sy.eye(2)==2*s*s*sy.eye(2)
         and U-U.inv()==4*s*c*swap,"extracting both pure directions")
    C,D=sy.Rational(3,5),sy.Rational(4,5)
    rot=sy.Matrix([[C*C-D*D,-2*C*D],[2*C*D,C*C-D*D]])
    f,g=sy.symbols("f g",real=True)
    vec=sy.Matrix([f,g])
    need(sy.expand(sy.Matrix.hstack(vec,rot*vec).det())==2*C*D*(f*f+g*g),
         "orbit of any nonzero real transverse datum")
    ev=sy.diag(1,c,c*c+s*s/3)
    need((4*ev-5*sy.eye(3))*(4*ev-7*sy.eye(3))/3==sy.diag(1,0,0),
         "isotropic scalar extraction")
    need(sy.diag(1,-1,-1,-1)+sy.diag(3,1,1,1)==sy.diag(4,0,0,0),
         "a pure scalar defect would be invisible")

    # At fixed width absorb failures in the real, unconditional mean.
    for k in (1,4,8,16,32):
        bits=2*(4+6*k)
        need(bits*(1-2*p**3)**(8*k+8)<2**(-3*k),"no rejection normalization")
    histories=Counter()
    for digits in tuples((0,1),repeat=6):
        index=next((a for a,b in zip(digits[::2],digits[1::2]) if a!=b),-1)
        histories[index]+=p**(6+sum(digits))
    close(histories[-1],(1-2*p**3)**3,"old mass of every rejection")
    close(histories[0],histories[1],"equality before a success is chosen")
    print("initial controls, allowed magnetic, flow, Gram, one digit refuses",
          magnetic,flow.det(),grad.det(),float(histories[-1]),flush=True)


def initial_field(disturb=0):
    """Jet from the one-patch data. Only the first spatial jet of k is
    needed here. No assertion about the polynomial away from the centre."""
    d = 1/16
    grad = d*d*np.array([np.zeros((3,3)),np.diag([.5,-.5,.5]),
                         [[2.,1.,12.],[1.,-2.,1.],[12.,1.,2.]]])
    eye = np.eye(3)
    acc = d*d*np.diag([-15.,-15.,-18.])
    eta = np.diag([1.,-1.,-1.,-1.])
    upper = np.triu_indices(4,1)

    def sample(points):
        out = np.zeros((len(points),74))
        for row,xi in zip(out,points):
            t,x,y,z = xi
            k = 3*d*eye+np.einsum("i,ijk->jk",xi[1:],grad)
            e = np.eye(4)
            e[1:,1:] = eye+t*k+t*t*acc/2
            de = np.zeros((4,4,4))
            de[0,1:,1:] = k+t*acc
            de[1:,1:,1:] = t*grad
            # connection of the frame, with both inner indices down
            g = e.T @ eta @ e
            dg = np.einsum("ijk,kl->ijl",de.transpose(0,2,1),eta @ e)
            dg += dg.swapaxes(1,2).copy()
            christ = (dg+dg.transpose(2,1,0)-dg.transpose(1,0,2))/2
            # christ[mu,i,j] = (d_mu g_ij + d_j g_imu - d_i g_muj)/2
            inv = np.linalg.inv(e)
            star = inv.T @ christ @ inv-eta @ de @ inv
            need(np.max(abs(star+star.swapaxes(1,2)))<2e-13,"metric connection")
            phi = np.array([d*(x+4*t)+d*d*(t*z-18*t*t),
                            d*y+d*d*((y*y+t*t)/2+t*x)])
            dp = np.array([[4*d+d*d*(z-36*t),d,0.,d*d*t],
                           [d*d*(t+x),d*d*t,d+d*d*y,0.]])
            if disturb==1:
                # second normal derivative of the second scalar only
                phi[1] += t*t/32
                dp[1,0] += t/16
            if disturb==2:
                # wrong momentum on the initial slice
                phi[0] += t/16
                dp[0,0] += 1/16
            w = dp @ inv
            row[:16] = e.ravel()
            row[64:66] = a*np.tanh(phi/4)
            row[66:] = (4*w @ eta).ravel()
            for idx,v in enumerate(w):
                tmp = (eta @ e).T[:,:,None]*v
                full = star+tmp-tmp.swapaxes(1,2)
                row[16+24*idx:40+24*idx] = full[:,upper[0],upper[1]].ravel()
        return out
    return sample


def initial_prices(markers):
    for trial in range(3):
        sample=initial_field(trial)
        for n in (16,32,64):
            raw=-issued_source(n,sample,markers)
            target=np.zeros(74)
            if trial==1:
                target[65]=-3/16
            if trial==2:
                target[[0,1,4,5,10,15,64]]=np.array([-27,6,-6,27,27,27,-54])/512
            diff=abs(raw-target[:,None])
            node=np.max(diff[np.r_[0:16,64:74]])
            link=np.max(diff[16:64])
            spread=np.max(abs(raw[:,1]-raw[:,0]))
            need(node<.07/n**2 and link<.15/n and spread<1/n**4,
                 "both orderings of the one-patch field, all 74 old price derivatives")
        print("old patch",trial,n,"energy, flux, wave 15, node, link, spread",
              *["%.9g" % w for w in (raw[0,0],raw[4,0],raw[65,0],node,link,spread)],flush=True)


def material_wave(n, slopes, centre, vacuum=False):
    # The zeroth-order Jacobian is constant. Keep the iteration rational.
    from fractions import Fraction as Q
    h, m, grid = Q(1, n), n**6, n**12
    ratios = [(2+h*q)/(2-h*q) for q in slopes]
    pars = [[Q(1),Q(0),Q(0)] for _ in ratios]
    F = Q(0)
    def rnd(x):
        return Q(round(grid*x),grid)
    inverse = ((-4,4,-4),(-2,2,4),(4,8,16))
    for _ in range(9):
        current = [closed_rows(P,*w,F) for P,w in zip(ratios,pars)]
        for w,(row,_,_) in zip(pars,current):
            for i,a in enumerate(inverse):
                w[i] = rnd(w[i]-sum(x*y for x,y in zip(row,a))/3)
        F = rnd(F+sum(e for _,e,_ in current)/4)
    current = [closed_rows(P,*w,F) for P,w in zip(ratios,pars)]
    norm = max(abs(u) for t,_,_ in current for u in t)
    limit = Q(3,4)*sum(v*v for v in slopes)
    need(norm <= h**9 and abs(sum(e for _,e,_ in current)) <= h**9, "unrounded branch")
    need(abs(F*n**2-limit) < h**2, "common transverse curvature")
    if vacuum:
        # Remove both fields and solve their internal equations anew at the
        # very same frame. No re-fit of the curvature and no frozen connection.
        pars = [[Q(1),Q(0),Q(0)] for _ in ratios]
        ratios = [Q(1),Q(1)]
    angles=[closed_rows(P,*w,F)[2] for P,w in zip(ratios,pars)]
    @lru_cache(None)
    def read(x):
        X,Y = [centre[i-1]+Q(x[i],2) for i in (2,3)]
        f=F*(X**2+Y**2)+2*h*h*X*Y
        v=[Q(0)]*74
        v[0],v[4]=Q(1,2)+f,-Q(1,2)+f
        v[1]=v[5]=v[10]=v[15]=Q(1)
        for a,(P,(r,b,c)) in enumerate(zip(ratios,pars)):
            theta=angles[a]
            gx=theta*(2*F*X+2*h*h*Y)
            gy=theta*(2*F*Y+2*h*h*X)
            k=16+24*a
            v[k:k+5]=[2*(r-1)/(r+1),gx,gy,-gx,-gy]
            v[k+13],v[k+15]=b,-b
            v[k+20],v[k+22]=b,-b
            # Only K is read on half-integer edges.
            v[64+a]=P**(centre[0]+x[0]//2)
            v[66+4*a]=v[67+4*a]=c*n
        return tuple(round(w*m) for w in v)
    return read

def record_jets(markers):
    """Only use the occupied integers at nodes and positive link midpoints.
    The fine midpoint is usually not the old midpoint. Compare at that old
    position by quadratic interpolation, not by copying a neighbouring link.
    """
    from fractions import Fraction as Q
    from itertools import combinations_with_replacement
    zero=(0,)*4
    def offset(k):
        return move(zero,(k-16)//6%4,1) if 16<=k<64 else zero
    def make(n,read):
        @lru_cache(None)
        def diff(k,site,indices=()):
            if not indices:
                return Q(read(site)[k],n**(5 if 16<=k<64 else 6))
            i,rest = indices[0],indices[1:]
            return n*(diff(k,move(site,i,2),rest)-diff(k,site,rest))
        def predict(k,x):
            o=offset(k)
            base=tuple(u-(u-v)%2 for u,v in zip(x,o))
            # One forward quadratic in Newton form, in units of grid steps.
            t=[Q(i-j,2*n) for i,j in zip(x,base)]
            val = diff(k,base)
            for i in range(4):
                val += t[i]*(diff(k,base,(i,))+(t[i]-Q(1,n))*diff(k,base,(i,i))/2)
                for j in range(i):
                    val += t[i]*t[j]*diff(k,base,(j,i))
            return val
        return diff,predict
    bases = [zero]+[move(zero,i,2) for i in range(4)]
    triples=list(combinations_with_replacement(range(4),3))
    def audit(n,read,finer):
        diff,_=make(n,read)
        _,fine=make(2*n,finer)
        third=drift=Q(0)
        for k,x in tuples(range(74),bases):
            z=tuple(i+j for i,j in zip(x,offset(k)))
            third=max(third,max(abs(diff(k,z,triple)) for triple in triples))
            drift=max(drift,n*n*abs(diff(k,z)-fine(k,tuple(2*i for i in z))))
        return third,drift
    def bad(n):
        def read(x):
            v=[0]*74
            v[0]=v[5]=v[10]=v[15]=v[64]=v[65]=n**6
            v[5]+=n**4*(0,1,0,-1)[(x[0]//2)%4]
            return tuple(v)
        return read
    slopes=[Q(1,5),-Q(1,7)]
    for n in (16,32,64,128):
        width=lambda m: material_wave(m,slopes,(0,0,0))
        third,drift=audit(n,width(n),width(n+n))
        off3,off0=audit(n,bad(n),bad(n+n))
        count=issued_differences(n,bad(n),markers)
        den=32*(2*n**12)**4
        rows={k:tuple(Q(s*d*n**8,den) for s,d in zip((-1,1),row))
              for k,row in enumerate(count) if any(row)}
        expected={k:(Q(1,2),)*2 for k in (29,36,53,60)}
        expected.update({k:(-Q(1,4*n),)*2 for k in (66,70)})
        need(rows==expected, "a small change of values can retain an order-one raw residual")
        need(third<Q(1,100) and drift<Q(1,50) and off3==2*n and off0==1,
             "regular branch, and failure of an adjacent value test alone")
        print("third, level change, alternating third and level change",n,float(third),
              float(drift),float(off3),float(off0))

    for r in (4,8,16,32):
        n=r**3
        def sharp(x):
            v=list(bad(n)(x))
            j=x[0]//2
            v[5]=n**6+round(Q(n**4*j*r,r*r+j*j))
            return tuple(v)
        row=issued_differences(n,sharp,markers)[29]
        values=[Q(s*d*n**8,32*(2*n**12)**4) for s,d in zip((-1,1),row)]
        exact=Q(round(Q(n**4*r,r*r+1)),2*n**4)
        need(values==[exact,exact] and Q(46,100)<r*exact<Q(1,2),
             "sharp link rate from regular signed counts")
        print("sharp rate, n and raw residual times cube root of n",n,float(r*exact))


def material_trial(markers):
    from fractions import Fraction as Q
    slopes = [Q(1,5),-Q(1,7)]
    for n in (16,32,64,128):
        centre=(n//16+1,n//16-1,-n//16)
        target = 3*sum(q*q for q in slopes)
        for vac in (False,True):
            read = material_wave(n, slopes, centre,vac)
            count=issued_differences(n,read,markers)
            result=[[Q(i*d*n**8,32*(2*n**12)**4) for i,d in zip((-1,1),row)] for row in count]
            top=max(abs(x) for row in result for x in row)
            flow,area,missing=local_box(n,count)
            need(flow==max(abs(sum(row)/2) for row in result),"old signs give the same bill")
            if vac:
                if n>=64:
                    need(1 in missing and 5 in missing,"source removal requires distinct new sites")
                print("without matter, n and two patch sizes",n,area[1],area[5],flush=True)
                need(max(abs(v+target) for v in result[1]) < Q(1,n**2)
                     and max(abs(v-target) for v in result[5]) < Q(1,n**2),
                     "same geometry after removal of the two sources")
            else:
                need(Q(0) < top <= Q(2,n**4), "genuine small nonzero physical differences")
                need(not missing and 0<flow and max(area)==33,"each stencil serves its own test")
                actual = float(top)
                print("two fields, exact peak and largest patch",n,float(flow),max(area),flush=True)
        print("two scalar waves, maximum with and without matter", n, actual, float(top), flush=True)



def two_ward(n, markers):
    """On one set of actual absolute addresses, keep all endpoint responses."""
    from fractions import Fraction as Q
    state, slope = scene.fixture()
    m, T = n**6, n**12
    directions = np.asarray(scene.old.bases, dtype=int).astype(object)
    eta = np.diag([1,-1,-1,-1]).astype(object)
    ident = np.eye(4, dtype=int).astype(object)
    extract = np.triu_indices(4,1)
    zero = (0,)*4

    @lru_cache(None)
    def raw(x):
        point = state+np.einsum('i,ij->j', np.asarray(x)/(2*n), slope)
        point[16:64] /= n
        point[64:66] = scene.old.odds(point[64:66])
        return tuple(round(float(v)*m) for v in point)

    def current(z):
        def read(x):
            return raw(tuple(a+b for a,b in zip(z,x)))
        def at(x):
            return np.array([Q(w,m) for w in raw(x)],dtype=object)
        count = issued_differences(n,read,markers)
        rows = np.array([[Q(i*d*n**8,32*(2*T)**4) for i,d in zip((-1,1),row)]
                         for row in count],dtype=object)
        return at(z),rows
    def charge(matrix,coeff,X,left):
        I,K=ident,matrix
        if left:
            dK=(I-K/2)@X@(I+K/2)
        else:
            dK=(I+K/2)@X@(I-K/2)
        return (eta@dK)[extract] @ coeff
    def link(z,a,r):
        k=16+24*a+6*r
        values=raw(move(z,r,1))[k:k+6]
        return sum((Q(u,m)*B for u,B in zip(values,directions)),start=np.zeros_like(ident))
    v,rows=current(zero)
    res=[]
    for X in directions:
        direct=(X@v[:16].reshape(4,4)).reshape(-1)@rows[:16]
        for a in range(2):
            k=66+4*a
            direct+=(X@v[k:k+4])@rows[k:k+4]
        res.append(direct)
    res=np.array(res,dtype=object)
    lost=np.zeros_like(res)
    for r in range(4):
        back=move(zero,r,-2)
        _,before=current(back)
        for a in range(2):
            k=16+24*a+6*r
            forward=link(zero,a,r)
            prior=link(back,a,r)
            for j,X in enumerate(directions):
                res[j]+=charge(forward,rows[k:k+6],X,True)
                obs=charge(prior,before[k:k+6],X,False)
                res[j]-=obs
                if (a,r)==(1,0):
                    # Deliberately transport the second flux with the first connection.
                    wrong=link(back,0,0)
                    def inv(K):
                        adj,den=adjugate4(tuple(K.flat))
                        return adj/den
                    Z=(2*ident+wrong)@inv(2*ident-wrong)
                    lost[j]=obs-charge(prior,before[k:k+6],Z@X@eta@Z.T@eta,True)
    good = max(abs(res).flat)
    wrong = max(abs(res+lost).flat)
    need(good < Q(2,n**4) and wrong > Q(1,100), "both actual incoming transports")
    print("two time links, actual and single transport", n, float(good), float(wrong))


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


def old_scale():
    """An old issued answer, before normalizing. Distinguish a true
    resource bound from knowing the terminal exposure of the receipt."""
    from fractions import Fraction as Q

    # Exact arithmetic a+b*p, with p^2=1-p and 1/2<p<2/3.
    def value(k):
        a,b=1,0
        for _ in range(k):
            a,b=b,a-b
        return a,b
    def sign(k):
        # p^k - 2*p^16. Test the sign of 2a-b+b*sqrt(5).
        a,b=value(k)
        c,d=value(16)
        a,b=a-2*c,b-2*d
        t=2*a-b
        if b==0:
            return t>0
        return (t>=0 or 5*b*b>t*t) if b>0 else (t>0 and t*t>5*b*b)
    need(sign(6) and sign(14) and not sign(16),"two final pairs; six and seven extra units")

    # One charge when the first 1 arrives. No uniform last time. An arbitrary
    # prefix ending in 1 plus another 1 retains a charge-free tail even after
    # changing any one of the old signs. Trying this with one 1 fails.
    def first(word):
        return word.index(1)+1 if any(word) else 0
    for r in range(8):
        head=(0,)*r+(1,1)
        for suffix in tuples((0,1),repeat=4):
            w=head+suffix
            for j in range(len(w)):
                e=list(w)
                e[j]^=1
                need(0<first(e)<=len(head),"include the first block's own variations")
        need(first((0,)*r+(0,)*4+(1,))>len(head),"positive yet arbitrarily late")

    # A non-separated real fee can be attached to an open transfer or to
    # the adjoining entrance into the old joint comparison. Endpoint products
    # agree identically. Divide the archive difference by the actual gain.
    m,unit=33,Q(1,2**20)
    exposure=1
    witness=[]
    for k in range(1,9):
        n=2**k
        eps=Q(1,n*n)
        same=1-eps
        exposure*=same
        need(exposure>Q(2,3),"nonzero terminal survival on every history")
        # H=(2l-4)q D2(2T)^4, using its lower bound. The entrance has
        # at least H distinct delayed outputs. j(1)<=z/(1-z).
        H=2*(2*n**12)**4
        excess=m*unit*eps*H-3*eps/22
        gain_step=m*unit/(1-unit)*32*H/n**8
        need(excess/gain_step>=(1-unit)*n**6/64,"the excess survives both normalizations")
        witness.append(int(excess/gain_step))
    print("old exposure, full comparisons, n 2 and 256, lower excess in sign units",
          witness[0],witness[-1],"raw fraction",float(exposure),flush=True)


def omit_one_receipt():
    """Both questions are posed on the same two-bit claim, including
    every false claim. No second setting of the issued word is used."""
    L=8
    trials=readings=0
    for a,b in tuples(range(1,L),repeat=2):
        def change(cut,r,s):
            return int((r+s)%L>=cut)
        sets=[[{change(cut,r,s) for s in range(2)} for r in range(L)]
              for cut in (a,b)]
        for cut,table in zip((a,b),sets):
            need(sum(z=={0} for z in table)==cut-1 and
                 sum(0 in z for z in table)==cut+1,"coarse answer interval")
        perm=next((p for p in permutations(range(L))
                   if all(sets[0][r]&sets[1][p[r]] for r in range(L))),None)
        need((perm is not None)==(abs(a-b)<=2),"both readings of the claim")
        lo=max(a,b)-1
        order=[sorted(range(L),key=lambda r:int(1 in z[r])-int(0 in z[r]))
               for z in sets]
        # The address assignment is computed on the claim alone, before tau
        # is applied. First bit of the claim is the common part. Last bit is
        # the nuisance for one comparison and essential for the other.
        for tau in range(4):
            output=set()
            wrong=0
            for claim in range(4):
                j=claim&1
                cut=(a,b)[j]
                inverse={r:i for i,r in enumerate(order[j])}
                for i,old in tuples(range(L),range(2)):
                    early=old^(i>=lo)
                    r=order[j][i]
                    flip=int((early^change(cut,r,0))!=old)
                    for z,q in tuples(range(4),range(2)):
                        s=q^flip
                        num=(r+s)%L
                        now=early^change(cut,r,s)
                        zz=z^claim^tau
                        output.add((claim,zz,num,s,now))
                        # Equality on the old and received names. q=1 omits
                        # the polarity; q=0 omits the last claimed order.
                        if q:
                            direct,other=(claim==tau),(zz==z)
                        else:
                            direct=(claim//2,old)==(tau//2,1)
                            other=(zz//2,now)==(z//2,1)
                        wrong+=direct!=other
                        if q or (claim^tau)>=2:
                            need(direct==other,"no error charged to unrelated names")
                        # Recover all occupied names EVEN on failed deliveries.
                        zz^=tau^claim
                        r0=(num-s)%L
                        i0=inverse[r0]
                        b0=now^(num>=cut)
                        original=b0^(i0>=lo)
                        request=s^int((b0^change(cut,r0,0))!=original)
                        need((zz,i0,original,request)==(z,i,old,q),"return both old words")
            need(len(output)==4*4*4*L,"no repeated or missing physical address")
            need(wrong==8*max(0,abs(a-b)-2),"unreadable old equalities on one fixed clock")
            readings+=len(output)
        trials+=1

    # If the final digit controls the axis, it can hide every conflict.
    # Choose s for q=0 so that the omitted name cannot be the public one.
    names=(0,)+issued.OCTET
    for c,f,axis,old,active,sgn in tuples(names,names,range(4),range(2),range(2),(-1,1)):
        early=old^(c==f)^((c==0) and not active)
        flip=int(abs(c)==issued.Q[axis])
        d=sgn*issued.Q[(axis+flip)%4] if active else 0
        need((early^(c==d)^(c==f))==old,"late axis bypass, every public question")
    print("omit one, pairs of cuts, readings, full returns",trials,readings,
          "threshold 2; late axis defeats all refusals",flush=True)


def initial_checks():
    unit=np.arange(4)
    cases=[complete_birth([unit,unit,tail],turn,mode="initial")
           for turn,tail in enumerate((unit,np.array([0,2,1,3])))]
    need(cases[1]["ones"]-cases[0]["ones"]==4 and cases[1]["size"]==cases[0]["size"],
         "open prediction with the same gain and both reactions")
    payments=[ordered_calls(clock) for clock in cases]
    need(all((cases[0][key]-cases[1][key]).nnz==0 for key in ("R","g","bare")),
         "identical full heat after conjugation with the entrance charge")
    close(payments[1]-payments[0],-132*math.log1p(-z),"working gain despite unknown entry")
    print("two old incoming orders, states, full exits",
          cases[0]["size"],*[r["ones"] for r in cases],flush=True)


def whole_receipt(clock,turn):
    """One complete word with an already settled outcome at the same owner.
    No rate inferred from the order of receipt. The live A still moves at
    every stage. This function also checks the additional entrance below.
    """
    from scipy import sparse as sp
    S,R,g,P=(clock[name] for name in ("S","R","g","P"))
    L,end=clock["ticks"],g.shape[0]
    m=(end-1).bit_length()-1
    need(m==12 and end==4097 and L==44,"birth, handoff, first answer, paid return and g")
    # Locate each issued event by tracing its unique actual predecessor.
    addr=np.empty((L+1,end),dtype=np.int64)
    addr[L]=S.shape[0]+np.arange(end)
    addr[L-1]=S.shape[1]+g.indices
    for k in range(L-1,0,-1):
        addr[k-1]=S.indices[addr[k]-2]
    at=np.r_[P.diagonal(),np.ones(end,dtype=int)][addr].astype(bool)
    def names(k):
        a=addr[k,1:]-addr[k,0]-1
        need(np.array_equal(np.sort(a),np.arange(end-1)),"all accepted and incorrect submissions")
        return (a[:,None]>>np.arange(10,-1,-2))&3
    issue=m+1
    start=names(issue)
    committed=names(issue+1)
    submitted=names(issue+2)
    sent=names(issue+3+3)
    received=names(issue+3+4)
    need(np.all(at[[issue,issue+1,issue+2,issue+6,issue+7,issue+8,issue+9,issue+15,L-1,L]]),
         "both old holders, the isolated reply and all reversals are open")
    live=np.isin(committed[:,2],[1,2])&np.isin(committed[:,3],[1,2])
    expected=np.where(live[:,None],committed[:,[0,1,3,2,4,5]],committed)
    need(np.array_equal(submitted,expected) and
         np.array_equal(received,sent[:,[4,1,2,3,0,5]]) and
         np.array_equal(names(issue+9),names(issue+8)[:,[4,1,2,3,0,5]]) and
         np.any(names(issue+15)!=start) and np.array_equal(start,names(L-1)),
         "independent submission, one actual pair at the turn, receipt, exact inverse")
    first=names(issue+15)
    wanted=start.copy()
    armed=np.isin(start[:,1],[1,2])&np.isin(start[:,5],[1,2])
    wanted[armed&(received[:,4]==2),1]^=3
    wanted[armed&(received[:,4]==1),5]^=3
    need(np.array_equal(first,wanted),"only the selected borrowed pair changes on the first issue")
    key=4**np.arange(5,-1,-1)
    permutation=(first@key)[np.argsort(start@key)]
    need(np.array_equal(permutation[permutation],np.arange(end-1)),"return on every occupied word")
    need(np.array_equal(start[:,[3,4,5,0,1,2]],names(L)),"physical final handoff before R")
    # The two active signs differ on a real input. No original state
    # at the receiver changes: vary only the independent submitted pair.
    b=committed[:,0]
    reply=received[:,4]
    valid=(b==1)|(b==2)
    need(np.all(reply[valid]==(b[valid]^(3*turn))),"reply emitted on one pair")
    other=(start[:,3]==1)&valid&live
    by_number=np.argsort(start@ (4**np.arange(5,-1,-1)))
    alt=by_number[(start[other]@ (4**np.arange(5,-1,-1)))+16]
    need(np.array_equal(committed[other,0],committed[alt,0]) and
         np.array_equal(submitted[other,3:],submitted[alt,3:]) and
         np.all(submitted[other,2]==1) and np.all(submitted[alt,2]==2),
         "last independent AB/BA contact at fixed commitment and fixed receiving list")
    incoming=np.r_[a,p,S.data,g.data]
    # One old receipt e and a real call B. Only B has a new child.
    # The B prefix is carried in every address, including the live A.
    degree=np.bincount(S.indices,minlength=S.shape[1])
    split=degree[addr[:L-1]]==2
    born=np.vstack((1+addr[0],split*(1+(~at[1:L])),np.zeros(end,dtype=int)))
    d=np.vstack((np.full(end,2,dtype=int),2+np.cumsum(born,axis=0)))
    gross=d[1:]
    close(p**((2*gross-d[1:]-d[:-1])/2),incoming[addr],"actual transfer including the first call")
    mu=p**(d[-1]-2)
    close(p+np.sum(p**d[-1]),1.,"a single complete code including the settled name")
    need(np.all(gross>=3) and np.array_equal(np.unique(addr.ravel()),np.arange(S.shape[0]+end)),
         "each live sender and each terminal history occurs")
    prep=np.array([[a,-p],[p,a]])
    # The original comparison is fixed before the long word and its bills.
    old=np.zeros((end+1,2))
    old[0,0]=1.
    old[1:,1]=np.sqrt(mu)
    reference=product(old,prep)
    def compare(extra,credit_loss=None,violates_code=False):
        info=d if credit_loss is None else d-credit_loss
        f=p**((2*(gross+extra)-info[:-1]-info[1:])/2)
        final=np.prod(f*f,axis=0)
        # Distribute each cut over all its true descendants as in (29).
        # The already held e consumes p. The full B prefix is paid.
        r=mu*p**(gross+extra-d[1:])
        credits=mu*p**(info-d)
        cap=p+p**2*r.sum(axis=1)
        need(bool(np.max(cap)>1+1.e-10)==violates_code,"prefix space at each actual cut")
        need(np.all(credits>=mu),"no credit larger than the registered distinction")
        ratio=r*r/(credits[:-1]*credits[1:])
        close(ratio,f*f/p**born,"both endpoints on every occupied position")
        scale=np.sqrt(final/mu)
        close(scale**2,np.prod(ratio,axis=0),"full relative power down each address")
        Z=final.sum()
        coarse=np.sum(mu*scale)
        square=np.sum(mu*(scale-1)**2)
        close(square,Z-2*coarse+1,"joint test without any individual cost floor")
        v=product(np.column_stack((old[:,0],np.r_[0.,np.sqrt(final)])),prep)
        overlap=float(np.sum(v[:,0]*v[:,1]))
        close(overlap,a*p*(Z-1),"complete issued states before choosing a receiver")
        close(v[0,0]**2/np.sum(v[:,0]**2),p/(p+p**2*Z),"one completed history test")
        wrong=product(reference.T,v)[1,0]
        close(wrong,p*a*(coarse-1),"signed history at one old output")
        if not violates_code and abs(wrong)+abs(overlap)<1.e-10:
            close(scale,1.,"all active histories have the calibrated amplitude")
            close(r,mu,"every paid code follows from the terminal test")
            close(credits,mu,"both credits at each occupied position")
        if np.all(extra>=0):
            upper=np.sqrt(p**born)
            need(np.all(f<=upper+1.e-14),"actual visits for every header on the literal wiring")
            close(-wrong,p*a*np.sum(mu*(1-scale)),"one forbidden exit, no use of the refusal count")
            if np.any(extra) or credit_loss is not None:
                need(wrong<0.,"a real loss turns on a forbidden outcome")
        return Z,overlap,v
    extra=np.zeros_like(gross)
    _,gap,v=compare(extra)
    close(gap,0.,"old bit can be checked without looking at arrival times")
    close(product(reference.T,v),np.eye(2),"both responses independently of the later field")
    hidden=~at[1]
    need(np.count_nonzero(hidden)==2048 and np.sum(mu[hidden])>0,"first wait present")
    for k,mask in ((0,np.ones(end,dtype=bool)),(1,hidden),(L,np.ones(end,dtype=bool)),
                   (issue+4,~at[issue+4])):
        extra.fill(0)
        extra[k,mask]=1
        Z,gap,_=compare(extra)
        close(1-Z,mu[mask].sum()*(1-p*p),"a payment at its own location")
        need(gap<0.,"first call, first wait, working refusal and last duty are all detected")
    # Reduce Info on an actual shared seam. Both incident arrows change.
    extra.fill(0)
    loss=np.zeros_like(d)
    loss[2,hidden]=1
    close(1-compare(extra,loss)[0],mu[hidden].sum()*(1-p*p),
          "one information loss, both halves paid")
    # The split-payment control preserves all active terminal frequencies.
    prices=[]
    for sign in (-1,0,1):
        extra.fill(0)
        for offset in (0,15):
            for r in (issue+4+offset,issue+10+offset):
                for k in range(r,r+3):
                    extra[k]=2+sign*((~at[k]).astype(int)-(~at[k-1]).astype(int))
        Z,gap,w=compare(extra)
        close(Z,p**48,"twelve working charges with a hidden potential")
        close(w[1:,0]/math.sqrt(Z),v[1:,0],"normalizing the live arm hides the old error")
        need(gap<-.48,"the whole charged arm spoils the old comparison")
        prices.append((extra.copy(),w))

    # Exchange the two lengths at the first birth. Kraft still holds.
    # Both old coarse outputs look perfect, but power leaks to detail.
    extra.fill(0)
    extra[0]=np.where(d[1]==3,1,-1)
    badpower,badoverlap,bad=compare(extra)
    close(product(reference.T,bad),np.eye(2),"coarse response alone misses a code exchange")
    close(badpower,1+p**3,"power before measuring any detail")
    need(badoverlap>0,"the two issued states have ceased to be distinguishable")
    # Retain exactly the total power as well. The BB cut can absorb
    # the excess. The internally tilted detector distinguishes both new
    # inputs, but fails the OLD effect on the actually delivered state.
    extra[1,hidden]=1
    total,overlap,tilted=compare(extra)
    rewired=extra.copy()
    close([total,overlap],[1.,0.],"the two starts alone do not identify their old comparison")
    close(product(tilted.T,tilted),np.eye(2),"replacement comparator on the same names")
    E=np.outer(prep[:,1],prep[:,1])
    shrink=old.T
    fine=tilted[:,1]*np.dot(tilted[:,1],tilted[:,0])
    mismatch=product(E,product(shrink,tilted[:,0:1]))[:,0]-shrink@fine
    close(np.linalg.norm(mismatch),p*a*p**5,"naturality fails on the real tilted history")
    close(np.dot(reference[:,1],tilted[:,0]),-p*a*p**5,"the wrong old answer is now possible")
    # A reciprocal change can hide from both responses only outside Kraft.
    extra.fill(0)
    extra[1,hidden]=1
    extra[2,hidden]=-1
    close(compare(extra,violates_code=True)[1],0.,"hidden cancellation exceeds a full cut")
    cross=product(v[0:1].T,v[0:1])
    live=product(v[1:].T,v[1:])
    close(cross[0,1]**2+live[0,1]**2,2*p**3,"a leaked call flag prevents perfect discrimination")
    # The previous two-port letter and the actual B birth are different
    # operations. The old answer e has an empty continuation.
    src=np.array([2,1])
    dest=np.array([1,2])
    for d0 in (src,dest):
        close(np.sum(p**d0),1.,"complete preparation code")
    k0=np.array([[1,2],[2,1]])
    for left,right,gate in ((src,dest,prep),(dest,src,prep.T)):
        seam0=right[:,None]+left
        twice=k0+seam0
        need(np.all(twice%2==0) and np.all(twice//2>=right[:,None]),"actual two-port contact")
        close(np.sign(gate)*p**((twice-seam0)/2),gate,"paid setting and final comparison")
    # Two orders of a stopped reading at the existing splitter. A
    # common contraction of its columns is invisible after normalization.
    for gate,initial in ((prep,src),(prep.T,dest)):
        for i in (0,1):
            first=p**initial[i]
            for factor in (1.,p):
                late=factor*gate[:,1-i]
                share=first/(first+(1-first)*np.sum(late**2))
                close(late/np.linalg.norm(late),gate[:,1-i],"ordinary normalized setter")
                if factor==1.:
                    close(share,first,"old complete code fixes each column")
                else:
                    need(share>first,"the unknown gate scale changes an old receipt")
    # The two coarse ports enter a real, charged last comparison.
    # The other root row is the first detail of the call. All stay in P.
    D=clock["size"]
    first_wait=D+6
    size=first_wait+L
    E=sp.eye(size,format="csr")
    root=sp.csr_matrix(([1.,a,p],([first_wait,6,7],[0,1,1])),shape=(size,2))
    last=sp.csr_matrix((np.r_[a,p,p*p,-p*a,-p*a,p,np.ones(D-2)],
                        (np.r_[5,5,6,6,7,7,np.arange(8,D+6)],
                         np.r_[0,1,0,1,0,1,np.arange(2,D)])),shape=(size,D))
    boundary=sp.hstack([E[:,4:5],last@R],format="csr")
    close(boundary.T@E[:,4:6].toarray(),old,"both coarse rows on the actual incoming frame")
    close((boundary@v)[4:6],prep,"old signed comparison inputs")
    close((boundary@v)[6:],0.,"all failure modes exposed at the comparison")
    close(product(prep.T,(boundary@v)[4:6]),np.eye(2),"opposite answers at the charged exit")
    close(np.sum((boundary@bad)[6:,0]**2),p**5,"actual missing answer in the detail port")
    # The wrong answer and all other exits of the ACTUAL old contact
    # on input zero alone bound the entire discrepancy, without
    # postselection or looking at any intermediate probabilities.
    def error_at_old_contact(state):
        active=state[1:,0]/p
        diff=active-old[1:,1]
        q=np.sum(old[1:,1]*active)
        orth=active-q*old[1:,1]
        seen=boundary@state[:,0]
        wrong=np.sum(prep[:,1]*seen[4:6])**2
        refused=np.sum(seen[6:]**2)
        close([wrong,refused],[p**3*(q-1)**2,p**2*np.sum(orth**2)],"one old input at both actual exits")
        gap=wrong+refused
        close(gap-p**3*np.sum(diff**2),p**2*(1-p)*np.sum(orth**2),"whole discrepancy at the original port")
        return gap
    close(error_at_old_contact(v),0.,"unconditional return at the original port")
    close(error_at_old_contact(bad),p**5,"an exactly correct coarse answer can still fail")
    need(error_at_old_contact(tilted)>0,"even a new perfect classifier is not a return")
    for _,changed in prices:
        need(error_at_old_contact(changed)>0,"old receipt excludes every shifted charge in the control")
    # One held outcome in each distinguishable time slice.
    # No advance to the receiving gate until the other calculation ends.
    wait=E[:,np.r_[np.arange(first_wait+1,size),4]]
    ports=sp.block_diag((sp.eye(6),P,sp.eye(L)),format="csr")
    columns=(E[:,2:4]@sp.csr_matrix(prep),root,E[:,:2]@sp.csr_matrix(prep.T))
    def full(opened,charges=None):
        head,first,answer=columns
        exchange=g
        if charges is not None:
            factor=np.empty(D+end)
            factor[addr]=p**charges
            close(factor[addr],p**charges,"one actual price per occupied edge, not per descendant")
            first=first.multiply(np.r_[np.ones(6),factor[:2],np.ones(size-8)][:,None])
            opened=sp.diags(factor[:D])@opened
            exchange=sp.diags(factor[D:])@g
        return sp.hstack([head,first,answer,E[:,6:first_wait]@opened,last@R@exchange,wait],
                         format="csr")
    step=full(S)
    plain=full(clock["bare"])
    frame=sp.block_diag((sp.eye(6),clock["gauge"],sp.eye(L)),format="csr")
    # Propagate actual inputs on the physical step, not just the path sum.
    launch=E[:,:2].toarray()
    state=step@(step@launch)
    for t in range(L):
        close(state[4:6],0.,"the common receiving contact is not used early")
        close(state[first_wait+t],prep[0],"unchanged record on the same global clock")
        close(product(state.T,state),np.eye(2),"both inputs persist on every paid cut")
        state=step@state
    close(state[4:6],prep,"both parts arrive on the same final tick")
    close(step@state,launch,"exact paid comparison after all calls and returns")
    def err(A):
        return np.max(np.abs(A.data),initial=0.)
    close(err(step@step.T-E),0.,"contraction of the actual fully closed clock")
    close(err(step@frame-frame@plain),0.,"same heat on all clock and scene modes")
    # Operational interpretation. Independently compile the requested
    # effect from the unpermuted pair names, without tracing addr through U.
    alphabet=np.arange(end-1)
    words=(alphabet[:,None]>>np.arange(10,-1,-2))&3
    m0,h0,j,_,_,h1=words.T
    def coded(t):
        return (t==1)|(t==2)
    ok=coded(m0)&coded(h0)&coded(h1)
    invert=(j==2)^bool(turn)
    second=(m0==1)^invert
    target=alphabet.copy()
    target[ok&second]^=3
    target[ok&~second]^=3*4**4
    # Order: held e, active A, then ALL complete names, including refusals.
    command=np.r_[0,1,2+target]
    native=np.r_[0,1,2+alphabet]
    def encode(k):
        base=6+sum(1+2**r for r in range(m+1))+(k-issue)*end
        return E[:,np.r_[first_wait+k,np.arange(base,base+end)]]
    def execute(U,X):
        for _ in range(15):
            X=U@X
        return X
    mapped=encode(issue)
    for k in [issue,issue+15]:
        launch_word=encode(k)
        first_word=execute(step,launch_word)
        need((first_word-encode(k+15)[:,command]).nnz==0,"one source action to its actual paid word")
        mapped=execute(step,mapped)
        expected=command if k==issue else native
        need((mapped-encode(k+15)[:,expected]).nnz==0,"all old tests commute at the requested occurrence")
    # Renaming of the two borrowed pairs. Inputs, the program AND the
    # requested outcome must travel. The unchanged final comparison alone
    # would miss the substitution of one program for the other.
    relabel=np.r_[0,1,2+words[:,[0,5,2,3,4,1]]@key]
    renamed=relabel[command[relabel]]
    need(np.array_equal(relabel[relabel],native) and
         np.array_equal(renamed[relabel],relabel[command]),"renaming commutes with the primitive")
    read=np.r_[-2,-1,h0]
    moved_read=read[relabel]
    need(np.array_equal(moved_read[renamed[relabel]],read[command]),"the same holder follows the test")
    missed=np.count_nonzero(moved_read[command[relabel]]!=read[command])
    need(missed==2**3*4**3 and np.array_equal(moved_read[command[command[relabel]]],read[command[command]]),
         "wrong program is exposed at first receipt and invisible at the last")
    print("first receipt, names, missed with final comparison only",turn,len(native),missed,flush=True)
    def determinant(U):
        outgoing=(E-ports)@U@ports
        gram=outgoing@outgoing.T
        close(err(gram-sp.diags(gram.diagonal())),0.,"all rows through the actual Rg")
        return -33*np.log1p(-z*gram.diagonal()).sum()
    def read_price(charges,expected):
        U=full(S,charges)
        state=launch
        for _ in range(L+2):
            state=U@state
        close(state,boundary@expected,"same charged history operator before the last contact")
        close((U@state)[:2],product(reference.T,expected),"same U to old ports and to determinant")
        return determinant(U)
    changed=[read_price(cost,response) for cost,response in prices]
    need(changed[0]>changed[1]>changed[2],"three actual working prices with one active answer")
    read_price(rewired,tilted)
    # Each copied time position is distinguishable on the full step
    # even when the local letter is unchanged. Allow a clock charge.
    held=np.r_[2,np.arange(first_wait,size)]
    def compare_stops(U,weights,power):
        state=U@launch
        early=state[2:3].copy()
        # A different repeat on the same arrows. Close e immediately.
        # Only the active part continues until g. There is one sum
        # before normalizing, with every refusal and every active name.
        stopped=state.copy()
        stopped[2]=0.
        for tick,column in enumerate(held):
            close(state[column],prep[0]*np.prod(weights[:tick]),"actual cost of waiting on e")
            stopped=U@stopped
            state=U@state
        gamma=np.prod(weights)
        close(state[4],gamma*early[0],"late e includes every clock transition")
        close(stopped[4],0.,"the early receipt is not paid twice")
        delivered=np.vstack((early,stopped))
        gram=product(delivered.T,delivered)
        close(gram,product(prep.T,np.diag([1.,power]),prep),"first handover and g on one actual U")
        fraction=early[0,0]**2/gram[0,0]
        close(fraction,p/(p+(1-p)*power),"one old answer with two stopping times")
        late=U@state
        close(late,gamma*launch,"a common clock charge passes the late forbidden-outcome test")
        close(product(late.T,late)/gamma**2,np.eye(2),"the two late answers still distinguish both inputs")
        return fraction
    close(compare_stops(step,np.ones(L+1),1.),p,"the old outcome has not moved")
    # Both arms pay the same nonzero fee. In the directed part use
    # the same split charges as above. The clean late answer hides
    # both the global factor and the price change, the old cut does not.
    early_share=[]
    for (charges,_),bill in zip(prices,changed):
        duty=charges[:,0]
        need(duty.sum()==24 and np.all(duty>=0),"same total extra clock bill")
        multiplier=np.ones(size)
        multiplier[held]=p**duty
        paid=full(S,charges)@sp.diags(multiplier)
        close(determinant(paid),bill,"the held arm is open and does not pay a second feedback")
        share=compare_stops(paid,multiplier[held],p**48)
        need(share>p+.3,"late comparison alone does not fix the movement of the shared clock")
        early_share.append(share)
    close(early_share,early_share[0],"one origin answer excludes all three hidden redistributions")
    # Admissible motion on a single held position has at most unit
    # amplitude. A compensating pair with unit product fails that check.
    repair=np.array([p,1/p])
    close(np.prod(repair),1.,"a terminal answer sees only the product")
    need(np.max(repair)>1.,"negative cost after endpoint credits on the occupied clock slot")
    print("early share, uncharged and common clock bill",turn,p,early_share[0],flush=True)
    # No second calibration of the receiving line. Check the shared
    # basis change on the entire step, including the opposite assembly.
    x,y=((3/5,4/5) if turn else (12/13,5/13))
    mixer=np.array([[x,-y],[y,x]])
    change=sp.block_diag((product(mixer.T,prep),sp.eye(size-2)),format="csr")
    moved=change@step@change.T
    close(err(change@ports-ports@change),0.,"the old contact is open on both sides")
    close(err((moved-step)[2:,2:]),0.,"same internal action with both settings of the old comparison")
    close(moved[2:4,:2].toarray(),mixer,"measured preparation")
    close(moved[:2,4:6].toarray(),mixer.T,"the same comparison in reverse")
    close(determinant(moved),determinant(step),"the gate and its inverse keep the full price")
    need(abs((product(mixer.T,prep))[1,0])>.05,"replacing just one receiver breaks the old question")
    nominal=product(old,mixer)
    for states in [v,bad,tilted,prices[0][1]]:
        delivered=product(states,prep.T,mixer)
        w=delivered[1:,0]/y
        coarse=np.sum(w*old[1:,1])
        cross=np.sum(nominal[:,1]*delivered[:,0])
        live=np.sum(delivered[:,1]*delivered[:,0])
        close([cross,live],x*y*np.array([coarse-1,np.sum(w*w)-1]),"one old and two current readings")
        if states is v:
            close([cross,live],0.,"no independently fixed mixer needed")
        else:
            need(abs(cross)+abs(live)>1.e-6,"every altered bill fails at least one of the two comparisons")
    J=determinant(step)
    close(J,-33*(math.log1p(-z)*clock["ones"]+math.log1p(-z*p)*clock["middle"]),
          "whole determinant with the short arm included",1.e-8)
    print("issued pair, complete histories, paid clock, three surcharges and overlap",
          turn,end+1,size,round(Z,12),round(gap,12),flush=True)
    return J


def one_pending_order(markers):
    """One encounter, one old appointment. Each number below compares
    its two possible histories without putting both on the same clock."""
    from fractions import Fraction as Q
    unit=np.arange(4)
    cases=[complete_birth([unit,unit,tail],turn,mode="locked")
           for turn,tail in enumerate((unit,np.array([0,2,1,3])))]
    need(cases[1]["ones"]-cases[0]["ones"]==4 and cases[1]["size"]==cases[0]["size"],
         "two adjacent checks, two actual exchanges, no averaging")
    print("one real order per issue, states and paid exits",
          cases[0]["size"],*[r["ones"] for r in cases],flush=True)
    bills=[ordered_calls(c) for c in cases]
    # Keep the comparison inside the price calculation, with all names.
    tested=[whole_receipt(complete_birth([unit,unit,tail],turn,mode="port"),turn)
            for turn,tail in enumerate((unit,np.array([0,2,1,3])))]
    close(tested[1]-tested[0],-264*math.log1p(-z),"synchronous receipt and paid inverse")
    close(tested[1]-tested[0],2*(bills[1]-bills[0]),"two gains, birth rows counted only once")
    close(bills[1]-bills[0],-132*math.log1p(-z),"same two contacts and corrected gain")
    retention_game()
    correction_words()
    ordered_pair()
    early_measurement()
    old_dial(markers)
    for n in (8,16,32,64):
        eager_correction(n,markers)
    delivered_prediction()
    first_slice()
    initial_checks()
    initial_prices(markers)
    old_scale()
    omit_one_receipt()
    for n in (64,128):
        starts=4**4
        gain=32*(2*n**12)**4//n**8
        margin=16*192*3*(16*n**12)**3*starts
        bound=Q(2*margin,gain)
        need(bound==Q(147456*starts,n**4),"one physical order")

        def affine(x):
            v=[0]*74
            for k in (0,5,10,15,64,65):
                v[k]=n**6
            v[64]+=x[0]*n**5//8
            return tuple(v)

        for name,read in [("affine",affine)]+[
                (label,material_wave(n,[Q(1,5),-Q(1,7)],(0,0,0),vac))
                for label,vac in (("sourced",False),("removed",True))]:
            odds=issued_differences(n,read,markers)
            for col in (0,1):
                vals=[Q(abs(pair[col]),gain) for pair in odds]
                missed=[i for i,r in enumerate(vals) if r>bound]
                expected={"affine":[66],"sourced":[],"removed":[1,5]}[name]
                need(missed==(expected if n==128 else []),"only the stated rows are lost")
                if name=="affine":
                    need(max(vals)==vals[66]==Q(3,16),"archived sharp control")
                    need(abs(odds[66][col])==96*n**40,
                         "minimum number of unrefutable inputs per q D2, each orientation")
                elif name=="sourced":
                    need(0<max(vals)<Q(1,10**6),"nonzero but admissible errors")
                else:
                    need(Q(18,100)<max(vals)<Q(19,100),"same geometry without matter")
            print("one order, both orientations",n,name,bound,float(max(
                  Q(abs(x),gain) for line in odds for x in line)),missed,flush=True)


def verdict_probes():
    markers = literal_retention()
    actual_orders()
    paid_local_program()
    coherent_seam()
    complementary_questions()
    field_arms(markers)
    stationary_charges()
    serial_orientations()
    study_replay(markers)
    whole_turn(markers)
    unscaled_angles(markers)
    memory_gain()
    repeated_header()
    first_receipts()
    delta = actual_birth()
    relay_check()
    public_names()
    visible_tally()
    allocation_test(markers)
    repeated_answer(markers)
    one_answer(markers)
    one_answer(markers,True)
    one_pending_order(markers)
    exact_wave(markers)
    separated_scales(markers)
    exact_matter_counts(markers)
    wave_variation()
    wave_jets()
    layer_symbol()
    varying_wave(markers)
    material_trial(markers)
    record_jets(markers)
    for n in (16,32,64):
        two_ward(n, markers)
    count_unreduced()
    lifted_price(markers)
    need(delta == 8, "four adjacent pairs per issued correction")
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


def ordered_calls(clock, past=0):
    """Two preselected receipt numbers, including the failed requests.
    Only address and availability are read. Never feed a passive row back
    into the open programme, or condition on a given time of arrival.
    """
    import scipy.sparse as sp
    S,g,P=clock["S"],clock["g"],clock["P"]
    L,end=clock["ticks"],g.shape[0]
    need(np.all(np.diff(S.indptr)[2:]==1) and S.indptr[2]==0 and
         np.all(np.diff(g.indptr)==1),"single predecessor before passive identification")
    # Lift each open terminal occurrence to its path. Stage zero consists
    # of the two already held names. The final exchange is a real payment.
    leaves=np.arange(end)
    path=np.empty((L+1,end),dtype=np.int32)
    path[L]=S.shape[0]+leaves
    path[L-1]=S.shape[1]+g.indices
    for i in range(L-1,0,-1):
        path[i-1]=S.indices[path[i]-2]
    need(path[0,0]==0 and np.all(path[0,1:]==1),"correct old signer")
    incoming=np.r_[math.sqrt(p),p,S.data,g.data]
    power=np.cumprod(incoming[path]**2,axis=0)
    event=np.r_[P.diagonal(),np.ones(end)][path].astype(bool)
    # Derive the reference shares from the labels alone. A two-child
    # column is a birth. Only its first child reports at this stage.
    degree=np.bincount(S.indices,minlength=S.shape[1])
    born=degree[path[:L-1]]==2
    exponents=1+path[0]+np.sum(born*(1+(~event[1:L])),axis=0)
    mass=p**exponents
    close(mass.sum(),1.,"all signatures, successful or not")
    close(power[L]/mass,1.,"price against the old names, including refusals")
    need(np.all(event[:,0]) and np.all(event[past]),"old name and complete handover")
    counted_power(clock,path,event)
    if past:
        paid_starts(path,event,incoming,mass,past)
    paid_starts(path,event,incoming,mass,L-1)
    count=np.cumsum(event,axis=0)-1
    # First full disclosure, not the birth of the last bit.
    b=past+1+int(np.argmax(event[past+1:].all(axis=1)))
    m=b-past-1
    x=int(np.flatnonzero((count[b-1]==count[past]) & ~event[1])[0])
    r=int(count[past,x])+1
    def stop(j,deadline=L):
        return np.where(count[deadline]>=j,np.argmax(count>=j,axis=0),deadline)
    first_stop=stop(r,b)
    need(x>0 and (r<=past if past else r==1) and first_stop[0]==r and first_stop[x]==b,
         "first overlap at disclosure")
    # Longer preparations have their own full handovers. Do not drop
    # any of their fees, or rely on a width bound for the whole circuit.
    tests=[first_stop,b]
    u=b
    while u<L:
        v=int(np.flatnonzero(event[:u+m+1].all(axis=1))[-1])
        need(v>u,"distance between full handovers")
        request=stop(u,v)
        need(request[0]==u and request[x]==v and count[v-1,x]<u,
             "same exposed columns on the two actual handovers")
        tests.extend((request,v))
        u=v
    # These are *occupied* coincidences, including every refusal at g.
    # Two unequal address-dependent terminal efficiencies and their
    # serial use recover the normalized raw shares on each cut.
    # Resolve the circularity about the intervening working P. An
    # issuer may ask specifically about the birth notices, disclosure and
    # final handover. Identify these by the stages of the word alone.
    # The two calls below do not query any internal comparison.
    dates=np.flatnonzero(born.any(axis=1))+1
    openings=dates[np.r_[np.diff(dates)>1,True]]+1
    starts=dates[np.r_[True,np.diff(dates)>1]]-1
    schedule=np.sort(np.r_[dates,openings,starts[1:],L])
    need(openings[-1]==b and starts[-1]==past and np.all(event[openings]),
         "actual scheduled disclosure after every birth interval")
    issue=event[schedule]
    rc=np.cumsum(issue,axis=0)
    j=2*len(openings)-1
    first=np.argmax(rc>=j,axis=0)
    second=len(schedule)-1
    early_notice=schedule[first]
    latest=np.where(rc[-1]>=second,schedule[np.argmax(rc>=second,axis=0)],L)
    # No births on this delayed lineage reach P. All earlier g's and
    # their disclosure stages are included once.
    witness=int(np.flatnonzero(~event[dates].any(axis=0))[0])
    need(early_notice[0]==schedule[j-1] and early_notice[witness]==b and
         latest[0]==b and latest[witness]==L and (past==0 or schedule[j-1]<=past),
         "two fixed ordinals suffice without knowing the inner contacts")
    for t in tests+[early_notice,latest]:
        labels,first,inv=np.unique(path[t,leaves],return_index=True,return_inverse=True)
        inv=inv.reshape(-1)
        w=np.bincount(inv,weights=mass)
        received=power[t,leaves][first]
        close(received/w,1.,"actual first exposure equals the whole cylinder",1.e-9)
        def readout(rate):
            u=received*rate
            return u/u.sum()
        f=(2+labels%5)/7
        h=(3+labels%7)/11
        combined=readout(f)*readout(h)/readout(f*h)
        close(combined/combined.sum()/w,1.,"recover all raw shares",1.e-9)
    # Move an excess first charge from B's waiting child to its next
    # payment. Every ordinal reading, including all failures, is unchanged.
    # A full paid exchange makes the moved charge impossible for a contraction.
    early=int(path[1,np.flatnonzero(event[1,1:])[0]+1])
    late=int(path[1,x])
    need({early,late}=={3,4} and not event[1,x],"the first unpaid wait")
    close(incoming[[early,late]],[math.sqrt(p),p],"two birth entries")
    q=np.ones(S.shape[0])
    q[:2]=p
    U=sp.hstack([S,clock["R"]@g],format="csr")
    T=U@sp.diags(q,format="csr")
    moved=T.tocsc(copy=True)
    root=slice(moved.indptr[1],moved.indptr[2])
    moved.data[root][moved.indices[root]==late]=U[late,1]
    moved.data[moved.indptr[late]:moved.indptr[late+1]]*=p
    def err(x):
        return np.max(np.abs(x.data),initial=0.)
    base=U[:,:2]
    close(err(T@T.T-sp.eye(T.shape[0])+(1-p*p)*(base@base.T)),0.,
          "contraction, with loss only on the first two columns")
    defect=moved[:,S.shape[1]:].T@moved[:,1]
    need(abs(np.sum(defect.data**2)-p**3*(1-p)**2)<1.e-10,
         "an isometric terminal subspace forbids the hidden shift")
    close(np.sum(moved[:,1].data**2),p**3+p**2,"the single column alone would pass")
    # The shift cancels on every leaf, since no receipt is issued at late.
    by_row=moved[:,:S.shape[1]].tocsr()
    shifted=np.cumprod(np.r_[math.sqrt(p),p,by_row.data,g.data][path]**2,axis=0)
    for t in [early_notice,latest]+[stop(i) for i in range(1,L+1)]:
        close(shifted[t,leaves]/power[t,leaves],p*p,"common fee, two different placements")
    # Keep the unknown entrance debit in both operators. On a longer
    # record it stays at the original two columns and changes one archive row.
    Q=sp.eye(T.shape[0],format="csr")-P
    d=Q@T@P
    u=Q@U@P
    actual,ideal=d@d.T,u@u.T
    active_feedback(clock,U,Q,ideal,path,event,early,late)
    paid_pair(clock,path,past)
    if past:
        previous_letter(clock,path,past)
    gap=actual-ideal
    delta=sp.csr_matrix(([p**4-p**2],([late],[late])),shape=gap.shape)
    close(err(gap-delta),0.,"one retained spectral change, even on continuation")
    close(ideal[late,late],1.,"last exchange supplies the missing part")
    def feedback(A):
        vals=A.diagonal()
        close(err(A-sp.diags(vals)),0.,"orthogonal occupied outputs")
        return -33*np.log1p(-z*vals).sum()
    paid=feedback(actual)
    J=paid-feedback(ideal)
    close(J,33*(math.log1p(-z)-math.log1p(-z*(p+p**4))),"full paid correction")
    G=clock["gauge"]
    # Form by known column norms to avoid the dense terminal product.
    flat=sp.hstack([clock["bare"],clock["R"]@g],format="csr")@sp.diags(q)
    gram=sp.diags(q*q)
    V=gram-T-T.T
    close(err(V@G-G@(gram-flat-flat.T)),0.,"charged temporal Hodge block")
    print("ordered calls, hidden cross term, archive difference",
          L,(j,second),r,tests[1::2],end,np.sum(defect.data**2),J)
    return paid


def counted_power(clock,path,event):
    """Weights use birth deadlines only. The final passive change of
    basis is part of the raw norm, never a second billed exchange.
    """
    S,g,P,R=(clock[key] for key in ("S","g","P","R"))
    degree = np.r_[np.bincount(S.indices,minlength=S.shape[1]),np.ones(g.shape[1],int)]
    sender = np.r_[S.indices,S.shape[1]+g.indices]
    birth = degree[sender]==2
    now = np.r_[P.diagonal()[2:],np.ones(g.shape[0])].astype(bool)
    wait = birth&~now
    need(np.all((degree==1)|(degree==2)) and wait.sum()*2==birth.sum(),
         "all columns, delayed birth only on a second child")
    # Lengths of the actual occupied names, including earlier releases.
    step = birth.astype(int)+wait
    length = np.zeros(len(step)+2,dtype=np.int64)
    length[:2] = [1,2]
    for x,y in zip(path,path[1:]):
        length[y] = length[x]+step[y-2]
    need(np.all(length[2:]==length[sender]+step) and
         np.all(~wait[path[1:]-2]|~event[1:]),"one filled address per arrow")
    # Independent capacity calculation. Each old B word branches once
    # at a birth. Later occurrences of the same name are due in full.
    total = deferred = m = 0
    for layer in path[1:]:
        width = len(np.unique(layer))-1
        need(width in (2**m,2**(m+1)),"no unaccounted release")
        if width==2**(m+1):
            deferred += 2**m*4 + (3*m*2**m)//2
            m += 1
        total += 1+2*width+(3*m*width)//2
    need(total==length[2:].sum() and deferred==length[2:][wait].sum(),
         "occupied resolution slots by phase and by arrow")
    # The last handover is charged once, including its full passive
    # decomposition. D counts only outputs born into a delay.
    n = S.shape[1]
    closure = (R@g).tocsr()
    last = np.bincount(closure.indices,weights=closure.data**2,minlength=g.shape[1])
    raw = np.r_[S.data**2,last[g.indices]]
    close(last,1.,"all exchange columns included")
    close(raw,np.where(wait,p*p,np.where(birth,p,1.)),"actual reference power")
    for inputs in (np.ones(len(degree),bool),P.diagonal().astype(bool)):
        use = inputs[sender]
        drows = 2+np.flatnonzero(wait&use)
        marked = closure[drows,:]
        share = np.bincount(marked.indices,weights=marked.data**2,minlength=g.shape[1])
        close(np.asarray(marked.multiply(marked).sum(axis=1)).ravel(),p,
              "one detail per delayed birth, also after extension")
        w = np.where(degree==2,1/p,1.)
        w[n:] -= share
        need(w.min()>=p**2-1.e-12 and np.all(inputs[n:]),"lower bound on every input")
        extra = np.where(wait&use,raw,0.)
        extra[len(S.data):] = share[g.indices]
        close((raw*w[sender]+extra)[use],1.,"one unit on each distinct paid arrow")
        # An independently chosen loss on each actual input, not a
        # time-dependent change common to all the active addresses.
        price = (np.arange(len(w))%17)/32.
        loss = -np.expm1(price*math.log(p))
        row_loss = p*p*loss[sender[drows-2]]+marked.multiply(marked)@loss[n:]
        col_loss = np.sum(w[inputs]*loss[inputs])
        both = col_loss+np.sum(row_loss)
        close(both/use.sum(),np.mean(loss[sender[use]]),"raw row and column totals")
        need(p*p*loss[inputs].sum()<=both<=-math.log(p)*price[sender[use]].sum(),
             "one ledger controls the unscaled total deficit")
    # Two unequal exchanged words. Same actual total and code sum.
    j,k = len(S.data)+1,len(S.data)+2
    m = length[k+2]-length[j+2]
    need(m==1 and not wait[j] and not wait[k],"two complete exchanged words")
    close(p**length[k+2]+p**length[j+2],p**(length[k+2]-m)+p**(length[j+2]+m),
          "permutation of two paid lengths preserves the code sum")
    gain = p**(2*m)+p**(-2*m)-2
    close(gain,1.,"the weighted reading detects this permutation")
    # Moving a quarter unit from BB to BA decreases the input norm
    # but the BB row exceeds its raw power limit. Use the true R row.
    low,high = np.flatnonzero(sender==1)
    need(not wait[low] and wait[high],"same B input, distinct release times")
    u = .25
    deficit = p*p**(2*u)+p*p*p**(-2*u)-1
    spill = p*p*p**(-2*u)+np.sum(closure[2+high,:].data**2)-1
    close(deficit/p+spill,p**(2*u)+p**(-2*u)-2,"unequal terms on one parent")
    need(p+p**(3+u)+p**(4-u)<1 and deficit<0<spill and deficit/p+spill>0,
         "a total payment and all column bounds can miss a delayed overflow")
    print("one ledger, inputs, delayed births, slots, column and row changes",
          len(degree),wait.sum(),total,round(deficit,10),round(spill,10),flush=True)


def paid_starts(path, event, incoming, mass, end):
    """One last receiver, three ways of asking for an old origin.
    Each history has exactly one starting address in each test.
    'end' and 'last' are open occupied stages, before passive folding.
    """
    last = len(path)-1
    need(0 < end < last and event[0].all() and event[end].all() and event[last].all(),
         "complete questions use only existing occupied P")
    _,first,origin = np.unique(path[end],return_index=True,return_inverse=True)
    μ = np.bincount(origin,weights=mass)
    close(μ[0],p,"same early A")
    need(np.all((origin==0)==(path[0]==0)),"the same A, all refusals in B")
    base = incoming[path[1:end+1,first]]**2
    future = np.prod(incoming[path[end+1:]]**2,axis=0)
    close(np.bincount(origin,weights=future),1.,"all descendants of each address")
    full = event[:end+1].all(axis=1)
    i = int(np.flatnonzero(full[:-1]&~full[1:])[-1])
    j = i+int(np.flatnonzero(full[i+1:])[0])
    need(i>0 and i<j<end,"entry to the joint test and next full release")

    def share(x):
        return x/x.sum()

    def read(whole,late,mixed,u,t):
        # No pre-normalization counts or detector responses enter here.
        q,r,ell,ellB = late/u,mixed/t,whole/μ,whole[1:].sum()/p**2
        return ell*q[0]*r[1]/(q*ellB*r[0])

    def receive(w,sensor,u,t):
        h = np.bincount(origin,weights=future*sensor)
        need(np.all(h>0) and np.max(sensor)<=1.,"visible even on failures")
        whole = w*h
        late = u*h
        mixed = t*np.array([h[0],whole[1:].sum()/p**2])
        return share(whole),share(late),share(mixed)

    def trial(kind,fee=0.):
        charged = base.copy()
        if kind=="first":
            charged[0] *= .75
        elif kind=="tick":
            charged *= .75
        elif kind=="split":
            charged[i] *= 1-fee
            charged[j] *= .5/(1-fee)
        elif kind=="hidden":
            # The fee is different even on two children of one birth.
            charged[0,1:] *= np.where(event[1,first[1:]],.25,.875)
        w = np.r_[p,np.full(len(μ)-1,p**2)]*np.prod(charged,axis=0)
        u = share(1.+np.arange(len(μ))%7)
        t = np.array([.4,.6])
        sensor = .19+.67*((np.arange(len(mass))*13)%19)/19
        estimates = receive(w,sensor,u,t)
        recovered = read(*estimates,u,t)
        close(recovered/(w/μ),1.,"arbitrary final efficiencies and actual input fractions")
        gap = -np.sum(μ*np.log(recovered))
        close(gap,-np.sum(μ*np.sum(np.log(charged/base),axis=0)),
              "full mean loss, including the initial payment")
        # Match the offers, not the registered responses. A biased
        # receiver can still have the very same law on the three tests.
        old = np.array([p,p**2])
        N,Q,M = receive(w,sensor,μ,old)
        direct = (N/Q)*(Q[0]/M[0])*(M[1]/N[1:].sum())
        close(direct/recovered,1.,"same powers from two sets of registered openings")
        δ = max(np.sum(np.abs(N-Q))/2,abs(M[0]-N[0]),abs(M[0]-Q[0]))
        floor = min(np.min(N),np.min(Q),np.min(M),N[1:].sum())
        need(gap*floor <= 3*δ+1.e-13,"nonzero excess needs a visible timing signal")
        if kind=="unit":
            need(δ<1.e-11 and np.ptp(Q/μ)>.01,
                 "no signal even though signatures are detected unequally")
        if kind=="split":
            close(N/Q,1.,"two ordinary starts cannot see the fee")
            need(δ>.01,"a mixed opening detects the fee even with detector bias")
        whole,late,mixed = receive(w,np.ones_like(mass),μ,old)
        close(late/μ,1.,"all late starts preserved")
        if kind=="hidden":
            need(np.ptp(whole/μ)>.4 and gap>0.,"earlier child in Q was not discarded")
        else:
            close(whole/μ,1.,"a complete normalized readout can hide the loss")
            close((mixed[1]/p**2)/(mixed[0]/p),np.exp(-gap),"old odds expose common loss")
        if kind=="split":
            close(gap,math.log(2.),"the same final power for distinct fees")
        elif kind=="unit":
            close(gap,0.,"the reference input passes with unequal detection")
        elif kind=="tick":
            close(gap,-end*math.log(.75),"normalization at each tick requires gain")
            need(np.all(w<μ),"normalization of each step would violate passive delivery")
        elif kind=="first":
            close(gap,-math.log(.75),"even a single common first fee changes the odds")
            # A replay from the root, or quoting a tally instead of the
            # actual mixed input, masks this fee. All three tests pass.
            root = share(old*np.array([.75,1.]))
            replay = receive(w,np.ones_like(mass),μ,root)
            close(replay[2],old,"replayed A includes the fee at the first step")
            close(read(*replay,μ,old),1.,"false calibration by a retrospective tally")
            close(read(*replay,μ,root),.75,"registered inputs detect the first fee")
        return gap

    trial("unit")
    for fee in (.125,.25,.5):
        split = trial("split",fee)
    print("paid starts, stages, names, contacts, log losses first, all, hidden, split",
          end,last,len(μ),i,j,*(round(x,10) for x in
          (trial("first"),trial("tick"),trial("hidden"),split)),flush=True)


def active_feedback(clock,U,Q,ideal,path,event,early,late):
    """Only active inputs are constrained. Include tilted bases and
    nonuniform rates on the exchange, even on a continued clock.
    """
    import scipy.sparse as sp
    S,g,P=(clock[key] for key in ("S","g","P"))
    active=P.diagonal().astype(bool)
    n=S.shape[1]
    want=ideal.diagonal()
    need(np.all(active[n:]),"only active inputs to the closing exchange")
    def check_zero(A,label):
        close(np.max(abs(A.data),initial=0.),0.,label)
    def norm(A):
        return np.sum(A.data**2)
    def gram(A):
        return A@A.T
    # An active open parent owns all its output rows. An old waiting
    # column sees none of them, nor any column of the closing exchange.
    hidden=S[:,~active[:n]]
    check_zero(hidden.T@S[:,active[:n]],"disjoint predecessor lists")
    check_zero(hidden.T@U[:,n:],"fixed passive complement")
    # No common price on the final input. Charge one extra unit on
    # just one full word. The delayed Gram is no longer diagonal.
    v=U[:,-1]
    u=Q@v
    loss=1-p**2
    d=loss*norm(u)
    close(norm(v),1.,"one full old word including every birth")
    support=u.nonzero()[0]
    need(len(support)>1 and 0<d<=loss,"several coupled output rows")
    a=u[support,:].toarray().ravel()
    diag=want[support]
    F=np.diag(diag)-loss*np.outer(a,a)
    need(np.max(abs(F-np.diag(F.diagonal())))>1.e-3,
         "the correction is not a scalar on phases")
    sign,logdet=np.linalg.slogdet(np.eye(len(F))-z*F)
    shift=logdet-np.log1p(-z*diag).sum()
    close(shift,math.log1p(z*loss*np.sum(a*a/(1-z*diag))),"all changed eigenvalues")
    need(sign>0 and z*d-1.e-13<=shift<=z*d/(1-z)+1.e-13,"both trace bounds")
    # Moving a uniform fee between entry and exit of a joint display
    # changes the bound sharply. Use the real, final pair of contacts.
    full=event.all(axis=1)
    i=int(np.flatnonzero(full[:-1]&~full[1:])[-1])
    j=i+int(np.flatnonzero(full[i+1:])[0])
    ii,jj=path[i],path[j]
    need(len(np.unique(ii))==len(ii) and len(np.unique(jj))==len(jj)
         and np.all(active[ii]),"working entry and exit, no repeated addresses")
    Li=Q@U[:,ii]
    Lj=Q@U[:,jj[active[jj]]]
    R=np.count_nonzero(~event[i+1])
    close(norm(Li),R,"all entry losses")
    check_zero(Lj,"no loss on a return to full disclosure")
    need(R>0 and np.allclose(want[Li.nonzero()[0]],1.),"unit loss subspace")
    close(gram(Li).diagonal()[Li.nonzero()[0]],1.,"unit entry rows")
    # A common *unknown* first power multiplies the whole active
    # ensemble. Every waiting column may be billed differently.
    alpha=.75
    idx=np.flatnonzero(active)
    pi=1+idx%7
    pi=pi/pi.sum()
    gain=np.where(active,alpha,np.where(np.arange(len(active))%2,p**2,p**4))
    prior=gain[idx]*pi
    close(prior/prior.sum(),pi,"no information about the active start")
    # The row projection has the same power after scaling, irrespective
    # of the unobserved waiting-to-waiting prices.
    G=Q@(U@sp.diags(np.sqrt(gain),format="csr"))@P
    check_zero(gram(G)-alpha*ideal,"one reference power on the whole active image")
    # Preserve every column norm while replacing an occupied sender by
    # a waiting sender. Orthogonality to the old waiting inputs is lost.
    k=ii[np.flatnonzero(~event[i+1])[0]]
    l=jj[np.flatnonzero(~active[jj])[0]]
    need(active[k] and not active[l],"a current caller and a waiting name")
    close(norm(Q@U[:,k])-norm(Q@U[:,l]),1.,"a lost unit with no total power loss")
    close(norm(hidden.T@U[:,l]),1.,"spare input violates the address test")
    for xi in (0.,.125,.25):
        other=1-.75/(1-xi)
        close((1-xi)*(1-other),.75,"same bill along each retained path")
        net=xi*norm(Li)+other*norm(Lj)
        price=33*R*math.log1p(z*xi/(1-z))
        close(net,xi*R,"observable deficit")
        need(33*z*net<=price<=33*z*net/(1-z),"sharp scale of the common bill")
    # A false positive if only individual column norms are measured.
    # Swap the powers of BA and BB on the active root. The Kraft
    # bound and every squared column norm survive. The passive
    # complement has a nonzero overlap with this new column.
    v=sp.csr_matrix(([p,math.sqrt(p)],([early,late],[0,0])),shape=(len(active),1))
    close(norm(v),1.,"same total power at the first birth")
    cross=norm(U[:,n:].T@v)
    close(cross,(p-p*p)**2,"the old complementary input catches the tilt")
    need(p+2*p**3.5<1 and want[late]+p-p**2>1.2,
         "an allowed code and a spurious gain on the first waiting row")
    # Trace norm sees the two singular shifts even though the signed
    # trace loss is zero. On the output just the first delayed row moves.
    drift=p-p*p
    eps=np.sum(np.abs(np.linalg.eigvalsh([[0.,drift],[drift,0.]])))
    close(eps,2*math.sqrt(cross),"absolute deviation of the active Gram matrix")
    exact=math.log1p(-z)-math.log1p(-z*(1+drift))
    need(0<exact<=z*eps/(1-z*(1+drift)),"price bound when there is gain")
    # With a real contraction the same tilt is possible. Attenuate
    # this input and the terminal family by p. Their two range
    # projections add to at most 2 p^2 I. All others are orthogonal.
    need(2*p**2<1,"full tilted contraction")
    closing=U[:,n:]
    Qg=Q@closing
    tilt=p*p*norm(Q@v)
    tilt_loss=loss*norm(Qg)+p*p-tilt
    tilt_total=loss*(g.shape[1]+1)
    need(0<tilt_loss<tilt_total,"bound for a nonparallel first pair")
    print("active inputs, entry, one ending, tilted loss, forbidden overlap",
          active.sum(),R,round(d,10),round(tilt_loss,10),round(cross,10),flush=True)


def paid_pair(clock,path,past):
    """Ask only about the two existing delayed outputs after the exchange.
    The denominator is a coarser reading of the very same output.
    """
    g,R,P=(clock[key] for key in ("g","R","P"))
    held=(R@g).tocsr()
    # Locate the latest letters by the actual growth of the open alphabet.
    width=(len(np.unique(layer))-1 for layer in path[past:-1])
    birth=past+1+np.flatnonzero(np.diff(list(width)))
    need(len(birth)%4==0 and len(birth)>=4,"one moving and one retained list")
    names=np.arange(g.shape[0]-1)
    first=[np.flatnonzero(((names>>s)&3)==1) for s in range(0,len(birth)//2,2)]
    def entries(x,y):
        return np.array([np.asarray(t.sum(axis=0)).ravel()
                         for t in (x.multiply(x),x.multiply(y),y.multiply(y))])
    count=0
    for a,ab in enumerate(first):
        s=2*a
        ba=ab+(1<<s)
        # Take the incoming columns, including the physical handover.
        # The swapped output contains the selected pair in its second list.
        cols=g.indices[1+ab],g.indices[1+ba]
        need(np.all(cols[1]-cols[0]==1<<(s+len(birth)//2)),
             "the unexchanged word would test the wrong holder")
        i,j=birth[-s-2],birth[-s-1]
        need(j==i+1,"adjacent issued pair")
        lo,hi=path[i].min(),path[j].max()+1
        x,y=(held[:hi,c] for c in cols)
        H=entries(x,y)
        wait=np.flatnonzero(P.diagonal()[lo:hi]==0)+lo
        D=entries(x[wait],y[wait])
        tail=sum(((ab>>k)&1 for k in range(s)),np.full_like(ab,s))
        scale=p**tail
        close(H/scale,[ [1.],[0.],[1.] ],"occurrence through both issued positions")
        close(D/scale,[[p-p**4],[-p**4],[p-p**4]],"same two birth delays")
        # One positive filling, no phase choice. A previous disclosure
        # of the answer on either side kills exactly the cross term.
        ratio=(D[0]+2*D[1]+D[2])/(H[0]+2*H[1]+H[2])
        tagged=(D[0]+D[2])/(H[0]+H[2])
        close(tagged-ratio,p**4,"loss of the old question on issuing the choice")
        close((D[0]+p*D[1]*2+p*p*D[2])/(H[0]+p*p*H[2]),
              tagged-2*p**5/(1+p*p),"unequal real amplitudes")
        count+=len(ab)
    print("pairs at the paid exchange, marked and coherent",
          count,round(tagged[0],10),round(ratio[0],10),flush=True)
    # Put the chosen pair last in the list received after g. Every
    # earlier prefix is allowed. There is no rare suffix to select.
    import scipy.sparse as sp
    i,j = birth[-2:]
    lo,hi = path[i].min(),path[j].max()+1
    wait = np.flatnonzero(P.diagonal()[lo:hi]==0)+lo
    last = held[wait,:][:,g.indices[1:]]
    v = np.array([p,p*math.sqrt(p),p*math.sqrt(p),p*p])
    eye = np.eye(4)
    Qpair = p*(eye-np.outer(v,v))
    blocks = len(names)//4
    resid = last.T@last-sp.kron(sp.eye(blocks),Qpair,format="csr")
    close(np.max(np.abs(resid.data),initial=0.),0.,"last two delays on all four letters")
    # Work with one already occupied bit in the preceding pair. After
    # the actual emission compare its value to the returned word OR
    # use the delayed rows. Include the two invalid formats.
    stored = last[:,4:12]
    close((stored.T@stored).toarray(),np.kron(np.eye(2),Qpair),
          "the old register separates the two sectors of the answer")
    gap = p*p*(1-math.sqrt(1-p**3))
    for b in (1,2):
        # b is the letter (AB or BA) conflicting with the stored bit.
        nonconflict = np.delete(eye,b,axis=0)
        close(np.linalg.eigvalsh(product(nonconflict,Qpair,nonconflict.T))[0],p**4,
              "minimum delay at zero literal error")
        operator = p*p*np.outer(eye[b],eye[b])+p*Qpair
        close(np.linalg.eigvalsh(operator)[0],gap,"minimum randomized failure")
    for mask in range(16):
        bit = (mask>>np.arange(4))&1
        signal = np.zeros(8)
        signal[np.arange(4)+4*bit] = v
        delivered = stored@signal
        prob = np.sum(delivered*delivered)
        q = np.sum(v*v*bit)
        close(prob,2*p*q*(1-q),"the recorded answer is retained, including AA and BB")
        if bit[1]!=bit[2]:
            need(prob>p**4 and p*prob>gap,"one trial distinguishes unequal answers")
        if np.all(bit==bit[0]):
            close(prob,0.,"a correct constant answer has no last delay")
    print("full four-letter blocks, sharp delay and randomized floor",
          blocks,round(p**4,10),round(gap,10),flush=True)
    if past:
        # Feed all old exchanged names through the genuine old inclusion.
        # A nonconstant price with the old conditional mean first shows
        # up in the previously empty waiting details of the new suffix.
        bits=len(birth)
        width=2**bits
        owners=len(names)//width
        freq=np.array([p**(bits+bin(x).count('1')) for x in range(width)])
        close(freq.sum(),1.,"every new continuation")
        def send(weight):
            V=sp.kron(sp.eye(owners,format="csr"),(np.sqrt(freq)*weight)[:,None],
                      format="csr")
            return held[:,g.indices[1:]]@V
        shift=np.where(np.arange(width)<width//2,p**2,-p)*.25
        close(np.sum(freq*shift),0.,"preserve the old mean")
        base=send(.75)
        changed=send(.75+shift)
        cut=path[birth[0]].min()
        q=np.flatnonzero(P.diagonal()==0)
        prev=q[q<cut]
        fresh=q[q>=cut]
        def squares(X):
            return np.asarray(X.multiply(X).sum(axis=0)).ravel()
        close(squares(base[fresh]),0.,"one value throughout the new issue")
        close(squares(base[prev]-changed[prev]),0.,"mean alone passes on the old input")
        close(squares(changed[fresh]),p*np.sum(freq*shift**2),"new delayed power")
        close(squares(changed[fresh]),p**4/16,"cost of the invisible old mean")
        need(np.all(squares(base[prev])>0),"every old B name leaves a measured delay")
        print("old B inputs, extensions, added delayed power",
              owners,width,round(p**4/16,10),flush=True)


def stationary_charges():
    """Paid assignment of a stationary place. Count axes, including
    both erroneous pairs. Test (61л) independently of field selection.
    """
    X=np.arange(8,dtype=np.int64)
    old=np.arange(4096,dtype=np.int64)
    col=(old[:,None] >> (3*np.arange(4))) & 7
    signs=(X[:,None] >> np.arange(3)) & 1
    move=col[:,0,None] ^ np.bitwise_xor.reduce(
        col[:,None,1:]*signs[None,:,:],axis=2)
    for t in X:
        for s in X[:t]:
            pairs=8*move[:,t]+move[:,s]
            need(np.all(np.bincount(pairs,minlength=64)==64),
                 "each pair of different fillings, all old unit axes")
    # The twelve commands on whole letters, including AA and BB.
    words=np.arange(4**6,dtype=np.int64)
    digit=(words[:,None] >> (2*np.arange(6))) & 3
    valid=(digit==1)|(digit==2)
    valid_x=valid[:,:3]@(1 << np.arange(3))
    target=(digit[:,3:]==2)@(1 << np.arange(3))
    bitmask=signs@(3 << (2*np.arange(3)))
    pick=words[valid.all(axis=1)]
    def ordinal(y):
        return np.sum((1+((y[...,None] >> np.arange(3)) & 1))
                      << (2*np.arange(3)),axis=-1)
    literal=ordinal(X[:,None])+64*ordinal(X[None,:])
    need(np.array_equal(np.sort(literal.ravel()),pick),"all valid starts once")
    physical=X[None,:,None]^move[:,None,:]
    cost=((digit>>1)+(digit&1)).sum(axis=1)+12
    for invert in (False,True,None):
        first,second=digit[:,0],digit[:,1]
        rev=second==2 if invert is None else invert
        r=np.where(rev,((first&1)<<1)+(first>>1),first)
        pos=(r%2==0)&valid[:,1]
        neg=(r%2==1)&(second==3*(r//2))
        for prob in (p,p*p):
            mass=prob**cost
            close(mass[neg].sum(),p*p*mass[pos].sum(),
                  "hidden mass includes all incorrect formats")
    for i in range(0,len(old),64):
        rows=slice(i,i+64)
        coded=np.broadcast_to(words,(64,len(words))).copy()
        for k in range(12):
            gate=((old[rows]>>k)&1)[:,None]*valid[:,k%3]
            if k>=3:
                gate*=digit[:,2+k//3]==2
            coded^=gate*(3 << (2*(k%3)))
        undo=bitmask[move[rows][:,target]&valid_x]
        need(np.all((coded^undo)==words) and np.all(cost[coded]==cost),
             "full length-preserving inverse, all formats and orientations")
        need(np.all(coded[:,literal]==ordinal(physical[rows])+64*ordinal(X)),
             "literal assignment before the full turn")
    # Hold one stationary place fixed. Test both readings and the
    # mixed reading of #469 on it, then a rule using all six signs.
    for side in (1,-1,0,2):
        first=literal & 3
        second=(literal>>2) & 3
        reverse=True if side==-1 else ((second==2) if side==0 else False)
        fee=np.where(reverse,first==1,first==2).astype(np.int64)
        if side==2:
            fee=((1+X[:,None]**2+X[:,None]*X+3*X) % 5)//2-1
        # Test each coefficient of j(p^2), j(p^4), j(p^6) as an integer.
        for value in (-1,0,1):
            hit=(fee==value).astype(np.int64)
            err=8*hit[physical,X]-hit.sum(axis=0)
            cov=err.transpose(1,2,0)@err.transpose(1,0,2)
            need(np.all(cov[:,~np.eye(8,dtype=bool)]==0),
                 "no cross terms on any logical address")
            count=err.sum(axis=2)
            need(np.all(count.sum(axis=0)==0) and
                 np.all(np.abs(count).sum(axis=0)**2 <= len(old)**2*8*64),
                 "absolute deviations before choosing the field")
        if side==2:
            continue
        tally=fee[physical,X].sum(axis=2)
        need(np.all(tally.sum(axis=0)==4*len(old)),"the same total for each ruler")
        bad=np.count_nonzero(tally!=4,axis=0)
        need(np.all(bad==512),"unbalanced individual copies must not be discarded")
        # Access to the full old word recovers the unassigned meter.
        read=fee[physical^move[:,None,:],X].sum(axis=2)
        need(np.all(read+read[:,X^2]==8*(1+side*(2*(X&1)-1))),
             "same disclosed answers but original relative prices")
    print("stationary charge, all physical assignments, atypical copies per ruler",
          len(words)*len(old),int(bad[0]),flush=True)

    # Coefficients now use triples. A tariff sees one old letter,
    # addressed by the whole current place. Do not freeze its mean.
    bits=(np.arange(64)[:,None]>>np.arange(6))&1
    shifts=np.bitwise_xor.reduce(bits.reshape(64,2,3),axis=2)
    applied=shifts[:,0,None]^(shifts[:,1,None]*np.arange(2))
    for i in range(6):
        for j in range(6):
            pair=2*bits[:,i]+bits[:,j]
            for k in np.unique(pair):
                unit=np.bincount((shifts[:,0]+2*shifts[:,1])[pair==k],minlength=4)
                need(unit.min()==unit.max(),"two leaves still allow every assignment")
    fee=bits[:,[[0,5],[2,3]]]
    need(len(np.unique(fee.sum(axis=(1,2))))==5,"different gains on old copies")
    for x in range(2):
        bill=fee[np.arange(64)[:,None],x^applied,np.arange(2)]
        err=2*bill-fee.sum(axis=1)
        need(err[:,0]@err[:,1]==0 and np.abs(err.sum(axis=1)).sum()**2<=64**2*8,
             "one old sign per reading, changing with the current pair")
    # A measurement with the entire old name can undo the assignment.
    J,K=[-math.log1p(-z*p**e) for e in (4,6)]
    delta=(J-K)/(J+K)
    diff=1.5*(32-18)/225
    close(diff,7/75,"two independently measured velocities")
    need(.447<delta<.448 and K>0,"same positive gain at both orientations")
    print("one old reading, gains, recovered 00 defect with unrestricted access",
          len(np.unique(fee.sum(axis=(1,2)))),round(diff*delta,10),flush=True)


def serial_orientations():
    """One paid pass and its inverse at each orientation. Compare the
    coefficient of every physical billing address, before evaluating j.
    Five places implement two switches, a test and two inverse switches.
    """
    E = np.arange(16,dtype=np.int64)
    ok = np.isin(E & 3,[1,2]) & np.isin(E >> 2,[1,2])
    length = 5
    n = len(E)**length
    # A complete delayed list B is the stationary list. Only A=B can
    # enter an internal P->Q transition. For the initial P the other
    # n-1 choices at every B are counted analytically.
    names = np.arange(n,dtype=np.int64)
    head = names & 15
    mult = np.bincount(head)
    occ = 2*(n-1)*mult + (2*length-4)*mult
    def flip(i):
        return E ^ (np.isin((E>>(2*i))&3,[1,2]).astype(np.int64) * (3<<(2*i)))
    X0,X1 = flip(0),flip(1)
    turns = [(L,H,H[L]) for L in (E,X0) for H in (E,X1)]
    for x in E[ok]:
        need(sorted(int(k[x]) for _,_,k in turns)==list(E[ok]),
             "fixed word sees every orientation once")
    totals, exposed, tilted = [], [], []
    for pairs in ([], [(5,9)], [(6,10)], [(5,9),(6,10)]):
        G = E.copy()
        for x,y in pairs:
            G[x],G[y] = G[y],G[x]
        paid = np.zeros_like(E)
        clear = np.zeros_like(E)
        for L,H,K in turns:
            step = (L,H,G,H,L)
            # All stationary lists, including every wrong format.
            moved = np.zeros_like(names)
            for i,gate in enumerate(step):
                moved |= gate[(names>>(4*i))&15] << (4*((i+1)%length))
            restored = np.zeros_like(names)
            for i,gate in enumerate(step):
                restored |= gate[(moved>>(4*((i+1)%length)))&15] << (4*i)
            need(np.array_equal(restored,names), "literal inverse at all five sites")
            fixed = np.bincount(head[moved==names],minlength=16)
            need(np.array_equal(fixed,(K[G[K]]==E).astype(np.int64)),
                 "one stationary list per fixed head, both directions")
            bill = occ - (2*length-4)*fixed
            paid += bill
            clear += bill[K]
        expected = len(turns)*occ-(2*length-4)*np.where(ok,ok.sum()-2*len(pairs),len(turns))
        need(np.array_equal(paid,expected),"every stationary fee coefficient at full price")
        totals.append(paid)
        exposed.append(clear)
        # Two admissible rates of the equal-gain adversary. These
        # values depend on the first pair and optionally on the turn.
        tilted.append(int(clear[(E&3)==1].sum()))
    need(np.array_equal(totals[1],totals[2]) and
         np.array_equal(totals[0]+totals[3],2*totals[1]),
         "two scalar contributions have the identical coefficient")
    need(tilted[1]-tilted[2]==2*(2*length-4)*len(turns) and
         int(exposed[1][5]-exposed[2][5])==(2*length-4)*len(turns),
         "a fee with access to the orientation can still split an equal count")
    print("paid orientations, lists, common response, phase-aware split",
          len(turns),n,int(totals[1][5]-totals[0][5]),
          int(exposed[1][5]-exposed[2][5]),flush=True)


# Adapted from D0_research_RU §§2–6 and d0_research_checks.py, 22 Dec 2026.
# Keep the gates, the version test and the two billing cuts on the same words.
FOUR_ROUTES = ((0,1,2,3),(0,2,1,3))


def four_gate(i, word):
    left, right = word >> 2, word & 3
    valid = ((left==1)|(left==2)) & ((right==1)|(right==2))
    mask = 12*valid if i < 2 else 3*(valid & (left==2))
    return word ^ mask


def four_clock(requests, route):
    moved = np.zeros_like(requests)
    for i,j in zip(route,route[1:]+route[:1]):
        moved |= four_gate(i,(requests >> (4*i)) & 15) << (4*j)
    return moved


def holder_checks(requests, clocks):
    """Queries are fixed before the hidden assignment. Histories differ
    only in that assignment. A refusal has its own observable outcome."""
    from fractions import Fraction as Q
    from math import comb
    left,right = clocks
    different = np.flatnonzero(left!=right)
    n = len(requests)
    need(len(different)==65280 and Q(2*len(different),n*n)==Q(255,8388608)
         and Q(len(different),n)==Q(255,256),"controlled and uniform contact")
    # Fix one physical name at preparation. Both routes get that SAME name.
    valid = [sum((4*a+b)<<(4*i) for i,(a,b) in enumerate(w))
             for w in tuples(tuple(tuples((1,2),repeat=2)),repeat=4)]
    x = min(k for k in valid if left[k]!=right[k])
    reference = int(left[x])
    # The saturated threshold is a separate control; the actual input
    # to the four-place test is the identical pair (x,reference).
    need(tuple(int(2>=limit) for limit in (1,-1))==(1,1),"saturated count")
    early = ((x,reference),)*2
    late = tuple(int(m[x]==reference) for m in clocks)
    need(early[0]==early[1] and late==(1,0),"first distinction at the addressed contact")
    # Deterministic decoder iff the required answer is constant on every fibre.
    def sufficient(signals,wanted):
        return all(s!=t or a==b for s,a in zip(signals,wanted)
                   for t,b in zip(signals,wanted))
    need(not sufficient(early,late) and sufficient(tuple(zip(early,late)),late),
         "a full future profile cannot answer a local question before its contact")
    # On the two identical rows every randomized decoder has a common
    # parameter p. Its worst loss is at least (p+(1-p))/2; 1/2 attains it.
    separation = Q(abs(late[0]-late[1]),2)
    midpoint = Q(sum(late),2)
    need(max(abs(midpoint-v) for v in late)==separation==Q(1,2),
         "half the separation is attained by the same decoder on both inputs")
    for m in range(1,5):
        total = 0
        for signs in tuples((-1,1),repeat=2*m):
            gap = sum(signs[:m])-sum(signs[m:])
            total += (gap>=1)!=(gap>=-1)
        need(total==comb(2*m,m),"moving the threshold changes the problem")
    # A one-question budget distinguishes every pair by some test.
    # The three initial states still cannot be determined by any one test.
    menu = [(0,0,1),(0,1,0)]
    need(len(set(zip(*menu)))==3 and all(len(set(row))<3 for row in menu),
         "pairwise and simultaneous identification have different quantifiers")
    # Each distribution contains integer multiplicities out of two.
    # The second input chooses a later response. It may not change the first.
    def first(r,b,after,leak):
        return r^b^(after if leak else 0)
    def table(leak):
        return {(b,after):Counter((first(r,b,after,leak),r^after)
                                  for r in (0,1)) for b,after in tuples((0,1),repeat=2)}
    def prefix(law):
        return tuple(sum(m for (v,_),m in law.items() if v==out) for out in (0,1))
    good = table(False)
    need(all(prefix(row)==(1,1) for row in good.values()) and
         all((v^r^after)==b for (b,after),row in good.items() for v,r in row),
         "local mask, exact late readout")
    # A uniform hidden mask can hide a forbidden dependence in the marginal.
    need(all(prefix(row)==(1,1) for row in table(True).values()) and
         all(first(r,b,0,False)==first(r,b,1,False) and
             first(r,b,0,True)!=first(r,b,1,True) for r,b in good),
         "inspect actual predecessors as well as marginal laws")
    bad = {(b,a):Counter({(a,b):2}) for b,a in good}
    need(all(sum(r.values())==2 for r in bad.values()) and
         any(prefix(bad[b,0])!=prefix(bad[b,1]) for b in (0,1)),
         "normalization alone permits dependence on a later input")
    # Pure classical joint states on two bits have pure marginals.
    for pair in tuples((0,1),repeat=2):
        marginal = [sum(int((x,y)==pair) for y in (0,1)) for x in (0,1)]
        need(sorted(marginal)==[0,1],"classical pure joint has a pure marginal")
    print("same preparation x, reference, summary and next contact, minimax",
          x,reference,(int(x==reference),)*2,late,"1/2; different successors",len(different),flush=True)


def clock_event_tests():
    """The same four-site clock unrolled in time. On the valid subspace
    holding the format fixed, compare packet order, wire dependencies,
    and the observed end-to-end effect of ONE input toggle, with no reset.
    A direct effect is not transitively closed without testing composition.
    """
    from fractions import Fraction as Q
    for route in FOUR_ROUTES:
        for turns in (1,2,4):
            gates = route*turns
            end = len(gates)
            line = [(t,t+1) for t in range(end-2)]
            need(causal_counts(end-1,line)==(Q(1,2),Q(1,6)),"one carried packet")
            # Vertices 2*t+bit; bit 0 is the left pair, bit 1 the right.
            # Derive edges by interventions over all four valid inputs.
            names = (5,6,9,10)
            edges,direct = set(),set()
            for start in range(end):
                for bit,mask in enumerate((12,3)):
                    for x in names:
                        v,w = x,x^mask
                        for i in range(start,end):
                            v,w = four_gate(gates[i],v),four_gate(gates[i],w)
                            for other,m in enumerate((12,3)):
                                if (v^w)&m:
                                    pair = (2*start+bit,2*(i+1)+other)
                                    direct.add(pair)
                                    if i==start:
                                        edges.add(pair)
            # The endpoints (first control, last target) are omitted.
            # The two wires can interact only in the control -> target direction.
            reach,_ = causal_reach(2*(end+1),edges)
            interior = [i for i in range(1,2*end)
                        if reach[0]>>i&1 and reach[i]>>(2*end+1)&1]
            index = {v:i for i,v in enumerate(interior)}
            induced = [(index[i],index[j]) for i,j in edges if i in index and j in index]
            f = causal_counts(len(index),induced)
            need(f[0]>Q(1,20) and f[1]>Q(1,2100),"valid two-wire dependency interval")
            need(all(reach[i]>>j&1 for i,j in direct),"each influence follows a path")
            need((0,2*end+1) not in direct and reach[0]>>(2*end+1)&1,
                 "two controlled flips cancel an end-to-end effect")
            witness = next((i,j,k) for i,j in sorted(direct) for h,k in sorted(direct)
                           if h==j and (i,k) not in direct)
            # Renaming is immaterial. Splitting every wire edge can create
            # new events; restoring the original endpoints recovers the order.
            size = len(index)
            need(causal_counts(size,[(size-1-i,size-1-j) for i,j in induced])==f,
                 "invariance under relabelling")
            split = [(a,b) for k,(i,j) in enumerate(induced)
                     for a,b in ((i,size+k),(size+k,j))]
            raw = causal_counts(size+len(induced),split)
            projected = [row & ((1<<size)-1)
                         for row in causal_reach(size+len(induced),split)[0][:size]]
            need(projected==causal_reach(size,induced)[0],"restriction after splitting")
            need(raw!=f,"a gate count is not a calibrated volume")
            print("wire order, route, turns, interior, f2,f3, after split, cancelled",
                  route,turns,size,tuple(map(str,f)),tuple(map(str,raw)),witness,flush=True)


def causal_reach(n, edges):
    """Strict past and future bit sets on a finite DAG. Only interior events.
    Input edges can be covers or full strict order. No automatic decision
    about whether those edges describe physically executable influences.
    Cost of bit set closure can be quadratic in n; intended for small audits.
    """
    from collections import deque
    if n < 3:
        raise ValueError("use at least three interior events")
    adj = [set() for _ in range(n)]
    indeg = [0]*n
    for edge in edges:
        if not isinstance(edge,(list,tuple)) or len(edge)!=2:
            raise ValueError("an edge has two event indices")
        i,j = edge
        if not (type(i) is int and type(j) is int and 0 <= i < n and 0 <= j < n and i != j):
            raise ValueError("invalid edge")
        if j not in adj[i]:
            adj[i].add(j)
            indeg[j] += 1
    queue = deque(i for i, d in enumerate(indeg) if not d)
    topo = []
    while queue:
        i = queue.popleft()
        topo.append(i)
        for j in adj[i]:
            indeg[j] -= 1
            if indeg[j] == 0:
                queue.append(j)
    if len(topo) != n:
        raise ValueError("cyclic order: unroll the clock first")
    up = [0]*n
    down = [0]*n
    for i in reversed(topo):
        for j in adj[i]:
            up[i] |= (1 << j) | up[j]
    for i in topo:
        for j in adj[i]:
            down[j] |= (1 << i) | down[i]
    return up,down


def causal_counts(n,edges):
    from fractions import Fraction as Q
    up,down = causal_reach(n,edges)
    count = getattr(int,"bit_count",lambda x:bin(x).count("1"))
    pairs = sum(map(count,up))
    triples = sum(count(a)*count(b) for a,b in zip(up,down))
    return Q(pairs,n*(n-1)), Q(triples,n*(n-1)*(n-2))


def interval_reading(sample):
    """Interior events in one calibrated diamond, two scalar readings each."""
    from fractions import Fraction as Q
    if not isinstance(sample,dict) or not all(k in sample for k in ("duration","centre","events","edges")):
        raise ValueError("each interval needs duration, centre, events and edges")
    tau = Q(str(sample["duration"]))
    if tau<=0:
        raise ValueError("positive proper duration required")
    rows = sample["events"]
    if not isinstance(rows,list) or not isinstance(sample["edges"],list):
        raise ValueError("events and edges must be lists")
    def fields(x):
        if not isinstance(x,(list,tuple)) or len(x)!=2:
            raise ValueError("two field values required")
        return tuple(Q(str(v)) for v in x)
    centre = fields(sample["centre"])
    n = len(rows)
    f2,f3 = causal_counts(n,sample["edges"])
    diff = [tuple(x-y for x,y in zip(fields(row),centre)) for row in rows]
    # Preserve both matter contributions until after the price check.
    d0,d15 = [sum(x[i]**2 for x in diff)/(n*tau**2) for i in (0,1)]
    a0,a15 = [sum(x[i] for x in diff)/(n*tau**2) for i in (0,1)]
    return (f2,f3,Q(315,2)*(1-20*f2)/tau**2,d0+d15,a0,a15,d0,d15)


def trace7(q):
    from fractions import Fraction as Q
    return Q(28,3)*q[0] - Q(8,9)*sum(q[1:7])


def balance(pairs,squared):
    trace = trace7(squared)
    return [v-180*w+108*trace for v,w in zip(pairs,squared)]


def compare_intervals(samples, directions=False):
    """Exact geometry and field reconstruction. Local symbols here keep
    the signature and the integration variable z separate from the D0 clock."""
    import sympy as sp
    from itertools import combinations
    from math import factorial as fact
    check = need
    Q, M = sp.Rational, sp.Matrix
    I = sp.eye(4)
    g = sp.diag(1, -1, -1, -1)
    O = sp.zeros(4)
    t, x, y, z = sp.symbols("t x y z", real=True)
    X = M([t, x, y, z])
    e0 = I[:, 0]
    indices = list(combinations(range(4), 2)) + [(i, i) for i in range(4)]


    def B(h):
        """Rotation-free boost. h is the unit direction times tanh(rapidity/2)."""
        h = M(h)
        a = h.dot(h)
        u = (1+a)/(1-a)
        v = 2*h/(1-a)
        L = M([[u, *v]]).col_join(v.row_join(sp.eye(3) + v*v.T/(1+u)))
        check(L.T*g*L == g, "boost")
        return L


    def boosts():
        b = [sp.eye(4)]
        for i in range(3):
            for s in (1, -1):
                b.append(B(sp.eye(3)[:, i]*Q(s, 3)))
        for i, j in combinations(range(3), 2):
            b.append(B((sp.eye(3)[:, i]+sp.eye(3)[:, j])/4))
        return b


    LSET = boosts()
    HOLD = [B(v) for v in [(Q(1, 5), Q(-1, 5), Q(1, 5)),
                             (Q(-1, 6), Q(2, 6), Q(1, 6)),
                             (Q(2, 7), 0, Q(-1, 7))]]


    def contracted(A, u):
        return u.dot(A*u)


    def frame(bs):
        return M([[(1 if i == j else 2)*L[i, 0]*L[j, 0] for i, j in indices] for L in bs])


    T = frame(LSET)
    invT = T.inv()


    def reconstruct(vals):
        a = invT*M(vals)
        P = sp.zeros(4)
        for k, (i, j) in enumerate(indices):
            P[i, j] = P[j, i] = a[k]
        return P


    def einstein(P):
        return P/3 - Q(5, 42)*(g*P).trace()*g


    def probe_tensors():
        print("10 directions, rank:", T.rank(), "det:", T.det(),
              "||T^-1||_inf:", max(sum(abs(v) for v in row) for row in invT.tolist()))
        check(T.rank()==10 and T.det()==Q(2460375,941192)
              and max(sum(abs(v) for v in row) for row in invT.tolist())==Q(41,9),
              "rank and exact inverse norm")
        for i, j in indices:
            R = sp.zeros(4)
            R[i, j] = R[j, i] = 1
            P = 3*R + (g*R).trace()*g
            recovered = reconstruct([contracted(P, L[:, 0]) for L in LSET])
            check(recovered == P and einstein(recovered) == R-(g*R).trace()*g/2, "basis tensor")
        print("all ten symmetric basis tensors: OK")
        # Spatial lapse at the origin N=1+H_ij*x^i*x^j/2.
        for i, j in [(i, j) for i, j in indices if min(i, j) > 0]:
            A = sp.zeros(3)
            A[i-1, j-1] = A[j-1, i-1] = Q(1, 8)
            H = A - sp.eye(3)*A.trace()/2
            R = sp.diag(H.trace(), -H)
            G = R-(g*R).trace()*g/2
            check(G == sp.diag(0, -A), "lapse")
            vals = [3*contracted(R, L[:, 0]) + (g*R).trace() for L in LSET]
            check(einstein(reconstruct(vals)) == G, "spatial reconstruction")
        check(avg(future*past)==Q(1,2100), "flat ordered triple moment")
        print("six spatial lapse basis defects invisible to G00: recovered from synthetic tensor inputs")


    @lru_cache(None)
    def moment(a, b, c, d):
        """E[t^a x^b y^c z^d], uniform flat diamond |t|+r<1/2 in 1+3."""
        if any(n % 2 for n in (a, b, c, d)):
            return sp.S.Zero
        m = b+c+d
        sphere = sp.prod(sp.factorial2(n-1) for n in (b, c, d))/sp.factorial2(m+1)
        # integrals over time ±, solid angle, r^(m+2)dr. Volume pi/24.
        return (Q(192, m+3)*sphere*Q(1, 2)**(a+m+4)
                *Q(fact(a)*fact(m+3), fact(a+m+4)))


    def avg(poly):
        return sum(c*moment(*abc) for abc, c in sp.Poly(poly, t, x, y, z).terms())


    CT, CS = moment(2, 0, 0, 0), moment(0, 2, 0, 0)
    q = e0/2
    mid = (q+X)/2
    v = q-X
    d2 = contracted(g, v)
    future = d2**2    # volume fraction of I(X,q)
    past = contracted(g, q+X)**2
    # Conditional second moment of Y uniform in I(X,q), by a boost.
    YY = mid*mid.T + (CT+CS)*v*v.T - CS*d2*g


    @lru_cache(None)
    def integrate(d_tuple, h_tuple):
        """Exact flat and ordered moments for w(T X)=1+T*d.X+T^2 X^t H X.
        Integrate over pairs X prec Y in the flat unit diamond. The inner
        interval I(X,q) handles the inequality exactly, no curvature input.
        """
        d = M(d_tuple)
        H = M(4, 4, h_tuple)
        a, b = d.dot(X), contracted(H, X)
        c, e = d.dot(mid), (H*YY).trace()
        # Coefficients odd in T vanish after (X,Y)->(-Y,-X).
        return avg(b), avg(future*(b+e+a*c)), avg(future*b*e)


    def coefficients(L, d, H):
        return integrate(tuple(L.T*d), tuple(L.T*H*L))


    def P_from_pair(coef, size):
        b, k2, k4 = coef
        # Compute P=T^(-2)*(315/2)*(1-20*f) with cancellation removed.
        return Q(315, 2)*(2*b-20*k2+size**2*(b*b-20*k4))/(1+size**2*b)**2


    def geometry(d, H):
        # g_phys = exp(2s)*g, s = log(w)/4. At 0, w=1.
        ds = d/4
        dd = (2*H-d*d.T)/4
        R = -2*dd - (g*dd).trace()*g + 2*(ds*ds.T - contracted(g, ds)*g)
        return R, R - (g*R).trace()*g/2


    def test_metric(name, d, H):
        R, G = geometry(d, H)
        P = 3*R + (g*R).trace()*g
        all_bs = LSET + HOLD
        coeffs = [coefficients(L, d, H) for L in all_bs]
        values0 = [P_from_pair(v, 0) for v in coeffs]
        check(values0 == [contracted(P, L[:, 0]) for L in all_bs], ("analytic limit", name))
        check(einstein(reconstruct(values0[:10])) == G, ("tensor limit", name))
        print(name, "G at centre:", G.tolist())
        print("coordinate duration, max |G_est-G|, max independent direction error")
        for a in (4, 8, 16, 32, 64):
            size = Q(1, a)
            vals = [P_from_pair(v, size) for v in coeffs]
            Pe = reconstruct(vals[:10])
            err = max(abs(v) for v in (einstein(Pe)-G))
            hold = max(abs(contracted(Pe, L[:, 0])-v) for L, v in zip(HOLD, vals[10:]))
            check((err == hold == 0) if name=="flat" else
                  (err < size**2 and hold < size**2), ("finite duration control",name,a))
            print("1/%d %.9g %.9g" % (a, float(err), float(hold)))
        return G


    def flat_variance():
        check(moment(0, 0, 0, 0) == 1 and avg(future) == Q(1, 20), "flat normalization")
        z1 = avg(((future+past)/2)**2)-Q(1, 400)
        z2 = Q(1, 40)-Q(1, 400)
        print("flat time/spatial moments:", CT, CS, "chi2 =", avg(future))
        check(z1==Q(1,400) and z2==Q(9,400), "overlapping pairs are correlated")
        print("iid flat projections zeta1,zeta2:", z1, z2)
        print("lim N*Var(f) =", 4*z1)
        for n in (10**4, 10**6, 10**8):
            var = (4*(n-2)*z1+2*z2)/(n*(n-1))
            print("N =", n, "SD[direction estimate], T=1/4: %.6f" % float(3150*sp.sqrt(var)*16))


    def central_rows(G, seconds, means, values):
        """Only on the homogeneous histories at the identity coframe.
        Use the pair and field moments before reading the integer ledger.
        Each sector carries half the metric part of the central action.
        """
        result = {j:[] for j in (*range(16),64,65)}
        for a,(square,mean,phi) in enumerate(zip(seconds,means,values)):
            D = reconstruct(square[:10])
            A = reconstruct(mean[:10])
            for L,v,w in zip(HOLD,square[10:],mean[10:]):
                check(contracted(D,L[:,0])==v and contracted(A,L[:,0])==w,
                      "held-out scalar data before projecting")
            stress = 60*D-6*(g*D).trace()*g
            block = G/2-stress
            check(block==block[0,0]*I,"isotropic central comparison only")
            for j,entry in enumerate(block*g):
                result[j].append(entry)
            box = -24*trace7(mean)
            for k in range(2):
                result[64+k].append(sp.simplify(-3*box*sp.exp(-phi)) if k==a else sp.S.Zero)
        return result

    def scalar_checks(G):
        """Second-order flat-diamond moment integration with the physical midpoint.
        Result checked against the covariant wave operator, including mixed terms.
        """
        def estimate(d, gradient, ordinary_hess, L):
            # w=1+d.x+... is volume density. grad log(Omega)=d/4.
            u = L[:, 0]
            C = L*sp.diag(CT, CS, CS, CS)*L.T
            w = d/4
            raw = (C*ordinary_hess).trace()/2 + gradient.dot(C*d)
            # Coordinate-symmetric endpoints ±Tu/2 have geodesic midpoint
            # X_mid=T^2 Gamma(u,u)/8 + o(T^2), not generally zero.
            correction = gradient.dot(2*u*w.dot(u)-g*w)/8
            return raw-correction, raw, contracted(C, gradient)

        def wave(d, gr, hess):
            sample = [estimate(d, gr, hess, L) for L in LSET]
            out = [-24*(g*reconstruct(col)).trace() for col in list(zip(*sample))[:2]]
            expected = (g*hess).trace()+gr.dot(g*d)/2
            check(sp.simplify(out[0]-expected) == 0, "box identity")
            return out

        # Mixed linear and quadratic data. Test every independent derivative.
        for i, j in indices:
            hess = sp.zeros(4)
            hess[i, j] = hess[j, i] = 1
            for a,b in tuples(range(4), repeat=2):
                wave(I[:, a], I[:, b], hess)
        print("160 mixed gradient/Hessian tests: OK")
        d = Q(4,3)*e0
        c = sp.sqrt(2)/3
        Z = sp.zeros(4, 1)
        # At t=1 in FLRW, conformal coordinate s: log t=(3/2)log(1+2s/3).
        targets = {}
        grad = [Z, c*e0]
        b2, raw2 = wave(d, grad[1], -Q(2,3)*c*e0*e0.T)
        for label, hess0, expected in (("line", O, 0), ("circle", -c*e0*e0.T, -Q(2,9))):
            b1, _ = wave(d, grad[0], hess0)
            radial = sp.simplify(c*b1)
            check(radial == expected and b2 == 0, "scalar branches")
            measurements = [sum(estimate(d, gr, O, L)[2] for gr in grad) for L in LSET]
            data = [[estimate(d,gr,H,L) for L in LSET+HOLD]
                    for gr,H in zip(grad,(hess0,-Q(2,3)*c*e0*e0.T))]
            targets[label] = central_rows(G,[[v[2] for v in row] for row in data],
                                          [[v[0] for v in row] for row in data],(c,0))
            D = reconstruct(measurements)
            J = 20*D - 8*(g*D).trace()*g
            check(J == Q(2,9)*e0*e0.T, "gradient estimate")
            rhs = 60*D-6*(g*D).trace()*g
            check(rhs == I/3, "Einstein source")
            print(label, "metric source = I/3, radial =", radial, "uncentred Box2 =", raw2)
        check(sp.simplify(raw2-2*c) == 0, "midpoint negative control")
        return targets


    def direct_tests():
        base = LSET + HOLD
        def eval13(A):
            return [contracted(A,L[:,0]) for L in base]
        J = M([[2,1,-1,0],[1,1,0,0],[-1,0,1,0],[0,0,0,0]])
        D = J/20-(g*J).trace()*g/30
        for i, j in indices:
            residual = sp.zeros(4)
            residual[i, j] = residual[j, i] = 1
            check(trace7(eval13(residual)) == (g*residual).trace(), "trace7")
            for scale in [0, Q(1,64), 1]:
                R = 3*J + scale*residual
                P = 3*R + (g*R).trace()*g
                b = balance(eval13(P),eval13(D))
                check(any(b[:10]) == bool(scale), "vanishing balance test")
                check(b == eval13(scale*(3*residual+(g*residual).trace()*g)), "balance values")
                check(einstein(reconstruct(b[:10])) == scale*(residual-(g*residual).trace()*g/2),
                      "balance inversion")
        print("trace on 7 directions and direct balance on 10 tensor defects x 3 scales: OK")


    def dag_tests():
        from math import comb
        for n in (3, 10, 50):
            line = [(i, i+1) for i in range(n-1)]
            check(causal_counts(n, line+line[:1]) == (Q(1,2), Q(1,6)), "path")
            check(causal_counts(n, []) == (0, 0), "antichain")
        try:
            causal_counts(3, [(0,1),(1,2),(2,0)])
        except ValueError:
            pass
        else:
            raise ArithmeticError("cycle not rejected")
        n = 100
        edges = [(i, i+1) for i in range(10*n) if i % n != n-1]
        f2, f3 = causal_counts(10*n, edges)
        for k,f in [(2,f2),(3,f3)]:
            check(f == Q(10*comb(n,k), fact(k)*comb(10*n,k)), "ten chains")
        check(abs(f2-Q(1,20))<Q(1,2000) and f3>3*Q(1,2100),
              "ten chains imitate the pair statistic but fail triples")
        # count all triples independently on a small nontrivial partial order
        links = [(0,1),(0,2),(1,3),(2,3),(3,4)]
        check(causal_counts(5,links) == (Q(9,20),Q(7,60)), "fork and merge")
        trial = dict(duration="1/2", centre=[0,0], events=[[0,1]]*5, edges=links)
        check(interval_reading(trial)[3:6] == (4,0,4), "field inputs")
        print("DAG tests including fork/merge and cycle rejection: OK")
        print("10 disjoint chains of length 100, f2,f3 =", float(f2),float(f3))


    def reconstruct_samples(rows):
        if not isinstance(rows,list) or len(rows) not in (10,13):
            raise ValueError("supply the ten basis samples followed by zero or three controls")
        stats = [interval_reading(row) for row in rows]
        centre = [Q(str(x)) for x in rows[0]["centre"]]
        for row,L in zip(rows,LSET+HOLD):
            if [Q(str(x)) for x in row["centre"]]!=centre:
                raise ValueError("all intervals must have the same central field readings")
            if "direction" in row and [Q(str(x)) for x in row["direction"]]!=list(L[:,0]):
                raise ValueError("the sample direction disagrees with the calibration order")
        # No information from rows 10..12 is used in fitting any tensor.
        mats = [reconstruct([s[i] for s in stats[:10]]) for i in range(2,8)]
        P,D,A0,A15,D0,D15 = mats
        check(D0+D15==D,"do not discard the individual scalar channels")
        direct = balance([s[2] for s in stats],[s[3] for s in stats])
        G = einstein(P)
        source = 60*D-6*(g*D).trace()*g
        check(einstein(reconstruct(direct[:10]))==G-source,"direct balance")
        waves = [-24*(g*A).trace() for A in (A0,A15)]
        check(waves==[-24*trace7([s[i] for s in stats]) for i in (4,5)],"trace7")
        control = [max(abs(contracted(A,L[:,0])-row[k+2])
                       for L,row in zip(HOLD,stats[10:])) for k,A in enumerate(mats)
                   if len(rows)==13]
        return stats,direct,G,source,waves,control

    def display_intervals(rows):
        values,direct,G,source,waves,control = reconstruct_samples(rows)
        print("DIAGNOSTIC ONLY. Check causal order, density, midpoint and duration independently.")
        print("direction, N, f2, f3, B/tau^2, reference flat iid sd(P)")
        for i,(r,s,b) in enumerate(zip(rows,values,direct)):
            n,tau = len(r["events"]),Q(str(r["duration"]))
            variance = Q(4*(n-2)+18,400*n*(n-1))
            print(i,n,str(s[0]),str(s[1]),float(b),float(3150*sp.sqrt(variance)/tau**2))
        print("max |B/tau^2| (fit)",float(max(map(abs,direct[:10]))))
        print("G",G.evalf(9).tolist())
        print("matter",source.evalf(9).tolist())
        print("E",(G-source).evalf(9).tolist())
        print("wave residuals",list(map(float,waves)))
        if control:
            print("max |B/tau^2| (controls)",float(max(map(abs,direct[10:]))))
            print("max held-out discrepancies P,D,A0,A15,D0,D15",list(map(float,control)))
        else:
            print("No held-out directions supplied.")

    def joint_moments():
        # Same central metric, scalar functions and two tariffs as the
        # signed comparison. Curvature comes from the integral over PAIRS.
        basis = LSET+HOLD
        ee = e0*e0.T
        d,H = Q(4,3)*e0,Q(4,9)*ee
        pairs = [P_from_pair(coefficients(L,d,H),0) for L in basis]
        def evaluate(A):
            return [contracted(A,L[:,0]) for L in basis]
        P = reconstruct(pairs[:10])
        check(pairs==evaluate(P) and einstein(P)==I/3,"independent geometry")
        targets = {}
        for motion in (0,1):
            parts,averages = [],[]
            for speed in (-4,3):
                c = motion*speed*sp.sqrt(2)/15
                gr,hess = c*e0,-Q(2,3)*c*ee
                sq,mean = [],[]
                for L in basis:
                    C = L*sp.diag(CT,CS,CS,CS)*L.T
                    u,w = L[:,0],d/4
                    shift = (2*u*w.dot(u)-g*w)/8
                    sq.append(contracted(C,gr))
                    mean.append((C*hess).trace()/2+gr.dot(C*d)-gr.dot(shift))
                check(evaluate(reconstruct(sq[:10]))==sq and
                      evaluate(reconstruct(mean[:10]))==mean,"field controls")
                parts.append(sq)
                averages.append(mean)
            check(all(-24*trace7(v)==0 for v in averages),"independent wave equations")
            label = "two_waves" if motion else "no_gradients"
            targets[label] = central_rows(einstein(P),parts,averages,
                                          [motion*j*sp.sqrt(2)/15 for j in (3,4)])
            delta = sp.Symbol("delta",real=True)
            for sig in (-1,0,1):
                D = [(1+sig*delta)*a+(1-sig*delta)*b for a,b in zip(*parts)]
                residual = [sp.expand(v) for v in balance(pairs,D)]
                E = einstein(reconstruct(residual[:10])).applyfunc(sp.simplify)
                expected = (1-motion)*Q(1,3)-motion*sig*delta*Q(7,75)
                check(E==expected*I and all(sp.simplify(a-b)==0 for a,b in
                      zip(residual,evaluate(reconstruct(residual[:10])))),
                      "charged source and independent three-direction test")
                print("analytic gradients, tilt, E00, waves",motion,sig,E[0,0],0,0)
        # Densities of a conformal volume and inhomogeneous flat counting
        # coincide in the same coordinates. The flat metric has G=0.
        check(geometry(sp.zeros(4,1),O)[1]==O and einstein(P)!=O,
              "inhomogeneous sampling would fake nonzero curvature")
        # Fixed-volume ball check is conditional on independently measured area.
        area = [-4*sp.pi*value/15 for value in evaluate(I/3)]
        check(reconstruct([-15*v/(4*sp.pi) for v in area[:10]])==I/3,"area normalization")

        return targets

    def stability_checks():
        # Error per directional reading, after dividing by its own duration.
        I10 = sp.eye(10)
        def absolute(row):
            return sum(abs(v) for v in row)
        trace = [Q(28,3)]+[Q(-8,9)]*6+[0]*3
        induced = [sum(g[i,i]*reconstruct(I10[:,j])[i,i] for i in range(4))
                   for j in range(10)]
        check(induced==trace and absolute(trace)==Q(44,3),"trace amplification")
        check(24*absolute(trace)==352 and 180+108*absolute(trace)==1764,
              "wave and balance error amplification")
        matrices = [reconstruct(I10[:,k]) for k in range(10)]
        for i,j in indices:
            op_g = [einstein(A)[i,j] for A in matrices]
            op_m = [(60*A-6*(g*A).trace()*g)[i,j] for A in matrices]
            check(absolute(op_g)<=Q(617,189) and absolute(op_m)<=Q(1084,3),
                  "entrywise Einstein and matter error bounds")
        # Each outcome has the same normalized probability at every s.
        # The unnormalized total still has a nonzero logarithmic derivative.
        s = sp.Symbol("s", real=True)
        weights = [sp.exp(-s),2*sp.exp(-s)]
        total = sum(weights)
        probs = [w/total for w in weights]
        check(sum(p*sp.diff(sp.log(p),s) for p in probs)==0 and
              sp.diff(sp.log(total),s)==-1,"score cannot force stationarity")
        print("directional error bounds G, matter, wave, balance",Q(617,189),Q(1084,3),352,1764)

    def file_controls():
        row = dict(duration="1/2",centre=[0,0],events=[[0,1]]*3,edges=[[0,1],[1,2]])
        no_fit = [row]*10
        sample = no_fit+[dict(row,duration="1/4")]*3
        a,b = reconstruct_samples(no_fit),reconstruct_samples(sample)
        check(a[2:5]==b[2:5] and not a[5] and any(b[5]),"control data excluded from fit")
        check(a[0][0][0:2]==(Q(1,2),Q(1,6)) and b[0][10][3]==4*a[0][0][3],
              "normalize by each proper duration before taking traces")
        for case in (no_fit[:-1],no_fit+[row],no_fit[:-1]+[dict(row,centre=[1,0])],
                     no_fit[:-1]+[dict(row,direction=[1,0,0,0])],
                     no_fit[:-1]+[dict(row,duration=0)],no_fit[:-1]+[dict(row,edges=[[0,3]])]):
            try:
                reconstruct_samples(case)
            except ValueError:
                continue
            raise ArithmeticError("malformed interval accepted")

    if directions:
        for i,L in enumerate(LSET+HOLD):
            print(i,"fit" if i<10 else "test",[str(x) for x in L[:,0]])
        return
    if samples is not None:
        display_intervals(samples)
        return
    probe_tensors()
    flat_variance()
    test_metric("flat",sp.zeros(4,1),O)
    G1 = test_metric("FLRW or inhomogeneous sampling",Q(4,3)*e0,Q(4,9)*e0*e0.T)
    check(G1==I/3,"FLRW")
    test_metric("quadratic off-diagonal",sp.zeros(4,1),
                M([[2,1,-1,2],[1,1,1,0],[-1,1,0,-1],[2,0,-1,-1]])/8)
    targets = scalar_checks(G1)
    direct_tests()
    dag_tests()
    targets.update(joint_moments())
    stability_checks()
    file_controls()
    return targets


def ranked_payment(markers, ledger=None):
    """Compare actual fixed sets on the billing cut. No normalization
    by successful histories and no assumption of equal prices there."""
    from fractions import Fraction as Q
    # Two four-place clocks from the D0 study, with all initial words.
    # Use their equality verdict as the test bit, not as the field itself.
    requests = np.arange(16**4, dtype=np.int64)
    clocks = [four_clock(requests,route) for route in FOUR_ROUTES]
    holder_checks(requests,clocks)
    verdict = []
    for moved in clocks:
        need(np.array_equal(np.sort(moved),requests),"four-place clock")
        verdict.append(moved==requests)
    need([int(s.sum()) for s in verdict]==[16,12],"original retention counts")
    # Two more declared signatures give a hostile equal-count pair.
    S = np.array(verdict + [v[requests ^ 1] for v in verdict])
    order = np.argsort(~S,axis=1,kind="stable")
    rank = np.argsort(order,axis=1)
    need(not (S[0] & S[2]).any(), "equal size and no common successful address")
    # Bit fields, from low to high: request, polarity, z, submitted version.
    # Four possible settings, all old z, both polarities and all mistakes.
    size = 1 << 21
    heads = np.arange(size,dtype=np.int64)
    y, b = heads & 65535, (heads >> 16) & 1
    u, m = (heads >> 17) & 3, heads >> 19
    def pack(v,zz,bb,x):
        return (v << 19) | (zz << 17) | (bb << 16) | x

    fixed, plain = [], []
    for tau in range(4):
        # One complete circuit based at the original physical inlet.
        mu = m ^ tau
        placed = rank[m,y]
        unplaced = order[mu ^ tau,placed]
        out = pack(mu ^ tau,u ^ mu,b ^ ~S[m,unplaced],unplaced)
        need(np.array_equal(out,pack(m,u ^ m ^ tau,b ^ ~S[m,y],y)),
             "every named request, including errors, comes back with the old answer")
        plain.append(heads[out==heads])
        # Start at the billing slot instead. Count the whole alphabet here.
        lam = m ^ tau
        x = order[lam,y]
        tour = pack(lam ^ tau,u ^ m,b ^ ~S[lam,x],rank[lam,x])
        need(np.array_equal(tour[tour],heads), "inverse tour, every billing input")
        fixed.append(heads[tour==heads])
        need(np.array_equal(fixed[-1],heads[(m==0)&(y<int(S[tau].sum()))]),
             "fixed iff discrepancy zero and rank below the true count")
        need(all(((m ^ tau) ^ other != m).all() for other in range(4) if other!=tau),
             "different physical settings are detected by the old request")
    def gain_loss(x,v):
        return len(np.setdiff1d(v,x)),len(np.setdiff1d(x,v))
    need(gain_loss(plain[0],plain[1])==(96,128)
         and gain_loss(fixed[0],fixed[1])==(0,32)
         and gain_loss(fixed[0],fixed[2])==(0,0),"gained and lost billing labels")
    # Exhaust both sides and every pair of settings. Checking the
    # coefficient of every changed label proves the bound for all fees.
    for f,g in tuples(fixed,repeat=2):
        plus,minus = gain_loss(f,g)
        need(plus+minus==abs(len(g)-len(f)), "no opposite changes under one tariff")
    # Phase and address dependent prices, including a hostile rate at
    # the raw inlet. Counts are exact before evaluating the logarithms.
    for stage in range(6):
        def charge(ids):
            return np.bincount((ids*11 + stage + (ids >> 17))%3,minlength=3)
        for f,g in tuples(fixed,repeat=2):
            delta = charge(g)-charge(f)
            need(int(abs(delta).sum())==abs(len(g)-len(f)),"phase-wise complete bill")
    need(len(plain[0])==len(plain[2]) and not np.intersect1d(plain[0],plain[2]).size,
         "the old slot reopens the equal-count split")
    print("ranked payment, valid words per setting, old and new gains/losses, equal count",
          size,gain_loss(plain[0],plain[1]),gain_loss(fixed[0],fixed[1]),
          gain_loss(fixed[0],fixed[2]),flush=True)

    # The two oppositely signed field contributions have to be combined
    # BEFORE evaluating the fee. Use the physical 74 rows, not continuum
    # derivatives. j(p^6) <= mean price <= j(p^2), 1 <= ratio < 7.
    n = 4096
    M,T = n**6,math.isqrt(n**25)
    floor = -math.log1p(-z*p**6)
    ceiling = -math.log1p(-z*p**2)
    need(0 < floor < ceiling < 7*floor,"uniform conditioning")
    from decimal import Decimal as D, localcontext
    with localcontext() as dc:
        dc.prec = 96
        @lru_cache(None)
        def record(point):
            t = 1+D(point[0])/(2*n)
            scalefactor,w = t**(D(1)/3),D(2).sqrt()/15
            result = [0]*74
            result[0] = 1
            result[5] = result[10] = result[15] = scalefactor
            for field,(r,v) in enumerate(((3,-4),(4,3))):
                result[64+field] = (w*(r+v*t.ln())).exp()
                result[66+4*field] = 4*v*w/t
                for i in (1,2,3):
                    result[15+24*field+7*i] = scalefactor*(D(1)/3+v*w)/(n*t)
            return tuple(round(M*x) for x in result)
        rows = issued_differences(n,record,markers,widths=(M,T),separate=True)
    need(len(rows)==74 and all(len(row)==2 for row in rows), "all signed rows")
    scale = Q(n**8,32*(2*T)**4)
    bound = Q(9,8*math.isqrt(n))
    # Error from the fee is enclosed for ANY rank table. The complete heat
    # and old terms are bounded separately in the argument, not measured here.
    current = [scale*abs(int(u)+int(v)) for row in rows for u,v in row]
    need(7*max(current)<bound,"a sorted charge cannot split the two waves")
    for delta in (Q(447,1000),Q(448,1000)):
        for sign in (1,-1):
            misses = [i for i,row in enumerate(rows) for u,v in row if
                      scale*abs(int(u)+int(v)+sign*delta*(int(u)-int(v)))>bound]
            need(misses==[0,0,5,5,10,10,15,15],"access to the unranked field label")
    # Freeze the geometry and erase both gradients. Same signed
    # readouts now reject the geometry, including the 00 equation.
    with localcontext() as dc:
        dc.prec = 96
        @lru_cache(None)
        def empty(point):
            t = 1+D(point[0])/(2*n)
            a = t**(D(1)/3)
            v = [0]*74
            v[0] = v[64] = v[65] = 1
            v[5] = v[10] = v[15] = a
            for j in (0,1):
                for i in range(1,4):
                    v[15+24*j+7*i] = a/(3*n*t)
            return tuple(round(M*x) for x in v)
        data = issued_differences(n,empty,markers,widths=(M,T),separate=True)
    with localcontext() as dc:
        dc.prec = 96
        waves = frame_trial(markers,n,record,rows,"two_waves")
        no_gradients = frame_trial(markers,n,empty,data,"no_gradients")
    if ledger is not None:
        keep_signed_rows(ledger,"two_waves",n,rows,waves)
        keep_signed_rows(ledger,"no_gradients",n,data,no_gradients)
    missing = [[-side*scale*(int(u)+int(v)) for side,(u,v) in zip((-1,1),line)]
               for line in data]
    need(len(missing)==74 and all(len(row)==2 for row in missing) and
         all(abs(t-Q(1,3)) < Q(1,n*n) for t in missing[0]) and
         [i for i,row in enumerate(missing) for t in row if abs(t)>bound] ==
         [0,0,5,5,10,10,15,15],"same metric without the two physical fields")
    print("no scalar gradients, both 00 signs",*[float(t) for t in missing[0]],flush=True)

    def affine(point):
        data = [0]*74
        for i in (0,5,10,15,64,65):
            data[i] = M
        data[64] += point[0]*n**5//8
        return tuple(data)
    wrong = issued_differences(n,affine,markers,widths=(M,T))
    need(all(scale*abs(int(x))==Q(3,16)>bound for x in wrong[66]),
         "the same lower rate preserves an off-shell error on both sides")
    print("ranked current, n, signs, upper bound, threshold, wrong row 66",
          n,len(current),float(7*max(current)),float(bound),"3/16",flush=True)


def previous_letter(clock,path,past):
    """Append the switches to the actual returned word, before g.
    Resolve the previous delayed rows with the real g, R and P. Here
    the eight fresh letters represent h0, h1, z, a choice and c.
    """
    import scipy.sparse as sp
    g,R,P=(clock[key] for key in ("g","R","P"))
    dims=[len(np.unique(row))-1 for row in path[:past]]
    before=1+np.flatnonzero(np.diff(dims))[-1]
    old=dims[-1]
    width=(g.shape[0]-1)//old
    need((old,width)==(256,256),"one previous and one fresh issue")
    waiting=path[before].min()+2+2*np.arange(old//2)
    need(np.all(P.diagonal()[waiting]==0),"previous last birth, B output")
    held=(R@g).tocsr()[waiting,1:]
    seq=np.arange(width)
    law=p**(8+np.array([bin(i).count('1') for i in seq]))
    terminal=np.arange(old*width)
    source=terminal//width
    latest=source&1
    amplitude=np.sqrt(law[terminal%width])
    opp=np.where(np.arange(old)&1,p,p*p)
    prior=np.where(np.arange(old)&1,p,-p*math.sqrt(p))
    # Same two old input columns as on the first release. Include the
    # first actual g left inside S. Read the signal before the last R.
    S=clock["S"]
    raw=np.r_[a,p,S.data,g.data]
    paid=np.prod(raw[path],axis=0)
    kg=np.r_[a,p*np.repeat(np.sqrt(law),width)*amplitude]
    before_g=np.empty_like(paid)
    before_g[path[-2]-clock["S"].shape[1]]=np.prod(raw[path[:-1]],axis=0)
    close(g@before_g,paid,"last handover before passive completion")
    close(paid,kg,"complete signed transfer on both releases")
    # A letter probe at the last holder uses the original address
    # on the occupied wire. No other wire reaches this contact.
    def switch(v,m,inside):
        mark=((v>>(6-2*m))&3)==2
        armed=inside & good & (start==1) & mark
        differ=((v^(v>>8))&1)!=0
        return v ^ ((armed & differ)*257)
    start=(terminal>>2)&3
    good=np.logical_and.reduce([np.isin((terminal>>k)&3,[1,2]) for k in (2,4,6)])
    choice=(terminal>>1)&1
    rows=np.arange(old)
    losses=[]
    for m in (0,1):
        for inside,incorrect,claim in ((True,False,1),(False,True,1),
                                       (True,True,1),(True,True,0)):
            mid=switch(terminal,m,inside)
            # The actual order belongs to the holder *after* the first
            # switch. Address 11 took the other order on this issue.
            changed=(mid//width==11)
            turned=start ^ (3*(good & (changed!=claim)))
            b=m^(choice*incorrect)
            record=mid ^ ((good & (turned==1))*(3 << (4+2*b)))
            out=switch(record,m,inside)
            need(np.array_equal(np.sort(out),terminal),"all occupied words, no reset")
            need(np.array_equal(out[out],terminal),"the second pass restores all cells even after a wrong answer")
            moved=((out>>8)&1)!=latest
            need(np.all(moved==(good & inside & (start==1) & (changed==claim) &
                              (b!=m) & ((terminal&1)!=latest))),"both controls on z")
            need(np.array_equal(out//512,terminal//512),"older prefixes fixed")
            need(np.array_equal(((out>>8)^out)&1,(latest^terminal)&1),
                 "a diagonal input stays on the same diagonal")
            # On a complete name the inverse always works. Delete c
            # alone and calculate the minimum number of false answers.
            inv=np.argsort(out)
            need(np.array_equal(latest[inv][out],latest),"full inverse")
            decoded=latest[inv].reshape(-1,2)
            conflicts=np.count_nonzero(decoded[:,0]!=decoded[:,1])
            need(conflicts==int(moved.sum()),"exact error floor with one letter withheld")
            # Wire the remaining letter to the next issue. For each
            # frozen prefix compute the entire inverse fibre. A pair
            # of preimages with distinct incoming bits passes the
            # distinction to the outgoing bit and nowhere else.
            recover=decoded.reshape(128,256,2)
            clash=recover[:,:,0]!=recover[:,:,1]
            if inside and incorrect and claim==0:
                need(np.all(clash.any(axis=1)),"every old pair can defer its distinction")
                for group in range(128):
                    prefix=group
                    bits=[0,1]
                    for step in range(19):
                        chosen=int(np.flatnonzero(clash[prefix])[0])
                        y=256*prefix+chosen
                        future=[]
                        for bit in bits:
                            slot=int(decoded[y,0]!=bit)
                            antecedent=int(inv[2*y+slot])
                            need(antecedent//256==2*prefix+bit and
                                 out[antecedent]//2==y,"same delivered word, real predecessor")
                            future.append(slot)
                        need(future[0]!=future[1],"unsettled bit retains both values")
                        # The next rule may depend on the frozen word.
                        prefix=(prefix*31+chosen+step)%128
                        bits=future
            elif not inside or not incorrect:
                need(not clash.any(),"a clean handover stops every divergent pair")
            else:
                need(np.array_equal(np.flatnonzero(clash.any(axis=1)), [11//2]),
                     "an isolated failure need not propagate on every prefix")
            ext=sp.csr_matrix((amplitude,(out,source)),shape=(len(out),old))
            # Query the original bit at the physical output. Every
            # finite word has positive weight, including the wrong formats.
            original = latest[inv]
            birth = sp.csr_matrix((amplitude,(terminal,source)),shape=ext.shape)
            need((sp.diags(original)@ext-ext@sp.diags(rows&1)).nnz==0,
                 "transported query always commutes with actual continuation")
            delta = sp.diags(original)@birth-birth@sp.diags(rows&1)
            sq = np.asarray(delta.multiply(delta).sum(axis=0)).ravel()
            need(np.array_equal(np.flatnonzero(sq),np.flatnonzero(
                 np.bincount(source,original!=latest,minlength=old))) and
                 bool(delta.nnz)==bool(conflicts),"passive query detects every changed old bit")
            need(sq.max() <= (2*p**3)**3,"all three pairs must have valid format")
            need(np.all(decoded[decoded[:,0]!=decoded[:,1]]==[0,1]),
                 "an ambiguous word carries the old bit without complementing it")
            joint = (np.repeat(law,width)*amplitude**2).reshape(-1,2)
            close(joint.ravel()[inv],joint.ravel(),"inverse preserves the full product law")
            posterior = joint / joint.sum(axis=1)[:,None]
            close(posterior,np.array([p,p*p]),"golden weights of both possible lifts")
            overlap = joint[decoded[:,0]!=decoded[:,1]]
            close(overlap.min(axis=1).sum(),p*p*overlap.sum(),
                  "best guessing error on words with both possible origins")
            # Two actual holders on the last letters of the old lists.
            # Each receives BOTH outcomes. Pull the late effect through
            # VJ rather than a transported decoder or the final V inverse.
            old_delay = (rows^(rows>>4))&1
            delay = old_delay[source]
            defect = sp.diags(delay)@ext - ext@sp.diags(old_delay)
            observed = np.asarray(defect.multiply(defect).sum(axis=0)).ravel()
            need(np.array_equal(np.flatnonzero(observed),np.flatnonzero(
                 np.bincount(source,moved,minlength=old))),"joint old relay on actual VJ")
            late = sp.diags(delay)
            need((late@birth-birth@sp.diags(old_delay)).nnz==0,"unchanged J misses every error")
            need(np.array_equal(out[out],terminal),"second V closes all real controls")
            need(np.array_equal(delay[out]!=delay,moved),"duration distinguishes the changed preparation")
            need(np.count_nonzero(delay)==len(delay)//2,"isolated prior QUP rank")
            # One activation at this release and one at the next old
            # contact. A full release intervenes and prevents cross terms.
            fresh = (terminal^(terminal>>4))&1
            need(np.count_nonzero(fresh)==len(fresh)//2,"isolated current QUP rank")
            amp=(held@ext).toarray()
            r=np.bincount(source,amplitude**2*moved,minlength=old)
            close(observed,r,"separate old inputs give their exact joint exchange masses")
            need(np.all(r<=opp),"only an opposite companion can change the old letter")
            table=np.zeros_like(amp)
            table[rows//2,rows]=prior*(1-r/opp)
            close(amp,table,"all 128 previous delays for every old name")
            loss=prior**2-np.sum(amp**2,axis=0)
            close(loss,p*r*(2-r/opp),"previous delay power on the same words")
            # Put W, C, W on open interfaces. The already settled receipt
            # waits for the same last comparison. A failure of the letter
            # question must not erase the off-shell price probe.
            active=np.empty_like(before_g)
            active[0]=before_g[0]
            active[1+out]=before_g[1:]
            restored=np.empty_like(active)
            restored[0]=active[0]
            restored[1+out]=active[1:]
            close(restored,before_g,"restore only after the independent old-letter question")
            raw_after=g@restored
            close(raw_after,paid,"word including all paid exchanges preserves the old entrance")
            close(kg[1:][out],kg[1:],"each changed word is equipriced")
            w=product(np.column_stack((np.r_[1.,np.zeros(len(paid))],np.r_[0.,raw_after])),
                      np.array([[a,-p],[p,a]]))
            close(product(w.T,w),np.eye(2),"both complete input questions on the same representative")
            actual=R@w[1:]
            close(actual[2:],0.,"no uncounted detail after both handovers")
            heads=np.vstack((w[0],a*actual[0]+p*actual[1]))
            close(-p*actual[0]+a*actual[1],0.,"real first branch detail")
            close(product(np.array([[a,p],[-p,a]]),heads),np.eye(2),
                  "one final paid comparison on the continuing frame")
            # The last handover and the open commands change no
            # feedback rows: both incident cuts there are the identity.
            # Check all terminal directions, including negative formats.
            equal_price=np.bincount(out,weights=before_g[1:]**2,minlength=len(out))
            close(equal_price/before_g[1:]**2,1.,"the full new frame, not one input")
            # The old a detector has no access to c. Pull it back
            # through the real extension, then through the incorrect
            # one with the occupied permutation omitted.
            Ea=sp.diags((latest==1).astype(float),format="csr")
            Qold=sp.diags((rows%2==1).astype(float),format="csr")
            bad=Ea@ext-ext@Qold
            loss_at_wire=np.asarray(bad.multiply(bad).sum(axis=0)).ravel()
            close(loss_at_wire,r,"wrong old letter survives exactly on the real admission defect")
            coherent=a*p*(p+p*p*np.sum(law*(1-r))-1)
            need((abs(coherent)>1.e-12)==bool(conflicts),
                 "conditioning away wrong letters would change the old common input")
            pos=np.bincount(source,weights=amplitude**2*latest,minlength=old)
            close(pos,rows%2,"omitting V would accept every configuration")
            # A single coherent product of all births never detects it.
            close(ext@np.sqrt(law),np.sqrt(np.repeat(law,width))*amplitude,
                  "unlabelled product remains unchanged even on a failed vote")
            need(bool(conflicts)==bool(inside and incorrect) and
                 bool(np.max(loss)>1.e-8)==bool(conflicts),"last mark and both orders")
            losses.append((conflicts,round(max(0.,float(loss.sum()/old)),12)))
    print("previous letter, minimal errors, actual loss on the old delay",losses,flush=True)


def oriented_threshold(numerator,denominator,turned):
    if turned:
        return -((-2*numerator+denominator)//(2*denominator))
    return (2*numerator+denominator)//(2*denominator)


def move_old_pair(ac, h, m, valid, inside, zbar, claim, actual, keep, version):
    """Two W and the intervening call, (Ск86ю.1). The reserved rank
    belongs to the X list. Only the old pair and h can change here.
    zbar abbreviates a tested parity of the other signatures. Activate
    the old switch only at their common zero.
    """
    def swap(pair, marks):
        take = valid and inside and zbar == 0 and marks[m]
        return pair[::-1] if take else pair
    middle = swap(ac,h)
    holder = middle[0]
    returned = zbar ^ actual[holder] ^ claim
    early = m ^ (1-keep[0])
    sent = early ^ (1-keep[version])
    turn = tuple(mark ^ int(valid and not returned and i != sent)
                 for i,mark in enumerate(h))
    return swap(middle,turn),turn,holder


def old_time(ac, ref):
    """First return following the full handover. The next cut is full."""
    return 1 if ac[0] == ref else 2


def delay_inputs():
    """Resolve origin on the old reference at the actual V, before
    the second V. Count the occupied letters separately at each
    power of p, to check the aggregate even without rounding.
    """
    bit = (0,1)
    pairs = tuple(tuples(bit,repeat=2))
    trials = changed = false_inverse = 0
    for ref,m,actual,zbar,claim,keep,version,valid,inside in tuples(
            bit,bit,pairs,bit,bit,pairs,bit,bit,bit):
        settings = m,valid,inside,zbar,claim,actual,keep,version
        decoded = {1:set(),2:set()}
        timing = Counter()
        delivered = []
        for ac,h in tuples(pairs,pairs):
            out,marks,beta = move_old_pair(ac,h,*settings)
            back = move_old_pair(out,marks,*settings)
            expect = old_time(ac,ref)
            seen = old_time(out,ref)
            need(back[:2]==(ac,h),"folded word recovers every occupied pair")
            need(old_time(back[0],ref)==expect,"late inverse always recovers the old test")
            need((seen!=expect)==(ac[0]!=out[0]),"actual timing detects changed letter")
            need(beta==ac[0] or (valid and inside and not zbar and h[m]),
                 "only first W can change holder")
            if ac[0]==ac[1]:
                need(seen==expect,"two old times anchored before any calibration")
            decoded[seen].add(expect)
            # On both polarities h has the same weight. The unnormalised
            # classes of a,c are p^2, p^3 and p^4 up to this common factor.
            timing[sum(ac),seen] += 1
            timing[sum(ac),expect] -= 1
            delivered.append((expect,seen))
            trials += 1
            changed += int(seen!=expect)
            false_inverse += int(seen!=expect and back[:2]==(ac,h))
        need(not any(timing.values()),"same aggregate delay frequencies miss the error")
        possible = all(len(v)==1 for v in decoded.values())
        need(possible==all(i==j for i,j in delivered),"arbitrary two-time decoder")
        # The claim is now a preparation for a particular holder. Only
        # the extra letter of that holder is varied after its rank choice.
        wrong = valid and inside and not zbar and claim in actual and keep[0]!=keep[version]
        need(possible != bool(wrong),"both last submissions on every actual order")
    need(changed>0 and changed==false_inverse,"complete undo hides every timing error")
    print("two return times, occupied inputs, swaps invisible to the final inverse",
          trials,changed,flush=True)


def last_interior(delta, L, g):
    """Rank matching without enumerating the common block. Work per
    copy after dividing by q*D2. Delta is k1-k0. Each two polarities
    give a single rank. All ties in the common block are retained.
    """
    need(delta%32==0,"integral paired ranks")
    diff = -delta//32  # A0-A1 in (Ск43ц)
    split = g*L-abs(diff)
    need(split>=0,"two lists fit the occupied X group")
    rank = g*(L-1)-1
    if rank < split:
        options = ((0,0),(1,1))
    else:
        options = ((int(diff>0),int(diff<0)),)
    return options, max(0,rank+1-split)


def contact_ranks():
    """Check the compressed last rank against literal occupied lists."""
    for L,g in ((2,1),(4,3),(8,5)):
        size = L*g
        for a,b in tuples(range(size+1), repeat=2):
            rank = g*(L-1)-1
            listing = ([(1,1)]*min(a,b) + [(0,0)]*min(size-a,size-b) +
                       [(int(a>b),int(a<b))]*abs(a-b))
            allowed,errors = last_interior(32*(b-a),L,g)
            need(len(listing)==size and listing[rank] in allowed and
                 sum(i!=j for i,j in listing[:rank+1])==errors,
                 "literal ranked placements and all terminal overflows")


def contact_spectrum():
    """Factor the miniature clock into moving and waiting lists.
    Each V has two sweeps. An isolated active contact sits before the
    next V. The newest pair also gets its own initial reading.
    """
    alphabet, length = 4,4
    words = tuple(tuples(range(alphabet),repeat=length))
    N = len(words)
    names = np.arange(N**2)
    left,right = names//N,names%N
    past = 4
    pending = np.array([(a!=b) for a,b in tuples((0,1),repeat=2)])
    previous = int(pending.sum())*N**2
    latest = past*int(np.sum(((left%4)&1) != ((right%4)&1)))
    need(previous==latest==past*N**2//2,"both isolated QUP ranks")
    spectrum = []
    for slot in ((0,1,2,3),(0,2,1,3),(0,2,3,1)):
        # A step shifts the moving list and applies a permutation to
        # the last site. K is found from a real traversal of the ring.
        shift = np.array([words.index(w[1:]+(slot[w[0]],)) for w in words])
        pi = np.arange(N)
        for _ in range(length):
            pi = shift[pi]
        # A fixed moving LIST for ONE step is constant on propagated
        # slots. The fourth power returns each slot individually.
        K = int(np.sum(shift==np.arange(N)))
        need(K == sum(j==v for j,v in enumerate(slot)) and
             np.sum(pi==np.arange(N))==K**length, "old fixed names and full turn")
        costs = []
        for direction in (shift,np.argsort(shift)):
            loss = 0
            x = left
            active = np.ones(N**2,dtype=bool)
            for step in range(1,length+1):
                x = direction[x]
                available = x==right if step<length else np.ones(N**2,dtype=bool)
                loss += np.count_nonzero(active & ~available)
                active = available
            costs.append(int(loss))
        need(costs==[N**2-N+(length-2)*(N-K)]*2,"adjacent QUP on both actual sweeps")
        # Identical boards are used for V and its inverse. Brackets
        # around the two extra contacts ensure there is no adjacent
        # cross term with these sweeps or with the newest g.
        losses = 2*past*sum(costs)+previous+latest
        spectrum.append((K,losses))
    scale = 2*past*(2*length-4)
    need(len({loss+scale*K for K,loss in spectrum})==1,
         "two full V, plus both isolated contacts")
    print("active contact clock, K, delayed dimensions, common slope",spectrum,scale,flush=True)


def paired_occupied_control():
    """One complete local alphabet for F and both W, including K.
    A moving site has nine pairs. AA,BB anywhere selects the identity.
    The complete four-site shift sweeps every site through F once.
    The last letter of a different stationary site supplies c.
    """
    bit = (0,1)
    size, length = 4**9,4
    N = size**length
    raw = list(tuples(bit,repeat=9))
    invalid = size-len(raw)
    U = issued.matrix("XXX")
    # The correction in each submitted position is determined by
    # encounters on all 16 old names, independently of that position.
    actions = [U[0,1],U[0,-1],U[2,1],U[2,-1]]
    actual = []
    for order in ((0,1,2,3),(0,2,1,3)):
        hit = issued.I
        for j in order:
            hit = issued.comp(actions[j],hit)
        signs = set()
        for start,end in enumerate(hit):
            r,g0 = issued.NAMES[start]
            t,g1 = issued.NAMES[end]
            need(r==t and g1 in (g0,-g0),"actual sign at the 16 old names")
            signs.add(int(g1!=g0))
        need(len(signs)==1,"one correction per site")
        actual.append(signs.pop())
    need(actual==[0,1],"two physical orders")

    def programme(word,holder,counts):
        h0,h1,bar,z,first,version,hi,lo,b = word
        a,ref = holder
        save = 2*hi+lo < counts[version]
        return (h0,h1,bar ^ actual[a^ref] ^ first,z ^ actual[a] ^ version,
                first,version,hi,lo,b ^ int(not save))

    def sweep(old,word,c,counts):
        def route(ac,y):
            m = y[8] ^ int(2*y[6]+y[7] >= counts[0])
            enable = y[2]==0 and 2*y[6]+y[7]<3 and y[m]
            return ac[::-1] if enable else ac
        mid = route((old[0],c),word)
        real = (mid[0],old[1])
        issued_word = list(programme(word,real,counts))
        if issued_word[2]==0:
            issued_word[1-issued_word[8]] ^= 1
        back = programme(tuple(issued_word),real,counts)
        new,last = route(mid,back)
        return (new,old[1]),back,last

    signed = {}
    for counts in ((4,4),(4,3),(4,2),(2,4),(0,0)):
        fixed = {}
        for holder in tuples(bit,repeat=2):
            action = [programme(y,holder,counts) for y in raw]
            need(len(set(action))==len(raw),"all valid moving names")
            # Choose the first slot freely. The remaining slots of a
            # fixed list are determined by successive local actions.
            fixed[holder] = invalid+sum(x==y for x,y in zip(raw,action))
            need(fixed[holder]==invalid+32*counts[holder[0]],
                 "each kept rank sees both h, both z, both polarities")
        flips,words,seen = 0,0,set()
        by_power = Counter()
        for ref in bit:
            times = {1:set(),2:set()}
            for a,word,c in tuples(bit,raw,bit):
                old = (a,ref)
                after,y,d = sweep(old,word,c,counts)
                need(sweep(after,y,d,counts)==(old,word,c),
                     "each issued word, holder and reference survives the second V")
                before,now = 1+int(a!=ref),1+int(after[0]!=ref)
                times[now].add(before)
                flips += int(now!=before)
                words += 1
                need(a+ref+c==after[0]+after[1]+d,"same full code depth")
                by_power[a+ref+c,before] += 1
                by_power[a+ref+c,now] -= 1
                seen.add((after,y,d))
            gap = abs(fixed[0,ref]-fixed[1,ref])
            need(all(len(x)==1 for x in times.values())==(gap<=32),
                 "measurable on this actual pair iff mismatches fit the last rank")
        need(len(seen)==words and not any(by_power.values()),"all old errors are joint")
        if counts == (4,3):
            # Placing the sole mismatch first would falsely reject
            # this instance, despite its attainable cardinal bound.
            bad_order = [(1,0),(1,1),(1,1),(1,1)]
            need(any(x!=y for x,y in bad_order[:-1]) and flips==0,
                 "the bound certifies existence, not every assignment")
        need(flips==64*max(0,abs(counts[0]-counts[1])-1),"literal overflow on the four ranks")
        # Every invalid first word remains in this census. Its answer
        # and holder are unchanged. Other sites are unconstrained.
        total = 4*N**2
        need((words+8*invalid)*(size**(length-1))*(N//2)==total,
             "full Cartesian completion with one physical c")
        price = total + 2*sum(2*(N**2-N)+(2*length-4)*(N-k)
                              for k in fixed.values())
        signed[counts] = price,flips
    need(signed[4,2]==signed[2,4] and signed[4,3][0]-signed[4,4][0]==512,
         "same bill can conceal a different holder, both V priced")
    print("two actual orders, nine pairs, full names, counts and changes at first slot",
          4*N**2,[(k,v[1]) for k,v in signed.items()],flush=True)


def frame_trial(markers,n,base,rows,label):
    """Repeat the physical signed probes after an active change of both
    origins. Reverse the tested sign at the inlet as well as its row.
    """
    from fractions import Fraction as Q
    M,T=n**6,math.isqrt(n**25)
    reverses=tuple(k<16 or k>=66 for k in range(74))
    def oriented(point):
        return tuple(-v if flip else v for v,flip in zip(base(tuple(point)),reverses))
    turned=issued_differences(n,oriented,markers,widths=(M,T),separate=True,turn_axes=True)
    for k in range(74):
        for side in (0,1):
            need(tuple(turned[k][side^reverses[k]])==tuple(rows[k][side]),
                 "same full difference for either placement on the exact submitted sign")
    a,b=(base((j,0,0,0)) for j in (0,2))
    # Directly read the two changes of origin on one edge, including
    # the scalar dilation and the connection. No full-rank claim from
    # the determinant alone.
    eta = np.eye(4,dtype=object)
    coeff = base((1,0,0,0))[16:22]
    omega=sum((int(v)*B for v,B in zip(coeff,np.array(scene.old.bases,dtype=int).astype(object))),
              start=np.zeros_like(eta))
    adj,d=adjugate4(tuple((2*M*eta-omega).flat))
    den=int(a[64]*d)
    N=int(b[64])*adj@(2*M*eta+omega)
    adjr,dr=adjugate4(tuple((2*M*eta+omega).flat))
    denr=int(b[64]*dr)
    back=int(a[64])*adjr@(2*M*eta-omega)
    ex,ey=(np.array(v[0:16:4],dtype=object) for v in (a,b))
    u=den*ex+N@ey
    v=-denr*ey-back@ex
    need(np.array_equal(N@back,(den*denr)*eta) and not (N@v+denr*u).any(),
         "unturned reciprocal affine transport")
    jump=max(Q(abs(int(x)),M*den) for x in u)
    need(abs(jump-2)<Q(2,n),"wrong orientation moves every point on this FLRW edge")
    # No signed assumption about the value at a particular rank is used.
    # Place the unmatched pairs last as in the given construction.
    L=16*T
    cap=16*192*3*L**3*(n//16)**4
    need(Q(n**8*cap,32*(2*T)**4)==Q(9,8*math.isqrt(n)),"the actual interior capacity")
    g = cap//32
    need(cap==32*g,"integer two-polarity group")
    changed = []
    diagnostics = {}
    for i in range(74):
        for side in (0,1):
            delta = sum(int(t) for t in rows[i][side])
            options,spill = last_interior(delta if side else -delta,L,g)
            seen = set()
            for keep,version,m,a0 in tuples(options,(0,1),(0,1),(0,1)):
                # Unchanged first W, c opposite. Version is selected
                # after b. Both real order settings here share a centre.
                ac = (a0,1-a0)
                out,_,_ = move_old_pair(ac,(0,0),m,True,True,0,0,(0,0),keep,version)
                i0,i1 = ac[0],out[0]
                gap = ((-1)**i0*denr)*u+(-1)**i1*(N@v)
                measure = max(Q(abs(int(x)),2*M*den*denr) for x in gap)
                for ref in (0,1):
                    need(bool(measure)==(old_time(ac,ref)!=old_time(out,ref)),
                         "occupied return time versus independent affine control")
                seen.add(measure)
            need(seen==({Q(0),jump} if spill else {Q(0)}),"all last interior outcomes")
            need(32*spill==max(0,abs(delta)-cap),"rank spill versus full signed capacity")
            sign = 2*side-1
            if max(seen):
                changed.append((i,sign))
            diagnostics[i,sign] = dict(capacity=str(cap),rank_overflow=str(spill),
                    max_return_over_h=str(max(seen)),turned_count=str(sum(
                        int(t) for t in turned[i][side^reverses[i]])))
    bad = {"circle":[64],"line":[],"two_waves":[],"no_gradients":[0,5,10,15]}[label]
    need(changed==[(i,side) for i in bad for side in (-1,1)],
         "signed witnesses in the scalar and gravitational probes")
    print("joint origin",label,n,float(jump) if changed else 0.,changed,flush=True)
    return diagnostics


def scalar_history_probe(markers,n,ledger=None):
    """Same metric, same 1-jet at t=1, different scalar acceleration.
    Signed integer changes before solving any of the 32 internal rows.
    The input is rounded from Decimal values, not inferred from a verdict.
    """
    from decimal import Decimal as D, localcontext
    from fractions import Fraction as Q
    M, T = n**6, math.isqrt(n**25)
    def trig(v):
        # At |v| < 1/10 the neglected Taylor terms are below 10^-99.
        s, c = v, D(1)
        sin, cos = s, c
        for k in range(1,25):
            c *= -v*v/((2*k-1)*(2*k))
            s *= -v*v/((2*k)*(2*k+1))
            sin += s
            cos += c
        return sin,cos
    @lru_cache(None)
    def record(turn, point):
        t = 1+D(point[0])/(2*n)
        a,v,c = t**(D(1)/3),t.ln(),D(2).sqrt()/3
        need(abs(v)<D("0.1"),"small FLRW stencil")
        sin,cos = trig(v)
        entries = [0]*74
        entries[0] = 1
        entries[5] = entries[10] = entries[15] = a
        for field,(value,slope) in enumerate(((cos,-sin),(sin,cos)) if turn else ((1,0),(v,1))):
            entries[64+field] = (c*value).exp()
            entries[66+4*field] = 4*c*slope/t
            for i in (1,2,3):
                entries[15+24*field+7*i] = a*(D(1)/3+c*slope)/(n*t)
        return tuple(round(M*x) for x in entries)
    with localcontext() as ctx:
        ctx.prec = 96
        need(record(True,(0,)*4)==record(False,(0,)*4),"same complete centre")
        for turn in (False,True):
            rows = issued_differences(n,lambda x:record(turn,tuple(x)),markers,
                                      widths=(M,T),separate=True)
            normal = Q(n**8,32*(2*T)**4)
            raw = [[-side*normal*(int(a)+int(b)) for side,(a,b) in zip((-1,1),pair)]
                   for pair in rows]
            label = "circle" if turn else "line"
            need(len(raw)==74 and all(len(row)==2 for row in raw),"complete signed probe")
            bound = Q(9,8*math.isqrt(n))
            expected = D(2).sqrt()*(-D(2).sqrt()/3).exp() if turn else D(0)
            need(all(abs(D(v.numerator)/D(v.denominator)-expected)<D(1)/(n*n)
                     for v in raw[64]),"raw ell-0 row and independently measured wave")
            missed = [i for i,row in enumerate(raw) for v in row if abs(v)>bound]
            need(missed==([64,64] if turn else []),"metric alone misses a scalar equation")
            # Bound all individual signs over the allowed price interval,
            # including internal rows, without cancellation across copies.
            need(all(7*abs(v)<bound for i,row in enumerate(raw) for v in row
                     if not (turn and i==64)),"other 73 rows remain within the threshold")
            need(not turn or all(v>bound for v in raw[64]),"two independent signs survive")
            # Pair under variation of the two actual links before taking
            # absolute values. Keep y on the raw record for the full adjoint.
            for col in (0,1):
                omega = [(raw[16+j][col]+raw[40+j][col])/n for j in range(24)]
                internal = [(raw[16+j][col]-raw[40+j][col])/n for j in range(24)]
                for j in range(24):
                    need(n*(omega[j]+internal[j])==2*raw[16+j][col] and
                         n*(omega[j]-internal[j])==2*raw[40+j][col],
                         "24 common and 24 relative link tests retain all 48 components")
            print("FLRW signed count, n, branch, ell-0, missed, threshold",n,label,
                  *[float(v) for v in raw[64]],missed,float(bound),flush=True)
            contact = frame_trial(markers,n,lambda x:record(turn,tuple(x)),rows,label)
            if ledger is not None:
                keep_signed_rows(ledger,label,n,rows,contact)


def keep_signed_rows(ledger,label,n,rows,contact):
    """One exact current copy at the central site. No heat or old tail
    is folded into the discrete count. Preserve both matter sectors."""
    from fractions import Fraction as Q
    scale = Q(n**8,32*(2*math.isqrt(n**25))**4)
    need(len(rows)==74 and all(len(row)==2 for row in rows),"two signs per physical row")
    for i,row in enumerate(rows):
        kind = "frame" if i<16 else "link" if i<64 else "ell" if i<66 else "y"
        for side,(a,b) in zip((-1,1),row):
            a,b = int(a),int(b)
            ledger.append(dict(case=label,n=n,site=[0]*4,row=i,kind=kind,side=side,
                               count0=str(a),count15=str(b),count=str(a+b),
                               signed=str(-side*scale*(a+b)),absolute=str(scale*abs(a+b)),
                               **contact[i,side]))


def compare_central_rows(rows, targets):
    """Bound the discrepancy at BOTH ends of each raw comparison.
    The analytic targets come from moments, not from fitted prices.
    This tests finite samples; the limit uses (Ск38–43).
    """
    from fractions import Fraction as Q
    from math import factorial, isqrt
    import sympy as sp

    # The only irrational target is sqrt(2)*exp(-sqrt(2)/3).
    # Enclose it with rational endpoints and alternating Taylor sums.
    base = 10**20
    root = isqrt(2*base*base)
    lo,hi = Q(root,base),Q(root+1,base)
    def series(x,k):
        return sum((-x/3)**i/factorial(i) for i in range(k+1))
    lower,upper = lo*series(hi,19),hi*series(lo,20)
    need(lo*lo<2<hi*hi and 0<upper-lower<Q(1,10**18),"irrational envelope")
    def interval(x):
        if x.is_Rational:
            r = Q(int(x.p),int(x.q))
            return r,r
        need(x==sp.sqrt(2)*sp.exp(-sp.sqrt(2)/3),"known nonrational wave term")
        return lower,upper

    worst = {}
    verified = set()
    for r in rows:
        case,n,j,side = (r[key] for key in ("case","n","row","side"))
        if j not in targets[case]:
            continue
        x,y = (Q(-side*int(r[key]),512*n**42) for key in ("count0","count15"))
        need(x+y==Q(r["signed"]),"signed total must agree with the retained sector counts")
        bounds = [interval(v) for v in targets[case][j]]
        # Sum the two moduli BEFORE testing any shared combination.
        error = sum(max(abs(v-a),abs(v-b)) for v,(a,b) in zip((x,y),bounds))
        need(error*n**2<1,"pair moments versus each raw coframe and scalar sector")
        r["analytic_intervals"] = [[str(a),str(b)] for a,b in bounds]
        r["error_bound"] = str(error)
        key = case,n
        worst[key] = max(worst.get(key,0),n**2*error)
        verified.add((key,j,side))
    need(len(worst)==8 and len(verified)==8*18*2,"both signs, 16 frame and two scalar rows")
    print("pair moments against signed counts, comparisons, max scaled error bound",
          len(verified),float(max(worst.values())),flush=True)


def study_replay(markers, ledger=None):
    """The integrated study also runs in the full end-to-end replay."""
    for q in range(-11,12):
        need(oriented_threshold(q,2,False)==-oriented_threshold(-q,2,True),
             "mirrored half-integer ties")
    need(oriented_threshold(1,2,False)!=-oriented_threshold(-1,2,False),
         "ordinary rounding would break the two orientations")
    delay_inputs()
    contact_ranks()
    paired_occupied_control()
    contact_spectrum()
    clock_event_tests()
    targets = compare_intervals(None)
    if ledger is None:
        ledger = []
    ranked_payment(markers,ledger)
    for n in (256,1024,4096):
        scalar_history_probe(markers,n,ledger)
    compare_central_rows(ledger,targets)


def study_options(argv):
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--directions",action="store_true",help="ten basis directions, three checks")
    mode.add_argument("--input",metavar="FILE",help="read a JSON object with 10 or 13 samples")
    mode.add_argument("--study",action="store_true",help="run the 22 December tests only")
    parser.add_argument("--rows",metavar="FILE",help="save raw signed comparisons from --study")
    opts = parser.parse_args(argv)
    if opts.rows and not opts.study:
        parser.error("--rows requires --study")
    if opts.directions:
        compare_intervals(None,True)
    elif opts.input:
        try:
            doc = json.loads(Path(opts.input).read_text(encoding="utf-8"),parse_float=str)
            if not isinstance(doc,dict) or not isinstance(doc.get("samples"),list):
                raise ValueError("expected an object with a samples array")
            compare_intervals(doc["samples"])
        except (ValueError,TypeError,ZeroDivisionError,OSError) as error:
            parser.error(str(error))
    else:
        ledger = [] if opts.rows else None
        study_replay(literal_retention(),ledger)
        if ledger is not None:
            keys = {(r["case"],r["n"],r["row"],r["side"]) for r in ledger}
            need(len(keys)==len(ledger)==8*148,"complete signed tables")
            output = {"scope":"central count per copy, before heat, historical tail and elimination",
                      "normalization":"-side*n^8/[32*(2*T)^4], T=n^12*sqrt(n)", "rows":ledger}
            with Path(opts.rows).open("x",encoding="utf-8") as dest:
                json.dump(output,dest,indent=2)
                dest.write("\n")


def main():
    if len(sys.argv)>1:
        study_options(sys.argv[1:])
        return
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
