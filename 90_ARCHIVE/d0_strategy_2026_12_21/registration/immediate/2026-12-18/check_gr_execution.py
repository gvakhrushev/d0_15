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


def early_rule(length, name):
    """Truth table on recorded local coincidences, including failures."""
    def pick(u):
        k = sum(u)
        if name == "joint":
            return k == length
        if name == "any":
            return k >= 1
        if name == "middle":
            return k >= (length+1)//2
        if name == "odd":
            return k % 2
        if name == "head":
            return u[0]
        if name == "triple":
            return sum(u[:3]) >= 2 and all(u[3:])
        if name == "path":
            return any(u[i] and u[i+1] for i in range(3)) and all(u[4:])
        raise ValueError(name)
    return np.array([int(pick(u)) for u in tuples((0, 1), repeat=length)])


def coincidence_vectors(letters, length):
    path = list(tuples((0, 1), repeat=length))
    return (np.array([(letters-1)**(length-sum(x)) for x in path], dtype=object),
            np.array([(-1)**sum(x) for x in path], dtype=object))


def early_coefficients(letters, length, mask):
    w, signs = coincidence_vectors(letters, length)
    old = int(w @ mask)
    parity = int(signs @ mask)
    return old, parity


def early_losses(letters, length, fixed, mask):
    old, parity = early_coefficients(letters, length, mask)
    return old*(letters**length-old) - (fixed-1)*parity**2


def coincidence_power(n):
    """Exact p^n as 1,p coefficients for p^2+p=1."""
    x, y = 1, 0
    for _ in range(n):
        x, y = y, x-y
    return np.array([x,y], dtype=object)


def registered_histories(gates, powers, tagged=None):
    """Every pair of independent lists. The probability calculation
    keeps the unequal masses and counts malformed codes too. The cut
    may also be tested with one readable pre-existing public label.
    """
    length = len(gates)
    alphabet = len(gates[0])
    dim = 2**length
    words = np.array(list(tuples(range(alphabet), repeat=length)))
    weights = np.sum(np.asarray(powers)[words], axis=1)
    moved = np.roll(np.column_stack([g[words[:,i]] for i,g in enumerate(gates)]), 1, axis=1)
    cycles = np.arange(alphabet)
    for g in gates:
        need(np.array_equal(np.sort(g), np.arange(alphabet)), "old word is a permutation")
        need(np.array_equal(np.asarray(powers)[g],powers), "old code cost is preserved")
        cycles = g[cycles]
    need(np.count_nonzero(cycles == np.arange(alphabet)) ==
         np.count_nonzero(np.all(moved == words, axis=1)), "one actual cycle")
    groups = [None] if tagged is None else sorted(set(tagged))
    count, prob = {}, {}
    labels = np.zeros(len(words), dtype=int)
    if tagged is not None:
        for i,u in enumerate(groups):
            all_same = np.all(np.asarray(tagged)[words] == u, axis=1)
            need(np.array_equal(all_same,np.all(np.asarray(tagged)[moved] == u, axis=1)),
                 "a homogeneous old label is retained")
            labels[all_same] = i+1
        groups.append(None)
    for key in groups:
        count[key] = np.zeros((dim,dim),dtype=np.int64)
        prob[key] = np.zeros((dim,dim,2),dtype=object)
    code = 2**np.arange(length-1,-1,-1)
    for i, A in enumerate(words):
        old = (words == A) @ code
        new = (words == moved[i]) @ code
        k = groups[labels[i]-1]
        addr = old*dim+new
        count[k] += np.bincount(addr,minlength=dim**2).reshape(dim,dim)
        for value in range(int(min(weights)),int(max(weights))+1):
            ids = addr[weights == value]
            local = np.bincount(ids,minlength=dim**2).reshape(dim,dim)
            prob[k] += local[:,:,None]*coincidence_power(int(value+weights[i]))
    return count, prob


def registered_transfer():
    """Joint outcome law, with unweighted trace and actual golden births."""
    noop = np.arange(4)
    exchange = np.array([0,2,1,3])
    charges = [2,3,3,4]
    for length in (2,3,4):
        base = [exchange,exchange]+[noop]*(length-2)
        shifted = base[:1]+[noop]+base[2:]
        w, t = coincidence_vectors(4, length)
        sign = np.outer(t,t)
        tabs = [registered_histories(seq,charges) for seq in (base,shifted)]
        for K, (count,prob) in zip((4,2),tabs):
            need(np.array_equal(count[None],np.outer(w,w)+(K-1)*sign),
                 "all consecutive occupancy patterns")
            need(np.array_equal(prob[None].sum(axis=(0,1)), [1,0]),"one unconditioned long branch")
        diff = tabs[0][1][None]-tabs[1][1][None]
        need(np.array_equal(diff,2*sign[:,:,None]*coincidence_power(6*length)),
             "same occupied histories with all unused code formats")
        names = ["joint","any","middle","head","odd"]
        if length >= 3:
            names.append("triple")
        if length >= 4:
            names.append("path")
        gains = {}
        for name in names:
            mask = early_rule(length,name)
            m, mixed = early_coefficients(4,length,mask)
            seen = np.outer(mask,1-mask)
            for K,(count,prob) in zip((4,2),tabs):
                need(early_losses(4,length,K,mask) == int(np.sum(seen*count[None])),
                     "projector spectrum at each local rule")
            change = (seen[:,:,None]*diff).sum(axis=(0,1))
            need(np.array_equal(change,-2*mixed**2*coincidence_power(6*length)),
                 "single absolute P then Q frequency")
            gains[name] = mixed**2
        need(gains["joint"] == gains["any"] == 1 and
             gains["middle"] == math.comb(length-1,(length+1)//2-1)**2 and
             gains["odd"] == 4**(length-1) and not gains["head"],
             "same absolute unscaled response, and a vanishing one")
        print("Recorded pairs",length,"joint law K=4,2",gains,flush=True)
    # Two disjoint old labels each have independently switchable words.
    # E consists of 3 actual golden letters. Within each block the middle
    # two suffixes have equal cost. The rules change only what is visible.
    charges = [3+bin(i).count("1") for i in range(8)]
    flags = np.arange(8)//4
    base = [np.arange(8) for i in range(3)]
    masks = {0:early_rule(3,"joint"),1:early_rule(3,"triple"),None:early_rule(3,"joint")}
    rates = []
    for left,right in tuples((0,1),repeat=2):
        seq = [g.copy() for g in base]
        if left:
            seq[1][1:3] = [2,1]
        if right:
            seq[1][5:7] = [6,5]
        counts,_ = registered_histories(seq,charges,flags)
        value = sum(int(np.sum(counts[k]*np.outer(mask,1-mask))) for k,mask in masks.items())
        rates.append(value)
    need([v-rates[0] for v in rates] == [0,8,2,10],
         "changing the readable data breaks the equal weights, same occupied words")
    print("Earlier access to the designation", [v-rates[0] for v in rates],flush=True)

def registered_law_test():
    """The terminal question is equality of a record. Any one slot
    may have three different names. Verify all alternatives on 3 slots,
    including a binary alphabet where the implication fails.
    """
    number = 3
    words = np.array(list(tuples(range(3),repeat=number)))
    P = (words[None,:,:] == words[:,None,:]) @ (2**np.arange(number-1,-1,-1))
    valid = []
    for w in range(1<<7):
        f = np.array([(w>>i)&1 for i in range(7)]+[1])
        relation = f[P]
        if np.any((relation @ relation > 0) & (relation == 0)):
            continue
        slots = sum(1<<i for i in range(number) if not f[7^(1<<i)])
        need(all(f[i] == int((slots & i) == slots) for i in range(8)),
             "saturated old answers force a coordinate test")
        valid.append(slots)
    need(sorted(valid)==list(range(8)), "all quotient records")
    binary = np.array(list(tuples(range(2),repeat=number)))
    parity = (binary[:,None,:] != binary[None,:,:]).sum(axis=2) % 2
    relation = 1-parity
    need(not np.any((relation @ relation > 0) & (relation == 0)) and relation.sum() > 8,
         "two names cannot replace the real alphabet in this proof")
    f = early_rule(4,"path")
    need(all(np.any(f != f[np.arange(16) ^ (1<<i)]) for i in range(4)) and
         early_coefficients(4,4,f)[1] == 0,"each site essential, but not an equality test")
    # Transitive action of a cyclic shift on the slots does not suffice
    # for general monotone admission. Count independent sets by the last
    # four bits, also across the seam. The distances are 1, 3 and 4.
    index = np.arange(16)
    mix = np.zeros((16,16),dtype=object)
    for old in index:
        for bit in range(2):
            if bit and old & 13:
                continue
            mix[old, (2*old+bit)%16] = 1-2*bit
    need(np.trace(np.linalg.matrix_power(mix,30)) == 0,
         "all 30 cyclic slots can be pivotal, with zero field source")
    print("Exact old equality on three slots",valid,"cyclic loss control",flush=True)


def conjugate_counter(length=3):
    """Compare exact coarser equivalences with the original occupied law.
    Permutations act on both senses b. No slot can change alone unnoticed.
    E is the 4-letter word with two AB/BA pairs, including every refusal.
    """
    # Work with the active AB/BA subalphabet only for the joint sectors,
    # and include the complete 16-letter complement separately below.
    need(length >= 3,"one pair and one triple")
    ids = np.arange(2**length)
    even, odd = 3, 7
    bit = (ids[:,None] >> np.arange(length-1,-1,-1)) & 1
    answers = []
    for change in (0,1):
        U = np.roll(bit,1,axis=1)
        U[:,0] ^= change
        sent = U @ (1<<np.arange(length-1,-1,-1))
        counts = []
        for switch in (0,even,odd):
            # The sector consists of lists with the same readable tag
            # at every site. Toggle only b in the marked positions.
            low = np.minimum(ids,ids ^ switch)
            keep = (low[:,None] == low[None,:])
            need(all(not keep[ids,ids^(1<<k)].any() for k in range(length)),
                 "every one-site substitution is detected")
            need(np.all(np.diag(keep)) and (keep.T == keep).all(),
                 "honest equivalence on the same old support")
            present = int(keep.sum())
            both = int(np.sum(keep & keep[sent]))
            k = int(np.sum(sent==ids))
            ks = int(np.sum(sent==(ids^switch)))
            need(both == (k if not switch else 2*(k+ks)),"true and shifted monodromies")
            counts.append((present, present-both))
        need(counts[1][0] == counts[2][0],"equal paid lengths and active ranks")
        answers.append(counts)
    delta = np.diff(np.asarray(answers),axis=0)[0,:,1]
    need(np.array_equal(delta,[2,8,0]), "a real occupied bit, an even and an odd withheld shift")
    print("Shifted polarity on",length,"occupied places, delta loss",delta.tolist(),flush=True)
    return delta


def early_replay():
    occupied_issue()
    issue_average()
    real_turn()
    two_use_full_cost()
    common_parent_test()
    strict_selection()
    stationary_rotation()
    registered_law_test()
    registered_transfer()
    for n in (3,4,7):
        conjugate_counter(n)
    return whole_pair_result()


def early_full_clock():
    """Measure one true transition and compare at the level of the entire
    growing clock, before any subtraction of two nearly equal prices.
    """
    steady = np.arange(4)
    changed = np.array([0,2,1,3])
    n = 3
    gains = {}
    for read, shift in (("joint",0),("any",0),("middle",0),("head",0),
                        ("joint",3),("joint",7)):
        values = []
        direct = []
        for mode in (0,1):
            word = [changed if mode else steady]+[steady]*(n-1)
            s = complete_birth(word,mode,reading=read,hidden=shift)
            direct.append(open_chronology(s))
            values.append((s['ones'],s['first_loss'],s['collision']))
        full = values[1][0]-values[0][0]
        need((direct[1][0]-direct[0][0],direct[1][1]-direct[0][1])==(full,0),
             "actual open current including all occupied cuts equals the closed current")
        measured = (2*n-2)*(values[1][1]-values[0][1])/p**(6*n)
        close(measured,full,"calibrated current from one old admission",1.e-9)
        close(values[0][2],values[1][2],"one independent preparation")
        gains[read,shift] = full//(2*(2*n-2))
        print("Growing two lists",read,shift,"rank change",full,
              "joint probability",round(values[0][2],12),
              "delta P,Q",round(values[1][1]-values[0][1],12),flush=True)
    need(list(gains.values()) == [1,1,4,0,4,0], "same-clock sources, even and odd polarities")
    return gains


def registered_geometry(slope, extra):
    """Exact expanding solution for a weighted field equation, in the
    same physical units for both scales. In the singular control, one
    scalar is deliberately non-harmonic even on the usual auxiliary section.
    """
    P = scene.P
    def state(points):
        result = np.zeros((len(points),74))
        for i,r in enumerate(points):
            t = 1.21+np.einsum("i,i",P[0],r)
            scale = t**(1/3)
            frame = np.diag([1.,scale,scale,scale]) @ P
            result[i,:16] = frame.reshape(-1)
            for b in (0,1):
                if extra and b:
                    phi, rate = t*t/4,t/2
                else:
                    phi, rate = slope[b]*math.log(t),slope[b]/t
                angles = (1/(3*t)+rate)*scale*P[1:].T
                result[i,16+24*b:40+24*b].reshape(4,6)[:,:3] = angles
                result[i,66+4*b] = 4*rate
                result[i,64+b] = a*math.tanh(phi/4)
        return result
    return state


def registered_field(markers, gains, global_reading):
    """Raw counts first, use the computed full contact factors only once.
    No scalar rescaling is made when testing the other field equation.
    """
    observed = [gains["joint",shift] for shift in (0,3,7)]
    service = service_law()
    rel = provenance_law()
    orbit = vertex_law()
    need(np.array_equal(orbit*4,11*service[2]),"independent true receipt and service limits")
    need(service[3,1]==observed[2] and service[1,0]==service[1,1],
         "a second computation of the equal and missing weights")
    theta = np.array([[1,b] for b in observed]+[list(service[2]),list(rel)])
    kinetic = 2.*theta/theta.sum(axis=1)[:,None]
    close(kinetic,[[1,1],[.4,1.6],[2,0],[4/3,2/3],[2/3,4/3]],
          "physical gains for the occupied comparisons")
    alt = 2.*global_reading/global_reading.sum(axis=1)[:,None]
    close(alt,kinetic[[0,3,4]],"all-sublist distinction, actually measured gains")
    kinetic[[0,3,4]] = alt
    b = np.array([1.,7.])/15
    difference = 1/3-1.5*(kinetic @ (b*b))
    close(difference,[0.,-24/125,8/25,8/75,-8/75],"metric residual at the very same solution")
    print("Full comparison, common Einstein solution, weights",kinetic.tolist(),
          "tau^2 residual",difference.tolist(),flush=True)
    branches = []
    for i in range(len(kinetic)):
        if i==2:
            branches.append((np.array([1/3,0.]),True))
        else:
            v = np.array([1.,7.])
            branches.append((v*math.sqrt(2/(9*(kinetic[i] @ (v*v)))),False))
    for test,(slope,extra) in enumerate(branches):
        curve = registered_geometry(slope,extra)
        errors = []
        for n in (16,32,64):
            old = issued_source(n,curve,markers,split_old=True)
            actual = np.einsum("bi,ijk->bjk",kinetic,old)
            if extra:
                need(not np.any(actual[2,np.r_[40:64,65,70:74]]),
                     "all 29 independent second-field rows disappear before any solution")
                need(np.min(abs(actual[0,65]))>1.,
                     "a true scalar equation would detect the non-harmonic datum")
            error = np.max(abs(actual[test]),axis=1)
            errors.append([error[scene.rows].sum(),error[16:64].sum()])
            mismatch = np.max(abs(actual[:,:16]),axis=(1,2))
            need(min(np.delete(mismatch,test))>.04,"other metric equations must fail")
        ratio = np.array(errors[:-1])/np.array(errors[1:])
        print("Real claims, weighted branch",test,"74 errors",errors,"metric",mismatch.tolist(),flush=True)
        need(np.all(ratio>(3.4,1.7)) and np.all(ratio<(4.6,2.3)), "both types of rows converge")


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


def service_transfer(route, axis, where=(0,2), backwards=False):
    """Sum over every A,B and each route of the service packet.
    At a slot, M[i,j] counts the actual B names compatible with
    both the incoming name i and the next name j. No monodromy
    criterion and no field gains enter this calculation.
    """
    n = len(route[0])
    u = np.arange(n)
    eq = np.eye(n,dtype=np.int64)
    mark = eq.copy()
    if axis:
        need(bin(axis).count("1")==2,"only a relative pair is compared")
        mark[u,u^axis] = 1
        need(np.array_equal(mark,mark.T) and np.all(np.diag(mark)==1) and
             np.array_equal(mark@mark,2*mark),"equivalence on actual occupied pairs")
        for t in range(6):
            need(not mark[u,u^(1<<t)].any(),"a single changed bit never passes")
    table = eq.copy()
    for i in range(len(route)):
        j = (-i) % len(route) if backwards else i
        contact = mark if j in where else eq
        if j in where:
            table = table @ (contact @ contact.T)
        gate = np.argsort(route[(j-1)%len(route)]) if backwards else route[j]
        table = table[:,np.argsort(gate)]
    return int(np.trace(table))


def service_law():
    """Two physical contacts of a single word. The early law has no
    access to the ruler tag and never withholds b, c, z or the version.
    The alternatives have equal rank and the same probability of first
    coincidence on the full alphabet, including every malformed name.
    """
    b, h, k, s, r, z = [1 << i for i in range(6)]
    axes = (0,r|s,r|h,r|k)
    values = {}
    exchanged = {}
    for alpha, base, q0, q1, select, wrong in tuples((0,1),repeat=6):
        route, truth = service_word(alpha,base,q0,q1,select,wrong)
        result = tuple(service_transfer(route,m) for m in axes)
        rev = tuple(service_transfer(route,m,backwards=True) for m in axes)
        need(result==rev,"two directions with no reset")
        key = (alpha,truth,wrong)
        need(values.setdefault(key,result)==result,"all underlying settings of the same verdict")
        for exchange in (False,True):
            arr = ([route[1],route[0]]+route[2:]) if exchange else route
            need(np.array_equal(arr[1][arr[0]],route[1][route[0]]),
                 "the two real controls commute on the entire alphabet")
            data = tuple(service_transfer(arr,m,where=(0,1)) for m in axes)
            need(exchanged.setdefault((key,exchange),data)==data,
                 "all direct costs of the same internal order")
        if wrong:
            need(result==(0,0,0,0),"all old version errors remain excluded")
    letters = 4**6
    n = len(route)
    total = letters**n
    rank = (letters+64)**2*letters**(n-2)
    def entire(row):
        # Mixed formats do not close, homogeneous invalid words have
        # exactly one fixed history for each invalid packet.
        survivors = np.array([s0+(letters-64) for s0 in row],dtype=object)
        active = np.array([total]+[rank]*3,dtype=object)
        return total**2//2+total**2-active+(2*n-2)*(active-survivors)
    answer = []
    for alpha in (0,1):
        low, high = (values[alpha,v,0] for v in (0,1))
        delta = entire(high)-entire(low)
        need(all(x % delta[0] == 0 for x in delta),"exact spectral multiplicity")
        answer.append([int(x//delta[0]) for x in delta])
        print("Occupied service, ruler",15*alpha,"two passes",low,high,
              "whole-clock delta",delta.tolist(),flush=True)
    answer = np.array(answer).T
    need(answer.tolist()==[[1,1],[8,8],[8,4],[8,0]],
         "the early rule is the same for both rulers")
    for v in (0,1):
        need(exchanged[(0,v,0),False]==exchanged[(0,v,0),True],"unchanged first ruler")
    need([exchanged[(1,v,0),q][-1] for v in (0,1) for q in (False,True)] ==
         [512,256,0,256],"changing the order alone changes the current")
    print("Service transfer, true gains",answer.tolist(),flush=True)
    return answer


def issued_partition(second):
    """An early provenance question on fourteen already issued receipts.
    Every other old receipt remains available even at the contact.
    The original full word is delivered at the end in both cases.
    """
    sizes = (2,2,2,4,4) if second else (1,3,3,3,4)
    selected = [u for u in range(32) if bin(u).count("1")%2==0][:14]
    labels = np.arange(3432)
    off = 0
    for n in sizes:
        cells = selected[off:off+n]
        labels[cells] = cells[0]
        off += n
    need(off==14 and len(set(labels))==3423,"a genuine old receipt partition")
    for slot in range(12):
        x = np.arange(3432)
        y = x ^ (1 << slot)
        live = y < 3432
        need(np.all(labels[x[live]] != labels[y[live]]),"each separate receipt bit can be tested")
    return labels,selected


def issued_moment(length, second):
    return (3418 + (3*2**(2*length)+2*4**(2*length)
                     if second else 1+3*3**(2*length)+4**(2*length)))


def provenance_law():
    """The tag is part of the old address. All elementary gates preserve
    its receipt label and the reduced data are themselves autonomous.
    """
    k = 11*13*(11+13)
    old = [issued_partition(m) for m in (False,True)]
    rank = []
    for j,(labels,selected) in enumerate(old):
        sizes = Counter(labels)
        rank.append((len(sizes),sum(x*x for x in sizes.values())))
        # Sum over every A,B in a cycle, using the actual equivalence.
        # The remaining 3418 isolated vertices are exact 1-by-1 blocks.
        a = labels[selected]
        eq = (a[:,None]==a[None,:]).astype(object)
        for ell in (1,2,3,4,8,19,64):
            value = 3418+np.trace(np.linalg.matrix_power(eq@eq.T,ell))
            need(value==issued_moment(ell,j)==sum(x**(2*ell) for x in sizes.values()),
                 "physical trace rather than number of observer labels")
    need(rank==[(3423,3462)]*2 and len(old[0][0])==k,
         "same number of early names, rank, paid memory and one-contact coincidence")
    for ell in (2,3,5,19,64,1024):
        x,y = [issued_moment(ell,m) for m in (False,True)]
        need(0 < y-x and 0 < 2*x-y < 6*9**ell+3420,"unequal nondegenerate leading weights")
        need(2*(2*x-y)*16**ell <= 2*(x+y)*(6*9**ell+3420),"relative error bound")
        if ell in (2,5,64):
            print("Receipt classes length",ell,"joint ranks",rank,
                  "kinetic",2*x/(x+y),2*y/(x+y),flush=True)
    # The largest blocks have sizes four in both and multiplicities 1,2.
    # Check the actual arithmetical limit separately from the finite gains.
    return np.array([sum(n==4 for n in Counter(labels).values()) for labels,_ in old])


def vertex_law():
    """Use only the two external zones of (Kv18) and comparisons of names.
    Independent renamings in B and C and reversal of both lists are allowed.
    No chosen external vertex or subset of vertices defines either rule.
    """
    trips = [(u,i,j,k) for u,m,n in [(0,11,13),(1,13,11)]
             for i,j,k in tuples(range(m),range(n),range(m))]
    need(len(trips)==3432,"all six-edge histories per signed pair")
    def view(ticket,second):
        u,i,j,k = ticket
        if u==0:
            return (u,i,None,k) if i==k else ticket
        if second:
            return u,min(i,k),j,max(i,k)
        return (u,None,j,None) if i==k else ticket
    def partition(addr,which):
        cells = {}
        for i,t in enumerate(addr):
            cells.setdefault(view(t,which),[]).append(i)
        return sorted(tuple(v) for v in cells.values())
    def exchange(t,n,i):
        u,j,m,k = t
        def s(x):
            return i+1 if x==i else i if x==i+1 else x
        return (u,s(j),m,s(k)) if u==n else (u,j,s(m),k)
    partitions = [partition(trips,a) for a in (False,True)]
    for n,L in enumerate([11,13]):
        for i in range(L-1):
            image = [exchange(x,n,i) for x in trips]
            for a,orig in enumerate(partitions):
                need(orig==partition(image,a),"every generator of independent vertex renaming")
    maxima = []
    for a,orig in enumerate(partitions):
        need(orig==partition([(u,k,j,i) for u,i,j,k in trips],a),
             "reversing the receipt preserves the equivalence")
        counts = Counter(map(len,orig))
        need(sum(n*n*w for n,w in counts.items())==6864,
             "identical first ranks of actual comparisons")
        for n in (1,2,3,7,15,62):
            actual = sum(len(cell)**(2*n) for cell in orig)
            target = (11*169**n+858*4**n+1573 if a else 22*169**n+3146)
            need(actual==target,"label covariance does not fix the active moment")
        maxima.append(counts[max(counts)])
        print("Unlabelled exterior, ruler",15*a,"old blocks",sorted(counts.items()),flush=True)
    need(maxima==[22,11],"largest classes count actual weights")
    return np.array(maxima)


def tower_handoff(previous, current):
    """Two canonical embeddings of a real paid issue, incoming and outgoing.
    All columns, including old inactive ports, are tested.
    """
    import scipy.sparse as sp
    def err(a):
        return np.max(np.abs(a.data),initial=0.)
    def unit(n):
        return sp.eye(n,format="csr")
    def step(clock):
        return sp.hstack([clock["S"],clock["R"] @ clock["g"]],format="csr")
    u,U = step(previous),step(current)
    n,N = u.shape[0],U.shape[0]
    p,P = previous["P"],current["P"]
    q,Q = unit(n)-p,unit(N)-P
    I = sp.eye(N,n,format="csr")
    boundary = previous['g'].shape[0]
    # At both ends the actual receipt swap is present. R' restricted
    # to old rows is R J*. The incoming last edge uses J g, not J.
    new = (current["g"].shape[0]-1)//(boundary-1)
    v = np.ones(1)
    while len(v)<new:
        v = np.kron(v,[math.sqrt((math.sqrt(5)-1)/2),
                       (math.sqrt(5)-1)/2])
    J = sp.block_diag((unit(1),sp.kron(unit(boundary-1),sp.csr_matrix(v[:,None]))),format="csr")
    close(err(current["R"] @ J-I @ previous["R"]), 0., "passive inclusion only")
    close(err(current["g"] @ J-J), 0., "two fresh lists have the same distribution")
    paid_J = J @ previous["g"]
    need(err(J-paid_J)>.01,"old exchange cannot be undone silently")
    T = sp.vstack([sp.hstack([I[:-current['g'].shape[0],:-boundary],
                  sp.csr_matrix((N-current['g'].shape[0],boundary))]),
                  sp.hstack([sp.csr_matrix((current['g'].shape[0],n-boundary)),paid_J])],format="csr")
    close(err(T.T @ T-unit(n)),0.,"old inputs remain isometric")
    close(err(U @ T-I @ u),0.,"old outgoing columns are paid")
    close(err(P @ I-I @ p),0.,"literal old cuts")
    close(err(P @ T-T @ p),0.,"incoming old cuts")
    close(err(q @ T.T-q @ I.T),0.,"one delayed space")
    close(err((T-I)[:,:-boundary]),0.,"only open incoming end is moved")
    close(err(T[-current["g"].shape[0]:,-boundary:].T @
              T[-current["g"].shape[0]:,-boundary:]-unit(boundary)),0.,"terminal input only")
    c = q @ u @ p
    C = Q @ U @ P
    d,D = q @ u @ q,Q @ U @ Q
    close(err(C @ T-I @ c),0.,"all outgoing archived amplitudes")
    close(err(C.T @ I-T @ c.T),0.,"all incoming archived amplitudes")
    close(err(C.T @ (C @ T)-T @ (c.T @ c)),0.,"projective old F with the proper input map")
    close(err(C @ (C.T @ I)-I @ (c @ c.T)),0.,"literal projective row Gram")
    close(err(D @ I-I @ d),0.,"shared physical delays")
    close(err(D.T @ I-I @ d.T),0.,"shared physical delays, opposite direction")
    # A literal old final column now goes to a full issue, so this is
    # intentionally NOT the identity checked above.
    wrong = err(C.T @ (C @ I)-I @ (c.T @ c))
    need(wrong>.1,"incoming and outgoing embeddings cannot be identified")
    # All delay coefficients including the direct term.
    close(err(P @ (U @ (P @ T))-I @ (p @ u @ p)),0.,"direct joint continuation")
    v,cursor = C @ T,c
    answer = p @ u @ p
    count = 0
    while err(cursor)>1.e-14:
        old = p @ (u @ cursor)
        close(err(P @ (U @ v)-I @ old),0.,"actual return including arbitrary delays")
        answer += old
        count += 1
        need(count <= previous['ticks'],"finite older delay")
        cursor = d @ cursor
        v = D @ v
    close(err(v),0.,"no hidden delayed continuation")
    close(err(answer.T@answer-p),0.,"unitarity of the earlier return on active inputs")
    close(err(answer@answer.T-p),0.,"unitarity of the earlier return on active outputs")
    print("Physical handoff on",n,N,"delays",count,"mistaken literal input",wrong,flush=True)


def open_chronology(clock):
    """The outgoing complement at an open end. No unphysical column
    is used in the propagation. Open prices and relative prices differ.
    """
    import scipy.sparse as sp
    p0 = (math.sqrt(5)-1)/2
    s = clock["S"]
    cut = clock["P"]
    q = sp.eye(s.shape[0],format="csr")-cut
    width = clock["g"].shape[0]
    init = cut[:-width,:-width]
    c = q @ s @ init
    d = q @ s @ (sp.eye(s.shape[1],format="csr")-init)
    raw = c@c.T
    complete = q-d@d.T
    new = q @ clock['R']
    close(np.max(abs((complete-raw-new@new.T).data),initial=0.),0.,
          "birth discrepancy equals unfilled incoming directions only")
    vals = raw.diagonal()
    need(np.allclose(raw.data,vals[raw.nonzero()[0]]) and
         np.array_equal(*raw.nonzero()),"open active exits are diagonal in old addresses")
    count = int(np.sum(abs(vals-1)<1.e-10))
    first = int(np.sum(abs(vals-p0**2)<1.e-10))
    need(count+first==np.count_nonzero(vals) and
         count+first==clock['ones'],"real internal price before incoming details")
    need(first==clock['middle']+1,"one open issue including all malformed labels")
    return count,first


def strict_selection():
    """Admit arbitrary additional subspaces on the valid words, even complex.
    Work with the exact complete ranks of all sectors. Only the all-valid
    sector can affect a simultaneous survivor when a local cut is varied.
    """
    import scipy.sparse as sp
    v,ell = 4,3
    q = v*v
    length = 2*ell-2
    # Pair basis row i*v+j. There are also q-v unmodified invalid names.
    unit = np.arange(v*v)
    rows = unit[::v+1]
    base = np.zeros((v*v,v+3),dtype=complex)
    base[rows,np.arange(v)] = 1
    base[1,v],base[v,v] = 1/np.sqrt(2),1j/np.sqrt(2)
    base[2,v+1],base[2*v,v+1] = (3+4j)/math.sqrt(50),-1j/math.sqrt(2)
    base[v+2,v+2],base[2*v+1,v+2] = math.sqrt(p),p
    close(np.max(abs(np.einsum("ij,ik->jk",base.conj(),base)-np.eye(v+3))),0.,
          "arbitrary supplementary directions, no blank record")
    positions = np.arange((v*v)**ell).reshape((v,v)*ell)
    ix = np.indices(positions.shape)
    image = np.array(ix)
    image[2],image[4] = ix[0],ix[2]
    image[0] = ix[4] ^ 1
    dest = np.ravel_multi_index(tuple(image),positions.shape).ravel()
    need(np.array_equal(np.sort(dest),positions.ravel()),"permutation of all valid pairs")
    def build(extra):
        iso = sp.eye(1,format="csr")
        for m in extra:
            iso = sp.kron(iso,sp.csr_matrix(base[:,:v+m]),format="csr")
        transit = (iso.conj().T @ iso[np.argsort(dest)]).toarray()
        sv = np.linalg.svd(transit,compute_uv=False)**2
        need(min(sv)>-1.e-12 and max(sv)<1.+1.e-12,
             "compression of the actual forward transfer")
        return prod(q+i for i in extra),prod(v+i for i in extra),sv
    k = 0
    for old,new in [((0,0,0),(1,0,0)),((1,0,0),(1,1,1)),
                    ((1,1,1),(3,2,2)),((0,0,0),(3,2,2))]:
        u,c,z0 = build(old)
        t,d,z1 = build(new)
        need(t-u >= q**(ell-1) and (d-c)*7**(ell-1) <= (t-u)*4**(ell-1),
             "rank increase and localized differences")
        for z in (2.**-20,p*p,.5,.997):
            j1 = -np.log1p(-z)
            def saved(e):
                return np.log1p(z*e/(1-z)).sum()/j1
            gain = saved(z1)-saved(z0)
            need(-1.e-11<=gain<=2*(d-c)+1.e-11,"two-sided determinant bound")
            fee = (length-1)*(t-u)-length*gain
            need(196*fee>=19*length*(t-u),"full physical excess, including first passage")
            k += 1
    # A single non-product equivalence on an actual inactive orbit, one
    # different old name at a moving position. The full shift has period ell.
    same = np.eye(ell,dtype=int)
    merged = np.ones_like(same)
    shift = np.roll(np.arange(ell),1)
    def varying(cut):
        r = int(cut.sum())
        j = int((cut*cut[shift]).sum())
        return (length-1)*r-length*j
    cheaper = varying(merged)-varying(same)
    need(cheaper==-ell**2-(length-1)*ell<0,
         "correlated merging across the slots can reduce the full price")
    print("Full-rank price selection",k,"complex compressions, correlated exception",cheaper,
          "units of 33 j(1)",flush=True)


def stationary_rotation():
    """A basis-aligned working link has zero smooth first derivative.
    Rotating one internal cut toward a lost column lowers the full fee.
    """
    # Previous image was (0,1), actual accepted coordinate was (1,0).
    # The next cut after pullback can test zero, one or both of these.
    s2 = p*p
    vector = np.array([math.sqrt(p),p])
    start = np.diag([0.,1.])
    accepted = np.diag([1.,0.])
    moved = np.outer(vector,vector)
    tangent = np.array([[0.,1.],[1.,0.]])
    eye = np.eye(2)
    for downstream in tuples((0.,1.),repeat=2):
        later = np.diag(downstream)
        for z in (.25,p*p,.875):
            def link(a,b):
                f = a @ (eye-b) @ a
                return -np.linalg.slogdet(eye-z*f)[1]
            def value(c):
                return link(start,c)+link(c,later)
            def slope(f,df):
                return z*np.trace(np.linalg.solve(eye-z*f,df))
            left = slope(start@(eye-accepted)@start,-start@tangent@start)
            right = slope(accepted@(eye-later)@accepted,
                          tangent@(eye-later)@accepted+accepted@(eye-later)@tangent)
            close(left+right,0.,"stationarity before hidden implementation is minimized")
            decrease = value(accepted)-value(moved)
            lower = math.log1p(z*z*s2*(1-s2)/(1-z))
            need(decrease>0. and decrease>=lower-1.e-13,"strict decrease even at worst exit")
    print("One free cut: four continuations stationary with strict price descent",flush=True)


def occupied_issue():
    """Reading any smaller group of paid golden letters. Use exact ranks
    at each fixed number of Bs, without rounding the two golden masses.
    """
    def profile(cut, words):
        w = np.array([bin(int(i)).count('1') for i in range(words)])
        return np.bincount((w[:,None]+w)[cut], minlength=2*(words.bit_length()-1)+1)
    def accepted(profile, wires):
        """Division by (1+X) once per unread wire, and binomial bounds."""
        v = [int(x) for x in profile]
        if len(v)-1 < wires:
            return True
        while len(v) > wires+1:
            for j in range(1,len(v)):
                v[j] -= v[j-1]
            if v.pop() != 0:
                return False
        return all(0 <= c <= math.comb(wires,k) for k,c in enumerate(v))
    for length in range(2,8):
        x = np.arange(2**length)
        ids = (x, np.array([bin(int(i)).count('1') for i in x]),
               x % (1<<(length-1)))
        for s,label in enumerate(ids):
            cut = label[:,None] == label[None,:]
            vec = profile(cut,len(x))
            minimum = 2*(length-1 if s==2 else length)
            if s==0:
                need(list(vec)==[math.comb(length,j//2) if j%2==0 else 0
                                 for j in range(1+2*length)],"literal equality polynomial")
            for spare in (0,1,4,9):
                full = np.convolve(vec,[math.comb(spare,i) for i in range(spare+1)])
                need(accepted(full,minimum) and not accepted(full,minimum-1),
                     "exact output capacity, including all extra occupied letters")
    # The causal bound tolerates shared randomness or entangled ancillary
    # registers. For two sites use an extremal non-signalling noise table.
    for mask in range(4):
        for errors in (0,1,11):
            total = 31
            def distribution(x):
                out = Counter()
                out[(1-(x&1),1-(x>>1))] = 2*(total-errors)
                for a in (0,1):
                    out[a,a^int(x==3)] += errors
                return out
            def marginal(x,i):
                return sum(t for s,t in distribution(x).items() if s[i])
            for i in range(2):
                one = mask & (1<<i)
                need(marginal(mask,i)==marginal(one,i),"unchanged local marginal")
            distance = abs(distribution(mask)[1,1]-2*total*int(mask==0))
            eps = max(2*total-distribution(0)[1,1],
                      distribution(1)[1,1],distribution(2)[1,1])
            need(distance<=2*eps,"extension from identical and isolated old tests")
    print("Occupied comparison: minimum joint wires = all, partial-readout control and two-site causal bound",
          flush=True)


def occupied_alias(length, ruler, exception):
    """Each paid number is 4*c+2*r+s, 0<=c<858. Terminal origins
    stay distinct. The off-diagonal partner has every r flipped.
    """
    old = np.arange(4**length)
    scale = 4**np.arange(length)
    digits = old[:,None]//scale%4
    r = digits//2
    flag = (digits%2).sum(axis=1)%2
    live = (r==r[:,:1]).all(axis=1) & (flag==int(ruler==exception))
    partner = np.where(live,(digits^2) @ scale,old)
    turn = np.roll(digits,1,axis=1) @ scale
    need(np.all(digits[partner[live]]!=digits[live])
         and np.array_equal(partner[partner],old),"aliases differ at every place")
    need(np.array_equal(partner[turn],turn[partner]),"unique next early class")
    need(live.sum()==2**length,"same early rank for every rule")
    # For any fixed literal B on the diagonal all forward and inverse
    # turns are the same, including the all-input alternative.
    motion = old
    for k in range(length):
        need(not np.any(live & (motion==partner)),
             "no diagonal orbit ever enters a hidden pair")
        motion = turn[motion]
    # Delete any one place in the two occupancies and count the early
    # additional passes on all remaining coordinates. Every smaller
    # marginal is a further projection.
    partial = []
    for i in range(length):
        left = np.delete(digits[live],i,axis=1) @ scale[:-1]
        right = np.delete(digits[partner[live]],i,axis=1) @ scale[:-1]
        partial.append(tuple(sorted(zip(left.tolist(),right.tolist()))))
    return partner,turn,partial


def whole_pair_result():
    from fractions import Fraction
    result = []
    for n in (2,3,4,5,6,7,8):
        marginals = {}
        for exception in (-1,1,0):
            coefficients = []
            for ruler in (0,1):
                swap,turn,partial = occupied_alias(n,ruler,exception)
                old = np.arange(len(turn))
                need(partial==marginals.setdefault(ruler,partial),
                     "same success on all proper marginal measurements")
                m = 1+(swap!=old).astype(int)
                d = turn==old
                need(np.count_nonzero(d)==4,"literal count includes every old receipt")
                j = int(m[d].sum())
                if n<=4:
                    cut = (old[:,None]==old)|(old[:,None]==swap)
                    need(np.all(cut.sum(axis=0)==m) and np.all(cut.sum(axis=1)==m),
                         "conditional count on each paid input")
                    need(np.array_equal(cut,cut[turn][:,turn]),"both lines see the same class")
                    need(np.array_equal(cut[turn,old],d),
                         "all unmodified responses on the live diagonal")
                    need(int((cut & cut[turn]).sum())==j,"joint price from actual pairs")
                    # Check the hidden leakage ranks, including changes of the
                    # true sign. On one private origin all labels have equal
                    # weight. A and C are literally diagonal before comparison.
                    for flip in (0,1):
                        size = 1<<n
                        sign = np.arange(size)
                        up = (((sign*2)%size)+(sign>>(n-1))) ^ flip
                        fixed = up==sign
                        lost = visible = held = 0
                        for state in (False,True):
                            times = int((fixed==state).sum())
                            nxt = cut[turn] & bool(state)
                            f = (cut & ~nxt).astype(np.int64)
                            live = np.diag(np.diag(f))
                            hidden = f-live
                            # Products of the diagonal operators on the
                            # pair basis are entrywise in these masks.
                            need(np.all(hidden-hidden**2==0),"zero epsilon on all unknown columns")
                            need(np.all(np.diag(f)==(1-d*int(state))),"same live loss")
                            lost += times*int(f.sum())
                            visible += times*int(live.sum())
                            held += times*int(hidden.sum())
                        need(lost==visible+held and
                             visible==size*len(old)-8*(1-flip) and
                             held==size*2**n-2*(j-4)*(1-flip),
                             "rank beyond the tag is counted on every old address")
                        need(size*int(cut.sum())-lost==2*j*(1-flip),
                             "complete two-contact positive covariance")
                    # A sign on a registered address is diagonal. All
                    # column-wise tag errors vanish even inside the alias.
                    if n==2:
                        pair = (turn[:,None]*len(old)+old).ravel()
                        u = np.eye(len(pair))[np.argsort(pair)]
                        port = np.diag(cut.ravel().astype(float))
                        zbit = product(u.T,2*port-np.eye(len(pair)),u)
                        y = product(port,zbit)
                        ok = np.flatnonzero(cut.ravel())
                        m0 = y[:,ok]
                        proj = np.eye(len(pair))[:,ok]*np.diag(zbit)[ok]
                        e = 2*p**3*np.sum((m0-proj)**2,axis=0)
                        need(np.max(e)==0.,"all occupied basis tags and their true signs")
                        different = np.flatnonzero(np.diag(zbit)[ok]<0)
                        equal = np.flatnonzero(np.diag(zbit)[ok]>0)
                        x = np.eye(len(pair))[:,ok[[different[0],equal[0]]]].sum(axis=1)/math.sqrt(2)
                        z0 = np.einsum("ij,j->i",zbit,x)
                        delta = np.einsum("ij,j->i",port,z0)-x*np.dot(x,z0)
                        close(2*p**3*np.dot(delta,delta),2*p**3,"unregistered superposition control")
                coefficients.append(Fraction(j,4))
            need(coefficients==({-1:[2,2],1:[2,1],0:[1,2]}[exception]
                                if n%2==0 else [Fraction(3,2)]*2),
                 "whole paid increments, exact before dividing by the common gain")
            if n==4:
                result.append([int(x) for x in coefficients])
    need(3432==4*858,"old receipt multiplicity")
    print("All proper substitutions, identical diagonal trajectories, hidden rank and gains",
          result,flush=True)
    return np.array(result,dtype=int)


def issue_average():
    """Exact finite sum over independent local recodings. Keep every
    invalid coordinate in the operator. No hardware averaging is assumed.
    """
    from fractions import Fraction
    for v,n in ((3,3),(4,2)):
        alphabet = v+1
        dim = alphabet**n
        place = alphabet**np.arange(n)
        word = np.arange(dim)[:,None]//place%alphabet
        valid = (word<v).all(axis=1)
        basis = np.zeros((alphabet,alphabet),dtype=int)
        basis[:v,:v] = v*np.eye(v,dtype=int)-1
        top = np.array([[1]],dtype=int)
        for i in range(n):
            top = np.kron(basis,top)
        group = np.array([u+(v,) for u in permutations(range(v))])
        maps = np.array([np.sum(np.array(lst)[np.arange(n),word]*place,axis=1)
                         for lst in tuples(group,repeat=n)])
        old = np.arange(dim)
        shift = np.roll(word,1,axis=1)
        turns = []
        for key in group:
            image = shift.copy()
            image[:,0] = key[shift[:,0]]
            turns.append((image @ place, int((key[:v]==np.arange(v)).sum())))
        codes = (word.sum(axis=1)%v)
        sheets = (np.eye(dim,dtype=int),
                  np.ones((dim,dim),dtype=int),
                  (((old[:,None]*7+old[None,:]**2)%11)<3).astype(int),
                  ((codes[:,None]==codes)&valid[:,None]&valid).astype(int))
        for index,sea in enumerate(sheets):
            moment = sea @ sea.T
            numerator = int((moment*top).sum())
            c = Fraction(numerator,(v*(v-1))**n)
            need(c>=0 and (index not in (0,1) or c==1-index),"nonnegative centered component")
            if index in (0,3):
                rank = int(sea[valid].sum())
                need(Fraction((v-n)*rank,v*(v-1)**n)<=c<=Fraction(rank,(v-1)**n),
                     "upper and lower bound from all isolated substitutions")
            price = []
            for turn,fix in turns:
                trace = moment[maps,maps[:,turn]].sum(axis=1)
                price.append((Fraction(int(trace.sum()),len(maps)),fix))
            need(all(j-price[0][0]==c*(f-price[0][1]) for j,f in price),
                 "full cyclic answer for general early bit under independent re-encodings")
        print("Old-name finite mean",v,n,len(maps),"coordinate changes, all sectors retained",
              flush=True)



def real_turn():
    """Compare full feedback on a varying rank at the actual reversal.
    A common-use port is carried as an orthogonal summand with no new
    record. Both directions and the delayed summand are retained.
    """
    order = np.array([1,2,3,0])
    x = np.arange(16)
    a,b = x//4,x%4
    active = a==b
    forward = np.eye(len(x))[np.argsort(4*order[a]+b)]
    place = np.argsort(~active)
    names = np.eye(len(x))[place]
    port = np.diag(np.arange(len(x))<4).astype(float)
    p0 = np.diag(active.astype(float))
    close(product(names.T,port,names),p0,"same promptly reusable name on the material port")
    close(product(names.T,names),np.eye(len(x)),"exact earlier and rejected records")
    u = product(names,forward,names.T)
    f0 = product(p0,forward.T,np.eye(len(x))-p0,forward,p0)
    close(product(names,f0,names.T),product(port,u.T,np.eye(len(x))-port,u,port),
          "conjugacy of the environmental feedback, not observer filtering")
    image = product(forward,p0,forward.T)
    zeta = z
    j = -math.log1p(-zeta)
    def fee(a):
        losses = [product(image,np.eye(len(x))-a,image),
                  product(a,np.eye(len(x))-image,a)]
        return -sum(np.linalg.slogdet(np.eye(len(x))-zeta*f)[1] for f in losses)/j
    cheaper = 0
    for i in np.flatnonzero(~active):
        w = np.eye(len(x))[i]
        step = fee(p0+np.outer(w,w))-fee(p0)
        close(step,1-2*image[i,i],"one finite rank step on both true transfers",1.e-8)
        cheaper += int(step<0)
    need(cheaper==4,"dropping four real constraints would allow four cheaper channels")
    # Test the exact determinant threshold with noncommuting projectors.
    for c in (p*p,0.23,z):
        zeta,j = c,-math.log1p(-c)
        for i in (.125,.5,.9375):
            w = math.sqrt(i)*np.eye(len(x))[4]+math.sqrt(1-i)*np.eye(len(x))[8]
            close(fee(p0+np.outer(w,w))-fee(p0),
                  1-2*math.log1p(c/(1-c)*i)/j,"rank step on a mixed direction",1.e-8)
    print("Turn: unchanged medium when the label basis is split, four forbidden cheaper directions",
          flush=True)



def two_use_full_cost():
    """A complex excess direction on the first and last contacts can
    disappear from the FULL price. A genuine interior direction is paid.
    Use one true cyclic movement of two slots with all wrong words.
    """
    a0 = np.arange(16)
    name = a0[:,None]//np.array([4,1])%4
    after = name[:,0]+4*name[:,1]
    old = np.arange(256)
    first,second = old//16,old%16
    move = np.eye(256)[16*after[first]+second]
    di = np.eye(256)[:,17*a0]
    hold = (first==second)&(after[first]==first)
    k = int(np.sum(hold))
    need(k==4 and np.all(after[after]==a0),"one clock in both directions")
    letter = np.array([p*p,p**3,p**3,p**4])
    mu = np.kron(letter,letter)
    rho = np.kron(mu,mu)
    close(rho.sum(),1.,"all unconditioned address weights")
    low = float(rho[hold].sum())
    v = np.zeros(256,dtype=complex)
    v[16],v[31] = math.sqrt(p),1j*p
    u = move[:,16]*math.sqrt(p)+1j*p*move[:,31]
    w = move[:,16]*p-1j*math.sqrt(p)*move[:,31]
    extra = np.column_stack([di,v])
    for z0 in (2.**-20,p*p,.81):
        j1 = -math.log1p(-z0)
        def work(before,then):
            a = before[np.argmax(move,axis=1)]
            overlap = product(then.conj().T,a)
            gram = product(overlap.conj().T,overlap)
            loss = np.eye(len(gram))-gram
            spectrum = np.linalg.eigvalsh(loss)
            close(np.max([max(spectrum)-1.,-min(spectrum),0.]),0.,"bounded loss eigenvalues")
            mass = np.einsum("ij,i,ij->",product(before,gram),rho,before.conj()).real
            fee = -np.log1p(-z0*spectrum).sum()/j1
            return fee,mass
        for middle,hidden in ((di,0.),(np.column_stack([di,w]),0.),
                              (np.column_stack([di,u]),1.),
                              (np.column_stack([di,math.sqrt(p)*u+p*w]),p)):
            # The full input, two actual contacts, full output and two-way
            # heat share the same movement. Only prompt sector ranks vary.
            r1,r2 = extra.shape[1],middle.shape[1]
            left,lmass = work(extra,middle)
            right,rmass = work(middle,extra)
            absolute = 256-r1+left+right
            reference = 256-16+2*(16-k)
            saving = 2*np.log1p(z0*hidden/(1-z0))/j1
            close(absolute-reference,(r2-16)-saving,"all endpoint ranks and two-use excess")
            if hidden==0.:
                close([lmass,rmass],[low,low],"mandatory survivor mass")
            else:
                need(min(lmass,rmass)>low,"a hidden survivor is seen at two uses")
    print("Double-use floor, full paid endpoints and fractional extra survival, correct",flush=True)




def common_parent_test():
    """Separate a true shared parent test, complete controller on the
    occupied memory, and a changed transfer at a retained interface."""
    def defect(c):
        return np.trace(c)-np.sum(np.abs(c)**2)
    n = 4
    eye = np.eye(n)
    a = eye[:,:2].astype(complex)
    b = (eye[:,:3]+1j*eye[:,[2,3,0]])/math.sqrt(2)
    c0 = product(a,a.T.conj())
    c1 = product(b,b.T.conj())
    nested = np.diag([1.,1.,1.,0.])
    direct = np.vstack([math.sqrt(p)*eye,p*eye])
    for second in (c1,nested,c0):
        total = np.block([[c0,np.zeros((n,n))],[np.zeros((n,n)),second]])
        parent = product(direct.T,total,direct)
        close(defect(total),0.,"full occupied branches")
        close(defect(parent),p**3*np.sum(abs(c0-second)**2),
              "parent compression sees the hidden contrast")
        rank_difference = abs(np.trace(c0-second))
        need(defect(parent).real+1.e-13>=p**3*rank_difference,
             "minimal variance beyond a hidden re-encoding")
        if second is nested:
            close(defect(parent),p**3,"sharp bound")
        for z0 in (z,p*p,.9):
            def price(C):
                return -np.linalg.slogdet(np.eye(len(C))-z0*C)[1]
            close(price(total),price(c0)+price(second),"all exposed sectors are paid")
            order = np.r_[n:2*n,0:n]
            close(price(total),price(total[order][:,order]),"settings are not external choices")
    # All inherited directions are identical here. A new direction in
    # one of the children is not limited by the ancestor projection.
    old = eye[:,:3]
    free = c0+np.diag([0.,0.,0.,1.])
    close(product(old.T,c0,old),product(old.T,free,old),"no invented control of the complement")
    close(np.trace(free)-np.trace(c0),1.,"one untested hidden degree")
    # The same omitted origin r bit as in (75). Its hidden loss changes
    # on the filled subset whenever the physical claim flips the old sign.
    for k in (2,4,6):
        out,turn,_ = occupied_alias(k,1,-1)
        old0 = np.arange(len(turn))
        active = (out!=old0)
        born = (turn==old0) & active
        sign = np.arange(2**k)
        rot = (2*sign)%len(sign)+sign//(len(sign)//2)
        change = np.outer(born,sign==rot)
        # A flipped version has zero fixed signs. Each old name across
        # all 858 copies contributes either the same projector or one
        # additional loss in the marked direction.
        need(not np.any((rot^1)==sign) and int(change.sum())==8,"true phase and 4x2 returns")
        # Form the parent only on the hidden support.
        keep = np.outer(active,np.ones(len(sign),dtype=bool))
        left = (1-change[keep]).astype(float)
        right = np.ones_like(left)
        mixed = p*left+p*p*right
        close(np.sum(mixed*(1-mixed)),8*p**3,"actual hidden variation detected at a parent")
    # A finite binary tree of genuine descendants, with old directions aligned.
    nodes = [c0,c1,nested,c0,free,c1,c0,free]
    variance = 0.
    while len(nodes)>1:
        mass = [p**((len(nodes)//2).bit_length()-1+bin(i).count('1')) for i in range(len(nodes)//2)]
        close(sum(mass),1.,"conditional old prefix law")
        for i,w in enumerate(mass):
            variance += w*p**3*float(np.sum(abs(nodes[2*i]-nodes[2*i+1])**2))
        nodes = [p*x+p*p*y for x,y in zip(nodes[::2],nodes[1::2])]
    close(defect(nodes[0]),variance,"whole-tree variance accounting")
    print("Conditional common parent sees a hidden rank change of 8, full controller trace unchanged",flush=True)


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
    for mode in ("literal", "own", "shared", "opposite"):
        def make(slot):
            port = ident.copy()
            if mode != "literal":
                addr = (s if slot == 0 or mode != "own" else b)
                flag = int(mode == "opposite" and slot == 1)
                direct = letters[((letters & addr) != 0) == flag]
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
    names = ("literal","own","shared","opposite")
    gains = {}
    for rev in (False,True):
        for mode in names:
            gains[mode,rev] = tuple(F(data[mode,rev,a,0,0],64) for a in range(2))
    need([gains[k,False] for k in names] ==
        [(1,1),(F(9,4),F(9,4)),(F(5,2),F(9,4)),(2,F(9,4))],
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
    return np.array([coefficients[j] for j in ("own","shared","opposite")],dtype=float)


def actual_turn_price():
    """Retain the whole corrected word on the real turnover. The old diagram
    with a single uninterrupted series of joint checks is also replayed."""
    step = np.arange(4)
    flip = np.array([0,2,1,3])
    counts = {}
    for l in (2,3):
        for v in (0,1):
            route = [flip if v else step]+[step]*(l-1)
            r = complete_birth(route, v, open_turn=True)
            N = 4**l
            need(r["ones"]==N*N//2+2*(N*N-N)+(2*l-4)*(N-4+2*v), "open price from full Gram")
            need(r["middle"]==N*N//2-1, "all old births at the actual turn")
            d = np.arange(4)
            for g in route:
                d = g[d]
            need(int(np.sum(d==np.arange(4)))==4-2*v, "two changed starting signs are visible")
            counts[l,v] = r["ones"]
            if l==2 and v:
                first=r
    need(counts[2,0]==counts[2,1]==608 and counts[3,1]-counts[3,0]==4, "open-turn gain")
    second = complete_birth([step,step],0,first,(11,[step,flip],1),open_turn=True)
    tower_handoff(first,second)
    need(second["ones"]==257*608 and second["middle"]==257*127,"two real open receipts")
    print("Open turn full spectra, (l, correction) to ones",counts,
          "joined",second["size"],second["ones"],second["middle"],flush=True)


def projection_price():
    """Boundary terms for arbitrary cuts and the exact two-sided verification
    using the actual reversal. Includes unequal ranks, complex amplitudes,
    a genuine excess and an absence of excess with a nonminimal rank.
    """
    rng = np.random.default_rng(13107)
    def mix(n):
        return np.linalg.qr(rng.standard_normal((n,n))+1j*rng.standard_normal((n,n)))[0]
    n = 11
    d = 2
    I = np.eye(n)
    origin = I[:,:d]
    D = origin @ origin.T
    def block():
        v = I.astype(complex)
        v[d:,d:] = mix(n-d)
        return v
    def cut(rank):
        v = block()[:,:rank]
        return product(v,v.conj().T)
    rho = mix(n)
    rho = product(rho,np.diag(np.arange(1,n+1,dtype=float)/(n*(n+1)/2)),rho.conj().T)
    tr = lambda x: np.trace(x).real
    def L(z,H):
        return -math.fsum(np.log1p(-z*np.linalg.eigvalsh(H)))
    for c in (z,0.375,0.96):
        charge = lambda x:L(c,x)
        j = -math.log1p(-c)
        chain = [I,cut(8),cut(5),cut(4),cut(9),I]
        direct = symmetric = 0.
        for a,b in zip(chain,chain[1:]):
            g = block()
            q = product(g.conj().T,b,g)
            grad = a-q
            exit_op = product(a,I-q,a)
            swap = product(q,I-a,q)
            square = product(grad,grad)
            close(product(square,a),exit_op, "quadratic projector identity")
            close(charge(exit_op)+charge(swap),charge(square),"both orientations")
            close(charge(exit_op)-charge(swap),j*(tr(a)-tr(b)), "boundary price")
            direct += charge(exit_op)
            symmetric += charge(square)/2
        close(direct,symmetric,"exact full price with all boundary terms")
        for v,w in ((2,8),(8,2),(7,9),(10,6)):
            a,b = cut(v),cut(w)
            g,h = block(),block()
            # conditional on four prompt contacts around the full turn
            t = product(b,g,a)
            go = product(h,t)
            back = product(a,g.conj().T,b,h.conj().T)
            W = product(back,go)
            G = product(t.conj().T,t)
            close(W,G,"actual outward and returning word")
            Z = G-D
            delayed = tr(product(rho,W.conj().T,W))-tr(product(rho,D))
            delta = tr(product(rho,Z))
            close(delayed,tr(product(rho,Z,Z)),"full return relative to required fixed points")
            need(-1.e-10<=delayed<=delta+1.e-10 and delta*delta<=delayed+1.e-10,
                 "a late probability bounds early excess")
            need((abs(delayed)<1.e-10)==(min(v,w)==2), "known intersection")
    print("Complex contact prices, endpoint correction and return test at z=2^-20, 3/8, .96",flush=True)


def full_prompt_trial():
    """Directly test the claimed survivor law on the entire addressed pair
    space for a complete small word. No old occupied bit starts at zero.
    All 16 letters here are valid H,K,S,b. The full price with every
    malformed format and version is separately contracted above.
    """
    labels = np.arange(16)
    words = np.indices((16,16)).reshape(2,-1).T
    encode = lambda u:u[:,0]*16+u[:,1]
    n = len(words)
    x,y = np.unravel_index(np.arange(n*n),(n,n))
    delta = words[x]^words[y]
    # b=1 H=2 K=4 S=8
    for alpha,change in tuples(range(2),repeat=2):
        GA = labels ^ (8*alpha*(labels&2!=0))
        GB = GA ^ change
        pi = encode(np.column_stack((GB[words[:,1]],GA[words[:,0]])))
        need(len(set(pi))==n, "full simultaneous transfer")
        old = x==y
        fixed = pi[x]==x
        close(np.sum(fixed & old),16*(1-change),"all old answers at the turn")
        for mode in ("literal","own","shared","opposite"):
            local = delta==0
            if mode!="literal":
                local[:,0] |= (delta[:,0]==2)&(words[x,0]&8==0)
                mask = 1 if mode=="own" else 8
                local[:,1] |= (delta[:,1]==4)&((words[x,1]&mask!=0)==(mode=="opposite"))
            passed = local.all(axis=1)
            eligibility = passed.reshape(n,n)
            need(np.all(np.diag(eligibility)) and np.array_equal(eligibility.T,eligibility),
                 "all truthful equal pairs, either direction")
            need(passed.sum()==(256 if mode=="literal" else 576), "occupied rank")
            step = pi[x]*n+y
            joint = passed & passed[step]
            need(np.array_equal(joint,passed & fixed),"entire support of the double passage")
            need(np.array_equal(joint[step],joint),"survival on every further step")
            close(np.sum(joint),[16,36,40-4*alpha,32+4*alpha][
                ("literal","own","shared","opposite").index(mode)]*(1-change),
                "stationary excess before any compression")
            # Actual direct-use test: with the other word held, a swap of
            # two already occupied positions (truth and negative answer)
            # can occur only at the indicated contact. The unmodified
            # operation and the switched operation have the same duration.
            visible = np.arange(n*n)
            negative = np.where(passed & ~old)[0]
            active = passed.copy()
            for slot,bit in ((0,2),(1,4)):
                partner = x ^ (bit*(16 if slot==0 else 1))
                move = passed & eligibility[partner,y]
                pulse = np.where(move, partner*n+y, visible)
                need(np.array_equal(pulse[pulse],visible),"a reversible address exchange")
                need(np.array_equal(step[pulse]!=step,move),"addressable before advance")
                active &= pulse==visible
            need(not np.any(active[negative]), "every additional wire is usable now")
            # Same exact deadline record on all orbits starting from
            # equality, although the negative outputs above are real.
            position = np.arange(n)
            for _ in range(5):
                need(np.array_equal(eligibility[position,np.arange(n)],position==np.arange(n)),
                     "identical use along every history out of a coincidence")
                position = pi[position]
    print("Prompt use and late release checked on all 65536 pair inputs, including the physical exchanges",
          flush=True)


def terminal_capacity():
    """One reader of the branch that returns without delay. No resetting
    old names or preselecting a history. Test both the sharp extremizer
    and noncommuting compressions of the same general effect.
    """
    rng = np.random.default_rng(19031)
    n = 17
    def mix(m):
        return np.linalg.qr(rng.normal(size=(m,m))+1j*rng.normal(size=(m,m)))[0]
    def counts(a,c):
        j = -math.log1p(-c)
        return np.log1p(c/(1-c)*np.sqrt(np.clip(a,0.,1.)))/j
    for d in (0,1,5,17,23):
        m = n+d
        I = np.eye(m)
        u = mix(m)
        spectrum = np.sort(rng.uniform(.001,.999,size=m))
        E = product(u,np.diag(spectrum),u.conj().T)
        A = []
        for _ in range(5):
            v = mix(m)[:,:n]
            ev = np.linalg.eigvalsh(product(v.conj().T,E,v))
            need(np.all(ev>=spectrum[:n]-1.e-11) and np.all(ev<=spectrum[d:]+1.e-11),
                 "common late test, spectral bands")
            A.append(ev)
        for c in (z,.375,.96):
            J = counts(np.array(A),c).sum(axis=1)
            need(np.ptp(J)<=min(d,n)+1.e-10,"terminal capacity versus logarithmic price")
            # One and the same readout of old addresses and of the verdict.
            # Only inputs whose verdict changes acquire a second address.
            k = min(d,n)
            new = np.arange(n)
            new[:k] += n
            v0,v1 = I[:,:n],I[:,new]
            name = np.arange(m)%n
            need(np.array_equal(name[new],np.arange(n)),"all old names recoverable")
            sharp = np.diag((np.arange(m)>=n).astype(float))
            a,b = (np.linalg.eigvalsh(product(v.T,sharp,v)) for v in (v0,v1))
            close(counts(b,c).sum()-counts(a,c).sum(),k,"attained dimension bound")
    # Transport a previously settled question, including on moved pairs.
    # Both successive uses then succeed on every initially equal address.
    basic = np.eye(4**2)
    p0 = np.diag(np.ravel(np.eye(4)))
    for perm,excess in (([0,1,2,3],0),([0,2,1,3],2),([1,2,3,0],4)):
        g = np.kron(np.eye(4)[:,perm],np.eye(4))
        p1 = product(g,p0,g.T)
        T = product(p1,g,p0)
        F = product(p0,g.T,basic-p1,g,p0)
        close(F,np.zeros_like(F),"transported truth gives zero internal charge")
        close(product(T.T,T),p0,"persistence on all old names")
        old_star = product(p0,g.T,p0,g,p0)
        close(np.trace(product(T.T,T)-old_star), excess, "nonzero excess without mismatch loss")
    print("One late reader, exact sharp capacities 0,1,5,17,17 and noncommuting compressions; "
          "carried truth preserves the original admission",flush=True)


def predictive_gap():
    """The earliest possible prediction from one true name and the
    actual mismatch bits. Include both genuine pair codes and AA, BB.
    """
    from fractions import Fraction
    dot=lambda u,v: np.einsum('i,i->',u,v)
    def letter(d):
        words = np.indices((2,)*(2*d)).reshape((2*d,-1)).T
        mu = p**(2*d+words.sum(axis=1))
        good = np.all(words[:,::2]!=words[:,1::2],axis=1)
        close(mu.sum(),1.,"unconditional old letter")
        close(dot(mu,mu),(p*p+p**4)**(2*d),"literal probability")
        need(np.sum(good)==2**d,"genuine occupied names")
        return mu,np.where(good)[0]
    for d in (1,2,3,4,6):
        mu,valid=letter(d)
        a,b=np.sort(mu)[-2:]
        need(2*b+a<=1.+1.e-12,"at most half of a true mismatch")
        if d==1:
            close(2*b+a,1.,"tight golden inequality")
            continue
        extra = dot(mu[valid[:len(valid)//2]],mu[valid[:len(valid)//2]])
        close(extra/(dot(mu,mu)),.5*(2/5)**d,"early prediction error on one used slot")
        # Compute the optimal binary error independently in every
        # conditioned fibre. In particular, never drop malformed letters.
        timely = np.zeros(len(mu))
        eligible=valid[:len(valid)//2]
        timely[eligible]=mu[eligible.reshape(-1,2)[:,::-1].ravel()]
        error = dot(mu,np.minimum(timely,1-mu-timely))
        close(error,extra,"optimal one-name predictor")
        eps=2*extra/(dot(mu,mu))+(extra/(dot(mu,mu)))**2
        if d==6:
            exact = (1+Fraction(1,2)*Fraction(2,5)**d)**2-1
            close(eps,float(exact),"full error relative to literal contact")
            print("Earlier use, d=6 relative prediction error at two occupied slots",exact,eps,
                  "larger d retain the same two different Einstein residuals",flush=True)
    # Direct product example with the full d=2 alphabet on both slots.
    mu,valid=letter(2)
    n=len(mu)
    ranks=np.arange(n)
    mix=np.outer(mu,mu).ravel()
    q=np.arange(n*n)
    old=np.column_stack(np.unravel_index(q,(n,n)))
    a,b=np.unravel_index(np.arange(len(q)**2),(len(q),len(q)))
    prob=mix[a]*mix[b]
    truth=(old[a]!=old[b]) @ np.array([1,2])
    for j in (0,1):
        blocks = []
        for i in (0,1):
            cut = np.eye(n,dtype=bool)
            indices=valid[2*j:2*j+2] if i else valid[:2]
            cut[indices,indices[::-1]]=True
            blocks.append(cut[old[a,i],old[b,i]])
        ok=blocks[0]&blocks[1]
        label=4*a+truth
        need(max(np.bincount(label[ok]))==1,"the old pair is recoverable on prompt columns")
        def wrong(values):
            split = np.bincount(label,weights=values*ok,minlength=4*n*n)
            mass = np.bincount(label,weights=values,minlength=4*n*n)
            return np.minimum(split,mass-split).sum()
        close(wrong(prob),np.sum(prob[ok & (truth!=0)]),"best predictor, actual golden distribution")
        close(wrong(prob),((1+.5*(2/5)**2)**2-1)*(dot(mu,mu))**2,
              "relative error from the probability of equal words")
        close(wrong(np.ones_like(prob)),int(ok.sum()-n*n),"rank error with one vote per name")
        # A genuine exchange on valid names; all the other names survive.
        g = ranks.copy()
        g[valid]=valid[::-1]
        step = np.ravel_multi_index((old[:,1],g[old[:,0]]),(n,n))
        further=step[a]*n*n+b
        need(np.max(abs(prob[further]-prob))<1.e-14,"same preparation after transfer")
        both=ok & ok[further]
        literal=(truth==0) & (truth[further]==0)
        need(np.all(~literal|both),"all required coincidences continue twice")
        need(np.sum(prob[both & ~literal]) <= 2*wrong(prob)+1.e-12,
             "two physical passages have bounded excess")
        need(both.sum()-literal.sum()<=2*wrong(np.ones_like(prob)),
             "two-use price controlled by early count")
    # At least three distinct symbols. No diagonal entry is assumed
    # in the reduced test. Each old name must have some usable partner.
    for d in (3,4):
        t=np.eye(d,dtype=bool)
        count=0
        for read in tuples((0,1),repeat=2*d):
            rule=np.array(read,dtype=bool).reshape(d,2)
            prompt=rule[np.arange(d)[:,None],(~t).astype(int)]
            if prompt.any(axis=1).all() and np.all((prompt&~t).sum(axis=1)<=1):
                count+=1
                need(np.array_equal(prompt,t),"predictability, coverage and truthful decoder")
        need(count==1,"no selected deadline for an individual name")
    print("Exact old-name recovery and coverage force literal timing with one local predictor",flush=True)


def admission_field(markers, weights):
    """The actual coefficient arrays, not a rescaled target residual.
    Use all 74 displacements, including both signs of each control.
    """
    slopes = np.array([1.,7.])/15
    residual = 1/3-1.5*(weights @ (slopes**2))
    close(residual,[0.,8/475,-8/425], "physical energy residual")
    print("Admission field weights",weights.tolist(),"metric residual t^2",residual.tolist(),flush=True)
    state,grad=scene.fixture()
    for n in (16,32,64):
        data=issued_source(n,lambda v:state+product(v,grad),markers,split_old=True)
        rows=np.einsum("ai,ijk->ajk",weights,data)
        need(rows.shape==(3,74,2),"every signed variation")
        need(np.min(abs(rows))>1.e-7,"all variations on the unreduced example")
        integers=issued_source(n,lambda v:state+product(v,grad),markers,
                               split_old=True,raw_counts=True)
        den=32*(2*n**12)**4
        scale=n**8
        close(np.asarray(integers*scale*np.array([-1,1],dtype=object)/den,dtype=float),data,
              "from literal fixed-word changes to field rows")
        changes=integers.sum(axis=0)
        need(all(isinstance(t,int) and t for t in changes.flat),
             "all literal signed changes are nonzero integers")
        bound=max(abs(t) for t in changes.flat)
        need(bound>n**40,"spare dimensions needed by a common late reader")
        print("Late reader lower bound per qD_2 for worst of 148 literal changes",n,
              bound,"scaled",bound/n**40,flush=True)
    for r,w in enumerate(weights):
        curve = registered_geometry(slopes*math.sqrt(2/(9*(w @ (slopes**2)))),False)
        err = []
        for n in (16,32,64):
            data=issued_source(n,curve,markers,split_old=True)
            rows=np.einsum("ai,ijk->ajk",weights,data)
            errors=np.max(abs(rows[r]),axis=1)
            err.append([errors[scene.rows].sum(),errors[16:64].sum()])
            other=np.max(abs(rows[:,:16]),axis=(1,2))
        rate=np.array(err[:-1])/np.array(err[1:])
        need(np.all(rate>(3.4,1.7)) and np.all(rate<(4.6,2.3)),"admitted full-row convergence")
        need(np.min(np.delete(other,r))>.006,"distinct field equations at the same data")
        print("Same receipt, branch",r,"74 summed errors",err,"metric cross-check",other.tolist(),flush=True)


def complete_birth(local, turn, past=None, alternate=None, reading='joint', hidden=0,
                   open_turn=False):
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
    altered = mix*excess/np.einsum("i,i->",mix,excess)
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
                # handoff. The passive embedding appends only the new letters.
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
            cuts.append(with_receipt(on_old(sp.diags(1-ids % 2, format="csr"))))
            transfer.append(with_receipt(on_old(T)))
            detail = (sp.eye(len(ids), format="csr")-T @ T.T) @ V.T
            rows.append(sp.block_diag((sp.csr_matrix((1, 1)), on_old(detail)), format="csr"))
        previous = V

    # Actual handoff to the two issuers. No conditional branch discarded.
    unit = with_receipt(on_old(ident))
    chosen = early_rule(len(local), reading)
    joint = (xs[x] == xs[y]) @ (1 << np.arange(len(local)-1,-1,-1))
    passed = chosen[joint].copy()
    if reading == "joint":
        need(np.array_equal(passed, x == y), "the original contact, all old pairs")
    if hidden:
        need(reading == "joint" and hidden in (3,7) and len(local) >= 3,
             "a relative old record on the active alphabet")
        # Conditional AB/BA polarity, every AA and BB is still present.
        real = np.all((xs >= 1)&(xs <= 2),axis=1)
        opposite = xs.copy()
        for index in range(len(local)):
            if (hidden >> index) & 1:
                opposite[:,index] = 3-opposite[:,index]
        other = np.ravel_multi_index(opposite.T,(4,)*len(local))
        extra = real[x] & (other[x] == y)
        need(not np.any(extra & (x == y)), "a proper extra comparison")
        passed[extra] = 1
        need(np.sum(extra) == 2**len(local), "additional status weight at full dimension")
    same = with_receipt(on_old(sp.diags(passed,format="csr")))
    # One true distribution identified by the old cylinders. No
    # conditioning on simultaneous success and no filtering of AB/BA.
    uniform = float((p**2+p**4)**(m//2))
    collision = float(mu[passed==1].sum())
    if reading == "joint":
        close(collision,uniform+int(hidden != 0)*2**len(local)*p**(6*len(local)),
              "all occupied names in the independent coincidence probe")
    lost_raw = []
    for block in blocks:
        arriving = np.asarray(block.T @ passed).reshape(-1)
        deny = passed*(1-arriving)
        lost_raw.append(float(np.einsum("i,i->",mu,deny)))
    need(len(lost_raw) == old,"each actual previous address contributes")
    working = [unit]+[same]*(length-1)+[unit]
    if open_turn:
        working[length//2] = unit
    cuts += working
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
    active = int(sum(passed))
    def losses(v):
        target = early_losses(alphabet, len(local), 4-2*v, chosen)
        if hidden:
            shifted = v ^ (bin(hidden).count("1") % 2)
            target += 2**len(local) - (2-2*v) - 2*(2-2*shifted)
        return target
    passes = 1+int(open_turn)
    ones = old*(records//2+passes*(records-active))+(length-2*passes)*sum(losses(v) for v in turns)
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
                ticks=ticks, gauge=G, size=full.shape[0], first_loss=lost_raw[0], collision=collision)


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
    tower_handoff(first,two)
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


def issued_source(n, sample, markers, together=None, split_old=False, raw_counts=False):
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
        total = [0, 0]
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
                    total[A] += term(x, r, s, t, u, A)
        # Minus the variable part of the number of entries in the archive.
        numerator = [2*(2*scale//m)**3*t for t in total]
        return np.array(numerator,dtype=object) if split_old else sum(numerator)

    den = 32*(2*scale)**4
    if together is not None:
        # The union of the supports is precisely the loops through the
        # origin. Each affected incoming or outgoing link meets that node.
        return (experiment(None, 1)-experiment(None, 0))*n**5/den
    if raw_counts:
        need(split_old, "raw counts require the two separate addresses")
    result = []
    for k in range(74):
        centre = experiment(k, 0)
        # Two actual different sign corrections. The common part of J,
        # j(1), all physical copies and the l-station multiplicity cancel
        # against the full gain before converting the rational to a float.
        # With raw_counts keep the two signed *integer* changes before
        # row normalization. They are unscaled by the multiplicity q D_2.
        shifts = [experiment(k, i)-centre for i in (-1, 1)]
        result.append(shifts if raw_counts else
                      [a*i*m*n*n/den for a,i in zip(shifts,(-1,1))])
    if raw_counts:
        return np.array(result,dtype=object).transpose(2,0,1)
    if split_old:
        return np.array(result,dtype=float).transpose(2,0,1)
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


def lifted_price(markers, pair=(1.,1.)):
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
            value -= 1.5*pair[j]*w @ gi @ w
            change -= 3*pair[j]*w @ db @ eta @ b.T @ w
            change += 3*pair[j]*np.trace(gi @ hess[j])*direction[40+j]
        return area*(change+np.trace(b @ de)*value)

    origin = (0,)*4
    center = sample(np.zeros((1, 4)))[0]
    rows = np.array([target(v) for v in np.eye(42)])
    need(min(abs(rows)) > 1.e-6, "all 42 reduced rows respond")

    def execute(n, direction):
        de = direction[:16].reshape(4, 4)
        goal = direction[16:40].reshape(4, 6)
        link = sum(w*compare(de, y) for w,y in zip(pair,center[66:].reshape(2,4)))/4
        # t=h^3, M=h^-6. Set the independent inputs simultaneously,
        # including incoming links and both copies of every connection.
        changes = {origin: np.zeros(74, dtype=int)}
        changes[origin][:16] = np.rint(n**3*direction[:16])
        changes[origin][64:66] = np.rint(n**3*np.exp(phi)*direction[40:])
        realized = changes[origin][:16].reshape(4, 4)/n**3
        decoded = sum(w*compare(realized, y) for w,y in zip(pair,center[66:].reshape(2,4)))/4
        error = np.max(abs(realized-de))
        error = max(error, np.max(abs(changes[origin][64:66]/n**3/np.exp(phi)-direction[40:])))
        for r, sign in tuples(range(4), (-1, 1)):
            address = move(origin, r, sign)
            desired = goal[r] if sign == 1 else np.zeros(6)
            counts = n**2*(desired-link[r])
            delta = np.rint(counts).astype(int)
            chosen = np.stack([delta,delta])
            if tuple(pair)!=(1.,1.):
                # The reduced connection is the *weighted* mean of the
                # two independent old ones. Choose among adjacent integers
                # by that mean, without looking at the field residual.
                low = np.floor(counts).astype(int)
                error0 = abs(delta-counts)
                for a0,a1 in tuples((0,1),repeat=2):
                    nearest = abs(low-counts + .5*(a0*pair[0]+a1*pair[1]))
                    select = nearest < error0
                    chosen[0,select] = low[select]+a0
                    chosen[1,select] = low[select]+a1
                    error0 = np.minimum(error0,nearest)
                need(np.max(error0) <= max(pair)/4+1.e-10,
                     "coverage by rounded weighted pairs")
            changes[address] = np.zeros(74, dtype=int)
            for j in range(2):
                start = 16+24*j+6*r
                changes[address][start:start+6] = chosen[j]
            error = max(error, np.max(abs(chosen/n**2+decoded[r]-desired)))
        need(error < 1/n**2, "actual rounded right lift")
        counts = issued_source(n, sample, markers, changes, split_old=True)
        measured = sum(x*b for x,b in zip(pair,counts))
        if tuple(pair)==(1.,1.):
            close(measured,issued_source(n,sample,markers,changes),"total and resolved charges")
        return error, measured

    direction = .4*np.sign(rows)
    expected = target(direction)
    close(expected, rows @ direction, "independent joint first variation")
    for n in (16, 32, 64, 128):
        error, measured = execute(n, direction)
        actual = np.array([execute(n, unit)[1] for unit in np.eye(42)])
        spread = np.sum(abs(actual-rows))
        need(abs(measured-expected) < .05/n and spread < .2/n, "actual lift and all 42 rows")
        print("joint lift", list(map(float,pair)), n, error, measured, expected,
              abs(measured-expected), spread, flush=True)


def verdict_probes():
    markers = literal_retention()
    actual_orders()
    delta = actual_birth()
    actual_turn_price()
    prompt_gains = admission_contacts()
    full_prompt_trial()
    projection_price()
    terminal_capacity()
    predictive_gap()
    global_reading = early_replay()
    gains = early_full_clock()
    registered_field(markers, gains, global_reading)
    admission_field(markers, prompt_gains)
    count_unreduced()
    lifted_price(markers)
    for pair in prompt_gains[1:]:
        lifted_price(markers,pair)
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
