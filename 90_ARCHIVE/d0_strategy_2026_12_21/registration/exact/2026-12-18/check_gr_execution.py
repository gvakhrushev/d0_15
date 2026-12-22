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
    theta=z/(1-z)
    k=theta/(4*s*s)
    unit=-math.log1p(-z)

    def value(t):
        return 2*s*s*math.log1p(2*k*(1+t)+k*k*(1-t)**2)

    def rate(t):
        return theta*(1-k*(1-t))/(1+2*k*(1+t)+k*k*(1-t)**2)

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

    def run(t,exchange):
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
        for transfer in (perm,np.argsort(perm)):
            seen=transfer[rows//size]*size+rows%size
            U,dU=sparse(seen,values),sparse(seen,rates)
            H=C.conj().T@U
            dH=dC.conj().T@U+C.conj().T@dU
            # Differentiate both copies of the same physical projector.
            F=sp.eye(R,format="csc")-H.conj().T@H
            dF=-(dH.conj().T@H+H.conj().T@dH)
            need(small(F-sp.diags(F.diagonal(),format="csc"))<1.e-13,
                 "all delayed modes of the actual transfer")
            loss=F.diagonal().real
            actual=(np.log1p(-z*loss)-math.log1p(-z)).sum()
            derivative=-np.sum(dF.diagonal().real/(1-z*loss))*z
            K=[2*(1-a) for a in exchange]
            expected=K[0]*value(t)+K[1]*value(1-t)
            delta=K[0]*rate(t)-K[1]*rate(1-t)
            close(actual/theta,expected/theta,"all overlaps counted",2.e-10)
            close(derivative/theta,delta/theta,"both derivatives",2.e-10)
            need((derivative>0)==(delta>0) or abs(delta)<1.e-16,"true sign")
            # Both complete entrance losses contribute the same size**2-R.
            cost=2*((size**2-R)*unit+(turns-2)*(R*unit-actual))
            close(cost,2*((size**2-R)*unit+(turns-2)*(R*unit-expected)),"two passes")
    for t in (.25,.5,.75):
        for change in ((0,0),(0,1),(1,0),(1,1)):
            run(t,change)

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


def field_arms(markers):
    """An address on which verification and the total first variation
    differ. The measured half-and-half slope is a real derivative in
    the same units as the historical signed trial.
    """
    from fractions import Fraction as Q
    for n in (8,16,32):
        m,T=n**6,n**12
        def read(x):
            v=[0]*74
            for k in (0,5,10,15,64,65):
                v[k]=m
            v[64]+=x[0]*n**5//8
            return tuple(v)
        signed=issued_differences(n,read,markers)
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
    print("complementary differential on the affine record, row 66",row[66],flush=True)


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


def complete_birth(local, turn, past=None, alternate=None, mode="ordinary"):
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
                # handoff. The passive identification only appends births.
                rows.extend((past["R"] @ back, sp.csr_matrix(back.shape)))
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
            cuts.append(with_receipt(on_old(sp.diags(1-ids % 2, dtype=float, format="csr"))))
            transfer.append(with_receipt(on_old(T)))
            detail = (sp.eye(len(ids), format="csr")-T @ T.T) @ V.T
            rows.append(sp.block_diag((sp.csr_matrix((1, 1)), on_old(detail)), format="csr"))
        previous = V

    # Actual handoff to the two issuers. No conditional branch discarded.
    unit = with_receipt(on_old(ident))
    release = mode == "released"
    masks = old_contact("ordinary" if release else mode, length, x, y, costs, mu, size)
    if release:
        masks[length//2-1] = np.ones_like(x,dtype=bool)
    cuts += [unit]+[with_receipt(on_old(sp.diags(mask.astype(int), dtype=float, format="csr")))
                    for mask in masks]+[unit]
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
    # Swap two equally weighted addresses only on the middle comparison.
    # One of four matches is lost or one of two is gained at each end.
    internal = (old*(size-3) if mode == "timed" else
                sum(size-(4-2*v) for v in turns))
    ones = old*(records//2+records-size)+(length-2)*internal
    if release:
        need(length == 4, "two isolated joint contacts in this short control")
        ones = old*(records//2+2*(records-size))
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
    # Turn disabled and variable decoding are controls, not the delivery schedule.
    for turn in (0,1):
        clock = complete_birth([one,(one,exchange)[turn]],turn,mode="released")
        need((clock["ones"],clock["middle"]) == (608,127), "isolated cuts have zero gain")
    grown=complete_birth([one, one],0,clock,(11, [one,exchange],1),"released")
    need((grown["ones"],grown["middle"])==(608*257,127*257),"complete released stack")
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
                       separate=False, absolute_faces=None):
    """Integer differences before division by the gain. The 48 link readings
    are on the four positive outgoing links. Perturb the old bit first.
    The frame can have its own denominator. Its 16 coordinates stay independent.
    When separate=True retain both integer contributions to the SAME
    full charge. In that mode a joint frame probe can touch several sites.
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
    bits = int(scale).bit_length()+64
    unit = 1 << bits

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
        if not wide:
            return g
        approx = unit*g//g[4, 4]
        need(max(abs(x) for x in approx.flat) < 8*unit, 'edge bound')
        return approx

    @lru_cache(2048)
    def transmit(idx, k):
        mat = np.array(idx,dtype=object).reshape(5,5)
        z = np.array(k,dtype=object).reshape(5,4)
        return tuple(((mat @ z) >> bits).flat)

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

        def term(x, r, s, t, u, A):
            key = x, r, s, t, u, A
            if not inc and key in central:
                return central[key]
            E, b, D = frame(x)
            y = old(x)[66+4*A:70+4*A]
            inlet = np.vstack([m*eta @ b.T, y @ b.T])
            # Round the large products in integer intervals only. In units 1/2^bits
            # each factor and input is low by less than one. Their entry norms
            # are <8. After t products the true column is bounded by 8*40^t,
            # the worst error by (2*t+1)*40^t units. For four edges this is
            # < 2^30. Endpoints on the same side of each *used* half-integer
            # determine the exact answer. Entries with zero cofactor contribute
            # exactly zero. Their range is still checked below.
            if wide:
                z = tuple((unit*inlet//(D*(m//a))).flat)
                need(max(abs(k) for k in z)<8*unit, 'inlet bound')
                v = x
                steps = []
                for j, o in ((r, s), (t, u), (r, -s), (t, -u)):
                    a0, v = edge(v, j, o, A)
                    steps.append(tuple(a0.flat))
                need(v == x, 'return to the same address')
                for A0 in reversed(steps):
                    z = transmit(A0,z)
                col = np.array(z,dtype=object).reshape(5,4)[:4,:]*scale
                column=(col+unit//2)>>bits
                if max(abs(x) for x in (col-unit*column).flat)>=unit//2-(1<<30)*scale:
                    for j,i in ((t,r),(r,t)):
                        for pos in range(4):
                            if b[i,pos]:
                                need(abs(col[pos,j]-unit*column[pos,j]) < unit//2-(1<<30)*scale, 'weighted threshold')
            else:
                v = x
                g = np.eye(5, dtype=object)
                for j, o in ((r, s), (t, u), (r, -s), (t, -u)):
                    a0, v = edge(v, j, o, A)
                    g = g @ a0
                need(v == x, "return to the same address")
                top = g[:4] @ inlet
                den = D*g[4, 4]*(m//a)
                # Fixed half-up threshold, applied to the positive name first.
                column = (2*scale*top+den)//(2*den)
            need(max(abs(v) for v in column.flat) < 8*scale-int(wide), "threshold reserve")
            gain = 0
            for i in (r, t):
                j, sign = markers[(r, s), (t, u), i]
                gain += sign*(b[i] @ column[:, j])
            if not inc:
                central[key] = gain
                if absolute_faces is not None:
                    absolute_faces[key]=gain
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
                if separate and k is None:
                    # Simultaneous frame changes. Process each shared loop once.
                    starts = sorted({tuple(i+j for i,j in zip(x,y))
                                     for y in together for x in starts})
                for x, A in tuples(starts, sectors):
                    if separate:
                        total[A] += term(x, r, s, t, u, A)
                    else:
                        total += term(x, r, s, t, u, A)
        # Minus the variable part of the number of entries in the archive.
        return 2*(2*scale//a)**3*total

    if together is not None:
        if separate:
            need(all(all(v % 2 == 0 for v in x) and len(d) == 74 and not any(d[16:])
                     for x,d in together.items()), "joint frame sites")
        # In the original single-site case all changed links meet the origin.
        return experiment(None, 1)-experiment(None, 0)
    result = []
    for k in range(74):
        centre = experiment(k, 0)
        result.append([experiment(k, i)-centre for i in (-1, 1)])
    return result


def mixed_wave(n, i, j, defect=0):
    """Exact stored integers at a node, link midpoint or boundary in (Ск44).
    defect adds x^2 to f and its own connection. No threshold or test changes.
    """
    m = n**6
    need(n % 2 == 0, "even grid")

    @lru_cache(None)
    def read(x):
        # X,Y are in half steps. The wave is independent of both null axes.
        X, Y = 2*i+x[2], 2*j+x[3]
        value = (2*X*Y+defect*X*X)*(n**4//4)
        v = [0]*74
        v[0], v[4] = m//2+value, -m//2+value
        v[1] = v[5] = v[10] = v[15] = m
        v[64] = v[65] = m
        for start in (16, 40):
            gx, gy = (Y+defect*X)*n**4, X*n**4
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
        print("exact wave, node, defect, number of nonzero signed differences",
              n, i, j, defect, len(nonzero), flush=True)


def service_word(alpha, base, q0, q1, select, wrong):
    """A paid implementation of (18) on a fibre of the old controls.
    b,h,k,s,r,z are all occupied, with no clear memory. The occupied
    bits controlling this fibre are held fixed, not tossed as free coins.
    q0,q1 are the two functions in the decomposition of the actual change.
    """
    states = np.arange(64)
    b, h, k, s, r, z = [1 << i for i in range(6)]
    def toggle(target, when):
        return states ^ (target*np.broadcast_to(np.asarray(when,dtype=int),states.shape))
    A = toggle(s, (states & h != 0)*alpha)
    B = toggle(b, (states & k != 0)*alpha)
    X = toggle(h, q1)
    Y = toggle(k, q0)
    S = toggle(b, (states & s != 0)*select)
    route = [A,B,X,Y,A,B,X,Y,S,A,X,A,X,S,toggle(b,base),toggle(z,wrong)]
    value = base ^ (alpha & (q0 ^ (select & q1)))
    pos = states
    for gate in route:
        need(np.array_equal(gate[gate],states),"occupied reversible elementary update")
        pos = gate[pos]
    need(np.array_equal(pos,states ^ (value*b) ^ (wrong*z)),
         "both occupied senses, borrowed registers and wrong version")
    return route, value


def admission_contacts():
    """An actual two-outcome local comparison. A negative reply may travel
    promptly in an existing address. Both names are recoverable even there.
    Fixing the role of the two neighbouring contacts is independent of the
    primitive setting. No primitive reads the ruler when assigning a port.
    """
    from fractions import Fraction as F
    b, h, k, s, r, z0 = [1 << i for i in range(6)]
    letters = np.arange(64)
    ident = np.eye(64, dtype=np.int64)
    law = {}
    for mode in ("literal", "own", "shared", "opposite", "mirror"):
        def make(slot):
            port = ident.copy()
            if mode != "literal":
                addr = (s if slot == 0 or mode != "own" else b)
                flag = int(mode == "opposite" and slot == 1)
                mask = ((letters & addr) != 0) == flag
                if mode == "mirror" and slot == 1:
                    mask = ((letters & s)!=0) == ((letters & h)!=0)
                direct = letters[mask]
                axis = (h,k)[slot]
                port[direct, direct ^ axis] = 1
                # Both lines can ask for the real prior name in either order,
                # including a correct negative reply. There is no third input.
                need(np.array_equal(port,port.T) and int(port.sum()) == 96, "same local rank")
                first,second = np.nonzero(port)
                neg = (first != second).astype(int)
                need(np.array_equal(first ^ (neg*axis),second), "honest two-name decoder")
                need(np.array_equal(second ^ (neg*axis),first), "exchange of witnesses")
                need(np.all((first ^ second == axis)==(neg==1)), "no false confirmation")
                need(np.unique(2*first+neg).size==len(first), "old name and truth suffice")
            return port
        c0,c1 = make(0),make(1)
        law[mode] = (c0,c1)

    def joined(route, ports, back):
        # Counts on both sides of the very same local transfer. The two
        # candidate first names need only share an available second label.
        out = ident.copy()
        for i in range(len(route)):
            j = (-i) % len(route) if back else i
            if j < 2:
                cell = ports[j]
                out = out @ (cell @ cell.T)
            g = np.argsort(route[j-1]) if back else route[j]
            out = out[:,np.argsort(g)]
        return int(np.trace(out))

    data = {}
    for alpha,base,q0,q1,t,wrong in tuples((0,1),repeat=6):
        gates,change = service_word(alpha,base,q0,q1,t,wrong)
        for reverse in (False,True):
            route = ([gates[1],gates[0]]+gates[2:]) if reverse else gates
            pos = letters.copy()
            for g in route:
                pos = g[pos]
            need(np.array_equal(pos, letters ^ (change*b) ^ (wrong*z0)), "full turn receipt")
            # No unseen input can change an already recorded H or K on a full lap.
            need(np.array_equal(pos & (h+k),letters & (h+k)), "two transported checks")
            frozen = pos == letters
            for mode,ports in law.items():
                actual = joined(route, ports, False)
                need(actual == joined(route,ports,True), "return pass uses the same addresses")
                # Independent count. It uses no product of transfer matrices.
                weight = ports[0].sum(axis=1) * ports[1].sum(axis=1)[route[0]]
                direct = int(weight[frozen].sum())
                need(actual == direct, "all survivors have a stationary first name")
                need(np.all(weight >= 1) and np.all(weight <= 4), "multiplicities")
                key = (mode, reverse, alpha, change, wrong)
                need(actual == data.setdefault(key,actual), "only the actual verdict matters")
                if wrong or change:
                    need(not actual, "no joint survivor for changed polarity or version")
                # A diagnostic rewiring of occupied direct columns.
                # Never act on a delayed input. Reconstruct the actual
                # negative name from the truth bit alone on that port.
                for i,(port,axis) in enumerate(zip(ports,(h,k))):
                    p0,p1=np.nonzero(port)
                    paired=port[p0 ^ axis,p1].astype(bool)
                    output=np.where(paired,p0 ^ axis,p0)
                    need(len(np.unique(output*64+p1))==len(p0)
                         and np.all(port[output,p1]), "reversible prompt rewiring")
                    need(np.all(output[p0!=p1]==p1[p0!=p1]),
                         "every promptly conveyed negative column can be used")
                    need(np.all((route[i][output]!=route[i][p0])==paired),
                         "the next output changes without an extra stage")
    names = ("literal","own","shared","opposite","mirror")
    gains = {}
    for rev in (False,True):
        for mode in names:
            gains[mode,rev] = tuple(F(data[mode,rev,a,0,0],64) for a in range(2))
    need([gains[k,False] for k in names] ==
        [(1,1),(F(9,4),F(9,4)),(F(5,2),F(9,4)),(2,F(9,4)),(F(9,4),F(5,2))],
        "distinct joint gains at equal ranks")
    need(gains["shared",True] == (F(5,2),F(5,2)), "fixed circuit ports, change two orders")
    need(data["shared",True,0,0,0]==data["shared",False,0,0,0] and
         data["shared",True,1,0,0]-data["shared",False,1,0,0]==16,
         "same cuts, different order: a further independent comparison")
    # One complete alphabet fibre, including AA, BB and nonworking symbols.
    # All malformed names have one full partner and remain fixed locally.
    size = 4**6
    layers = len(gates)
    full = size**layers
    coefficients = {}
    for mode in names:
        rank = (size+(mode!="literal")*32)**2*size**(layers-2)
        spans = []
        for a0 in range(2):
            first = data[mode,False,a0,0,0]
            def invoice(turn, claim):
                windows = 1+turn
                count = 2*layers-2*windows
                return (full**2//2 + windows*(full**2-rank)
                        +count*(rank-(size-64+data[mode,False,a0,claim,0])))
            for turn in (0,1):
                change = invoice(turn,1)-invoice(turn,0)
                need(change==(2*layers-2*(1+turn))*first, "all omissions in the invoice")
            spans.append(F(change,64*(2*layers-4)))
        need(tuple(spans)==gains[mode,False], "full normalized charge")
        weights = tuple(2*x/sum(spans) for x in spans)
        residual = F(1,3)-F(3,2)*(weights[0]+49*weights[1])/225
        coefficients[mode]=weights
        print("Paid turn", mode, "counts", [data[mode,False,j,0,0] for j in range(2)],
              "gain", list(map(str,spans)), "weights", list(map(str,weights)),
              "Einstein residual", str(residual), flush=True)
    need(coefficients["shared"]==(F(20,19),F(18,19)) and
         coefficients["opposite"]==(F(16,17),F(18,17)), "two asymmetries")
    return {key:gains[key,False] for key in names}


def timed_rotation(gains):
    """Full matrix of the compressed transfer on three rotating places.
    Enumerate every held word B in the active format and every admitted
    input AND output A over B. Off-diagonal terms are not removed by hand.
    Never instantiate the inactive bulk, which contributes by its rank.
    The third transfer here is one block, not the length of the field word.
    """
    from fractions import Fraction as Q
    # Occupied H,K,S,b, arm and rotated mark. Group the two directions
    # independently so a fixed second word gives at most a 4-by-4 block.
    width = 64
    h,k,s,b,arm,tag = 1,2,4,8,16,32
    ids = np.arange(width)
    w = np.arange(width**3,dtype=np.int32)
    B0,B1,B2 = w % width, (w//width) % width, w//(width**2)
    theta = z/(1-z)
    lam = theta/4  # the explicit test has a single label bit
    eye = np.eye(width)
    def gate(p):
        need(np.array_equal(np.sort(p),ids), "local bijection on occupied bits")
        return eye[p].T

    def laws(mode):
        first = (B0&s)==0
        if mode=="own":
            second = (B1&b)==0
        elif mode=="mirror":
            second = ((B1&s)==0)==((B1&h)==0)
        else:
            second = ((B1&s)!=0)==(mode=="opposite")
        return [(B0^(h*i),B1^(k*j)) for i,j in tuples((0,1),repeat=2)], first, second

    def build(t):
        H, J = np.zeros((width,width),complex),np.zeros((width,width),complex)
        for col in ids:
            other = col^tag
            phi = -math.acos(math.sqrt(1-t)) if col&arm else math.acos(math.sqrt(t))
            ang = -1/(4*math.sqrt(t*(1-t)))
            si,co = math.sin(phi/2),math.cos(phi/2)
            H[col,col],H[other,col] = co,1j*si
            J[col,col],J[other,col] = -ang*si,1j*ang*co
        close(product(H.conj().T,H),eye,"orthogonal readout of the same label")
        close(product(J.conj().T,H)+product(H.conj().T,J),0,"derivative of both ends")
        return H,J

    # Enumerate admissible pairs of columns within each block once.
    # Store just the indices at which the unrotated middle edge is nonzero.
    support={}
    for mode in gains:
        if mode=="literal":
            pairs= [(B0,B1)]
            flags= [np.ones(len(w),bool)]
        else:
            pairs,first,second=laws(mode)
            flags=[np.ones(len(w),bool),second,first,first&second]
        R=sum(int(f.sum()) for f in flags)
        m=width if mode=="literal" else width+width//2
        need(R==m*m*width,"all active columns")
        for alpha in (0,1):
            rows=[]
            middle=ids^(alpha*b*((ids&k)!=0))
            for i,(c0,c1) in enumerate(pairs):
                for j,(d0,d1) in enumerate(pairs):
                    at=np.flatnonzero(flags[i]&flags[j]&(B2==middle[c1]))
                    rows.append((i==j,c0[at],d0[at],d1[at],B2[at]))
            support[mode,alpha]=R,rows

    for t in (.25,.5,.75):
        V,dV=build(t)
        def value(y):
            return 2*math.log1p(2*lam*(1+y)+lam**2*(1-y)**2)
        def rate(y):
            return theta*(1-lam*(1-y))/(1+2*lam*(1+y)+lam**2*(1-y)**2)
        for alpha in (0,1):
            a0=ids^(alpha*s*((ids&h)!=0))
            a1=ids^(alpha*b*((ids&k)!=0))
            left,dleft=product(gate(a0),V),product(gate(a0),dV)
            for change in tuples((0,1),repeat=2):
                a2=a0[a1]^(b*np.where((ids&arm)!=0,change[1],change[0]))
                right,dright=product(V.conj().T,gate(a2)),product(dV.conj().T,gate(a2))
                for mode,units in gains.items():
                    R,rows=support[mode,alpha]
                    saved,derivative,closed=0.,0.,0
                    for diag,c0,d0,d1,v in rows:
                        T=left[d1,c0]*right[d0,v]
                        dT=dleft[d1,c0]*right[d0,v]+left[d1,c0]*dright[d0,v]
                        if not diag:
                            need(not np.any(T) and not np.any(dT),"off-diagonal transmission")
                            continue
                        ok=np.abs(T)**2
                        d=2*(T.conjugate()*dT).real
                        saved+=np.log1p(theta*ok).sum()
                        derivative+=(theta*d/(1+theta*ok)).sum()
                        closed+=int(np.count_nonzero(ok))
                    count=[16*units[alpha]*(1-swapped) for swapped in change]
                    need(closed==4*sum(count),"closed mark pairs and admission multiplicity")
                    target=count[0]*value(t)+count[1]*value(1-t)
                    slope=count[0]*rate(t)-count[1]*rate(1-t)
                    close(saved/theta,target/theta,"absolute price on admitted columns",3.e-11)
                    close(derivative/theta,slope/theta,"derivative with two masked contacts",3.e-11)
                    need(6*lam*max(count)<1, "integer margin in the three-place check")
    # k need only satisfy the actual integer budget. A partial bijection
    # in each of two places multiplies the original bound by at most four.
    for size in (1,2,32,2**128):
        y=Q(1,2**20-1)/(4*size**2)
        need(0 < 6*y*4*size**2 < Q(1,4),"integer margin for both orientations")
    print("Active cuts, smooth prices and derivatives",
          {mode:support[mode,0][0] for mode in gains},flush=True)


def receipt_slots(gains):
    """All four-position classical blocks before tag contraction. The
    first two steps are the actual A and B. The third is the accumulated
    prefix to the last L. The final step records the correction. This
    is a short control, never used for the length of the issued word.
    """
    from fractions import Fraction as Q
    b,h,k,s = 1,2,4,8
    v=16
    words = np.arange(v**4, dtype=np.int32)
    held = tuple((words >> (4*r)) % v for r in range(4))
    slots = (0,2,3)
    masks = {}
    for label in gains:
        if label == "literal":
            masks[label]=np.zeros(v,bool)
        elif label == "own":
            masks[label]=(np.arange(v)&b)==0
        elif label == "mirror":
            masks[label]=((np.arange(v)&s)==0)==((np.arange(v)&h)==0)
        else:
            masks[label]=((np.arange(v)&s)!=0)==(label=="opposite")

    counts={}
    for alpha in (0,1):
        ids=np.arange(v)
        A=ids^(alpha*s*((ids&h)!=0))
        B=ids^(alpha*b*((ids&k)!=0))
        need(np.array_equal(A[B],B[A]),"commuting elementary steps")
        # A pass at both ends requires all local arm labels to agree.
        # If the held list has different arms this is impossible, even
        # when H or K differs. Such columns still contribute to the rank.
        for j in slots:
            options=[]
            for flags in range(4):
                ys=list(held)
                if flags&1:
                    ys[j]=ys[j]^h
                if flags&2:
                    ys[1]=ys[1]^k
                options.append(ys)
            for correction in (0,1):
                closing=[]
                for r,xs in enumerate(options):
                    us=[xs[3]^(correction*b), A[xs[0]], B[xs[1]], A[B[xs[2]]]]
                    for t,ys in enumerate(options):
                        hot=np.flatnonzero(np.logical_and.reduce([a==c for a,c in zip(us,ys)]))
                        if r!=t or correction:
                            need(len(hot)==0, "no off-diagonal transmission in any service block")
                        else:
                            closing.append((r,hot))
                if correction:
                    continue
                for name,g in gains.items():
                    total=0
                    for r,ix in closing:
                        ok=np.ones(len(ix),bool)
                        if r&1:
                            ok &= ((held[j][ix]&s)==0) & (name!="literal")
                        if r&2:
                            ok &= masks[name][held[1][ix]]
                        total+=int(ok.sum())
                    need(total==v*g[alpha if j!=2 else 0],"full contact gain on the selected arm")
                    counts[name,alpha,j]=total
    # Include all inconsistent arm words, before any requirement of closure.
    # For each arm pattern, a local extra gives a full half of all partners.
    for jp,jm in tuples(slots,repeat=2):
        rank=sum(prod(v+(v//2 if i==1 or i==(jp,jm)[r] else 0)
                      for i,r in enumerate(arms)) for arms in tuples((0,1),repeat=4))
        need(rank==(2*v)**4*(Q(9,4) if jp==jm else Q(75,32)),
             "all address patterns at both placements")
    print("Two readings, full ranks for repeated and distinct slots",
          9*(2*v)**4//4,75*(2*v)**4//32,
          "shared ruler 15", [counts["shared",1,j] for j in slots],flush=True)


def active_excess():
    """All four tag compressions including the two mixed blocks. One
    occupied pair at each real place, both invalid names kept. Verify
    the formula independently using coherent cuts on the full pair of
    lists, and direct contraction of complex source and target spaces.
    """
    from fractions import Fraction as Q

    def pairblocks(l, a, c, d):
        # The four symbols stand for AA, AB, BA, BB. Only AB / BA rotate.
        v=4**l
        ids=np.arange(v)
        shift=4*(ids%(v//4))+(ids//(v//4))
        inv=np.argsort(np.concatenate([shift+v*j for j in ids]))
        V=np.eye(4,dtype=np.int64)*d
        V[1:3,1:3]=np.array([[a,-c],[c,a]])
        V2=np.zeros_like(V)
        V2[1:3,1:3]=np.array([[-c,-a],[a,-c]]) # 2 dV/dphi times d
        E=np.zeros((v*v,v),dtype=np.int64)
        Z=np.zeros_like(E)
        E0=np.zeros_like(E)
        for x in ids:
            E0[(v+1)*x,x]=d*d
            for i,j in tuples(range(4),repeat=2):
                k=x%4
                dst=x-k+i+v*(x-k+j)
                E[dst,x]=V[i,k]*V[j,k]
                Z[dst,x]=V2[i,k]*V[j,k]+V[i,k]*V2[j,k]
        zero=Z*0
        need(np.array_equal(E.T@E,np.eye(v,dtype=np.int64)*d**4),
             "all old active pairs, including AA and BB")
        need(not np.any(E.T@Z+Z.T@E),"moving projection has constant rank")
        # A real interrupted pass on an old classical name.
        x,y=(1+v),2*(1+v)
        need(Q(int(E[x]@E[y]),d**4)==2*Q(a*c,d*d)**2,
             "retention obstruction at a nontrivial negative read")
        blocks={}
        for src,dst in tuples((0,1),repeat=2):
            U,W=(E0,E)[src],(E0,E)[dst]
            dU,dW=(zero,Z)[src],(zero,Z)[dst]
            T=W.T@U[inv]
            T2=dW.T@U[inv]+W.T@dU[inv]
            predicted=np.zeros_like(T)
            tangent=np.zeros_like(T)
            for b in range(4):
                centre=b*((v-1)//3)
                if not (src or dst) or b in (0,3):
                    predicted[centre,centre]=d**4
                    continue
                for slot in (1,2):
                    k=centre-b+slot
                    row,col=(k if dst else centre),(k if src else centre)
                    predicted[row,col]=V[b,slot]**2*d*d
                    tangent[row,col]=2*V[b,slot]*V2[b,slot]*d*d
            need(np.array_equal(T,predicted) and np.array_equal(T2,tangent),
                 "each column of each mixed tag block and its tangent")
            blocks[dst,src]=(T/d**4,T2/(2*d**4))
        return blocks

    # A literal clock on two lists. Transport fixes 0 and exchanges
    # the other two old first names. Each chosen M is a complex subspace
    # of the six noncoincident basis vectors. It may change at each end.
    rng=np.random.default_rng(31037)
    move=np.eye(9,dtype=complex)[[3*j+b for j in (0,2,1) for b in range(3)]]
    D=np.eye(9,dtype=complex)[:,[0,4,8]]
    off=np.eye(9,dtype=complex)[:,[1,2,3,5,6,7]]
    kappa=z/(1-z)
    def extras(k):
        A=rng.normal(size=(6,k))+1j*rng.normal(size=(6,k))
        return product(off,np.linalg.qr(A)[0])

    def paid(X,B):
        # Remove only zero rows/columns, preserving their rank charge separately.
        cols=np.any(X!=0,axis=0)|np.any(B!=0,axis=0)
        rows=np.any(X!=0,axis=1)|np.any(B!=0,axis=1)
        X,B=X[rows][:,cols],B[rows][:,cols]
        if min(X.shape)==0:
            return 0.,0.,0.
        gram=product(X.conj().T,X)
        y=np.linalg.eigvalsh(gram)
        need(min(y)>-4.e-13 and max(y)<1+4.e-13, "full unitarity interval")
        value=np.log1p(kappa*y).sum()/kappa
        M=gram*kappa+np.eye(len(gram))
        slope=2*np.trace(np.linalg.solve(M,product(X.conj().T,B))).real
        return value, slope, gram.trace().real

    tested=0
    mixed=np.linalg.qr(rng.normal(size=(9,9))+1j*rng.normal(size=(9,9)))[0]
    for l,a,c,d in ((2,4,3,5),(3,4,3,5),(3,3,4,5),(3,1,0,1)):
        blocks=pairblocks(l,a,c,d)
        r=(a*a-c*c)/d**2
        t=r*r
        velocity=-4*r*a*c/d**2
        cases=((0,0),(1,0),(0,2),(1,2),(3,4),(6,6))
        for carrier,(i,j) in tuples((move,mixed),cases):
            left,right=(D,extras(j)),(D,extras(i))
            U={(y,x):product(left[y].conj().T,carrier,right[x])
               for y,x in tuples((0,1),repeat=2)}
            E=U[0,0]
            if carrier is move:
                close(E,np.diag([1,0,0]),"all compulsory returns")
            # Every transmitted and failed column contributes. The ranks
            # at the two ends are (3+i)*4^l and (3+j)*4^l.
            def assemble(kind):
                return np.block([[np.kron(U[y,x],blocks[y,x][kind])
                                  for x in (0,1)] for y in (0,1)])
            full,der,trace=paid(assemble(0),assemble(1))
            X,Y,Z=U[0,1],U[1,0],U[1,1]
            T=np.block([[E,X],[Y,Z]])
            mass=sum(np.vdot(W,W).real for W in (X,Y,Z))
            def copy(up,down):
                return np.block([[E,up*X,down*X],
                                 [up*Y,up*Z,0*Z],[down*Y,0*Z,down*Z]])
            core,_,_=paid(T,0*T)
            mark=copy((1+r)/2,(1-r)/2)
            even,_,_=paid(mark,0*mark)
            control,_,tr0=paid(E,0*E)
            close(trace,4*tr0+(3+t)*mass,"unconditional excess trace")
            close(full,2*core+2*even,"unsubtracted determinant terms")
            coeff=1/(1+kappa)-2*kappa
            need(coeff*(3+t)*mass-2.e-12 <= full-4*control <= (3+t)*mass+2.e-12,
                 "quadratic log saving with a non-isometric baseline")
            if velocity:
                rate=der/velocity
                need(coeff*mass-2.e-12 <= rate <= mass+2.e-12,
                     "slope bounds for noncommuting cuts")
                need((rate>1.e-10)==(i+j!=0),"actual excess instead of a count of angles")
            else:
                close(der,0.,"a sharp read can be stationary at positive excess")
            tested+=1
    # The first derivative of the excess vanishes at W=0 even when
    # the old response has nontrivial singular values and moves.
    beta0=np.array([[.5,0.],[0.,0.]])
    v0=np.array([[.13,0.],[0.,0.]])
    vx=np.array([[.13,.3],[-.7,.5]])
    base,s0,_=paid(beta0,v0)
    same,s1,_=paid(beta0,vx)
    close(base,same,"unchanged response at the point")
    close(s0,s1,"every first variation, including mixed directions")
    need(abs(s1)>.1,"the retained equation has not disappeared")
    print("Excess and full determinant, complex cuts, mixed blocks and endpoint",
          tested,flush=True)


def single_receipt():
    """A single negative answer for an ENTIRE occupied list.
    The extra partner flips one retained bit. No individual verification
    is replaced by equality of a coarse record. A unitary list and
    its inverse carry both true and false claims through the full turn.
    """
    from fractions import Fraction as Q
    # The three old R,T,V controls are freely filled, never set to constants.
    # These are free factors in the service or restored old word.
    b,h,k,s,r,zz,t,v = [1<<i for i in range(8)]
    old = np.arange(256)
    eye = np.eye(len(old),dtype=np.int64)
    limits = {}
    for alpha in (0,1):
        H,S,R,T,V = [(old&m)!=0 for m in (h,s,r,t,v)]
        pulsed = H & bool(alpha)
        choices = {
            "service":np.ones(len(old),bool),
            "absorbed":np.zeros(len(old),bool),
            "neutral":(~S) | ((~R) & (~T) & (~(H&V))),
            "direct":(~S) | ((~R) & (~T) & (~pulsed)),
            "reverse":(~S) | ((~R) & (~T) & (pulsed==H)),
        }
        for name,free in choices.items():
            dest = old ^ np.where(free,k,b)
            need(np.array_equal(dest[dest],old) and np.all(dest!=old),
                 "one symmetric negative partner at every name")
            P = eye + eye[dest]
            need(np.all(P.sum(axis=0)==2) and np.all(P.sum(axis=1)==2),
                 "same first-open mass conditional on EITHER name")
            x,y = np.nonzero(P)
            verdict = (x!=y).astype(int)
            need(np.array_equal(np.where(verdict,dest[x],x),y) and
                 np.array_equal(np.where(verdict,dest[y],y),x),
                 "one truthful global verdict with both decoders")
            need(np.unique(2*x+verdict).size==len(x) and
                 np.unique(2*y+verdict).size==len(y),
                 "no hidden index for the negative reply")
            need(np.all(((x^y)&zz)==0),"every old version witness preserved")
            # A second independent occurrence in the same list breaks
            # the decoder even with exactly the same physical switches.
            edge = int(dest[0])
            concat = {(0,edge),(edge,0),(edge,edge)}
            need(len(concat)==3 and all(u!=(0,0) for u in concat),
                 "three different passing partners of a single word")
            gram = P @ P.T
            need(np.array_equal(gram,2*P),"overlap for a matching of size two")
            limits[name,alpha] = Q(2*int(free.sum()),len(old))
            for base,q0,q1,select,wrong in tuples((0,1),repeat=5):
                gates,change = service_word(alpha,base,q0,q1,select,wrong)
                full = [g[old%64]+(old//64)*64 for g in gates]
                n_yes = 0 if wrong else (int(free.sum()) if not change else 0)
                n_always = 0 if wrong else int((~free).sum())
                expected = 2*(n_yes+n_always)
                for route in (full,[np.argsort(g) for g in full[::-1]]):
                    move = old
                    for g in route:
                        move = g[move]
                    direct = int(np.sum(P*P[move]))
                    need(direct==int(gram[old,move].sum())==expected,
                         "complete turn, support shared by adjacent admissions")
                    need(direct>=int(np.sum(old==move)), "literal returns included")
                    if not wrong and change:
                        need(Q(2*len(old)-direct,len(old))==limits[name,alpha],
                             "measured gain from a real change of b")
                    if wrong:
                        need(not direct,"no false acceptance of a wrong version")
    pairs = {k:tuple(limits[k,a] for a in (0,1)) for k in choices}
    need(pairs=={"service":(2,2),"absorbed":(0,0),"neutral":(Q(19,16),Q(19,16)),
                 "direct":(Q(5,4),Q(9,8)),"reverse":(Q(9,8),Q(5,4))},
         "equal total gain, unequal sources, both endpoints")
    print("Whole-list verdict, both arms, 256 old names",
          {k:tuple(map(str,p)) for k,p in pairs.items()},flush=True)

    # Three actual sites, one legal early exception, arbitrary arm
    # and both values of the old direction marker. There is no freedom
    # to delete an off-diagonal part of the compressed transition.
    b,k,arm,mark=1,2,4,8
    width=16
    idx=np.arange(width)
    held=np.arange(width**3,dtype=np.int32)
    h0,h1,h2=held%width,(held//width)%width,held//width**2
    theta=z/(1-z)
    scal=theta/4
    def f(u):
        return 2*math.log1p(2*scal*(1+u)+scal**2*(1-u)**2)
    def df(u):
        return theta*(1-scal*(1-u))/(1+2*scal*(1+u)+scal**2*(1-u)**2)
    total=0
    for tau in (.25,.5,.75):
        # Pin the two questions before seeing a correction.
        V=np.zeros((width,width),complex)
        dV=np.zeros_like(V)
        for x in idx:
            angle = -math.acos(math.sqrt(1-tau)) if x&arm else math.acos(math.sqrt(tau))
            dangle = -1/(4*math.sqrt(tau*(1-tau)))
            co,si=math.cos(angle/2),math.sin(angle/2)
            V[x,x],V[x^mark,x]=co,1j*si
            dV[x,x],dV[x^mark,x]=-si*dangle,1j*co*dangle
        close(product(V.conj().T,V),np.eye(width),"same occupied tag basis")
        for a,cp,cm in tuples((0,1),repeat=3):
            route1=idx^(a*((idx&k)>0)*b)
            route2=idx
            route3=route1^(b*np.where((idx&arm)!=0,cm,cp))
            start=V[np.argsort(route1)]
            ds=dV[np.argsort(route1)]
            finish=V.conj().T[:,route3]
            du=dV.conj().T[:,route3]
            for bit in (k,b):
                # For every held list, retain BOTH input and output partners.
                U=np.empty((held.size,2,2),complex)
                H=np.empty_like(U)
                for j,i in tuples((0,1),repeat=2):
                    x,y=h0^(i*bit),h0^(j*bit)
                    value,delta = start[h1,x],ds[h1,x]
                    end,dend = finish[y,h2],du[y,h2]
                    U[:,j,i] = value*end*(h2==route2[h1])
                    H[:,j,i] = (value*dend+delta*end)*(h2==route2[h1])
                gram=U.conj().swapaxes(1,2)@U
                dgram=H.conj().swapaxes(1,2)@U+U.conj().swapaxes(1,2)@H
                # Entire compressed operator incl. both off-diagonal entries.
                ev=np.linalg.eigvalsh(gram)
                need(np.min(ev)>-1e-12 and np.max(ev)<1+1e-12,"full contraction")
                saved=np.log1p(theta*ev).sum()
                deriv=np.trace(np.linalg.solve(np.eye(2)+theta*gram,dgram),
                               axis1=1,axis2=2).sum().real
                counts=[8*(1-c if bit==k else 1) for c in (cp,cm)]
                need(np.count_nonzero(ev>1.e-12)==4*sum(counts),
                     "active axes include the distinct old correction")
                close(saved/theta,(counts[0]*f(tau)+counts[1]*f(1-tau))/theta,
                      "one-bit marked determinant",3.e-11)
                close(deriv,(counts[0]*df(tau)-counts[1]*df(1-tau))/theta,
                      "same one-bit angular derivative",3.e-11)
                # Reversing the physical word transposes all of these blocks.
                back=U@U.conj().swapaxes(1,2)
                close(np.linalg.eigvalsh(back),ev,"every reversed singular value")
                if bit==b and cp+cm>0:
                    need(np.count_nonzero(U[:,0,1])>0 and np.count_nonzero(U[:,1,0])>0,
                         "off-diagonal transfers actually occur")
                total+=1
    need(total==48,"complete three-site support")
    print("Whole-list spectrum, rank and turns",2*len(held),total,flush=True)
    return pairs



def fixed_contact():
    """Same question on every pair, same W, same three paid blocks.
    Only their order changes. The first slot is the one immediately
    AFTER the first completed Toffoli operation in each order.
    The old inputs are b, S, a, H, R, V, z (a is the ruler sign).
    The predicates on c and J are evaluated on fixed fibres here.
    Their reversible expansions and format checks are in the proof.
    """
    from fractions import Fraction as Q
    old=np.arange(128,dtype=np.int64)
    b,s,a,h,r,v,z0=[1<<i for i in range(7)]
    alpha=(old&a)!=0
    theta=(old&(r|v))!=0
    partner=old ^ b ^ (s*theta)
    need(np.array_equal(partner[partner],old) and np.all(old!=partner),
         "one common involution on the full slot")
    # The same operator, including its action on discordant pairs.
    P=(old[:,None]==old[None,:]) | (old[:,None]==partner[None,:])
    i,j=np.nonzero(P)
    need(np.array_equal(P,P.T) and np.all(P.sum(axis=0)==2) and
         np.array_equal(np.where(i==j,i,partner[i]),j) and
         np.array_equal(np.where(i==j,j,partner[j]),i),
         "one fixed first admission, both old names on the same single bit")
    overlap=P.astype(int) @ P.T.astype(int)
    need(np.array_equal(overlap,2*P),"exact overlap before and after a transfer")
    def xor(w,cond):
        return old^(w*np.asarray(cond,dtype=np.int64))
    def gate_block(k,c,active):
        tmp=h if k==0 else a
        bit=((old&tmp)!=0)^(k==2)
        Z=xor(s, ((old&b)!=0)&bit)
        F=xor(b, c//4==k//4)
        G=xor(tmp, c%4==k%4)
        corner=(Z,F,Z,G,Z,F,Z,G)
        D=xor(b, ((old&s)!=0)&active)
        return (*corner,D,*corner,D)
    def run(word,x):
        for move in word:
            x=move[x]
        return x
    trials=0
    weights={}
    # The three blocks add [c=k]J_k. The residual branch on a
    # changes b by its genuine active bit; z reacts to a bad version.
    for c in range(16):
        for flags in tuples((0,1),repeat=3):
            blocks=[gate_block(k,c,bool(flags[k])) for k in range(3)]
            for k,block in enumerate(blocks):
                need(np.array_equal(run(block,old),xor(b,(c==k)*flags[k])),
                     "temporary use of b, borrowed sign and S all restored")
                need(all(np.array_equal(g[g],old) for g in block),
                     "an inverse on every occupied sign, not a blank scratch bit")
            for u0,u1,bad in tuples((0,1),repeat=3):
                rest=np.where(alpha,u1,u0)
                change=rest ^ (flags[c] if c<3 else 0)
                expected=old^(b*change)^(z0*bad)
                suffix=(xor(b,rest),xor(z0,bad))
                for sigma in permutations(range(3)):
                    word=tuple(g for k in sigma for g in blocks[k])+suffix
                    k=sigma[0]
                    g=word[0]
                    need(np.array_equal(run(word,old),expected),
                         "all six orders on the very same full input")
                    local=word[1:]+word[:1]
                    shifted=run(local,old)
                    need(np.array_equal(shifted,g[expected[g]]),
                         "rotated word at the same paid slot")
                    need(np.array_equal(run(local[::-1],shifted),old),
                         "actual inverse on all inputs, including refusals")
                    label=(((old&h)!=0),alpha,~alpha)[k]
                    need(np.array_equal(shifted,expected^(s*label*change)),
                         "the real image of the old b changes b and possibly S")
                    common=overlap[old,shifted]
                    first=~P[old,shifted]
                    need(np.array_equal(common,2*(~first)),
                         "all signatures at two neighbouring contacts")
                    for t in (0,1):
                        arm=alpha==t
                        m=int(arm.sum())
                        count=int(common[arm].sum())
                        if bad:
                            need(count==0,"false version cannot survive both contacts")
                        elif not change[arm][0]:
                            need(count==2*m,"a good unchanged answer gives both signatures")
                        else:
                            loss=int(first[arm].sum())
                            value=Q(2*m-count,m)
                            need(value==Q(2*loss,m)==weights.setdefault((k,t),value),
                                 "independent gain from a real correction in each fibre")
                    trials+=1
    # Follow actual prepared histories, with both old signs and all
    # three corrected questions. No flag or timing bit is appended.
    cases=0
    for sigma,c in tuples(permutations(range(3)),range(3)):
        word=tuple(g for k in sigma for g in gate_block(k,c,True))
        local=word[1:]+word[:1]
        chain=[old]
        for g in local[:-1]:
            chain.append(g[chain[-1]])
        def move(tape):
            return [local[i-1][tape[i-1]] for i in range(len(tape))]
        def accepts(x,y):
            return P[x[0],y[0]] & np.all(np.array(x[1:])==np.array(y[1:]),axis=0)
        once=move(chain)
        twice=move(once)
        for initial in (old,partner):
            held=[initial]+chain[1:]
            first=~accepts(once,held)
            second=(~first)&(~accepts(twice,held))
            need(accepts(chain,held).all() and np.all(first^second),
                 "each real correction reaches exactly one of the two exits")
            for t in (0,1):
                arm=alpha==t
                need(Q(2*int(first[arm].sum()),int(arm.sum()))==weights[sigma[0],t],
                     "measured first-exit coefficient, no access to the control at P")
            cases+=len(old)
    pairs={name:tuple(weights[k,t] for t in (0,1))
           for k,name in enumerate(("plain","forward","backward"))}
    need(pairs=={"plain":(1,1),"forward":(Q(3,2),Q(1,2)),"backward":(Q(1,2),Q(3,2))},
         "one and the same raw amplification as the literal device")
    need(trials==6144 and cases==4608,"every order, predicate, spare code and old version")
    print("Fixed P, fixed W, orders, fibre trials, prepared histories",6,trials,cases,
          {k:tuple(map(str,p)) for k,p in pairs.items()},flush=True)
    return pairs



def calibrated_wave(markers, gains, entire, fixed):
    """Exact two-sided finite test of the metric source on a single record.
    The sampling widths are finite witnesses. No near-zero test is used.
    Returning a wrong integer invalidates the identity, including in the
    controls. The only approximate operation generates the six input labels.
    """
    from fractions import Fraction as Q
    from hashlib import sha256
    from mpmath import mp

    n = 8
    frame = n**6
    # Scale and threshold ratio for each preparation. Both clocks are
    # held fixed across ALL connections, polarities and probes of that record.
    witnesses = (
        ("own", int(
             "17de2db17953c8838ba5b546d0631e7d7cd611e85f69005b4423898e5b2e3aeec4f4ae08188502d3cf4fa9e8"
             "78c1a6a11c148313835d013377d86c24592aa1bfc9d87137f6c349e58ceee38902a3609cd77fd90f4099b17d"
             "27a2b1af4e5355db657430252fc9e1a0db5d429c08774fbc177f334405083af91be01465aab333ff284da71d"
             "1277e07106b109743fa57e191d14f124948d4a327a0e7f6627dd8eac4826eb85c551b881168816667f1436cb"
             "133f97c74d498695510592c9026ed341acdc83170cbe1c82d352b884c967036f3011c0447af75ba27bf57c9a"
             "764a836b2d08ddc77fe590a491b75e3db78de95df6b0730e0b672a7f7925cb20a44cf0dbea70cdc8ce7dec99"
             "46d1425e149774ca1231954a0ebe53299254358db446e5a888722f0461128089628140514b3b18a46ca94f09"
             "33b0bfe6c1c01bbe037918eae11ff60844501664442fef2efe8300f1c6d3f7ca75f427e1a0879c930087e50a"
             "3caa01a59808f4947fbf39efd82df46a19ac0351ea8ce6c36c9b139a8d6ad3e3bd41de86139e9f66c2fdd1bf"
             "b144433e6865f94e4aa2bb7c46137304235c0d34c1617c03f57748d64a5d8f4cf080a614488633aacdd47b21"
             "1b69c716be55dd1adcb2681ea4bac53e8e60f924d3bbdd708a3cf704598a8f35679f136a5da4bec187074126"
             "15834b0e96e945b556e6b2714bb7ea3436cdd1b5b8c9072febc8895372fcacea09646e1ce2241f76335dbb98"
             "607e3d0b1d98c213c22d36d025d8e7ccfdfb245224262e17f57ad876a687c3095a3d3784e27219ab6e590f1e"
             "684d33474689ba2bdb9e1bf9a05596e3f8e1a6f5884a6a8bea8fa28d8a63182320e032e43f16cba660eb603a"
             "32ba787ffc57c93162c3727e0fde60eea70787e7e73e22edc554132e4538d3dded302bee8ef0dc6a696ccb99"
             "add76ca79be240d9bd24b9844aeeeac0cc2a823aa56d2878aea9c3f397a4d9d44e8531c153cc4e07459d73e5"
             "39103e4d27b0eb334ecdcb5b1c8a52c85f54ff84568cbbb454fe90bd795bbbf7bc38f3b8daff202581ae77b5"
             "26e7032cc51111df071576e1e654d51ad13bc5330eb0a1fb781aea3f7f46d655ab5024bfa81802165cc33c56"
             "11b5ba43e7d92d984e2fd8aad9e7269d2559417ad1f0f0d6152013100ecc050ab74c2e69ad53adeecfc8f046"
             "f8bf07e66453cba6e22933788a0ab94f0898248bcf8b2f9c91f2906b0ac391f700e99e00c342f78653c1ad99"
             "b737e12b89e0602f5620702278d493196b8b0a813a2db5b457344dadf8c4591539ee800db022728e824554a5"
             "570d58c7e445552af87b763e4bfc5c7ff7f3532c4071f1f3dc282e990f2a67d08b28fd0e85e94bf33e9b05c3"
             "50e427592aa647352ff0970c62962059cbe02dee64f1cdf80fa2f8f5b32fedbabee718a0c8d17a6488c07fc3"
             "09d9f77e27b77d990beb36d0da8df80c25e621cfa3bcee13dec74419c521839a2dd634c9ff00c7d1a14b33af"
             "79a2cd0daf6c8adb644022e89e4de3ade101a20c108ff4b810daa76e5d54abca68bfc3495551f4674276c476"
             "65786b5b580e25d5b72f6d3e8580ae3dd4c713fdce0dbf6df1b9e901968b2d1932307ce6e23dd5a72090ccf3"
             "322fb9fca70fe85be4c061374395d5828109f73bbf105e4f53ae6ef8795aabc15c544c08ac9df5e8e811bb67"
             "400f5cb516afe2abb95577200000",16),
         int(
             "31bc5a981a56feb033a4d63baede4156c8bfd7da6a1e90d396ef86e8e1c8d548366da63b4a2acc6515fd99ae"
             "838e41f3ba7686529796c754a1a086b11a08de0407031dccd31fc4f591cc27aa6a8be194101868bc55c36ff8"
             "dd6970a0cacab8d7858318e2c2bcfb8ee82ec4587a98218cb695cf11aefea431c98b1807e6a4bbba120907b7"
             "e2f43c2eb4accdfe918f68ce3820b37f904c025341b40df35ded522bb17a024280000000",16),
         "0457231b994e8b873d0b995ff25b0646c4dc15c5e9ae55ab002766d3c332d10d"),
        ("shared", int(
             "34219df0b31d8714c2252101ab339c4f10e40eb22d8262184d73b0115261acc4d4e2b849ae1e0f0927d17d08"
             "46f4d5b1987a82083933d4b9fd5396c5367ac4d3cb703fca03b67962b886e568e285772f50c1a6e81e7acb4f"
             "e7031d696e94bd0bfa03a3880a631e35fed4941e325bf67d7542966809d1fb4c3c84788da6d01e66f9f8e310"
             "b9674ac05fd9055783f2a9eec35f7fce3cb874b3cda351c20bfaeabfdbefb2116799cd7f7cb9e42b95c2c7c2"
             "10f074a49f30102568cdefa99fadd63ce8bc1e80170ff6e3352b9fa54556ea78f36770264fab0111319638ad"
             "6b58d476df465fda6b8be3bead3f678798a81c5670438ebf5033dea09156e7495bba961d80f1bc2ea7c4174e"
             "cf95598874cfb6c3cc5c797ce167bda83b6386f933b455878f5916683e01c8e497e8b2b1dfab54d245822d49"
             "4b84962fe7e4b93d034fc7a1c774a32dd0232acb31a41ff25528af664cf0a5a51d32f5c2919e709c6e158e1d"
             "f9a720bc93cc435eee2fe7374c3494d98de6fa9b602d5dc1c83e5f901a9539fb8b2ecf1a3a8a580e86d7aa7d"
             "1e6f8c5faf1243b1ac2c66eb8db39877a66c45dd4009763dbbb2812a2a8dd51a69905d2a616ca9a97d1378c2"
             "ebe53448be0029af2d36a3b625aacf810b9804ea030a7084228ac34e1aceb4dd73e4df8617d07502720d7f31"
             "6799cb8325f563c5c488a27195d170d56185d04e07d099269704c332917ac7a4cea96ed0f1ee592a8398b628"
             "07f1ba3730e0d17d056f917c6602ba47f7d6110d49a7ccec335468c80cf19368fc538ca087d70018a8f542c8"
             "73010948893ba2dc85ed4942f93d137464d71667e688187994c660a09445f0c4a4bda03e4ca07fcecd2f5e75"
             "4b7d825f924fff131b2fbf408a4468bb031593b20ad0ae1957ebfea1adfae3e771466171a7713a230a715f48"
             "4830105a3f50f54a719d8b9c205e987725ba7451a3f233785848288ad93e9b44ceab9fc5da9429dea53ec619"
             "14aa1f87aacd8e3a047dfece0568dc1a9d906ace9a107fe45ad4e611e075e00283e135b6042be5bf94c210f3"
             "8dc38b614855c919c9b043141c950cd3bc5a289dcf5dddde84ece8318484bed1168c667251a6aa9483f94335"
             "abbc05fc3b2948c3c9fa4a5ca4bb6ed625d7d3b37d4da4649a3eaa0486d822be569d7d41d3930274bb57d80b"
             "2ab784c77553d55c56314f927036ef8071ba54f94ab277d6250ec2e87968cdc5993e2615886bf6f3ebe91719"
             "477b7a94c10590e14e5f016c248c737a6158dfb4ca6f0e41e6bbda3b814de9c2366070fa41ee13651ede851c"
             "1ddd20366b7905dc38b10d5e7fe2e9a15b6129c5897ac8fecbff2d365dbbc98eb003bc5e814ea062758529eb"
             "7b4cd2a79b04f938cfd06a9d2ae3ae3a3206c8e4d81384b97b0d88e59595133773bed49ab73fb776b1c82ef7"
             "b72b043fe770d4daf1dfe8fe6530e8d2d954ff58d787c8cdf61c61672c0f9c1739772133416715700071042f"
             "c62c89be24173ef0aa88dff537d7eeac5b77e767152e15294e9f3ed66109a166afe1a51edd7b14d5cb65c0a0"
             "c6266d941f668d110ab3715cb55e0e40c08100fd406a9356b276fb0745c149aa235d34d4b34c7d241bfb1521"
             "c5f741d83cca5c0efa9ff489640385bfae596eda5ee04c99dfaa3ec89827dd61a4fe094e1a1ebf4028097a23"
             "eba4a4769d938cfb14ee43f04a9840000",16),
         int(
             "2e506948605f1dcacabdc66f771e46352adaef9bfc173219833023dc059a72f99ae86f812d35ca0077553875"
             "5d99a8150dd3f67eda3d6ccffb3c41d451e99a9581771377045936803f7e4ad130b3fcfe3d7ad71295a9473f"
             "fff1282233b26fa9b86df5a4682f77b8c0dbcfcd88246861103ee0085887b61da71fe1912502da4b477ebfae"
             "c4e979810bd80774f6ab70c1f31c47324edaa9239dcfde79dca29ac1137c465e800000",16),
         "22177bd9b44a5460d2b6bc3a17b05beeb3df4648a919d0fbceccbe6d2fd56673"),
        ("unit", int(
             "13a22c9ffcaea12c5840c7a73866ba8970072aa768f7a14956051bd1371b22cd371fc6ab9d9231d063a19735"
             "a30737a4edd2f5e3e79ea0a96c1ae3984cd7ee95722f2df264e90e450921829912bcfc67be802ef25722611f"
             "f58c9de527af36a24e3b4306d23e00457676345204cff8b1268384ac8ff09636f1bd77ec21f5c0ad18168e36"
             "186e4b5612da1bd8f90c8d40905105860f43031534b0426e60b172a905504810997938f908be7f12ec2b14e1"
             "25bd4818643571665b0e5b6d003872eaf4f3895c2605dbf4474598a6035cde9a00d8d5e8204e8d5c44f6e199"
             "d04609ab6ef55a9a38a6f1252f94125b271323c61b0a294f98d7e0046ef26d02ede2b386e34bf7ec4d1d536f"
             "b9d8160ce16739d6caf97938398cbf679f0cb1b590f01269ee235963200feae1283fa73b38ceb93615ff4eb5"
             "6ae6b273b54269db5ca4a50fdf2bc4f25f5b06bbf26028500f47472b3dce0ae55d6c552a1869845fd82eff95"
             "7445e84ae309d4d50258ce81057dc2d13094e6b244b8ee29d612381c8f4dacd3e18ef8a225e8a759ca06913a"
             "535aa355e98c20892c988af093c8f02e04f733e979b4835ee582fa8f7b19981e3c7fe4544c6894da5b57e0aa"
             "a00c744a24d964b8720aa6b90496bc447c6f0debc7a2182f0b03d77f82f540f066e72d041a2e298427c3b8c9"
             "d8bc8e3651ff7d251c0c9379579bfdb1de9c51ff9748fb1d3a6013fa5df084cb53bf9d48b131ca32874d541b"
             "bd9e3a0927ccedea3f6b47da9eda0f6945cee374ef290892d35e2033b2081af402fae79fc61b1aa274d8da4b"
             "02988bba35175ffe6850e725f426c1105768578477b5691adb05b4eb737a1883fa63e2b04a124c3ef9899597"
             "ca0773c06f27063928754ee480d2a75c0095678df2676a0ad812ab92bcee991baaa37b91c0a07687a638235c"
             "f00a1306c297ae7534335e1308f75cc8b629fb00e3bd1056012d6f45be28d05e32fa04985545e68a9be7cc6a"
             "1134b0ef484f67ddae3cdeee378c442013f171e981f71ddc5cc1592cb964e209e7334d907900116aed3636af"
             "0bb33838e110c36b5a84a33ae07548a8f307d03cbf928fd2e221d395a25bb636c8771bfea3eb801765f213f4"
             "b496349ab3915e4bcbcd125f62894ef7c9970a2d181b0c1a315f3f64c6f082c01c98d985966efd1ff8f7fb52"
             "078c3bf22e48dedb34fe006d37d1a331326c3790bb2462e3d3f66b5e66a0927206efe66d5d82694fd3bb301d"
             "9b1172c03b7a2e476b0335685e332e76930e6a38fe69e3361370d78c74a40caf3b0d98d2157bdcee3a2a40d7"
             "f9c681c090a3847a661ee51b97bd6c8abd02f85df41a2830a2c1e795e705281d078688d2f47471d1f2910d62"
             "ccd68d793c5a993ca17aec2dba7363bb218b3d0666eedaaaa246f9b0353bf84fa39def59a3ae94da48962d97"
             "0251f78c1e207a8a8220b5f319707c1ee973053c0069dcc60d5f2433ed399d170a820a52b512170b9451132b"
             "8388f68e1253a296f1c76a703ce29d3a94b448283d43eecb7fc269635c6624d9b0e15110202ce25098a40206"
             "45801ff9622a4abce59ec5a4bc01c200d70dec707e8958a35d17baf0b7271dbe6b0151df122835d21e95bf6e"
             "ae54dd6cf1960c027753dd48a0bf0a2b3a2c936b7256bb4748ffc5e4fbebd8c8143221ae234698a5dcba588c"
             "5ca63582f7faaaab88c23a3bf1a27b00000",16),
         int(
             "27ca22afa3eb3175bbd54d844cd774614c4723d3dc5bf3e7752ea45e9422eec1c96cb8b6ef2cd117743daf74"
             "28f00619fd8adac428e2d04db4406746917a74a60f209a40432e07a8771623d9c5626409d4bdd75f1ce51f04"
             "c0e06258ccbde91d3c13205f077b8ef6a9c3c00e56d3fef028588b018325d0d5450cc91e3a05a52620f07fd3"
             "fafc0c18e0640740ff18a4540b918b44c9112cb73eb808d265133b574cc61e298b800000",16),
         "97c1d42f26dcb3f53d04a52f2cfa94ef1691c3da809dfa13c9e60e08d69f7dee"),
    )

    def prepare(m, rho):
        def readings(P, r):
            v = (P+r)**2/(16*P*r)
            c = -(r-1/r)/(1-2*v)
            b = v*c
            D = (2*b*(P+1/P+r+1/r)-2*(P*r-1/(P*r))-4*(P-1/P))/(r-1/r)
            _, e, scale = null_rows(P, r, b, c, D)
            required = mp.mpf(rho.numerator)/(512*rho.denominator)
            return e-required, D*scale/2-mp.mpf(1)/1024, (P,1/P,b,n*c,D,2*(r-1)/(r+1))

        with mp.workprec(m.bit_length()+150):
            P, r = mp.findroot(lambda P, r: readings(P,r)[:2],
                               (mp.mpf('1.0367'),mp.mpf('.9648')), maxsteps=25)
            vals = tuple(int(mp.nint(m*t)) for t in readings(P,r)[2])
        return vals

    for source, m, ratio, fingerprint in witnesses:
        x = fixed["forward"][0] if source=="unit" else gains[source][0]*2 / sum(gains[source])
        rho = (2-x)/x
        vals = prepare(m, rho)
        signature = ','.join(map(hex, (n,frame,m,ratio,*vals))).encode('ascii')
        need(sha256(signature).hexdigest() == fingerprint, "exact stored integers")
        p0, pm, b, c, D, k = vals
        need(0 < pm < m < p0 and b > 0 and D > 0 and k < 0 and c > m//2,
             "nonzero scalar field, shift and independent connections")
        need(m % frame == 0 and frame % 1024 == 0, "exact rational frame and vacuum")
        scale = m*ratio
        unit = 32*(2*scale)**4

        @lru_cache(None)
        def old(site):
            i, j = site[2]//2, site[3]//2
            f = (i*i+j*j)*(frame//1024)
            z = [0]*74
            z[0], z[4] = frame//2+f, -frame//2+f
            z[1] = z[5] = z[10] = z[15] = frame
            # Ruler 0 has matter. Ruler 15 must still see the SAME frame
            # and obey its own independent transport and origin equations.
            z[16:21] = [k,D*i,D*j,-D*i,-D*j]
            z[29], z[31], z[36], z[38] = b,-b,b,-b
            z[64] = {1:p0, 0:m, -1:pm}[site[0]//2]
            z[66] = z[67] = c
            vac = m//512
            z[40:45] = [0,vac*i,vac*j,-vac*i,-vac*j]
            z[65] = m
            return tuple(z)

        faces={}
        def issue(group=None):
            return issued_differences(n, old, markers, group, widths=(m,scale),
                                      frame_width=frame, separate=True,
                                      absolute_faces=faces if group is None else None)

        rows = issue()
        need(len(rows) == 74 and all(len(pair)==2 for pair in rows), "all signed probes")
        for idx, pair in enumerate(rows):
            for side, raw in zip((-1,1), pair):
                sign = side*((idx==1)-(idx==5))
                need(all(isinstance(k0, int) for k0 in raw), "integer counts before summation")
                need(8*frame*n**2*raw[0]*rho.denominator == sign*unit*rho.numerator and
                     8*frame*n**2*raw[1] == -sign*unit, "both absolute issued contributions")

        def cost(pair, raw):
            # Divide by h^4 times the signed step 1/frame and by the
            # actual gain. For a zero internal row its step is immaterial.
            return -Q(2*frame*n*n,unit)*(pair[0]*raw[0]+pair[1]*raw[1])/sum(pair)

        print("Exact wave, reference, frame, M bits, R bits, integer digest",
              source,frame,m.bit_length(),ratio.bit_length(),fingerprint,flush=True)
        for label, pair in gains.items():
            u = 2*pair[0]/sum(pair)
            euu = Q(1,4)-u/(4*x)
            broken = set()
            for idx, row in enumerate(rows):
                for side, raw in zip((-1,1), row):
                    d = cost(pair, raw)
                    if d:
                        broken.add((idx,side))
                    need(d == side*((idx==1)-(idx==5))*euu, "finite price and Einstein uu")
            need(broken == (set() if x == u else set(tuples((1,5),(-1,1)))),
                 "stationarity selects a ratio on this record")
            # A second implementation uses two simultaneous orientation
            # offers. Its real derivative compares the two counts directly.
            # The unchanged clocks and labels cancel at the midpoint.
            quantum = 16*(scale//frame)**3
            angles = 0
            for idx,(minus,plus) in enumerate(rows):
                d0,d1 = (p0-m0 for p0,m0 in zip(plus,minus))
                need(d0 % quantum == 0 and d1 % quantum == 0,
                     "the common determinant step in BOTH arms")
                sep = pair[0]*d0+pair[1]*d1
                need((4*sep/quantum).denominator == 1, "quarter step after the two contacts")
                pitch = frame if idx<16 else m
                copies = pitch//frame
                need(copies*frame == pitch, "exact repeated address scale")
                exact = -sep*Q(copies*frame*n*n,unit)/sum(pair)
                need(exact == ((idx==1)-(idx==5))*euu, "actual measured derivative")
                angles += (sep == 0)
            need(angles==(74 if x==u else 72), "all independent movable controls")
            # A single shifted contact. Even a nonzero field contribution
            # magnified to its worst allowed determinant cannot hide it.
            # At row 66 the actual changes in each sector are zero here.
            need(all(not any(row) for row in rows[66]), "no field change in either sector")
            # Old placements at 0 and after restoration have exactly the
            # unchanged counts. Moving one placement to 2 gives a
            # noncancellable extra on every active address of ruler 15.
            jump=pair[0]-pair[1]
            if jump:
                need(7*abs(jump) - max(pair)*Q(2,8) >= Q(1,8),
                     "the angular probe rejects an otherwise exact field root")
            print("Finite field comparisons",source,label,str(u),148-len(broken),
                  "of 148 zero, angles",angles,"of 74, signed density",str(euu),flush=True)

        # A single bit for a whole list. The measured coefficients now
        # have a sixteenth, not a quarter, as the common unit. Test
        # the actually unnormalised comparisons before dividing by gain.
        for label, pair in entire.items():
            total=sum(pair)
            euu=Q(1,4)-pair[0]/(2*total*x) if total else None
            sign_hits=angles=0
            for j,(minus,plus) in enumerate(rows):
                proj=lambda r:pair[0]*r[0]+pair[1]*r[1]
                for side,raw in ((-1,minus),(1,plus)):
                    amount=proj(raw)
                    sign_hits+=not amount
                    if total:
                        need(cost(pair,raw)==side*((j==1)-(j==5))*euu,
                             "whole-name signed metric equation")
                    else:
                        need(not amount,"the field disappears before division by zero")
                d=proj(plus)-proj(minus)
                need((16*d/quantum).denominator==1, "one global verdict, new integer step")
                angles+=not d
                if total:
                    pitch=frame if j<16 else m
                    copies=pitch//frame
                    value=-d*Q(copies*frame*n*n,unit)/total
                    need(value==((j==1)-(j==5))*euu,
                         "one global verdict, actual angular derivative")
                else:
                    need(not d,"vanishing raw derivative in every orientation")
            need((sign_hits,angles)==((148,74) if not euu else (144,72)),
                 "all exact field records under the stricter rule")
            print("Whole-list field",source,label,sign_hits,angles,
                  "density" if total else "no division",str(euu) if total else "gain zero",flush=True)
        need(sum(entire["neutral"])==sum(entire["direct"])==sum(entire["reverse"]),
             "a single field unit in all three tests")


        # Do not subtract the centre before comparing the three orders.
        # There are 12 oriented axis pairs, four choices of signs
        # and four complete starting faces meeting the varied vertex.
        keys=set()
        for r0,t0 in scene.old.ordered:
            for s0,u0,i0,j0 in tuples((-1,1),(-1,1),(0,1),(0,1)):
                y=move(move((0,)*4,r0,-2*s0*i0),t0,-2*u0*j0)
                keys.add((y,r0,s0,t0,u0))
        need(len(keys)==192 and set(faces)=={k+(a0,) for k in keys for a0 in (0,1)},
             "the complete unvaried support in both rulers")
        need(all(val==0 for val in faces.values()),
             "every individual rounded central determinant sum vanishes")
        L=16*scale
        # Include both changed and both unchanged missing places.
        # The common q old repetitions and D2 physical paths may be
        # restored by multiplication, never by a conditional average.
        eligible=len(keys)*4*9*(4*L)**4
        corrected=[]
        for a0 in (0,1):
            signed=sum(faces[k+(a0,)] for k in keys)*2*(2*scale//frame)**3
            corrected.append(len(keys)*(2*488+2*192)*L**4-signed)
        need(0<corrected[0]==corrected[1]<eligible,"actual equal correction masses")
        def closures(pair,r0,r1):
            return 4*eligible-pair[0]*(corrected[0]-r0)-pair[1]*(corrected[1]-r1)
        at_centre={closures(pair,0,0) for pair in fixed.values()}
        need(len(at_centre)==1,"same full unvaried double-pass count")
        J=at_centre.pop()
        need(J.denominator==1 and J>2*eligible-sum(corrected),
             "same positive excess at unit gain")
        print("Unsubtracted central faces",source,len(faces),
              "one closure count per q D2",sha256(hex(int(J)).encode("ascii")).hexdigest(),
              flush=True)
        responses={}
        for label,pair in fixed.items():
            need(sum(pair)==2,"fixed absolute gain of the original programme")
            euu=Q(1,4)-pair[0]/(4*x)
            signed_hits=angular_hits=0
            for j,(lo,hi) in enumerate(rows):
                left,right=closures(pair,*lo),closures(pair,*hi)
                need(left+right==2*J and 0<min(left,right)<=max(left,right)<=4*eligible,
                     "same total angular multiplicity at the midpoint")
                for side,value,raw in ((-1,left,lo),(1,right,hi)):
                    amount=value-J
                    need(value.denominator==1 and amount==pair[0]*raw[0]+pair[1]*raw[1],
                         "integer change at fixed P from the absolute counts")
                    density=-Q(frame*n*n,unit)*amount
                    need(density==side*((j==1)-(j==5))*euu,
                         "every comparison after the paid reordering")
                    signed_hits+=not amount
                diff=right-left
                copies=(frame if j<16 else m)//frame
                need((2*diff/quantum).denominator==1 and
                     -Q(copies*frame*n*n,2*unit)*diff==((j==1)-(j==5))*euu,
                     "each independent angular derivative at the same spectrum")
                angular_hits+=not diff
            need((signed_hits,angular_hits)==((148,74) if not euu else (144,72)),
                 "fixed P, identical absolute price, distinct covectors")
            responses[label]=euu
            print("Fixed P field",source,label,signed_hits,angular_hits,"density",str(euu),flush=True)
        need(len(set(responses.values()))==3 and
             responses["forward"]-responses["plain"]==-Q(1,8)/x and
             responses["backward"]-responses["plain"]==Q(1,8)/x,
             "the joint reordering and field probe separates the sources")


        if source == "own":
            # A second actual node along v. Common plaquettes must be
            # processed only once. Neither sign is the sum of two runs.
            for turn in (-1,1):
                left, right = [0]*74, [0]*74
                left[1], right[1] = 1, turn
                raw = issue({(0,0,0,0):left, (0,2,0,0):right})
                need(8*frame*n*n*raw[0] == (1+turn)*unit and raw[0] == -raw[1],
                     "two overlapping stencils, joint thresholds")
                for pair in gains.values():
                    u = 2*pair[0]/sum(pair)
                    need(cost(pair,raw)==(1+turn)*(1-u)/4, "additivity on one column")
                print("Joint neighbouring v probes",turn,"shared price density",
                      str(cost(gains["shared"],raw)), flush=True)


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
    @lru_cache(None)
    def read(x):
        X,Y = [centre[i-1]+Q(x[i],2) for i in (2,3)]
        f=F*(X**2+Y**2)+2*h*h*X*Y
        v=[Q(0)]*74
        v[0],v[4]=Q(1,2)+f,-Q(1,2)+f
        v[1]=v[5]=v[10]=v[15]=Q(1)
        for a,(P,(r,b,c)) in enumerate(zip(ratios,pars)):
            theta=closed_rows(P,r,b,c,F)[2]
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
            if vac:
                need(max(abs(v+target) for v in result[1]) < Q(1,n**2)
                     and max(abs(v-target) for v in result[5]) < Q(1,n**2),
                     "same geometry after removal of the two sources")
            else:
                need(Q(0) < top <= Q(2,n**4), "genuine small nonzero physical differences")
                actual = float(top)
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


def verdict_probes():
    markers = literal_retention()
    actual_orders()
    paid_local_program()
    coherent_seam()
    complementary_questions()
    field_arms(markers)
    unscaled_angles(markers)
    memory_gain()
    repeated_header()
    first_receipts()
    delta = actual_birth()
    exact_wave(markers)
    separated_scales(markers)
    exact_matter_counts(markers)
    registered_gains = admission_contacts()
    timed_rotation(registered_gains)
    receipt_slots(registered_gains)
    active_excess()
    whole_gains = single_receipt()
    fixed = fixed_contact()
    calibrated_wave(markers, registered_gains, whole_gains, fixed)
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
