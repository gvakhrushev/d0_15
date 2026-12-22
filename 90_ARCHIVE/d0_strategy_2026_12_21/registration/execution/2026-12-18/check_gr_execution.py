"""Full price on a retained word, including the unused recording direction.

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


def profile_origin():
    from check_q8_exchange import OCTET, Q, mul
    signed = np.array([[int(u == z)-int(u == -z) for z in OCTET] for u in Q])
    old = np.array([[(1 if abs(mul(g, q)) == 1 else 0)*mul(g, q) for g in OCTET]
                    for q in OCTET])
    close(old, product(signed.T, PAIR, signed), "all old continuations, including the two signs")
    one = np.ones((1, 8))
    A = np.vstack([signed/math.sqrt(2), one/math.sqrt(8)])
    close(product(A, A.T), np.eye(5), "minimal orthonormal response coordinates")
    null = np.eye(8)-product(A.T, A)
    close(product(old, null), 0., "future signed centre")
    close(product(one, null), 0., "neutral return")
    close(product(A.T, A), product(old.T, old)/4+product(one.T, one)/8,
          "equal public data if and only if same five coordinates")
    # Null amplitudes of the old two-letter record. Equal weights are
    # prepared and undone on AB and BA by the *same* two golden letters.
    raw = kron(GOLD, GOLD)[:, 0]
    close(raw[[1, 2]]**2, p**3, "two actual equal overlaps")
    probe = np.eye(4)[0]
    for q in np.eye(4)[1:]:
        close(raw[1]**2*probe.dot(PAIR@probe)+raw[2]**2*q.dot(PAIR@q), 0.,
              "two oppositely oriented returns cancel")
    return A, null


def lifted_profile(block, db, h, sample, label, spec):
    """A source with three spare directions per link. Project to
    the actual five old continuations before multiplying the links.
    All attenuations are retained. Verify the same recoding on the jets.
    """
    read, void = ROLEREAD, BLIND
    left, right, axis, sign = spec
    original = block.copy()
    # Use the physical c^23 factor while testing contractions. The path
    # calculation accounts for the same factor in its scalar weights.
    gain = scene.c0**23
    def lift(data, leak):
        return np.einsum("pi,...ij,jq->...pq", read.T, gain*data, read)+leak
    def project(op):
        return np.einsum("ip,...pq,qj->...ij", read, op, read.T)/gain
    alt = product(void, np.roll(np.eye(8), 1, axis=1))
    need(np.linalg.norm(product(alt, read.T)) > .5, "even used states now have a hidden component")
    close(product(read, alt), 0., "variation remains on discarded outputs")
    for base in range(1, len(original), 2048):
        idx = slice(base, base+2048)
        segment = original[idx]
        extension = lift(segment, .08*alt)
        diff = gain*(segment-np.eye(5))
        need(gain+np.max(np.linalg.norm(diff, axis=(1, 2)))+.08 < 1.,
             "a common contraction reserve for both admitted halves of the link")
        projected = project(extension)
        close(projected, segment, "five charged amplitudes reconstructed")
        close(np.einsum("ip,xpq->xiq", read, extension),
              np.einsum("xij,jq->xiq", gain*projected, read),
              "all old future tests, before any reduction to the initial data")
        block[idx] = projected
    hidden_tangent = -.17*void*np.linalg.norm(db, axis=(-2, -1))[..., None, None]
    ders = project(lift(db, hidden_tangent))
    close(ders, db, "the 74 independent first variations")
    # Tests use only the old centre; all old q_r q_s with r != s
    # and q_0 q_0 + q_j q_j are null. The old unit fixes the common size.
    data = block[1:]/block[1:, 4, 4, None, None]
    close(data[:, 4], np.eye(5)[4], "neutral data travel without reading a sign")
    H = data[:, :4, :4]
    test = np.einsum("xki,kl,xlj->xij", H, PAIR, H)
    old0, old1 = sample(h*left/2), sample(h*right/2)
    ratio = scene.old.odds(old1[:, 64+label])/scene.old.odds(old0[:, 64+label])
    close(test, ratio[:, None, None]**2*PAIR, "all nine central cancellations and the old unit")
    column = np.arange(4)[:, None]*4+axis
    first = old0[np.arange(len(axis)), column].T
    second = old1[np.arange(len(axis)), column].T
    half = h*sign[:, None]/2
    close(data[:, :4, 4], half*(first+np.einsum("xij,xj->xi", H, second)),
          "both records give the same half-step origin")
    return block, ders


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


def thermal_coefficients(size=72, end=96):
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
    if size > 72:
        coef = coef[:end+1]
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


# Do not feed the sum of field responses to a selected ready column.
# Let all starting labels coexist and take the trace on the completed clock.
GOLD = np.array([[a, -p], [p, a]])
FRESH = np.outer(GOLD[:, 0], GOLD[:, 0])
DIFFERENCE = np.eye(2)-FRESH
REFLECT = FRESH-DIFFERENCE
MODE = np.diag([1., -1.])
MARK_PERIOD = 40
MARK_GAIN = -4*p*(2*a)**4


def unused_spin():
    """Exact integer test, registers are a line selector, a cell just
    cleared to zero, and four spin coordinates. Both programmes run at the
    SAME stages. The eight edges on both media have integer gross cost.
    """
    ix = np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]])
    jx = np.array([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]])
    I = np.eye(4, dtype=int)
    need(np.array_equal(ix@jx, -jx@ix) and np.array_equal(ix@ix, -I)
         and np.array_equal(jx@jx, -I), "signed spin coordinates")
    def gate(bit, R):
        out = np.eye(16, dtype=int)
        for i in range(4):
            if i & bit:
                out[4*i:4*i+4, 4*i:4*i+4] = R
        return out
    X, W, Y = gate(1, ix), gate(1, jx), gate(2, jx)
    good = [W, Y, W, X, X, Y, Y, Y]
    bad = [X, Y, X, W, W, Y, Y, Y]
    need(sorted(x.tobytes() for x in good) == sorted(x.tobytes() for x in bad),
         "same letters at the same width")
    def stages(order):
        # Account for the extra G of the medium before any field limit.
        indices = np.arange(32)
        initial = np.array([bin(int(i)).count("1")%2 for i in indices])
        colour = initial.copy()
        turn = np.eye(16, dtype=int)
        total, arrows = 0, 0
        for step in order:
            need(np.array_equal(step.T@step, np.eye(16)), "signed permutation")
            dest = np.argmax(abs(step), axis=0)
            next_colour = np.full_like(colour, -1)
            for other in (0, 1):
                K = 1+other
                j = dest[indices%16]+16*((indices//16)^other)
                next_colour[j] = (colour+K)%2
                twice = K+4+colour+next_colour[j]
                need(not (twice%2).any() and min(twice)>0, "integral full price in both ports")
                total += int(twice.sum()//2)
                arrows += len(indices)
            for other in (0, 1):
                j = dest[indices%16]+16*((indices//16)^other)
                need(np.array_equal(next_colour[j], (colour+1+other)%2), "same colour on both arrivals")
            colour = next_colour
            turn = step@turn
            yield turn, total, arrows
        need(np.array_equal(colour, initial), "closed colours on both words")
    fast, slow = list(stages(good)), list(stages(bad))
    old = np.eye(16, dtype=int)[:, [j for j in range(16) if not j&4]]
    for (U, work, count), (V, fee, size) in zip(fast, slow):
        need(np.array_equal(U@old, V@old) and work == fee and count == size,
             "every stage agrees on every actual state and its references")
    need(np.array_equal(U, np.eye(16)) and
         np.array_equal(V, np.diag([1]*12+[-1]*4)), "only one unused quadrant changes sign")
    # Before the inverse of the golden preparation this difference is
    # reflection in the unspent letter, leaving the old projection intact.
    rise = np.kron(np.eye(2), np.kron(GOLD, np.eye(4)))
    embed = np.kron(np.eye(2), np.kron(GOLD[:, :1], np.eye(4)))
    natural = product(rise, V, rise.T)
    close(product(natural, embed), embed, "neutral golden lift")
    close(product(embed.T, natural), embed.T, "same old map, both equalities")
    # The same two words after registration. The common reader is the
    # inverse frame of the honest first transmission, not fitted to each run.
    initial = np.diag(1-((np.arange(16)//4)%2))
    agree = product(embed, embed.T)
    Jt = kron(np.eye(2), GOLD[:,1:], np.eye(4))
    D = -a*initial+(np.eye(16)-initial)/a
    close(product(D, embed), Jt, "golden contrast of one registered answer")
    h = natural-np.eye(16)
    close(product(h, embed), 0., "first unmarked column cannot detect the sign")
    close(product(h, Jt), product(h, D, embed)-product(D, h, embed), "lost record and hidden column")
    changed = product(natural.T, initial, natural)
    close(np.linalg.norm(initial-changed, ord=2), 2*a*p, "the required reader would have to change")
    close(np.diag(natural)**2, [1.]*8+[p**6]*8, "probability of recovery in the same frame")
    for i in range(16):
        defect = np.sum(natural[((np.arange(16)^i)&4)!=0,i]**2)
        close(defect, KMAX if i>=8 else 0., "false recovery of either actual letter")
    close(product(agree,initial,agree), p*agree, "prior letter washed out on the full fresh code")
    close(np.linalg.norm(product(agree,initial)-product(initial,agree),ord=2),
          a*p, "sharp old and written tests cannot share this cell")
    print("registered letter, false answer and commutator", KMAX, a*p, flush=True)
    for b in (0, 1):
        action = np.eye(2)[::-1] if b else np.eye(2)
        plus = product(action, GOLD.T)
        minus = product(action, MODE, GOLD.T)
        close(plus@GOLD[:, 0], minus@GOLD[:, 0], "same recorded bit")
        close(plus@GOLD[:, 1], -minus@GOLD[:, 1], "opposite unused column")
        close(np.trace(plus)*np.trace(minus), 0., "no first harmonic for either bit")
    print("unused quadrant, extra edges and gross, equal on all prefixes", count, work, flush=True)


def pointer_parts(turn):
    # r, c, work. The last (newest) letter r is listed first.
    return np.kron(np.kron(FRESH, np.eye(2)), np.eye(len(turn)))+np.kron(
        np.kron(DIFFERENCE, MODE), turn)


def direct_clock(word, ref, head, extra=None):
    """Do both actual writes and the inverse on all supplied columns.
    c is the statement being tested. r records agreement or disagreement.
    The inverse at birth and its paid conjugate at the end cancel in trace.
    """
    d = len(word)
    Z, Y = np.eye(d)-2*ref, np.eye(d)-2*head
    old = np.kron(np.eye(2), Z)
    new = np.kron(MODE, Y)
    gate = np.kron(np.eye(4), word)
    def mark(involution):
        return np.kron(FRESH, np.eye(2*d))+np.kron(DIFFERENCE, involution)
    processing = product(gate.T, mark(new), gate, mark(old))
    pull = product(word.T, head, word)
    turn = product(np.eye(d)-2*pull, Z)
    close(processing, pointer_parts(turn), "two sharp writes on exactly one more letter")
    if extra is not None:
        processing = product(np.kron(np.eye(4), extra), processing)
    tape = np.array([np.trace(GOLD.T[::-1])**2, np.trace(GOLD.T)**2])
    blocks = np.diag(processing).reshape(2, 2, d).sum(axis=2)
    actual = np.einsum("rc,r,c->", blocks, tape, tape)
    Q = product(ref, pull, ref)
    if extra is None:
        close(actual, (2*a)**4*(p**2*d-p*(d-2*np.trace(ref)-2*np.trace(head)+4*np.trace(Q))),
              "all columns and rejects in the first harmonic", 9.e-10)
    return actual, Q


def mark_histories():
    # Both letters can be forgotten together under SWAP. This seductive
    # solution fails at the intermediate level required by the book.
    v = GOLD[:, 0]
    pair = np.kron(v, v)
    exchange = np.eye(4)[[0, 2, 1, 3]]
    close(product(exchange, pair[:, None]), pair[:, None], "equal weights AB and BA")
    extend = np.kron(np.eye(2), v[:, None])
    defect = np.linalg.norm(product(np.eye(4)-product(extend, extend.T), exchange, extend))
    need(defect > .9, "cannot drop just the last letter through exchange")
    rng = np.random.default_rng(634)
    d = 8
    Q = np.linalg.qr(rng.normal(size=(d, d)))[0]
    old = np.diag([1.]*2+[0.]*6)
    head = np.diag([0.]*4+[1.]*4)
    I = np.eye(d)
    J = np.kron(v[:, None], I)
    V = 2*old-I
    for D in (I, Q, Q.T):
        for test in (old, I-old):
            action = np.kron(FRESH, D)+np.kron(DIFFERENCE, product(D, I-2*test))
            close(product(J.T, action), product(D, J.T), "old map on every one-letter refinement")
            close(product(action, J), product(J, D), "coherent refinement of every old input")
            # Unambiguous yes and no, with a possible inconclusive result.
            for hypothesis in (0, 1):
                step = product(np.kron(REFLECT if hypothesis else np.eye(2), I), action)
                reply = step[d:, :d]
                close(product(reply.T, reply), KMAX*(I-test if hypothesis else test),
                      "a real verdict, failures counted")
    E = product(Q.T, head, Q)
    change = product(I-2*E, I-2*old)
    T = (change+change.T)/2
    for B in (V, change):
        close(product(T, B), product(B, T), "central comparison effect")
    marked = pointer_parts(change)
    later = product(np.kron(np.eye(4), V), marked)
    keep = np.kron(v[:, None], np.eye(2*d))
    close(product(keep.T, marked), keep.T, "unmarked return on all prior inputs")
    need(np.linalg.norm(product(keep.T, later)-keep.T) > 1, "incompatible old return")
    # A genuinely new test born at this level has no such predecessor.
    # Both circuits then extend by identities to all later levels.
    for tested in (marked, later):
        fresh = np.kron(np.eye(len(tested)), v[:, None])
        close(product(np.kron(tested, np.eye(2)), fresh), product(fresh, tested),
              "both are compatible after their own birth")
    powers = []
    for hypothesis in range(2):
        block = marked.reshape(2, 2, d, 2, 2, d)[:, hypothesis, :, :, hypothesis, :]
        step = 2*p**3*(I-(-1)**hypothesis*T)
        # Every history as an operator, not just one initial scalar.
        for mask in range(128):
            orig, moved, expected = I, I, I
            r = 0
            for k in range(7):
                flip = mask >> k & 1
                B = block[r ^ flip, :, r, :]
                r ^= flip
                expected = product(step if flip else I-step, expected)
                orig = product(B, orig)
                moved = product(V, B, moved)
                if mask == 127 and hypothesis == 0:
                    powers.append(np.trace(product(orig.T, orig)))
            close(product(orig.T, orig), expected, "full effect of every marker history")
            close(product(moved.T, moved), expected, "same effect for every state and reference")
    # Recover every trace of the real turn from the registered runs.
    # Triangular change of polynomial basis on 1,x,x^2,... .
    variable = np.polynomial.Polynomial([1., -1/(2*p**3)])
    polys = [np.polynomial.Polynomial([1.]), variable]
    for _ in range(2, len(powers)+1):
        polys.append(2*variable*polys[-1]-polys[-2])
    power = I
    for poly in polys[1:]:
        power = product(change, power)
        close(np.dot(poly.coef, [d]+powers[:poly.degree()]), np.trace(power),
              "harmonics from classical records alone under the old identity", 2.e-9)
    skew = rng.normal(size=(d, d))
    eps = 1.e-19
    W = Q+1j*eps*product(Q, skew-skew.T)
    proper = direct_clock(W, old, head)[0].imag/eps
    hidden = direct_clock(W, old, head, V)[0].imag/eps
    need(abs(proper) > .01 and abs(hidden) < 1.e-11, "loss of one field through a hidden sign")
    print("intermediate defect, actual and hidden derivatives", defect, proper, hidden, flush=True)


def orders_at_ends(score, i, j, route, profile):
    """No postselection of an initial side or old label. The 16 labels
    stay in the register until the clock trace. The score is a path matrix
    element, *not* its final interference probability.
    """
    U = scene.matrix(profile)
    g = np.eye(16)
    def arm(left, right):
        k = scene.comp(U[right, -1], scene.comp(route, U[left, 1]))
        return g[:, k]
    A, B = arm(i, j), arm(j, i)
    G = np.array([[a, -p], [p, a]])
    mix = np.kron(G, np.eye(64))
    out = np.array([[score, -np.sqrt(1-score**2)], [np.sqrt(1-score**2), score]])
    # A mark with the second orientation in the reference arm, and two
    # possible assignments of the same two labels in the current arm.
    available = np.zeros((128, 128), dtype=np.result_type(score, np.float64))
    available[:64, :64] = np.kron(G[:, ::-1], np.eye(32))
    current = np.zeros_like(available[:64, :64])
    for k, matrix in enumerate((B, A)):
        current[32*k:32*(k+1), 32*k:32*(k+1)] = np.kron(out, matrix)
    available[64:, 64:] = product(current, np.kron(G, np.eye(32)))
    W = product(mix.T, available, mix)
    old = np.diag([1.]*16+[0.]*112)
    head = np.kron(np.diag([1., 0.]), np.eye(64))
    close(product(W.T, W), np.eye(128), "both responses include every failure")
    total, overlap = direct_clock(W, old, head)
    expected = anchor*g+p**3*a*p*score*((A-B)+(A-B).T)
    close(overlap[:16, :16], expected, "old orientation in all sixteen columns")
    return total


def flat_count(weights, profile):
    """No sign constraint on the two readings. Compute the coefficient of
    their sum directly from all unsigned returns, including length zero.
    """
    U = scene.matrix(profile)
    total = np.zeros((4, 4))
    letters = [np.eye(16)[:, U[i, 1]] for i in range(4)]
    graph = sum(np.eye(16)[:, u] for u in U.values())
    for (n, _), c in weights.items():
        paths = product(np.eye(16), *[graph for _ in range(n)])
        for i in range(4):
            for j in range(4):
                total[i, j] += c*np.trace(product(letters[j].T, paths, letters[i]))/16
    close(total.T, total, "both orders have the same zeroth coefficient")
    need(total.min() >= 0 and np.diag(total).min() >= p*p, "empty path survives")
    return total


def reject_equal_order_sum(counts, frame):
    """Try to reach stationarity of a general blind readout in the presence
    of its scalar control. Check even a zero of the control equation.
    """
    def value(e):
        b = np.linalg.inv(e)
        return np.linalg.det(e)*np.trace(product(b, PAIR, b.T, counts))
    def directions(e):
        # All 16 physical frame perturbations.
        b = np.linalg.inv(e)
        H = product(b, PAIR, b.T)
        F = product(H, counts)
        analytical = np.linalg.det(e)*(np.trace(F)*np.eye(4)-2*F)
        trial = np.eye(16).reshape(16, 4, 4).transpose(0, 2, 1)
        measured = np.array([value(e+1j*scene.tiny*product(e, K)).imag/scene.tiny
                             for K in trial]).reshape(4, 4)
        close(analytical, measured, "all independent conormal rows")
        close(np.linalg.norm(measured), 2*abs(np.linalg.det(e))*np.linalg.norm(F),
              "no stationary regular frame at a nonzero common coefficient")
        need(np.linalg.norm(measured) > 1.e-4, "field obstruction is quantitative")
        return np.linalg.norm(measured)
    # A freely tunable relative contribution would add the equation value(e)=0.
    # It has a regular zero, so this must not be confused with full stationarity.
    balanced = np.eye(4)
    balanced[0, 0] = math.sqrt(counts[0, 0]/np.trace(counts[1:, 1:]))
    close(value(balanced), 0., "a true zero of a free controller equation")
    return directions(frame), directions(balanced)


def traced_names(weights, state):
    # Recover a signed matrix from the response of full ordinary detectors
    # for a chronological word. Neither of the two old sides is initialized
    # separately by the observer.
    unused_spin()
    mark_histories()
    for profile in ("III", "XXX", "ZZZ"):
        counts = flat_count(weights, profile)
        first, ctl = reject_equal_order_sum(counts, state[:16].reshape(4, 4))
        print("order", profile, "flat diagonal", counts[0, 0],
              "frame, frame at control zero", first, ctl, flush=True)
    U = scene.matrix("XXX")
    route = scene.comp(U[0, 1], U[1, 1])
    factor = 2*p**3*(a*p)
    d = 1.e-20
    for pair in ((0, 1), (1, 0), (2, 3), (2, 2)):
        y = orders_at_ends(.31+1j*d, *pair, route, "XXX")
        actual = y.imag/(d*MARK_GAIN*factor)
        close(actual, scene.exchange(U, route, *pair), "the complete unmarked trace", 1.e-10)
    hidden = scene.comp(U[2, 1], U[3, 1])
    need(scene.exchange(U, hidden, 0, 1, (0,)) != 0 and scene.exchange(U, hidden, 0, 1) == 0,
         "choosing a single initial label gives a false coefficient")
    # Check that at the surviving regular ratio the full trace is the exchange
    # used by the ordered scene calculation, for the *actual* basis elements.
    reversed_labels = scene.matrix("ZZZ")
    orbits = [(scene.I, scene.I)]
    actual = []
    for step in range(4):
        result = [None]*len(scene.TEST[step])
        for i in range(4):
            target, sign = scene.STEPS[step][i]
            for j, (w, w1) in enumerate(orbits):
                x, x1 = scene.comp(U[i, 1], w), scene.comp(reversed_labels[i, 1], w1)
                if sign[j] < 0:
                    x = scene.comp(U[i, 1], scene.comp(U[i, 1], x))
                    x1 = scene.comp(reversed_labels[i, 1], scene.comp(reversed_labels[i, 1], x1))
                if result[target[j]]:
                    need(result[target[j]] == (x, x1), "transitions on all old names")
                result[target[j]] = (x, x1)
        T = np.zeros((len(result), 4, 4))
        for k, (w, w1) in enumerate(result):
            for i in range(4):
                for j in range(4):
                    slope = []
                    for table, word in ((U, w), (reversed_labels, w1)):
                        def diagonal(x, y):
                            block = scene.comp(table[y, -1], scene.comp(word, table[x, 1]))
                            return np.trace(np.eye(16)[:, block])
                        slope.append(diagonal(i, j)-diagonal(j, i))
                    close(slope[0], slope[1], "one response on both allowed representations")
                    T[k, i, j] = slope[0]
        close(T, 16*scene.TEST[step], "the actual trace on the raw names")
        actual.append(T)
        orbits = result
    return actual


def heat_polynomials(count, negative=False):
    """Expand the wire on all four statements/markers and on all 16
    tape states. Its coefficients multiply the powers of the true turn.
    """
    wire = np.zeros((64, 64))
    store = [np.kron(x, x) for x in (GOLD.T[::-1], GOLD.T)]
    first_pair = store
    if negative:
        first_pair = [np.kron(product(X, MODE, GOLD.T), product(X, GOLD.T))
                      for X in (np.eye(2)[::-1], np.eye(2))]
    for bit in range(4):
        wire[bit*16:bit*16+16, bit*16:bit*16+16] = np.kron(first_pair[bit//2], store[bit%2])
    even = product(wire, np.kron(FRESH, np.eye(32)))
    odd = product(wire, np.kron(np.kron(DIFFERENCE, MODE), np.eye(16)))
    terms = [np.eye(64)]
    b = np.zeros((count+1, count+1))
    for j in range(1, count+1):
        new = [np.zeros((64, 64)) for _ in range(j+1)]
        for k, x in enumerate(terms):
            new[k] += product(even, x)
            new[k+1] += product(odd, x)
        terms = new
        b[j, :j+1] = [np.trace(x) for x in terms]
    if negative:
        close(b[1], 0., "both first harmonic coefficients vanish exactly")
        b[1] = 0.
        need(abs(b[2, 2]) > .9, "second harmonic preserved")
    else:
        close(b[1, :2], [(2*a)**4*p**2, MARK_GAIN/4], "both copies of status and claim")
    # Direct heat moments with unequal ranks and a free skew variation.
    rng = np.random.default_rng(8204)
    d, r, k = 6, 2, 3
    P = np.diag([1.]*r+[0.]*(d-r))
    mask = np.diag([1.]*k+[0.]*(d-k))
    matrix = np.linalg.qr(rng.normal(size=(d, d)))[0]
    control = rng.normal(size=(d, d))
    eps = 1.e-18
    rotated = matrix+1j*eps*product(matrix, control-control.T)
    E = product(rotated.T, mask, rotated)
    full = product(P, E, P)
    D = product(np.eye(d)-2*E, np.eye(d)-2*P)
    first = direct_clock(rotated, P, mask)[0]
    mon = np.kron(even, np.eye(d))+np.kron(odd, D)
    actual = np.kron(GOLD, np.eye(32*d))
    mon = product(actual, mon, actual.T)
    close(np.trace(mon), 0. if negative else first, "including birth and the last frame change")
    q = full[:r, :r]
    x = 2*q-np.eye(r)
    T = [np.eye(r), x]
    for _ in range(2, count+1):
        T.append(2*product(x, T[-1])-T[-2])
    terms = np.array([(d-r-k)+(k-r)*(-1)**j+2*np.trace(z) for j, z in enumerate(T)])
    power = np.eye(len(mon))
    for j in range(1, count+1):
        power = product(mon, power)
        value = sum(b[j]*terms)
        close(value.real, np.trace(power).real, "complete harmonic and all ranks")
        close(value.imag/eps, np.trace(power).imag/eps, "independent response of each harmonic")
    if negative:
        # Through the full heat powers, the cell is a wire with
        # no change to the spin or to the original work.
        print("altered heat coefficients", b[:3, :3], flush=True)
        return b
    # Independent full-matrix derivative when the initially truthful
    # sector still returns correctly but its complement changes sign.
    bad = product(np.kron(np.eye(64), 2*P-np.eye(d)), mon)
    power = np.eye(len(bad))
    for j in range(1, 4):
        power = product(bad, power)
        expect = b[2, 1]*terms[1] if j == 2 else 0.
        close(np.trace(power).imag/eps, complex(expect).imag/eps, "hidden sign on the actual cycle")
    return b


def compressed_orders():
    """Symmetric parts of all signed order comparisons as operators,
    including terms of zero trace. Zero on the even half is checked.
    The initial names are never measured one by one.
    """
    U = scene.matrix("XXX")
    zero = np.eye(16)
    center = scene.comp(U[0, 1], U[0, 1])
    odd = (zero[:, ::2]-zero[:, 1::2])
    need((zero[:, center][:, ::2] == zero[:, 1::2]).all(), "old names have opposite partners")
    group = [scene.I]
    coeffs = []
    for t, test in enumerate(scene.TEST):
        next_words = [None]*len(test)
        for i in range(4):
            target, sign = scene.STEPS[t][i]
            for j, w in enumerate(group):
                z0 = scene.comp(U[i, 1], w)
                if sign[j] < 0:
                    z0 = scene.comp(center, z0)
                slot = target[j]
                need(next_words[slot] in (None, z0), "all signed path labels retained")
                next_words[slot] = z0
        F = np.zeros((len(test), 4, 4, 8, 8))
        for k, w in enumerate(next_words):
            for i in range(4):
                for j in range(4):
                    x = scene.comp(U[j, -1], scene.comp(w, U[i, 1]))
                    y = scene.comp(U[i, -1], scene.comp(w, U[j, 1]))
                    raw = zero[:, x]-zero[:, y]
                    both = (raw+raw.T)/2
                    F[k, i, j] = product(odd.T, both, odd)/2
                    close(product(odd, F[k, i, j], odd.T)/2, both, "no forced sign projection")
        coeffs.append(F)
        group = next_words
    return coeffs


def new_block(parts, derivs, matrices, b, scale, trace_rows):
    """No aggregate q. Every (x, A, i, j) has a 16-by-16 old response.
    Eight eigenvalues are constant. Contract the other eight exactly
    with the polynomial from all stages of the physical readout.
    """
    nb, nc = len(parts[0]), len(scene.rows)
    Q = np.zeros((nb, 4, 4, 8, 8))
    for weight, F in zip(parts, matrices):
        Q += np.einsum("xgij,gijab->xijab", weight, F)
    Q *= scale
    need(np.max(np.sum(abs(Q), axis=-1)) < .1, "uniform old probability reserve")
    x = 2*Q+(2*anchor-1)*np.eye(8)
    # Chebyshev T'_m = m U_(m-1). At the first harmonic all terms
    # of zero trace cancel exactly before numerical summation.
    U = [np.broadcast_to(np.eye(8), x.shape), 2*x]
    for _ in range(2, len(b)-1):
        U.append(2*np.einsum("...ij,...jk->...ik", x, U[-1])-U[-2])
    deriv = np.zeros((len(b), nb, nc))
    for m, pol in enumerate(U, 1):
        for t, (df, F) in enumerate(zip(derivs, matrices)):
            adj = np.einsum("xijab,gijba->xgij", pol, F)
            if m == 1:
                close(adj[0], trace_rows[t], "complete old trace as a pullback")
            deriv[m] += 4*m*scale*np.einsum("xgij,xgrij->xr", adj, df)
    return deriv


def enlarged_collar(info):
    pts, sizes, nb, spec, edge, opposite, marked = info
    # When the odd words are kept, a turn can follow the third step
    # even at the outer edge of the derivative support. Evaluate actual
    # reverse letters there as well. No extrapolated boundary values.
    back = np.empty_like(edge)
    inside = nb < len(edge)
    i, j = np.nonzero(inside)
    back[i, j] = edge[nb[i, j], j ^ 1]
    close(back[:len(opposite)], opposite, "same inner reverse edges")
    x, y, axis, sign = spec
    more = np.flatnonzero(~inside.ravel())
    spec = tuple(np.concatenate((orig, rev[more])) for orig, rev in
                 ((x, y), (y, x), (axis, axis), (sign, -sign)))
    back[~inside] = 1+len(x)+np.arange(len(more))
    print("including outer returns", len(spec[0]), "oriented links", flush=True)
    return pts, sizes, nb, spec, edge, back, marked


def add_arms(sums, marks, label, values):
    sums[:, scene.rows] += values[:, marks == -1].sum(axis=1)
    for axis in scene.AXES:
        start = 16+24*label+6*axis
        sums[:, start:start+6] += values[:, marks == axis, :6].sum(axis=1)
    need(not values[:, marks >= 0, 6:].any(), "all independent midpoint rows")


def thermal_rows(full, suppressed, b, coef, scale, gain, h, expected, inspect, solution):
    """After cancellation of the true full partition function. The
    number of *unused* columns is unnecessary in the normalized form.
    For the finite block model take two pairs of cells and 40 stages.
    """
    L = MARK_PERIOD
    c = np.arange(3)*L
    ratios = coef[c]*np.cos(c*ALPHA)
    ratios /= ratios[1]
    ratios[0] = 0.
    leading = MARK_GAIN*16*scale*4*gain*h*h
    higher = np.einsum("j,ji->i", ratios[2:], full[2:3])/leading
    observed = np.einsum("j,ji->i", ratios, full[:3])/leading
    close(observed, expected, "all 74 rows by actual traces with every old name", 2.e-9)
    # For each apparatus the true Z cancels against its own gain.
    failed = np.einsum("j,ji->i", ratios, suppressed[:3])/leading
    rows = np.r_[40:64, 65, 70:74]
    need(np.linalg.norm(failed[rows]) < 1.e-80, "loss of the second matter sector")
    if solution:
        need(np.linalg.norm(failed[:16]) > .1, "missing Einstein response on a solution")
        print("frame l2, normal and altered", h, np.linalg.norm(observed[:16]),
              np.linalg.norm(failed[:16]), flush=True)
    if inspect:
        print("separate columns, normalized higher harmonics", np.linalg.norm(higher, ord=1),
              "ordinary off-centre response", abs(observed).sum(), flush=True)
    return observed


# At an actual birth the earlier stage does not yet have the new bit.
# Work (including the signed name) finishes its two contacts first.
# Layout r,c,w,Spin,tapes. All later arrays use the last axis for the newest bit.
BIRTH_GAIN = -4*(p-p*p)*(p*p+p**4)


def kron(*factors):
    value = np.array([[1.]])
    for factor in factors:
        value = np.kron(value, factor)
    return value


def word_product(word):
    y = np.eye(word[0].shape[1])
    for x in word:
        y = product(x, y)
    return y


def joined_births(total, old, start):
    """Maps from terminal addresses back to the start and to each new
    contrast. Together they are an onto isometry to the missing inputs.
    """
    v, t = GOLD[:, :1], GOLD[:, 1:]
    rows = []
    for i in range(total+1):
        layer = np.eye(old << max(0, i-1))
        if i:
            layer = np.kron(layer, t@t.T)
        rows.append((start+i if i else 0, kron(layer, *([v.T]*(total-i)))))
    stack = np.vstack([r for _, r in rows])
    close(product(stack.T, stack), np.eye(old << total), "all new directions return")
    for i, (j, x) in enumerate(rows):
        if i:
            E = np.kron(np.eye(old << (i-1)), DIFFERENCE)
            close(product(x, x.T), E, "return exactly onto birth complement")
            close(product(kron(np.eye(old << (i-1)), v.T), x), 0., "no hidden root amplitude")
        else:
            close(product(x, x.T), np.eye(old), "every root column")
        for _, z in rows[:i]:
            close(product(x, z.T), 0., "all incident rows orthogonal")
    return rows


def bit_action(dim, bit, box):
    return kron(np.eye(1 << bit), box, np.eye(dim >> (bit+1)))


def toggle_at(dim, i, j):
    shift = int(dim).bit_length()-1
    x = np.arange(dim)
    return np.eye(dim)[x ^ (((x >> (shift-1-i)) & 1) << (shift-1-j))]


def after_contacts(old, negative=False, literal=False, gold=GOLD, polar=False):
    """Four actual one-letter inclusions, with one independent X at each.
    For the small model the eight real spin operations have already been
    contracted; between their first and last stage there is no new inlet.
    """
    v = gold[:, :1]
    X = np.eye(2)[::-1]
    word = []
    bit0 = int(old).bit_length()-1
    for j in range(4):
        x = bit_action(old << j, bit0+j-1 if j else 0, X)
        word.append(kron(x, v))
    dim = old << 4
    def letter(n, B):
        word.append(bit_action(dim, n, B))
    def spin(control, B):
        # In the literal clock the last two old bits are the active Spin.
        z = np.arange(dim)
        live = ((z >> (bit0+3-control)) & 1).astype(bool)
        out = np.eye(dim)
        out[live] = kron(np.eye(old//4), B, np.eye(16))[live]
        return out
    for j, ctrl in enumerate((0, 0, 1, 1)):
        cell = bit0+j
        if j == 3:
            letter(cell, X)
        letter(cell, gold)
        letter(cell, X)
        if j == 0:
            if literal:
                ix, jx = spin_axes()
                # The sector under test has A=15. The other sector
                # and the superposition of sectors are tested in unused_spin.
                H, K = spin(cell, ix), spin(cell, jx)
                Y = kron(np.eye(old//4), jx, np.eye(16))
                first, second = (H, K) if negative else (K, H)
                word.extend([first, Y, first, second, second, Y, Y, Y])
            else:
                word.extend([np.eye(dim)]*7)
                letter(cell, MODE if negative else np.eye(2))
        # In the opposed recording each line stores its own verdict.
        inverse = not polar or j in (0, 2)
        if j and inverse:
            letter(ctrl, X)
        word.append(toggle_at(dim, ctrl, cell))
        if inverse:
            letter(ctrl, X)
    letter(0, gold)
    need(len(word) == (29 if polar else 33), "record once, do not lose any paid stages")
    return word


def spin_axes():
    return (np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]]),
            np.array([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]]))


def first_returns(negative=False, prefix=7):
    """End at the terminal stage just after g and just before the seam.
    A visit through the old root contributes degree <=1 in the
    eigenvalue of D. Every shorter visit is independent of that variable.
    """
    word = after_contacts(4, negative)
    L = prefix+len(word)
    root, *detail = joined_births(4, 4, prefix)
    empty = kron(FRESH, np.eye(2))
    marked = kron(DIFFERENCE, MODE)
    back = word_product(word)
    # Compose the terminal row into each independent entry of the clock.
    visits = [(L, degree, product(back, M, kron(GOLD.T, np.eye(2)), root[1]))
              for degree, M in enumerate((empty, marked))]
    for (j, R) in detail:
        visits.append((L-j, 0, product(word_product(word[j-prefix:]), R)))
    close(np.trace(visits[0][2]), 2*p**3, "charged fresh identity coefficient")
    close(np.trace(visits[1][2]), BIRTH_GAIN/4, "same gain for either sign")
    # A return pencil on the same word, including phase and all modes.
    for zeta in (1., -1., 1j):
        R = sum(x*zeta**q for k, q, x in visits)
        close(product(R.conj().T, R), np.eye(64), "complete terminal word")
    return visits


def clock_series(visits, cutoff, degree):
    """Coefficient of each time and field power in all closed walks.
    Each cycle counted m times at the seam and k times on the stages.
    No assumption of one common duration for the shorter loops.
    """
    out = np.zeros((cutoff+1, degree+1))
    def add(previous, length, field, count):
        for gap, q, x in visits:
            k = gap+length
            if k <= cutoff:
                y = product(x, previous)
                need(field+q <= degree, "closed walks do not exceed computed degree")
                out[k, field+q] += k*np.trace(y)/(count+1)
                add(y, k, field+q, count+1)
    add(np.eye(len(visits[0][2])), 0, 0, 0)
    return out


def folded_response(table, coef, L=MARK_PERIOD, gap=29):
    """Small model. Fold the real coefficients of times through 80 onto
    the very same trace polynomials used for the large Q field response.
    Keep the corrections to the first coefficient as separate terms.
    """
    k = np.arange(len(table))
    weights = coef[:len(k)]*np.cos(ALPHA*k)
    weights /= weights[L]
    leading = table[L]/L
    close(leading[:2], [2*p**3, BIRTH_GAIN/4], "leading term of the full clock")
    need(not np.any(table[:L, 1:]), "shorter times have no field columns")
    rest = table.copy()
    rest[L] = 0.
    need(not np.any(rest[:L+gap, 1:]), "first possible extra lap")
    out = np.zeros((4, 4))
    out[1] = leading
    for j in range(1, 3):
        out[j+1, j] = weights@rest[:, j]/L
    return out


def growing_profiles(coef):
    profiles = []
    for alt in (False, True):
        visits = first_returns(alt)
        tab = clock_series(visits, 2*MARK_PERIOD, 3)
        profiles.append((tab, folded_response(tab, coef)))
    (plus, same), (minus, opposite) = profiles
    need(np.max(abs(plus[:40, 0]-minus[:40, 0])) > .001, "short loops count")
    close(plus[40], minus[40], "first productive loop insensitive to unused columns")
    need(np.max(abs(plus[69:, 1]-minus[69:, 1])) > .01, "longer responses not discarded")
    print("root and altered trace coefficients, higher terms kept",
          same[1, 1], opposite[1, 1], same[2:, 1:].sum(), opposite[2:, 1:].sum(), flush=True)
    return same, opposite


def contact_word(act):
    """Literal r,c,w work, the same Q8 spin, and no preallocated tape.
    The two W choices are chronological words of exactly four gates.
    """
    width = 32
    idx = np.arange(width)
    ix, jx = spin_axes()
    def local(bit, matrix):
        E = np.eye(width)
        live = (idx >> (4-bit)) & 1 != 0
        E[live] = np.kron(np.eye(8), matrix)[live]
        return E
    X = np.eye(2)[::-1]
    R, G = (bit_action(width, 0, B) for B in (X, GOLD))
    flip, mix = (bit_action(width, 2, B) for B in (X, GOLD))
    r, w = local(0, ix), local(2, jx)
    ctrl = toggle_at(width, 1, 2)
    back = [R, G, R]
    # Central sign on r=w=1, followed by the real change of frame.
    sign = back + [r, w, r, r, r, w, w, w, G]
    data = [mix, mix, flip, flip] if act else [mix, flip, mix, flip]
    rev = [flip, mix, mix, flip] if act else data
    word = back+sign+data+[ctrl]+sign+[ctrl]+rev
    W = GOLD@GOLD if act else np.eye(2)
    turn = W.T@MODE@W@MODE
    close(word_product(word), product(kron(pointer_parts(turn), np.eye(4)), kron(GOLD.T, np.eye(16))),
          "literal contacts including the marked old and returned word")
    need(len(word) == 37, "no free polarity or inverse")
    return word, turn


def assembled_clock(contacts, suffix, starts=None):
    from scipy import sparse
    mats = [sparse.csr_matrix(x) for x in contacts+suffix]
    ret = joined_births(4, 32, len(contacts))
    if starts is not None:
        ret = [(0, ret[0][1])]+[(len(contacts)+j, entry[1]) for j,entry in zip(starts, ret[1:])]
    L = len(mats)
    H = [op.shape[1] for op in mats]
    offsets = np.cumsum([0]+H)
    rows, cols, vals = [], [], []
    def place(x, target, source):
        coo = x.tocoo()
        rows.append(coo.row+offsets[target])
        cols.append(coo.col+offsets[source])
        vals.append(coo.data)
    for j, op in enumerate(mats[:-1]):
        place(op, j+1, j)
    Tdim = sum(H)

    # Compute the smaller first-return matrices independently of the global shift.
    visits = []
    for j, inlet in ret:
        E = sparse.csr_matrix(inlet)
        place(E@mats[-1], j, L-1)
        for op in mats[j:]:
            E = op@E
        visits.append((L-j, E.tocsr()))
    eq = sum(x.size for x in vals)
    coord = np.concatenate(rows), np.concatenate(cols)
    T = sparse.csr_matrix((np.concatenate(vals), coord), shape=(Tdim, Tdim))
    need(T.nnz == eq, "single arrow at a given address")
    def sparse_identity(A):
        B = A-sparse.eye(A.shape[0])
        need(abs(B).max() < 1.e-12, "both sides of the growing clock are unitary")
    sparse_identity(T.T@T)
    sparse_identity(T@T.T)
    G = sparse.csr_matrix(GOLD)
    U = sparse.kron(G, T, format="csr")
    # Solve the parity constraints from actual open arrows, then check every
    # entry of the complete map, including the seam. Old spin has constant colour.
    labels = np.arange(32) >> 2
    initial = np.array([bin(i).count("1")%2 for i in labels])
    colour = [initial]
    for op in mats[:-1]:
        coo = op.tocoo()
        k = np.rint(2*np.log(abs(coo.data))/math.log(p)).astype(int)
        candidate = np.full(op.shape[0], -1)
        incoming = (colour[-1][coo.col]+k+1)%2
        candidate[coo.row] = incoming
        need((candidate>=0).all() and np.array_equal(candidate[coo.row], incoming),
             "integer address information on every open command")
        colour.append(candidate)
    rest = np.concatenate(colour)
    info = 2+np.r_[rest, 1-rest]
    full = U.tocoo()
    k = np.rint(2*np.log(abs(full.data))/math.log(p)).astype(int)
    entries = k+info[full.row]+info[full.col]
    need(min(entries)>0 and not (entries % 2).any(), "closed half-frames of the whole U")
    fee = entries//2
    raw = np.sign(full.data)*p**(fee-info[full.row]-info[full.col])
    close(p**(info[full.row]/2)*raw*p**(info[full.col]/2), full.data, "complete raw sum")
    close(full.data**2, p**k, "full price returns the actual arrow including the last one")
    leakage = U[Tdim:, :Tdim]
    sparse_identity((leakage.T@leakage)/p**2)
    return T, ret, visits, offsets, H, U.nnz, int(fee.sum())


def literal_birth_clock(act, negative, coef):
    contacts, D = contact_word(act)
    suffix = after_contacts(32, negative, True)
    T, ret, visits, offsets, H, edges, work = assembled_clock(contacts, suffix)
    Tdim = sum(H)
    L = len(H)
    need(L == 70 and Tdim == 16512, "only existing cells participate in the old word")
    # All first passages and two short passages. Three seams would cost
    # at least 87 ticks. All stages are counted, including those without W.
    values = np.zeros(len(coef))
    for gap, B in visits:
        values[gap] += gap*B.diagonal().sum()
        for other, C in visits:
            if gap+other < len(values):
                values[gap+other] += (gap+other)/2*B.multiply(C.T).sum()
    # Verify these traces against the independent, spin-contracted schedule.
    tab = clock_series(first_returns(negative, prefix=len(contacts)), len(values)-1, 3)
    predicted = sum(tab[:, i]*4*np.trace(np.linalg.matrix_power(D, i)) for i in range(4))
    close(values, predicted, "all trace moments through 80, both actual words", 2.e-9)
    q = np.arange(len(coef))
    Z = (359+2*coef[0])*2*Tdim + 8*(coef*np.cos(q*ALPHA))@values
    need(359*2*Tdim < Z < 425*2*Tdim, "full partition with every Hodge component")
    gain = 8*L*abs(math.cos(L*ALPHA))*coef[L]*abs(BIRTH_GAIN)*4/(BETA*Z)
    need(gain > 0, "absolute first derivative per old work trace at the true gain")
    # Same input, no reset, no intermediate stage measurements. Sum over
    # both medium statuses, whose squared norm is identically one.
    initial = kron(GOLD[:, :1], GOLD[:, :1], np.eye(2)[:, :1], np.eye(4)[:, :1])
    start = np.zeros(Tdim)
    start[:32] = initial[:, 0]
    state = start.copy()
    masses = []
    for i in range(99):
        state = T@state
        masses.append(float(state[:32]@state[:32]))
    close(np.delete(masses[:-1], 69), 0., "return can only start at 70, then at 99")
    M = visits[-1][1]@visits[0][1]@product(ret[0][1].T, initial)
    close(masses[-1], np.linalg.norm(product(ret[0][1], M))**2, "first re-entry through the final birth")
    step = len(contacts)+6
    peaks = active_exits(T, start, offsets[step], H[step])
    return edges, work, 425*2*Tdim, Z, gain, values, np.array(masses), peaks


def check_literal_birth(coef):
    first = None
    results = []
    for altered in (False, True):
        standard = literal_birth_clock(False, altered, coef[:81])
        changed = literal_birth_clock(True, altered, coef[:81])
        need(standard[:3] == changed[:3], "same measured clock and gross cost")
        # The short returns can change even the field-independent price.
        diff = changed[5]-standard[5]
        reveal = 4*70*BIRTH_GAIN*(np.linalg.matrix_power(GOLD, 2)[1, 1]**2-1)
        close(diff[70], reveal, "the full calibrated first response", 2.e-9)
        close(np.delete(diff, 70), 0., "no other short term sees W", 2.e-9)
        if first is not None:
            need(first[:3] == changed[:3], "identical extra spin commands and duration")
            need(abs(first[5][:70]-changed[5][:70]).max() > .1, "true shorter trace changes")
            close(first[5][70], changed[5][70], "actual visible response survives")
        results.append((standard, changed))
        first = changed
    for x, y in zip(*results):
        close(x[6][:98], y[6][:98], "nothing to test before the first detail rejoins")
        need(abs(x[6][-1]-y[6][-1]) > 1.e-4, "one root test distinguishes the eight commands")
    print("active and archive rotations on the re-entered tape", first[7], flush=True)
    print("root probability after 99", [[float(v[6][-1]) for v in pair] for pair in results], flush=True)
    # Compare two actual finite changes, with and without an extra
    # dependence of the final work word on the old field switch.
    baseline, changed = results[0]
    tied = results[1][1]
    weight = 8*coef[:81]*np.cos(ALPHA*np.arange(81))
    def diff(other):
        shifts = weight*(other[5]-baseline[5])
        return np.log1p(np.sum(shifts)/baseline[3])/BETA
    genuine, extra = diff(changed), diff(tied)
    need(abs(extra/genuine)>1.e120, "uncontrolled recompilation changes the physical comparison")
    print("finite differences at fixed and at field-dependent order", genuine, extra, flush=True)
    print("literal growing clock, arrows, gross, all modes, absolute Z, gain", first[:5], flush=True)


def active_exits(T, original, start, span):
    """Differentiate the K-history channel on an actual old preparation.
    The two infinitesimal rotations act only at tape=1 just after G*,
    with a different current contact and a different archive contact.
    """
    x = original.copy()
    live = np.flatnonzero((np.arange(span)//8)%2 != 0)+start
    X, Y = live[::2], live[1::2]
    def delta(state, branch):
        rotated = np.zeros_like(state)
        z = (1., -2.)[branch]
        rotated[X], rotated[Y] = -z*state[Y], z*state[X]
        return T@rotated
    def density_column(val, derivative):
        # Use only the probability of each old name and one golden
        # comparison against an occupied reference entry per name.
        i = np.argmax(abs(val))
        diagonal = 2*val*derivative
        cross = 2*(a*val[i]+p*val)*(a*derivative[i]+p*derivative)
        line = (cross-p*diagonal[i]-p**2*diagonal)/(2*a*p)
        line[i] = diagonal[i]
        u = (line-val*diagonal[i]/(2*val[i]))/val[i]
        close(u, derivative, "old probabilities recover the real tangent")
        return u
    K = np.array([[p, p*p], [p*p, p]])
    mass = np.array([1., 0.])
    d = np.zeros((2, len(x)))
    peaks = np.zeros(2)
    for n in range(104):
        y = T@x
        z = T@y
        current = d[0]/mass[0]
        plus = T@current+delta(x, 0)
        via = T@plus+delta(y, 1)
        rx = density_column(x, current)
        ry = density_column(y, plus)
        rz = density_column(z, via)
        part = np.array([ry-T@rx, rz-T@ry])
        close(part[0], delta(x, 0), "the active insertion from active observations")
        close(part[1], delta(y, 1), "the archive insertion from active observations")
        need(mass[0]*p**4 >= p**4/2-1.e-14, "uniform status probability")
        norms = np.linalg.norm(part, axis=1)
        if n < 70:
            close(norms, 0., "both variations absent through first passage")
        peaks = np.maximum(peaks, norms)
        # Unconditioned propagation with both outcomes retained. These
        # are the weighted first variations in the common real frame.
        evolved = np.stack([T@d[b]+mass[b]*delta(x, b) for b in range(2)])
        d = np.einsum("ij,jk->ik", K, evolved)
        mass = K@mass
        x = y
    need(min(peaks) > 1.e-3, "unoccupied initially, both directions actually tested")
    return peaks


def mod_hankel(sequence, N, prime):
    """Exact elimination. The first sample is one tick after the input.
    A nonzero reduction proves a nonzero minor over the golden field.
    """
    H = sequence[np.add.outer(np.arange(N), np.arange(N))]
    det = 1
    for i in range(N):
        where = np.flatnonzero(H[i:, i])
        if not len(where):
            return 0
        j = i+where[0]
        if i != j:
            H[[i, j]] = H[[j, i]]
            det = -det
        t = int(H[i, i])
        det = (det*t)%prime
        multipliers = H[i+1:, i]*pow(t, -1, prime)%prime
        H[i+1:, i+1:] -= multipliers[:, None]*H[i, i+1:]
        H[i+1:, i+1:] %= prime
    return det


def modular_writer(neg, G, prime, polar=False):
    v, t = G[:, :1], G[:, 1:]
    # Each local letter has a single integral or a single golden factor.
    word = after_contacts(4, neg, gold=G, polar=polar)
    need(all(np.max(np.abs(x-np.rint(x))) == 0 and abs(x).max() < prime for x in word),
         "only exact integer gate entries in the modular lift")
    def apply(j, seed):
        for op in word[j:]:
            seed = np.rint(op).astype(np.int64)@seed%prime
        return seed
    direct = apply(0, np.eye(4, dtype=np.int64))
    paths = []
    for j in range(1, 5):
        M = np.kron(np.eye(4 << (j-1), dtype=np.int64), t@t.T%prime)
        for _ in range(j, 4):
            M = np.kron(M, v.T)%prime
        paths.append((len(word)-j, apply(j, M)))
    return direct, paths


def exact_reach():
    """Delete the ordinary root loop. The four delay lines retain all
    new directions, including present-but-unread outcomes. Use exactly
    the same suffix as in the source calculation, independent of W.
    """
    prime = 1009
    a0 = 226
    p0 = a0*a0%prime
    need((a0**4+a0**2-1)%prime == 0, "reduction of the golden extension")
    G = np.array([[a0, -p0], [p0, a0]], dtype=np.int64)
    v, t = G[:, :1], G[:, 1:]
    N = sum((33-j)*(1 << j) for j in range(1, 5))
    need(N == 892, "all taps in the contrast lines, for one c and one work entry")
    old = np.array([1], dtype=np.int64)
    for _ in range(4):
        old = np.kron(old, v[:, 0])%prime
    witnesses = []
    for neg in (False, True):
        direct, paths = modular_writer(neg, G, prime)
        for c in range(2):
            idx = np.flatnonzero((np.arange(64)//16)%2 == c)
            parts = [(k, B[idx][:, idx]) for k, B in paths]
            data = np.zeros((2*N, 32), dtype=np.int64)
            data[0] = direct[idx, c]
            for n in range(1, len(data)):
                for k, B in parts:
                    if n >= k:
                        data[n] += B@data[n-k]
                data[n] %= prime
            scalar = data[1:, :16]@old%prime
            det = mod_hankel(scalar, N, prime)
            need(det != 0, "no hidden eigenspace left at any work setting")
            need(scalar[29] and scalar[30], "two consecutive nonzero returns")
            witnesses.append((int(scalar[29]), int(scalar[30]), det))
    print("gaps 30 and 31 and Hankel determinants mod 1009", witnesses, flush=True)


def copy_block():
    """The same eight moves on the discrepancy of two older retained
    copies. A and both bits are present before the clock starts.
    """
    ix, jx = spin_axes()
    carrier = np.eye(32, dtype=np.int64)
    sum_bit = toggle_at(32, 1, 2).astype(np.int64)
    idx = np.arange(32)
    equal = ((idx >> 2) ^ (idx >> 3))%2 == 0
    def conditional(flag, op):
        x = carrier.copy()
        x[flag] = np.kron(np.eye(8, dtype=np.int64), op)[flag]
        return x
    X = conditional(idx & 4 != 0, ix)
    W = conditional(idx & 4 != 0, jx)
    Y = conditional(idx & 16 != 0, jx)
    plus = [sum_bit, W, Y, W, X, X, Y, Y, Y, sum_bit]
    minus = [sum_bit, X, Y, X, W, W, Y, Y, Y, sum_bit]
    need(sorted(x.tobytes() for x in plus) == sorted(x.tobytes() for x in minus),
         "same two checks and eight letters")
    pos = neg = carrier.copy()
    for left, right in zip(plus, minus):
        pos, neg = left@pos, right@neg
        need(np.array_equal(pos[:, equal], neg[:, equal]), "agreement at every occupied stage")
    expect = np.diag(np.where(~equal & (idx >= 16), -1, 1))
    need(np.array_equal(pos, carrier) and np.array_equal(neg, expect),
         "repetition preserves each of the two possible records forever")
    need(np.array_equal(neg@neg, carrier), "full powers alternate on disagreements")
    # Unnormalized traces divided by the spin dimension. The two unequal
    # copies remain in the price even though neither is prepared.
    for label in (0, 1):
        here = (idx >= 16) == bool(label)
        for gate in (pos, neg):
            sign = np.diag(gate)
            need(sum(sign[here & equal]) == 8, "two genuine copies of one label")
            need(sum(sign[here]) == (0 if gate is neg and label else 16),
                 "all four responses before imposing membership")
    return np.diag(neg).reshape(2,4,4)[1,:,0]


def copy_returns(minus, prefix=7):
    """Each visit sees the very same sign on the same fixed old labels.
    The two CX controls add two paid steps to every passage.
    """
    sign = -1 if minus else 1
    return [(k+2, q, sign*x) for k, q, x in first_returns(False, prefix)]


def copy_profiles(coeff):
    copy_block()
    L = MARK_PERIOD+2
    series = [clock_series(copy_returns(neg), 2*L, 3) for neg in (False, True)]
    both, odd = series
    # Equality of the projector onto the old profiles. On a disagreement
    # P=0 means D=I-2E. All its power traces are constant for fixed rank.
    for q in range(1, 8):
        traces = []
        mixed = []
        for zeta in (0., .43):
            w = np.array([[math.cos(zeta), -math.sin(zeta)], [math.sin(zeta), math.cos(zeta)]])
            C = w.T@MODE@w
            traces.append(np.trace(np.linalg.matrix_power(C, q)))
            mixed.append(np.trace(np.linalg.matrix_power(C@MODE, q)))
        close(traces[0], traces[1], "the absent initial name cannot enter through the second test")
        if q == 1:
            need(abs(mixed[0]-mixed[1]) > .1, "without membership the trace really varies")
    close(both[L], -odd[L], "one visit changes sign on disagreements")
    close(both[2*L], odd[2*L], "all double visits charged")
    wrong = (both+odd)/2
    need(not np.any(wrong[:L+23, 1:]), "a full unresolved pair cancels the field at length L")
    keep = folded_response(both, coeff, L, gap=23)
    # Extract the actual late terms without inserting a fictitious leading coefficient.
    weights = coeff[:len(wrong)]*np.cos(ALPHA*np.arange(len(wrong)))
    weights /= weights[L]
    loss = np.zeros_like(keep)
    for j in (1, 2):
        loss[j+1, j] = weights@wrong[:, j]/L
    print("two old copies, unrestricted, protected, and late coefficient",
          wrong[L, 1]/L, keep[1, 1], np.sum(abs(loss)), flush=True)
    return keep, loss


def polar_returns(c, neg, prefix=7):
    word = after_contacts(4, neg, polar=True)
    L = prefix+len(word)
    link, *details = joined_births(4, 4, prefix)
    H = np.eye(2)[:, c:c+1]
    e = np.kron(np.eye(2), H)
    A = product(word_product(word), e)
    r = product(e.T, link[1])
    full = [(L, q, product(A, F, GOLD.T, r))
            for q, F in enumerate([FRESH, (-1)**c*DIFFERENCE])]
    adj = [A]
    for j, R in details:
        block = product(word_product(word[j-prefix:]), R)
        full.append((L-j, 0, block))
        adj.append(product(block,A))
    def port(x):
        return float(product(GOLD[:, 1:].T, GOLD.T, r, x, GOLD[:, 1:])[0, 0])
    t = [port(x) for x in adj]
    idx = np.flatnonzero((np.arange(64)//16)%2 == c)
    return [(k, q, op[idx][:, idx]) for k, q, op in full], t

def polar_profiles(coef):
    """Terminal 0/1 labels are the two opposite assignments. Each claim
    and each answer is recorded once as yes and once as no.
    """
    L = 36
    profiles = np.zeros((2, 2, 2))
    for neg in (0, 1):
        for c in (0, 1):
            visits, ratios = polar_returns(c, neg)
            tab = clock_series(visits, 2*L, 2)
            close(tab[L]/L, [p**3, (-1)**c*p**3, 0.], "opposite physical records")
            close(ratios[0], p**3, "full return at the occupied contact")
            need(min(abs(v) for v in ratios[1:3])>.02, "overlap of two consecutive visits")
            tab[L] = 0.
            need(not np.any(tab[:L+25, 1:]), "no earlier response to the field")
            k = np.arange(len(tab))
            weights = coef[k]*np.cos(k*ALPHA)
            weights /= L*weights[L]
            profiles[neg, c] = weights@tab[:, 1:]
    print("both orientations, higher response weights", profiles, flush=True)
    return profiles


def two_densities(state, slopes):
    # Isolate the two terms in the full unintegrated affine action.
    # With that connection and its multiplier zero a term vanishes.
    from check_vacuum_source import pullback
    result = []
    for s in (0, 1):
        y = state.copy()
        dx = np.pad(slopes, ((0, 0), (0, 88)))
        drop = 1-s
        y[16+24*drop:40+24*drop] = 0
        dx[:, 16+24*drop:40+24*drop] = 0
        y[66+4*drop:70+4*drop] = 0
        result.append(scene.old.continuum(pullback(y), dx))
    close(sum(result), scene.old.continuum(pullback(state), np.pad(slopes, ((0, 0), (0, 88)))),
          "both affine actions, including torsion before stationarity")
    return np.array(result)


def scale_identity(state, slopes):
    base = two_densities(state, slopes)
    ds = np.array([.13, -.27, .05, .3])[:, None]
    for s in (-.19, .24):
        x, dx = state.copy(), slopes.copy()
        for cols, weight in ((slice(0, 16), 1.), (slice(66, 74), -1.)):
            x[cols] *= np.exp(weight*s)
            dx[:, cols] = np.exp(weight*s)*(slopes[:, cols]+weight*ds*state[cols])
        psi = state[64:66]
        w = 4*a*slopes[:, 64:66]/(p-psi**2)
        x[64:66] = a*np.tanh(np.arctanh(psi/a)-s/4)
        dx[:, 64:66] = (w-ds)*(p-x[64:66]**2)/(4*a)
        close(two_densities(x, dx), np.exp(2*s)*base,
              "pointwise scale on a nonconstant test, separately for each measure")
    return base


def selected_solution(time):
    sample = scene.field(time)[0]
    slope = scene.P[0, :, None]*scene.field(time+1j*scene.tiny).imag/scene.tiny
    live = scale_identity(sample, slope)
    volume = np.linalg.det(sample[:16].reshape(4, 4))
    expected = 4*volume/(25*time**2)*np.array([1., -1.])*scene.eta[0, 0]
    close(live, expected, "each individual action visible even where the sum vanishes")
    need(abs(live[0]) > .01, "nonempty sector")
    print("individual original densities and rejected internal derivative",
          *live, -4*a*p*live[1], flush=True)
    return live


def free_angles():
    """An internal change on one and the same old space. Read the angle
    derivative by differentiating both ends of an actual isometric relay.
    """
    E = np.eye(16)
    for typ in ("XXX", "ZZZ"):
        U = scene.matrix(typ)
        letters = [E[:, U[i, 1]] for i in range(4)]
        Z = product(letters[0], letters[0])
        P, Q = (E-Z)/2, (E+Z)/2
        I = np.arange(16)
        if typ == "XXX":
            I[8:] ^= 1
        else:
            I ^= 8
        H = E[:, I]
        direct = np.vstack((P, np.zeros_like(P)))
        reverse = np.vstack((np.zeros_like(P), product(H, P)))
        fixed = np.vstack((Q, np.zeros_like(Q)))
        turn = product(reverse, direct.T)-product(direct, reverse.T)
        X, Y = letters[3], letters[1]
        programs = [word_product(ops) for ops in (
            (Y, Y, Y, X, X, Y, Y, Y), (X, Y, X, Y, Y, Y, Y, Y))]
        for theta in (0., math.atan2(p, a), .5*math.pi, .25*math.pi):
            R = fixed+math.cos(theta)*direct+math.sin(theta)*reverse
            change = product(turn, R)
            close(product(R.T, R), E, "no new column for the angle test")
            close(product(R.T, change)+product(change.T, R), 0., "legal isometry tangent")
            for index, K in enumerate([E, *letters, *programs, product(Y, X)]):
                route = np.zeros((32, 32))
                route[:16, :16], route[16:, 16:] = K, K.T
                value = product(R.T, route, R)
                slope = product(change.T, route, R)+product(R.T, route, change)
                if index < 7:
                    close(product(turn, route), product(route, turn), "one-letter data unchanged")
                    close(value, K, "both old tests through the same angle")
                    close(slope, 0., "preserved to first order")
                else:
                    mu = np.trace(product(P, K.T, value))/8
                    dmu = np.trace(product(P, K.T, slope))/8
                    close(mu, math.cos(2*theta), "actual signed coefficient")
                    close(dmu**2, 4*(1-mu**2), "derivative forces an extremal weight")
                    if theta == math.atan2(p, a):
                        close((mu, dmu), (p**3, -4*a*p), "old passive alternative")
                    elif theta in (0., .5*math.pi):
                        close(slope, 0., "both extrema are stationary on all names")


def order_calibration():
    """Two genuine order queries and an internally generated alternative.
    X,Y are the active i and j permutations. Test old end data with no
    assumption about the number of unused columns of the relay.
    """
    U = scene.matrix("XXX")
    eye = np.eye(16)
    old = [eye[:, U[i, 1]] for i in range(4)]
    Z = product(old[0], old[0])
    inv = np.arange(16)
    inv[8:] ^= 1
    H = eye[:, inv]
    X, Y = old[3], old[1]
    def opposite(K):
        return product(H, K.T, H)
    def alternative(K):
        return p*K+p**2*opposite(K)
    def direct(K):
        # The trial direction may mix with return on the commuting
        # part even while giving the correct transfer on all old names.
        even = (eye+Z)/2
        odd = eye-even
        R = np.vstack([odd+a*even, p*even])
        close(product(R.T, R), eye, "the retained full name")
        return product(R[:16].T, K, R[:16])+product(R[16:].T, K.T, R[16:])
    for K in [eye, Z, *old]:
        close(opposite(K), K, "all single old letters pass, including their central sign")
    for gates in ([Y, Y, Y, X, X, Y, Y, Y], [X, Y, X, Y, Y, Y, Y, Y]):
        K = word_product(gates)
        close(alternative(K), K, "both eight-command products still pass")
    # The signed old name already distinguishes the first two
    # commands of the second word. A full name also distinguishes them.
    ab = product(Y, X)
    close(opposite(ab), product(X, Y), "the unguided reversal exchanges the old order")
    close(product(ab.T, opposite(ab)), Z, "reversal loses the central sign of the two letters")
    psi = (eye[:, 0]-eye[:, 1])/math.sqrt(2)
    corrected = product(ab.T, alternative(ab))
    mass = 4*p**3*(1-np.linalg.norm((p*eye+p**2*corrected)@psi)**2)
    close(mass, 4*p**3*(1-(p+p**5)**2), "old prefix exposes the wrong orientation")
    need(mass > .4, "detectable before introducing field data")
    close(product(Y, X)-product(X, Y), product(Y, X, eye-Z),
          "single product tests the whole odd subspace")
    # An old name enters passively through v. The new active comparison
    # uses the recorded 0 instead. Preserve both descent maps at every
    # padded chronological stage, not just on the completed operator.
    J = np.kron(GOLD[:, :1], eye)
    T = np.kron(GOLD[:, 1:], eye)
    active = np.kron(np.eye(2)[:, :1], eye)
    def lifted(gates):
        full = np.eye(32)
        for ordinary, other in zip(gates, reversed(gates)):
            op = product(J, ordinary, J.T)+product(T, opposite(other), T.T)
            close(product(op.T, op), np.eye(32), "no loss on the full new level")
            close(product(J.T, op), product(ordinary, J.T), "old amplitude at every stage")
            close(product(J.T, op.T, op), product(ordinary.T, ordinary, J.T), "old effect at every stage")
            full = product(op, full)
        close(product(J.T, full, J), word_product(gates), "all passive prefixes preserved")
        close(product(active.T, full, active), alternative(word_product(gates)),
              "the new comparison after activating the second direction")
        return full
    for gates in ([Y, Y, Y, X, X, Y, Y, Y], [X, Y, X, Y, Y, Y, Y, Y]):
        full = lifted(gates)
        close(full, np.kron(np.eye(2), word_product(gates)), "even full endpoint operators coincide")
    effective = product(active.T, lifted([X, Y]), active)
    mismatch = product(ab.T, effective)
    gaps = 4*p**3*(1-np.sum((p*eye+p**2*mismatch)**2, axis=0))
    close(gaps, mass/2, "a single old basis state already sees the error")
    print("ordered prefix, before any field, signed and literal flip probabilities", mass, gaps[0], flush=True)
    return H, direct


def ordered_matrices():
    # Use representatives of the original action modulo the central flip.
    # In contrast to a single difference, each separate amplitude and its
    # square need the even sector, including paths without any crossing.
    U = scene.matrix("XXX")
    zero = np.eye(16)
    center = scene.comp(U[0, 1], U[0, 1])
    H, direct = order_calibration()
    group = [scene.I]
    table, changed = [], []
    for t in range(5):
        pair = np.empty((2, 2, len(group), 4, 4, 8, 8))
        alt = np.empty_like(pair)
        for g, w in enumerate(group):
            old = zero[:, w]
            close(direct(old), old, "a valid relay may reverse on the central-even part")
            reflected = product(H.T, old.T, H)
            mixture = p*old+p**2*reflected
            for i in range(4):
                for j in range(4):
                    for c, (left, right) in enumerate(((j, i), (i, j))):
                        x = scene.comp(U[left, -1], scene.comp(w, U[right, 1]))
                        X = zero[:, x]
                        Y = product(zero[:, U[left, -1]], mixture, zero[:, U[right, 1]])
                        for odd in range(2):
                            iso = zero[:, ::2]+(-1)**odd*zero[:, 1::2]
                            M = product(iso.T, X, iso)/2
                            close(product(X, iso), product(iso, M), "entire ordered amplitude")
                            pair[odd, c, g, i, j] = M
                            alt[odd, c, g, i, j] = product(iso.T, Y, iso)/2
        close(np.trace(alt[:, 0]-alt[:, 1], axis1=-2, axis2=-1),
              p**3*np.trace(pair[:, 0]-pair[:, 1], axis1=-2, axis2=-1),
              "all ordered routes after the unrecognized reversal")
        table.append(pair)
        changed.append(alt)
        if t == 4:
            break
        nxt = [None]*len(scene.TEST[t])
        for i in range(4):
            target, sign = scene.STEPS[t][i]
            for j, w in enumerate(group):
                z0 = scene.comp(U[i, 1], w)
                if sign[j] < 0:
                    z0 = scene.comp(center, z0)
                slot = target[j]
                need(nxt[slot] in (None, z0), "all routes, both central sectors")
                nxt[slot] = z0
        group = nxt
    return table, changed


def even_transport(powers, data):
    """Same recursion as scene.transport. On the center-even sector the
    two signs of each letter add. There is no cluster sign in this sector.
    """
    sizes, nb, edge, block, db, ids, back, dback, col, dcol = data
    n = len(powers)-1
    v = col[:sizes[4+n], None]
    d = dcol[None, None]
    for t, power in enumerate(reversed(powers)):
        if power:
            ds = power*back[:len(dback), None]**(power-1)*dback
            if len(d) < len(ds):
                d = np.pad(d, ((0, len(ds)-len(d)), (0, 0), (0, 0), (0, 0), (0, 0)))
            d = d*(back[:len(d)]**power)[:, None, None, None, None]
            d[:len(ds)] += ds[:, None, :, None, None]*v[:len(ds), :, None]
            v = v*(back[:len(v)]**power)[:, None, None, None]
        if t == n:
            break
        num = sizes[3+n-t]
        support = sizes[sizes.index(len(d))+1]
        out = np.zeros((num, len(scene.TEST[t]), 5, 4))
        change = np.zeros((support, len(scene.TEST[t]), len(scene.rows), 5, 4))
        for m, (i, _) in enumerate(scene.LETTERS):
            target = scene.STEPS[t][i][0]
            dest, e = nb[:num, m], edge[:num, m]
            out[:, target] += block[e, None] @ v[dest]
            ix = np.flatnonzero(dest[:support] < len(d))
            change[ix[:, None], target] += block[e[ix], None, None] @ d[dest[ix]]
            hit = np.flatnonzero(ids[e] >= 0)
            need((hit < support).all(), "even-sector link derivatives")
            change[hit[:, None], target] += db[ids[e[hit]], None] @ v[dest[hit], :, None]
        v, d = out, change
    return v, d


def same_old_clock(U, Z, i, j):
    """Full arm, including all failures, before a serial suffix.
    No multiplication on the auxiliary Spin used by the eight controls.
    """
    A,B = U[i],U[j]
    J = product(A.T,B)
    I = np.eye(16)
    Z0 = Z if i!=j else I
    r = kron(np.eye(2)[::-1]@GOLD, I)
    P = kron(np.diag([0.,1.]), I)
    def contact(H,c):
        W = product(r, np.eye(32)-P+kron(np.diag([0.,1.]),H), r.T)
        E = product(W.T,P,W)
        D = product(np.eye(32)-2*E, np.eye(32)-2*P)
        return kron(FRESH,np.eye(32))+(-1)**c*kron(DIFFERENCE,D)
    T = product(A,B.T)
    change, total = 0., []
    for K in (T, product(T,Z), U[(i+1)%4], I[:,::-1]):
        diff = []
        for c in (0,1):
            left,right = (A,B) if c else (B,A)
            old = contact(product(left.T,K,right),c)
            fixed = contact(product(A.T,K,B,I if c else Z0),c)
            change = max(change,np.max(abs(fixed-old)))
            Q = kron(np.eye(4), I if c else J)
            close(product(Q,old,Q.T),fixed, "old transfer at all four arm/record cells")
            diff.append(np.trace(fixed))
        total.append(sum(diff))
    if i!=j:
        close(total[1]-total[0],16*16*p**3, "activated old pair changes the first full trace")
    return change


def same_suffix(visits):
    # A rotation of old names conditioned on c commutes with these
    # rectangularly assembled short returns. No test on fresh data alone
    # could establish this for the full determinant.
    need([n for n,_ in visits]==[100,35,28,23,13], "serial return lengths")
    for length,transfer in visits[1:]:
        row,col = transfer.nonzero()
        need(len(row)>0 and not np.any((row^col)&128),
             "each short return preserves c including wrong old records")


def old_turn_test(weights):
    """Two active old subwords, one fixed sign reference.
    Check the uniform bounds in (Ск121) also for an increasing horizon.
    """
    from fractions import Fraction as Q
    lower = Q(6180339887498948482, 10**19)
    upper = lower+Q(1,10**19)
    need(lower*(1+lower)<1<upper*(1+upper), "isolate p")
    # T_14(2p-1) in Z[p]. The triangle endpoint must be o.
    prev, cur = (1,0), (-1,2)
    for _ in range(13):
        x,y = cur
        prev,cur = cur, (-2*x+4*y-prev[0],4*x-6*y-prev[1])
    c_lower = (1+cur[0]+cur[1]*upper)/2
    need(cur[1]<0 and c_lower>Q(99,100), "cosine loss on every old path")
    k = 24*upper**10
    delta = upper**2*k**2/(1-k)
    one = 286*lower**42*c_lower**23
    bound = (3432*64*upper**62+upper**2*k**7/(24*(1-k)))/2
    need(bound<Q(12,10**8)<Q(38,10**8)<one, "spatial old return exceeds central return")
    need(delta<Q(19,1000) and lower**4/(1+upper**2)>3*delta
         and lower**3>4*delta, "nonzero diagonal weight enforces wrong inertia")
    pi = [sum(w for (n,_), w in weights.items() if n==m) for m in range(5)]
    eq = np.eye(16)
    for kind in ("III","XXX","ZZZ"):
        data = scene.matrix(kind)
        U = [eq[:,data[r,1]] for r in range(4)]
        Z = product(U[0],U[0])
        step = sum(B+B.T for B in U)
        S = sum(w*product(eq,*([step]*n)) for n,w in enumerate(pi))
        even = np.trace(product(S,Z))/16
        diag = np.trace(S)/16
        gap = np.array([[np.trace(product(S,r,t.T))/16 for t in U] for r in U])
        close(diag-even,pi[0],"signed diagonal contrast at zero displacement")
        need(even>=8*pi[2]*(1-1.e-10) and even < float(bound),"positive charged old sign")
        if kind == "XXX":
            close(gap[1,2],even,"commuting part of X",1.e-18)
        else:
            need(gap[1,2]>=pi[1]>even,"two or more wrong signature directions")
        # I is real, J and K in the test below are different imaginary letters.
        # Chronological products at positions of the actual 8-command word.
        X,Y = U[3],U[1]
        T = product(X,Y.T)
        close(product(Y,X),T,"the active old sign determines the reference")
        for live in (0,1):
            near = Y if live else eq
            for second in (0,1):
                B,C = (X,Y) if second else (Y,X)
                eight = [B,near,B,C,C,near,near,near]
                front = word_product(eight)
                close(front,Z if second and live else eq,"active eight on full names")
                anchors = [(2,1-second)]
                if live:
                    anchors += [(0,0),(1,1)] if second else [(4,0)]
                for pos, tau in anchors:
                    g = word_product(eight[pos:pos+2])
                    close(g, product(T,Z if tau else eq),"retained orientation in the same word")
                    for alpha in ([0.] if kind == "III" else [0.,p*p,.5,1.]):
                        M = (1-alpha)*g+alpha*product(g,Z)
                        for b in (0,1):
                            B0 = p*eq+p*p*product(X.T,M,Y,Z if b else eq)
                            pred = p+p*p*((-1)**(tau+b))*(1-2*alpha)
                            norm = np.diag(product(B0.T,B0))
                            close(norm,(1+pred**2)/2,"direct old sign test per literal input")
                            need((norm.min()>1-1.e-12) == (alpha == (b^tau)),
                                 "only an endpoint can preserve an active old answer")
        # The intertwiner is applied on the right of the successful input.
        # Test it even for a matrix that fails to commute with Z.
        K = np.arange(256).reshape(16,16)-91
        for i in range(4):
            for j in range(4):
                rnd = product(U[i].T,U[j])
                adj = product(rnd.T,rnd.T)
                first = product(U[j].T,K,U[i])
                fixed = product(U[i].T,K,U[j])
                close(product(rnd,first,rnd.T),product(fixed,adj),
                      "one oriented input instead of swapping references")
                if kind != "III" or (i>0 and j>0):
                    close(adj,Z if i!=j else eq,"the relative old correction is a bit")
        if kind != "III":
            change = max(same_old_clock(U,Z,i,j) for i in range(4) for j in range(4))
            need(change>.5,"old transfers are genuinely different before conjugation")
        print("fixed orientations, memory, same, central, spatial",
              kind,diag,even,gap[1,2],flush=True)


def single_reference(orders):
    """One arrangement at both calls. Read only eligibility for Z.
    On each word recompute the entire second question, not its trace.
    """
    out = []
    sign = np.eye(4)*2-1
    for pair in orders:
        r = np.repeat(pair[:,1:2],2,axis=1)
        r[1,0] *= sign[None,:,:,None,None]
        out.append(r)
    return out


def opposite_source(routing, profile, data, out, dout, weights, odd, dodd, label, terminal=None):
    orders, alternative = routing
    nx, nc = len(out), len(scene.rows)
    shape = (nx, nc)
    even = [np.zeros((nx, part.shape[2], 4, 4)) for part in orders]
    deven = [np.zeros((nx, part.shape[2], nc, 4, 4)) for part in orders]
    for (n, w), z0 in weights.items():
        v, d = even_transport(w, data)
        even[n] += z0*np.einsum("xik,xgkj->xgij", out, v[..., :4, :])
        deven[n][:len(d)] += z0*np.einsum("xik,xgrkj->xgrij", out[:len(d)], d[..., :4, :])
        deven[n][0] += z0*np.einsum("rik,gkj->grij", dout, v[0, :, :4])
    if terminal is not None:
        questions, marks, totals = terminal
        for key, sums in zip(questions, totals):
            values = old_bit_source(key[label],even,deven,odd,dodd,shape)
            add_arms(sums, marks, label, values)
    original = relay_source(orders, profile, even, deven, odd, dodd, shape)
    base = relay_source(single_reference(orders), profile, even, deven, odd, dodd, shape,
                        active=True)
    close(base[0],original[0],"fixed arrangement on the whole lattice",1.e-20)
    close(base[1],original[1],"full two-return polar terms in the same slots",2.e-20)
    close(base[2],original[2],"activated event and both old assignments",1.e-20)
    close(base[4],original[4],"old response before variation",1.e-22)
    other = relay_source(alternative, profile, even, deven, odd, dodd, shape) if label else base
    return base, other


def recorded_weights():
    """Two independently recoverable records of (u,c). The arrays
    below are compressed only at the first old return. Verify the
    result also on the physical clocks for all separate bit choices.
    """
    from itertools import permutations
    letters = np.array(list(permutations(range(4))))
    ids = (letters[:, None, :]*4 + letters[None, :, :]).reshape(-1, 4)
    record = np.eye(16)[:, ids].transpose(1, 0, 2)
    close(np.einsum("xik,xil->xkl", record, record), np.eye(4),
          "each pair of codes retains the four distinct outcomes")
    v = GOLD[:, 0]
    origin = kron(v, v, v, v).ravel()
    weight = np.einsum("i,xij->xj", origin, record).reshape(-1, 2, 2)
    gain = np.einsum("k,xkl->xl", np.diag(DIFFERENCE), weight)
    # Use a = sqrt(p), a^4 = 1-a^2. Decide the balance exactly
    # in the basis 1,a,a^2,a^3. x^4+x^2-1 is irreducible over Q:
    # the second embedding of Q(p) sends p to a negative number.
    powers = list(np.eye(4, dtype=np.int64))
    while len(powers) <= 12:
        powers.append(powers[-4]-powers[-2])
    deg = np.array([4+bin(k).count("1") for k in range(16)])[ids].reshape(-1, 2, 2)
    exact = np.array(powers)[deg[:, 0]+4]+np.array(powers)[deg[:, 1]+2]
    balanced = np.all(exact[:, 0] == exact[:, 1], axis=1)
    need(np.array_equal(balanced, abs(gain[:, 0]-gain[:, 1]) < 1.e-14),
         "balance checked before division by any small gain")
    need(gain.min() >= p**4-1.e-14, "nonzero on both claims")
    for neg in (False, True):
        gates = after_contacts(4, neg, polar=True)
        first = word_product(gates[:-1])
        root = joined_births(4, 4, 7)[0][1]
        for mask in range(16):
            # Additional physical X on each changed output bit.
            letters = [bit_action(64, 2+j, np.eye(2)[::-1]) for j in range(4)
                       if mask & (8 >> j)]
            last = product(word_product(letters+[gates[-1]]), first)
            for c in (0, 1):
                e = np.kron(np.eye(2), np.eye(2)[:, c:c+1])
                mu = np.trace(product(last, e, DIFFERENCE, GOLD.T, e.T, root))
                shifts = [(8*(1-u)+4*u+2*(1-c)+c) ^ mask for u in (0, 1)]
                close(mu, p**2*origin[shifts[0]]+p*origin[shifts[1]],
                      "unknown conventions on the actual old return")
                if not c:
                    original = mu
                else:
                    need((abs(original-mu) < 1.e-14) == ((mask & 3) in (0, 3)),
                         "balance forces opposed c copies but leaves u alone")
    print("return weights on two truthful encodings", len(gain), int(balanced.sum()),
          "nonzero minimum gap", min(abs(gain[~balanced, 0]-gain[~balanced, 1])), flush=True)
    return gain, balanced


def frame_access(frame, weights, choices, leading, h, codes):
    """The two frame probes at the centre. choices includes the two
    ways to repeat a name, which have identical trace and square.
    """
    U = scene.matrix("XXX")
    eye = np.eye(16)
    step = sum(eye[:, U[i, s]] for i, s in scene.LETTERS)
    S = sum(w*product(eye, *([step]*n)) for (n, _), w in weights.items())
    b = np.linalg.inv(frame)
    C = np.linalg.det(frame)*product(b, scene.eta, b.T)
    def probe(Y):
        T = product(Y, np.linalg.inv(C))
        X = np.trace(T)/4*np.eye(4)-T/2
        close(np.trace(X)*C-product(X, C)-product(C, X.T), Y,
              "physical variation of the densitized inverse metric")
        return product(frame, X).ravel()
    diag = probe(np.diag([1., 0., 0., 0.]))
    off = probe(np.eye(4)[[1, 0, 2, 3]]-np.diag([0., 0., 1., 1.]))
    S0 = np.trace(S)/16+p*C[0, 0]*np.sum(S*S)/(16*scene.old.L)
    S1 = np.trace(product(eye-product(eye[:, U[0, 1]], eye[:, U[1, -1]]), S))/16
    need(S0 > .2 and S1 > .2, "definite slope without fixing a nonzero residual")
    Cret = 8*p**6*16/scene.old.L
    close(choices[0]-choices[1], leading, "direct subtraction before a small gain", 4.e-15)
    T = choices[:, :16]/Cret
    d, o = np.einsum("ki,i->k", T, diag), np.einsum("ki,i->k", T, off)
    close(d, 2*S0, "the two rulers on a diagonal probe", 1.e-5)
    close(o[2]-o[:2], 4*S1, "repetition and distinct endpoints", 1.e-5)
    gain, balanced = codes
    # Each of the two claims may be kept, inverted or omitted. Endpoint
    # choice is arbitrary among 00, 01, 10 and 11. When both signs vanish
    # there is no active measurement to test.
    for i in (0, 1, 2, 2):
        for j in (0, 1, 2, 2):
            for s in (-1, 0, 1):
                for t in (-1, 0, 1):
                    diag_test = gain[:, 0]*s*d[i]+gain[:, 1]*t*d[j]
                    if s+t:
                        need(min(abs(diag_test)) > .07, "uncancelled diagonal derivative")
                        continue
                    if s:
                        need(min(abs(diag_test[~balanced])) > .003, "unbalanced truthful encoding")
                        need(max(abs(diag_test[balanced])) < 1.e-5, "balanced leading term")
                    if s and ((i == 2) != (j == 2)):
                        off_test = gain[:, 0]*s*o[i]+gain[:, 1]*t*o[j]
                        need(min(abs(off_test[balanced])) > .17, "uncancelled off-diagonal derivative")
                    elif s and i != j:
                        need({i, j} == {0, 1}, "opposite assignments of the original names")
                    else:
                        close(s*T[i]+t*T[j], 0., "inactive test")
    print("two frame tests before division by 16 pi2 h^2", h, d[0]+d[1], o[2]-o[0],
          "flat orders", 4*S0, 4*S1, flush=True)


def relay_source(orders, profile, even, deven, odd, dodd, shape, active=False):
    nx, nc = shape
    leading = np.zeros(shape)
    late = np.zeros((2,)+shape)
    flips = np.zeros((2, nx, 4, 4, 2))
    live = (GOLD[:,0]*GOLD[:,1])**2 if active else np.ones(2)
    close(live[1],live[0],"both orientations return with one physical weight")
    measured = np.zeros(shape)
    local = 0.
    routes = np.zeros((3,)+shape)
    for sign, (parts, diffs) in enumerate(((even, deven), ([even[0]]+odd, [deven[0]]+dodd))):
        norms = []
        # Read g=1 only on the two physical sides. Each signed sector
        # contributes 1/2 to a literal name. Test the squared part of the
        # two flip probabilities separately before division by a tiny gain.
        names = [0, 4]
        bump = []
        for c in (0, 1):
            K = np.zeros((nx, 4, 4, 8, 8))
            for part, F in zip(parts, orders):
                K += np.einsum("xgij,gijab->xijab", part, F[sign, c])/scene.old.L
            need(max(np.max(np.sum(abs(K), axis=j)) for j in (-1, -2)) < .23,
                 "occupied port, both orientations")
            B = p*np.eye(8)+p*p*K
            Q = np.einsum("...ki,...kj->...ij", B, B)
            q = np.diagonal(Q, axis1=-2, axis2=-1)
            close(q.reshape(q.shape[:-1]+(2, 4)), q[..., [0, 4], None],
                  "the same conditional mass on right translates")
            flips[c] += live[c]*2*p**3*(q[..., names] if c else 1-q[..., names])
            bump.append(K[..., names])
            norms.append(np.einsum("...ij,...ij->...", K, K))
            second = np.einsum("...ik,...kj->...ij", B, 2*Q-np.eye(8))
            first = np.zeros(shape)
            double = np.zeros(shape)
            for dx, F in zip(diffs, orders):
                # tr(D) and tr(D^2) on the same full clock. Subtract
                # before summing over paths to avoid loss of precision.
                for acc, matrix, factor in ((first, B, 8), (double, second, 32)):
                    adj = np.einsum("xijab,gijab->xgij", matrix, F[sign, c])
                    acc += factor*p*p*np.einsum("xgij,xgrij->xr", adj, dx)/scene.old.L
                if c == 0:
                    delta = np.trace(F[sign, 0]-F[sign, 1], axis1=-2, axis2=-1)
                    leading += 8*p**6*np.einsum("gij,xgrij->xr", delta, dx)/scene.old.L
                    M = np.trace(F[sign, 0], axis1=-2, axis2=-1)
                    # Both endpoints use the same name. Conjugation
                    # preserves the trace, so its index can be set to 0.
                    gap = M[:, :1, :1]-M
                    routes[2] += 8*p**6*np.einsum("gij,xgrij->xr", gap, dx)/scene.old.L
            routes[c] += p**3*first
            for index in (0, 1):
                wt = profile[index, c]
                late[index] += wt[0]*first+wt[1]*double
        close(norms[0], norms[1], "common term cancels before summation")
        for part, dx, F in zip(parts, diffs, orders):
            signed = []
            for c in (0, 1):
                probe = F[sign, c][..., names]
                signed.append(np.einsum("xijab,gijab->xgij", bump[c], probe))
            close(signed[0], signed[1], "quadratic response cancels on the two old names")
            # -8 sum_{s,c} d Pr(u=1 | s, g=1, c), with the zero
            # quadratic difference checked above. No 16 x 16 trace.
            both = np.eye(8)[:, names]
            witness = np.einsum("ab,gijab->gij", both, (F[sign, 0]-F[sign, 1])[..., names])
            local += live[0]*32*p**6*np.einsum("gij,gij->", witness, part[0])/scene.old.L
            measured += live[0]*32*p**6*np.einsum("gij,xgrij->xr", witness, dx)/scene.old.L
    contraction = p**2/(1-24*p**10)
    low = 4*p**3*min(p**6, 1-(p+p**2*contraction)**2)
    if active:
        event = flips.sum(axis=0)
        need(event.min() > 2*p**3*.05 and event.max()<2*p**3,
             "one actual joint event per old input, no conditioning")
        flips /= p**3
        local /= p**3
        measured /= p**3
    need(low > .05 and flips.min() >= low and flips.max() <= 4*p**3,
         "every old address splits on both questions, with a uniform gap")
    close(measured, leading, "the two original names give the full leading source", 1.e-20)
    routes[2] += routes[0]
    return leading, late, measured, (flips.min(), flips.max()), local, routes


def returning_word(alt):
    # Four old Spin names. u, c, ready arm w, Spin.
    ix, jx = spin_axes()
    width = 32
    def local(bit, matrix):
        E = np.eye(width)
        live = ((np.arange(width) >> (4-bit)) & 1) != 0
        E[live] = np.kron(np.eye(8), matrix)[live]
        return E
    def joint(l, r):
        x, y = local(l, ix), local(r, jx)
        return [x, y, x, x, x, y, y, y]
    X = np.eye(2)[::-1]
    R, G = (bit_action(width, 0, op) for op in (X, GOLD))
    Xw, Gw = (bit_action(width, 2, op) for op in (X, GOLD))
    prepare = [R, G, R]
    first = prepare+joint(0, 2)+[G]
    last = prepare+joint(0, 2)+joint(0, 1)+[G]
    I, J = local(2, ix), local(2, jx)
    # The useful arm visits ±k by the two orders of i and j.
    # j then i is k, i then j is -k. The fixed i then j yields -k.
    # The Xw that restores the control and the first Xw of G* cancel.
    # The remaining two paid gates finish the actual return.
    work = [Gw, Xw]+([I, J] if alt else [J, I])+[I, J]+joint(2, 1)+[Gw, Xw]
    W = word_product(work)
    close(W.T, W, "the inverse of the implemented word is the same word")
    central = prepare+first+work
    input_columns = []
    for c in (0, 1):
        arm = kron(GOLD[:, 1:], np.eye(2)[:, c:c+1], np.eye(2)[:, 1:], np.eye(4))
        input_columns.append(arm)
        prepared = kron(GOLD[:, :1], np.eye(2)[:, c:c+1], np.eye(2)[:, 1:], np.eye(4))
        B = product(arm.T, W, arm)
        close(B, (p+p*p*(-1)**(alt+c))*np.eye(4), "same old name and opposite assignments")
        received = product(arm.T, word_product(central), prepared)
        close(received, p*B, "the actual old input reaches each contact")
    word = central+last+work
    need(len(word) == 67, "includes all calls and their reversals")
    return word, len(central), np.hstack(input_columns)


def duration_polynomial(visits, cutoff):
    """Logarithmic derivative of the return determinant using a
    recurrence on terminal matrices, through two full old visits.
    """
    dim = len(visits[0][2])
    out = np.zeros((cutoff+1, 3))
    powers = np.zeros((cutoff+1, 3, dim, dim))
    powers[0, 0] = np.eye(dim)
    support = {0: {0}}
    for n in range(1, cutoff+1):
        for lag, q, K in visits:
            for i in support.get(n-lag, ()):
                m = i+q
                support.setdefault(n, set()).add(m)
                Y = product(K, powers[n-lag, i])
                powers[n, m] += Y
                out[n, m] += lag*np.trace(Y)
    return out


def terminal_coeff(c, neg, prefix, size=16):
    """Read only terminal u and c, once per run. At kL-1 there
    are histories going through every one of the short returns.
    Keep the degree in D_c symbolic and retain their interference.
    """
    visits, _ = polar_returns(c, neg, prefix)
    L = visits[0][0]
    x = kron(GOLD[:, :1], *([GOLD[:, :1]]*4))
    table = np.zeros((2, size+1, size+1))
    y = np.zeros((L+1, size+1, 32))
    for _, q, matrix in visits[:2]:
        y[0, q] = product(matrix, x)[:, 0]
    second = (np.arange(32) & 4) != 0
    for n in range((size-1)*L+1):
        now = y[n%(L+1)]
        if n:
            now.fill(0.)
            for dt, q, matrix in visits:
                if dt <= n:
                    now[q:] += product(y[(n-dt)%(L+1), :size+1-q], matrix.T)
        if n % L == 0:
            k = n//L+1
            need(not now[k+1:].any(), "no premature old visits")
            for mark in (0, 1):
                bits = now[:, second & ((np.arange(32) & 1) == mark)]
                gram = product(bits, bits.T)
                for j in range(k+1):
                    table[mark, k, j] = (1+(j>0))*np.trace(gram, offset=j)
            close(table[1-c, k, k], 0., "only the clean recorded claim at the top degree", 1.e-16)
            need(abs(table[c, k, k]) > 1.e-14, "recorded rank")
    return table


def terminal_diagonal():
    """Independent arithmetic for the terminal single-read experiment.
    b[n] is the coefficient with *no* power of D, through all visits
    of duration <= n. The top power has only the clean path.
    """
    prime = 1009
    a0, p0 = 226, 226**2 % prime
    need((a0**4+a0**2-1)%prime == 0, "golden field reduction")
    G = np.array([[a0, -p0], [p0, a0]], dtype=np.int64)
    v, t = G[:, :1], G[:, 1:]
    row = np.array([[1]], dtype=np.int64)
    for _ in range(4):
        row = np.kron(row, v.T)%prime
    root = np.kron(np.eye(2, dtype=np.int64), row)
    for neg in (False, True):
        direct, paths = modular_writer(neg, G, prime, polar=True)
        for c in (0, 1):
            idx = np.flatnonzero((np.arange(64)//16)%2 == c)
            short = [(k, B[idx][:, idx]) for k, B in paths]
            A = direct[idx][:, [c, 2+c]]
            run = A@v%prime
            read = v.T@G.T%prime@root%prime
            need(int((read@run)[0, 0])%prime == pow(p0, 3, prime), "first return")
            for length in (36, 96):
                y = np.zeros((15*length+1, 32), dtype=np.int64)
                y[0] = run[:, 0]
                b = [1]
                for n in range(1, len(y)):
                    for gap, M in short:
                        if n >= gap:
                            y[n] += M@y[n-gap]
                    if n >= length:
                        weight = int((read@y[n-length])[0])%prime
                        if n % length == 0:
                            b.append(weight)
                        y[n] += weight*run[:, 0]
                    y[n] %= prime
                need(len(b)==16 and all(b), "all sixteen terminal moments are recoverable")
                print("one terminal read, exact length, order, c, product mod 1009",
                      length, int(neg), c, math.prod(b)%prime, flush=True)


def final_only(T, offsets, L, alt, neg, first, measured):
    """No measurements between the original input and any readout.
    Compare the literal clock with the complete triangular system,
    including returns whose last bit need not agree with the true c.
    """
    count = 16
    table = np.stack([p**(1+c)*terminal_coeff(c, neg, L-29, count) for c in (0, 1)])
    mat = np.zeros((2, count+1))
    real = np.zeros_like(mat)
    real[:, 0] = 1.
    for c in (0, 1):
        s = 2*(p+p*p*(-1)**(c+alt))**2-1
        real[c, 1] = s
        for k in range(2, count+1):
            real[c, k] = 2*s*real[c, k-1]-real[c, k-2]
    vec = first[:, :1].copy()
    root = T@vec
    close((root[:32]**2).sum(), p**6, "first old visit")
    for _ in range(25):
        root = T@root
    p25 = (root[:32]**2).sum()
    f = measured[1, 1, 0]
    change = (p+16*p**8)*(1-f)+(p**13-4*p**12)*f-p**7
    need(change >= 20*p**16-1.e-12, "uniform separation of the eight commands")
    close(p25, 4*p**7*(p**7+neg*change), "one stage read, no intermediate observations")
    for k in range(1, count+1):
        if k > 1:
            for _ in range(L):
                vec = T@vec
        end = vec[offsets[-2]:].reshape(32, 16)
        mass = np.einsum("ab,ab->b", end, end)
        for mark in (0, 1):
            mat[mark, k] = mass[(np.arange(16) & 5) == (4+mark)].sum()
    check = np.einsum("cmkj,cj->mk", table, real)
    close(mat, check, "original inputs to all sixteen unbroken readings", 2.e-13)
    # Recover the moments needed in the explicit example (rank four).
    # Use measured probabilities only, with both marks on the same run.
    recovered = np.ones((2, 5))
    for k in range(1, 5):
        known = np.einsum("cmj,cj->m", table[:, :, k, :k], recovered[:, :k])
        recovered[:, k] = (mat[:, k]-known)/np.diag(table[:, :, k, k])
    close(recovered, real[:, :5], "old moments from the two retained bits", 2.e-9)
    print("one read, settings, stage probability at L+25, 16 output errors",
          int(alt), int(neg), p25, np.max(abs(mat-check)), flush=True)
    return p25, recovered


def recorded_verdict(T, offsets, L, alt, neg):
    """The original old name only. Do not inject a probe at the
    second contact. Just read the four saved literal bits prior to
    the final return, marginalizing everything else.
    """
    old = np.eye(2)[:, 1:]
    x = kron(GOLD[:, :1], GOLD[:, :1], old, np.eye(4))
    state = np.zeros((T.shape[0], len(x.T)))
    state[:len(x)] = x
    for _ in range(L-1):
        state = T@state
    output = state[offsets[-2]:].reshape(32, 16, 4)
    mass = np.einsum("abj,abj->bj", output, output)
    part = np.zeros((2, 2, 4))
    for u in (0, 1):
        for c in (0, 1):
            b = 8*(1-u)+4*u+2*(1-c)+c
            part[c, u] = mass[b]/p**(1+c)
    close(part.sum(axis=1), 1., "all original names give valid opposite records")
    for c in (0, 1):
        q = (p+p*p*(-1)**(c+alt))**2
        close(part[c, 1], 4*p**3*(q if c else 1-q), "one visible bit after the same clock")
    p25, observed = final_only(T, offsets, L, alt, neg, state, part)
    return part[:, 1].sum(), p25, observed


def port_difference(alt, neg, coef):
    word, when, port = returning_word(alt)
    suffix = after_contacts(32, neg, True, polar=True)
    T, ret, visits, offsets, H, edges, work = assembled_clock(word, suffix)
    L = len(H)
    need(L == 96 and sum(H)==15424, "actual first stage and real birth stages")
    # First root return on *all* possible incoming work vectors.
    # Those reached after a late return need not be ready for P.
    inlet = np.zeros((T.shape[0], 32))
    inlet[:32] = np.eye(32)
    probe = inlet
    for step in range(1, L+1):
        probe = T@probe
        if step < L:
            need(not np.any(probe[:32]), "no early root return on any input")
    close(product(probe[:32].T, probe[:32]), (p**6)*np.eye(32), "root return after any history")
    close(product(probe[32:].T, probe[32:]), (1-p**6)*np.eye(32), "late branch retained")
    start = offsets[when]
    activated = np.zeros((sum(H), port.shape[1]))
    activated[start:start+32] = port
    X = activated
    contact = np.zeros((2*L+1, port.shape[1], port.shape[1]))
    answer = np.zeros(2*L+1)
    for k in range(1, 2*L+1):
        X = T@X
        contact[k] = product(port.T, X[start:start+32])
        answer[k] = 2*k*np.trace(contact[k])
    close(contact[:L], 0., "no earlier return to the signed contact")
    answer[-1] -= 4*L*np.trace(product(contact[L], contact[L]))
    need(min(np.linalg.norm(contact[L+j]) for j in (27, 28)) > 1.e-3,
         "two consecutive observed overlaps")
    # A second, independent evaluation from the actual old projectors.
    # The real active name has dimension four. In the 8-dimensional
    # work the two reflections have four equal principal angles.
    moments = np.zeros(2*L+1)
    for c in (0, 1):
        pre, _ = polar_returns(c, neg, prefix=len(word))
        table = duration_polynomial(pre, 2*L)
        r = 2*(p+p*p*(-1)**(c+alt))**2-1
        moments += 8*(table[:, 0]+table[:, 1]*r+table[:, 2]*(2*r*r-1))
    close(moments[L], L*(16*p**3+(-1)**alt*64*p**6), "calibrated full trace, two opposite placements")
    close(answer[L], (-1)**alt*64*L*p**6, "observed first change against identity")
    bit, p25, measured = recorded_verdict(T, offsets, L, alt, neg)
    reconstructed = np.zeros_like(moments)
    for c in (0, 1):
        pre, _ = polar_returns(c, neg, prefix=len(word))
        coeff = duration_polynomial(pre, 2*L)
        reconstructed += 8*product(coeff, measured[c, :3, None])[:, 0]
    close(reconstructed, moments, "all 192 full moments from terminal outputs", 2.e-9)
    close(32*p**3-bit, moments[L]/L, "first physical moment from one recorded bit")
    k = np.arange(L+1)
    modes = 2*sum(H)
    Z = (359+2*coef[0])*modes + 8*((coef[k]*np.cos(k*ALPHA))@moments[:L+1])
    return moments, answer, edges, work, 425*modes, bit, p25, Z


def contact_check():
    coef = thermal_coefficients(176)[0]
    L = 96
    ref = None
    earlier = None
    for neg in (0, 1):
        current = [port_difference(alt, neg, coef) for alt in (0, 1)]
        first, last = current
        need(first[2:5] == last[2:5], "old and new wires and the same gross charge")
        through = last[1]-first[1]
        close(last[0]-first[0], through, "all 192 trace differences from the old second contact", 3.e-9)
        close(through[L+1:L+25], 0., "no short excursion in the field")
        close(first[-3]-last[-3], through[L]/L, "signed first difference from actual records")
        dz = 8*math.cos(L*ALPHA)*coef[L]*through[L]
        price = math.log1p(dz/first[-1])/BETA
        need(price != 0, "full heat change on the literal 96-command clock")
        if ref is not None:
            close(through[L], ref[L], "both spin orders preserve the leading field")
            need(np.max(abs(through-ref)) > 1.e-3, "later returns are genuine comparisons")
        if earlier is not None:
            for j in (0, 1):
                need(current[j][-2]-earlier[j][-2] >= 80*p**23-1.e-13, "first short separation")
        earlier, ref = current, through
    print("second contact, gates, arrows, gross, modes, two flip sums, Z, a96, price",
          L, *first[2:6], last[-3], first[-1], coef[L], price, flush=True)


def recovered_price():
    """Two successive writes with a doubly repeated spectator. Rotate an
    input absent from the fresh passage; keep the whole augmented clock.
    Compare the source from the root alone with all its thermal traces.
    """
    from scipy.linalg import qr
    r = 8
    D = 7*r
    v = GOLD[:, :1]
    t = GOLD[:, 1:]
    def write(n, flip):
        return product(toggle_at(n, 0, n.bit_length()-2),
                       kron(np.eye(n//2), (np.eye(2)[::-1] if flip else np.eye(2))@GOLD.T))
    first = write(2*r, False)
    last = write(4*r, True)
    old = np.eye(D)[:, :r]
    co = np.vstack([j for i,j in joined_births(2,r,0)])
    T = np.zeros((D,D))
    T[r:3*r, :r] = kron(np.eye(r), v)
    T[3*r:, r:3*r] = product(kron(np.eye(2*r), v), first)
    rot = np.array([[0., -1.], [1., 0.]])
    base = kron(np.eye(2), rot, np.eye(4))
    perturb = base+kron(np.eye(4), rot, np.eye(2))
    mat = math.cos(.48)*np.eye(2*r)+math.sin(.48)*base
    T[:, 3*r:] = product(co, last, kron(np.eye(2*r), v@v.T)+kron(mat, t@t.T))
    tangent = np.zeros_like(T)
    tangent[:, 3*r:] = product(co, last, kron(product(mat, perturb), t@t.T))
    close(product(T.T, T), np.eye(D), "one full terminal row per old and new space")
    close(product(T.T, tangent)+product(tangent.T, T), 0., "tangent on an unused column")
    # The clock is two identical copies until we vary.
    mark = np.r_[np.arange(r)%2, np.arange(2*r)//2%2, np.arange(4*r)//4%2]
    close(T[np.ix_(mark==0,mark==0)], T[np.ix_(mark==1,mark==1)], "repeated spectrum")
    close(T[np.ix_(mark==0,mark==1)], 0., "actual repeated subspace")
    coef = thermal_coefficients()[0]
    def exact(T, dT):
        q = np.eye(D)
        cost = (359+2*coef[0])*2*D
        slope = 0.
        for j in range(1, len(coef)):
            weight = 8*math.cos(j*ALPHA)*coef[j]
            slope += j*weight*np.trace(product(q, dT))
            q = product(q, T)
            cost += weight*np.trace(q)
        return np.log(cost)/BETA-D*np.log1p(-z*p*p), slope/(BETA*cost)
    answer = exact(T, tangent)
    need(abs(answer[1]) > 1.e-6, "unused on the first passage can change later returns and the source")
    def recover(op, dop):
        data, times = [], []
        q, dq = old, np.zeros_like(old)
        for k in range(D+1):
            data.append(q[:r])
            times.append(dq[:r])
            q, dq = product(op, q), product(op, dq)+product(dop, q)
        close(times[:4], 0., "no effect until after the first return")
        def matrix(series, shift, ids):
            def entry(i):
                return series[i] if i>=0 else series[-i].T
            i = ids//r
            m = ids%r
            return np.array([[entry(v-u+shift)[l,h] for v,h in zip(i,m)] for u,l in zip(i,m)])
        select = np.arange(8*r)
        _, _, perm = qr(matrix(data, 0, select), pivoting=True)
        ids = select[perm[:D]]
        A, B, dA, dB = [matrix(hist, sh, ids) for hist in (data, times) for sh in (0,1)]
        need(np.linalg.eigvalsh(A).min() > .01, "old histories form a basis")
        F = np.linalg.solve(A,B)
        dF = np.linalg.solve(A,dB-product(dA,F))
        return exact(F,dF)
    close(recover(T, tangent), answer, "source and price from finite root amplitudes")
    drift = kron(np.eye((D-r)//2), rot)
    K = np.zeros_like(T)
    K[r:,r:] = drift
    close(recover(T, tangent+product(K,T)-product(T,K)), answer,
          "an arbitrary motion fixing the root adds no source")
    # No intermediate probes for the lower frame estimate.
    P = product(old, old.T)
    A = T-product(P, T)
    probed = np.zeros_like(T)
    free = np.zeros_like(T)
    X, Y = old, old
    for n in range(37):
        probed += product(X,X.T)
        free += product(Y,Y.T)
        X, Y = product(A,X), product(T,Y)
        need(np.linalg.eigvalsh(4*free-probed).min() > -1.e-11, "uninterrupted bound at every cutoff")
    tail = word_product([A]*37)
    close(probed+product(tail,tail.T), np.eye(D), "entire occupation with all arrivals")
    print("serial recovered from old names", r, D, *answer, flush=True)


def through_blocks(T, suffix, starts, word):
    from scipy import sparse
    from scipy.sparse.linalg import splu
    # Remove the instantaneous inclusion of the next slot. No actual
    # gate is removed. Solve the return problem on the unit circle.
    L = len(suffix)+len(word)
    blocks = []
    labels = []
    for j, start in enumerate(starts):
        end = starts[j+1] if j+1 < len(starts) else len(suffix)
        f = word_product(suffix[start:end])
        if j+1 < len(starts):
            n = f.shape[0]//2
            J = kron(np.eye(n), GOLD[:, :1])
            w = product(J.T, f)
            close(product(J, w), f, "just one new inclusion")
        else:
            w = f
        n = w.shape[0]//2
        prepare = kron(np.eye(n), GOLD)
        use = product(w, prepare[:, ::2])
        on = np.sum(use**2, axis=1)
        close(on, np.rint(on), "truth is sharp on every old name")
        on = np.rint(on)
        close(on[::2]+on[1::2], 1., "one and only one record on each old name")
        close(product(use, use.T), np.diag(on), "whole truthful subspace")
        for prior in labels:
            check = np.repeat(prior, len(on)//len(prior))
            close(w*check[None, :], check[:, None]*w, "each earlier consistency predicate preserved")
        labels.append(on)
        blocks.append((w, prepare, L-(len(word)+start)))
    for phase in (1., -1., np.exp(.371j)):
        sub = T[32:, 32:]
        x = splu((sparse.eye(sub.shape[0], format="csc")-phase*sub.tocsc())).solve(
            phase*T[32:, :32].toarray())
        fresh = phase*(T[:32, :32].toarray()+T[:32, 32:]@x)
        old = None
        for w, basis, length in reversed(blocks):
            op = product(old, w) if old is not None else w
            f = product(basis.T, op, basis)
            block, feed = f[::2, ::2], f[::2, 1::2]
            on, dark = f[1::2, ::2], f[1::2, 1::2]
            need(np.linalg.norm(dark, ord=2) <= a+1.e-11, "no trapped phase at any level")
            detail = np.linalg.solve(np.eye(len(dark))-phase**length*dark, on)
            old = block+phase**length*product(feed, detail)
            close(product(old.conj().T, old), np.eye(len(old)), "the returned old channel")
        before = product(kron(np.eye(32), GOLD[:, :1]).T, suffix[0], word_product(word))
        close(fresh, phase**L*product(old, before), "full first return and all successive eliminations")


def serial_writes(old, negative=False, literal=False):
    """Complete one record before touching the next. A simultaneous
    old operation occurs immediately before each isometric inclusion.
    The eight chronological controls now act on the last blank.
    """
    v = GOLD[:, :1]
    X = np.eye(2)[::-1]
    steps = [kron(bit_action(old, 0, X), v)]
    start = [1]
    for j, ctrl in enumerate((0, 0, 1, 1)):
        dim = old << (j+1)
        cell = dim.bit_length()-2
        x = bit_action(dim, cell, X)
        steps.extend([x, bit_action(dim, cell, GOLD), x])
        if j == 3:
            if literal:
                I, J = spin_axes()
                def spin(B):
                    full = np.eye(dim)
                    full[1::2] = kron(np.eye(old//4), B, np.eye(16))[1::2]
                    return full
                F, S = (spin(I), spin(J)) if negative else (spin(J), spin(I))
                Y = kron(np.eye(old//4), J, np.eye(16))
                steps.extend([F, Y, F, S, S, Y, Y, Y])
            else:
                steps.extend([np.eye(dim)]*7)
                steps.append(bit_action(dim, cell, MODE if negative else np.eye(2)))
        if j == 2:
            steps.append(bit_action(dim, ctrl, X))
        steps.append(toggle_at(dim, ctrl, cell))
        if j in (0, 2):
            steps.append(bit_action(dim, ctrl, X))
        # Retain the running parity on the old work bit in between
        # copies. Spin is turned once and restored by three turns.
        steps.append(toggle_at(dim, ctrl, 2))
        if not j%2:
            Y = kron(np.eye(8), spin_axes()[1], np.eye(1 << (j+1))) if literal else np.eye(dim)
            steps.extend([Y]*(1+j))
        if j != 3:
            steps[-1] = kron(steps[-1], v)
            start.append(len(steps))
    need(start == [1, 8, 13, 23] and len(steps) == 36, "serial births on actual operations")
    return steps, start


def response_degree(seq, dseq, prime):
    # Complexity of a finite scalar moment sequence. All dot products
    # use integers, never exceeding len(seq) * (prime-1)**2.
    L, gap, last = 0, 1, 1
    op = np.zeros(len(seq)+2,dtype=np.int64)
    op[0] = 1
    prev = op.copy()
    for n in range(len(seq)):
        d = int(op[:L+1] @ seq[n-L:n+1][::-1])%prime
        if not d:
            gap+=1
            continue
        copy = op.copy() if 2*L<=n else None
        op[gap:] = (op[gap:]-(d*pow(last, -1, prime)%prime)*prev[:-gap])%prime
        if 2*L<=n:
            L, prev, last, gap=n+1-L, copy, d, 1
        else:
            gap+=1
    # The search is not a premise. Certify an exact rational function,
    # from agreement to 2N coefficients and Euclid on the two polynomials.
    n = len(seq)//2
    Q = op[:L+1]
    out = np.convolve(Q,seq)[:len(seq)] % prime
    need(len(seq)==2*n and L==n and Q[0]==1 and Q[n] and not np.any(out[n:]),
         "N-degree denominator and numerator of degree below N")
    P = out[:n]
    def shorten(x):
        k = np.flatnonzero(x)
        return x[:k[-1]+1] if len(k) else x[:0]
    u,v = Q.copy(),shorten(P.copy())
    # Keep a Bezout coefficient of the numerator while reducing.
    left = np.zeros(n+1,dtype=np.int64)
    right = left.copy()
    right[0] = 1
    while len(v):
        inv = pow(int(v[-1]),-1,prime)
        while len(u)>=len(v):
            delta = len(u)-len(v)
            lead = int(u[-1])*inv%prime
            if delta:
                need(not np.any(right[-delta:]), "polynomial degree in the inverse")
            left[delta:] = (left[delta:]-lead*right[:n+1-delta])%prime
            u[-len(v):] -= lead*v
            u[-len(v):] %= prime
            u = shorten(u)
        u,v = v,u
        left,right = right,left
    need(len(u)==1 and u[0],"coprime return polynomials")
    def reduce_mod_Q(value):
        inv = pow(int(Q[n]),-1,prime)
        x = value.copy()
        for k in range(len(x)-1,n-1,-1):
            if x[k]:
                x[k-n:k+1] = (x[k-n:k+1]-(int(x[k])*inv%prime)*Q)%prime
        return x[:n+1]
    inverse = (left*pow(int(u[0]),-1,prime))%prime
    rem = reduce_mod_Q(np.convolve(P,inverse)%prime)
    need(rem[0]==1 and not rem[1:].any(), "inverse modulo the return denominator after reduction")
    # Differentiate the same rational generating series. The normalization
    # of its numerator is immaterial to the full trace.
    F = np.convolve(np.convolve(Q,Q)%prime,dseq)[:2*n]%prime
    dQ = reduce_mod_Q(-np.convolve(F,inverse)%prime)
    dQ = (dQ-dQ[0]*Q)%prime
    need(not reduce_mod_Q((F+np.convolve(P,dQ))%prime).any(), "all equations for the differentiated denominator")
    # All traces follow from -2*s*Q'/Q. For their first derivatives in
    # the chosen tangent use -2*s*partial_s (dQ/Q).
    tr = np.zeros(201,dtype=np.int64)
    change = np.zeros_like(tr)
    for j in range(1,201):
        tr[j] = (-2*j*Q[j]-Q[1:j+1]@tr[:j][::-1])%prime
        change[j] = (dQ[j]-Q[1:j+1]@change[:j][::-1])%prime
    return Q,tr,(-2*np.arange(201)*change)%prime


def ready_span(word, suffix, starts, H, T, alt):
    """The actual ready word with c=v and a fixed Spin label. No
    independent control of the c, work or tape inputs in this check.
    """
    from scipy import sparse
    prime, u = 1000039, 370275
    need(all(prime%k!=0 for k in range(2,math.isqrt(prime)+1)), "prime modulus")
    pp = u*u%prime
    need((u**4+u**2-1)%prime==0,"golden substitution")
    v = np.array([u,pp],dtype=np.int64)[:,None]
    t = np.array([-pp,u],dtype=np.int64)[:,None]
    stages = word+suffix
    def single(g):
        # There are no sums at a local input. Only 1, sqrt(p), p and their negatives.
        y = sparse.csr_matrix(g)
        x = abs(y.data)
        need(np.isin(x,np.array([1., a, p])).all(), "letter-by-letter algebraic lift")
        y.data = np.sign(y.data).astype(np.int64)*np.where(x==1.,1,np.where(x==a,u,pp))
        return y
    blocks = [single(g) for g in stages]
    blank = np.eye(32,dtype=np.int64)
    starts_at = [0]+[j+len(word) for j in starts]
    returns = []
    for j in range(5):
        M = blank if not j else np.kron(np.eye(32 << (j-1),dtype=np.int64),t@t.T%prime)
        for _ in range(j,4):
            M = np.kron(M,v.T)%prime
        returns.append(M)
    details = dict(zip(starts_at,returns))
    last = sparse.vstack([sparse.csr_matrix(details[i]) if i in details else
                          sparse.csr_matrix((dim,512),dtype=np.int64) for i,dim in enumerate(H)]).tocsr()
    mat = sparse.hstack([sparse.vstack([sparse.csr_matrix((32,sum(H[:-1])),dtype=np.int64),
                                        sparse.block_diag(blocks[:-1],format="csr")]),
                         last@blocks[-1]],format="csr")
    mat.data %= prime
    mat.sort_indices()
    true = T.sorted_indices()
    need(np.array_equal(mat.indices,true.indices) and np.array_equal(mat.indptr,true.indptr),
         "exact support including the actual closing seam")
    # The action of right multiplication by i is the signed swap on
    # the last bit of Spin at each stage. The offsets of Spin change.
    idx,sign = [],[]
    off = 0
    for d in H:
        stride=d//32
        x=np.arange(d)
        idx.extend(off+(x^stride))
        sign.extend(np.array([1,-1,-1,1])[(x//stride)%4])
        off+=d
    R = sparse.csr_matrix((sign,(idx,np.arange(off))),shape=mat.shape)
    need(not np.any((R@mat-mat@R).data%prime) and (R@T-T@R).nnz==0, "the same two real Spin sectors")
    n,parts = sparse.csgraph.connected_components(mat,directed=True,connection="strong")
    need(n==4 and (np.bincount(parts)==3096).all(), "all four conserved sectors")
    occupied = (parts==parts[4]) | (parts==parts[12])
    need(np.array_equal(occupied[idx],~occupied),"right multiplication exchanges the two halves")
    W = mat[occupied][:,occupied]
    N = W.shape[0]
    proj = np.zeros(off,dtype=np.int64)
    proj[[4,12]]=v[:,0]
    # Both actual Gs in the work and the matching two in the
    # inverse are changed by the same infinitesimal angle. The medium
    # and the calibrated initial operations do not change.
    tangent = sparse.lil_matrix(mat.shape,dtype=np.int64)
    J = np.array([[0,-1],[1,0]],dtype=np.int64)
    A = bit_action(32,2,J).astype(np.int64)
    for k in (12,26,48,62):
        need(np.array_equal(word[k],bit_action(32,2,GOLD)), "same work gate on the true inverse")
        tangent[32*(k+1):32*(k+2),32*k:32*(k+1)] = (blocks[k]@A)%prime
    dW = tangent.tocsr()[occupied][:,occupied]
    x = (W@proj[occupied])%prime
    partner = (W@x)%prime
    ref = (u*x+pp*partner)%prime
    need(x@partner%prime==0 and ref@ref%prime==1, "two normalized terminal tests")
    y,dy = x,np.zeros_like(x)
    shift = 220
    vals = np.zeros((shift+2*N,5),dtype=np.int64)
    for j in range(len(vals)):
        h = int(x@y)%prime
        m = int(ref@y)%prime
        vals[j] = np.array([h,h*h,m*m,2*h*int(x@dy%prime),2*m*int(ref@dy%prime)])%prime
        y,dy = (W@y)%prime,(W@dy+dW@y)%prime
    full = vals[:,0]
    need(full[0]==1 and not np.any(full[1:100]), "first physical root")
    b = int(np.flatnonzero((full[:-1]!=0)&(full[1:]!=0))[0])
    # Keep just the two probabilities, with their changes. The record
    # and source must not depend on any chosen sign of a square root.
    R,S,dR,dS = vals[shift:,1:].T
    need(np.all(R),"unbroken interval of nonzero amplitudes")
    seq = np.zeros(2*N,dtype=np.int64)
    dseq = np.zeros_like(seq)
    seq[0] = 1
    for j in range(1,len(seq)):
        inv = pow(int((2*u*pp%prime)*R[j-1]),-1,prime)
        g = int((S[j]-pp*R[j]-(pp*pp%prime)*R[j-1])*inv%prime)
        gd = int((dS[j]-pp*dR[j]-(pp*pp%prime)*dR[j-1]-(2*u*pp%prime)*g%prime*dR[j-1])*inv%prime)
        seq[j] = (seq[j-1]*g)%prime
        dseq[j] = (dseq[j-1]*g+seq[j-1]*gd)%prime
    need(np.array_equal(seq*full[shift]%prime,full[shift:]),"old relative amplitudes from two effects")
    Q,tr,dtr = response_degree(seq,dseq,prime)
    expected = 12800*u*pow(pp,7,prime)*(-1)**alt%prime
    need(not np.any(dtr[:100]) and dtr[100]==expected and expected!=0 and not np.any(dtr[101:113]),
         "actual differentiated first contact and gap from the two masses")
    return (N,int(Q[13]),int(Q[100]),b,int(full[b]),int(full[b+1]),int(tr[100]),int(dtr[100]))


def serial_moments(visits):
    # Full logarithmic derivative at the last stage. Use only the
    # right Spin symmetry already checked on the large sparse clock.
    moments = np.zeros(201)
    for c in (0,1):
        all_slots = np.arange(512)
        idx = ((all_slots>>7)%2==c)&((all_slots>>4)%2==0)
        powers = np.zeros((201,128,128))
        powers[0] = np.eye(128)
        for lag, op in visits:
            need(np.max(abs(op[idx][:,~idx])) < 1.e-12, "the same conserved part at every return")
        local = [(lag, op[idx][:,idx]) for lag,op in visits]
        for n in range(1,201):
            for lag, op in local:
                if n>=lag and np.any(powers[n-lag]):
                    f = op@powers[n-lag]
                    powers[n]+=f
                    moments[n]+=2*lag*np.trace(f)
    return moments


def serial_price(clock,coef):
    for neg in (0,1):
        left,right = [clock[alt,neg] for alt in (0,1)]
        dif = right-left
        close(dif[:100],0., "all earlier loops independent of the working comparison")
        close(dif[100],-12800*p**6, "same leading source on 100 paid stages")
        close(dif[101:113],0., "nothing before the shortest return")
        need(abs(dif[113:]).max()>1.e-4,"actual excursions present")
        seq=np.arange(101)
        Z=(359+2*coef[0])*2*12384+8*np.sum(coef[seq]*np.cos(seq*ALPHA)*left[seq])
        dz=8*math.cos(100*ALPHA)*coef[100]*dif[100]
        diff=math.log1p(dz/Z)/BETA
        need(0<abs(diff)<1.e-299, "full price without floating point subtraction of the background")
        print("100-command price",neg, 425*2*12384, Z, coef[100],diff, flush=True)
    close((clock[1,0]-clock[0,0])[100],(clock[1,1]-clock[0,1])[100],"unmodified first response")
    need(abs((clock[1,0]-clock[0,0])-(clock[1,1]-clock[0,1])).max()>1.e-4,
         "later responses need not agree")
    # Moving the same two working splitters on the way out and back,
    # with the medium and all four birth frames held fixed.
    J = bit_action(32, 2, np.array([[0.,-1.],[1.,0.]]))
    for alt in (0,1):
        unit = np.eye(32)
        change = np.zeros_like(unit)
        for k,gate in enumerate(returning_word(alt)[0][3:]):
            change = product(gate,change)
            if k in (12,26,48,62):
                change += product(gate,J,unit)
            unit = product(gate,unit)
        slope=100*p**3*np.trace(change)
        close(slope,(-1)**alt*12800*a*p**7,"differentiated full first return before any reconstruction")
        for neg in (0,1):
            seq = np.arange(101)
            cost = ((359+2*coef[0])*2*12384
                    +8*np.sum(coef[seq]*np.cos(seq*ALPHA)*clock[alt,neg][seq]))
            price = 8*math.cos(100*ALPHA)*coef[100]*slope/(BETA*cost)
            need(0<abs(price)<1.e-299, "retain the actual calibrated derivative")
            print("serial first trace and price derivative",alt,neg,slope,price,flush=True)


def active_reentry(value, offsets, alt, neg, t, witness):
    """No interruption before L+3. The new direction is now the live one.
    At the next eight cuts follow the same active inputs of both colours.
    """
    after = t-103
    stage = 90+after
    block = value[offsets[stage]:offsets[stage+1]]
    ix = np.arange(512)
    close(block[::2], 0., "the last new cell is active at the second entry")
    if after == 0:
        witness.append(block.copy())
        for c in (0, 1):
            sel = ((ix >> 1) & 1) == 1-c   # tape 3, the other record of c
            close((block[sel]**2).sum(axis=0), p**3, "one weight for both assertions")
            rate = (block[sel & (ix & 4 != 0)]**2).sum(axis=0)
            q = (p+p*p*(-1)**(c+alt))**2
            close(rate, p**3*KMAX*(q if c else 1-q), "retained u and active last cell")
        prob = (block[ix & 4 != 0]**2).sum(axis=0)
        print("single event at 103, old word, eight, mass, positive", alt, neg,
              np.sum(block[:, 0]**2), prob[0], flush=True)
        return prob
    I, J = spin_axes()
    F, S = (I, J) if neg else (J, I)
    which = (F, J, F, S, S, J, J, J)[after-1]
    # Checks the chronological action at every occupied stage, not
    # a separately injected Spin or a composite on a blank direction.
    moved = np.einsum("ij,xjbc->xibc", which, witness[-1].reshape(8,4,16,4))
    close(block, moved.reshape(block.shape), "old operation on the live second entry")
    witness.append(block.copy())
    if after == 8:
        close(block, (-1)**neg*witness[0], "actual completed active eight")
        for first, sign in (((0, 1), (1, -1)) if neg else ((2, -1), (4, 1))):
            source = witness[first].reshape(8,4,16,4)
            moved = np.einsum("ij,xjbc->xibc", sign*product(J,I), source)
            close(witness[first+2], moved.reshape(block.shape), "both orders have old subwords")


def same_stage_invert(total, zero, c):
    """Two conditional masses at 2L. No read of the old work register."""
    A, b = p**6, -p**(5-c)
    sign = 1 if total < A*A+b*b else -1
    B = sign*b
    x = ((total-A*A-B*B)/(2*A*B)-p)/p**2
    y = ((zero-(p*(A+B))**2-p**4*(A*A+B*B+2*A*B*x))
         /(2*p**3*(A+B))-B*x)/A
    d = (-1)**c*x
    return sign, (1+d)/2, (y+1-2*d*d)/8


def same_stage_test():
    """Use the whole charged serial clock. Vary the sign at just one
    old stage. The signed variant is a control, not a new primitive.
    """
    for alt in (0, 1):
        word = returning_word(alt)[0][3:]
        O = word_product(word)
        for neg in (0, 1):
            tail, starts = serial_writes(32, neg, True)
            # Same old input and same task deadline. Execute the waiting
            # slots before the births, then compare the entire written word.
            packed = word+[np.eye(32)]*74
            short, _, sv, _, sh, se, sw = assembled_clock(packed, tail, starts)
            need([n for n, _ in sv]==[174,35,28,23,13],"early waiting")
            need((sum(sh),se,sw)==(14752,82176,326400),"compact complete clock")
            earlier = word_product(packed+tail)
            tail = tail[:-1]+[np.eye(512)]*74+tail[-1:]
            close(earlier, word_product(word+tail), "same complete record before seam")
            need(359*50272>425*sum(sh),"strict comparison of full heat bounds")
            T, _, visits, _, H, edges, gross = assembled_clock(word, tail, starts)
            print("same deadline",len(H),"smaller",sum(sh),se,sw,"larger",sum(H),edges,gross)
            L = len(H)
            need([n for n, _ in visits] == [174,109,102,97,87], "only two fourth returns fit")
            need((sum(H), edges, gross)==(50272,224256,788160), "actual added cost")
            u = np.arange(32)//16
            control = np.arange(32)//8%2
            B = -p**(5-control)
            # All 32 columns test the formula. The signal itself uses
            # only one preparation with c in its golden superposition.
            initial = kron(np.eye(2)[:, :1], GOLD[:, :1], np.eye(2)[:, 1:], np.eye(4)[:, :1])
            for sign in (1,-1):
                V = T.copy()
                V.data[V.indices < 32] *= sign
                Y = np.eye(V.shape[0],32)
                for n in range(2*L):
                    Y = V @ Y
                    if n+1 == L:
                        close(Y[:32], sign*p**3*O, "single long visit")
                        if sign==1:
                            small = np.eye(short.shape[0],32)
                            for _ in range(L):
                                small = short @ small
                            close(small[:32],Y[:32],"identical first old return")
                pred = p**6*product(O,O)+sign*B[:,None]*O
                close(Y[:32], pred, "two long visits or a long and two short")
                err = np.max(abs(Y[:32]-pred))
                v = product(Y[:32], initial)[:,0]
                for c in (0,1):
                    pick = control==c
                    a0 = np.sum(v[pick & (u==0)]**2)/p**(1+c)
                    mass = np.sum(v[pick]**2)/p**(1+c)
                    lift, q, m = same_stage_invert(mass, a0, c)
                    need(lift==sign,"sign of old operation from same-stage read")
                    z0 = product(O,initial)[:,0]
                    d = (-1)**c*(np.sum(z0[pick]*initial[pick,0])/p**(1+c)-p)/p**2
                    close(q, (1+d)/2, "first moment")
                    # Independent original detector on the first pass.
                    probe = pick & (u==1) & (np.arange(32)//4%2==1) & (np.arange(32)%4!=0)
                    close(m, np.sum(z0[probe]**2)/(4*p**3*p**(1+c)), "second moment")
                print("same-stage",alt,neg,sign,"max error",err,"work",sum(H),edges,gross)
    # An independent work block with a variable transverse component.
    # The first old read cannot distinguish these two values at fixed k.
    for c in (0,1):
        cases = []
        for w in (0.,0.5):
            K = np.array([[0.25,w],[0.,0.]])
            B = p*np.eye(2)+p**2*K
            Q = product(B.T,B)
            R = np.linalg.cholesky(np.eye(2)-product(B,B.T)).T
            Y = np.vstack([B.T,R])
            close(product(Y.T,Y),np.eye(2),"columns of W transpose")
            close(product(Y,Y.T)[:2,:2],Q,"compression of reflected projection")
            D = product(np.eye(4)-2*product(Y,Y.T),np.diag([-1.,-1.,1.,1.]))
            O = kron(np.outer(GOLD[:,0],GOLD[:,0]),np.eye(4))+(-1)**c*kron(np.outer(GOLD[:,1],GOLD[:,1]),D)
            v = p**6*product(O,O)[:,0]-p**(5-c)*O[:,0]
            sign,q,m = same_stage_invert(sum(v*v),sum(v[:4]**2),c)
            close([sign,q,m], [1,Q[0,0],Q[1,0]**2], "rank-one transverse measurement")
            cases.append((q,m))
        close(cases[0][0],cases[1][0],"same first read")
        need(cases[1][1]-cases[0][1]>0.01,"missing component recovered")
        print("same first q, distinct m",c,cases)


def no_idle_execution():
    """One actual shift per status. The flag is the parity forced by the
    integer edge accounting. No success probabilities are conditioned away."""
    coef, adj, diag = thermal_coefficients()
    chi = BETA/22
    need(4*4**4*chi**2/12/(1-4*chi/5) < 8*p, "uniform even tail")
    for n in (1, 3, 5):
        r = 2**n
        d = 2*r
        base = np.arange(d)
        slot = (base % r) // (r//2)
        phase = base//r
        P = np.diag(np.repeat([1.,0.],d))
        info = 2+np.r_[phase,1-phase]
        zz = []
        for sign in (1,-1):
            W = []
            for s in (0,1):
                target = (1-phase)*r + (2*base)%r + (slot ^ s)
                w = np.zeros((d,d))
                w[target,base] = np.where(s*slot,sign,1)
                W.append(w)
            U = np.block([[a*W[0],-p*W[1]],[p*W[0],a*W[1]]])
            close(product(U.T,U),np.eye(2*d),"unitarity")
            close(product(P,U.T,np.eye(2*d)-P,U,P),p**2*P,"same feedback")
            i,j = np.nonzero(U)
            k = 1+((i//d)^(j//d))
            price2 = k+info[i]+info[j]
            need(not np.any(price2%2) and np.all(price2>0),"integer prices")
            close(U[i,j]**2,p**k,"all arrow weights")
            states = {(): (0,1.)}
            for t in range(n+1):
                following = {}
                for past,(col,weight) in states.items():
                    for row in np.flatnonzero(U[:,col]):
                        history = past+(row//d,)
                        need(history not in following,"one state per history")
                        following[history] = (row,weight*U[row,col])
                states = following
                need(len(set(j for j,_ in states.values()))==2**(t+1),"lossless every step")
            for bits,(row,amp) in states.items():
                code = sum(int(b)<<k for k,b in enumerate(reversed(bits[:-1])))
                need(row==bits[-1]*d+((n+1)%2)*r+code,"all old statuses")
                expected = math.prod(GOLD[t,s] for s,t in zip((0,)+bits,bits))
                close(amp,expected,"same signed amplitude from the actual initial state")
            R = np.eye(d)-product(W[0].T,W[1])
            x = np.eye(d)[:,r:r+1]
            gap = np.linalg.norm(product(R,x))
            close(gap,math.sqrt(2),"obligatory write conflicts with free cut")
            block = np.eye(2*d)-product(U.T,P,U)-product(U,P,U.T)
            close(block[:d,d:],-a*p*R,"entire cut block")
            close(np.trace(product(U,U)),4*p*(1+sign),"odd memory, second trace")
            co = np.linalg.eigvalsh((U+U.T)/2)
            Z = 359*2*d+2*sum(np.exp(-BETA*np.linalg.eigvalsh(
                np.eye(33)-adj-2*t*np.diag(diag))).sum() for t in co)
            trig = np.cos(np.outer(np.arange(1,len(coef)),np.arccos(np.clip(co,-1.,1.))))
            fourier = (359+2*coef[0])*2*d + 4*sum(coef[1:]*trig.sum(axis=1))
            close(Z/(2*d),fourier/(2*d),"all heat modes")
            zz.append(Z)
        need(zz[0]>zz[1],"same feedback, strictly different full price")
        print("no idle, memory",n,"histories",len(states),"Z",zz,
              "delta B", math.log(zz[0]/zz[1])/BETA,"cut bound",2*z*a*p*gap/(1-z*p*p))
    # Two consecutive recorded outcomes on the original unpadded clock.
    e = np.eye(32)
    for alt in (0,1):
        word = returning_word(alt)[0][3:]
        O = word_product(word)
        for neg in (0,1):
            tail, starts = serial_writes(32,neg,True)
            T,_,_,_,H,_,_ = assembled_clock(word,tail,starts)
            need(len(H)==100,"original length")
            value = np.eye(T.shape[0],32)
            for _ in range(100):
                value = T @ value
            close(value[:32],p**3*O,"original return")
            for c in (0,1):
                mask = (np.arange(32)//8==c)
                vector = value[:,8*c+4:8*c+5].copy()
                vector[32:] = 0
                vector[:32][~mask] = 0
                for _ in range(100):
                    vector = T @ vector
                proj = e[:,mask]
                K = product(proj.T,O,proj)
                v = np.eye(8)[:,4:5]
                effect = product(K.T,K,v)
                mass1 = np.linalg.norm(value[:32,8*c+4][mask])**2
                mass2 = np.linalg.norm(vector[:32][mask])**2
                m = np.sum(effect[np.arange(8)!=4]**2)/(16*p**6)
                close((mass2-mass1**2)/(16*p**18),m,"repeated event, no padding")
    for c in (0,1):
        for w in (0.,.5):
            K = p*np.eye(2)+p**2*np.array([[.25,w],[0.,0.]])
            Q = product(K.T,K)
            Y = np.vstack([K.T,np.linalg.cholesky(np.eye(2)-product(K,K.T)).T])
            D = product(np.eye(4)-2*product(Y,Y.T),np.diag([-1.,-1.,1.,1.]))
            A = p*np.eye(4)+p**2*(-1)**c*D
            first = p**6*sum(A[:,0]**2)
            twice = p**12*sum(product(A,A)[:,0]**2)
            close((twice-first**2)/(16*p**18),Q[1,0]**2,"nonzero transverse control")
    print("100 steps twice, both outcomes and nonzero transverse control verified")


def recorded_variations():
    """The old V carries the parity colouring. One memory shift is
    simultaneous with each edge, including returns, with no extra clock."""
    import itertools
    def ctrace(k, n):
        # Direct sum over cycles in the X eigenbasis, never over gate paths.
        g = math.gcd(n,k)
        ans = 0.
        for signs in itertools.product((1.,-1.), repeat=g):
            block = np.eye(2)
            for s in signs:
                block = product(GOLD,np.diag([1.,s]),block)
            ans += np.trace(np.linalg.matrix_power(block,k//g))
        return ans

    for n in (1,2,3,5):
        m = 2**n
        j = np.arange(m)
        old = j//(m//2)
        S = [np.eye(m)[:,(2*j)%m+(old^b)] for b in (0,1)]
        C = np.block([[a*S[0], -p*S[1]],[p*S[0], a*S[1]]])
        Q = np.diag(np.tile(old,2))
        X = kron(np.eye(2),np.eye(m)[::-1])
        close(product(X,C),product(C,X),"complement symmetry")
        close(product(X,Q,X),np.eye(2*m)-Q,"complement of oldest bit")
        power = np.eye(2*m)
        for k in range(1,23):
            power = product(power,C)
            t = np.trace(power)
            close(t,ctrace(k,n),"trace from cyclic words")
            close(t,2*np.trace(product(power,Q)),"exact half on filled bit")
            close(np.trace(product(power,np.eye(2*m)-2*Q)),0.,"one signed visit")

    # Small physical clock, varying the actual arrow on the first stage.
    # Test the differential of both terms and two exact controlled curves.
    def plane_exp(J,t):
        J2 = product(J,J)
        close(product(J2,J),-J,"independent rotation planes")
        return np.eye(len(J))+math.sin(t)*J+(1-math.cos(t))*J2
    coef,adj,diag = thermal_coefficients()
    def small_C(n):
        m = 2**n
        j = np.arange(m)
        b = j//(m//2)
        R = [np.eye(m)[:,(2*j)%m+(b^s)] for s in (0,1)]
        return np.block([[a*R[0],-p*R[1]],[p*R[0],a*R[1]]]),np.diag(np.tile(b,2))
    # Smaller explicit instance with a two-step confirmation.
    L,n = 2,3
    C,Q = small_C(n)
    m = len(C)
    I = np.eye(m)
    spin = np.array([[0.,-1.],[1.,0.]])
    zero = np.zeros((2,2))
    V = np.block([[zero,np.eye(2)],[plane_exp(spin,.31),zero]])
    K = np.block([[spin,zero],[zero,zero]])
    U = kron(C,V)
    P = kron(np.diag(np.repeat([1.,0.],m//2)),np.eye(4))
    def readout(W):
        close(product(P,W.T,np.eye(len(W))-P,W,P),p*p*P,"fixed full F")
        return np.linalg.eigvalsh((W+W.T)/2)
    def heat(W):
        e = readout(W)
        return 359*len(W)+2*sum(np.exp(-BETA*np.linalg.eigvalsh(
            np.eye(33)-adj-2*q*np.diag(diag))).sum() for q in e)
    def heat_slope(W,H):
        T = np.eye(len(W))
        total = 0.
        for k in range(1,len(coef)):
            T = product(T,W)
            total += 4*k*coef[k]*np.sum(T*H.T)
        return total
    H0,H1 = kron(I,K),kron(Q,K)
    slope = heat_slope(U,H0)
    close(slope,2*heat_slope(U,H1),"hidden equation with the complete heat series")
    need(abs(slope)>1.e-4,"a nonzero rolling-clock variation")
    t = .002
    delta = (heat(product(U,plane_exp(H1,t)))-heat(product(U,plane_exp(H1,-t))))/(2*t)
    close(delta,slope/2,"independent direct scene spectrum",3.e-7)
    sign = np.eye(len(U))-2*kron(Q,np.diag([1,1,0,0]))
    twisted = product(U,sign)
    readout(twisted)
    close(np.trace(product(twisted,twisted,H0)),0.,"zero leading twist response")
    x = np.eye(len(U))[:,:4]
    y = x.copy()
    v = x.copy()
    moved = product(U,plane_exp(H1,.2))
    for k in range(2*L):
        x,y,v = product(U,x), product(twisted,y), product(moved,v)
        close(x,y,"same preparation, all signed paths before the deadline")
        close(x,v,"same live history on the internal curve")
    print("direct small clock, heat slopes",slope,delta)

    # Original 100-step serial clock. A shift register of 199 memory bits
    # plus the current status covers the two successive readings.
    L,n = 100,199
    chi = BETA/22
    scaled = scaled_heat(200)
    logcoef = np.log(scaled)+np.arange(201)*math.log(chi)-np.array(
        [math.lgamma(k+1) for k in range(201)])
    traces = np.array([0.]+[ctrace(k,n) for k in range(1,199)])
    k = np.arange(1,199)
    close(traces[1:],2*np.cos(k*ALPHA)+1+(-1.)**k,"coprime transfer")
    rL = traces[L]
    need(rL>.4,"nondegenerate actual response")
    # All modes beyond 198 are bounded by the full dimension.
    for alt in (0,1):
        word = returning_word(alt)[0][3:]
        tail,starts = serial_writes(32,False,True)
        T,_,visits,_,width,arrows,gross = assembled_clock(word,tail,starts)
        need(len(width)==L and sum(width)==12384,"no inserted waiting")
        # Full V moments in the determinant, not the ready compression.
        vm = serial_moments(visits)
        shifts = 4*traces[1:L]*vm[1:L]*np.exp(logcoef[1:L])
        dim = 2**(n+1)*sum(width)
        background = (359+2*scaled[0])*dim
        early = math.fsum(shifts)
        # Compute log scales separately so that the background cannot
        # swallow a moving term when adding floating point numbers.
        price_heat = math.log(background)/BETA
        price_feedback = -(dim//2)*math.log1p(-z*p*p)
        gainlog = (math.log(4*L*rL/(BETA*background))+logcoef[L])/math.log(10)
        root = np.eye(sum(width),32)
        for _ in range(L):
            root = T@root
        H = root[:32]
        close(H,p**3*word_product(word),"full first old matrix")
        ii,jj = np.unravel_index(np.argmax(abs(H-H.T)),H.shape)
        gen = np.zeros_like(H)
        gen[jj,ii],gen[ii,jj] = 1.,-1.
        internal = np.trace(product(H,gen))/2
        tail_bound = 16*(4*chi/L)**13/rL
        need(abs(internal)>tail_bound,"nonstationary if independent filled-cell motion is free")
        # Response per unit trace of the first old return (before field conversion).
        excess = math.log10(8*dim/rL)+L*math.log10(chi/L)
        print("serial alt",alt,"trC100",rL,"Z base",background,"Z short",early,
              "heat price",price_heat,"feedback price",price_feedback,
              "log10 gain per old trace",gainlog,
              "hidden slope in gain units",internal,"tail bound",tail_bound,
              "log10 signed tail bound per norm",excess)
        if alt==0:
            oldm,oldH = vm,H
        else:
            close(vm[:L]-oldm[:L],0.,"all shorter returns")
            close((vm[L]-oldm[L])/L,np.trace(H-oldH),"full contrast to first return")
            print("100-step contrast in units of 4 a_L L",rL*(vm[L]-oldm[L])/L,
                  "signed contrast in those units",0.)
    from fractions import Fraction
    need(Fraction(1,3)-3*Fraction(1,15)**2==Fraction(8,25),"metric residual")


def tower_test():
    """No extra physical steps. Compare the exact diagonal support with
    terminal histories and with the Bernoulli passive lift."""
    def design(L):
        n, stop = 2*L-1, (3*L+1)//2
        return n, stop, sum(p**(n-k) for k in range(L,stop))

    for L in (2,3,4,6,8):
        n, stop, upper = design(L)
        m = 1 << n
        j = np.arange(m)
        first = j >> (n-1)
        # b is ordered from the oldest to the most recent status.
        def periodic(k):
            return (j >> k) == (j & ((1 << (n-k))-1))
        selected = np.logical_or.reduce([periodic(k) for k in range(L,stop)])
        altered = selected & (first == 1)
        sign = 1.-2.*altered
        close(sign[selected],-sign[::-1][selected],"paired signs on all possible returns")
        need(np.all(sign[first==0]==1.),"same signed arrows before the deadline")
        if L >= 4:
            need(altered.sum() < m//2,"strictly fewer changes than the entire filled half")
        mass = np.ones(m)
        independent = np.ones(m)
        last = np.zeros(m,dtype=int)
        for t in range(n):
            b = (j >> (n-1-t)) & 1
            mass *= GOLD[b,last]**2
            independent *= GOLD[b,0]**2
            last = b
        for weights in (mass,independent):
            close(sum(weights.tolist()),1.,"history measure")
            q = weights[altered].sum()
            need(0 < q <= upper and q < 1.,"rare support bound")
            close(np.sum(weights*sign),1.-2*q,"signed compression")
            close(np.sum(weights*(sign-1.)**2),4*q,"defect of the actual lift")
            close(1.-np.sum(weights*sign)**2,4*q*(1.-q),"no orthogonal compression")
        if L <= 4:
            R = [np.eye(m)[:,(2*j)%m+(first^s)] for s in (0,1)]
            C = np.block([[a*R[0],-p*R[1]],[p*R[0],a*R[1]]])
            current = np.eye(2*m)[:,:1]
            for t in range(2*L):
                close(current[np.tile(altered,2)],0.,"same prepared columns")
                current = product(C,current)
            close(np.sum(current.reshape(2,m)**2,axis=0),mass,"terminal joint distribution")
            power = np.eye(2*m)
        for k in range(L,stop):
            # With a cyclic boundary the old k status bits are forced
            # by b_(n-k+i) = b_i XOR s_(i-1), for 1 <= i <= k.
            prefix = j >> (n-k)
            word = prefix ^ (j & ((1 << k)-1))
            state = word & 1
            diag = periodic(k).astype(float)
            for i in reversed(range(k)):
                bit = (word >> i) & 1
                diag *= GOLD[bit,state]
                state = bit
            close(diag,diag[::-1],"same weight on the complementary word")
            close(np.sum(diag*sign),0.,"lost signed trace")
            if k == L:
                close(diag.sum(),2*math.cos(L*ALPHA)+1+(-1.)**L,"unmodified trace")
            if L <= 4:
                for _ in range(L if k == L else 1):
                    power = product(C,power)
                close(np.diag(power).reshape(2,m).sum(axis=0),diag,"complete matrix diagonal")
                close(np.trace(product(power,np.diag(np.tile(sign,2)))),0.,"single visit")
        print("periodic support",L,"altered",int(altered.sum()),"of",m,
              "terminal mass",mass[altered].sum(),"passive mass",q)

    # Direct switched work, without decomposing joint paths into tape
    # and work traces. A second, unaffected address supplies a control.
    from scipy.sparse import csr_matrix, kron as sparse_kron, block_diag, eye, diags
    L = 4
    n, stop, _ = design(L)
    m = 1 << n
    j = np.arange(m)
    first = j >> (n-1)
    changed = (first == 1) & np.logical_or.reduce([
        (j >> k) == (j & ((1 << (n-k))-1)) for k in range(L,stop)])
    R = [np.eye(m)[:,(2*j)%m+(first^s)] for s in (0,1)]
    C = csr_matrix(np.block([[a*R[0],-p*R[1]],[p*R[0],a*R[1]]]))
    def joint(t,u):
        def work(x):
            turn = np.array([[math.cos(x),-math.sin(x)],[math.sin(x),math.cos(x)]])
            return np.roll(block_diag([turn,np.eye(2*L-2)]).toarray(),2,axis=0)
        U = sparse_kron(C,block_diag([work(t),work(u)]),format="csr")
        label = np.zeros(4*L)
        label[2*L:2*L+2] = 1.
        W = U @ diags(1.-2.*np.kron(np.tile(changed,2),label))
        x = eye(U.shape[0],4*L,format="csr")
        y = x
        for _ in range(2*L):
            x,y = U @ x,W @ y
            close((x-y).toarray(),0.,"identical signed joint preparation")
        ans = []
        for step in (U,W):
            power = eye(U.shape[0],format="csr")
            for k in range(1,stop):
                power = step @ power
                if k >= L:
                    ans.append(power.diagonal().sum())
        return np.array(ans).reshape(2,-1)
    base = joint(.2,.2)
    left,right = joint(.4,.2)-base,joint(.2,.4)-base
    close(left[0],left[1],"first address keeps its response")
    close(left[0],right[0],"equal unmodified responses")
    need(abs(right[0,0])>.01,"live source at the old address")
    close(right[1],0.,"lost source after the sign change on the second address")
    print("joint L=4 contrast",right[0,0],right[1,0])

    L = 100
    n,stop,upper = design(L)
    rL = 2*math.cos(L*ALPHA)+2
    dim = 12384 * (1 << (n+1))
    tail = math.log10(8*dim/abs(rL))+(stop-L)*math.log10(BETA/(22*L))
    need(upper < 1.e-10 and tail < -100,"small passive defect, lost field")
    print("L",L,"K",stop,"mass upper",upper,"lift norm upper",2*math.sqrt(upper),
          "trace factor",rL,"changed",0,"log10 tail per norm",tail)
    close(-p**3,-(a*a)*(p*p),"old overlapping branches")


def port_returns():
    """The control is part of the existing input of the shift. No
    extra step for a phase, a reset or an outcome test is charged."""
    from fractions import Fraction
    from scipy import sparse
    _,Y = spin_axes()
    I = np.eye(4)
    close(product(Y,Y),-I,"order-four physical turn")
    # Exhaust the two-slot programme at a port with a transported name.
    gate = [I,Y]
    for c in range(2):
        for b in range(2):
            close(product(gate[c^b],gate[c^b]),
                  (-1)**b*product(gate[c],gate[c]),"port pair with a moving control")

    # Compare full joint matrices, including the moving tape and Spin.
    for L in (2,3,4):
        n = 2*L-1
        size = 1 << n
        j = np.arange(size)
        head = j >> (n-1)
        R = [np.eye(size)[:,(2*j)%size+(head^s)] for s in (0,1)]
        C = np.block([[a*R[0],-p*R[1]],[p*R[0],a*R[1]]])
        b1 = np.tile(head,2)
        b2 = np.tile((j>>(n-2))&1,2)
        close(C*b2[None,:],b1[:,None]*C,"same input bit after the first slot")
        base = sparse.kron(C,I,format='csr')
        def pulse(ctrl):
            return base @ sparse.block_diag([gate[b] for b in ctrl],format='csr')
        ones = np.ones_like(b1)
        B = pulse(ones)
        # Four turns in the old spin loop; the real clock below has 100 steps.
        half = pulse(ones-b1)
        step = sparse.eye(base.shape[0],format='csr')
        for k in range(1,2*L):
            step = base @ step
            tail = step @ sparse.kron(np.eye(2*size),Y.T,format='csr')
            t = (tail @ B).diagonal().sum()
            close((tail @ half).diagonal().sum(),t/2,"single marked turn with its old inverse")
        for c in (0,1):
            pair = pulse(c^b1) @ pulse(c^b2)
            original = (-1)**c * (base @ base)
            target = original @ sparse.diags(np.repeat(1-2*b2,4))
            need(abs(pair-target).max() < 1.e-13,"pulse pair generates the sign on all columns")
            before = sparse.eye(base.shape[0],format='csr')
            for _ in range(L-2):
                before = base @ before
            close((before @ pair).diagonal().sum(),0.,"full tape and Spin signed loop")

    # The last possible incomplete pair needs a separate reachability check.
    # Track stages only, allowing every branch at the seam.
    L = 100
    reaches = {0}
    for t in range(2*L):
        if t == 2*L-1:
            need(44 not in reaches and 84 in reaches,"deadline distinguishes the two slots")
        reaches = ({j+1 for j in reaches if j<L-1} |
                   ({0,65,72,77,87} if L-1 in reaches else set()))

    for alt in (0,1):
        word = returning_word(alt)[0][3:]
        suffix,starts = serial_writes(32,False,True)
        need(len(word)==64 and len(suffix)==36,"same clock")
        arm = (np.arange(32)>>3)%2
        old = np.where(arm[:,None],kron(np.eye(8),Y),np.eye(32))
        opposite = np.where(arm[:,None],np.eye(32),kron(np.eye(8),Y))
        for t in (44,45):
            close(word[t],old,"two actual adjacent ports of the second contact")
        close(suffix[20],kron(np.eye(8),Y,np.eye(8)),"slot 84 in the actual three turns")
        def returns(w,s):
            T,_,_,_,width,count,cost = assembled_clock(w,s,starts)
            cols = sparse.eye(sum(width),32,format="csr")
            for _ in range(L):
                cols = T @ cols
            return cols[:32,:].toarray(),(sum(width),count,cost)
        H,ledger = returns(word,suffix)
        full_pair = word.copy()
        full_pair[44:46] = [opposite,opposite]
        Hminus,ledger2 = returns(full_pair,suffix)
        full_single = suffix.copy()
        full_single[20] = np.eye(256)
        Hspin,ledger3 = returns(word,full_single)
        need(ledger==ledger2==ledger3,"same width, arrows, and original gross cost on each branch")
        close(Hminus,-H,"complete old return for the filled port pair")
        close(Hspin,product(kron(np.eye(8),Y.T),H),"missing quarter turn, including Spin")
        close(np.trace(Hspin),0.,"zero Spin trace on filled single port")
        if alt == 0:
            baseline = np.array([np.trace(H),np.trace(Hminus),np.trace(Hspin)])
        else:
            delta = np.array([np.trace(H),np.trace(Hminus),np.trace(Hspin)])-baseline
            r = 2*math.cos(L*ALPHA)+2
            response = r*np.array([delta[0],(delta[0]+delta[1])/2,(delta[0]+delta[2])/2])
            need(abs(response[0])>2.,"nonzero calibrated contrast")
            close(response,[response[0],0.,response[0]/2],"two-port and single-port responses")
            print("100 stages, old ledger",ledger,"normal, paired, single",response)
    chi = BETA/22
    bound = 40960*(8*chi/L)**13/r + 327680*(4*chi/L)**L/r
    print("single-port remainder per N_h in gain units",bound)
    need(Fraction(1,3)-2*(Fraction(1,225)+Fraction(49,450))==Fraction(8,75),
         "half of one source changes the metric equation")


def exchange_choice():
    """Compare the *whole* action for one occupied port at the 28-step
    return. The bounds use rational arithmetic, not subtraction of heats."""
    import itertools
    from fractions import Fraction as F

    # Four roles are permuted by the two verifiers. The induced action on
    # exterior degrees zero and four is computed from the permutation sign.
    def perm_sign(perm):
        return (-1)**sum(x>y for i,x in enumerate(perm) for y in perm[i+1:])
    def roles(op):
        return [2*x+y for x,y in (op(*divmod(i,2)) for i in range(4))]
    swap = roles(lambda x,y:(y,x))
    torus = roles(lambda x,y:(y,x^y))
    need(perm_sign(swap)==-1 and perm_sign(torus)==1,"orientation of role changes")
    S = np.diag([1,perm_sign(swap)])
    even,odd = (np.eye(2)+S)/2,(np.eye(2)-S)/2
    X,Y = spin_axes()
    I = np.eye(4)
    filled = kron(even,Y)+kron(odd,I)
    close(product(filled.T,filled),np.eye(8),"filled port on scalar lines")
    for perm in itertools.permutations(range(4)):
        act = kron(np.diag([1,perm_sign(perm)]),I)
        close(product(act,filled),product(filled,act),"covariance under role relabeling")
    def m(A):
        return (1+np.trace(product(Y.T,A))/4)/2
    close([m(filled[:4,:4]),m(filled[4:,4:])],[1.,.5],"one equivariant law")
    close(m(-Y),0.,"exchange alone does not ensure a nonzero signal")

    # Exact trace in Z[a]/(a^4+a^2-1). Multiplication by a and a^2
    # suffices to left-multiply a column by G diag(1,e).
    def root(x):
        return (x[3],x[0],x[1]-x[3],x[2])
    def linear(x,y,e):
        return tuple(i+e*j for i,j in zip(x,y))
    one,zero = (1,0,0,0),(0,0,0,0)
    def tape(g):
        total = zero
        for signs in itertools.product((-1,1),repeat=g):
            for col in (0,1):
                u,v = (one,zero) if col==0 else (zero,one)
                for e in signs*(28//g):
                    u,v = linear(root(u),root(root(v)),-e),linear(root(root(u)),root(v),e)
                total = linear(total,(u,v)[col],1)
        return total

    lo = F(6180339887498948482045868343656381,10**34)
    hi = lo+F(1,10**34)
    need(lo+lo**2 < 1 < hi+hi**2 and (1-lo)*2/22 < F(35,1000),"golden bracket")
    for g in (1,7):
        t = tape(g)
        need(t[1]==t[3]==0 and t[2]<0,"trace descends to Z[p]")
        rmin,rmax = t[0]+t[2]*hi,t[0]+t[2]*lo
        need(rmin>F(396,100) and 448*lo**2*rmin>670,"uniform early gap")
        print("exact r28",g,t,"bounds",float(rmin),float(rmax),"gap",float(448*lo**2*rmin))

    # Every stage word has at most k/13 marked slots. The bound includes
    # the difference of the two full traces and the choice of initial cut.
    need(F(6,5)**13 > 10,"word growth bound")
    step = F(35,29000)
    upper = 2*512*36*2**37*2*F(6,5)**36*step**8
    ratio = F(37,36)*2*F(6,5)*step
    need(upper/(1-ratio)<F(1,25000),"absolute tail below 0.00004 per old spectator")
    print("tail per spectator in units of 4 nu a28",float(upper/(1-ratio)))

    # End-to-end pulse substitution on the existing 100-stage apparatus.
    # Hold the occupied-bit choice fixed for the one visit in the short
    # path. The two tape weights are equal by the complement lemma.
    turns = [I,X,Y,product(X,Y)]
    for neg in (False,True):
        word = returning_word(int(neg))[0][3:]
        for B in turns+[-v for v in turns]:
            suffix,starts = serial_writes(32,neg,True)
            suffix[20] = kron(np.eye(8),B,np.eye(8))
            _,_,visits,_,width,count,cost = assembled_clock(word,suffix,starts)
            need((sum(width),count,cost)==(12384,72704,295616),"fixed paid ledger")
            traces = {k:op.diagonal().sum() for k,op in visits}
            close([traces[k] for k in (23,28,35)],[0.,-32*p*p*np.trace(B)/4,0.],
                  "the three short loops crossing the port")
            close(traces[13],(-1)**int(neg)*128*a,"unchanged final short return")
    need(F(1,3)-2*F(1,81)-F(25,81)==0 and
         F(1,3)-F(3,2)*F(26,81)==-F(4,27),"unequal weights retain solutions")
    print("two programme orders, all Q8 actions, unequal and common field weights checked")

    # A second independent change of wiring within the same clock.
    # Compute signed moments by imposing the parity of the status word.
    # No sampling and no floating point cancellation at k=100.
    def signed_cycle(L,marked,parity):
        acc = zero
        for col in (0,1):
            u,v = (one,zero) if col==0 else (zero,one)
            for i in range(L):
                e = parity*(-1 if i in marked else 1)
                u,v = linear(root(u),root(root(v)),-e),linear(root(root(u)),root(v),e)
            acc = linear(acc,(u,v)[col],1)
        return acc
    def cycle(L,marked):
        return linear(signed_cycle(L,marked,1),signed_cycle(L,marked,-1),1)
    for L in (2,4,6):
        n = 2*L-1
        j = np.arange(1 << n)
        first = j>>(n-1)
        mask = (1 << (L-1))-1
        status = (j>>(L-1))^(j&((1<<L)-1))
        weights = ((j>>L)==(j&mask)).astype(float)
        old = status&1
        for i in reversed(range(L)):
            bit = (status>>i)&1
            weights *= GOLD[bit,old]
            old = bit
        close(np.sum(weights*(1-2*first)*(1-2*((j>>(n-2))&1))),0.,
              "two distinct tape controls with odd separation")
        close(weights.sum(),2+2*math.cos(L*ALPHA),"closed status reduction")
    need(cycle(100,set(range(46,85)))==zero,"exact interaction of the two controls")
    def eval_a(vec,bounds):
        need(vec[1]==vec[3]==0,"even polynomial")
        return min(vec[0]+x*vec[2] for x in bounds)
    # Repeated bisection is unnecessary: 100 powers still fit a 120-digit bracket.
    scale = 10**120
    floorp = (math.isqrt(5*scale*scale)-scale)//2
    bracket = (F(floorp,scale),F(floorp+1,scale))
    r100 = eval_a(cycle(100,set()),bracket)
    need(r100>F(2,5),"positive tape factor")
    # Evaluate the actual 64 signed contact letters over Z[a]. Each matrix
    # entry is zero, a sign, a or a^2 up to sign.
    def exact_word(word):
        trace = zero
        values = [0.,1.,a,p]
        letters = []
        for op in word:
            entries = []
            for i,j in zip(*np.nonzero(op)):
                x = op[i,j]
                entries.append((i,j,values.index(abs(x))-1,1 if x>0 else -1))
            letters.append(entries)
        for col in range(32):
            vec = [zero]*32
            vec[col] = one
            for entries in letters:
                out = [zero]*32
                for i,j,power,sgn in entries:
                    if vec[j]==zero:
                        continue
                    t = vec[j]
                    for _ in range(power):
                        t = root(t)
                    out[i] = linear(out[i],t,sgn)
                vec = out
            trace = linear(trace,vec[col],1)
        for _ in range(6):
            trace = root(trace)
        return trace
    lower = [eval_a(exact_word(returning_word(alt)[0][3:]),bracket) for alt in (0,1)]
    need(min(lower)>F(1,5),"positive old trace for both actual words")
    factor = F(35,100000)
    error = 8192*(8*factor)**13 + F(4*12384*(1<<200),100)*factor**100
    need(error<F(1,10**28) and r100*min(lower)/2-error>F(39,1000),
         "cheaper paired programme suppresses the leading response")
    print("two controls, r100",float(r100),"old traces",list(map(float,lower)),
          "joint remainder",float(error))


def late_response():
    """At the first later field-dependent return, close the shifted X
    eigenlabels before evaluating the two-dimensional status trace."""
    from fractions import Fraction as F
    def closed(k,n,marks):
        need(k<=n and math.gcd(n,k)==1,"single shift orbit")
        mask = [int(i+1 in marks) for i in range(n)]
        eps = [-1]*n
        j = 0
        eps[0] = 0
        for _ in range(n):
            m = (j+k)%n
            v = eps[j]^mask[m]
            if eps[m]>=0 and eps[m]!=v:
                return []
            eps[m] = v
            j = m
        out = []
        for seed in (0,1):
            exponent,parity = 0,0
            for i in range(k):
                bit = eps[i]^seed^mask[i]
                parity ^= bit
                exponent = 1+(-1)**bit*exponent
            if parity==0:
                out.append(exponent)
        return out
    for n in (3,5,7):
        m = 1 << n
        j = np.arange(m)
        head = j >> (n-1)
        R = [np.eye(m)[:,(2*j)%m+(head^s)] for s in (0,1)]
        C = np.block([[a*R[0],-p*R[1]],[p*R[0],a*R[1]]])
        power = np.eye(2*m)
        for k in range(1,n):
            power = product(C,power)
            for i in range(1,n+1):
                for h in range(i+1,n+1):
                    sign = 1-2*(((j>>(n-i))^(j>>(n-h)))&1)
                    close(np.sum(np.diag(power)*np.tile(sign,2)),
                          2*sum(math.cos(t*ALPHA) for t in closed(k,n,[i,h])),
                          "full signed trace with pre-shift bits")
    for k,answer in ((100,[]),(113,[19])):
        need(closed(k,199,[46])==[] and closed(k,199,[46,85])==answer,
             "the old zero and first nonzero visit")
    # Exact power reduction: G^19 has diagonal a*(u+v*p).
    def root(x):
        return (x[3],x[0],x[1]-x[3],x[2])
    x,y = (1,0,0,0),(0,0,0,0)
    for _ in range(19):
        x,y = (tuple(i-j for i,j in zip(root(x),root(root(y)))),
               tuple(i+j for i,j in zip(root(root(x)),root(y))))
    scale = 10**40
    floorp = (math.isqrt(5*scale*scale)-scale)//2
    low,high = F(floorp,scale),F(floorp+1,scale)
    need(x[0]==x[2]==0 and min(x[1]+x[3]*v for v in (low,high))*F(786,1000)>F(995,1000)
         and low>F(786,1000)**2, "strict sign of the 113 coefficient")
    f = math.cos(19*ALPHA)
    print("exact cos(19 theta) coefficients",x,"signed factor",f)
    # Relative price units: 4 nu 113 a_113. Bound both finite words
    # beyond 113, also when the 199-bit cycle stops being coprime.
    step = F(35,114000)
    tail = 2*512*4*2**12*step**10/(1-2*step) + F(4*12384*(1<<200),113)*step**86
    need(tail < F(1,10**26),"all later returns in the finite contrast")
    for neg in (0,1):
        suffix,starts = serial_writes(32,neg,True)
        values = []
        for alt in (0,1):
            word = returning_word(alt)[0][3:]
            _,_,visits,_,_,_,_ = assembled_clock(word,suffix,starts)
            whole = serial_moments(visits)
            cross = (visits[0][1]@visits[-1][1]).diagonal().sum()
            close(whole[113]/113,cross,"one long cycle and the 13-step reentry")
            # At c=0 the old overlap is p+p^2*(-1)^alt.
            close(cross,-(-1)**neg*16*a*p**4*(p+(-1)**alt*p*p)**2,
                  "explicit two-programme observable")
            values.append(cross)
        contrast = f*(values[1]-values[0])
        need((-1)**neg*contrast>1.7,"nonzero paid contrast")
        print("pair and port, order",neg,"at 113",contrast,"tail",float(tail))
    scaled = scaled_heat(170)
    ratio = scaled[113]/scaled[100]*math.prod(BETA/(22*i) for i in range(101,114))
    print("a113/a100",ratio,"gain ratio",113*f*ratio/(100*(2+2*math.cos(100*ALPHA))))


def filled_assignment():
    """Stage-zero reconnection. Endpoints use bit 1 as the high bit.
    Verify the optimal signed entries without constructing a field gate."""
    from fractions import Fraction
    from scipy.optimize import linear_sum_assignment
    from scipy.linalg import block_diag

    def endpoint(b, s, L):
        # Shift L steps with constant port s, n=2*L-1.
        return ((b % (1 << (L-1))) << L) | ((b >> (L-1)) ^ (s*((1 << L)-1)))

    for L in (2, 3, 4):
        m = 1 << (2*L-1)
        j = np.arange(m)
        first = j // (m//2)
        R = [np.eye(m)[:, (2*j)%m+(first^s)] for s in (0,1)]
        C = np.block([[a*R[0], -p*R[1]], [p*R[0], a*R[1]]])
        power = product(np.eye(2*m), *([C]*L))
        N = m//2
        for s in (0,1):
            ids = s*m+j[m//2:]
            sub = power[np.ix_(ids,ids)]
            # Rows are endpoints and columns are initial names.
            src = j[(first==1) & (((j >> (L-2)) & 1)==1)]
            dst = endpoint(src,s,L)
            need(len(set(dst))==len(src)==N//2,"injective closed assignments")
            tgt = np.zeros_like(sub)
            tgt[dst-N,src-N] = a**L
            close(sub[dst-N,src-N],a**L,"constant status path")
            need(abs(sub-tgt).max() <= (p+1.e-12)*a**L,"gap to every other path")
            rows,cols = linear_sum_assignment(-abs(sub))
            close(abs(sub[rows,cols]).sum(),N*a**L/2,"whole assignment")
            need(np.all(tgt[rows,cols]>0,where=abs(sub[rows,cols])>1.e-13),
                 "every nonzero optimal entry is forced")
            # Spin twists may vary with the initial word and status.
            if L<=3:
                Y = spin_axes()[1]
                twist = block_diag(*(product(np.eye(4),*([Y]*int(i%4))) for i in range(N)))
                W = product(kron(sub,np.eye(4)),twist)
                rows,cols = linear_sum_assignment(-abs(W))
                close(abs(W[rows,cols]).sum(),4*N*a**L/2,"signed spin assignment")
        close(np.trace(power[:m//2,:m//2])+np.trace(power[m:m+m//2,m:m+m//2]),
              np.trace(power)/2,"empty part is unchanged")
        # An entire chronological test of the reconnection, before closing.
        T = np.eye(2*m)
        for s in (0,1):
            loc = s*m+np.arange(N,m)
            src = j[(first==1) & (((j >> (L-2)) & 1)==1)]
            dst = endpoint(src,s,L)
            fill = np.setdiff1d(j[N:],src)
            unfilled = np.setdiff1d(j[N:],dst)
            T[np.ix_(loc,loc)] = 0
            T[s*m+src,s*m+dst] = -1
            T[s*m+fill,s*m+unfilled] = 1
        close(product(T.T,T),np.eye(2*m),"charged columns form a permutation")
        reached = {0}
        for _ in range(2*L):
            idx = list(reached)
            close(T[:,idx],np.eye(2*m)[:,idx],"all prepared prefixes, including signs")
            reached = set(np.nonzero(C[:,idx])[0])
        need(len(reached)==2*m,"saturation at deadline")
        close(np.trace(product(power,T)),np.trace(power)/2-N*a**L,"tied weight")
    # The actual two-reflection block, d=16r. Vary its principal angles.
    d, r = 48,3
    proj = np.diag([1.]*r+[0.]*(d-r))
    val = []
    for c in (0,1):
        B = np.eye(r)*p
        B[0,0] += p*p*(1-2*c)/5
        basis = np.zeros((d,r))
        basis[:r] = B
        basis[r:2*r] = np.diag(np.sqrt(1-np.diag(B)**2))
        D = product(np.eye(d)-2*product(basis,basis.T),np.eye(d)-2*proj)
        v = np.array([a,p])
        M = np.outer(v,v)
        O = kron(M,np.eye(d))+(-1)**c*kron(np.eye(2)-M,D)
        close(product(O.T,O),np.eye(2*d),"two contacts")
        val.append([p**3*np.trace(O[u*d:(u+1)*d,u*d:(u+1)*d])/d for u in range(2)])
    h = np.array(val)
    need(np.min(abs(h))>.018 and np.array_equal(h<0,[[False,False],[False,True]]),
         "only the joint value c=u=1 reverses sign")
    close((-np.sign(h)*[p*p,p]).sum(axis=1)*[1,-1],[-1,-p**3],"lost balance")
    close(-np.ones(2)*[1,-1],[-1,1],"tied balance")
    # Independent rational certification of the late terms for all L >= 100.
    F = Fraction
    x = F(35,100000)
    err = 16*x**13/(1-x)+16*(x/F(78,100))**100/(1-x)
    need(err < F(1,10**43),"all later returns in a column repair")
    gap = F(18,1000)*(1-F(619,1000))
    need(gap>F(68,10000),"strict improvement after a missed match")
    L = 100
    N = 1 << (2*L-2)
    print("filled assignment L=100, N*a^L",N*a**L,"repair gap >",float(gap),
          "tail <",float(err))
    print("prices by (c,u) per work dimension",h.tolist(),"extra decrease",-2*h[1,1])
    print("tied weights",-1,1,"joint weights",-1,-p**3,"flat sum",-1-p**3)


def exact_access():
    """Single-bit controls. The joint affine updates of the writer and
    the work wire are charged as one matrix as in the recorded clock."""
    from fractions import Fraction as F
    from scipy import sparse
    here = {0}
    when = [[] for _ in range(100)]
    for t in range(200):
        for k in here:
            when[k].append(t)
        here = ({i+1 for i in here if i<99} |
                ({0,65,72,77,87} if 99 in here else set()))
    need([max(when[k]) for k in range(54,59)]==list(range(195,200)),
         "five available empty coordinates up to and including the deadline")
    for k in range(54,59):
        need(all(t+(59-k)<=200 for t in when[k]),"blank on every reachable input")
    # For G, conjugation of X and Z changes only its original
    # Pauli component plus terms divisible by 2.
    X = np.eye(2)[::-1]
    Z = np.diag([1.,-1.])
    close(product(GOLD,X,GOLD.T), (p-p*p)*X-2*a*p*Z,"G X G^t")
    close(product(GOLD,Z,GOLD.T), (p-p*p)*Z+2*a*p*X,"G Z G^t")
    # Check the signed permutation property of the real Spin generators.
    for B in spin_axes():
        pulse = sparse.block_diag([np.eye(4),B]).toarray()
        for axis in (X,Z):
            for bit in range(3):
                P = product(pulse,bit_action(8,bit,axis),pulse.T)
                j = np.arange(8)
                dst = abs(P).argmax(axis=0)
                need(np.all((dst^j)==dst[0]),"uniform Pauli translation")
                f = P[dst,j]
                close(f[j[:,None]^j],f[0]*np.outer(f,f),"affine Pauli sign")
    # Stage 0 transfer on the same long path. The middle crossing uses
    # the address sign before the final work flip; the full product is unchanged.
    c = (np.arange(32)>>3)%2
    mask = np.diag(2*c-1.)
    toggle = bit_action(32,0,X)
    def transfer(word):
        suffix,starts = serial_writes(32,False,True)
        T,_,_,_,width,count,cost = assembled_clock(word,suffix,starts)
        cols = sparse.eye(sum(width),32,format="csr")
        for _ in range(100):
            cols = T @ cols
        return cols[:32,:].toarray(),(sum(width),count,cost)
    r = 2+2*math.cos(100*ALPHA)
    for alt in (0,1):
        old = returning_word(alt)[0][3:]
        x,y = old[39:41]
        word = old[:39]+old[48:63]+[y,x,y,x,y,x,x,y]+[old[63],old[47]]
        close(word_product(word),word_product(old),"same two contacts after rescheduling")
        close(word_product(word[54:62]),word_product(old[39:47]),"same isolated product")
        filled = word.copy()
        for k in (54,58):
            filled[k] = product(word[k],toggle)
            close(filled[k],product(toggle,word[k]),"disjoint work factors")
        # Bit-controlled routed arm, all 32 working names, both contents.
        close(word_product(filled[54:62]),product(mask,word_product(word[54:62])),
              "bilinear phase from an address borrowed twice")
        H,ledger = transfer(word)
        D,other = transfer(filled)
        need(ledger==other==(12384,72704,295616),"same old paid ledger")
        close(D,product(mask,H),"return reads c at the old seam")
        close(product(H,mask),D,"return preserves c")
        h = [float(np.trace(H[np.ix_(c==i,c==i)])) for i in range(2)]
        close(r*(H+D)/2,r*product(np.diag(c),H),
              "only contact one survives")
        print("100 steps, work",alt,"contact traces",h,"removed",r*h[0],"remaining",r*h[1])
    # Exact gap: in c=0, d=8, ready rank 4, four identical principal
    # cosines p +/- p^2. Spin is already counted.
    # Last tap: two commuting controls on their work factors, but the
    # input b1 must be read BEFORE the writer overwrites it.
    for s in (0,1):
        for old in (0,1):
            for u in (0,1):
                w,bit = u^old, old^s
                need((w^bit^s,bit^s)==(u,old),"reversible joint update")
                need((w==(u^bit))==(s==0),"a later tap would change the comparison")
    # A matched signed permutation fixing b1=0 cannot be affine.
    for L in (4,5,100,132,284,414):
        n=2*L-1
        def endpoint(b):
            return ((b&((1<<(L-1))-1))<<L) | (b>>(L-1))
        b=(1<<(n-1)) | (1<<(L-2))
        other=b^(1<<(n-2))
        need((b^endpoint(b))!=(other^endpoint(other)),"nonconstant displacement")
    t = F(35,100000)
    tail = 8192*(8*t)**13 + F(4*12384*(1<<200),100)*t**100
    need(tail<F(1,10**28),"whole finite price tail")
    for alt in (0,1):
        H,_ = transfer(returning_word(alt)[0][3:])
        h0 = np.trace(H[np.ix_(c==0,c==0)])
        close(h0,16*p**3*(p+(-1)**alt*p*p)**2,"exact contact zero trace")
    print("tape tap 5 to 1, latest ticks", [max(when[k]) for k in range(54,59)],
          "tail",float(tail))


def causal_access():
    """A local test of (320) and a schedule with no contested wire."""
    from scipy import sparse
    from fractions import Fraction as F
    X = np.eye(2)[::-1]
    Z = np.diag([1.,-1.])
    before = product(toggle_at(8,2,1),toggle_at(8,1,0))
    after = before.T
    close(product(before.T,after),toggle_at(8,2,0),"causal order defect")
    close(product(before.T,bit_action(8,2,X),before),kron(X,X,X),
          "phase cone reaches the other endpoint")
    close(product(after.T,bit_action(8,0,Z),after),kron(Z,Z,Z),
          "reversed order carries a classical bit across the chain")
    plus = np.array([1.,1.])/math.sqrt(2)
    minus = plus*np.array([1.,-1.])
    for sign,qubit in ((1.,plus),(-1.,minus)):
        psi = np.kron(qubit,np.kron(plus,plus))
        y = product(before,psi[:,None])
        close(product(y.T,bit_action(8,2,X),y),[[sign]],"operational phase probe")
    # The latest stage reached from the old entrance. Short visits
    # are allowed in every order and signed interference is not needed.
    for L in (100,132,284,414):
        here = {0}
        latest = {}
        for t in range(2*L):
            for k in (L-46,L-45,L-44):
                if k in here:
                    latest[k] = t
                    need(t+L-42-k<2*L,"empty bit, even before the endpoint")
            here = ({j+1 for j in here if j<L-1} |
                    ({0,L-35,L-28,L-23,L-13} if L-1 in here else set()))
        need(list(latest.values())==list(range(2*L-5,2*L-2)),"last possible crossing")
    # The writer touches only input b1 (before the cyclic relabeling).
    # The other control has input b4, then b2. It never has input b1.
    I,J = spin_axes()
    c = (np.arange(32)>>3)%2
    masks = [np.eye(32), np.diag(2*c-1.), -np.eye(32)]
    def transfer(word,negative):
        suffix,starts = serial_writes(32,negative,True)
        T,_,_,_,width,count,cost = assembled_clock(word,suffix,starts)
        cols = sparse.eye(sum(width),32,format="csr")
        for _ in range(100):
            cols = T @ cols
        return cols[:32,:].toarray(),(sum(width),count,cost)
    for alt in (0,1):
        old = returning_word(alt)[0][3:]
        # Pull the final G_w and X_w through the first two letters of
        # the contact sign. The final work action is unchanged.
        word = old[:39]+old[48:62]+[old[39],old[62],old[40],old[63]]+old[41:48]
        need(len(word)==64,"no new stage")
        close(word[54],bit_action(32,2,GOLD),"w mixer")
        close(word[56],bit_action(32,2,X),"w flip")
        close(word_product(word),word_product(old),"whole chronological contact")
        # Also make both observed pulses nontrivial. When u=0, the
        # first and second u controls turn into active i pulses.
        live = word.copy()
        Xall = kron(np.eye(8),I)
        for k in (53,57):
            live[k] = np.where((np.arange(32)<16)[:,None],Xall,np.eye(32))
        for k in (54,56):
            live[k] = product(Xall,word[k])
        close(word_product(live),word_product(old),"compensated live pulses")
        occupied = live.copy()
        for k in (54,56):
            occupied[k] = word[k]
        close(word_product(occupied),product(masks[1],word_product(live)),
              "filled case removes both live pulses")
        for neg in (False,True):
            suffix,_ = serial_writes(32,neg,True)
            def indicated(seq):
                # Use the actual prepared slot and all Spin inputs.
                out = word_product(seq+suffix[:-1]).reshape(32,16,32)
                return np.sum(out[:,6,:4]**2,axis=0)
            close(indicated(live),4*p**3*(1-p**6)*alt,"registered 0110 on c=0")
            if alt==0:
                x,y = old[39:41]
                ordered = old[:39]+old[48:63]+[y,x,y,x,y,x,x,y]+[old[63],old[47]]
                reversed_update = ordered.copy()
                reversed_update[58] = product(bit_action(32,0,X),ordered[58])
                close(indicated(ordered),0.,"oldest bit read before replacement")
                close(indicated(reversed_update),p**6,"late read, conditional on s=1")
            H,base = transfer(word,neg)
            need(base==(12384,72704,295616),"full old size and arrow ledger")
            for schedule,mask in ((live,masks[0]),(occupied,masks[1])):
                r,ledger = transfer(schedule,neg)
                close(r,product(mask,H),"unchanged real old transfer")
                need(ledger==base,"same ledger for the compensated pulses")
            f = 2+2*math.cos(100*ALPHA)
            scores = []
            for rot,mask in zip((np.eye(4),I,J),masks):
                change = kron(np.eye(8),rot)
                filled = word.copy()
                for k in (54,56):
                    filled[k] = product(change,word[k])
                    close(filled[k],product(word[k],change),"non-overlapping working wires")
                close(word_product(filled),product(mask,word_product(word)),"full paid action")
                D,ledger = transfer(filled,neg)
                need(base==ledger,"all paid arrows, including the two new turns")
                close(D,product(mask,H),"transfer on all old names")
                scores.append(f*float(np.trace((H+D)/2)))
            close(scores[2],0.,"both contacts suppressed")
            close(scores[1],f*np.trace(H[np.ix_(c==1,c==1)]),"surviving contact")
            print("disjoint slots, work and final order",alt,int(neg),"coefficients",scores)
    # Direct comparison of the three-step *joint* unitary with
    # moving tape on a short test register, including coherent inputs.
    m = 16
    j = np.arange(m)
    b1 = j//8
    R = [np.eye(m)[:,(2*j)%m+(b1^s)] for s in (0,1)]
    C = np.block([[a*R[0],-p*R[1]],[p*R[0],a*R[1]]])
    for ctrl in (0,1):
        A = kron(C,np.eye(4))
        B = kron(C,(np.eye(4),J)[ctrl])
        for rot,sign in ((I,2*ctrl-1),(J,-1)):
            def step(tap):
                bit = np.tile((j>>(4-tap))%2,2)
                return A@ sparse.block_diag([(np.eye(4),rot)[t] for t in bit],format="csr")
            effect = product(step(2),B,step(4))
            head = np.repeat(np.tile(j%2,2),4)
            close(effect,product(A,B,A)*np.where(head,sign,1)[None,:],"moving phase and controls")
    t = F(35,100000)
    tail = 8192*(8*t)**13 + F(4*12384*(1<<200),100)*t**100
    need(tail<F(1,10**28),"all later finite returns")
    print("c=0 order weights",4*p**3*(1-p**6),p**6,"finite tail <",float(tail))


def growing_record():
    """All readable binary levels, with the same forward isometries.
    Compare two square closures only where the finite tree terminates."""
    from fractions import Fraction as F
    from scipy import sparse
    for n in range(2,9):
        m=(1<<n)-1
        h=1<<(n-1)
        x=np.arange(m)
        sign=1-2*(x>=h).astype(int)
        # For every old input, including status 1, all interior
        # edges are genuine appends, also at the child labelled 0.
        E=np.eye(m)
        branches=[E[:,(2*x+s)%m] for s in range(2)]
        C=np.block([[a*branches[0],-p*branches[1]],[p*branches[0],a*branches[1]]])
        close(product(C.T,C),np.eye(2*m),"full tree completion")
        close(product(C[m:,:m].T,C[m:,:m]),p*p*E,"constant cut")
        need((2*h)%m==1,"first read from the old preparation")
        names={1}
        for t in range(1,n):
            need(all(0<z<h for z in names),"no sign before saturation")
            children=[(2*z+s)%m for z in names for s in (0,1)]
            need(len(set(children))==1<<t,"full readable growth")
            for z in names:
                for s in (0,1):
                    child=(2*z+s)%m
                    need((child or m)==2*z+s,"intertwining on the entire level")
            names=set(children)
        need(names=={0}|set(range(h,m)),"last complete layer")
        need((2*(h-1)+1)%m==0 and (2*0+0)%m==0,"finite wrap is explicit")
        # The exceptional self-paired word is h-1. Its diagonal
        # is zero until time n, then generally nonzero.
        R=sparse.csr_matrix(C)
        U=np.eye(2*m)
        for k in range(1,n+1):
            U=R@U
            d=U.diagonal().reshape(2,m).sum(axis=0)
            close(d,d[::-1],"paired cycles")
            close(np.sum(sign*d),d[h-1],"single unpaired address")
            if k<n:
                close(d[h-1],0.,"exact one-contact erasure")
            if n%k==0:
                close(d.sum(),2*((1<<k)-1)*a**k,"all diagonal names")
            elif math.gcd(n,k)==1:
                close(d.sum(),2*math.cos(k*ALPHA),"coprime trace")
        need(abs(d[h-1])>1.e-6,"no false extension beyond the bound")
    # No odd return at the exceptional address. The nearest
    # representatives of a return would lie outside the digit range.
    for n in (100,101,200,201,300,900):
        m=(1<<n)-1
        for k in range(1,n):
            word=(-((1<<k)-1)*(m//2))%m
            need(word>=(1<<k),"no odd return modulo the larger tree")
    L=100
    big=2*((1<<L)-1)*a**L
    small=2*math.cos(L*ALPHA)
    need(big>1.e19 and small< -1.59,"true nonzero gain at 200 and 201")
    # tr(G^(2j))=2 T_j(2p-1) in Z[p]. Bound p rationally.
    lo=F(61803398874989484820458683436563811772030917980576,10**50)
    hi=lo+F(1,10**50)
    need(lo+lo**2<1<hi+hi**2,"golden interval")
    u,v=(2,0),(-2,4)
    for j in range(2,51):
        i,k=v
        u,v=v,(-2*i+4*k-u[0],4*i-6*k-u[1])
    for b in (lo,hi):
        need(F(-160,100)<v[0]+v[1]*b<F(-159,100),"certified change of sign")
    # Exact outward bound on the difference of the complete heat
    # sums beyond the first term, divided by 4 nu L a_L r_L.
    t=F(35,100000)
    tail=F(8*12384,100)*F(8,5)**100*(2*t)**13/(1-2*t)
    need(tail<F(1,10**15),"full heat remainder")
    for alt in (0,1):
        work=returning_word(alt)[0][3:]
        for neg in (False,True):
            suffix,starts=serial_writes(32,neg,True)
            T,_,_,offsets,width,count,fee=assembled_clock(work,suffix,starts)
            need((sum(width),count,fee)==(12384,72704,295616),"complete time ledger")
            # Stage 1 preserves c; the sign is placed at its input.
            z=1-2*((np.arange(32)&8)==0).astype(float)
            close(product(work[0],np.diag(z)),product(np.diag(z),work[0]),"c carried")
            y=sparse.eye(sum(width),32,format="csr")
            for _ in range(L):
                y=T@y
            H=y[:32].toarray()
            q=16*p**3*(p+(-1)**alt*p**2)**2
            close(np.trace(H[z<0][:,z<0]),q,"actual erased sector")
            need(q>.20,"strictly distinct price at both depths")
            print("growing tree",alt,int(neg),"two, one, gap in first units",
                  float(np.trace(H)),float(np.trace(H[z>0][:,z>0])),q)
    print("depths 200,201: trace factors",big,small,"full normalized tail <",float(tail))


def terminal_return_law():
    """Vary the entire terminal completion, keeping every interior arrow.
    The age cut for resolvents and the status cut in Book03 are different."""
    from fractions import Fraction as F
    rng=np.random.default_rng(350)
    def orth(d):
        return np.linalg.qr(rng.standard_normal((d,d)))[0]
    def block(U,k):
        return U[:k,:k],U[:k,k:],U[k:,:k],U[k:,k:]
    mult=product
    def price_kernel(U,m):
        A,B,C,D=block(U,m)
        X=A/a
        Y=-mult(B,C,X.T)/(p*p)
        E=np.eye(m)
        close(mult(X.T,X),E,"active transfer")
        close(mult(Y.T,Y),E,"one excursion determines the other column")
        J=mult(C,X.T)/p
        T=np.block([[E,0*E],[0*E,J]])
        close(mult(T.T,U,T),np.block([[a*X,-p*Y],[p*X,a*Y]]),"recovered U")
        for t in (0.25,0.33j):
            close(det(np.eye(2*m)-t*U),
                  det(E-a*t*(X+Y)+t*t*mult(X,Y)),"noncommuting pencil")
        return X,Y
    # Arbitrary independent port frames, not just permutation clocks.
    for m in (2,5,8):
        X,Y,J=orth(m),orth(m),orth(m)
        U=np.block([[a*X,-p*mult(Y,J.T)],[p*mult(J,X),a*mult(J,Y,J.T)]])
        x,y=price_kernel(U,m)
        close(x,X,"first portal")
        close(y,Y,"second portal")
    for n in (3,4,5,6):
        M=(1<<n)-1
        H=1<<(n-1)
        x=np.arange(M)
        age=np.array([(int(j) or M).bit_length()-1 for j in x])
        idx=np.tile(age,2)
        final=idx==n-1
        # Cut after age 0: next possible return length n.
        old=idx==0
        new=~old
        E=np.eye(M)
        base=[E[:,(2*x+s)%M] for s in (0,1)]
        # Also test arbitrary unitary choices of output holes on each
        # status, preserving the first arrow from the prepared state.
        for mode in range(3):
            pair=[]
            for s,b in enumerate(base):
                r=b.copy()
                if mode==1:
                    r[:,x>=H]*=-1
                if mode==2:
                    q=np.flatnonzero((age==n-1)&(x!=H))
                    r[:,q]=mult(r[:,q],orth(len(q)))
                pair.append(r)
            U=np.block([[a*pair[0],-p*pair[1]],[p*pair[0],a*pair[1]]])
            close(mult(U.T,U),np.eye(2*M),"full completion")
            price_kernel(U,M)
            # Upper bound for recovering the original active status.
            # In mode 1 change of initial sign is global for this test.
            v=np.eye(2*M)[:,H:H+1]
            for _ in range(n):
                v=mult(U,v)
            w=(1+p**(3*n))/2
            close(np.sum(v[:M]**2),w,"mass at last age")
            need(np.sum(mult(U,v)[M:]**2)+1.e-12 >=
                 (math.sqrt(p*(1-w))-p*math.sqrt(w))**2,"reset obstruction")
            S=U.copy(); S[:,final]=0
            W=U[:,final]
            V=np.eye(2*M)[final,:]
            close(mult(*([S]*n)),0.,"strict growth")
            t=0.31
            K=mult(V,np.linalg.inv(np.eye(2*M)-t*S),W)
            close(det(np.eye(2*M)-t*U),det(np.eye(K.shape[0])-t*K),
                  "all returns at last layer")
            order=np.r_[np.flatnonzero(old),np.flatnonzero(new)]
            A,B,C,D=block(U[np.ix_(order,order)],2)
            tail=C
            power=np.eye(2*M)
            archive=np.eye(D.shape[0])
            for k in range(1,n):
                if k==1:
                    close(A,0.,"no immediate return")
                else:
                    close(mult(B,tail),0.,"no early return through an extension")
                    tail=mult(D,tail)
                power=mult(power,U)
                archive=mult(archive,D)
                close(np.trace(power),np.trace(archive),"all early heat in archive")
            transfer=A+t*mult(B,np.linalg.inv(np.eye(len(D))-t*D),C)
            need(np.linalg.norm(transfer,2)<=t**(n-1)+1.e-12,"delay bound")
        print("terminal completion: depth",n,"modes",mode+1,"first possible return",n)
    # Transport an arbitrary old work through the entire tree and
    # repair the actual first input. Earlier moments are invariant.
    n=4
    H=1<<(n-1)
    M=2*H-1
    x=np.arange(M)
    age=np.tile([(int(j) or M).bit_length()-1 for j in x],2)
    C=np.block([[a*np.eye(M)[:,2*x%M],-p*np.eye(M)[:,(2*x+1)%M]],
                [p*np.eye(M)[:,2*x%M], a*np.eye(M)[:,(2*x+1)%M]]])
    from scipy.linalg import block_diag
    V=orth(3)
    L=orth(3)
    # A rotation in a fixed two-plane supplies a proper tangent.
    def rotated(u):
        c,s=math.cos(u),math.sin(u)
        return mult(np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]]),L)
    def power(A,j):
        return mult(np.eye(3),*([A]*j))
    start=np.kron(C,V)
    for Y in (rotated(.2),rotated(-.1)):
        T=block_diag(*[mult(power(Y,j),power(V,j).T) for j in age])
        fixed=mult(T,start,T.T)
        prepared=slice(3*H,3*H+3)
        repair=mult(power(Y,n-1),power(V,n).T,Y)
        fixed[:,prepared]=mult(fixed[:,prepared],repair)
        direct=np.kron(C,Y)
        keep=np.repeat(age<n-1,3)
        keep[prepared]=True
        close(fixed[:,keep],direct[:,keep],"all growing and prepared inputs")
        close(mult(fixed.T,fixed),np.eye(6*M),"orthogonal repair")
        active=slice(0,3*M)
        close(mult(fixed[active,active].T,fixed[active,active]),
              p*np.eye(3*M),"retained compression preserved")
        for k in range(1,n):
            close(np.trace(mult(*([fixed]*k))),np.trace(mult(*([start]*k))),
                  "no shorter loop after preparation repair")
        need(abs(np.trace(mult(*([fixed]*n)))-np.trace(mult(*([start]*n))))>1.e-6,
             "nth moment must be checked separately")
    print("boundary transport: prepared column fixed, first changed power",n)
    # Conservative trace and first derivative tail after dividing by
    # 4 nu L a_L |r_L| at both full lengths, per unit operator variation.
    t=F(35,100000)
    for n in (200,201):
        m=50
        b=n-m+1
        bound=F(4*((1<<n)-1)*12384*b,100)*t**(b-100)/(1-2*t)
        need(bound<F(1,10**100),"early-sector normalized tail")
        print("depth",n,"retained levels",m,"derivative tail <",float(bound))
    w=(1+p**600)/2
    print("active reset: failure at least",(math.sqrt(p*(1-w))-p*math.sqrt(w))**2)


def open_cut_current():
    """First variation in time-dependent rectangular columns and cuts."""
    from scipy.linalg import expm
    rng=np.random.default_rng(365)
    def frame(m,n):
        return np.linalg.qr(rng.standard_normal((m,n)))[0]
    def skew(n):
        A=rng.standard_normal((n,n))
        return (A-A.T)/n
    def effect(W,P,R):
        E=product(W,P)
        return product(E.T,np.eye(len(R))-R,E)
    def loss(W,P,R):
        return -np.log1p(-z*np.linalg.eigvalsh(effect(W,P,R))).sum()/z
    def current(W,P,R):
        E=product(W,P)
        M=product(E,np.linalg.inv(np.eye(len(P))-z*effect(W,P,R)),E.T)
        return product(R,M)-product(M,R)
    for trial in range(4):
        U,V=frame(6,3),frame(10,6)
        P,Q,R=[product(x,x.T) for x in (frame(3,2),frame(6,3),frame(10,4))]
        K,L,H=skew(6),skew(10),skew(6)
        J=current(U,P,Q)
        T=current(V,Q,R)
        def moved(t):
            g=expm(t*H)
            q=product(g,Q,g.T)
            return (loss(product(expm(t*K),U),P,q)+loss(product(expm(t*L),V),q,R))
        step=1.e-5
        deriv=(moved(step)-moved(-step))/(2*step)
        expected=np.trace(product(J,K-H))+np.trace(product(T,L+product(V,H,V.T)))
        close(deriv,expected,"both independent movements and interior equation",3.e-9)
        # A free last cut sees all off-diagonal components.
        need(np.linalg.norm(T)>1.e-3,"nonzero last current on generic inputs")
    one=np.diag([1.,0.])
    Q=np.diag([1.,0.,1.,0.])
    U=np.zeros((4,2))
    U[:2,0]=GOLD[:,0]
    U[2:,1]=GOLD[:,1]
    J=current(U,one,Q)
    close(product(U.T,J,U),0.,"registered output has no incoming angular source")
    close(abs(J[0,1]),a*p/(1-z*p*p),"terminal calibration obstruction")
    print("open independent cut derivative",2*z*abs(J[0,1]))


def open_tower_price():
    """G12 on actual forward edges, no map out of the last layer."""
    from scipy.linalg import eigvalsh, solve_triangular
    zones=np.array([9,11,13])
    c=1./(35-zones)
    w=np.sqrt(c*zones)
    B=np.outer(w,w)
    np.fill_diagonal(B,0.)
    def heat_chain(length):
        # Chain eigenvalues of S+S*+last. All 33 scene modes.
        xi=2*np.cos((2*np.arange(length)+1)*math.pi/(2*length+1))
        h=np.eye(3)[None,:,:]-B[None,:,:]-xi[:,None,None]*np.diag(c)
        core=np.exp(-BETA*np.linalg.eigvalsh(h)).sum()
        side=(np.exp(-BETA*(1-xi[:,None]*c))*(zones-1)).sum()
        return 359*length+2*(core+side)
    values=[0.]+[heat_chain(k) for k in range(1,102)]
    def heat(dims):
        return math.fsum(float(d-e)*values[len(dims)-i]
                         for i,(d,e) in enumerate(zip(dims,[0]+dims)))
    def small(N,seed):
        rng=np.random.default_rng(seed)
        dims=[1<<j for j in range(N+1)]
        offset=np.cumsum([0]+dims)
        dim=int(offset[-1])
        S=np.zeros((dim,dim))
        active=np.zeros(dim,dtype=bool)
        active[0]=True
        for j in range(N):
            # Independent signed frames in each registered history.
            for u in range(dims[j]):
                r=offset[j]+u
                b=offset[j+1]+2*u
                S[b:b+2,r]=GOLD[:,u%2]*rng.choice([-1,1])
                active[b]=True
        P=np.diag(active.astype(float))
        Q=np.eye(dim)-P
        I=np.eye(dim)
        out=P.copy()
        out[offset[-2]:]=0.
        F=product(P,S.T,Q,S,P)
        close(F,p*p*out,"outgoing active columns only")
        close(product(S.T,S),np.diag(np.arange(dim)<offset[-2]).astype(float),
              "finite step is a partial isometry")
        # Schur return to the active port, without closing history.
        A=product(P,S,P)
        B1=product(P,S,Q)
        C1=product(Q,S,P)
        D1=product(Q,S,Q)
        R=A+product(B1,solve_triangular(I-D1,C1,lower=True))
        hit=np.zeros(dim)
        for j in range(N):
            sl=slice(offset[j],offset[j+1])
            hit[sl]=(1-p**(N-j+1))*active[sl]
        close(product(R.T,R),np.diag(hit),"all real return delays and unresolved mass")
        T=product((I-S).T,I-S)
        top=np.zeros(dim)
        top[offset[-2]:]=1
        close(T,2*I-S-S.T-np.diag(top),"finite endpoint term")
        # Independent verification with the full scene incidence.
        if N<=3:
            group=np.repeat(np.arange(3),zones)
            adj=(group[:,None]!=group).astype(float)
            f,g=np.nonzero(np.triu(adj))
            incidence=np.eye(33)[f]-np.eye(33)[g]
            need(len(f)==359,"original scene")
            norm=np.diag(np.sqrt(c[group]))
            spatial=product(incidence,norm)
            lap=np.kron(product(spatial.T,spatial),I)+np.kron(norm**2,T)
            whole=359*dim+2*np.sum(np.exp(-BETA*eigvalsh(lap)))
            close(whole/sum(dims),heat(dims)/sum(dims),"all Hodge modes")
        A=np.linalg.eigvalsh(T)
        expected=[]
        for j,d in enumerate(dims):
            l=N+1-j
            vals=2-2*np.cos((2*np.arange(l)+1)*math.pi/(2*l+1))
            expected.extend(list(vals)*(d-(dims[j-1] if j else 0)))
        close(A,np.sort(expected),"complete open chain spectrum")
    for N in (1,2,3,5,6):
        small(N,9)
        small(N,42)
    print("open tree: actual active returns, leakage and full heat verified")
    def price(dims):
        r=dims[0]+sum(d//2 for d in dims[1:-1])
        logZ=math.log(heat(dims))
        J=-r*math.log1p(-z*p*p)
        return r,logZ/BETA,J
    for alt in (0,1):
        work=returning_word(alt)[0][3:]
        for neg in (False,True):
            suffix,_=serial_writes(32,neg,True)
            word=work+suffix
            need(len(word)==100,"no added operation")
            dims=[32]
            colour=np.array([bin(i>>2).count("1")%2 for i in range(32)])
            edges=gross=0
            for k,U in enumerate(word):
                close(product(U.T,U),np.eye(U.shape[1]),"isometric command")
                need(U.shape[1]<<k==dims[-1],"working dimensions")
                dims.append(U.shape[0]<<(k+1))
                row,col=np.nonzero(U)
                exponent=np.rint(2*np.log(abs(U[row,col]))/math.log(p)).astype(int)
                following=np.full(U.shape[0],-1)
                following[row]=(colour[col]+exponent+1)%2
                need(np.min(following)>=0,"all work rows")
                for s in range(2 if k else 1):
                    for t in range(2):
                        power=exponent+1+(s!=t)
                        raw_fee=power+4+(colour[col]^s)+(following[row]^t)
                        need(not np.any(raw_fee%2),"paid open arrows")
                        close((GOLD[t,s]*U[row,col])**2,p**power,"individual weight")
                        copies=1<<max(k-1,0)
                        edges+=copies*len(row)
                        gross+=copies*int((raw_fee//2).sum())
                colour=following
            out=word_product(word).reshape(32,16,32)
            prob=np.sum(out[:,6,:4]**2,axis=0)
            close(prob,4*p**3*(1-p**6)*alt,"real record")
            if alt==0 and not neg:
                ref=dims,edges,gross,price(dims)
                print("100 open movements: dimension, arrow count, gross",sum(dims),edges,gross)
                print("outgoing P rank, heat, log determinant",ref[-1])
                print("last increments: heat, determinant",
                      [v-u for u,v in zip(price(dims[:-1])[1:],ref[-1][1:])])
            need((dims,edges,gross,price(dims))==ref,"equal price in every orientation")
            print("work and orientation",alt,int(neg),"record 0110",float(prob[0]))
    # Two independent reversals, each repeated in the inverse work.
    # Only signs change. Every complete record test at a fixed
    # diagonal cut has the same one-step Gram spectrum.
    D=np.diag([(-1)**(k//4%2) for k in range(32)])
    for neg in (False,True):
        suffix,_=serial_writes(32,neg,True)
        base=returning_word(0)[0][3:]
        table=[]
        for i,j in ((0,0),(0,1),(1,0),(1,1)):
            work=base.copy()
            for b in (12,48):
                for k,flip in ((b+2,i),(b+3,j)):
                    if flip:
                        work[k]=product(work[k],D)
                        close(abs(work[k]),abs(base[k]),"same unsigned arrows")
            out=word_product(work+suffix).reshape(32,16,32)
            table.append(float(np.sum(out[:,6,0]**2)))
        q=4*p**3*(1-p**6)
        close(table,[0,q,q,0],"nonadditive measured order")
        print("sign reversals",int(neg),table,"mixed record",table[0]-table[1]-table[2]+table[3])


def marked_spectrum():
    """Fixed blank preparation and two actual readings, Book 03, 03.26.1.
    Basis order: status, program, arm, two records, quaternion.
    Work is tested before tracing the program or the status.
    """
    li,lj=spin_axes()
    eye=np.eye(2)
    bit=np.diag([0.,1.])
    flip=eye[::-1]
    def pair(A,B):
        return kron(eye-bit,A)+kron(bit,B)
    def build(reverse):
        # First work step prepares the selector itself.
        gates=[kron(GOLD,np.eye(32)),kron(eye,GOLD,np.eye(16))]
        def letter(s):
            return (pair(np.eye(16),kron(np.eye(4),li)) if s=='X'
                    else kron(np.eye(8),lj))
        for u,v in zip("XXXXYYYY","XYXXXYYY"):
            left,right=(v,u) if reverse else (u,v)
            gates.append(pair(letter(left),letter(right)))
        x=kron(eye,letter('X'))
        gates.extend([x,x,gates[1],x,x])
        for op in [kron(flip,eye),kron(eye,flip)]:
            gates.append(kron(eye,pair(np.eye(4),op),np.eye(4)))
        return [kron(GOLD,W) for W in gates]
    A,B=build(False),build(True)
    need(len(A)==len(B)==17,"actual stages")
    J=kron(eye,np.array([[0.,-1.],[1.,0.]]),np.eye(32))
    status,sel,arm,r,s,spin=np.unravel_index(np.arange(128),(2,2,2,2,2,4))
    P=np.diag(1.-status)
    def paid_arrows(word):
        color=(status+sel+arm+r+s)%2
        initial=color.copy()
        total=edges=0
        for j,W in enumerate(word):
            close(product(W.T,W),np.eye(128),"whole arrow isometry")
            H=product(W,P)
            close(product(H.T,np.eye(128)-P,H),p**2*P,"same cut on all inputs")
            y,x=np.nonzero(W)
            k=np.rint(np.log(W[y,x]**2)/math.log(p)).astype(int)
            close(W[y,x]**2,p**k,"arrow exponents")
            other=(color+1+int(j in (0,1,12))+arm*int(j in (15,16)))%2
            twice=k+4+color[x]+other[y]
            need(not (twice%2).any(),"integral charging")
            edges+=len(x)
            total+=int(twice.sum()//2)
            color=other
        close(color,initial,"returned color")
        return edges,total
    charges=paid_arrows(A)
    need(charges==paid_arrows(B),"same arrows and gross charge")
    for U,V in zip(A,B):
        close(product(J,U,J.T),V,"simultaneous conjugacy for every temporal block")
    close(product(J,P),product(P,J),"cut fixed")
    blank=np.eye(128)[:,:4]
    def read(y,q):
        close(y[r!=s],0.,"readers agree")
        hit=y[(r==1)&(s==1)]
        close(product(hit.T,hit),q*np.eye(4),"arbitrary normalized spin input")
        return float((hit[:,0]**2).sum())
    W,T=word_product(A),word_product(B)
    q0=read(product(W,blank),KMAX*p**2)
    q1=read(product(T,blank),KMAX*p)
    close(q1-q0,4*p**6,"strict difference")
    close(product(J.T,T,J),W,"transporting preparation removes contrast")
    # Check the normalized incidence on the full scene. Only single
    # stage blocks of d^*d enter the marked product, no trace truncation.
    zone=np.repeat(np.arange(3),[9,11,13])
    i,j=np.where(np.triu(zone[:,None]!=zone[None,:]))
    incidence=np.eye(33)[j]-np.eye(33)[i]
    R=np.diag((2+(incidence**2).sum(axis=0))**(-.5))
    C=product(R.T,R)
    def marked(word,q):
        spatial=np.eye(33)
        y=blank
        for U in word:
            spatial=product(-C,spatial)
            y=product(U,y)
        h=y[(r==1)&(s==1)]
        close(np.sum(spatial**2)/np.sum(np.diag(C)**34),1.,
              "scene normalization")
        close(product(h.T,h),q*np.eye(4),"marked product")
    marked(A,q0)
    marked(B,q1)
    def q(t):
        M=np.eye(128)*math.cos(t)+J*math.sin(t)
        return read(product(M,W,M.T,blank),KMAX*(p*math.cos(t)-a*math.sin(t))**2)
    h=1.e-5
    close((q(h)-q(-h))/(2*h),-8*a*p**4,"record derivative",2.e-9)
    # At layer 16 the first record is real. Layer 17 writes the second.
    # The remaining active directions come only from actual prefixes.
    # Open histories give identical blocks for each active status prefix.
    def interior(word,split,q):
        work=[gate[:64,:64]/a for gate in word]
        Y=np.eye(64)[:,:4]
        M=np.diag(r[:64].astype(float))
        price=0.
        for j,V in enumerate(work):
            E=product(V,Y)
            target=p**2*np.eye(E.shape[1])
            if j==0 and split:
                Y=np.column_stack((E*(1-sel[:64,None])/a,E*sel[:64,None]/p))
            elif j==15:
                target+=p*product(E.T,M,E)
                vals=([p**2]*4+[p**2+p*KMAX]*4 if split else [p**2+p*q]*4)
                close(np.linalg.eigvalsh(target),vals,"reachable spectrum")
                Y=product(np.eye(64)-M,E)
                Y=Y/np.sqrt((Y**2).sum(axis=0))
            else:
                Y=E
            close(product(Y.T,Y),np.eye(Y.shape[1]),"normalized live basis")
            # golden active and refused outputs in the two fresh histories
            K=np.vstack([a*E,p*E])
            Q=np.eye(128)-kron(eye-bit,product(Y,Y.T))
            F=product(K.T,Q,K)
            close(F,target,"interior compression on all stages, including suffix")
            price-=2**max(j-1,0)*np.log1p(-z*np.linalg.eigvalsh(F)).sum()
        return price
    delta=interior(B,False,q1)-interior(A,False,q0)
    close(delta,4*2**14*(np.log1p(-z*(p**2+p*q0))-np.log1p(-z*(p**2+p*q1))),
          "actual determinant difference")
    separate=interior(B,True,q1)-interior(A,True,q0)
    close(separate,0.,"all resolved paths")
    print("interior log determinant cost difference, coherent %.12f, resolved %.12f"%
          (delta,abs(separate)))
    print("marked spectrum: stages 17, edges and charge",charges,
          "record %.12f %.12f gap %.12f slope %.12f"%(q0,q1,q1-q0,-8*a*p**4))


def arm_frame(x, theta):
    """Conditional spans of one sharp real arm. Logical bit is first.
    Transpose (no conjugation) extends the real formula for complex steps.
    """
    width = x.shape[0]//2
    co, si = np.cos(theta), np.sin(theta)
    U = kron(np.array([[co, -si], [si, co]]), np.eye(width))
    blocks = np.split(product(U.T, x), 2)
    parts = []
    for i, block in enumerate(blocks):
        gram = product(block.T, block)
        close(gram, gram[0, 0]*np.eye(len(gram)), "passive old Spin")
        need(gram[0, 0].real > 0., "each conditional branch is occupied")
        parts.append(product(U[:, i*width:(i+1)*width], block)/np.sqrt(gram[0, 0]))
    return np.hstack(parts)


def arm_model(q):
    # An explicit representative of the two-reflection plane of (Sk6-8).
    # Spin multiplicity and status histories are treated outside this plane.
    co, si = np.sqrt(1-q), np.sqrt(q)
    W = np.array([[co, -si], [si, co]])
    Z = np.diag([-1., 1.])
    C = product(W.T, Z, W)
    D = product(Z, C, Z, C)
    first = np.eye(2)[:, :1]
    x = product(kron(GOLD.T, np.eye(2)), np.vstack((a*first, p*product(D, first))))
    u, v = np.split(x, 2)
    s = product(v.T, v).item()
    h = 2*product(u.T, v).item()
    return x, s, h


def arm_fields(offset, vectors, prefactor, h, complete, report=False):
    """Full determinant after removing exact field-independent factors.
    The gain and derivative are both per identical status/Spin copy.
    """
    b = z*p/(1-z*p*p)
    step = 1.e-18
    q = anchor+offset
    _, s, off = arm_model(q)
    close(s, 4*KMAX*q*(1-q), "comparison order")
    close(off, -a*p*s, "sign in the actual inverse mixer")
    ds = 4*KMAX*(1-2*q)
    t = 1-2*s/KMAX
    delta = s*(1-s/KMAX)
    need(q > .5 and t < 0 and s > .5 and delta > 0, "regular common question")
    def value(w):
        x, mass, offdiag = arm_model(w)
        ell = 1-2*mass
        A = 4*mass*(1-mass)
        # Smooth representative of cot(2 theta) = offdiag * ell / A.
        theta = math.pi/4-.5*np.arctan(offdiag*ell/A)
        result = [-np.log1p(-b*mass)]
        for angle in (-math.atan2(p, a), theta, 0.):
            L = arm_frame(x, angle)
            Y = product(L[2:].T, L[2:])
            close(np.trace(Y), 1., "remove only the constant trace")
            area = Y[0, 0]*Y[1, 1]-Y[1, 0]*Y[0, 1]
            result.append(-np.log1p(b*b*area/(1-b)))
        result.append(-np.log1p(-b*product(x[:2].T, x[:2]).item()))
        return np.array(result)
    d = s*(1-s)
    slopes = np.array([b*ds/(1-b*s), -b*b*t*ds/(1-b+b*b*delta),
                       -b*b*(1-2*s)*ds/(1-b+b*b*d)])
    need(np.all(slopes < 0), "one physical sign for all three nonzero sections")
    probe = value(q+1j*step).imag/step
    close(probe[:3]/slopes, 1., "actual inverse, adaptive minimum and joint question")
    close(probe[3], 0., "final split is silent", 1.e-26)
    major_slope = -b*ds/(1-b*(1-s))
    close(probe[4]/major_slope, 1., "full cost at the sharper, higher-weight arm")
    gain = 4*prefactor*np.abs(np.append(slopes, major_slope))/h**2
    raw = np.array([value(q+1j*step*dq).imag/step for dq in vectors]).T
    out = raw[[0, 1, 2, 4]]/(h**4*gain[:, None])
    out[-1] *= -1
    close(out, -complete, "same 74 rows with the actual open gains", 3.e-10)
    close(raw[3]/(h**4*gain[1]), 0., "missing field operator in output split", 3.e-10)
    # The field increment may be much smaller than one ulp at the
    # anchor. Retain it in the full scalar determinant for the selected
    # section. The field columns themselves come from the real scene.
    from decimal import Decimal, localcontext
    with localcontext() as context:
        context.prec = 110
        P = (Decimal(5).sqrt()-1)/2
        B = P/(2**20-P**2)
        K = 4*P**3
        Q0 = P*P+P**4
        increment = Decimal.from_float(float(offset))
        Q = Q0+increment
        def price_at(w):
            return -(1-B*(1-4*K*w*(1-w))).ln()
        if increment:
            need(Q != Q0 and price_at(Q) != price_at(Q0), "retain the actual field offset")
        G = -B*4*K*(1-2*Q)/(1-B*(1-4*K*Q*(1-Q)))
        dh = Decimal.from_float(float(h))
        gamma = 4*G*Decimal.from_float(float(prefactor))/dh**2
        eps = Decimal("1e-12")
        def row(dq):
            shift = eps*Decimal.from_float(float(dq))
            return float((price_at(Q+shift)-price_at(Q-shift))/(2*eps*gamma*dh**4))
        high = np.array([row(dq) for dq in vectors])
        close(high, complete, "full high precision selected action on all rows", 3.e-10)
        if report:
            print("retained scalar increment, action change and selected row error",
                  f"{increment:.10E}", f"{price_at(Q)-price_at(Q0):.10E}",
                  np.max(abs(high-complete)), flush=True)
    if report:
        print("arm slopes per copy at q", q, *probe, "actual gains per copy", *gain,
              "max normalized row error", np.max(abs(out+complete)), flush=True)


def arm_global():
    """Price comparison over a growing history with a full root.
    Each stage has one active child per earlier history, including failures.
    """
    alpha = -math.log1p(-z*p*p)
    b = z*p/(1-z*p*p)
    c = -math.log1p(-b)
    need(2*alpha > c > alpha, "rank gap pays even the whole previous saving")
    rng = np.random.default_rng(390)
    n, d, j, N = 8, 2, 2, 5
    eye = np.eye(n)
    U, V = eye[:, :d], eye[:, d:2*d]
    widths = [1]+[1 << (i-1) for i in range(1, N+1)]
    def unit(n, k):
        return np.linalg.qr(rng.normal(size=(n, k)), mode="reduced")[0]
    for s in (arm_model(anchor)[1], .2):
        Z = math.sqrt(1-s)*U+math.sqrt(s)*V
        K = math.sqrt(s)*U-math.sqrt(1-s)*V
        ops = [eye]*N
        ops[j] = np.hstack((Z, K, eye[:, 2*d:]))
        close(product(ops[j].T, ops[j]), eye, "whole order and first copy")
        major, minor = (V, U) if s > .5 else (U, V)
        mu = max(s, 1-s)
        base = alpha*(n+d*sum(widths[1:N]))+c*(n-d)
        low = base-widths[j]*d*math.log1p(-b*(1-mu))
        def evaluate(mode):
            post = {"major": major, "minor": minor, "coherent": Z, "both": np.hstack((U, V)),
                    "mixed": np.hstack((U[:, :1], V[:, 1:]))}.get(mode)
            cuts = [[eye]]
            for i in range(1, N+1):
                stage = []
                for w in range(widths[i]):
                    L = U if i <= j else post
                    if mode == "free":
                        r = int(rng.integers(d, n+1))
                        L = unit(n, r)
                        if i == j:
                            L = np.hstack((U, product(eye[:, d:], unit(n-d, r-d))))
                        elif i == j+1:
                            # Any two disjoint conditional images in the cut.
                            k = int(rng.integers(max(0, r-4), min(4, r)+1))
                            L = np.hstack((product(eye[:, [0, 1, 4, 5]], unit(4, k)),
                                           product(eye[:, [2, 3, 6, 7]], unit(4, r-k))))
                    stage.append(L)
                cuts.append(stage)
            total, excess = 0., 0
            for i, op in enumerate(ops):
                for w, H in enumerate(cuts[i]):
                    # Earlier active histories end in 0. On extending by
                    # a fresh 0, their index among current histories doubles.
                    L = cuts[i+1][2*w]
                    if i == j:
                        close(product(H, H.T, U), U, "old prepared columns active")
                        cross = product(U.T, L, L.T, V)
                        if mode != "coherent":
                            close(cross, 0., "the two conditional records remain readable")
                        else:
                            need(np.linalg.norm(cross) > .1, "same pure arrival loses the sharp test")
                    link = product(L.T, op, H)
                    F = np.eye(H.shape[1])-p*product(link.T, link)
                    total -= np.log1p(-z*np.linalg.eigvalsh(F)).sum()
                    if i:
                        excess += H.shape[1]-d
            if mode != "coherent":
                need(total >= low+(alpha-c/2)*excess-1.e-18, "all paid layers in the rank bound")
            return total
        close(evaluate("major")/low, 1., "sharp global bound attained")
        close(evaluate("coherent")/base, 1., "cheaper unmarked arrival")
        need(evaluate("minor") > low and evaluate("mixed") > low, "two other stationary ranks")
        close((evaluate("both")-base)/(alpha*d*sum(widths[j+1:N])), 1.,
              "keeping both outcomes active has zero field slope")
        for _ in range(16):
            evaluate("free")
        print("root and both paid successors, s, unmarked, sharp minimum, rank gap",
              s, base, low, alpha-c/2)
    # A cut can preserve the two recorded inputs without commuting
    # with the tested projector on every unsubmitted input.
    L = (np.hstack((U[:, :1], V[:, 1:]))+eye[:, 4:6])/math.sqrt(2.)
    B = product(L, L.T)
    close(product(U.T, B, V), 0., "orthogonal images suffice")
    M = product(V, V.T)
    need(np.linalg.norm(product(M, B)-product(B, M)) > .1, "stronger than required")


def arm_widths():
    """Global active-rank formula and constrained stationary rotations."""
    rng = np.random.default_rng(39019)
    d = 4
    eye = np.eye(4*d)
    U, V, E, F = np.split(eye, 4, axis=1)
    alpha = -math.log1p(-z*p*p)
    b = z*p/(1-z*p*p)
    c = -math.log1p(-b)
    def frame(n):
        return np.linalg.qr(rng.normal(size=(d, n)), mode="reduced")[0]
    def block(Z, L):
        Y = product(Z.T, L, L.T, Z)
        return -np.log1p(-b*(1-np.linalg.eigvalsh(Y))).sum()
    for s in (arm_model(anchor)[1], .2):
        Z = math.sqrt(1-s)*U+math.sqrt(s)*V
        major, minor = (V, U) if s > .5 else (U, V)
        lam = min(s, 1-s)
        for k in range(2*d+1):
            best = np.hstack((major[:, :min(k, d)], minor[:, :max(0, k-d)]))
            bound = max(d-k, 0)*c-min(k, 2*d-k)*math.log1p(-b*lam)
            close((block(Z, best)-bound)/b, 0., "sharp value for every width")
            for i in range(max(0, k-d), min(k, d)+1):
                # Different, noncommuting ranges in the incoming old names.
                P, Q = frame(i), frame(k-i)
                R, S = product(U, P), product(V, Q)
                closed = np.hstack((R, S))
                L = np.hstack((.8*R+.6*E[:, :i], .6*S+.8*F[:, :k-i]))
                close(product(U.T, L, L.T, V), 0., "readable after the forbidden cross terms vanish")
                need(block(Z, L)+1.e-19 >= block(Z, closed) >= bound-1.e-19,
                     "removal of oblique components, then the width bound")
                if k:
                    need(block(Z, L) > block(Z, closed), "strict ascent on a hidden tilt")
                W = product(Z.T, closed, closed.T, Z)
                H = (1-b)*np.eye(d)+b*W
                R0 = product(P, P.T)
                D = product(np.linalg.inv(H), R0)
                # A stationary pair has [R0,R1]=0. Check the full gradient
                # by moving only one of the old input subspaces.
                T = rng.normal(size=(d, d))
                T -= T.T
                dz = (1-s)*b*product(T, R0)-b*(1-s)*product(R0, T)
                direct = -np.trace(product(np.linalg.inv(H), dz))
                close((direct-(1-s)*b*np.trace(product(D-D.T, T)))/b, 0.,
                      "independent rotation at retained conditional rank")
                if 0 < i < d and 0 < k-i < d:
                    need(np.linalg.norm(D-D.T) > 1.e-12, "a hidden equation before reduction")
        # A whole number of complete histories can demand zero, one or
        # both copies. No relative sign can be assigned to the middle term.
        for k in range(2*d+1):
            for n in range(k, 2*d+1):
                def sharp(width):
                    return max(d-width, 0)*c-min(width, 2*d-width)*math.log1p(-b*lam)
                need(sharp(n) >= sharp(k)-c*(n-k)-1.e-19, "gain from all extra seats")
        print("sharp width 0..8, s, fixed rank coefficient, shift per copy",
              s, alpha-c/2, -math.log1p(-b*lam))


def arm_arithmetic():
    """Exact integer pair in 1,p. Compare the continuous exceptional point."""
    from decimal import Decimal, localcontext
    def mul(x, y):
        u, v = x
        a0, a1 = y
        return u*a0+v*a1, u*a1+v*a0-v*a1
    def diff(x, y):
        return x[0]-y[0], x[1]-y[1]
    P, one = (0, 1), (1, 0)
    P2 = mul(P, P)
    P3 = mul(P2, P)
    contrast = diff(diff(one, mul((2, 0), P2)), mul((2, 0), mul(P2, P2)))
    mass = mul(mul((4, 0), P3), diff(one, mul(contrast, contrast)))
    close(mass[0]+mass[1]*p, arm_model(anchor)[1], "exact centre")
    D = 1 << 20
    close(1./D, z, "integral inverse fugacity", 0.)
    with localcontext() as context:
        context.prec = 85
        pp = (Decimal(5).sqrt()-1)/2
        w = D+(D-1)*pp
        actual = mass[0]+mass[1]*pp
        K = 4*pp**3
        q0 = pp**2+pp**4
        for m in (1 << 69, 1 << 140):
            r = int((m*(w-actual)/(2*w-1)).to_integral_value())
            t = m-r
            need(0 < r < m, "genuine opposite assignments")
            coeff = diff(mul((r, 0), one), mul((r-t, 0), (D, D-1)))
            need(coeff[0]-coeff[1] == t and coeff != mul((m, 0), mass),
                 "no exact cancellation in the golden ring")
            target = (coeff[0]+coeff[1]*pp)/m
            q = (1+(1-target/K).sqrt())/2
            need(0 < abs(q-q0) < Decimal(1.e-12), "real cancellation next to the anchor")
            need(abs(r/(w-target)-t/(w-1+target)) < Decimal("1e-44"),
                 "analytic cancellation under different assignments")
            print("analytic zero, number of histories times Spin, r, q shift",
                  m, r, f"{q-q0:.9E}")


def arm_pairs(word, sent, no, yes, s, report):
    """Keep the complete rank at every layer. Charge the two previous
    statuses separately and retain both their children, even if inactive.
    """
    d = sent.shape[1]
    ident = np.eye(d)
    split = np.hstack((no, yes))
    empty = split[:, :0]
    next_both = product(word[69], split)
    b = z*p/(1-z*p*p)
    def evaluate(live, prior_failure):
        need(live.shape[1]+prior_failure.shape[1] == 2*d, "one paired rank")
        # The two arrivals reside on different old histories. Only the
        # one previously active enters F. Both will be available later.
        ledger = np.zeros((2, 2, 2))  # old status, new status, record event
        second = np.zeros((2, 2))
        for old, L in enumerate((live, prior_failure)):
            close(product(no.T, L, L.T, yes), np.zeros((d, d)), "unchanged recorded bit")
            close(np.linalg.norm(product(next_both, next_both.T, word[69], L)-product(word[69], L)),
                  0., "no additional loss in either history")
            children = np.stack((GOLD[0, old]*sent, GOLD[1, old]*sent))
            active = product(L, L.T, children[0])
            archived = children.copy()
            archived[0] -= active
            if old == 0:
                F = np.einsum("swi,swj->ij", archived, archived)
                close(F+product(active.T, active), ident, "whole marked input charged")
            for current, Q in enumerate(archived):
                returned = GOLD[0, current]*product(word[69], Q)
                close(product(next_both, next_both.T, returned), returned,
                      "both histories can re-enter on the very next paid step")
                for outcome in range(2):
                    part = Q[1-outcome::2]
                    later = returned[1-outcome::2]
                    ledger[old, current, outcome] = np.linalg.norm(part)**2/d
                    second[old, outcome] += np.linalg.norm(later)**2/d
        return F, ledger, second
    both = evaluate(split, empty)
    neither = evaluate(empty, split)
    keep0 = evaluate(no, yes)
    keep1 = evaluate(yes, no)
    for result, loss in ((both, 0.), (neither, 1.), (keep0, s), (keep1, 1-s)):
        close(result[0], (p*p+p*loss)*ident, "all four feedback spectra at fixed ranks")
    close(neither[1][0].sum(axis=0), [1-s, s], "the whole signal goes through Q")
    close(neither[2][0], (p*p+p**4)*np.array([1-s, s]), "exclusive archived signal returns")
    # Forward paths 010 and 100 end at the same status. Each has two
    # flips and one no-flip. No added control bit or new command.
    def amplitude(path):
        return math.prod(GOLD[t, u] for u, t in zip((0,)+path, path))
    close(amplitude((0, 1, 0)), amplitude((1, 0, 0)), "equal old preparation weights")
    for left, right in zip(zip(both, neither), zip(keep0, keep1)):
        close(sum(left), sum(right), "same first effect and unlabelled trace/readout by outcome")
    close((product(keep0[0], keep0[0])+product(keep1[0], keep1[0])
           -product(both[0], both[0])-product(neither[0], neither[0])),
          -2*p*p*s*(1-s)*ident, "different second moments on the identical rank schedule")
    gap = -d*(1 << 64)*math.log1p(b*b*s*(1-s)/(1-b))
    need(gap < 0., "conditional answer and history incidence affect price")
    if report:
        print("paired equal ranks and aggregated Q records, exclusive return, balanced price gap",
              *neither[2][0], gap)


def arm_choice():
    """Same real state, active rank, charge, first moment and complete record."""
    b = z*p/(1-z*p*p)
    first = np.eye(2)[:, :1]
    start = kron(first, GOLD[:, :1], first, np.eye(4))
    eye = np.eye(4)
    for alt in (0, 1):
        work = returning_word(alt)[0][3:]
        for negative in (False, True):
            word = work+serial_writes(32, negative, True)[0]
            need(len(word) == 100, "same growing clock")
            close(word[47], kron(GOLD, np.eye(16)), "last mixer on this bit")
            early = product(word_product(word[:47]), start)
            left, right = np.split(early, 2)
            close(product(left.T, left), p*eye, "live first arm")
            close(product(right.T, right), p*p*eye, "live second arm")
            transport = word_product(word[47:68])
            lin = product(transport, np.hstack((np.vstack((left/a, 0*right)),
                                               np.vstack((0*left, right/p)))))
            x = product(transport, early)
            # The physical bit has been inverted in step 64. In logical
            # coordinates event 1 copies to r1=0 and must remain there.
            reverse = bit_action(64, 0, np.eye(2)[::-1])
            logical = product(reverse, x)
            u, v = np.split(logical, 2)
            s = p*KMAX*(1-p**6)*alt+p*p*KMAX*(p**6 if not alt else 1.)
            delta = s*(1-s/KMAX)
            close(product(v.T, v), s*eye, "record on every Spin")
            close(product(u.T, v)*2, a*p*s*eye, "mixer sign for this work")
            theta = math.atan2(p, a)
            close(product(reverse, arm_frame(logical, theta)), lin, "propagated arms")
            lout = product(reverse, arm_frame(logical, 0.))
            suffix = word_product(word[68:])
            records = product(suffix, x).reshape(32, 16, 4)
            close(records[:, [i for i in range(16) if (i >> 3) == ((i >> 2) & 1)]],
                  0., "first two readings agree after undoing the inversion")
            close(np.einsum("kti,ktj->ij", records[:, :8], records[:, :8]), s*eye,
                  "first record survives the whole suffix")
            for i in range(69, 100):
                cell = word[i]
                row, col = np.nonzero(cell)
                need(np.all((row//(cell.shape[0]//64)) % 2 ==
                            (col//(cell.shape[1]//64)) % 2), "r1 preserved on all work")
            r = sum((1 << max(i-1, 0))*(8 if i == 68 else U.shape[1]//(1+(i > 68)))
                    for i, U in enumerate(word))
            ell, m = 56*(1 << 66), 4*(1 << 67)
            prices = []
            for L, area in ((lin, delta), (lout, 0.)):
                close(product(L.T, L), np.eye(8), "same rank and width")
                B = product(L, L.T)
                close(product(B, x), x, "no change to actual input")
                close(product(suffix, B, x), records.reshape(512, 4), "all real records")
                Fprev = np.eye(64)-p*product(word[67].T, B, word[67])
                close(np.linalg.eigvalsh(Fprev), [p*p]*8+[1.]*56, "all prior losses")
                sent = product(word[68], L)[::2]
                Y = product(sent.T, sent)
                close(np.trace(Y), 4., "same first trace")
                root = math.sqrt(1-4*area)
                close(np.linalg.eigvalsh(Y), [(1-root)/2]*4+[(1+root)/2]*4,
                      "full event spectrum on a real wire")
                active = product(L.T, x)
                close(product(active.T, Y, active), s*eye, "same loss on the marked input")
                first_pair = Y[::4, ::4]
                close(Y, kron(first_pair, eye), "all four equal Spin copies")
                actual = np.linalg.det(first_pair)
                close(actual, area, "second coefficient survives in the input split")
                prices.append(-m*math.log1p(b*b*actual/(1-b)))
            # Optimal rank d and the alternative with both answers kept
            # active. Compute on the actual copy, not on the abstract plane.
            sent = product(word[68], x)
            yes, no = sent.copy(), sent.copy()
            yes[1::2] = 0.
            no[::2] = 0.
            yes /= math.sqrt(s)
            no /= math.sqrt(1-s)
            close(product(yes.T, no), np.zeros((4, 4)), "two actual record subspaces")
            opt = yes if s > .5 else no
            split = np.hstack((no, yes))
            arm_pairs(word, sent, no, yes, s, not negative)
            # Only the actual Q excursion. Both answers are readable on
            # that path and come back to P through the next real operation.
            archived = GOLD[1, 0]*sent
            record0 = product(archived[1::2].T, archived[1::2])
            record1 = product(archived[::2].T, archived[::2])
            close(record0, p*p*(1-s)*eye, "the trace carries outcome 0")
            close(record1, p*p*s*eye, "the trace carries outcome 1")
            close(record0+record1, p*p*eye, "sum in the feedback determinant")
            need(np.linalg.matrix_rank(np.hstack((no, yes))) == 8,
                 "the sharp trace must distinguish both sets of old names")
            returned = GOLD[0, 1]*product(word[69], archived)
            both = product(word[69], split)
            close(product(both, both.T, returned), returned, "actual return through Q")
            close(product(returned[::2].T, returned[::2]), p**4*s*eye, "returned 1")
            close(product(returned[1::2].T, returned[1::2]), p**4*(1-s)*eye, "returned 0")
            later = product(word_product(word[70:]), returned).reshape(32, 16, 4)
            close(later, -p*p*records, "all later readings on the returned answer")
            close(np.einsum("kti,ktj->ij", later[:, :8], later[:, :8]), p**4*s*eye,
                  "both copies reachable entirely through the first return")
            if not negative:
                print("Q-only first two weights and their actual returns", alt,
                      record0[0, 0], record1[0, 0], p**4*(1-s), p**4*s)
            for L, loss in ((opt, min(s, 1-s)), (split, 0.)):
                cross = product(no.T, L, L.T, yes)
                close(cross, np.zeros((4, 4)), "record remains distinguishable")
                Y = eye-product(sent.T, L, L.T, sent)
                close(Y, loss*eye, "physical event coefficient on each old column")
                close(product(L.T, L), np.eye(L.shape[1]), "no unused columns at the decision")
                for step in word[69:]:
                    L = product(step, L)
                close(product(L.T, L), np.eye(L.shape[1]), "all further steps preserve the live span")
            alpha, c = -math.log1p(-z*p*p), -math.log1p(-b)
            base = (32+4*(2**99-1))*alpha+28*c
            shift = -m*math.log1p(-b*min(s, 1-s))
            need(0 < shift < base, "positive sharp charge relative to coherent transport")
            if not negative:
                print("actual 100 steps, sharp optimum: fixed determinant, event, both extra",
                      base, shift, 4*(2**99-2**68)*alpha)
            gap = -m*math.log1p(b*b*delta/(1-b))
            need(gap < 0., "same first moment is insufficient")
            close((prices[0]-prices[1])/gap, 1., "difference without huge cancellations")
            if not negative:
                print("100 steps, orientation, active ranks, previous drops, copies, s, price gap",
                      alt, r, ell, m, s, gap)
    for q in (anchor, anchor-.01, anchor+.01):
        x, s, off = arm_model(q)
        A, ell, delta = 4*s*(1-s), 1-2*s, s*(1-s/KMAX)
        opt = .5*math.atan2(A, off*ell)
        def area(angle):
            L = arm_frame(x, angle)
            Y = product(L[2:].T, L[2:])
            return Y[0, 0]*Y[1, 1]-Y[0, 1]**2
        for angle in (0., opt, -math.atan2(p, a), .13, -.7):
            X, Z = math.sin(2*angle), math.cos(2*angle)
            D = 1-(off*X+ell*Z)**2
            close(area(angle), delta*X*X/D, "arbitrary sharp real arm")
            close(4*D*(s*(1-s)-area(angle)), (A*Z-off*ell*X)**2, "exact range")
            derivative = area(angle+1j*1.e-18).imag/1.e-18
            close(derivative, 4*delta*X*(A*Z-off*ell*X)/D**2, "hidden angle equation")
            if angle == -math.atan2(p, a):
                need(abs(derivative) > 1.e-4, "prescribed early arm has its own equation")
        close(area(0.), 0., "silent stationary point")
        close(area(opt), s*(1-s), "stable stationary point")
        need(area(.001) > 0 and area(opt+.001) < area(opt), "different second variations")
        # A hidden rotation fixing x but dropping the fixed-trace restriction.
        L = arm_frame(x, opt)
        y = product(L, np.array([[0., -1.], [1., 0.]]), L.T, x)
        T = np.diag([0., 0., 1., 1.])
        w = product(np.eye(4)-product(L, L.T), T, y)
        norm = np.linalg.norm(w)
        close(norm, math.sqrt(s*(1-s)), "independent hidden direction")
        moved = np.hstack((x, y+1j*1.e-18*w/norm))
        Y = product(moved.T, T, moved)
        J = -np.log1p(-b*np.trace(Y)+b*b*(Y[0, 0]*Y[1, 1]-Y[0, 1]**2))
        close(J.imag/1.e-18/(2*b*norm/(1-b*(1-s))), 1., "extra variation survives")
    arm_global()
    arm_widths()
    arm_arithmetic()
    arm_fields(1.e-25, np.ones(74), 1., 1., .25*np.ones(74), True)


def transfer_word(alt):
    """One golden work birth. The two signs use different Q8 orders."""
    eye = np.eye(4)
    i, j = spin_axes()
    flip = np.eye(2)[::-1]
    def controlled(bit, q):
        proj = bit_action(4, bit, np.diag([0., 1.]))
        return np.eye(16)+kron(proj, q-eye)
    def comm(x, y):
        return [x, y, x, x, x, y, y, y]
    X, Y = controlled(1, i), kron(eye, j)
    sign = comm(X, Y) if alt else [X]*4+[Y]*4
    joint = comm(controlled(0, i), controlled(1, j))
    g = bit_action(16, 1, GOLD)
    f = bit_action(16, 1, flip)
    W = [g]*6+sign+[g]*7
    back = [f]+[g]*7+[f]+sign+[f]+[g]*6+[f]
    close(word_product(back), word_product(W).T, "paid inverse")
    Z = np.diag([1.]*4+[-1.]*4)
    close(word_product(joint), np.diag([1.]*8+list(np.diag(Z))), "central joint sign")
    w = word_product(W)[:8, :8]
    close(word_product(W), kron(np.eye(2), w), "the same old computation on both arms")
    R = np.eye(8)[:, 4:]
    q = np.sum(product(R.T, w, R)[:, 0]**2)
    close(product(R.T, w.T, R, R.T, w, R), q*eye, "old name and all Spin copies")
    c = product(w.T, Z, w)
    D = product(Z, c, Z, c)
    t = 2*(1-2*q)**2-1
    close(product(R.T, D, R), t*eye, "two orders on the older name")
    swap = bit_action(16, 0, flip)
    word = [kron(GOLD[:, :1], np.eye(8))]+(W+joint+back+joint)*2
    word += [swap, bit_action(16, 0, GOLD), swap]
    work = word_product(word)
    close(work, np.vstack((p*np.eye(8)+p*p*D, a*p*(D-np.eye(8)))),
          "all columns, no projection on the first name")
    # Every live work arrow has a golden squared weight. This test uses
    # the local two-port coordinate at x, not the inter-vertex changes of frame.
    colour = np.repeat(np.arange(2), 4)
    for U in word:
        row, col = np.nonzero(U)
        power = np.rint(2*np.log(abs(U[row, col]))/math.log(p)).astype(int)
        after = np.full(len(U), -1)
        after[row] = (colour[col]+power+1) % 2
        need(after.min() >= 0, "complete work frame")
        # One concurrent scene letter contributes exponent 1 or 2.
        for stored in (0, 1):
            fee = power+1+stored+4+colour[col]+(after[row] ^ stored)
            need(not np.any(fee % 2), "integer normalized local edge cost")
            close(U[row, col]**2*p**(1+stored), p**(power+1+stored),
                  "local work and scene column")
        colour = after
    return word, q


def transfer_regular():
    # Lift signed quaternion permutations to all eight regular columns.
    # Even channels are included, although their commutator is the identity.
    def lift(A):
        positive, negative = np.maximum(A, 0), np.maximum(-A, 0)
        return np.block([[positive, negative], [negative, positive]])
    i, j = map(lift, spin_axes())
    unit = np.eye(8)
    for U in (i, j):
        close(U.sum(axis=1), 1., "regular rows")
        close(U.sum(axis=0), 1., "regular columns")
        close(product(U, U), np.roll(unit, 4, axis=0), "central sign exchanges the two classes")
    pos = np.vstack([np.eye(4), np.eye(4)])/math.sqrt(2)
    neg = np.vstack([np.eye(4), -np.eye(4)])/math.sqrt(2)
    even, odd = kron(np.eye(2), pos), kron(np.eye(2), neg)
    def ctrl(bit, g):
        return np.eye(32)+kron(bit_action(4, bit, np.diag([0., 1.])), g-unit)
    for alt in (0, 1):
        X, Y = ctrl(1, i), kron(np.eye(4), j)
        S = word_product([X, Y, X, X, X, Y, Y, Y] if alt else [X]*4+[Y]*4)
        A, B = ctrl(0, i), ctrl(1, j)
        J = word_product([A, B, A, A, A, B, B, B])
        g = bit_action(32, 1, GOLD)
        W = word_product([g]*6+[S]+[g]*7)
        Z = product(kron(GOLD.T, np.eye(16)), J, W.T, J, W, J, W.T, J, W,
                    kron(GOLD[:, :1], np.eye(16)))
        word, q = transfer_word(alt)
        close(product(Z, even), np.vstack((even, np.zeros_like(even))),
              "all four characters receive the real clock")
        close(product(Z, odd), product(kron(np.eye(2), odd), word_product(word)),
              "full quaternion block in the regular representation")
        for c in (-1., 0., 1.):
            H = np.array([[p*p, c*a*p], [c*a*p, p]])
            Y = product(Z.T, kron(H, np.eye(16)), Z)
            close(Y, p*p*product(even, even.T)+transfer_mass(q, c)*product(odd, odd.T),
                  "regular carrier, no missing central sector")
    print("transfer: all eight regular columns included, constant sector retained")


def transfer_scene():
    sizes = np.array([9, 11, 13])
    c = 1./(35-sizes)
    u = np.zeros((33, 3))
    t = np.zeros((33, 30))
    j = 0
    for k, size in enumerate(sizes):
        u[j:j+size, k] = 1/math.sqrt(size)
        # Helmert basis of the zero-sum subspace, in a common cell at every x.
        for l in range(1, size):
            col = j-k+l-1
            t[j:j+l, col] = 1.
            t[j+l, col] = -l
            t[:, col] *= math.sqrt(size/((size-1)*l*(l+1)))
        j += size
    return sizes, c, u, t


def transfer_book_record():
    # Book 03.26.1, including the 16th unused stage on the 512-dimensional
    # internal program space. The prepared input runs for 15 transitions.
    i, j = spin_axes()
    I = np.eye(4)
    X = kron(np.diag([1., 0.]), I)+kron(np.diag([0., 1.]), i)
    Y = kron(np.eye(2), j)
    g = kron(GOLD, I)
    write = np.eye(16)[[k ^ (k >> 3) for k in range(16)]]
    read = np.diag(np.arange(16) % 2)
    blank = np.eye(16)[:, :8:2]
    clock = np.zeros((512, 512))
    basis = []
    for program in (0, 1):
        seq = [X, Y, X, X, X, Y, Y, Y] if program else [X]*4+[Y]*4
        gates = [g]+seq+[X, X, g, X, X]
        actions = [kron(U, np.eye(2)) for U in gates]+[write, np.eye(16)]
        offset = 256*program
        for stage, U in enumerate(actions):
            nxt = offset+16*((stage+1) % 16)
            now = offset+16*stage
            clock[nxt:nxt+16, now:now+16] = U
        initial = np.zeros((512, 4))
        initial[offset:offset+16] = blank
        for _ in range(15):
            initial = product(clock, initial)
        block = initial[offset+240:offset+256]
        close(product(block.T, block), I, "no earlier or wrapped stage survives")
        close(block, product(word_product(actions[:-1]), blank), "15 forward gates")
        close(product(block.T, read, block), program*KMAX*I, "actual recorded port")
        close(product(read, block), product(np.diag(np.arange(16) >> 3), block),
              "readout, record and old arm agree on every spin")
        basis.append(block)
    close(product(clock.T, clock), np.eye(512), "all program states, not just the preparation")
    return basis


def transfer_escapes():
    """Use just the two middle environment cells to read the port after return.
    Every transfer uses the same X on the empty outcome and Y on the other.
    """
    inputs = transfer_book_record()
    i, j = spin_axes()
    # The recorded bit, not the old arm or program, now controls X.
    I = np.eye(4)
    X = kron(np.eye(2), I, np.diag([1., 0.]))+kron(np.eye(2), i, np.diag([0., 1.]))
    Y = kron(np.eye(2), j, np.eye(2))
    sign = np.diag(1.-2.*(np.arange(16) % 2))
    U = word_product([Y, X, Y, Y])
    V = word_product([Y, Y, X, Y])
    close(V, product(U, sign), "interchanged histories differ by the recorded sign")
    close(product(X.T, X), np.eye(16), "all blank directions")
    close(product(Y.T, Y), np.eye(16), "all nonempty directions")
    pick = [(np.eye(16)+(-1)**b*sign)/2 for b in (0, 1)]
    for b in (0, 1):
        close(product(pick[b], X), product(X, pick[b]), "preserved bit on X")
        close(product(pick[b], Y), product(Y, pick[b]), "preserved bit on Y")
    # Evaluate both 5-step readers on the one-mark subspace, once on the
    # full two-cell space as signed permutations. No Hadamard is a primitive.
    swap = np.eye(2)[::-1]
    pair = np.vstack((U, V))/math.sqrt(2)
    bits = np.arange(31**2)
    one = ((bits//31 == 0) != (bits % 31 == 0))
    exch = np.where(one, (bits % 31)*31+bits//31, bits)
    need(one.sum() == 60 and np.array_equal(exch[exch], bits), "whole 31 squared decoder")
    flip = np.eye(2)[::-1]
    def tag(s):
        phases = np.where(one, s, 1)
        need(np.all(phases*phases[exch] == 1), "signed involution, identity on rejects")
        act = np.zeros((4, 4))
        act[:2, :2] = np.eye(2)
        act[2:, 2:] = s*swap
        gates = [kron(t, np.eye(2)) for t in (GOLD[:, :1], flip, GOLD, flip)]
        gates.insert(1, act)
        T = word_product(gates)
        close(product(T.T, T), np.eye(2), "polarized tag is isometric")
        bypass = word_product([GOLD[:, :1], flip, GOLD, flip])
        close(bypass, [[1.], [0.]], "two blanks or two filled cells never click")
        return T[:2], T[2:]
    no1, yes1 = tag(1.)
    no0, yes0 = tag(-1.)
    # Decode both pulses on the same pair. Off the one-mark space both are off.
    def effect(A, B, columns=pair):
        out = product(kron(product(B, A), np.eye(16)), columns)
        return product(out.T, out)
    E0, E1 = effect(no1, yes0), effect(yes1, no0)
    close(effect(yes1, yes0), 0., "no double confirmation")
    close(effect(no1, no0), p**6*np.eye(16), "every failed trial retained")
    for b, E in enumerate((E0, E1)):
        close(E, KMAX*pick[b], "two-cell reader only, arbitrary input and unused states")
    for alt, T in enumerate(inputs):
        close(product(T.T, E1, T), KMAX**2*alt*I, "order signal in an independent reader")
        close(product(T.T, E0, T), KMAX*(1-alt*KMAX)*I, "other verdict on the same reader")
    for k in (0, 1):
        arm = pair.copy()
        arm[16*k:16*k+16] = 0.
        for A, B in ((yes1, no0), (no1, yes0)):
            close(effect(A, B, arm), KMAX/4*np.eye(16), "which-cell measurement loses contrast")
    # If X is common to both record values, the middle pair cannot read the bit.
    fake = np.vstack((U, U))/math.sqrt(2)
    close(effect(yes1, no0, fake), 0., "unchanged pair without the sign has no answer 1")
    close(effect(no1, yes0, fake), KMAX*np.eye(16), "negative control biases every verdict")

    sizes, _, u, t = transfer_scene()
    weights = []
    for k, size in enumerate(sizes):
        d = size-1
        ini = u[u[:, k] != 0, k]
        T = t[u[:, k] != 0]
        T = T[:, np.any(T != 0, axis=0)]
        A = np.outer(ini, ini)
        Q = np.eye(size)-A
        # Keep all t labels. Insert each actual P or Q between steps.
        def route(pattern, projections):
            state = ini[:, None]
            for filled, proj in zip(pattern, projections):
                if filled:
                    state = np.einsum("ib,iz->ibz", state, T).reshape(size, -1)
                state = product(proj, state)
            return state
        truth = np.einsum("ia,ib,ic->abc", T, T, T).reshape(-1)/size
        close(truth.dot(truth), (d-1)/d**2, "third moment on every zone")
        for pattern in ((1, 0, 1, 1), (1, 1, 0, 1)):
            wanted = np.outer(ini, truth)
            close(route(pattern, [Q, Q, Q, A]), wanted, "actual first return on step four")
            close(route(pattern, [np.eye(size)]*3+[A]), wanted, "no coherent shortcut via P")
            for mid, end in ((A, A), (A, Q), (Q, A)):
                close(route(pattern, [Q, mid, end, A]), 0., "no parallel early return")
        prob = 2*a*a*p**6*truth.dot(truth)
        close(prob, 2*p**7*(d-1)/d**2, "full receipt probability per start in P")
        close(prob, p*p*2*p**3*(1-1/d)*p*p/d, "P Q Q Q P")
        need(0 < prob*KMAX < 1, "finite nonzero throughput, no demand of certainty")
        weights.append(prob*KMAX)
    print("transfer: Book 15, returned Q Q Q between P, all zones, two clicks exclusive",
          np.asarray(weights), "both verdicts", KMAX)
    # The column count includes clock, programme, spin, port, record and both
    # tags from their own births. The final stage on the clock is not executed.
    widths = [512*2**(int(j >= 20)+int(j >= 25)) for j in range(30)]
    for N in (15, 19, 29):
        fee = transfer_schur(2, N, 0., same=True, widths=widths[:N+1])
        mult = sum(widths[j]*31**j for j in range(N))
        need(fee["dimension"] == mult+widths[N]*31**N, "complete paid tower")
        need(359*fee["dimension"] < fee["Z"] < 425*fee["dimension"], "both Hodge degrees")
        heat = math.log(fee["Z"])/BETA
        J = -3*mult*math.log1p(-z*p**2)
        close(J/transfer_feedback(1, fee, 0., same=True), 1., "count F even on hidden columns")
        print("transfer: Book full heat, feedback, constant for either eight", N, heat, J)


def transfer_return_only():
    # A reader with no input from the scene status or old work. Its confirmed
    # outcomes select a P -> Q -> Q -> Q -> P history using stored cells only.
    from itertools import combinations
    from collections import defaultdict
    masks = list(combinations(range(12), 5))
    # Compute the actual common amplitudes of the mask preparations and
    # their inverse. The inverse is three elementary actions on each bit.
    col = np.array([1.])
    row = np.array([1.])
    flip = np.eye(2)[::-1]
    for _ in range(12):
        col = np.kron(col, GOLD[:, 0])
        row = np.kron(row, word_product([flip, GOLD, flip])[0])
    close(col, row, "equal prep and read mask weights")
    mid = np.array([sum(1 << b for b in bits) for bits in masks])
    close(col[mid]*row[mid], p**17, "twelve golden bits, five marks, no division by two")
    close(word_product([GOLD[:, :1], flip, GOLD, flip]), np.eye(2)[:, :1],
          "zero flag after a real birth")
    # The global permutation exchanges a flag-zero input and an unused
    # flag-one label, with the same sign on both directions. No two
    # transpositions can touch. Outside them it is the identity.
    old, new = set(), set()
    for size in (9, 11, 13):
        d = size-1
        ang = 2*math.pi*np.outer(np.arange(size), np.arange(1, d//2+1))/size
        T = np.stack([np.cos(ang), np.sin(ang)], axis=2).reshape(size, d)*math.sqrt(2./d)
        close(product(T, T.T), (size*np.eye(size)-1)/d, "same simplex, Fourier coordinates")
        third = np.einsum("ia,ib,ic->abc", T, T, T)/size
        # Integral Fourier rule, using no floating-point classification.
        marks = defaultdict(int)
        for u in range(d):
            for v in range(d):
                for w in range(d):
                    if (u+v+w) % 2:
                        continue
                    for e in (1, -1):
                        for f in (1, -1):
                            if ((1+u//2)+e*(1+v//2)+f*(1+w//2)) % size:
                                continue
                            s = (-1)**(((u % 2)+(v % 2)+(w % 2))//2)
                            marks[u, v, w] += s*e**(v % 2)*f**(w % 2)
        nonzero = len(marks)
        need(nonzero == 2*d*(d-1) and set(marks.values()) <= {1, -1},
             "integer signed support of the cubic scene invariant")
        need(2*nonzero <= len(mid), "both positions fit in the same mask alphabet")
        tau = np.zeros_like(third)
        contractions = np.zeros((2, 2, d, d, d))
        for n, (xyz, m) in enumerate(sorted(marks.items())):
            tau[xyz] = m
            for h in (0, 1):
                source = (size, h, xyz)
                for verdict in (0, 1):
                    tag = mid[(h*nonzero+n+verdict) % len(mid)]
                    dest = (size, verdict)
                    need((source, tag) not in old and (dest, tag) not in new,
                         "disjoint source and target addresses")
                    old.add((source, tag))
                    new.add((dest, tag))
                    contractions[(verdict, h)+xyz] = col[tag]*row[tag]*m*(-1)**(h*verdict)
        close(tau, math.sqrt(2*d**3)*third, "complete invariant at every entry")
        close(np.einsum("aab->b", tau), 0., "trace-free, no path by an earlier return")
        close(np.einsum("abc,xa,xb,xc->x", tau, T, T, T),
              math.sqrt(2*d**3)*(d-1)/d**2, "constant returned vertex")
        # The same recorded bit is present on both alternatives. Sum
        # before squaring, and test both the right and wrong verdicts.
        expected = 8*p**56*(d-1)**2/d
        for b in (0, 1):
            selected = contractions[:, 0]+(-1)**b*contractions[:, 1]
            value = np.einsum("kabc,xa,xb,xc->kx", selected, T, T, T)*a**16*p**3
            close(value/math.sqrt(expected), np.eye(2)[:, b:b+1],
                  "same amplitude at all x, no old or spatial input, both bits")
            close(expected, p**15*(2*p**7*(d-1)/d**2)*(4*d*(d-1)*p**34),
                  "return probability including the entire golden reader")
            # Confirm that the first alternative alone would be insufficient.
            separate = np.einsum("kabc,xa,xb,xc->kx", contractions[:, b], T, T, T)
            close(abs(separate[0]/separate[1]), 1., "classical which-cell control erases the sign")
        print("transfer: only returned histories, no vertex or old bit, size, mass", size, expected)
    need(len(old) == len(new) == 2224, "all signed exchanges, no effect on other addresses")
    # Full tower, including both unused stages/inputs and the fresh reader.
    # 15+4+4+12+1+36. In the displayed test a signed permutation is one step.
    widths = [512*2**(int(j >= 20)+max(0, min(12, j-23))) for j in range(73)]
    fee = transfer_schur(2, 72, 0., same=True, widths=widths)
    active = sum(widths[j]*31**j for j in range(72))
    need(fee["dimension"] == active+widths[-1]*31**72, "complete 72 steps")
    J = -3*active*math.log1p(-z*p*p)
    close(J/transfer_feedback(1, fee, 0., same=True), 1., "determinant on every emitted level")
    print("transfer: return-only reader N=72, last width, heat, feedback",
          widths[-1], math.log(fee["Z"])/BETA, J)


def transfer_confirmed_gate():
    """Exact calculation on all eight inputs of a confirmed controlled-CX.
    A unitary word cannot deterministically give this nonlinear permutation.
    A discarded flag never acts again. The entire flag space stays in the fee.
    """
    gates = []
    end = {}
    def birth(confirm):
        k = 3+len(end)
        end[k] = confirm
        gates.append(("G", k))
        return k
    def flip(u):
        gates.append(("X", u))
    def cx(u, v):
        gates.append(("C", u, v))
    def plus():
        t = birth(0)
        cx(t, birth(1))
        return t
    def close_bit(t, minus):
        cx(t, birth(1))
        if not minus:
            flip(t)
        gates.append(("G", t))
        if not minus:
            flip(t)
    def plane(first, second, zbit):
        # Translate x,y while preserving the graph z = x*y.
        if first:
            cx(1, zbit)
        if second:
            cx(0, zbit)
        if first and second:
            flip(zbit)
        if first:
            flip(0)
        if second:
            flip(1)
    def filter_clause(zbit):
        flip(zbit)
        t = plus()
        for j in (0, 1, zbit):
            cx(t, birth(0))
            cx(j, birth(0))
            both = birth(0)
            flip(both)
            cx(t, both)
            cx(j, both)
        close_bit(t, True)
        flip(zbit)
    zbit = plus()
    for r in (0, 1):
        for s in (0, 1):
            plane(r, s, zbit)
            filter_clause(zbit)
            plane(r, s, zbit)
    cx(zbit, 2)
    close_bit(zbit, False)
    need(len(gates) == 155 and len(end) == 51, "paid confirmed controlled-CX schedule")
    # Track the affine parity of each whole column (including all unused
    # configurations). X and the orientation of a G change its constant part.
    widths = [8]
    last, colour = {}, 0
    for k, gate in enumerate(gates):
        for wire in gate[1:]:
            last[wire] = k
    born = set()
    for gate in gates:
        op, i = gate[:2]
        if op == "G":
            if i not in born:
                born.add(i)
                colour |= 1 << i
            else:
                need((colour >> i) % 2 == 1, "integer edge cost on reused golden bit")
        if op == "C" and (colour >> gate[2]) % 2:
            colour ^= 1 << i
        widths.append(8 << len(born))
    need(colour % 8 == 0, "same colour on the three unencoded work bits")
    # Ring Z[a], a^4=1-a^2. No small residual is called zero.
    one = (1, 0, 0, 0)
    zero = (0, 0, 0, 0)
    def times_a(v):
        x, y, z0, w = v
        return w, x, y-w, z0
    def add(A, idx, v):
        val = tuple(x+y for x, y in zip(A.get(idx, zero), v))
        if val == zero:
            A.pop(idx, None)
        else:
            A[idx] = val
    wanted = one
    for _ in range(88):
        wanted = times_a(wanted)
    for col in range(8):
        state = {col: one}
        for k, gate in enumerate(gates):
            new = {}
            op, i = gate[:2]
            for idx, v in state.items():
                if op == "G":
                    add(new, idx, times_a(v))
                    other = times_a(times_a(v))
                    if (idx >> i) % 2:
                        other = tuple(-x for x in other)
                    add(new, idx ^ (1 << i), other)
                elif op == "X":
                    add(new, idx ^ (1 << i), v)
                else:
                    add(new, idx ^ (((idx >> i) % 2) << gate[2]), v)
            state = new
            for bit in gate[1:]:
                if bit in end and last[bit] == k:
                    state = {i0 ^ (end[bit] << bit): value for i0, value in state.items()
                             if (i0 >> bit) % 2 == end[bit]}
        target = col ^ (4 if col % 4 == 3 else 0)
        need(state == {target: wanted}, "exact columns with the SAME phase, not just weights")
    fee = transfer_schur(2, len(gates), 0., same=True, widths=widths)
    total = sum(width*31**k for k, width in enumerate(widths))
    need(fee["dimension"] == total, "all rejected branches paid to the last gate")
    print("transfer: confirmed controlled-CX, length, fresh flags, success, heat, feedback",
          len(gates), len(end), p**88, math.log(fee["Z"])/BETA,
          transfer_feedback(1, fee, 0., same=True))


def transfer_finite_test():
    # Clear denominators in the cross product at two different vertices,
    # then reduce in F2[a]/(a^2+a+1). The unique full word survives.
    # At fixed x the two legitimate transfer columns can be orthogonal.
    # Across two x their reduced supports on the new cells cannot be.
    for d in (8, 10, 12):
        one = np.array([a, p])
        for alt in (False, True):
            other = np.array([-p, a]) if alt else one
            across = one[0]*other[0]-one[1]*other[1]/d
            for n in (1, 2, 4, 6):
                left = right = np.ones(1)
                g = np.ones(1)
                for _ in range(n):
                    left, right = np.kron(left, one), np.kron(right, other)
                    g = np.kron(g, [1., -1./d])
                close((left*g).dot(right), across**n, "cross-cell Gram over all emitted histories")
                need(abs(across**n) > 0, "no perfect finite discrimination on cells alone")
                if alt:
                    close(left.dot(right), 0., "killing control with the vertex made available")
                # Each non-full word contributes a multiple of d. The powers
                # of the unit a are recorded by their exponent mod 3.
                residue = [0, 0, 0]
                for label in range(1 << n):
                    t = bin(label).count("1")
                    exponent = n+t+(2*n-t if alt else n+t)
                    residue[exponent % 3] ^= (d**(n-t)) % 2
                need(sum(residue) == 1, "nonzero residue even when powers cancel in the same frame")
    print("transfer: exact finite obstruction, both golden laws, all three even d")


def transfer_forced():
    """Full unaided two-cell record and earliest first-return readout.
    At the two shorter returns the old spin removes every distinguishing
    term. At two unmonitored steps off-diagonal terms are the entire signal.
    """
    i, j = spin_axes()
    I = np.eye(4)
    for X in (I, i):
        u = word_product([j, X, j])
        v = word_product([j, j, j])
        close(product(u.T, v)+product(v.T, u), 0.,
              "zero real cross term for the only two three-step histories")
        close(product(u.T, u), I, "first 3-step diagonal")
        close(product(v.T, v), I, "second 3-step diagonal")
    sizes, _, u, t = transfer_scene()
    for k, size in enumerate(sizes):
        d = size-1
        T = t[u[:, k] != 0]
        T = T[:, np.any(T != 0, axis=0)]
        cell = np.eye(size)[0]
        ground = np.outer(cell, cell)
        occupied = np.eye(size)-ground
        spin = np.array([1., -2., 4., 3.])/math.sqrt(30.)
        densities = []
        for X in (I, i):
            one = np.zeros((size, size))
            two = np.zeros((size**2, size**2))
            for zrow in T:
                h = np.r_[0., zrow]
                pair = [(a*cell, X), (p*h, j)]
                # Trace out the entire old work, the spin and the vertex.
                panel = sum(np.outer(b, A.dot(spin)) for b, A in pair)
                block = sum(np.outer(np.kron(b, c), B.dot(A.dot(spin)))
                            for b, A in pair for c, B in pair)
                one += product(panel, panel.T)/size
                two += product(block, block.T)/size
            close(one, p*ground+p*p/d*occupied, "every single cell has the same state")
            close(np.trace(two), 1., "full unconditional receiver state")
            densities.append(two)
        diff = densities[0]-densities[1]
        close(np.diag(diff), 0., "every classical record probability unchanged")
        distance = np.sum(abs(np.linalg.eigvalsh(diff)))/2
        close(distance, 2*p**3*(1+1/math.sqrt(d)), "exact asymmetry at constant total transfer")
        need(8*p**6 <= distance < 1, "joint confirmation lower bound, no deterministic answer")
        print("transfer: first return cannot read before 4, full 2-cell trace distance", size, distance)


def transfer_matrix():
    sizes, c, u, t = transfer_scene()
    P = product(u, u.T)
    Q = np.eye(33)-P
    tau = product(t, t.T)
    cell = np.eye(31)[0]
    h0 = a*cell+p*np.column_stack((np.zeros(33), t))
    h1 = -p*cell+a*np.column_stack((np.zeros(33), t))
    close(np.sum(h0*h1, axis=1), 0., "read b at the same vertex without the old bit")
    need(np.linalg.matrix_rank(h0) == np.linalg.matrix_rank(h1) == 31, "no cell-only decoder")
    # The active and archive outputs are the *same scene* as at input.
    endpoint = []
    for h, leak in ((h0, p*p), (h1, p)):
        V = np.einsum("ij,jb->ibj", np.eye(33), h).reshape(33*31, 33)
        close(product(V.T, V), np.eye(33), "all vertex columns")
        endpoint.append(V)
        F = product(V.T, kron(Q, np.eye(31)), V)
        close(product(P, F, P), leak*P, "asymmetric transfer out of every active zone")
        for k, size in enumerate(sizes):
            A = np.outer(u[:, k], u[:, k])
            B = np.diag((u[:, k] != 0).astype(float))-A
            close(product(V.T, kron(A, np.eye(31)), V),
                  (1-leak)*A+leak/(size-1)*B, "actual return from every archive direction")
            close(product(V.T, kron(B, np.eye(31)), V),
                  leak*A+(1-leak/(size-1))*B, "complement retained")
            close(product(Q, A), 0., "zone projectors")
        close(product(h, h.T), 1-leak+leak*tau, "inter-vertex identification")
    M = product(endpoint[0].T, kron(P, np.eye(31)), endpoint[1])
    close(product(P, M, P), -a*p*P, "decoder obstruction after the active/archive split")
    for overlap in (-1., -.4, 0., .65, 1.):
        H = np.array([[p*p, overlap*a*p], [overlap*a*p, p]])
        X = np.hstack((kron(np.array([[1.], [0.]]), endpoint[0]),
                       kron(np.array([[overlap], [np.sqrt(1-overlap**2)]]), endpoint[1])))
        basis = kron(np.eye(2), u)
        V = product(X, basis).reshape(2, 33, 31, 6)
        Vp = np.einsum("ij,ajbk->aibk", P, V).reshape(-1, 6)
        close(np.eye(6)-product(Vp.T, Vp), kron(H, np.eye(3)),
              "complete medium feedback, including the off-diagonal")
        T = np.linalg.eigvalsh(H)
        for x in np.unique(np.round(tau, 12)):
            k = 1-(1-x)*T
            need(k[0]+1.e-14 >= abs(k[1]), "signed propagation bound")
    print("transfer: scene 3+30, cell rank 31, absolute leak/return", p*p, p, p*p/(sizes-1))


def transfer_letter(hand, overlap):
    # Temporal arrow on the old and new two-dimensional working coordinates
    # for one spatial vertex. hand is the real normalized t_x.
    h = np.column_stack((np.eye(len(hand)+1)[0], np.r_[0., hand]))
    h0, h1 = product(h, GOLD).T
    if abs(overlap) == 1:
        return np.column_stack((h0, overlap*h1))
    return np.column_stack((np.kron([1., 0.], h0),
                            np.kron([overlap, np.sqrt(1-overlap**2)], h1)))


def transfer_mass(q, overlap):
    return p*p+(1-overlap)*p**3*4*KMAX*q*(1-q)


def transfer_head(q, overlap):
    # Do not discard the unprepared direction of the old plane.
    co, si = np.sqrt(q), np.sqrt(1-q)
    W = np.array([[co, -si], [si, co]])
    R = np.diag([-1., 1.])
    C = product(W.T, R, W)
    D = product(R, C, R, C)
    Z = product(kron(GOLD.T, np.eye(2)), np.vstack((a*np.eye(2), p*D)))
    low, high = np.split(Z, 2)
    # For an analytic continuation use transpose, not Hermitian conjugation.
    Y = p*p*product(low.T, low)+p*product(high.T, high)
    Y += overlap*a*p*(product(low.T, high)+product(high.T, low))
    return Y


def transfer_old_word():
    sizes, _, _, t = transfer_scene()
    nt = 0
    for alt in (0, 1):
        word, q = transfer_word(alt)
        nt = len(word)
        Z = word_product(word)
        for overlap in (1., 0., -1., .63):
            H = np.array([[p*p, overlap*a*p], [overlap*a*p, p]])
            Y = product(Z.T, kron(H, np.eye(8)), Z)
            close(Y, transfer_mass(q, overlap)*np.eye(8), "all old names and all spins")
            # Verify the compression before taking traces for several returns.
            for pairs in (((0, 10),), ((1, 2), (12, 15)), ((32, 32), (17, 19), (8, 24))):
                W = np.eye(2)
                v = 1.
                for x, y in pairs:
                    V = transfer_letter(t[x], overlap)
                    U = transfer_letter(t[y], overlap)
                    W = product(W, V.T, U)
                    v *= np.dot(t[x], t[y])
                result = product(Z.T, kron(W, np.eye(8)), Z)
                if abs(overlap) == 1:
                    close(result, np.eye(8)-(1-v)*Y, "all marked crossings of one excursion")
                if overlap == 1:
                    close(result, (p+p*p*v)*np.eye(8), "cancellation despite a readable label")
                if overlap == 0:
                    close(result, (W[0, 0]+(W[1, 1]-W[0, 0])*4*KMAX*q*(1-q))*np.eye(8),
                          "both old and new labels")
            print("transfer: eight order, old overlap, q, y", alt, overlap, q, Y[0, 0])
    need(nt == 128 and sum(sizes) == 33, "paid prefix and original scene")


def transfer_schur(L, N, overlap, terms=24, root_y=None, copy_at=None, same=False, widths=None):
    """Full log heat and its response. Strip 2L+1 leading zeros exactly.
    Formal series on the permutation commutant of K(9,11,13). Each term
    stores the 3x3 constant-zone matrix and three scalar archive entries.
    """
    sizes = np.array([9, 11, 13])
    c = 1./(35-sizes)
    w = np.sqrt(c*sizes)
    B = np.outer(w, w)
    np.fill_diagonal(B, 0.)
    C = np.vstack((np.outer(c, c), c*c))
    H = np.array([[p*p, overlap*a*p], [overlap*a*p, p]])
    low, high = np.linalg.eigvalsh(H)
    if same:
        need(overlap == 0., "same medium letter, retained work bit")
        low = high = p*p
    I = np.vstack((np.eye(3), np.ones(3)))
    base = np.zeros((terms+1, 4, 3))
    base[0] = I
    base[1, :3] = -B
    ix = np.arange(3)
    def pull(X, leak):
        Y = (1-leak)*X
        Y[:, ix, ix] += leak*X[:, 3, :]
        Y[:, 3, :] = X[:, 3, :]+leak/(sizes-1)*(X[:, ix, ix]-X[:, 3, :])
        return Y
    def trace(X):
        return X[:, ix, ix].sum(axis=1)+np.sum(X[:, 3, :]*(sizes-1), axis=1)
    def dot(X, Y):
        # Coefficient of a product, arrays already aligned.
        return np.vstack((np.einsum("tij,tjk->ik", X[:, :3], Y[:, :3]),
                          np.sum(X[:, 3]*Y[:, 3], axis=0)))
    def times(X, Y):
        return np.array([dot(X[:k+1], Y[k::-1]) for k in range(terms+1)])
    def inv(X):
        R = np.zeros_like(X)
        R[0] = I
        for k in range(1, terms+1):
            R[k] = -dot(X[1:k+1], R[k-1::-1])
        return R
    def before(X, leak):
        b = base.copy()
        b[2:] -= C*pull(X[:-2], leak)
        return b
    # For each determinant H_j, -tr(X_j H'_j) gives the moments of the
    # full temporal operator after summing with the actual multiplicities.
    def moments(H, X):
        tmp = H*np.arange(terms+1)[:, None, None]
        return -trace(times(X, tmp))
    def tally(total, H, X, factor):
        total += float(factor)*moments(H, X)
    need(0 < L <= N and terms > 3 and abs(overlap) <= 1, "scene clock")
    ell = 1 if abs(overlap) == 1 else 2
    need(L >= 2, "a work birth before the marked arrival")
    if copy_at is not None:
        need(overlap == 0. and 1 < copy_at < L, "record before the marked receipt")
    # Equal transfer to every paid state. The two spectral branches then
    # coincide, so split the actual multiplicities evenly after the root.
    if widths is not None:
        need(same and copy_at is None and len(widths) == N+1
             and all(d > 0 and d % 2 == 0 for d in widths), "fixed golden scene widths")
    root_width = 1 if widths is None else widths[0]
    def multiplicity(j):
        if widths is not None:
            return (widths[j]//2)*31**j
        return (2 if copy_at is not None and j >= copy_at else 1)*31**j
    dim = root_width+2*sum(multiplicity(j) for j in range(1, L))
    dim += ell*sum(multiplicity(j) for j in range(L, N+1))
    active = dim-ell*multiplicity(N)-2*multiplicity(L-1)
    A = np.zeros(terms+1)
    end = base.copy()
    end[1] -= I*c
    T = inv(end)
    tally(A, end, T, ell*multiplicity(N))
    for j in range(N-1, L-1, -1):
        nxt = before(T, p*p)
        T = inv(nxt)
        tally(A, nxt, T, ell*multiplicity(j))
    # Difference of the two marks divided by the eigenvalue gap.
    # Neither subtraction of nearly equal determinants nor negative powers.
    W = np.zeros_like(T)
    W[:-1] = 22**2*C*(T[1:]-pull(T[1:], 1.))
    left, right = before(T, low), before(T, high)
    for j in range(L-1, 0, -1):
        X, Y = inv(left), inv(right)
        tally(A, left, X, multiplicity(j))
        tally(A, right, Y, multiplicity(j))
        W = 22**2*C*pull(times(times(Y, W), X), p*p)
        left, right = before(X, p*p), before(Y, p*p)
    y = p*p if root_y is None else root_y
    root = left if same else left+(y-low)/(high-low)*(right-left)
    invroot = inv(root)
    tally(A, root, invroot, root_width)
    need(A[0] == 0., "zero derivative at constant term")
    A[0] = 33*float(dim)
    weights = np.array([BETA**k/math.factorial(k) for k in range(terms+1)])
    zheat = 359*float(dim)+2*math.exp(-BETA)*np.dot(A, weights)
    J = trace(times(invroot, W)) if not same else np.zeros(terms+1)
    close(J[0], 0., "zero at the odd length")
    n = 2*L+2
    coeff = J[1:-1]  # last W coefficient may need one further input
    first = math.fsum(B[i, k]**2*(22*c[i])**(2*j)*
                      (22*c[i]*22*c[k])**(L-j)*p**(L-1-j)*(2 if j else 1)
                      for i in range(3) for k in range(3) if i != k for j in range(L))
    close(coeff[0]/first, float(not same), "all placements of the second spatial edge")
    need(min(coeff) >= -1.e-11, "positive path derivative at every retained degree")
    scaled = coeff.copy()
    for k in range(1, len(coeff)):
        scaled[k:] *= BETA/(n+k-1)
    tail = 132*L*math.exp(BETA)*BETA**len(coeff)/math.factorial(len(coeff)+1)
    logunit = (math.log(2*n)-BETA+n*math.log(BETA)-math.lgamma(n+1)-2*L*math.log(22))
    # Return the full reference per old column, including archive directions.
    return dict(Z=zheat, dimension=dim, active=active, mark=multiplicity(L-1),
                moments=A, first=first if not same else 0.,
                logunit=logunit, scaled=scaled.sum(), tail=tail, coeff=coeff)


def transfer_dense():
    """Independent inverse at 33 vertices with explicit cell contractions.
    No commutant reduction in the matrix elimination, no trace derivative at q
    assumed. Each determinant factor is raised to the full old memory count.
    """
    sizes, c, u, t = transfer_scene()
    w = np.sqrt(c*sizes)
    B = np.outer(w, w)
    np.fill_diagonal(B, 0.)
    Bs = product(u, B, u.T)
    cs = np.repeat(c, sizes)
    h0 = np.column_stack((np.full(33, a), p*t))
    L, N = 2, 3
    u0 = .29
    def solve(q, overlap):
        co, si = np.sqrt(q), np.sqrt(1-q)
        D = np.array([[2*(1-2*q)**2-1, -4*(1-2*q)*co*si],
                      [4*(1-2*q)*co*si, 2*(1-2*q)**2-1]])
        Z = product(kron(GOLD.T, np.eye(2)), np.vstack((a*np.eye(2), p*D)))
        ell = 1 if abs(overlap) == 1 else 2
        total = 0.
        def diag(width):
            return np.eye(width*33)-u0*kron(Bs, np.eye(width))
        block = diag(2*ell)-u0*kron(np.diag(cs), np.eye(2*ell))
        for j in range(N, -1, -1):
            total += 31**j*np.log(abs(det(block)))
            if not j:
                return total, np.log(det(block))
            if j == L:
                arrow = np.array([kron(transfer_letter(v, overlap).reshape(ell, 31, 2)
                                       .transpose(1, 0, 2).reshape(31*ell, 2), np.eye(2))
                                  for v in t]).reshape(33, 31, 2*ell, 4)
            else:
                V = Z if j == 1 else np.eye(2*ell)
                arrow = np.einsum("xa,ij->xaij", h0, V)
            _, _, fout, fin = arrow.shape
            inv = np.linalg.inv(block).reshape(33, fout, 33, fout)
            K = np.einsum("xabi,xbyc,yacj->xiyj", arrow, inv, arrow, optimize=True)
            K *= cs[:, None, None, None]*cs[None, None, :, None]
            block = diag(fin)-u0*u0*K.reshape(33*fin, 33*fin)
    for overlap in (-1., 0., .65, 1.):
        q = .59
        d = transfer_schur(L, N, overlap, terms=37, root_y=transfer_mass(q, overlap))
        full, _ = solve(q, overlap)
        direct = -2*sum(v*u0**k/k for k, v in enumerate(d["moments"]) if k)
        close(full, direct, "every unused cell in the full determinant", 2.e-8)
        step = 1.e-16
        _, root = solve(q+1j*step, overlap)
        n = 2*L+2
        dy = (1-overlap)*p**3*4*KMAX*(1-2*q)
        expected = 2*dy*u0**n/22**(2*L)*np.polynomial.polynomial.polyval(u0, d["coeff"])
        close(root.imag/step, expected, "direct derivative through the full vertex inverses", 4.e-17)
    print("transfer: independent dense matrix elimination on K(9,11,13) verified")


def transfer_feedback(d, data, overlap, same=False):
    trace = 2*p*p if same else 1.
    area = p**4 if same else p**3*(1-overlap**2)
    return -3*d*(data["active"]*math.log1p(-z*p*p)+
                 data["mark"]*math.log1p(-z*trace+z*z*area))


def transfer_prefix():
    # Stronger old-data test: erasing the new coordinate must literally
    # keep the old one. Distinguish joint access from a fresh-only test.
    _, _, _, t = transfer_scene()
    empty = np.eye(31)[0]
    fresh = np.eye(31)-np.outer(empty, empty)
    close(product(t.T, t), np.diag(np.repeat([9/8, 11/10, 13/12], [8, 10, 12])),
          "calibration covers every nonempty direction")
    I = np.eye(2)
    v = GOLD[:, :1]
    J = kron(I, v)
    old = np.diag([0., 1.])
    verdict = np.diag([0., 1., 1., 0.])
    rel = np.eye(4)[[0, 1, 3, 2]]
    same = kron(old, I)
    close(product(same, J), product(J, old), "old detector at the refined level")
    close(product(rel, same), product(same, rel), "both codes preserve the same old label")
    close(product(rel.T, kron(I, old), rel), verdict, "one fixed comparison through two codes")
    close(product(J.T, verdict, J), np.diag([p*p, p]), "mandatory contrast on verdict")
    for perm in (np.eye(4), rel):
        for b in (0, 1):
            for r in (0, 1):
                code = int(np.argmax(perm[:, 2*b+r]))
                need(code//2 == b, "literal old prefix")
                tell = code % 2
                if perm[2, 2] == 1:
                    need((b ^ tell) == (b ^ r), "joint read on unchanged prefix")
                else:
                    need(tell == (b ^ r), "fresh-only decoder of the relative bit")
    for row in t:
        block = np.column_stack((empty, np.r_[0., row]))
        close(product(block.T, fresh, block), old, "same fresh decoder at all vertices")
    # Repeated relative comparisons are compatible with the descending
    # projection on sharp histories. Their raw unequal Bernoulli weights change.
    for b in (0, 1):
        pair = product(rel, J)[:, b].reshape(2, 2)[b]
        close(pair**2, [p, p*p] if not b else [p*p, p], "weighted physical difference")
    print("transfer: fixed old prefix, exact joint and fresh-only comparison verified")


def transfer_minimal():
    # b,r -> (b XOR r,r) or (b,b XOR r). The same two coordinates
    # retain both sharp inputs. No fresh work bit or retained spare b.
    sizes, _, u, t = transfer_scene()
    tau = product(t, t.T)
    P = product(u, u.T)
    old = np.eye(2)
    for mode in (0, 1):
        C = np.zeros((4, 4))
        for b in range(2):
            for r in range(2):
                verdict = b ^ r
                work, mem = (b, verdict) if mode else (verdict, r)
                decoded = (work, work ^ mem) if mode else (work ^ mem, mem)
                need(decoded == (b, r), "two-way decoding, including mismatches")
                C[2*work+mem, 2*b+r] = (-1)**(b*r)
        close(product(C.T, C), np.eye(4), "no spare input or output of the comparison")
        V = product(C, kron(old, GOLD[:, :1]))
        selected = [1, 3] if mode else [2, 3]
        close(product(V[selected].T, V[selected]), np.diag([p*p, p]), "golden verdict gap")
        B = np.array([product(kron(old, np.column_stack((np.eye(31)[0], np.r_[0., y]))), V)
                      for y in t])
        K = np.einsum("xri,yrj->xyij", B, B)
        H = np.diag([p*p, p if mode else p*p])
        close(K, old[None, None]-(1-tau[:, :, None, None])*H, "no-spare Gram")
        F = np.eye(6)-np.einsum("xi,xy,xybc,yj->ibjc", u, P, K, u).reshape(6, 6)
        close(F, kron(np.eye(3), H), "medium response of the actual XOR")
        for alt in (0, 1):
            word, q = transfer_word(alt)
            Z = word_product(word)
            folded = product(Z.T, kron(H, np.eye(8)), Z)
            expected = transfer_mass(q, 0.) if mode else p*p
            close(folded, expected*np.eye(8), "compression on every old name")
    # Arbitrary rectangular work on the whole old input, different in each archive.
    rng = np.random.default_rng(17)
    W = np.linalg.qr(rng.normal(size=(6, 4)), mode="reduced")[0]
    J = [np.linalg.qr(rng.normal(size=(6, 4)), mode="reduced")[0] for _ in sizes]
    labels = np.repeat(np.arange(3), sizes)
    maps = np.array([np.vstack((a*W, p*kron(y[:, None], J[i])))
                     for y, i in zip(t, labels)])
    gram = np.einsum("xri,yrj->xyij", maps, maps)
    close(gram, (p+p*p*tau)[:, :, None, None]*np.eye(4), "every unused working direction")
    print("transfer: minimal reversible XOR, common forward with unequal archive work")


def transfer_xor():
    """One fixed comparator. The medium can carry either the fresh input
    or the verdict. Keep the complete old bit, the work tape and the cell.
    """
    _, _, u, t = transfer_scene()
    old = np.eye(4)
    P = product(u, u.T)
    tau = product(t, t.T)
    votes = []
    for mode in (0, 1):
        # Columns (old, tape, fresh), full permutation including tape=1.
        C = np.zeros((8, 8))
        codes = {}
        for b in (0, 1):
            for z0 in (0, 1):
                for r in (0, 1):
                    verdict = b ^ r
                    output = r ^ (b*mode)
                    C[4*b+2*(z0 ^ verdict)+output, 4*b+2*z0+r] = (-1)**(b*r)
                    if not z0:
                        codes[b, r] = (verdict, output)
        close(product(C.T, C), np.eye(8), "reversible full comparator")
        need(all(v == b ^ r for (b, r), (v, _) in codes.items()), "exact four sharp queries")
        need(len(set(codes.values())) == (4 if mode == 0 else 2),
             "readability after keeping the actual verdict")
        U = product(C, kron(old, GOLD[:, :1]))
        A = np.array([product(kron(old, np.column_stack((np.eye(31)[0], np.r_[0., y]))), U)
                      for y in t])
        # Work fixed in both contractions. Old tape=1 is not dropped.
        gram = np.einsum("xri,yrj->xyij", A, A)
        leak = np.repeat([p*p, p if mode else p*p], 2)
        expected = old[None, None]-(1-tau[:, :, None, None])*np.diag(leak)
        close(gram, expected, "identical or asymmetric Gram on all work columns")
        PP = np.einsum("xi,xy,xybc,yj->ibjc", u, P, gram, u)
        close(PP.reshape(12, 12), kron(np.eye(3), np.diag(1-leak)),
              "charge the scene projector, not the answer projector")
        # No dephasing has been inserted in the pricing operator.
        # This separate readout tests recoverability even after an actual split.
        labels = U[:, ::2].reshape(2, 2, 2, 2)
        close(np.sum(labels[:, 1]**2, axis=(0, 1)), [p*p, p], "conditional XOR weights")
        if mode == 0:
            for verdict in range(2):
                for m in range(2):
                    close(labels[:, verdict, m, 1-(verdict ^ m)], 0., "b from new data alone")
            # Address the event within Q, where the detector label remains readable.
            qbit = U.reshape(2, 2, 2, 4)[:, :, 1, ::2]
            close(np.sum(qbit*qbit, axis=(0, 1)), p*p, "both real archive events")
            close(np.sum(qbit[1]**2, axis=0), [0., p*p], "orthogonal old names inside Q")
        answers = []
        for alt in (0, 1):
            word, q = transfer_word(alt)
            Z = word_product(word).reshape(2, 8, 8)
            final = np.einsum("bvmi,ikl->bvmkl", labels, Z)
            observed = final[:, 1].reshape(-1, 8)
            mass = product(observed.T, observed)
            close(mass, transfer_mass(q, 0.)*np.eye(8), "same honest verdict, every old input")
            answers.append(mass)
        votes.append(answers)
    close(votes[0], votes[1], "both eight orders at the same true detector")
    print("transfer XOR: both tapes, every vertex and both orders", [m[0, 0] for m in votes[0]])


def transfer_copy():
    """Same CNOT, same fresh tape and scene memory, no extra empty directions."""
    _, _, _, t = transfer_scene()
    d = 8
    size = 2*d
    flip = kron(np.eye(size), np.eye(2)[::-1])
    idx = np.arange(2*size)
    cx = np.eye(2*size)[idx ^ (idx >= size)]
    stages = [kron(np.eye(size), GOLD[:, :1]), flip, kron(np.eye(size), GOLD), flip, cx]
    copy = word_product(stages)
    close(copy, np.eye(2*size)[:, 2*np.arange(size)+(np.arange(size) >= d)],
          "physical blank, all columns of the old arm and a real new record")
    H0 = np.column_stack((np.full(33, a), p*t))
    H1 = np.column_stack((np.full(33, -p), a*t))
    Hphase = H0.copy()
    Hphase[:, 1:] *= -1
    tau = product(t, t.T)
    close(product(Hphase, Hphase.T), product(H0, H0.T),
          "a coherent relative sign also leaves the whole shared Gram unchanged")
    close(np.einsum("ij,ij->i", H0, Hphase), p**3, "distinct but not orthogonal locally")
    for alt in (0, 1):
        word, q = transfer_word(alt)
        Z = word_product(word)
        built = product(copy, Z).reshape(2, d, 2, d)
        for h, leak in ((H1, p), (H0, p*p), (Hphase, p*p)):
            gram = product(h, h.T)
            close(gram, 1-leak+leak*tau, "same or different actual medium loss")
            # Reading both work registers after either medium outcome.
            for bit in range(2):
                close(built[bit, :, 1-bit], 0., "no mismatches on either tape")
                close(built[bit, :, bit], Z[bit*d:(bit+1)*d], "retained work block")
            close(product(built[1, :, 1].T, built[1, :, 1]),
                  4*KMAX*q*(1-q)*np.eye(d), "the same comparison answer on either tape")
            for x, y in ((0, 9), (12, 18), (32, 32)):
                y0 = np.dot(H0[x], H0[y])
                y1 = gram[x, y]
                mark = np.diag(np.repeat([y0, y1], 2*d))
                lhs = product(Z.T, copy.T, mark, copy, Z)
                u = p*p+(leak-p*p)*4*KMAX*q*(1-q)
                close(lhs, (1-(1-tau[x, y])*u)*np.eye(d), "full compression on the copied label")
        L = len(word)+len(stages)
        need(L == 133, "a real record comparison, no wait")
        for same in (False, True):
            N = L+5
            y = p*p if same else transfer_mass(q, 0.)
            data = transfer_schur(L, N, 0., root_y=y, copy_at=L-4, same=same)
            J = transfer_feedback(d, data, 0., same)
            Zheat = d*data["Z"]
            if not same:
                ref = data["dimension"], data["active"], data["mark"]
                slope = -p**3*4*KMAX*(1-2*q)*data["scaled"]
                logg = (data["logunit"]+math.log(d*slope/(BETA*Zheat)))/math.log(10)
            else:
                need(ref == (data["dimension"], data["active"], data["mark"]),
                     "the complete working widths and ranks agree")
                close(data["scaled"], 0., "zero response with two independent tape readouts")
                logg = -math.inf
            print("transfer: two records alt, same, L,N, logZ/beta, J, log10|dB/dq|",
                  alt, same, L, N, math.log(Zheat)/BETA, J, logg)
    # Vertical local receipt has integer weights in the (empty, t_x) frame.
    # Their inter-vertex changes of frame remain separate (not free work).
    for b in (0, 1):
        for mode in ("absolute", "common"):
            for s in (0, 1):
                col = b if mode == "absolute" else 0
                e = 1+(s != col)
                close(GOLD[s, col]**2, p**e, "normalized local receipt on each tape value")
                for old in (0, 1):
                    new = (old+e) % 2
                    need((e+4+old+new) % 2 == 0, "integer edge with both endpoint frames")


def transfer_old_kernel(kind):
    """One actual field in the second column, old order as the reference.
    Compute trace weights from all sixteen permutations on the old names.
    """
    I = np.eye(16)
    actions = scene.matrix(kind)
    U = [I[:, actions[i, 1]] for i in range(4)]
    center = product(U[0], U[0])
    table = []
    old = [I]
    for step in range(4):
        new = [None]*len(scene.TEST[step])
        for i in range(4):
            slots, signs = scene.STEPS[step][i]
            for pos, A in enumerate(old):
                K = product(U[i], A)
                if signs[pos] < 0:
                    K = product(center, K)
                n = slots[pos]
                if new[n] is not None:
                    close(K, new[n], "central reversal with every unobserved name")
                new[n] = K
        T = np.zeros((len(new), 4, 4))
        for i in range(4):
            for j in range(4):
                C = product(U[i], U[j])-product(U[j], U[i])
                close(product(C, I+center), 0., "all even columns have a fixed response")
                for k, A in enumerate(new):
                    T[k, i, j] = np.trace(product(C.T, A))
        close(T, 16*scene.TEST[step], "one old order pair matches each actual crossing")
        table.append(T)
        old = new
    return table


def transfer_ready():
    """All columns of a finite one-flag apparatus, including non-ready inputs."""
    for kind in ("XXX", "ZZZ"):
        I = np.eye(16)
        actions = scene.matrix(kind)
        U = [I[:, actions[i, 1]] for i in range(4)]
        transfer_old_kernel(kind)
        A, B = product(U[1], U[0]), product(U[0], U[1])
        old = np.vstack((a*A, p*B))
        for order in (A, B):
            # One field isometry including its complement. Keep both old
            # and field branches on a common output, and include refusals.
            v = kron(GOLD[:, :1], order)
            first = np.vstack((a*np.vstack((A, 0*I)), p*np.vstack((B, 0*I))))
            second = np.vstack((-p*v, a*v))
            close(product(first.T, first), I, "two reference orders")
            close(product(second.T, second), I, "one full field, including the failed port")
            S = p*first+p*p*second
            reject = a*p*(second-first)
            V = np.vstack((S, reject))
            close(product(V.T, V), I, "two real terminal outcomes")
            Q = product(S.T, S)
            C = product((B-A).T, v[:16])
            close(Q, anchor*I+p**3*(a*p)*(C+C.T), "same signed old addresses")
            # Complete the square work arbitrarily. The saved flag at entry
            # must remove its complement without removing any work columns.
            Z = np.linalg.qr(V, mode="complete")[0]
            Z[:, :16] = V
            close(product(Z.T, Z), np.eye(len(Z)), "full unused work")
            ready = np.arange(len(Z)) < 16
            flag = np.eye(2)[:, ready.astype(int)]
            initial = kron(GOLD[:, :1], np.eye(len(Z)))
            X = kron(np.eye(2)[::-1], np.eye(len(Z)))
            mixer = kron(GOLD, np.eye(len(Z)))
            controls = np.arange(2*len(Z)) ^ np.tile(ready.astype(int)*len(Z), 2)
            flagW = product(kron(np.eye(2), Z), np.eye(2*len(Z))[controls], X, mixer, X, initial)
            close(flagW, np.vstack((Z*flag[0], Z*flag[1])), "forward creation of the ready label")
            T = flagW[len(Z):len(Z)+len(S)]
            Y = p*p*np.eye(len(Z))+p**3*product(T.T, T)
            expected = p*p*np.eye(len(Z))
            expected[:16, :16] += p**3*Q
            close(Y, expected, "full unused basis counted in the marked compression")
            close(np.trace(Y)-len(Z)*p*p, p**3*np.trace(Q), "one readiness flag")
            wrong = flagW.reshape(2, len(Z), len(Z))[:, :len(S)].reshape(-1, len(Z))
            close(np.trace(product(wrong.T, wrong)), len(S), "blind all-input trace is constant")
            close(product(old.T, old), I, "old reference normalization")
    for L in (2, 4, 12):
        data = [transfer_schur(L, L+1, 0., terms=30, root_y=y) for y in (p*p, p)]
        close(data[0]["coeff"][:2*L], data[1]["coeff"][:2*L],
              "no dependence on the individual eigenvalues below a second visit", 4.e-11)
        tail = 132*L*math.exp(BETA)*BETA**(2*L)/math.factorial(2*L+1)
        need(abs(data[1]["scaled"]-data[0]["scaled"]) <= tail+2.e-13,
             "trace reduction bounded at every tested length")
        if L == 2:
            need(np.max(abs(data[1]["coeff"]-data[0]["coeff"])) > 1.e-10,
                 "higher terms do not vanish identically")
    print("transfer: one flag, one field, X and D, all old columns and both directions")


def transfer_old_rows(derivs, target, marks, label):
    if not hasattr(transfer_old_rows, "kernels"):
        transfer_old_rows.kernels = [transfer_old_kernel(kind) for kind in ("XXX", "ZZZ")]
    f = 2*p**3*(a*p)/scene.old.L
    rows = []
    for kernel in transfer_old_rows.kernels:
        parts = [np.einsum("gij,xgnij->xn", table, d)
                 for table, d in zip(kernel, derivs)]
        rows.append(-p**3*f*sum(parts))
    add_arms(target, marks, label, np.array(rows))


def transfer_obstruction():
    # Uniform bounds for the full medium price, no assumption about the
    # fraction of directions prepared or the sign of the heat response.
    endpoint = math.log(425/359)/BETA
    angle = 66/(359*22*math.sqrt(p**3))
    need(3*z*31**4*p**3 > endpoint and 3*z*31**3 > angle,
         "asymmetric golden column is costlier, free rotation is not stationary")
    print("transfer price bounds, endpoint", 3*z*31**4*p**3, endpoint,
          "free-angle derivative", 3*z*31**3, angle)
    # An in-archive return after the first miss does not decrease
    # the cumulative ever-missed weight. Inspect every current zone.
    for size in (9, 11, 13):
        rate = p*p/(size-1)
        transition = np.array([[p, rate], [p*p, 1-rate]])
        close(product(transition, transition)[0, 0], p*p+p*p*rate, "second return")
        need(p*p*rate > 0, "current occupancy differs from no-exit survival")
    # The coherent terminal images at a fixed vertex are perfectly
    # distinguishable. After dephasing, using scene and cell on their
    # own is no longer sufficient on a uniform input.
    for b in (0, 1):
        v = GOLD[:, b]
        need(min(v*v) > 0, "identical post-split supports")
    for c in (-1., -.22, 0., .63, 1.):
        y = transfer_mass(anchor, c)
        need((abs(y-p*p) < 1.e-14) == (c == 1.), "universal archive share selects zero slope")


def transfer_price():
    word, q = transfer_word(0)
    L = len(word)+1
    d = 8
    for N in (L, L+5):
        symmetric = transfer_schur(L, N, 0., same=True)
        baseline = transfer_feedback(d, symmetric, 0., same=True)
        print("transfer minimal symmetric L,N, heat, feedback", L, N,
              math.log(d*symmetric["Z"])/BETA, baseline)
        for overlap in (1., 0., -1.):
            data = transfer_schur(L, N, overlap, root_y=transfer_mass(q, overlap))
            J = transfer_feedback(d, data, overlap)
            if overlap == 0.:
                need(symmetric["dimension"] == data["dimension"], "same minimal work spaces")
                gap = 3*d*data["mark"]*math.log1p(z*p**3/(1-z*p))
                close((J-baseline)/gap, 1., "feedback gap on the two-bit verifier", 1.e-6)
                print("transfer minimal gap, first eight", gap)
            Z = d*data["Z"]
            need(359*d*data["dimension"] <= Z <= 425*d*data["dimension"],
                 "all old multiplicities charged")
            dy = (1-overlap)*p**3*4*KMAX*(1-2*q)
            logg = ((data["logunit"]+math.log(d*data["scaled"]*abs(dy)/(BETA*Z)))/
                    math.log(10) if dy else -math.inf)
            print("transfer price L,N,c", L, N, overlap, "heat, feedback", math.log(Z)/BETA, J,
                  "first, scaled, bound, log10|dB/dq|", data["first"], data["scaled"],
                  data["tail"], logg)
            need(data["tail"] < 2.e-21, "scaled heat derivative tail")
    # Fixed-rank continuous interpolation, compared with a genuinely
    # off-center word under the very same feedback and heat conventions.
    for overlap in (-.6, 0., .65):
        numerical = transfer_schur(2, 3, overlap, root_y=transfer_mass(.61, overlap))
        need(numerical["scaled"] > numerical["first"] > 0, "nonzero full heat")


def transfer_fields(offset, vectors, prefactor, h, complete, report=False):
    """Analytic continuation of all columns, on the measured contact.
    L and N here test the reduction. They are not a synthesis of the field.
    The common positive factors of Z and the log derivative are cancelled
    with each clock's own gain before floating-point evaluation.
    """
    q = anchor+offset
    step = 1.e-19
    for overlap, copied in ((0., False), (-1., False), (1., False), (0., True)):
        # The scene trace series is affine in the compressed mark up
        # through these orders (the next root visit is beyond truncation).
        scale = transfer_scene_gain(overlap, copied)
        slope = -scale*(1-overlap)*p**3*4*KMAX*(1-2*q)
        def price(w):
            return -scale*np.trace(transfer_head(w, overlap))/2
        raw = np.array([price(q+1j*step*v).imag/step for v in vectors])
        if overlap == 1:
            residual = raw/(4*prefactor*scale*h*h)
            close(residual, 0., "readable result but zero full derivative", 2.e-10)
        else:
            need(slope > 0, "one common orientation near the head")
            residual = raw/(4*prefactor*slope*h*h)-complete
            close(residual, 0., "full scene variations, both measures", 3.e-10)
        if report:
            print("transfer signed scene rows c, copy, error, offset", overlap, copied,
                  np.max(abs(residual)), offset)
        if copied:
            transfer_high_precision(offset, vectors, prefactor, h, complete, scale, report)


def transfer_high_precision(offset, vectors, prefactor, h, complete, scale, report):
    # The copied receipt, including an offset below one binary ulp. Difference
    # of the scaled field-dependent root terms before adding the large constant.
    from decimal import Decimal, localcontext
    with localcontext() as ctx:
        ctx.prec = 110
        dec = lambda x: Decimal.from_float(float(x))
        t = (Decimal(5).sqrt()-1)/2
        root = t**2+t**4
        q = root+dec(offset)
        factor = dec(scale)
        def cost(w):
            D00 = 2*(1-2*w)**2-1
            D10 = 4*(1-2*w)*(w*(1-w)).sqrt()
            lo = (t+t*t*D00)**2+(t*t*D10)**2
            hi = t**3*((D00-1)**2+D10**2)
            return -factor*(t*t*lo+t*hi)
        slope = -factor*t**3*16*t**3*(1-2*q)
        gain = 4*dec(prefactor)*dec(h)**2*slope
        step = Decimal("1e-27")
        raw = np.array([float((cost(q+step*dec(v))-cost(q-step*dec(v)))/(2*step*gain))
                        for v in vectors])
        close(raw, complete, "retained sub-ulp displacement, all signed rows", 3.e-10)
        if report:
            print("transfer: 110 digit center, scaled difference, error", float(cost(q)-cost(root)),
                  np.max(abs(raw-complete)))


def transfer_scene_gain(overlap, copied):
    if not hasattr(transfer_scene_gain, "weights"):
        transfer_scene_gain.weights = {}
    key = overlap, copied
    if key not in transfer_scene_gain.weights:
        args = dict(L=133, N=138, copy_at=129) if copied else dict(L=129, N=134)
        transfer_scene_gain.weights[key] = transfer_schur(overlap=overlap, **args)["scaled"]
    return transfer_scene_gain.weights[key]


def phase_schur(L, N, U, A, empty, s=0., terms=24, read_births=()):
    """Full heat with a single charged phase contact, including old cells.
    Post-birth space = empty unmarked directions plus the marked space.
    A = T Z on the entire root.  Multiply A^* M A by s for interpolation.
    Retain all phase matrices in the real algebra, without diagonalizing.
    """
    U = np.asarray(U)
    b, d = A.shape
    need(2 <= L <= N and b > 0 and empty >= d and 0 <= s <= 1 and terms >= 6,
         "phase birth, actual horizon and room for the orthogonal component")
    need(np.linalg.norm(A, 2) <= 1+1.e-12, "root compression is a contraction")
    need(U.shape == (3, b, b), "three zones on all marked directions")
    for action in U:
        close(product(action.T, action), np.eye(b), "orthogonal phase transport")
    sizes = np.array([9, 11, 13])
    c = 1./(35-sizes)
    B = np.sqrt(np.outer(c*sizes, c*sizes))
    np.fill_diagonal(B, 0.)
    def block(X):
        return np.stack((X, np.zeros_like(X)))
    def ident(width):
        return np.stack([np.eye(3*width)]*2)
    def base(width):
        D = np.zeros((terms+1, 2, 3*width, 3*width))
        D[0] = ident(width)
        D[1] = -block(kron(B, np.eye(width)))
        return D
    def multiply(X, Y):
        return np.einsum("tmik,tmkj->mij", X, Y)
    def times(X, Y):
        return np.array([multiply(X[:k+1], Y[k::-1]) for k in range(terms+1)])
    def inv(D):
        X = np.zeros_like(D)
        X[0] = D[0]
        for k in range(1, terms+1):
            X[k] = -multiply(D[1:k+1], X[k-1::-1])
        return X
    def trace(X):
        dim = X.shape[-1]//3
        return (np.trace(X[:, 0], axis1=1, axis2=2)+
                np.diagonal(X[:, 1], axis1=1, axis2=2).dot(np.repeat(sizes-1, dim)))
    coord = np.repeat(c, b)
    C = np.outer(coord, coord)
    Dunit = base(b)
    def lift(X, M):
        return np.einsum("ia,tmij,jb->tmab", M, X, M, optimize=True)
    Mphase = np.zeros((3*b, 3*b))
    chunks = [slice(i*b, (i+1)*b) for i in range(3)]
    for i, q in enumerate(chunks):
        Mphase[q, q] = U[i]
    def pull(X):
        # Scalar entries within each W_i, arbitrary matrices on work.
        Y = p*X
        for i, q in enumerate(chunks):
            R, Q = X[:, 0, q, q], X[:, 1, q, q]
            Y[:, 0, q, q] = p*R+p*p*Q
            Y[:, 1, q, q] = Q+p*p/(sizes[i]-1)*(R-Q)
        return Y
    def back(X):
        D = Dunit.copy()
        D[2:] -= C*pull(X[:-2])
        return D
    moments = np.zeros(terms+1)
    def add(D, X, count):
        partial = D*np.arange(terms+1)[:, None, None, None]
        moments[:] -= float(count)*trace(times(X, partial))
    # Common work on previously issued memory can include fresh flags.
    # Above the last scene operation this changes only the dimensions.
    need(all(L < j <= N for j in read_births), "the flags are born after the event")
    def copies(j):
        return 31**j*2**sum(k <= j for k in read_births)
    total = d+(empty+b)*sum(copies(j) for j in range(1, N+1))
    active = total-(empty+b)*copies(N)
    upper = Dunit.copy()
    upper[1] -= ident(b)*coord
    for j in range(N, L-1, -1):
        X = inv(upper)
        add(upper, X, (empty+b)*copies(j)/b)
        upper = back(X)
    # Only the off-diagonal zone blocks change at this transition.
    E = pull(X)
    diff = E-lift(E, Mphase)
    for q in chunks:
        close(diff[:, :, q, q], 0., "same whole-zone admission and archive")
        diff[:, :, q, q] = 0.
    Dm, Dp = upper, upper.copy()
    Dp[2:] += C*diff[:-2]
    M = np.zeros_like(Dp)
    M[:-1] = 22**2*C*diff[1:]
    for j in range(L-1, 0, -1):
        X, Y = inv(Dm), inv(Dp)
        add(Dm, X, empty*31**j/b)
        add(Dp, Y, 31**j)
        M = 22**2*C*pull(times(times(Y, M), X))
        Dm, Dp = back(X), back(Y)
    # Dm is scalar on the work, even with non-commuting U_i.
    Droot = np.kron(Dm[:, :, ::b, ::b], np.eye(d))
    ready = kron(np.eye(3), A)
    Droot += s*lift(Dp-Dm, ready)
    X = inv(Droot)
    add(Droot, X, 1)
    moments[0] = 33*float(total)
    w = trace(times(X, lift(M, ready)))
    close(w[0], 0., "no odd first return")
    coeff = w[1:-1]
    scaled = coeff.copy()
    n = 2*L+2
    for k in range(1, len(coeff)):
        scaled[k:] *= BETA/(n+k-1)
    align = np.array([[np.sum(product(g, A)*product(f, A)) for f in U] for g in U])
    loss = np.sum(A*A)-align
    first = math.fsum(p*loss[i, k]*B[i, k]**2*(22*c[i])**(2*j)*
                      (22*c[i]*22*c[k])**(L-j)*p**(L-1-j)*(2 if j else 1)
                      for i in range(3) for k in range(3) if i != k for j in range(L))
    close(coeff[0], first, "every location of the compensating horizontal edge", 1.e-10)
    if s == 0.:
        need(min(coeff) >= -2.e-10, "positive loss for one excursion at any order")
    tail = 132*L*math.exp(BETA)*BETA**len(coeff)/math.factorial(len(coeff)+1)
    logK = math.log(2*n)-BETA+n*math.log(BETA)-math.lgamma(n+1)-2*L*math.log(22)
    weights = np.array([BETA**k/math.factorial(k) for k in range(terms+1)])
    heat = 359*float(total)+2*math.exp(-BETA)*np.dot(moments, weights)
    need(359*total <= heat <= 425*total, "full phase heat normalization")
    return dict(heat=heat, feedback=-3*active*math.log1p(-z*p*p), dim=total,
                moments=moments, first=first, scaled=scaled.sum(), coeff=coeff,
                tail=tail*np.sum(A*A), logK=logK)


def phase_regular():
    """Two charged paths on the actual scene, using the same eight old names."""
    def regular(M):
        X = np.maximum(M, 0)
        Y = np.maximum(-M, 0)
        return np.block([[X, Y], [Y, X]]).astype(int)
    i, j = spin_axes()
    inverse = regular(np.diag([1, -1, -1, -1]))
    Li, Lj = regular(i), regular(j)
    Ri, Rj = [inverse @ l.T @ inverse for l in (Li, Lj)]
    E = np.eye(8, dtype=int)
    C = Li @ Li
    odd = (E[:, :4]-E[:, 4:])
    even = (E[:, :4]+E[:, 4:])
    for l in (Li, Lj):
        for r in (Ri, Rj):
            need(np.array_equal(l @ r, r @ l), "commuting on all eight names")
    need(np.array_equal(C, Ri @ Ri) and np.array_equal(C, Lj @ Lj) and
         np.array_equal(Rj @ Ri @ Rj.T, Ri.T), "one central sign, exact conjugacy")
    # Loops based at a vertex in zone 9.  Their scalar factors are positive.
    K = Li.T @ Lj
    transported = Li.T @ Lj.T @ Li
    need(np.array_equal(transported, Lj) and
         np.array_equal(K @ transported @ K.T @ transported.T, C), "charged commutator")
    basis = [E, K, transported, K @ transported]
    names = np.stack([w[:, 0] for w in basis+[C @ w for w in basis]])
    need(np.array_equal(names @ names.T, E), "all eight algebra coefficients at one vertex")
    sizes, c, u, t = transfer_scene()
    h = np.column_stack((np.full(33, a), p*t))
    G = product(h, h.T)
    ix = np.repeat(np.arange(3), sizes)
    reference = (a*u[:, 0]+p*u[:, 1])
    reader = (p*u[:, 0]-a*u[:, 1])
    close(reference.dot(reader), 0., "no extra phase reference")
    close(reference.dot(reference), 1., "preparation")
    obs = []
    for alt, R in enumerate((Ri, Ri.T)):
        sign = (-1)**alt
        V0, V1 = np.stack((Li, R, Lj)), np.stack((Lj, Lj, E))
        # Actual 33 vertices, all 31 new directions, full work on every term.
        for V in (V0, V1):
            D = np.einsum("xi,xa,xkm->xakim", u, h, V[ix]).reshape(33, 31, 8, 24)
            direct = np.einsum("xi,xakm->iakm", u, D).reshape(-1, 24)
            full = D.reshape(-1, 24)
            close(product(full.T, full), np.eye(24), "whole active input")
            close(product(direct.T, direct), p*np.eye(24), "same full golden feedback")
        if not alt:
            ref = V0
        J = Rj if alt else E
        for A, B in zip(ref, V0):
            need(np.array_equal(J @ A, B @ J), "every first arrow intertwines")
        for A in V1:
            need(np.array_equal(Rj @ A, A @ Rj), "every second arrow intertwines")
        # x0-x1-y1-y2-x2 and x0-y0-y1-x1-x2 (subscripts are times).
        first = V1[1] @ V0[0]
        second = V1[0] @ V0[1]
        relative = first.T @ second
        need(np.array_equal(relative @ odd, sign*odd @ np.diag([1, 1, -1, -1])),
             "actual change of a paid return on a pinned input")
        need(np.array_equal(relative @ even, even) and np.trace(relative) == 4,
             "same trace of the entire paid return")
        x, y = 0, 9
        amplitude = c[0]**2*c[1]**2
        p1 = amplitude*kron(h[x, :, None], h[y, :, None], first)
        p2 = amplitude*kron(h[y, :, None], h[x, :, None], second)
        close(product(p1.T, p2)/amplitude**2, p*p*relative, "all final cells in both paths")
        close(G[x, y], p, "same inter-zone overlap")
        for w, expected in enumerate((sign, sign, -sign, -sign)):
            v = odd[:, w]/math.sqrt(2)
            f1 = product(p1[:8], v[:, None])[:, 0]
            f2 = product(p2[:8], v[:, None])[:, 0]
            close(f1.dot(f1)/(p*amplitude)**2, 1., "balanced blank history")
            close(f2/(p*amplitude), expected*f1/(p*amplitude), "same endpoint")
            # Read only the scene and blank flags. The charges of the other
            # outcomes are untouched. No action on the old name is requested.
            actual = np.einsum("x,x,xij,j->i", reference, reader, (V1 @ V0)[ix], v)*p
            mass = actual.dot(actual)
            close(mass, 2*p**5*(1-expected), "one physical positive scene test")
            if w == 0:
                obs.append(mass)
        # No odd preparation is required to observe a difference. A single
        # sharp regular name has half this signal and the whole even part.
        sharp = np.einsum("x,x,xij,j->i", reference, reader, (V1 @ V0)[ix], E[:, 0])*p
        close(sharp.dot(sharp), p**5*(1-sign), "sharp input without odd preparation")
    print("phase equal paths, full regular algebra, two blank scene readouts", *obs)
    # Paid prefix preparing a sharp old direction can destroy conjugacy.
    need(not np.array_equal(Rj @ odd[:, 0], odd[:, 0]), "physical anchor moves")
    S = odd @ odd.T/2
    close(product(Rj, S, Rj.T), S, "full old odd subspace is invariant")
    # A genuine continuous physical test of the distinction. The intertwiner
    # fixes every left transport but does not fix the initial sharp name.
    times = []
    for theta in (.0, .32, .73, math.pi/2):
        J = np.eye(8)-S+math.cos(theta)*S+math.sin(theta)*product(Rj, S)
        close(product(J.T, J), np.eye(8), "path of complete spectra")
        T = product(J, Ri, J.T)
        old = odd[:, :1]/math.sqrt(2)
        difference = product(Li-T, old)
        mass = p**5*np.sum(difference**2)
        close(mass, 4*p**5*math.sin(theta)**2, "varying scene answer")
        for B in (Li, Lj, E):
            close(product(J, B), product(B, J), "anchored left action")
        times.append(mass)
    print("phase continuous matrix extension, readouts at fixed spectra", *times)


def phase_dense():
    """Independent elimination on 33 vertices: keep the entire real work
    and actual new cell, without using the three-zone block decomposition.
    Check the determinant AND its sub-ulp derivative before summing traces.
    """
    sizes, c, u, t = transfer_scene()
    w = np.sqrt(c*sizes)
    B = np.outer(w, w)
    np.fill_diagonal(B, 0.)
    B = product(u, B, u.T)
    cs = np.repeat(c, sizes)
    h = np.column_stack((np.full(33, a), p*t))
    L, N, v = 2, 3, .29
    def solve(A, U, s):
        b, d = A.shape
        e = b+d
        # Orthogonal completion of the unused columns is immaterial.
        r, V = np.linalg.eigh(product(A.T, A))
        Z = np.vstack((product(V*np.sqrt(1-s*r), V.T), np.sqrt(s)*A))
        def diag(width):
            return np.eye(width*33)-v*kron(B, np.eye(width))
        D = diag(e)-v*kron(np.diag(cs), np.eye(e))
        total = 0.
        for j in range(N, -1, -1):
            if j == 0:
                # Using the derivative identity here would not check the
                # s-dependence of the actual vertices and their compression.
                root = np.log(det(D))
                return total+root, root
            total += 31**j*np.log(det(D))
            if j == L:
                Vx = np.repeat(np.stack([np.block([[np.eye(d), np.zeros((d, b))],
                                                     [np.zeros((b, d)), M]]) for M in U]),
                               sizes, axis=0)
            else:
                Vx = np.stack([Z if j == 1 else np.eye(e)]*33)
            arrow = np.einsum("xa,xij->xaij", h, Vx)
            width = arrow.shape[-1]
            inv = np.linalg.inv(D).reshape(33, e, 33, e)
            K = np.einsum("xabi,xbyc,yacj->xiyj", arrow, inv, arrow, optimize=True)
            K *= cs[:, None, None, None]*cs[None, None, :, None]
            D = diag(width)-v*v*K.reshape(33*width, 33*width)
    i, j = spin_axes()
    rng = np.random.default_rng(38)
    R = lambda: np.linalg.qr(rng.normal(size=(4, 4)))[0]
    A = R()[:, :2]*[.66, .85]
    for U in (np.stack((np.eye(4), i, j)), np.stack((R(), R(), np.eye(4)))):
        result = phase_schur(L, N, U, A, 2, s=.58, terms=38)
        value, root = solve(A, U, .58+1.e-17j)
        direct = -sum(x*v**k/k for k, x in enumerate(result["moments"]) if k)
        close(value.real, direct, "all factors in the determinant including multiplicities", 4.e-8)
        expected = v**(2*L+2)/22**(2*L)*np.polynomial.polynomial.polyval(v, result["coeff"])
        close(root.imag/1.e-17/expected, 1., "independent derivative through new cells", 1.e-8)
    print("phase dense: complete 33-vertex determinant and derivative, arbitrary real rotations")


def phase_error(L):
    n = 2*L+2
    return math.log(264)+BETA+2*L*math.log(BETA/22)+math.lgamma(n)-math.lgamma(n+2*L)


def phase_action():
    # All sign cuts modulo a simultaneous reversal. No change in any golden rate.
    bound = 2*p*13*9/26**2
    need(bound > .21 and math.exp(phase_error(2)) < 2.73e-7, "uniform relative bound")
    for k in range(3):
        U = (1-2*np.eye(3)[:, k]).reshape(3, 1, 1)
        for L in (2, 3, 6):
            base = phase_schur(L, L+2, U, np.eye(1), 1)
            current = phase_schur(L, L+2, U, np.eye(1), 1, 1.)
            need(base["feedback"] == current["feedback"], "same entire golden feedback")
            close(base["coeff"][:2*L], current["coeff"][:2*L], "no second return before 2L")
            H = sum(1-U[k, 0, 0]*U[2, 0, 0] for k in (0, 1))
            need(current["scaled"] >= (bound-math.exp(phase_error(L)))*H-1.e-11,
                 "strict decrease through every sign reading")
            need(abs(base["scaled"]-current["scaled"]) <= H*math.exp(phase_error(L))+2.e-12,
                 "error from repeated returns, with the graph gain")
        # A nonconstant sign is observable on a single sharp work direction.
        L, N = 129, 134
        result = phase_schur(L, N, U, np.eye(1), 1)
        logg = (result["logK"]+math.log(result["scaled"]/(BETA*result["heat"])))/math.log(10)
        print("phase zone, L,N, heat term, feedback", (9, 11, 13)[k], L, N,
              math.log(result["heat"])/BETA, result["feedback"])
        print("phase w0,S,tail,log10(g),log10(E)", result["first"], result["scaled"],
              result["tail"], logg, phase_error(L)/math.log(10))
    # Noncommuting rotations with equal scene statistics on every marked input.
    i, j = spin_axes()
    I = np.eye(4)
    U = np.stack((i, j, I))
    pair = [product(A.T, B) for n, A in enumerate(U) for B in U[:n]]
    for g in pair:
        close(g+g.T, 0., "calibration sees just the binary verdict")
    need(not np.array_equal(i @ j, j @ i), "do not assume scalar or commuting phases")
    base = phase_schur(2, 3, U, np.eye(4), 4)
    rng = np.random.default_rng(438)
    A = np.linalg.qr(rng.normal(size=(4, 4)))[0][:, :2]*[.71, .60]
    for k in (i, j, np.linalg.qr(rng.normal(size=(4, 4)))[0]):
        images = np.stack([product(k, g, k.T) for g in U])
        result = phase_schur(2, 3, images, A, 2)
        changed = phase_schur(2, 3, images, A, 2, .97)
        close(result["scaled"], base["scaled"]*np.sum(A*A)/4, "one scalar on all old directions")
        close(result["coeff"][:4], changed["coeff"][:4], "entire first excursion")
        need(abs(result["scaled"]-changed["scaled"]) <= 2*np.sum(A*A)*math.exp(phase_error(2)),
             "unobserved mixing after two returns")
    # A faithful yes/no reading can be uncalibrated. Distinct costs in two
    # incoming directions then survive in the first returned form.
    weak = np.stack((np.diag([-1., 1.]), np.diag([1., -1.]), np.eye(2)))
    coeff = [phase_schur(5, 6, weak, e[:, None], 1)["scaled"] for e in np.eye(2)]
    need(min(coeff) > 0 and abs(coeff[0]-coeff[1]) > .02, "detected but unequal prices")
    print("phase two uncalibrated directions, normalized thermal coefficients", *coeff)
    inactive = np.stack((np.diag([-1., 1.]), np.eye(2), np.eye(2)))
    zero = phase_schur(3, 5, inactive, np.eye(2)[:, 1:], 1, .63)
    close(zero["coeff"], 0., "changing an unoccupied direction cannot move the field")
    # Exact rejection of the old ray on three zones fixes all three
    # pair Gram matrices. The real rotations need not be signs.
    sizes = np.array([9, 11, 13])
    mass = sizes/33.
    c = (mass[2]**2-mass[0]**2-mass[1]**2)/(2*mass[0]*mass[1])
    rotation = c*I+math.sqrt(1-c*c)*i
    triangle = np.stack((I, rotation, -(mass[0]*I+mass[1]*rotation)/mass[2]))
    close(np.einsum("i,ijk->jk", mass, triangle), 0., "direct scene reading orthogonal to reference")
    for n, X in enumerate(triangle):
        for m, Y in enumerate(triangle):
            cross = product(X.T, Y)
            close(cross+cross.T, np.trace(cross)*I/2, "forced three-zone Gram matrices")
    check = phase_schur(3, 4, triangle, np.eye(4), 4)
    need(check["first"] > 0, "positive response at unchanged branch masses")
    print("phase three-zone exact reader, w0 and S per direction", check["first"]/4,
          check["scaled"]/4)


def phase_ports():
    degrees = np.diag([24., 22., 20.])
    divisor = np.array([[0., 11., 13.], [9., 0., 13.], [9., 11., 0.]])
    K = product(degrees, divisor)-product(divisor, degrees)
    root = np.sqrt([9., 11., 13.])
    x = np.array([0., 1., 2.])
    r = product(K, x[:, None])[:, 0]
    close(r, [126, 52, -22], "second direction in the actual book convention")
    q, r = root*x/math.sqrt(63), root*r/math.sqrt(63*2840)
    plane = np.stack([q, r], axis=1)
    close(product(plane.T, plane), np.eye(2), "same G-metric source plane")
    R, Q = np.outer(r, r), np.outer(q, q)
    neutral = np.eye(3)-R-Q
    G = neutral+product(plane, GOLD, plane.T)
    return q, r, R, neutral, G


def phase_schedule(mode, u, flip, alt=False):
    """Real Fourier blocks of the old regular action AFTER a change of frame
    on the common spin. The duration and even sectors are unchanged.
    """
    q, r, R, neutral, G = phase_ports()
    U = R+neutral if alt else R
    b = len(u)
    I = np.eye(3*b)
    X = I+kron(U, u-np.eye(b))
    g = kron(G, np.eye(b))
    read = I+(flip-1)*kron(R, np.eye(b))
    if mode == "axis":
        # Common B is i or j.  The three X's following the first B are
        # conjugated, including the central-even sectors.
        off = [X, I, X, X, X, I, I, I]
        start = 3
    elif mode == "order":
        off = [X, X, X, X, I, I, I, I]
        start = 2
    else:
        raise ValueError(mode)
    on = [X, I, X.T, X.T, X.T, I, I, I]
    end = [X, X, g, X, X, read]
    return ([g]+off+end, [g]+on+end, start)


def phase_port_schur(L, N, schedule, y, terms=23, gold_record=False):
    """Eight literal forward slots plus preparation, inverse and recording.
    One block of the spin, one real eigenvalue of the record flip.
    Both values of the program bit have the same original rank here.
    """
    off, on, start = schedule
    first = L-1-start
    last = first+15
    b = len(off[0])//3
    need(first >= 1 and N >= last and 0 <= y <= 1 and terms >= 6,
         "one physical birth and a complete unpadded read")
    record_at = first-2 if gold_record else N+1
    need(record_at >= 1, "the second golden record is genuinely born after the arm")
    def multiplicity(j):
        return (2 if j > record_at else 1)*31**j
    sizes = np.array([9, 11, 13])
    c = 1./(35-sizes)
    B = np.sqrt(np.outer(c*sizes, c*sizes))
    np.fill_diagonal(B, 0.)
    coord = np.repeat(c, b)
    C = np.sqrt(np.outer(coord, coord))
    I = np.eye(3*b)
    base = np.zeros((terms+1, 2, 3*b, 3*b))
    base[0] = I
    base[1, 0] = -kron(B, np.eye(b))
    def dot(X, Y):
        return np.einsum("tmik,tmkj->mij", X, Y)
    def times(X, Y):
        return np.array([dot(X[:k+1], Y[k::-1]) for k in range(terms+1)])
    def inv(D):
        X = np.zeros_like(D)
        X[0] = D[0]
        for k in range(1, terms+1):
            X[k] = -dot(D[1:k+1], X[k-1::-1])
        return X
    def trace(X):
        return (np.trace(X[:, 0], axis1=1, axis2=2)+
                np.diagonal(X[:, 1], axis1=1, axis2=2).dot(np.repeat(sizes-1, b)))
    def arrow(X, gate=None):
        # D_h after the active operator. Archive work may rotate without
        # moving its zone. C need not commute with the gate.
        Q = C*X
        Y = p*Q
        for i in range(3):
            k = slice(b*i, b*(i+1))
            r, w = Q[:, 0, k, k], Q[:, 1, k, k]
            Y[:, 0, k, k] = p*r+p*p*w
            Y[:, 1, k, k] = w+p*p/(sizes[i]-1)*(r-w)
        if gate is not None:
            Y[:, 0] = np.einsum("ia,tij,jb->tab", gate, Y[:, 0], gate, optimize=True)
        return C*Y
    def gate(seq, j):
        return seq[j-first] if first <= j < last else None
    def back(X, seq, j):
        D = base.copy()
        D[2:] -= arrow(X[:-2], gate(seq, j))
        return D
    moments = np.zeros(terms+1)
    def add(D, X, count):
        tmp = D*np.arange(terms+1)[:, None, None, None]
        moments[:] -= float(count)*trace(times(X, tmp))
    D = base.copy()
    D[1] -= I*coord
    X = inv(D)
    add(D, X, 2*multiplicity(N))
    A = B0 = X
    for j in range(N-1, L-1, -1):
        D0, D1 = back(A, off, j), back(B0, on, j)
        A, B0 = inv(D0), inv(D1)
        add(D0, A, multiplicity(j))
        add(D1, B0, multiplicity(j))
    # Compute D(off)-D(on) with the exact leading 2L zeros removed.
    M = 22**2*(arrow(B0, on[start])-arrow(A, off[start]))
    D0, D1 = back(A, off, L-1), back(B0, on, L-1)
    for j in range(L-1, 0, -1):
        if j == record_at:
            # New vote G followed by CX: both branches are present, one
            # earlier direction sees p^2 and the other p. Earlier arms
            # are still complete until the actual first birth.
            D0, D1 = p*D0+p*p*D1, p*p*D0+p*D1
            M *= p**3
        A, B0 = inv(D0), inv(D1)
        add(D0, A, multiplicity(j))
        add(D1, B0, multiplicity(j))
        M = 22**2*arrow(times(times(B0, M), A), gate(off, j-1))
        D0, D1 = back(A, off, j-1), back(B0, on, j-1)
    D = (1-y)*D0+y*D1
    X = inv(D)
    add(D, X, 1)
    dim = b*(1+2*sum(multiplicity(j) for j in range(1, N+1)))
    active = dim-2*b*multiplicity(N)
    moments[0] = 33*float(dim)
    coeff = trace(times(X, M))
    n = 2*L
    scaled = coeff.copy()
    for k in range(1, len(coeff)):
        scaled[k:] *= BETA/(n+k-1)
    weights = np.array([BETA**k/math.factorial(k) for k in range(terms+1)])
    heat = 359*float(dim)+2*math.exp(-BETA)*np.dot(moments, weights)
    logK = math.log(2*n)-BETA+n*math.log(BETA)-math.lgamma(n+1)-2*L*math.log(22)
    tail = 66*b*math.exp(BETA)*BETA**len(coeff)/math.factorial(len(coeff))
    return dict(heat=heat, feedback=-3*active*math.log1p(-z*p*p), dim=dim,
                moments=moments, scaled=scaled.sum(), coeff=coeff, tail=tail, logK=logK)


def phase_exact():
    """Enclose the first differing heat moment by rational operations.
    Work in the original G-metric. t=sqrt(p); v=sqrt(2840).
    No inference from a floating point test of non-vanishing.
    """
    import sympy as sp
    from fractions import Fraction as F
    I = sp.eye(3)
    D = sp.diag(24, 22, 20)
    H = sp.diag(9, 11, 13)
    A = sp.Matrix([[0, 11, 13], [9, 0, 13], [9, 11, 0]])
    K = D*A-A*D
    C = sp.diag(sp.Rational(11, 13), sp.Rational(11, 12), 1)
    old = sp.Matrix([0, 1, 2])
    Q = old*old.T*H/63
    R = -K*K/2840-Q
    neutral = I-Q-R
    t, v = sp.symbols("t v", real=True)
    gold = t*t
    G = neutral+t*(I-neutral)+gold*v*K/2840
    def adj(U):
        return H.inv()*U.H*H
    def red(poly):
        return sp.reduced(poly, [t**4+t**2-1, v**2-2840], t, v)[1]
    need((adj(G)*G-I).applyfunc(red) == sp.zeros(3), "exact G-metric golden port")
    # Each input interval has rational endpoints and positive coordinates.
    den = 10**26
    lo, hi = 0, den
    while hi-lo > 1:
        b = (lo+hi)//2
        if b**4+b*b*den**2 < den**4:
            lo = b
        else:
            hi = b
    sq = math.isqrt(2840*den**2)
    T, V = (F(lo, den), F(hi, den)), (F(sq, den), F(sq+1, den))
    def enclose(expr):
        entries = sp.Poly(red(expr), t, v, domain=sp.QQ).terms()
        bounds = []
        for k in (0, 1):
            value = F(0)
            for (i, j), a0 in entries:
                e = k if a0 >= 0 else 1-k
                value += F(int(a0.p), int(a0.q))*T[e]**i*V[e]**j
            bounds.append(value)
        return bounds
    def back(pair, gate):
        x, d = pair
        y = gold*x+(1-gold)*sp.diag(*list(d))
        u = d+(1-gold)*(H-I).inv()*(x.diagonal().T-d)
        return C*adj(gate)*y*gate*C, C*C*u
    results = {}
    for mode in ("axis", "order"):
        for alt in (False, True):
            proj = R+neutral if alt else R
            total = sp.zeros(3, 1)
            for root in (sp.I, -sp.I, 1, -1):
                X = I+(root-1)*proj
                Y = adj(X) if mode == "axis" else I
                pair = C*(adj(Y)*C*Y-adj(X)*C*X)*C, sp.zeros(3, 1)
                if mode == "axis":
                    pair = back(pair, I)
                pair = back(pair, X)
                x, d = back(pair, G)
                total += C.inv()*(x.diagonal().T+(H-I)*d)/4
            if not alt:
                # Test the coefficient in the actual residue ring. The
                # conjugates used here have a^4+a^2=1 and v^2=2840.
                a0 = (24 if mode == "axis" else 7)
                need((a0**4+a0**2-1) % 31 == 0 and (9**2-2840) % 31 == 0,
                     "well-defined reduction")
                def residue(expr):
                    terms = sp.Poly(red(expr), t, v, domain=sp.QQ).terms()
                    return sum(int(c0.p)*pow(int(c0.q), -1, 31)*a0**i*9**j
                               for (i, j), c0 in terms) % 31
                row = [residue(item) for item in total]
                need(row == ([19, 0, 20] if mode == "axis" else [28, 0, 21]),
                     "algebraic first moment modulo the archive dimension")
                need((22*pow(26, -1, 31))**2 % 31 == 2, "five actual residues")
                need(all((row[0]*pow(2, m, 31)+row[2]) % 31 for m in range(5)),
                     "the root coefficient is a unit for every prefix")
                print("phase residue 31, mode, a,v, coefficients", mode, a0, 9, *row)
            bounds = [enclose(a0) for a0 in total]
            need(all(b-a0 < F(1, 10**18) for a0, b in bounds), "rational enclosure")
            for k in range(1, 13):
                limits = [sum(h[e]*q**(2*k) for h, q in zip(bounds, (F(11, 13), F(11, 12), 1)))
                          for e in (0, 1)]
                need(limits[0] > F(1, 40000) or limits[1] < -F(1, 40000),
                     "the first heat moment sees the registered variation")
            tail = sum(max(abs(x), abs(y))*q**26 for (x, y), q in
                       zip(bounds[:2], (F(11, 13), F(11, 12))))
            x, y = bounds[2]
            need(x-tail > F(1, 1000) or y+tail < -F(1, 1000), "uniform nonzero moment after k=12")
            out = np.array([float(x) for x, _ in bounds])
            results[mode, alt] = out
            print("phase exact moment, mode/extend, three coefficients", mode, alt,
                  *(float(x) for x in out))
    return results


def phase_signed(mode, L, N, alt=False, y=0., terms=23, gold_record=False):
    """All eight regular names and both columns of the pointer. Real
    irreducible blocks enter with multiplicity two, including the trivial one.
    """
    blocks = []
    for phase in (np.eye(1), -np.eye(1), np.array([[0., -1.], [1., 0.]])):
        for flip in (-1, 1):
            data = phase_port_schur(L, N, phase_schedule(mode, phase, flip, alt), y, terms, gold_record)
            blocks.append(data)
    full = {f: 2*sum(t[f] for t in blocks) for f in
            ("heat", "feedback", "dim", "moments", "coeff", "scaled", "tail")}
    full["logK"] = blocks[0]["logK"]
    need(359*full["dim"] <= full["heat"] <= 425*full["dim"], "all thermal directions")
    return full


def phase_literal():
    """Check the time-dependent change of frame at every actual tick.
    Work in the original regular basis before the sector reduction.
    """
    def lift(M):
        return np.block([[np.maximum(M, 0), np.maximum(-M, 0)],
                         [np.maximum(-M, 0), np.maximum(M, 0)]])
    i, j = map(lift, spin_axes())
    C = i @ i
    q, r, R, neutral, G = phase_ports()
    P = (np.eye(8)-C)/2
    for alt in (False, True):
        B = R+neutral if alt else R
        X = np.eye(24)+kron(B, i-np.eye(8))
        g = kron(G, np.eye(8))
        blank = np.array([[1.], [0.]])
        pointer = np.eye(48)+kron(R, np.eye(8), np.eye(2)[::-1]-np.eye(2))
        inp = kron(q[:, None], P, blank)
        for label, J in (("axis", i), ("axis", j), ("order", j)):
            diag = label == "order"
            Y = kron(np.eye(3), J)
            word = [X]*4+[Y]*4 if diag else [X, Y, X, X, X, Y, Y, Y]
            off, on, _ = phase_schedule(label, i, 1, alt)
            control = not diag and np.array_equal(J, j)
            target = on if control else off
            frame = np.eye(24)
            for k, U in enumerate(word, 1):
                new = product(frame, Y.T) if U is Y else frame
                close(product(new, U, frame.T), target[k], "exact spin change at each of eight slots")
                frame = new
            close(frame, np.eye(24), "same final frame")
            inverse = [X, X, g, X, X]
            ops = [kron(u, np.eye(2)) for u in [g]+word+inverse]+[pointer]
            close(product(word_product(ops).T, word_product(ops)), np.eye(48), "all fifteen operations")
            out = product(word_product(ops), inp)
            close(product(out[1::2].T, out[1::2]), (4*p**3 if control else 0.)*P,
                  "registered sign at fixed timing in the all-blank branch")
            # The comparison is by sign, not a change of a history weight.
            if label == "axis":
                odd = np.vstack((np.eye(4), -np.eye(4)))/math.sqrt(2)
                E = kron(np.eye(3), odd)
                for A, D in zip(off, on):
                    close(abs(product(E.T, A, E)), abs(product(E.T, D, E)),
                          "same magnitudes on the spin paths in transported frames")
    print("phase: Q8, genuine ports q,r and all 15 ticks in the common frame")


def phase_port_action():
    exact = phase_exact()
    phase_literal()
    for mode in ("axis", "order"):
        for alt in (False, True):
            for k in (1, 11, 125):
                L = k+(4 if mode == "axis" else 3)
                N = k+15
                ans = phase_signed(mode, L, N, alt=alt)
                expected = exact[mode, alt].dot((22./np.array([26, 24, 22]))**(2*k))
                close(ans["coeff"][0]/16, expected, "sharp first moment in the full regular trace")
                need(ans["tail"] < 1.e-20, "uniform remainder for the scaled series")
                value = ans["scaled"]/16
                if k == 125:
                    need(abs(value-exact[mode, alt][2]) < .0005, "approach to the actual gain")
                    logg = (ans["logK"]+math.log(abs(value*16)/(BETA*ans["heat"])))/math.log(10)
                    print("phase 15 ticks, mode/extend, k,L,N, w0,S per spin, log10 |g|",
                          mode, alt, k, L, N, expected, value, logg)
                    if not alt:
                        print("phase 15 ticks full heat term, feedback, scaled tail",
                              math.log(ans["heat"])/BETA, ans["feedback"], ans["tail"])
                if k == 1 and not alt:
                    shifted = phase_signed(mode, L, N, y=.72)
                    close(ans["coeff"][:2*L], shifted["coeff"][:2*L],
                          "a second visit is needed for nonlinear response")
                    close(shifted["feedback"], ans["feedback"], "feedback on all histories")


def phase_observed_rows(derivs, out, marks, label):
    """Pull the two live order contrasts back before eliminating a single
    field row. The second complete tag is available on the unused branch.
    """
    f = 2*p**3*(a*p)/scene.old.L
    for n, kernel in enumerate(transfer_old_rows.kernels):
        terms = [np.einsum("gij,xgnij->xn", m, t) for m, t in zip(kernel, derivs)]
        tag = f*sum(terms)
        # Two terminal outputs of the same execution, not two evaluations
        # of the field. Their sum gives zero on each fixed inner outcome.
        outer = np.stack((tag, -tag))
        inner = outer.sum(axis=0)
        vote = p*p*outer[0]+p*outer[1]
        # The output and its complement have been retained. For the
        # unprepared block the dimension constants have zero derivative.
        residual = p*outer[1]+p*p*outer[0]
        controls = np.stack((tag-inner, tag-outer[1], tag-outer[0], vote+residual))
        add_arms(out[n, label], marks, label, controls)


def phase_rows(out, scale, gain, h, complete, solution, inspect):
    # Unit of the first differing trace coefficient of one actual clock.
    # All rank factors, including 16 detector directions, are divided out
    # once. No division by the exponentially small unscaled derivative.
    normalized = out/(16*scale*4*gain*h*h)
    common = normalized[:, :, 0].sum(axis=1)
    swapped = normalized[:, 0, 0]+normalized[:, 1, 1]
    close(common, complete, "signed 74 port rows at the actual common gain", 3.e-10)
    close(normalized[:, :, 1], 2*normalized[:, :, 0], "same task, second factor")
    close(normalized[:, :, 2], 0., "copying the visible bit erases the first source")
    parity = normalized[:, :, 3].sum(axis=1)/(-2*p**3)
    close(parity, complete, "one golden bit on all 74 rows for both old name codes", 3.e-10)
    # The same reported fields but a different cross-zone sign on
    # the nonprepared input of the second measure. Both last signs coincide.
    cuts = np.ones((3, 3))-2*np.eye(3)
    ratio = np.array([phase_pair_gain(m) for m in cuts[1:]])
    ratio *= 2/sum(ratio)
    pair = np.einsum("j,ijk->ik", ratio, normalized[:, :, 0])
    close(pair[0], pair[1], "same full limit on both sixteen-name choices", 3.e-10)
    if solution:
        need(min(np.linalg.norm(pair[:, :16], axis=1)) > .01, "physical frame detects both sign cuts")
        print("phase two actual M cells, limiting weights, 74 rows, frames", h, ratio,
              np.linalg.norm(pair[:, :16], axis=1))
    unequal = swapped/1.5
    close(unequal[0], unequal[1], "same unequal limit on both old name codes", 3.e-10)
    if solution:
        need(min(np.linalg.norm(unequal[:, :16], axis=1)) > .01,
             "mismatch survives on the frame rows of a true solution")
    if inspect or solution:
        print("phase all 74, parity error, equal error, unequal frame norm, solution", h,
              np.max(abs(parity-complete), axis=1),
              np.max(abs(common-complete), axis=1), np.linalg.norm(unequal[:, :16], axis=1),
              solution)


def phase_bump_state(loc, q):
    state, slopes = np.zeros(74), np.zeros((4,74))
    state[:16] = np.eye(4).ravel()
    u = 4*loc*(1-loc)
    b = np.prod(u)**12
    gradlog = 48*(1-2*loc)/u
    hess = b*(np.outer(gradlog, gradlog)-np.diag(96/u+gradlog**2/12))
    grad = b*gradlog
    eta = scene.eta
    def angular(w):
        lower = np.einsum("ai,b->iab", eta,w)-np.einsum("a,ib->iab",w,eta)
        i,j = np.triu_indices(4,1)
        return lower[:, i, j].ravel()
    for s, coef in enumerate(q):
        idx = slice(16+24*s,40+24*s)
        aux = slice(66+4*s,70+4*s)
        state[idx] = coef*angular(grad)
        slopes[:, idx] = coef*np.array([angular(row) for row in hess])
        state[64+s] = a*np.tanh(coef*b/4.)
        slopes[:,64+s] = coef*grad*(p-state[64+s]**2)/(4*a)
        state[aux] = 4*coef*(eta @ grad)
        slopes[:,aux] = 4*coef*product(hess,eta)
    return state, slopes, grad, hess


def phase_original_rows(x, dx):
    columns = [two_densities(x+1j*scene.tiny*e, dx).imag/scene.tiny for e in np.eye(74)]
    equations = np.array(columns).T.copy()
    for mu in range(4):
        point = x+1j*scene.tiny*dx[mu]
        base = two_densities(point, dx)
        for col in range(66):
            dv = dx.copy()
            dv[mu, col] += 1
            equations[:, col] -= (two_densities(point, dv)-base).imag/scene.tiny
    return equations


def phase_source_obstruction():
    # Compare the two equal-length spin histories with a compact
    # off-shell field test. No identification with those fields is assumed.
    from fractions import Fraction as F
    from math import factorial
    k = 12
    mass = F(16**k*factorial(2*k)**2, factorial(4*k+1))
    kinetic = F(16**k*k*k*factorial(2*k-2)**2, factorial(4*k-3)*(4*k-1))
    J = kinetic*mass**3
    need(F(30889, 100000) < 6*J < F(30890, 100000), "strict source lower bound")
    # Independent integration of all polynomial coefficients.
    coeff = [0]*k+[4**k*(-1)**l*math.comb(k, l) for l in range(k+1)]
    def diff(x):
        return [n*v for n, v in enumerate(x) if n]
    def integ(u, v):
        return sum(F(x*y, l+m+1) for l, x in enumerate(u) for m, y in enumerate(v))
    need(integ(coeff, coeff) == mass and integ(diff(coeff), diff(coeff)) == kinetic and
         integ(coeff, diff(diff(coeff))) == -kinetic, "no boundary contribution")
    print("phase necessary scalar and time-frame responses per amplitude", float(6*J), float(12*J))
    # Riemann sums on the target Euler coefficients. No synthetic readout.
    for N in (16,32,64,128,256,512):
        grid = [F(n,N) for n in range(1,N)]
        u = [4*r*(1-r) for r in grid]
        f = [r**k for r in u]
        df = [4*k*(1-2*r)*v**(k-1) for r,v in zip(grid,u)]
        d2 = [16*k*(k-1)*(1-2*r)**2*v**(k-2)-8*k*v**(k-1) for r,v in zip(grid,u)]
        m = sum(x*x for x in f)/N
        scalar = -6*m**3*sum(y*x for x,y in zip(f,d2))/N
        frame = 12*m**3*sum(x*x for x in df)/N
        need(scalar > F(3,10) and frame > F(6,10), "both target rows stay separated from zero")
        if N >= 32:
            need(abs(scalar-6*J)+abs(frame-12*J) < F(1,10**12), "integrated target estimates")
        if N in (16,128,256,512):
            print("phase integrated scalar and frame contrasts vs exact zero", N, float(scalar), float(frame))
    # Independently vary the original 74 variables BEFORE eliminating the
    # two affine connections and both matter multipliers.
    i,j = spin_axes()
    I = np.eye(4)
    for angle in (0., math.pi/6, math.pi/4, math.pi/2):
        X = math.cos(angle)*i+math.sin(angle)*j
        V = word_product([X,j,X,X,X,j,j,j])
        signal = (I+V)[:,0]
        close(signal, [1-math.cos(2*angle),0.,0.,math.sin(2*angle)], "relative orientation")
        close(2*(a*p)**4*product((V-I).T,V-I),8*p**6*math.cos(angle)**2*I, "sign detector")
        close(signal@signal, 4*math.sin(angle)**2, "coherent sum of two histories")
    strength = .02
    loc = np.array([.48,.42,.57,.55])
    frames = []
    for q in (np.array([1.,1.]),np.array([1.,-1.]),np.array([2.,0.])):
        weights = strength*q
        x,dx,grad,hess = phase_bump_state(loc, weights)
        rows = phase_original_rows(x,dx).sum(axis=0)
        g = scene.eta @ grad
        wanted = 1.5*(weights@weights)*(2*np.outer(grad,g)-np.eye(4)*(grad@g))
        close(rows[:16],wanted.ravel(),"independent coframe response")
        close(rows[16:64],0.,"both connections at their own equations")
        close(rows[66:],0.,"all eight auxiliary equations")
        physical = rows[64:66]*(p-x[64:66]**2)/(4*a)
        close(physical,3*weights*np.trace(product(scene.eta,hess)),"physical scalar response")
        frames.append(rows[:16])
    close(frames[0],frames[1],"a global field sign leaves the stress unchanged")
    close(2*frames[0],frames[2],"coherent interference changes the stress")
    print("phase affine 74, first frame entry for (1,1), (1,-1), (2,0)", *(x[0] for x in frames))


def phase_continuum():
    """Separate the original 74 continuum derivatives on the actual
    nontrivial solution. Do not assume that unequal weights change the field.
    """
    t = 1.21
    x = scene.field(t)[0]
    dx = scene.P[0, :, None]*scene.field(t+1j*scene.tiny).imag/scene.tiny
    equations = phase_original_rows(x, dx)
    close(equations.sum(axis=0), 0., "all 74 independent unweighted continuum equations", 2.e-12)
    close(equations[:, 16:], 0., "the remaining equations hold separately", 2.e-12)
    A = [4*p*13*i/((35-i)*(35-i-22*p)) for i in (9, 11)]
    weights = np.array([A[1], sum(A)])
    weights *= 2/sum(weights)
    for ratio in (np.ones(2), np.array([2/3, 4/3]), weights):
        actual = np.einsum("i,ij->j", ratio, equations)
        residual = 1/(3*t**2)-1.5*(ratio[0]+49*ratio[1])/(225*t**2)
        need((np.linalg.norm(actual[:16]) > 1.e-3) == (abs(residual) > .01),
             "changed Einstein equation on the same unscaled scalar fields")
        print("phase continuum coefficients, 00 proper time, raw frame norm",
              *(1.5*ratio), residual, np.linalg.norm(actual[:16]))


def phase_tags():
    """Use the very same outcomes of one presentation, with a full
    orthogonal completion. No model of the missing controls is asserted.
    """
    rng = np.random.default_rng(438)
    for typ in ("XXX", "ZZZ"):
        I = np.eye(16)
        actions = scene.matrix(typ)
        U = [I[:, actions[i, 1]] for i in range(4)]
        A, B = product(U[1], U[0]), product(U[0], U[1])
        d = 128
        old = np.diag((np.arange(d) < 16).astype(float))
        outer = np.diag((np.arange(d) < d//2).astype(float))
        inner = np.diag((np.arange(d) % (d//2) < d//4).astype(float))
        reject = np.eye(d)-outer
        blank = np.eye(d)-old
        matrices = []
        for angle in (.21, .76):
            v = np.vstack((math.cos(angle)*A, math.sin(angle)*B))
            zero = np.vstack((a*np.vstack((A, 0*I)), p*np.vstack((B, 0*I))))
            one = np.vstack((-p*v, a*v))
            taken = p*zero+p*p*one
            dropped = a*p*(one-zero)
            V = np.vstack((taken, dropped))
            close(product(V.T, inner, V), anchor*I, "constant inner answer on the actual work")
            close(product(V.T, V), I, "the two completed outcomes on the same old input")
            P = product(V.T, outer, V)
            extra = rng.normal(size=(d, d-16))
            Q, _ = np.linalg.qr(np.hstack((V, extra)))
            Q[:, :16] = V
            close(product(Q.T, Q), np.eye(d), "all unused columns remain")
            # Same field, same recorder, same genuine T on the two clocks.
            # Only the content of the entry certificate differs. Order is
            # old blank c, whole work. A zero c is exposed via the copy.
            full = kron(np.eye(2), Q)
            reset = kron(np.diag([1., 0.]), np.eye(d))
            verified = kron(np.diag([1., 0.]), old)
            cx = kron(np.eye(2), reject)+kron(np.eye(2)[::-1], outer)
            event = np.eye(2*d)-reset
            post = product(cx, full)
            tagged = product(post, verified)
            prior = product(post, reset)
            close(prior[:, :16], tagged[:, :16], "same live record given to the last comparison")
            gain = product(tagged.T, event, tagged)
            off = product(prior.T, event, prior)
            close(gain[:16, :16], P, "jointly certified input to the field")
            close(off[:16, :16], P, "a blank-only comparison reads the very same old signal")
            close(product(off, off), off, "all hidden rotations are stationary on the full trigger")
            close(np.trace(off), d/2, "every field has the same full spectrum at blank-only entry")
            close(np.trace(gain), np.trace(P), "the active trace changes at a joint certificate")
            agree, initial = phase_register(old, outer, Q, Q)
            close(initial[:16, :16], P, "no extra field operation for either record")
            close(np.trace(agree), p*p*d+p**3*(16+d/2-2*np.trace(P)),
                  "one golden bit on the entire field work")
            start = product(Q, old)
            end = product(Q, blank)
            projection = product(end, end.T)
            traces = []
            for index, (probe, factor) in enumerate(((inner, 1.), (reject, 2.), (outer, 0.))):
                close(np.trace(probe), np.trace(outer), "same width for every hidden question")
                Y = product(start.T, outer, start)+product(end.T, probe, end)
                close(Y[:16, :16], P, "all prepared amplitudes feed the very same detector")
                intercept = [d/2-16*anchor, d/2-16, d/2][index]
                close(np.trace(Y), intercept+factor*np.trace(P), "different whole work traces")
                traces.append(np.trace(Y))
                # All powers: the unprepared spectrum is exactly a
                # complementary copy, plus the compulsory zeros and ones.
                ready_vals = np.linalg.eigvalsh(P)
                second = [np.full(16, 1-anchor), ready_vals, 1-ready_vals][index]
                predicted = np.sort(np.r_[ready_vals, second, np.zeros(d//2-16),
                                          np.ones(d//2-16)])
                close(np.linalg.eigvalsh(Y), predicted, "exact whole spectrum of the unused block")
                # Independent variation on the hidden output, with fixed ready
                # branch. The commutator is a single allowed direction only
                # when controls on this block can genuinely be varied.
                k = product(projection, probe)-product(probe, projection)
                slope = product(k, probe)-product(probe, k)
                YY = product(end.T, probe, end)
                close(product(end.T, slope, end), 2*(YY-product(YY, YY)),
                      "one rotation detects every unfixed hidden angle")
                need(np.sum(k*k) > 1.e-4, "these unaligned examples are not free stationary points")
                aligned = product(Q, inner, Q.T)
                close(product(projection, aligned), product(aligned, projection),
                      "an independent stationary lift, including all unused states")
            matrices.append([np.trace(P)]+traces)
        change = np.diff(matrices, axis=0)[0]
        need(abs(change[0]) > .1, "sensitive prepared source")
        close(change/change[0], [1., 1., 2., 0.], "same signal, three unprepared couplings")
    print("phase same ready amplitudes, equal ranks, full trace slopes", *change)


def phase_port_dense():
    """An independent check with bare, ungauged, 33-vertex arrows.
    Shift out the equal prefix by an exact inverse difference before
    evaluating the logarithmic derivative of the root determinant.
    """
    sizes, c, u, t = transfer_scene()
    q, r, R, neutral, G = phase_ports()
    h = np.column_stack((np.full(33, a), p*t))
    kernel = product(h, h.T)
    rport = product(u, R, u.T)
    ident = np.eye(33)
    g = ident+product(u, G-np.eye(3), u.T)
    w = np.sqrt(c*sizes)
    B = np.outer(w, w)
    np.fill_diagonal(B, 0.)
    B = product(u, B, u.T)
    c = np.repeat(c, sizes)
    v = .22
    mu = .19
    # Original regular input decomposed into the odd real module and
    # each of the four even characters. No sector is erased.
    odd_i, odd_j = spin_axes()
    blocks = [(odd_i, odd_j)]+[(np.array([[x]]), np.array([[y]]))
                                    for x in (1., -1.) for y in (1., -1.)]
    for mode in ("axis", "order"):
        k = 1
        N, L = k+15, k+(4 if mode == "axis" else 3)
        expected = phase_signed(mode, L, N, y=mu, terms=30)
        slopes = 0.
        for i, j in blocks:
            b = len(i)
            I = np.eye(33*b)
            pre = kron(g, np.eye(b))
            x = I+kron(rport, i-np.eye(b))
            y, z0 = kron(ident, j), kron(ident, i)
            s = np.sqrt(np.repeat(c, b))
            spread = np.outer(s, s)
            K = np.repeat(np.repeat(kernel, b, axis=0), b, axis=1)
            lower = I-v*kron(B, np.eye(b))
            last = lower-v*I*spread
            def arrow(A, U):
                return spread*product(U.T, spread*K*A, U)
            for bit in (-1., 1.):
                reader = I+(bit-1)*kron(rport, np.eye(b))
                tail = [x, x, pre, x, x, reader]
                off = ([x]*4+[y]*4 if mode == "order" else [x, z0, x, x, x, z0, z0, z0])
                on = [x, y, x, x, x, y, y, y]
                raw = [[I, pre]+word+tail for word in (off, on)]
                inv = [np.linalg.inv(last)]*2
                # Before subtracting, change only the frame of the spin,
                # to compare unshifted returns above the first differing X.
                for step in range(N-1, L-2, -1):
                    pulls = [arrow(R0, seq[step]) for R0, seq in zip(inv, raw)]
                    D = [lower-v*v*P0 for P0 in pulls]
                    inv = [np.linalg.inv(T) for T in D]
                gauges = [z0, y] if mode == "axis" else [I, I]
                M = 22**2*(product(gauges[1].T, pulls[1], gauges[1])-
                           product(gauges[0].T, pulls[0], gauges[0]))
                for step in range(L-2, -1, -1):
                    if mode == "axis" and step == L-2:
                        # The preceding B also consumes a full slot.
                        A, F = [product(g0.T, t0, g0) for g0, t0 in zip(gauges, inv)]
                        U = I
                    else:
                        A, F = inv
                        U = raw[0][step]
                    M = 22**2*arrow(product(F, M, A), U)
                    D = [lower-v*v*arrow(t0, seq[step]) for t0, seq in zip(inv, raw)]
                    inv = [np.linalg.inv(T) for T in D]
                slopes += np.trace(product(np.linalg.inv((1-mu)*D[0]+mu*D[1]), M))
        power = np.polynomial.polynomial.polyval(v, expected["coeff"])
        close(slopes, power, "full ungauged port calculation against the series", 1.e-10)
        print("phase ungauged 33-vertex contraction, mode and scaled error", mode, abs(slopes-power))


def phase_spatial():
    """When vertical maps preserve the vertex, test the independent
    horizontal variations against the very same moving work columns.
    """
    rng = np.random.default_rng(449)
    def isometry(m, n):
        return np.linalg.qr(rng.normal(size=(m, n)))[0]
    def skew(d):
        A = rng.normal(size=(d, d))
        return A-A.T
    def transport(V, W):
        return product(W, V.T)-product(V, W.T)+product(V, W.T, V, V.T)
    dims = [2, 5, 11]
    size = 3*sum(dims)
    H = np.zeros((size, size))
    S, ds, dh = (np.zeros_like(H) for _ in range(3))
    whole = np.zeros_like(H)
    turns = [np.zeros((2, 2))]*3
    for n, d in enumerate(dims):
        start = sum(dims[:n])*3
        for i in range(3):
            cell = slice(start+i*d, start+(i+1)*d)
            whole[cell, cell] = turns[i]
            for j in range(i+1, 3):
                other = slice(start+j*d, start+(j+1)*d)
                U = isometry(d, d)
                H[cell, other] = U
                dh[cell, other] = product(turns[i], U)-product(U, turns[j])
        if n == 2:
            continue
        new = []
        for i in range(3):
            e = dims[n+1]
            other = slice(start+3*d+i*e, start+3*d+(i+1)*e)
            cell = slice(start+i*d, start+(i+1)*d)
            V = isometry(e, d)
            dV = product(skew(e), V)
            W = dV+product(V, turns[i])
            K = transport(V, W)
            close(K+K.T, 0., "skew lift of an isometry")
            close(product(K, V), W, "all old work and its complement")
            S[other, cell] = V
            ds[other, cell] = dV
            new.append(K)
        turns = new
    full = (S+S.T+H+H.T)/5
    close((ds+ds.T+dh+dh.T)/5, product(whole, full)-product(full, whole),
          "actual joint tangent is a commutator")
    t, U = np.linalg.eigh(full)
    exp = product(U*np.exp(BETA*t), U.T)
    work = np.sum(exp*(ds+ds.T))
    space = np.sum(exp*(dh+dh.T))
    need(abs(work) > 1.e-6, "fixed horizontal variation is real")
    close(work+space, 0., "no surviving vertical source at free stationarity")
    print("phase allowed horizontal variations, uncancelled and joint", work, work+space)


def phase_double():
    """Two actual detectors. A paid old-order recording precedes the
    scene device; it retains the eight names and both original c values.
    The old program has one fresh readiness bit, no padding and no postselection.
    """
    def lift(M):
        return np.block([[np.maximum(M, 0), np.maximum(-M, 0)],
                         [np.maximum(-M, 0), np.maximum(M, 0)]])
    i, j = map(lift, spin_axes())
    C = i @ i
    E, O = (np.eye(8)+C)/2, (np.eye(8)-C)/2
    P = np.diag([1., 0.])
    I, d = np.eye(32), 32
    ready = kron(P, np.eye(16))
    read = kron(np.eye(2), P, np.eye(8))
    X = I+kron(np.eye(2)-P, np.eye(2), i-np.eye(8))
    CNOT = toggle_at(32, 0, 1)
    g = kron(GOLD, np.eye(16))
    start = kron(GOLD[:, :1], I)
    flagX = kron(np.eye(2)[::-1], I)
    # In this wiring the ready value is the physical ZERO of the new
    # flag: a reversible copy of the old port. No negated extra bit.
    start = product(toggle_at(64, 1, 0), flagX, kron(GOLD, I), flagX, start)
    close(start, np.vstack((ready, I-ready)), "physical birth of the exact old-port predicate")
    live = kron(P, read)+kron(np.eye(2)-P, I-read)
    copy = kron(np.eye(2), read)
    full, shifted, casts, votes = [], [], [], []
    for s in (0, 1):
        Y = kron(np.eye(2), kron(P, [i, j][s])+kron(np.eye(2)-P, [j, i][s]))
        ops = [g, X, Y, X, X, X, Y, Y, Y, X, X, g, X, X, CNOT]
        W = word_product(ops)
        Z = product(kron(np.eye(2), W), start)
        close(product(Z.T, Z), I, "all old input columns kept on the same clock")
        q = (p**6, 1-p**6)
        coeff = (1., 1-p**6) if not s else (p**6, 0.)
        cut = product(Z[:, :16].T, live, Z[:, :16])
        expected = kron(P, q[0]*E+coeff[0]*O)+kron(np.eye(2)-P, q[1]*E+coeff[1]*O)
        close(cut, expected, "both real old answers change the same way")
        close(product(live, Z[:, :16]), product(copy, Z[:, :16]),
              "every prepared amplitude drives exactly the same second program")
        Yfull = product(Z.T, copy, Z)
        Ylive = product(Z.T, live, Z)
        full.append(np.linalg.eigvalsh(Yfull))
        shifted.append(np.linalg.eigvalsh(Ylive))
        casts.append(cut)
        verified, original = phase_register(ready, read, W, W)
        close(original[:16, :16], cut, "one bit retains the old prepared response")
        votes.append(np.trace(verified))
        close(shifted[s], np.repeat(np.linalg.eigvalsh(cut), 2), "exact doubling")
    close(casts[0]-casts[1], 4*p**3*kron(np.eye(2), O), "one coherent orientation on both groups")
    close(full[0], full[1], "the entire determinant including non-root cells is unchanged")
    close(np.sum(shifted[0]-shifted[1]), 64*p**3, "live device first moment")
    close(votes[0]-votes[1], -64*p**6, "exact two event mass on one fresh bit")
    phase_pair_book(casts)
    # Also test the two raw one-bit readiness events, allowing no
    # conditional alteration of the intervening work at all.
    for s in (0, 1):
        Y = kron(np.eye(2), kron(P, [i, j][s])+kron(np.eye(2)-P, [j, i][s]))
        W = word_product([g, X, Y, X, X, X, Y, Y, Y, X, X, g, X, X, CNOT])
        frozen, _ = phase_register(read, read, W, W)
        recorded, _ = phase_register(ready, read, W, W)
        close(frozen[:8, :8], recorded[:8, :8], "same two sharp comparisons on known inputs")
        close(np.linalg.eigvalsh(frozen), np.repeat([p*p, p], 16), "invariant blank, constant price")
    k = 5+len(ops)
    L, N = k+4, k+15
    data = phase_signed("axis", L, N)
    # The logarithmic mean-value formula is evaluated with the root
    # coefficient separated out. No direct subtraction of two large prices.
    slope = data["scaled"]
    err = 16*132*math.exp(BETA)*(BETA/22)**(2*L)*math.factorial(2*L-1)/math.factorial(4*L-1)
    need(slope+data["tail"]+err < 0, "axis sign separated in the charged device")
    log10 = (data["logK"]+math.log(abs(slope)*64*p**3/(BETA*d*data["heat"])))/math.log(10)
    print("phase double, k,L,N, old mass shift, live trace shift, log10 leading price gap",
          k, L, N, np.trace(casts[0]-casts[1]), np.sum(shifted[0]-shifted[1]), log10)
    # Second check: certify that the record bit was blank. This is the
    # same preparation on port=0,c=0, but now both port inputs are charged.
    # The actual joint trigger forbids EVERY unready confirmation.
    blank = product(flagX, kron(GOLD, I), flagX, kron(GOLD[:, :1], I))
    old_ready = product(toggle_at(64, 2, 0), blank)
    close(old_ready, np.vstack((read, I-read)), "old blank, retained readiness and both ports")
    acted = kron(P, read)
    price_anchors, old_views = [], []
    for s in (0, 1):
        Y = kron(np.eye(2), kron(P, [i, j][s])+kron(np.eye(2)-P, [j, i][s]))
        W = word_product([g, X, Y, X, X, X, Y, Y, Y, X, X, g, X, X, CNOT])
        F = product(kron(np.eye(2), W), old_ready)
        E0 = product(kron(np.eye(2), W), start)
        close(F[:, :8], E0[:, :8], "identical complete prepared columns, including failures")
        current = product(F.T, acted, F)
        close(product(current, current), current, "stationary projection on all incoming arms")
        close(product(acted, F), product(F, current), "no mixing with an unoccupied direction")
        close(current[:8, :8], casts[s][:8, :8], "the same known relative phase on the old names")
        price_anchors.append(np.linalg.eigvalsh(current))
        old_views.append(np.trace(product(E0.T, acted, E0)))
    close(price_anchors[0], price_anchors[1], "full stationary comparison is insensitive")
    close(old_views[0]-old_views[1], 32*p**3, "opposite decision for a port-ready certificate")
    print("phase charge both ports, actual ready response, entire stationary rank, port gap",
          np.trace(casts[0][:8, :8]-casts[1][:8, :8]), price_anchors[0].sum(),
          old_views[0]-old_views[1])
    # Continuous extension on the odd spin only. The sharp central-even
    # characters retain either fixed choice. It is not a new table primitive.
    odd = kron(np.eye(4), np.vstack((np.eye(4), -np.eye(4)))/math.sqrt(2))
    A, B = spin_axes()
    def turn(t):
        a1 = math.cos(t)*A+math.sin(t)*B
        a2 = math.sin(t)*A+math.cos(t)*B
        y = kron(np.eye(2), kron(P, a1)+kron(np.eye(2)-P, a2))
        x0, g0, c0 = [product(odd.T, u, odd) for u in (X, g, CNOT)]
        w = word_product([g0, x0, y, x0, x0, x0, y, y, y, x0, x0, g0, x0, x0, c0])
        tag = product(odd.T, read, odd)
        coeff = product(w[:, :8].T, tag, w[:, :8])
        close(coeff, kron(np.diag([1-4*p**3*math.sin(t)**2, 4*p**3*math.cos(t)**2]), np.eye(4)),
              "calibrated real quaternion axis on the two recorded groups")
        return coeff
    step = 1.e-5
    lo, hi = (turn(math.pi/4+v) for v in (-step, step))
    close(np.linalg.eigvalsh(lo), 1-np.linalg.eigvalsh(hi)[::-1], "exact reflection at the center")
    close((hi-lo)/(2*step), -4*p**3*np.eye(8), "both actual slopes are nonzero", 5.e-10)


def phase_born():
    """The first mixer creates the arm. A NEW independent golden vote
    precedes the reversible comparison. No separate readiness flag and
    no repetitions of the field calculation."""
    def lift(M):
        return np.block([[np.maximum(M, 0), np.maximum(-M, 0)],
                         [np.maximum(-M, 0), np.maximum(M, 0)]])
    i, j = map(lift, spin_axes())
    I = np.eye(8)
    C = i @ i
    odd = (I-C)/2
    even = I-odd
    g = kron(GOLD, I)
    X = np.eye(16)+kron(np.diag([0., 1.]), i-I)
    # Incoming arm in the first coordinate. The vote will become the most
    # significant bit; the actual old port controls its flip.
    vote = kron(GOLD[:, :1], np.eye(16))
    CX = toggle_at(32, 1, 0)
    T = np.diag([0.]*16+[1.]*16)
    cuts = []
    for s, b in enumerate((i, j)):
        Y = kron(np.eye(2), b)
        old = [g[:, :8], X, Y, X, X, X, Y, Y, Y, X, X, g, X, X]
        history = old+[vote, CX]
        active = word_product(old)
        close(product(active[8:].T, active[8:]), 4*p**3*(even+s*odd),
              "physical arm born in the first slot, no old arm to trace out")
        full = word_product(history)
        current = product(full.T, T, full)
        close(current, p*p*I+4*p**6*(even+s*odd),
              "the fresh vote changes the initial signal but leaves it visible")
        cuts.append(current)
        # On every higher level the compressed spectra agree, even when
        # some names on these levels were never prepared.
        for cut in range(1, len(history)):
            W = word_product(history[cut:])
            upper = np.linalg.eigvalsh(product(W.T, T, W))
            chosen = (np.repeat([p*p, p], 8) if cut < len(history)-1
                      else np.repeat([0., 1.], 16))
            close(upper, chosen, "proper level before either birth")
    delta = np.trace(cuts[1]-cuts[0])
    close(delta, 16*p**6, "real charged initial trace")
    need(16*18**6 % 31 == 8, "nonzero residue on all initial names")
    k = len(history)
    L, N = k+4, k+15
    new = phase_signed("axis", L, N, gold_record=True)
    old = phase_signed("axis", L, N)
    close(new["coeff"][0], p**3*old["coeff"][0], "first complete moment under two births")
    expected = 16*(1+2*sum(31**n for n in range(1, 15))+4*sum(31**n for n in range(15, N+1)))
    need(new["dim"] == expected, "all paid directions at each genuine birth")
    need(new["scaled"]+new["tail"] < 0, "nonzero response without resetting the vote")
    gap = (new["logK"]+math.log(abs(new["scaled"])*16*p**3/(BETA*8*new["heat"])))/math.log(10)
    print("phase born arm and vote, k,L,N, trace gap, w0,S, log10 leading price difference",
          k, L, N, delta, new["coeff"][0]/16, new["scaled"]/16, gap)


def phase_register(P, final, W0, W1):
    """One actual fresh golden bit. Flip at the old input event and
    at the output event. The middle work preserves both bit values
    but may act differently on every complementary input."""
    I = np.eye(len(P))
    birth = kron(GOLD[:, :1], I)
    def flip(D):
        return kron(np.eye(2), I-D)+kron(np.eye(2)[::-1], D)
    middle = np.block([[W0, 0*I], [0*I, W1]])
    stated = kron(np.eye(2), final)
    check = kron(np.diag([0., 1.]), I)
    F = product(flip(final), middle, flip(P), birth)
    close(product(F.T, F), I, "both sharp events, no blank supplied or reset")
    Y = product(F.T, check, F)
    Q0 = product(W0.T, final, W0)
    Q1 = product(W1.T, final, W1)
    old = product(P, F.T, stated, F, P)
    C0, C1 = product(P, Q0, P), product(P, Q1, P)
    close(old, p*p*C0+p*C1, "old response on prepared names")
    close(product(P, Y, P), p*p*C0+p*(P-C1), "vote on the same prepared names")
    close(np.trace(Y), p*p*len(P)+p**3*np.trace(P+final-C0-C1),
          "charged statistic includes arbitrary conditional work")
    recovered = .5*((1/(p*p)+1/p)*old+(1/(p*p)-1/p)*(product(P, Y, P)-p*P))
    close(recovered, C0+C1, "the two accessible reports fix the full trace")
    if np.array_equal(W0, W1):
        close(Y, p*p*I+p**3*product(P-Q0, P-Q0), "square of the two transported events")
    return Y, old


def phase_parity():
    rng = np.random.default_rng(481)
    for d, r, b in ((8, 2, 4), (11, 4, 5), (6, 3, 3), (6, 5, 2)):
        I = np.eye(d)
        P = np.diag((np.arange(d) < r).astype(float))
        end = np.diag((np.arange(d) < b).astype(float))
        W = np.linalg.qr(rng.normal(size=(d, d)))[0]
        # Independent completion, exactly the same prepared columns.
        V = W.copy()
        V[:, r:] = product(V[:, r:], np.linalg.qr(rng.normal(size=(d-r, d-r)))[0])
        Y, old = phase_register(P, end, W, W)
        Y2, old2 = phase_register(P, end, W, V)
        close(old2, old, "same response")
        close(Y2[:r, :r], Y[:r, :r], "same prepared vote")
        close(np.trace(Y2), np.trace(Y), "feedback on unused names cannot erase this coefficient")
        if d == 8:
            need(np.linalg.norm(Y-Y2) > .05, "feedback on unused names changes higher terms")
            need(abs(np.trace(Y@Y)-np.trace(Y2@Y2)) > .01, "higher moments still matter")
        e = np.linalg.eigvalsh(old[:r, :r])
        # Include dimension corrections even when a formal multiplicity is negative.
        for power in (1, 2, 7, 17):
            close(np.trace(np.linalg.matrix_power(Y, power)),
                  2*sum((p-p**3*e)**power)+(b-r)*p**power+(d-b-r)*p**(2*power),
                  "two copies of each actual eigenvalue")
    def rot(t):
        u, v = math.sqrt(t), math.sqrt(1-t)
        return np.array([[u, -v], [v, u]])
    P = np.diag([1., 0.])
    R = []
    for t in (-.08, .08):
        Y, old = phase_register(P, P, rot(.5+t/(p*p)), rot(.5+t/p))
        R.append([Y[0, 0], old[0, 0], np.trace(Y)])
    vote, report, mass = np.diff(R, axis=0)[0]
    close(vote, 0., "one calibrated vote does not suffice")
    need(abs(report) > .1 and abs(mass) > .1, "one vote alone fails to fix the source")
    print("phase two reports on one bit, vote held fixed, old and full trace changes", report, mass)


def phase_pair_gain(mask):
    values = np.array([9., 11.])
    return float(np.sum(2*p*13*values*(1-mask[:2]*mask[2]) /
                        ((35-values)*(35-values-22*p))))


def phase_pair(L, N, first, last, birth=False, terms=26, read=False):
    """Two registered events in the actual M cells. Calculate all cells
    of the zeroth-alignment heat and the scaled term linear in the
    FINAL contact, including arbitrary numbers of intermediate returns.
    One optional previous birth has exactly the first event as its image.
    """
    need(2 <= L <= N, "two distinct real contacts")
    sizes = np.array([9, 11, 13])
    c = 1./(35-sizes)
    B = np.sqrt(np.outer(c*sizes, c*sizes))
    np.fill_diagonal(B, 0.)
    C = np.vstack((np.outer(c, c), c*c))
    I = np.vstack((np.eye(3), np.ones(3)))
    base = np.zeros((terms+1, 4, 3))
    base[0] = I
    base[1, :3] = -B
    ix = np.arange(3)
    def pull(X, mask=None):
        Y = p*X
        Y[:, ix, ix] += p*p*X[:, 3, :]
        Y[:, 3, :] = X[:, 3, :]+p*p/(sizes-1)*(X[:, ix, ix]-X[:, 3, :])
        if mask is not None:
            Y[:, :3] *= np.outer(mask, mask)
        return Y
    def dot(X, Y):
        return np.vstack((np.einsum("tij,tjk->ik", X[:, :3], Y[:, :3]),
                          np.sum(X[:, 3]*Y[:, 3], axis=0)))
    def times(X, Y):
        return np.array([dot(X[:j+1], Y[j::-1]) for j in range(terms+1)])
    def tr(X):
        return X[:, ix, ix].sum(axis=1)+np.sum(X[:, 3]*(sizes-1), axis=1)
    def inv(D):
        R = np.zeros_like(D)
        R[0] = I
        for j in range(1, terms+1):
            R[j] = -dot(D[1:j+1], R[j-1::-1])
        return R
    def down(X, mask=None):
        D = base.copy()
        D[2:] -= C*pull(X[:-2], mask)
        return D
    moments = np.zeros(terms+1)
    offset = int(birth)
    need(not read or N >= L+10, "both physical readouts have real slots")
    def width(j):
        return 2*2**(int(read and j >= L+1)+int(read and j >= L+6))
    def add(D, X, count):
        moments[:] -= float(count)*tr(times(X, D*np.arange(terms+1)[:, None, None]))
    D = base.copy()
    D[1] -= I*c
    for j in range(N, L-1, -1):
        X = inv(D)
        add(D, X, width(j)*31**(j+offset))
        D = down(X)
    D0, D1 = D, down(X, last)
    M = np.zeros_like(D0)
    M[:-1] = 22**2*C*(pull(X[1:])-pull(X[1:], last))
    for j in range(L-1, 0, -1):
        X, Z = inv(D0), inv(D1)
        add(D0, X, 31**(j+offset))
        add(D1, Z, 31**(j+offset))
        T = times(times(Z, M), X)
        if j > 1:
            M = 22**2*C*pull(T)
            D0, D1 = down(X), down(Z)
    # Both contacts are on one and the same square work. At c=0
    # the final event is on the complement of the first one.
    plain, entry, actual = down(X), down(X, first), down(Z)
    R0, R1 = inv(plain), inv(entry)
    add(entry, R1, 31**offset)
    add(actual, inv(actual), 31**offset)
    M0, M1 = (22**2*C*pull(T, cut) for cut in (None, first))
    series = tr(times(R0, M0-M1)+times(R0-R1, M1))
    if birth:
        prior = down(R1)
        old = inv(prior)
        add(prior, old, 1)
        series[2:] -= tr(times(old, C*pull(times(times(R1, M1), R1))))[:-2]/31
    total = offset+sum(width(j)*31**(j+offset) for j in range(N+1))
    active = total-width(N)*31**(N+offset)
    moments[0] = 33*float(total)
    n = 2*L+2
    coeff = series[1:-1]
    close(series[0], 0., "no horizontal edge in an odd closed path at this order")
    P = (1-np.outer(first, first))*(1-np.outer(last, last))
    initial = np.sum(P*B*B*(p*22**2*np.outer(c, c))**L)
    close(coeff[0]/(initial or 1.), float(initial > 0), "one horizontal at each contact")
    if not birth:
        need(np.min(coeff) >= -2.e-11, "all linear coefficients have the same sign")
    scaled = coeff.copy()
    for j in range(1, len(coeff)):
        scaled[j:] *= BETA/(n+j-1)
    K = len(coeff)
    tail = 528*L*math.exp(BETA)*BETA**K/math.factorial(K+1)
    limit = phase_pair_gain(last)*(phase_pair_gain(first)/13-offset/(31*22**2))
    logK = math.log(2*n)-BETA+n*math.log(BETA)-math.lgamma(n+1)-2*L*math.log(22)
    weights = np.array([BETA**j/math.factorial(j) for j in range(terms+1)])
    heat = 359*float(total)+2*math.exp(-BETA)*np.dot(moments, weights)
    need(359*total <= heat <= 425*total, "entire paid tower")
    return dict(heat=heat, feedback=-3*active*math.log1p(-z*p*p), dim=total,
                moments=moments, first=initial, coeff=coeff, scaled=scaled.sum(),
                reduced=scaled.sum()*n*(n+1)/BETA**2, limit=limit, logK=logK,
                tail=tail, ratio=31**offset)


def phase_pair_dense():
    """Independent determinant and derivative on the 33 original
    vertices. No reversal, reset or synthetic terminal coupling.
    The polarizations are complex-step parameters of REAL matrices.
    """
    sizes, c, u, t = transfer_scene()
    w = np.sqrt(c*sizes)
    B = np.outer(w, w)
    np.fill_diagonal(B, 0.)
    B = product(u, B, u.T)
    cs = np.repeat(c, sizes)
    g = np.column_stack((np.full(33, a), p*t))
    plain = np.einsum("xa,ij->xaij", g, np.eye(2))
    alt = g.copy()
    alt[:, 1:] *= -1
    v, L, N = .31, 2, 3
    def direct(mask, final, overlap, born, reverse=True):
        # At overlap zero the projection is on the second direction.
        # The old projection selects the first.
        R = np.diag([1., 0.])
        U = np.array([[np.sqrt(overlap), np.sqrt(1-overlap)],
                      [-np.sqrt(1-overlap), np.sqrt(overlap)]])
        def stroke(sel, cut):
            hh = (alt if reverse else g)*np.repeat(cut, sizes)[:, None]
            return plain+np.einsum("xa,ij->xaij", hh-g, sel)
        left = stroke(R, mask)
        right = stroke(R, final)
        right = np.einsum("xaij,jk->xaik", right, U)
        steps = ([plain[:, :, :, :1]] if born else [])+[left, right, plain]
        D = np.eye(66)-v*kron(B+np.diag(cs), np.eye(2))
        val, lower = 0., 0.
        for j in range(len(steps), 0, -1):
            value = np.log(det(D))
            val += 31**j*value
            if j == int(born):
                lower += 31**j*value
            F = steps[j-1]
            dim = F.shape[-1]
            X = np.linalg.inv(D).reshape(33, 2, 33, 2)
            T = np.einsum("xabi,xbyc,yacj->xiyj", F, X, F, optimize=True)
            T *= cs[:, None, None, None]*cs[None, None, :, None]
            D = np.eye(33*dim)-v*kron(B, np.eye(dim))-v*v*T.reshape(33*dim, 33*dim)
        root = np.log(det(D))
        return val+root, (lower+root)/(31**int(born))
    first = np.array([1., -1., 1.])
    last = np.array([-1., 1., 1.])
    for birth in (False, True):
        data = phase_pair(L, N, first, last, birth, terms=41)
        result, _ = direct(first, last, 0., birth)
        estimate = -math.fsum(x*v**j/j for j, x in enumerate(data["moments"]) if j)
        close(result, estimate, "entire double registration determinant at zero", 1.e-7)
        linear = np.polynomial.polynomial.polyval(v, data["coeff"])
        for rev in (False, True):
            _, pivot = direct(first, last, .37+1.e-19j, birth, rev)
            through = -pivot.imag/1.e-19*22**(2*L)/v**(2*L+2)
            close(through, linear, "full two-contact derivative vs the first term", 4.e-6)
            need(through > 0, "the actual old contact sees the new sign")
        print("phase pair 33 vertices, previous birth, linear and actual response",
              birth, linear, through, through-linear)
    # With a pure local sign on the first new cell, the price on one
    # principal plane is invariant under c -> 1-c, including a scene mark
    # at the output. A first derivative away from the center may persist.
    z0 = direct(np.ones(3), last, .24, False)[1]
    z1 = direct(np.ones(3), last, .76, False)[1]
    close(z0, z1, "swap both old inputs and invert exactly one archive sign", 1.e-13)
    actual = direct(np.ones(3), last, .5+1.e-19j, False)[1]
    close(actual.imag/1.e-19, 0., "symmetry at the center")
    for y in (.15, .65):
        projected = direct(first, np.ones(3), y+1.e-19j, False)[1]
        close(projected.imag/1.e-19, 0., "no sign in the final cross-zone product")


def phase_pair_test():
    cuts = np.ones((4, 3))
    cuts[1:] -= 2*np.eye(3)
    sizes, c, u, t = transfer_scene()
    # A single initial state with support in all three zones. Trace
    # out the ONLY cell and separately study coherent reading of two cells.
    q = np.ones(33)/math.sqrt(33)
    ordinary = np.column_stack((np.full(33, a), p*t))
    standard = product(q[:, None]*ordinary, (q[:, None]*ordinary).T)
    pointer = ordinary.copy()
    pointer[:, 1:] *= -1
    for i, cut in enumerate(cuts):
        h = np.repeat(cut, sizes)[:, None]*pointer
        close(h*h, ordinary*ordinary, "all single-history probabilities fixed")
        on_scene = product(q[:, None]*h, (q[:, None]*h).T)
        projection = np.dot(np.repeat(cut, sizes), q)/np.sqrt(33)
        close(np.einsum("i,ij,j", q, on_scene, q), p*projection**2, "calibration of the same incoming question")
        need((np.linalg.norm(on_scene-standard) > .1) == (i != 0),
             "scene only distinguishes a nontrivial sign")
        for b, v in enumerate((ordinary, h)):
            both = np.einsum("xi,xj->xij", v, ordinary)
            both[:, 0, 0] = 0.
            both[:, 1:, 1:] = 0.
            close(both, (-1)**b*both.transpose(0, 2, 1), "the answer from two records alone")
            close(np.sum(both**2, axis=(1, 2)), 2*p**3, "same reading at every vertex")
        for j, other in enumerate(cuts):
            data = phase_pair(2, 3, cut, other)
            if i*j:
                need(data["scaled"] >= data["first"] > .29,
                     "every pair of cuts shares a changed edge")
                need(math.exp(phase_error(2))*265/264 < 1.e-6*data["first"],
                     "all repeated contributions are separated")
            else:
                close(data["coeff"], 0., "one missing signature kills the linear term")
    for first, last in ((cuts[1], cuts[2]), (cuts[2], cuts[2]), (cuts[3], cuts[3])):
        for L in (17, 125):
            for prior in (False, True):
                data = phase_pair(L, L, first, last, prior)
                need(data["scaled"] > data["tail"]+math.exp(phase_error(L))*(2000 if prior else 265)/264,
                     "resolved full source on the true clock")
                if L == 125:
                    close(data["coeff"][2], data["limit"], "limiting product from both ends",
                          2.e-8)
                    need(abs(data["reduced"]/data["limit"]-1) < .025, "two independent end factors")
                log10 = (data["logK"]+math.log(data["ratio"]*data["scaled"] /
                                                (BETA*data["heat"])))/math.log(10)
                print("phase pair cuts, L, initial birth, scaled slope, reduced, limit, log10 gain",
                      first.astype(int).tolist(), last.astype(int).tolist(), L, prior, data["scaled"], data["reduced"],
                      data["limit"], log10)
    # A true prior birth is not a fresh choice of zero point. Even
    # when the initial scene read has no contrast, the previous image
    # supplies a smaller coefficient with a specific opposite sign.
    chamber = phase_pair(125, 125, cuts[0], cuts[2], True)
    need(chamber["scaled"] < -chamber["tail"], "the physical past can supply the whole gain")
    close(chamber["coeff"][2], chamber["limit"], "previous image limit", 1.e-9)
    print("phase true previous image, first scene neutral, scaled, reduced, limit",
          chamber["scaled"], chamber["reduced"], chamber["limit"])
    phase_pair_dense()


def phase_pair_book(casts):
    # Actual input P=unready port; actual output Q=nonzero vote.
    # Complementing BOTH projections preserves the variable trace.
    allc = [np.linalg.eigvalsh(x) for x in casts]
    close(allc[0], 1-allc[1][::-1], "one-sign-cell symmetry of the two 15-slot words")
    close(np.sum(allc[0]-allc[1]), 32*p**3, "same full trace shift after two complements")
    # The two signs never reveal a status through their magnitudes.
    # Physical confirmation is via the two 5-action records of (422v).
    acceptance = 2*p**3*4*p**3
    close(acceptance+2*p**3*p**6+(1-2*p**3), 1., "both classes of failure charged")
    mark = np.array([1., -1., 1.])
    data = phase_pair(17, 27, mark, mark, read=True)
    blind = phase_pair(17, 27, np.ones(3), mark, read=True)
    close(blind["scaled"], 0., "no linear charged term from the accessible archive sign")
    count = 32*sum(31**j*2**(int(j>=18)+int(j>=23)) for j in range(28))
    need(16*data["dim"] == count, "every direction of both new records in the heat")
    need(data["scaled"] > data["tail"]+math.exp(phase_error(17))*265/264,
         "the field response cannot vanish at the true length")
    log10 = (data["logK"]+math.log(data["scaled"]*32*p**3/(BETA*16*data["heat"])))/math.log(10)
    print("phase pair 15 old actions, 2 contacts, 10 readouts, verification, slope, log10 gap",
          acceptance, data["scaled"], log10)


def phase_eight(amps, sectors):
    """The FIRST M replaces the old port. Both programs literally
    use the same X four times and the same conditional Y four times.
    Each one reads the two recorded histories; no pre-existing flag."""
    from fractions import Fraction as F
    eye = np.eye(4)
    i, j = spin_axes()
    programs = ["XXXXYYYY", "XYXXXYYY"]
    for step in (i, j):
        # Replacing i by j removes the spin contrast. The second experiment
        # detects the different locations of Y even in that control.
        noncommuting = not np.array_equal(step, j)
        for code, program in enumerate(programs):
            for orient in (1, -1):
                cols = []
                for pos, amp in enumerate(amps):
                    r = pos//2
                    generator = orient*j if r else eye
                    seq = [step if t == "X" else generator for t in program]
                    need(program[0] == "X", "M1 has to exist before the first Y")
                    op = word_product(seq)
                    close(op, (-1)**(code*r*noncommuting)*eye, "the exact chronological output")
                    cols.append(amp*op)
                vectors = np.array(cols)
                gram = np.einsum("sij,tik->stjk", vectors, vectors)
                close(np.einsum("ssij->sij", gram),
                      np.array([p**2,p**3,p**3,p**4])[:, None, None]*eye,
                      "two arms have identical mass even with each other")
                close(gram[1, 2], (-1)**(code*noncommuting)*p**3*eye,
                      "only the relative sign of the two histories changes")
                probs = [1-8*p**6, 8*p**6*(1-code*noncommuting), 8*p**6*code*noncommuting, 0.]
                for projector, expected in zip(sectors, probs):
                    out = np.einsum("st,tij->sij", projector, vectors)
                    close(np.einsum("sij,sik->jk", out, out), expected*eye,
                          "read both physical five-operation flags")
    # The full left regular carrier. Keep the even sector; at the
    # sharp identity the odd contribution has mass exactly 1/2.
    def reg(U):
        a0, a1 = np.maximum(U, 0), np.maximum(-U, 0)
        return np.block([[a0, a1], [a1, a0]]).astype(int)
    X, Y = reg(i), reg(j)
    ident = np.eye(8, dtype=int)
    C = X @ X
    odd = (ident-C)/2.
    swap = np.eye(4)[[0, 2, 1, 3]]
    one = np.diag([0., 1., 1., 0.])
    def issue(V):
        D = np.kron(eye-one, ident)+np.kron(swap @ one, V)
        unit = np.eye(32)
        ctl = np.block([[unit, unit*0], [unit*0, D]])
        flip = np.kron(np.eye(2)[::-1], unit)
        action = word_product([kron(GOLD[:, :1], unit), ctl, flip, kron(GOLD, unit), flip])
        close(action[32:], a*p*(D-unit), "check the five physical operations of the reader")
        return action[:32], action[32:]
    answers = [product(V, U) for U in issue(ident) for V in issue(C)]
    for code, program in enumerate(programs):
        for orient in (ident, C):
            seq = [X if letter == "X" else orient @ Y for letter in program]
            direct = word_product(seq)
            need(np.array_equal(direct, (ident, C)[code]), "central involution on regular names")
            state = np.concatenate([amp*(ident if pos < 2 else direct)
                                    for pos, amp in enumerate(amps)])
            # No access to the old name: the minus confirmation alone
            # is still a strict operational test on every sharp input.
            minus = product(np.kron(sectors[2], ident), state)
            close(product(minus.T, minus), 8*code*p**6*odd, "two M alone, even modes included")
            expected = [ident-8*p**6*odd, 8*(1-code)*p**6*odd, 8*code*p**6*odd, 0.]
            for gate, effect in zip(answers, expected):
                out = product(gate, state)
                close(product(out.T, out), effect, "unambiguous two-sided regular reading")
    close(odd.diagonal(), .5*np.ones(8), "every sharp old name")
    print("phase regular eight, unambiguous mass on each sharp name", 4*p**6)
    d = [4*2**(int(k >= 9)+int(k >= 14)) for k in range(19)]
    data = transfer_schur(8, 18, 0., terms=30, same=True, widths=d)
    total = sum(31**k*width for k, width in enumerate(d))
    need(data["dimension"] == total, "all states from the first M down to both flags")
    print("phase literal eight with M1, contrast, heat, feedback", 8*p**6,
          math.log(data["Z"])/BETA, -3*(total-d[-1]*31**18)*math.log1p(-z*p*p))
    sizes, c, _, t = transfer_scene()
    # The quartic contribution as a complete sum of oriented vertex pairs.
    h = np.column_stack((np.full(33, a), p*t))
    mask = np.array([1., -1., 1.])
    names = np.repeat(np.arange(3), sizes)
    scene_sign = mask[names]
    # Current vertex vs. archived zone. Check each prefix on each input
    # spin column before even considering a price or a scalar output.
    archive = np.repeat(mask, sizes-1)
    close(t*archive[None, :], t*scene_sign[:, None], "natural archive of every vertex")
    for step in (i, j):
        for program in programs:
            old = np.einsum("xa,ij->xaij", h, eye)
            current = old.copy()
            for letter in program:
                if letter == "Y":
                    old[:, 1:] = np.einsum("ik,xakj,a->xaij", j, old[:, 1:], archive)
                    current[:, 1:] = np.einsum("ik,xakj,x->xaij", j, current[:, 1:], scene_sign)
                else:
                    old = np.einsum("ik,xakj->xaij", step, old)
                    current = np.einsum("ik,xakj->xaij", step, current)
                close(old, current, "every prefix, including the superposition of old names")
    # Intervention between first X and Y: retain a W9 record and move
    # the current question to two other zones. Both signs can now be read.
    _, _, u, _ = transfer_scene()
    probe = np.vstack(((u[:, 1]+u[:, 2])/math.sqrt(2), (u[:, 1]-u[:, 2])/math.sqrt(2)))
    for tag, expected in ((np.ones(33), [p, 0.]), (scene_sign, [0., p])):
        read = np.einsum("kx,x,x,xa->ka", probe, tag, probe[0], h)
        close(np.einsum("ka,ka->k", read, read), expected, "after moving the question")
        close(1-sum(expected), p**2, "retain the archive outcome of this query too")
    print("phase current or archive: all vertical prefixes coincide; moved test", p, p**2)
    cost = np.outer(c[names], c[names])**2
    dense = 4*np.sum(cost*product(h, h.T)*(1-np.outer(scene_sign, scene_sign)))
    edge = 16*F(11, 24**2)*(F(9, 26**2)+F(13, 22**2))
    close(dense, float(edge)*p, "the first spectral moment that sees Y's physical site")
    # Outward rational bounds. No floating subtraction of either pair
    # of full heat traces and no use of a presumed larger coefficient.
    lo, hi = F(61803398874, 10**11), F(61803398876, 10**11)
    need(lo+lo**2 < 1 < hi+hi**2, "outward golden bounds")
    beta, up = 2*lo**2, 2*hi**2
    ex = sum(up**r/math.factorial(r) for r in range(20))
    ex += (up**20/math.factorial(20))/(1-up/21)
    def tail(m):
        u = (up/22)**2
        return (66*(ex-1-up)*u**m/(math.factorial(m-1)*math.factorial(m)) /
                (1-u/(m*(m+1))))
    main = F(30, 31)*lo*edge*beta**4/24
    lower = 4*31*(31**3*(main-tail(2))-tail(1))
    upper = 4*31*(31**3+1)*tail(1)
    gap_lo = 2*lower/(ex*425*total*up)
    gap_hi = 2*upper/(359*total*beta)
    need(lower > 313 and gap_lo > F(77, 10**30) and gap_hi < F(8, 10**26),
         "strict analytic bounds including every higher path")
    print("phase real eight, orientation on middle zone, h4, tail4, tail2, trace and price bounds",
          dense, float(tail(2)), float(tail(1)), float(lower), float(gap_lo), float(gap_hi))


def phase_true_start():
    """No old arm, no blank bit, no testing an unprepared name.
    Only the four spin coordinates are present as initial work.
    The 14th memory slot and its predecessor carry the actual record.
    """
    eye = np.eye(4)
    i, j = spin_axes()
    X = np.block([[eye, 0*eye], [0*eye, i]])
    g = kron(GOLD, eye)
    # At each vertex the two possible positions in an emitted M are
    # e0 and t_x. The swap below uses no knowledge of x.
    swap = np.eye(4)[[0, 2, 1, 3]]
    one = np.diag([0., 1., 1., 0.])
    amps = np.kron(GOLD[:, 0], GOLD[:, 0])
    def measure(sign):
        D = np.eye(4)-one+sign*product(swap, one)
        inv = kron(np.eye(2)[::-1], eye)
        control = np.block([[eye, 0*eye], [0*eye, D]])
        full = word_product([kron(GOLD[:, :1], eye), control, inv, g, inv])
        close(product(full.T, full), eye, "retained failed and successful reads")
        close(full[4:], a*p*(D-eye), "actual five forward operations")
        return full[:4], full[4:]
    plus, minus = measure(1), measure(-1)
    sectors = [product(Y, X0) for X0 in plus for Y in minus]
    close(sum(product(Z.T, Z) for Z in sectors), eye, "all four recorded outcomes before selection")
    phase_eight(amps, sectors)
    answers = []
    for code in (0, 1):
        w = []
        Y = kron(np.eye(2), (i, j)[code])
        # The first arrow IS the physical birth of the port.
        actions = [g[:, :4], X, Y, X, X, X, Y, Y, Y, X, X, g, X, X]
        W = word_product(actions)
        close(product(W.T, W), eye, "all old spin columns, no old arm")
        close(product(W[4:].T, W[4:]), code*KMAX*eye, "one sign on all prepared directions")
        for h in (1, -1):
            result = [np.zeros_like(eye) for _ in sectors]
            issued = np.zeros((4, 4, 4, 4))
            for b in (0, 1):
                work = W[4*b:4*b+4]
                xb = i if b else eye
                vectors = []
                for pos, amp in enumerate(amps):
                    r = pos % 2
                    yr = j if r else eye
                    first = h*xb if b else eye
                    # Exactly the eight forward letters. For h=-1 the
                    # first controlled i is the opposite orientation.
                    action = word_product([first, yr, xb, xb, xb, yr, yr, yr])
                    close(action, (h**b)*(-1)**(r*b)*eye, "stored phase, both possible inputs")
                    vectors.append(amp*product(action, work))
                issued += np.einsum("sij,tik->stjk", vectors, vectors)
                for n, test in enumerate(sectors):
                    out = np.einsum("st,tij->sij", test, vectors)
                    result[n] += np.einsum("sij,sik->jk", out, out)
            close(result[3], 0., "no simultaneous confirmations")
            close(result[2], 8*p**6*code*KMAX*eye, "second branch confirmed")
            close(result[1], 8*p**6*(1-code*KMAX)*eye, "first branch confirmed")
            close(result[0], (1-8*p**6)*eye, "joint failure independent of sign")
            w.append(issued)
        close(w[0], w[1], "even coherent memory-only tests cannot determine the zone sign")
        answers.append(w[0])
    close(np.einsum("ssij->sij", answers[0]-answers[1]), 0.,
          "all probabilities in the two separate record cells agree")
    need(np.linalg.norm(answers[0]-answers[1]) > .5, "the two full responses are distinct")
    # The old widths must be updated twice during the recording:
    # each flag doubles the actual width, on failures as well.
    d = [4] + [8*2**(int(k>=23)+int(k>=28)) for k in range(1, 33)]
    original = transfer_schur(15, 32, 0., terms=28, same=True, widths=d)
    for mask in ([1., 1., 1.], [1., -1., 1.]):
        U = np.array(mask)[:, None, None]
        base = phase_schur(15, 32, U, np.eye(1), 1, terms=28, read_births=(23, 28))
        on = phase_schur(15, 32, U, np.eye(1), 1, KMAX, terms=28, read_births=(23, 28))
        need(4*base["dim"] == sum(j*31**k for k, j in enumerate(d)), "true initial width")
        close(on["feedback"], base["feedback"], "equal feedback at the real beginning")
        if mask[1] == 1:
            close(4*base["heat"]/original["Z"], 1., "independent absolute heat calculation")
            close(base["coeff"], 0., "all signs read in memory, identical price")
            print("phase first arm without blank, 14+8+10, confirmation change, log heat, feedback",
                  8*p**6*KMAX, math.log(4*base["heat"])/BETA, 4*base["feedback"])
        else:
            need(min(base["scaled"], on["scaled"]) > .2, "visible-to-scene response")
            close(base["coeff"][:28], on["coeff"][:28], "all pre-repeat terms on true birth")
            log10 = (base["logK"]+math.log(base["scaled"]*KMAX/(BETA*base["heat"])))/math.log(10)
            print("phase first arm one orientation on 11, first, S, log10 leading gap",
                  base["first"], base["scaled"], log10)


def phase_price():
    phase_regular()
    phase_spatial()
    phase_dense()
    phase_action()
    phase_port_action()
    phase_port_dense()
    phase_double()
    phase_born()
    phase_parity()
    phase_pair_test()
    phase_true_start()
    phase_tags()
    phase_continuum()
    phase_source_obstruction()


def registration_transfer():
    transfer_forced()
    transfer_escapes()
    transfer_return_only()
    transfer_finite_test()
    transfer_confirmed_gate()
    transfer_regular()
    transfer_matrix()
    transfer_old_word()
    transfer_dense()
    transfer_ready()
    transfer_obstruction()
    transfer_prefix()
    transfer_minimal()
    transfer_xor()
    transfer_copy()
    transfer_price()
    transfer_fields(1.e-25, np.ones(74), 1., 1., .25*np.ones(74), True)


def record_clock(k,word,forward=False):
    """Arrival indices. The initial receipt of h_x is a real birth of
    the old record. The exit uses either the same order or its reversal.
    """
    if word in ("XXXYYYXY","XXYYXYXY","XXYXYYXY"):
        need(not forward,"the second contact is the true inverse")
        # The last Y following an odd number of X pulses is at 6.
        return 6,k+6,1+k+16+10,[2]
    if word in ("equal","signed","earlier"):
        need(not forward,"the equality test uses an adjoint return")
        if word=="earlier":
            return 4,k+10,k+27,[4]
        return 6,k+6,k+27,[2]
    if word in ("held","live"):
        need(not forward,"the eight-slot challenge uses an adjoint return")
        return 6,k+6,1+k+16+10,[2]
    need(word in ("XYXY","XYXXXYYY","XXXYXYYY"),
         "relative order and no inserted steps")
    w=len(word)
    later=[j for j,a in enumerate(word) if a=="Y"]
    b=1+later[0]
    offsets=[j-later[0] for j in later[1:]]
    L=k+w+1 if forward else k+2*(w-later[0])
    return b,L,1+k+2*w+10,offsets


def record_series(k=15,word="XYXY",forward=False,left=(1,2,0),right=None,terms=15,exact=False,
                  prefix=None,kernel=False):
    """One and the same first M for both contacts. Integer calculation in
    Z[p] and a separate floating evaluation in the real quaternion block.
    X is removed by old frames. All Y's and every failed input remain.
    """
    if right is None:
        right=left
    balanced=word in ("XXYYXYXY","XXYXYYXY")
    late=word=="XXXYYYXY"
    paired=word in ("held","live","equal","signed")
    earlier=word=="earlier"
    accurate=word in ("equal","signed")
    b,L,N,offsets=record_clock(k,word,forward)
    need(terms<=2*L and k>=1,"charged work between contacts")
    sizes=(9,11,13)
    den=3432*120 if exact else 1
    C=[den//(35-n) if exact else 1./(35-n) for n in sizes]
    if exact:
        need(all(c*(35-n)==den and c%(n-1)==0 for c,n in zip(C,sizes)),
             "cleared integer denominators")
    dtype=object if exact else float
    def empty(t):
        return np.zeros((t,2 if exact else 1,12,12),dtype=dtype)
    def diag(t):
        return np.zeros((t,2 if exact else 1,3),dtype=dtype)
    ns=terms+2
    I=np.eye(4,dtype=dtype)
    i,j=[g.astype(int).astype(dtype) for g in spin_axes()]
    # Identification g -> inverse(g) converts the right actions into
    # left actions. A global sign on one whole pulse cancels in the pull.
    roles=[i,j,i@j]
    sl=[slice(4*t,4*t+4) for t in range(3)]
    base=empty(ns),diag(ns)
    base[0][0,0]=np.eye(12,dtype=dtype)
    base[1][0,0]=1
    for i,s in enumerate(sl):
        for j,t in enumerate(sl):
            if i!=j:
                base[0][1,0,s,t]=-sizes[j]*C[j]*I
    def conv(A,B):
        # A and B are paired in reversed order along the first axis.
        def dot(x,y):
            if x.ndim==3:
                if exact:
                    return (x@y).sum(axis=0)
                return np.einsum("kij,kjl->il",x,y)
            return (x*y).sum(axis=0)
        if not exact:
            return dot(A[:,0],B[:,0])[None]
        a,d=A[:,0],A[:,1]
        b,e=B[:,0],B[:,1]
        u=dot(a,b)
        v=dot(d,e)
        return np.stack((u+v,dot(a+d,b+e)-u-2*v))
    def mul(A,B):
        return tuple(np.stack([conv(a[:j+1],b[j::-1]) for j in range(len(a))])
                     for a,b in zip(A,B))
    def inv(D):
        def solve(a):
            x=np.zeros_like(a)
            x[0]=a[0]
            for j in range(1,len(a)):
                x[j]=-conv(a[1:j+1],x[j-1::-1])
            return x
        return tuple(solve(z) for z in D)
    def times_p(A):
        if not exact:
            return p*A
        return np.stack((A[:,1],A[:,0]-A[:,1]),axis=1)
    def sub(X,Y):
        return tuple(x-y for x,y in zip(X,Y))
    def prior(A,gate=None):
        return inv(step(A,gate))
    def step(A,gate=None):
        D=tuple(t.copy() for t in base)
        for x,y in zip(D,push(A,gate)):
            x[2:]-=y[:-2]
        return D
    def push(A,gate=None,member=-1,factor=1):
        # A hyperplane block is a real scalar in a Hermitian quaternionic
        # matrix. The first cell is never replaced by its mean occupation.
        n=len(A[0])
        H,T=empty(n),diag(n)
        for i,s in enumerate(sl):
            for j,t in enumerate(sl):
                if member not in (-1,3) and (i!=member or j!=member):
                    continue
                if i!=j:
                    d=times_p(A[0][:,:,s,t])
                    if gate is not None:
                        # Each axis is a signed permutation.
                        d=gate[i].T@d@gate[j] if exact else np.einsum(
                            'ri,abrs,sj->abij',gate[i],d,gate[j])
                    H[:,:,s,t]=C[i]*C[j]*d
                    continue
                h=A[0][:,:,4*i,4*i]
                q=A[1][:,:,i]
                x=times_p(h)*(C[i]**2)
                y=times_p(q)*(C[i]**2)
                if member==i:
                    x,y=0*x,0*y
                if member!=3:
                    d=(q-times_p(q))*(C[i]**2)
                    r=(C[i]**2//(sizes[i]-1)) if exact else C[i]**2/(sizes[i]-1)
                    x+=d
                    y+=d+((h-q)-times_p(h-q))*r
                H[:,:,s,t]=x[:,:,None,None]*I
                T[:,:,i]=y
        return factor*H,factor*T
    def tr(A):
        return (np.trace(A[0],axis1=2,axis2=3)+
                4*sum((v-1)*A[1][:,:,i] for i,v in enumerate(sizes)))
    def skip(A,l,r):
        return tuple(x[l:r] for x in A)
    D=tuple(t.copy() for t in base)
    for i,s in enumerate(sl):
        D[0][1,0,s,s]=-C[i]*I
        D[1][1,0,i]=-C[i]
    top=inv(D)
    for j in range(N-L-b,5 if balanced else (4 if paired else (2 if earlier or late else 0)),-1):
        top=prior(top,roles if forward and j in offsets else None)
    if kernel:
        need(late and not forward and prefix is None,"common cut at the sixth call")
        return (mul,inv,sub,prior,push,tr,skip,empty,diag,base,top,roles,I,den)
    def balanced_gate(j,op):
        # j counts the positions before Y6 (zero based). Each of
        # the four X's is removed in the old frame. The Y's met
        # after an odd number of X's acquire the angular sign.
        if word[j]=="X":
            return None
        return op if word[:j].count("X")%2 else roles
    def outer(op,base=roles):
        if balanced:
            Q=top
            for j in range(b-1):
                Q=prior(Q,balanced_gate(j,op))
            return Q
        if late:
            return prior(prior(top,op),op)
        if earlier:
            return prior(prior(top,op))
        if not paired:
            return top
        return prior(prior(prior(prior(top,op)),base))
    # An empty first record undergoes all the real Y pulses, with
    # central X. Its own mixed difference vanishes, its resolvent stays.
    blank=prior(outer(roles),roles)
    def fixed(j):
        if j-1 in offsets or (not forward and L-j in offsets):
            return roles
        return None
    for j in range(L-1,1,-1):
        blank=prior(blank,roles if earlier and j in (3,L-2) else fixed(j))
    blank=prior(blank,roles)
    if prefix is not None:
        need(word in ("XXXYXYYY","XXXYYYXY") and not forward,
             "first three X produce the frozen control cells")
        prefix.update(ns=ns,b=b,L=L,mul=mul,tr=tr,push=push,inv=inv,
                      skip=skip,base=base,den=den)
    for t in range(b-1):
        if prefix is not None and t==b-4:
            for s in range(2):
                prefix[s,3]=(blank,(empty(ns-1),diag(ns-1)))
        old_gate=(roles if (paired and t in (1,3)) or (earlier and t==1)
                  or (late and t in (0,1)) else None)
        blank=prior(blank,balanced_gate(b-2-t,roles) if balanced else old_gate)
    roots=[None,None]
    for s in range(2):
        roots[s]=tuple(t.copy() for t in base)
        for x,y in zip(roots[s],push(blank,member=3)):
            x[2:]-=y[:-2]
    deriv=[(empty(ns-1),diag(ns-1)) for _ in range(2)]
    rows=np.zeros((ns-1,2 if exact else 1),dtype=dtype)
    for m,nm in enumerate(sizes):
        def actual(r):
            return [(1 if j==r else -1)*q for j,q in enumerate(roles)]
        def pair(probe):
            if earlier:
                return (actual(m),actual(probe[m])),(None,None)
            if accurate:
                third=3-m-probe[m]
                def change(arr):
                    if word=="equal":
                        return arr
                    return [(-1 if m<2 and i==1-m else 1)*A for i,A in enumerate(arr)]
                return (change(roles),change(actual(third))),(change(actual(m)),change(actual(probe[m])))
            if word=="held":
                return ([roles[m]]*3,[roles[m]]*3),([roles[m]]*3,[roles[m]]*3)
            if word=="live":
                need(probe[m]!=m,"the actual new role is different")
                return (roles,actual(3-m-probe[m])),(actual(m),actual(probe[m]))
            return (actual(m),actual(probe[m])),(None,None)
        (v0,v1),(w0,w1)=pair(right)
        ends,early=pair(left)
        X0=outer(v0 if late or balanced else w0)
        X1=outer(v1 if late or balanced else w1,actual(3-m-right[m]) if accurate else roles)
        U,V=prior(X0,v0),prior(X1,v1)
        M=sub(push(skip(X0,1,None),v0,factor=22**2),push(skip(X1,1,None),v1,factor=22**2))
        for j in range(L-1,0,-1):
            T=mul(mul(skip(V,0,-1),M),skip(U,0,-1))
            if j>1:
                op=fixed(j)
                M=push(T,op,factor=22**2)
                U,V=prior(U,op),prior(V,op)
        for s,op in enumerate(ends):
            A=prior(U,op)
            K=push(T,op,factor=22**2)
            Y=mul(skip(A,0,-1),K)
            for t in range(b):
                if prefix is not None and t==b-4:
                    # At height 4 all three old cells are available.
                    P=empty(ns-1),diag(ns-1)
                    for x,y in zip(P,Y):
                        x[2*t:]=y[:ns-1-2*t]
                    prefix[s,m]=(A,P)
                    break
                rows[2*t:]+=(-1)**s*(nm-1)*31**(b-1-t)*tr(Y)[:max(0,ns-1-2*t)]
                if t<b-1:
                    centre=actual(3-m-left[m]) if accurate and s else roles
                    gate=(early[s] if t==3 else centre if t==1 else None) if paired else None
                    if late and t in (0,1):
                        gate=op
                    if balanced:
                        gate=balanced_gate(b-2-t,op)
                    K=push(mul(Y,skip(A,0,-1)),gate)
                    A=prior(A,gate)
                    Y=mul(skip(A,0,-1),K)
            if prefix is not None:
                continue
            for x,y in zip(roots[s],push(A,member=m)):
                x[2:]-=y[:-2]
            for x,y in zip(deriv[s],push(mul(Y,skip(A,0,-1)),member=m)):
                x+=y
    if prefix is not None:
        prefix["upper"]=rows
        return
    for s in range(2):
        root=inv(roots[s])
        rows[2*b:]+=(-1)**s*tr(mul(skip(root,0,-1),deriv[s]))[:-2*b]
    return record_price_interval(rows,b,L,den,terms,exact)


def record_price_interval(rows,b,L,den,terms,exact):
    from fractions import Fraction as F
    from math import factorial,isqrt
    n=2*L+2
    M=4*31**(b-1)
    coeff=rows[1:]
    if not exact:
        weights=np.array([BETA**j/math.prod(range(n,n+j)) for j in range(terms)])
        return weights@coeff[:,0]/M,coeff[:,0]/M,weights
    need((rows[0]==0).all(),"no one-horizontal coefficient")
    x,y=0,0
    for j in range(terms-1,-1,-1):
        f=den**(terms-1-j)*math.prod(range(n+j,n+terms-1))
        x,y=2*(x-y)+int(coeff[j,0])*f,4*y-2*x+int(coeff[j,1])*f
    d=M*den**(n+terms-1)*math.prod(range(n,n+terms-1))
    B=10**(2*n+100)
    r=isqrt(5*B*B)
    vals=[(x+y*F(r+a-B,2*B))/d for a in (0,1)]
    B=F(764,1000)
    tail=4*31*33*(2*L)*B**terms/(factorial(terms+1)*(1-B/(terms+2)))
    rest=31*265*F(215,100)*(B/22)**(2*L)/math.prod(range(n,n+2*L))
    need(rest<F(1,10**80) and max(vals)-min(vals)<F(1,10**24),"ring and angular tail")
    return min(vals)-tail-rest,max(vals)+tail+rest


def record_vector(word, first=False,stored=False):
    if word in ("held","live","equal","signed"):
        word="XYXY"
    if stored:
        return np.zeros(3)
    n=np.array([9.,11.])
    r=22*p/(35-n)
    b2=13*n/(22*(35-n))
    h=1+record_clock(1,word)[3][0]
    v=4*b2*r**h/(1-r)
    if first:
        v=v/22**(2*h-2)
    elif len(word)==8 and word not in ("earlier","XXXYYYXY"):
        v=v*(1-r+r*r)
    return np.r_[v[::-1],0.]


def record_response(word="XYXY",forward=False,left=(1,2,0),right=None):
    if right is None:
        right=left
    x=record_vector(word)
    y=record_vector(word,first=forward)
    if word=="held":
        return 0.
    if word in ("live","equal"):
        def new(h):
            return 3-np.arange(3)-np.array(h)
        X,Y=x.sum()-x[new(left)],y.sum()-y[new(right)]
    else:
        X,Y=x-x[list(left)],y-y[list(right)]
    return np.array([8,10,12])@(X*Y)/13


def record_weights():
    f=record_response()
    r=record_response(left=(2,0,1))
    common=record_response("XYXXXYYY")
    match=record_response("live")
    other=record_response("live",left=(2,0,1))
    return np.array([[f,f],[f,r],[0.,0.],[common,common],[match,match],[match,other]])


def record_ternary():
    """One comparison of three sharp values. All axes act on the actual
    old names. There is no extra absolute orientation register.
    """
    from itertools import permutations,product as it
    G=scene.matrix.__globals__
    labels=G["NAMES"]
    def right(q):
        return np.eye(16,dtype=int)[:,[labels.index((b,G["mul"](g,q))) for b,g in labels]]
    e,i,j,k=map(right,G["Q"])
    z=i@i
    R=[i,j,k]
    need(np.array_equal(z@z,e) and np.trace(z)==0,"same central displacement in the two old codes")
    for code in ("XXX","ZZZ"):
        for letter in scene.matrix(code).values():
            U=e[:,letter]
            for v in R:
                need(np.array_equal(U@v,v@U),"all old field operations intertwine")
    def bit(q):
        need(np.array_equal(q,e) or np.array_equal(q,z),"sharp central comparison")
        return int(np.array_equal(q,z))
    T=[e]+R
    table=np.array([[bit(u@v@u.T@v.T) for v in T] for u in T])
    need(np.array_equal(table[1:,1:],np.ones((3,3),int)-np.eye(3,dtype=int)),
         "three actual order profiles")
    for x,y in it(range(4),repeat=2):
        need(bit(T[x]@T[y]@T[x]@T[y])==(x!=y),"free square, even for a central axis")
        need(table[x,y]==(((x&1)*(y>>1)+(x>>1)*(y&1))%2),"independent lifts")
    need([t for t in range(4) if table[t,1]==table[t,2]]==[0,3],"only one nonzero swap character")
    # Reconstruct the code, without an assignment of axes to zones.
    for a,b in it(permutations(range(4),3),repeat=2):
        ok=np.array_equal(table[np.ix_(a,b)],table[1:,1:])
        need(ok==(a==b and min(a)>0),"three sharp queries fix both projective labels")
    for m,l in it(range(3),repeat=2):
        if m==l:
            continue
        for s in (0,1):
            for t in range(3):
                x=R[l if s else m]
                y=R[t]
                X=R[m] if not s else R[m].T
                for w in ("XYXY","XYXXXYYY","XXXYXYYY"):
                    whole=e
                    for u in w:
                        pulse=x if u=="X" else y
                        need(np.trace(pulse)==0,"no idle slots")
                        whole=pulse@whole
                    need(bit(whole)==((l if s else m)!=t),"question changed by a role")
                need(bit(y@R[m]@y@X)==(s^(m!=t)),"question changed by a central orientation")
                # All intermediate frames in the four-operation reduction.
                for A,C in ((X,R[m]),(x,x)):
                    need(np.array_equal(A.T@A,e) and np.array_equal(C@C.T,e),"neutral frames")
                    f=bit(y@C@y@A)
                    need(np.array_equal(C@y@A,y.T@(z if f else e)),"the only bit-dependent spatial pulse")
    # On one complete old row the first difference has to depend on i
    # precisely when A changes its role. Allow independent lifts and
    # B != D. No repeated-pulse assumption in this check.
    for role in it(range(4),repeat=2):
        for B in permutations(range(4),3):
            for shift in range(4):
                D=[t^shift for t in B]
                for flip in (0,1):
                    first,second=role
                    x=T[first]
                    y=T[second]
                    u=T[first^shift]
                    v=T[second^shift]@(z if flip else e)
                    diff=[bit(T[d]@u@T[b]@x)^bit(T[d]@v@T[b]@y) for b,d in zip(B,D)]
                    need((min(diff)!=max(diff))==(first!=second),"no irrelevant lift changes the mixed answer")
    print("record ternary comparison, three real references and a central alternative",table[1:,1:].tolist())


def record_limits():
    """Strict positivity of the whole limiting signal for two independent
    alternatives. V and U are the contributions of the two distinct
    pairs with the largest zone."""
    from itertools import product as it
    for word in ("XYXY","XYXXXYYY","XXXYXYYY"):
        v=record_vector(word)
        u,w=v[:2]
        need(u>w>0,"ordered distinct horizontal pair scores")
        def row(z):
            return w*(z[0]==z[2])+u*(z[1]==z[2])
        for x,y in it(it((0,1),repeat=3),repeat=2):
            mixed=np.array(x)^np.array(y)
            need((row(x)==row(y))==(max(mixed)==min(mixed)),"if and only if a central change")
        choices=list(it([1,2],[0,2],[0,1]))
        for l,r in it(choices,repeat=2):
            value=record_response(word,False,l,r)
            x=u-w
            bound=8*x*x-10*x*w+12*w*w
            close(8*bound,(8*x-5*w)**2+71*w*w,"all three archive weights")
            need(13*value+1.e-15>=bound>0,"no cancellation on any pair of independent choices")
        need(record_response(word,left=(0,1,2))==0,"unchanged profile has no source")
        print("record asymptotic scores, lower bound, two cyclic codings",word,v,bound/13,
              record_response(word),record_response(word,left=(2,0,1)))


def record_faithful():
    """A real current query on one saved first cell. Both retained bit
    values must be distinguished at *every* live mask. In the neutral
    frame none of the charged arrows transmits a field variation.
    """
    from itertools import product as it
    G=scene.matrix.__globals__
    basis=G["NAMES"]
    def action(q,right):
        return np.eye(16,dtype=int)[:,[basis.index((b,G["mul"](g,q) if right else G["mul"](q,g)))
                                         for b,g in basis]]
    e,i,j,k=[action(q,True) for q in G["Q"]]
    z=i@i
    # U and X distinguish the first calibrated pulse of a block from
    # its later repetitions. The second line acts on the live value only.
    def pulse(b,m,t,letter):
        if word=="XYXXXYYY":
            if letter=="Y":
                return (i,j)[int(t==1)]
            return z if m==3 else (i,j)[int(m==1)^b]
        if letter=="Y":
            return (i,j,k)[t]
        if m==3:
            return z
        q=(i,j,k)[m]
        return q.T if b and letter=="U" else q
    for word in ("UYXY","UYXXXYYY","UXXYXYYY","XYXXXYYY"):
        for m,t in it(range(4),range(3)):
            def contact(b):
                frame=U=e
                acts=[]
                for slot in word:
                    A=pulse(b,m,t,slot)
                    B=pulse(b,m,0,slot)
                    need(np.trace(A)==0,"no idle command")
                    new=frame@B.T
                    acts.append(new@A@frame.T)
                    U=A@U
                    frame=new
                return U,np.array(acts)
            U,a0=contact(0)
            V,a1=contact(1)
            need(np.array_equal(a0,a1),"arbitrary bit disappears at every paid prefix")
            if m<3:
                apart=((m==1)!=(t==1)) if word=="XYXXXYYY" else (m!=t)
                need(np.array_equal(U,z if apart else e) and
                     np.array_equal(V,z@U),"two independently variable actual arguments")
            else:
                need(np.array_equal(U,V) and np.array_equal(U@U,e),"empty part is a reference")
            if word=="XYXXXYYY":
                for bit in (0,1):
                    X,Y=pulse(bit,m,t,"X"),pulse(bit,m,t,"Y")
                    need(np.array_equal(Y@Y@Y@Y@X@X@X@X,e),
                         "the grouped and ordinary binary questions use the same eight movements")
            for b,s in it((0,1),repeat=2):
                total=(U,V)[s]@(U,V)[b]
                need(np.array_equal(total,z if m!=3 and b!=s else e),"all four final comparisons")
    # Test every lifted axis modulo signs. Conditional on the first mark,
    # Y may be a wholly different triple on every row.
    def det(x,y):
        return (x*(y>>1) ^ y*(x>>1))&1
    axes=[e,i,j,k]
    for x,y,u,v in it(range(4),repeat=4):
        if (det(x,u)^det(y,u))!=(det(x,v)^det(y,v)):
            continue
        d=axes[u].T@axes[v]
        need(np.array_equal(axes[x].T@d@axes[x],axes[y].T@d@axes[y]),
             "mixed comparison and relative pulse in full regular representation")
    # For a genuine independent bit at each mask, the mixed term is
    # exactly zero. A nonzero interaction erases one of the two columns.
    for table in it((0,1),repeat=4):
        d0,d1=(table[t]^table[t+2] for t in (0,1))
        mixed=sum(table)%2
        need((mixed==1)==(d0+d1==1),"loss of one of the two independent probes")
    # Actual whole-clock intertwining. Control of the exit is a projection
    # on a different work space after the full W. No prepared-only test.
    L=action(G["Q"][1],False)
    eye=np.eye(32,dtype=int)
    P=eye.copy()
    P[:16,:16]=0
    Pi=eye-P
    Z=np.kron(np.eye(2,dtype=int),z)
    A=np.block([[3*e,-4*L.T],[4*L,3*e]])
    B=np.block([[4*e,-3*L.T],[3*L,4*e]])
    need(np.array_equal(A.T@A,25*eye) and np.array_equal(B.T@B,25*eye),"work including refusals")
    # J = B A* /25 only across the W step, then the neutral entries
    # must be transported through all remaining conditional commands.
    inputs=[]
    for W in (A,B):
        inputs.append(int(np.trace(P@W.T@Pi@W@P)))
    need(inputs==[256,144],"different physical answers")
    for word in ("UYXY","UXXYXYYY","XYXXXYYY"):
        for m in range(4):
            Ft=25*eye
            for end in range(2):
                proj=P if end==0 else Pi
                if end==1:
                    Ft=B@A.T
                    need(np.array_equal(Ft@A,25*B),"fibre map across real work")
                for slot in word:
                    def U(t):
                        def act(b):
                            return np.kron(np.eye(2,dtype=int),pulse(b,m,t,slot))
                        return act(0)@(eye-proj)+act(1)@proj
                    newer=U(0)@Ft@U(0).T
                    for t in range(3):
                        need(np.array_equal(newer@U(t),U(t)@Ft),
                             "one and the same frame for every vertex and unused input")
                    Ft=newer
            need(np.array_equal(Ft.T@Ft,625*eye),"whole old space, all sharp names")
        # On the actual images the two control protocols have the same
        # temporal verdict for all bits, including non-commuting P and Q.
        for W in (A,B):
            equal=(eye-Pi)@W@(eye-P)+Pi@W@P
            diff=Pi@W@(eye-P)+(eye-Pi)@W@P
            odd=(eye-Z)/2
            close(product(equal.T,odd,equal)+product(diff.T,odd,diff),25*odd,
                  "both correct outcomes account for the entire odd part")
            for m in range(3):
                X=eye
                for end in range(2):
                    if end:
                        X=W@X
                    proj=Pi if end else P
                    for slot in word:
                        a0,a1=[np.kron(np.eye(2,dtype=int),pulse(b,m,m,slot)) for b in (0,1)]
                        X=(a0@(eye-proj)+a1@proj)@X
                need(np.array_equal(X,equal+Z@diff),"the same sign on all three genuine registrations")
                close((W-X)/2,product(odd,diff),"negative certificate on both control bits")
                close((W-Z@X)/2,product(odd,equal),"positive certificate on both control bits")
    # A complete left-realization change on an arbitrary hidden
    # completion. Postcompose by the given left unitary. The ready
    # columns still intertwine, the unused columns need not do so.
    H=np.diag(np.array([1]*16+[1,-1]*8,dtype=int))
    AA=A@H
    BB=B@H
    R=np.kron(np.eye(2,dtype=int),i)
    need(not np.array_equal(AA@R,R@AA) or
         not np.array_equal(AA@np.kron(np.eye(2,dtype=int),j),np.kron(np.eye(2,dtype=int),j)@AA),
         "unused input violates a right symmetry")
    need(np.array_equal(AA@Pi,A@Pi) and np.array_equal(BB@Pi,B@Pi),"identical input lifts")
    need(np.array_equal(BB@AA.T,B@A.T),"non-equivariant hidden work has the same intertwiner")
    print("record faithful comparison, four and eight pulses, different answers with equal prices",inputs)


def record_difference(W0,W1,R,P0,T0):
    """Sharp equality is read by testing identity of the displacement.
    The clock contains a single m, an independent golden
    challenge bit and one five-step answer, with the entire rejected arm.
    """
    from itertools import product as it
    I=np.eye(32)
    Z=product(R[0],R[0])
    odd=(I-Z)/2
    P=(P0,I-P0)
    T=(T0,I-T0)
    # All three data are distinct. The same test reads both orientations
    # if orientation is a separate subject value.
    for labels in (R,R+tuple(product(Z,x) for x in R)):
        for i,j in it(range(len(labels)),repeat=2):
            op=product(labels[j].T,labels[i])
            for d in (op,op.T):
                need(np.all(d.diagonal()==(i==j)),"every sharp name reads the same equality on both lines")
    frame=product(W1,W0.T)
    close(product(frame.T,frame),I,"full frame before the second comparison")
    for op in R:
        close(product(frame,op),product(op,frame),"no price response through an intervening live query")
    values=[]
    values6=[]
    for W in (W0,W1):
        H=[sum(product(T[s^v],W,P[s]) for s in range(2)) for v in range(2)]
        close(sum(H),W,"coherent partition of the old work")
        for m in range(3):
            x=(R[m],R[(m+1)%3])
            A=product(x[0].T,x[1])
            D=2*I-A-A.T
            close(product(odd,D),2*odd,"strict odd response in the six actual interrogations")
            close(D.diagonal(),2*I.diagonal(),"no invisible sharp name")
            C=product(T[0],A)+product(T[1],A.T)
            B=sum(product(x[s],P[s]) for s in range(2))
            e6=sum(product(Z if s else I,R[m],P[s]) for s in range(2))
            f6=sum(product(T[t],R[m].T,Z if t else I) for t in range(2))
            v6=H[0]+product(Z,H[1])
            for oi,op in enumerate(R):
                close(product(Z,op,W,op.T,Z),W,"the same actual blank on all vertices")
                close(product(f6,op,W,op.T,e6),v6,"exact old readout including failures in the six-subject comparison")
                for q in range(2):
                    U=product(sum(product(T[t],x[t^q].T) for t in range(2)),op,W,op.T,B)
                    close(U,H[q]+product(C.T if q else C,H[q^1]),
                          "the real ternary displacement for each independent challenge")
                    Y=W-U
                    close(product(Y.T,Y),product(H[q^1].T,D,H[q^1]),"both genuine confirmations on every old input")
                    for s in range(2):
                        close(product(T[s^q],Y,P[s]),0.,"no false confirmation")
                    if q and m==0 and oi==0:
                        values.append(2*p**6*p**2*np.linalg.norm(product(Y,P0))**2)
            if m==0:
                values6.append(8*p**6*np.linalg.norm(product(W-product(Z,v6),P0)/2)**2)
            # The whole angular readout plus rejection retains the input
            # norm. On L the two histories have weight ap each.
            for q in range(2):
                U=H[q]+product(C.T if q else C,H[q^1])
                V=a*p*np.vstack((W,U))
                swap=np.vstack((V[32:],V[:32]))
                kept=p*V+p**2*swap
                click=a*p*(swap-V)
                close(product(kept.T,kept)+product(click.T,click),product(V.T,V),"both results of the five actual moves")
                close(product(click.T,click),2*p**6*product(H[q^1].T,D,H[q^1]),"actual five-move probability")
    close(values[0]-values[1],4*p**8*32*p**3,"a field-sensitive true ternary comparison with exactly flat heat")
    close(values6[0]-values6[1],8*p**6*32*p**3,"two true signed comparisons with the original detector")
    for N in (26,30):
        births=(N-6,N-4) if N==26 else (N-9,N-4)
        cost=32*sum(31**j*2**sum(j>=h for h in births) for j in range(N+1))
        print("record displacement clock and full feedback",N,cost,
              -3*(cost-128*31**N)*math.log1p(-z*p**2))
    print("record displacement, three and six actual subjects, full-price changes",
          values,values6,0.,0.)


def record_actual():
    # Use the two real old programs with fifteen actions, on the standard
    # basis. Neither the field projector nor the compression is substituted.
    G=scene.matrix.__globals__
    basis=G["NAMES"]
    def lr(q,side):
        U=np.eye(16,dtype=int)[:,[basis.index((b,G["mul"](q,g) if side=="L" else G["mul"](g,q)))
                                 for b,g in basis]]
        return np.kron(np.eye(2,dtype=int),U)
    _,i,j,k=G["Q"]
    X0,X1,X2=[lr(q,"R") for q in (i,j,k)]
    Z=X0@X0
    I=np.eye(32,dtype=int)
    E=I-Z
    lam=np.array([b for b,g in basis])
    need(len(set(lam))==2,"both initial c values")
    lam=(lam!=lam[0]).astype(int)
    # Controls are by the port and c, never by g.
    P0=np.diag([1]*16+[0]*16)
    P1=I-P0
    T0=np.diag(1-np.tile(lam,2))
    T1=I-T0
    need(np.array_equal(lam,np.r_[np.zeros(8,int),np.ones(8,int)]),"original ordering of c")
    X=P0+P1@lr(i,"L")
    flip=np.eye(32,dtype=int)[:,[g^(8 if g>=16 else 0) for g in range(32)]]
    g=kron(GOLD,np.eye(16))
    answer=[]
    programs=[]
    for s in (0,1):
        Y=T0@lr((i,j)[s],"L")+T1@lr((j,i)[s],"L")
        W=word_product([g,X,Y,X,X,X,Y,Y,Y,X,X,g,X,X,flip])
        programs.append(W)
        for U in (X0,X1,X2):
            close(product(U,W),product(W,U),"each actual old arm respects the right multiplication")
        for width,word in ((4,"XYXY"),(8,"XXXYXYYY"),(8,"paired"),(8,"true")):
            for mode,reverse in ((False,False),(True,False),(False,True),(True,True)):
                # Central orientation or a shift of the actual question.
                # The same three nonempty receipts are compared.
                def block(m,i,zero):
                    B=P0 if zero else T0
                    Y=(X0,X1,X2)[i]
                    if m==3:
                        order="XYXYXYXY" if word in ("paired","true") else word
                        return word_product([Z if pulse=="X" else Y for pulse in order])
                    x=(X0,X1,X2)[m]
                    other=(X0,X1,X2)[(m+1)%3]
                    if word in ("paired","true"):
                        U=x@B+other@(I-B)
                        L=U@x
                        T=Y if mode else x
                        if word=="true":
                            E=word_product([U,T,Z@U@x@U.T,Y,Z,T,L.T,Y])
                        else:
                            E=word_product([U,T,U.T,Y,L,T,L,Y])
                        return E.T if reverse and not zero else E
                    path=[]
                    for n,pulse in enumerate(word):
                        alt=other if mode else (x.T if n==0 else x)
                        path.append(x@B+alt@(I-B) if pulse=="X" else Y)
                    E=word_product(path)
                    return E.T if reverse and not zero else E
                def transfer(m,i):
                    return product(block(m,i,False),W,block(m,i,True),P0)
                for m in range(3):
                    neutral=transfer(3,m)
                    marked=transfer(m,m)
                    close(neutral,product(W,P0),"actual stable empty sector")
                    pos=(neutral-product(Z,marked))/2
                    neg=(neutral-marked)/2
                    close(pos,product(T0,E,W,P0)/2,"positive certificate on the original 15 actions")
                    close(neg,product(T1,E,W,P0)/2,"negative certificate on the original 15 actions")
                    mass=8*p**6*np.sum(pos**2)
                    close(mass+8*p**6*np.sum(neg**2),64*p**6,"identical rejection and no false sign")
                    if width==4 and not mode and not reverse and m==0:
                        answer.append(float(mass))
    recheck_nominal(programs,(X0,X1,X2),P0,T0)
    recheck_handoff(programs,(X0,X1,X2),P0,T0)
    record_difference(*programs,(X0,X1,X2),P0,T0)
    close(answer[0]-answer[1],8*p**6*32*p**3,"a true public signal with a flat physical heat")
    print("record two actual readouts on ready names, trace difference and price response",
          answer,answer[0]-answer[1],0.)


def record_hidden():
    """Only the actual image of the prepared columns is fixed.
    Extend its motion, then allow a wholly different orthogonal change
    on the unused part. The old sign is a genuine invariant subspace.
    """
    rng=np.random.default_rng(520)
    def ortho(n):
        return np.linalg.qr(rng.standard_normal((n,n)))[0]
    j=spin_axes()[1].astype(float)
    D=kron(np.eye(5),j)
    P=np.diag([1.]*8+[0.]*12)
    Pi=np.diag([1.]*12+[0.]*8)
    U=kron(ortho(5),np.eye(4))
    V=U[:,:8]
    rot=ortho(5)
    speed=product(kron(rot-rot.T,np.eye(4)),V)
    K=(product(speed,V.T)-product(V,speed.T)+product(V,speed.T,V,V.T))
    close(K.T,-K,"equivariant lift")
    close(product(K,V),speed,"lift of the actual ready movement")
    close(product(K,D),product(D,K),"no separate even response from a left crossing")
    H=np.eye(20)
    H[8:,8:]=ortho(12)
    W=product(U,H)
    J=product(W.T,D,W)
    Q=product(W.T,Pi,W)
    need(np.linalg.norm(J-D)>1,"the full implementation need not intertwine the odd rotation")
    close(product(Q,J),product(J,Q),"output sign and judgment")
    dQ=product(W.T,Pi,K,W)-product(W.T,K,Pi,W)
    close(np.trace(product(P,dQ)),2*np.trace(product(V.T,Pi,speed)),
          "all hidden completions give the same visible derivative")
    close(np.trace(product(P,D,dQ)),0.,"skew real part cannot enter the active source")
    A=ortho(12)
    delta=np.zeros_like(P)
    delta[8:,8:]=A-A.T
    dN=product(Q,delta)-product(delta,Q)
    close(np.trace(product(P,dN)),0.,"turning the unused directions alone")
    close(product(P,dN,P),0.,"no hidden component in the compressed derivative")
    # The largest allowed imaginary mode has a strict contraction per step.
    sizes=np.array([9,11,13])
    alpha=22/(35-sizes)
    close(max(p*alpha[x]*alpha[y] for x in range(3) for y in range(x)),
          p*11/12,"all skew transfers in the uniform zone basis")
    print("record unprepared motion, norm of unequal frames and actual derivative",
          np.linalg.norm(J-D),np.trace(product(P,dQ)))


def record_shadow():
    # Check the grammar of one independent current test and the support
    # condition on the very first M. The r=0 component is a real failure.
    sizes,c,u,t=transfer_scene()
    h=np.column_stack((np.full(33,a),p*t))
    ch=np.repeat([0,1,0],sizes)
    for m in (0,1):
        avg=np.mean(h[ch==m],axis=0)
        close(avg,np.eye(31)[0]*a,"no sharp current verdict from the empty component")
    for tag in (0,1):
        effect=np.zeros(31)
        col=1
        for j,n in enumerate(sizes):
            effect[col:col+n-1]=int((j==1)==tag)
            col+=n-1
        close(np.einsum("ij,j->i",h**2,effect),p**2*(ch==tag),"one unambiguous fresh query")
    A=np.diag([1.,-1.,-1.,1.])
    q=np.kron(h,np.eye(4))
    R=np.eye(124)
    R[:4,:4]=A
    record=product(q,R)
    g=product(q,q.T)
    close(product(record,record.T),g,"Gram of arbitrary common on-record comparison")
    ix=np.where(ch==1)[0]
    current=record.reshape(33,4,124).copy()
    for i in ix:
        current[i]=product(A,current[i])
    need(np.linalg.norm(product(current.reshape(132,124),current.reshape(132,124).T)-g)>1,
         "a live test acts also where the written name is silent")


def record_pair(equality=False):
    """Eight elementary moves, identical sharp answers on every fixed
    pair m,i and identical live prefixes. A one-slot intervention is
    different. Check both time orientations and both 16-name encodings.
    """
    from itertools import product as it
    G=scene.matrix.__globals__
    basis=G["NAMES"]
    def right(q):
        return np.eye(16,dtype=int)[:,[basis.index((b,G["mul"](g,q))) for b,g in basis]]
    e,i,j,k=map(right,G["Q"])
    axes=(i,j,k)
    z=i@i
    def word(m,u,s,tests,live):
        a=z if m==3 else axes[m]
        x=z if m==3 else axes[u if s else m]
        l=z if m==3 else x@a
        q=[axes[t] if live or m==3 or n%2 else a for n,t in enumerate(tests)]
        if not equality:
            return [x,q[0],x.T,q[1],l,q[2],l,q[3]]
        return [x,q[0],z if m==3 else z@x@a@x.T,q[1],z,q[2],l.T,q[3]]
    def net(w):
        h=e
        for g in w:
            h=g@h
        return h
    def frames(w):
        h=e
        other=[]
        for n,op in enumerate(w):
            if n%2:
                other.append(h.T@op@h)
            else:
                h=op@h
        return h,other
    for m in range(4):
        for u in range(3):
            if m==u:
                continue
            for t,s in it(range(3),range(2)):
                old,now=(word(m,u,s,[t]*4,c) for c in (False,True))
                if m in (t,3):
                    need(all(np.array_equal(a,b) for a,b in zip(old,now)),"every physical prefix before the reading")
                order=(0,2,4,6,1,5,3,7) if equality else (0,4,2,6,1,5,3,7)
                for w in (old,now):
                    need(all(np.trace(g)==0 for g in w),"all eight operations change every name")
                    f=((u if s else m)!=t) if equality else (s^(m!=t))
                    target=z if m!=3 and f else e
                    need(np.array_equal(net(w),target) and np.array_equal(net([g.T for g in w[::-1]]),target),
                         "both directions on every separately calibrated question")
                    neutral=[w[n] for n in order]
                    need(np.array_equal(net(neutral),e),"grouped calibration on the very same movements")
                if m==3:
                    continue
                p,q=frames(now)
                h,l=frames(old)
                need(np.array_equal(p,e if equality or not s else z) and np.array_equal(p,h),"one common centre")
                need(np.array_equal(l[0],z@axes[m] if s else axes[m]) and np.array_equal(l[2],l[0]),
                     "no live dependence on both old-bit slots")
                roles=[s and t!=(3-m-u),t!=(u if s else m)]
                for a,b in zip((q[2],q[0]),roles):
                    need(np.array_equal(a,z@axes[t] if b else axes[t]),"both actual Y signs in the heat")
                need(all(np.array_equal(v,axes[t]) for v in (q[3],l[3])) and
                     all(np.array_equal(v,z@axes[t] if roles[0] and equality else axes[t]) for v in (q[1],l[1])),
                     "two fixed live positions in the exact equality test")
            if m==3:
                continue
            for t,s in it(range(3),range(2)):
                if m==t:
                    continue
                ref=word(m,u,s,[t]*4,True)
                for axis,orient in it(range(3),range(2)):
                    trial=ref.copy()
                    trial[1]=trial[5]=axes[axis] if not orient else z@axes[axis]
                    need(np.array_equal(net(trial),net(ref))==(axis in (m,t)),
                         "all allowed sharp commands on both changed pulses")
                    need(np.array_equal(net([trial[n] for n in order]),e),
                         "one calibration for all orientations")
            change=[m,m,3-m-u,m]
            for live in (False,True):
                a,b=(net(word(m,u,s,change,live)) for s in (0,1))
                need(np.array_equal(b,a if live else z@a),"one prescribed change at pulse six separates the two laws")
    print("record fixed pairs, live prefixes, all refusals, grouped comparison and one-slot change, true equality",equality)


def execution_price(n,c,lo,hi,beta,b,R):
    """The paid comparison is over all arrow crossings. The positive
    certificate does not assume that price comparison is an operation of M1.
    beta is a lower enclosure, b is an upper enclosure."""
    from fractions import Fraction as F
    from itertools import product
    from math import factorial as fac
    from collections import Counter
    G=scene.matrix.__globals__
    names=G["NAMES"]
    I=np.eye(16,dtype=int)
    def right(q):
        return I[:,[names.index((t,G["mul"](g,q))) for t,g in names]]
    _,*axes=map(right,G["Q"])
    center=axes[0]@axes[0]
    def component(i,m,s,word):
        return (center if m==3 else axes[(m+s)%3]) if word=="X" else axes[i]
    # Four cyclic positions on the real old 0/10 block. All paired
    # crossings inside one zone cancel even with a blank first letter.
    for m,s,i,j,reverse in product(range(4),range(2),range(3),range(3),range(2)):
        ts=[]
        for label in ("X","Y"):
            a0,a1=(component(ii,m,s,label) for ii in (i,j))
            if reverse:
                a0,a1=a0.T,a1.T
            ts.append(sum(np.trace(np.linalg.multi_dot(
                np.roll([a0,I,a1.T,I],r,axis=0))) for r in range(4)))
        need(ts==[64,64*int(i==j)],"all oriented square returns on 16 old names")
    # Compute the spatial factor twice, from the actual off-diagonal
    # edges of the scene (ordered pairs) and from the three zone vectors.
    zones=[i for i in range(3) for _ in range(n[i])]
    theta=sum((c[i]*c[j])**2 for i in zones for j in zones if i!=j)
    need(theta==sum(n[i]*n[j]*(c[i]*c[j])**2 for i,j in product(range(3),repeat=2)
                    if i!=j),"ordered changes of vertex")
    tetra=beta**4*lo*theta/6
    # The difference of two projections may have full rank even at
    # unit rank gain. For one and two pairs the word meets only one
    # controller, and the other neighbours are unconditional Y's.
    D=31**3
    for k in (15,16,35):
        N=k+27
        arrows={6:(0,1),8:(1,-1),k+11:(1,-1),k+13:(0,1)}
        for end in (k+9,N):
            slots={j:v for j,v in arrows.items() if j<=end}
            later=max(slots)
            for width in (1,2):
                for first in range(1,end-width+2):
                    hits=set(range(first,first+width))&slots.keys()
                    if hits:
                        need(len(hits)==1 and first-1>=4 and first+width-1<end,
                             "all three controls present at short paid loops")
                        neighbours=set(range(first,first+width))-hits
                        need(neighbours<={5,7,9,k+10,k+12,k+14},
                             "neighbours are uncontrolled Ys, including the return")
            q,t=F(1,31**2),F(1,31**(k+5))
            u,v=((q,1) if end!=N else (1+q*t,q+t))
            # The 5th position uses the first rule. The 7th position
            # uses the other rule on both contacts, without swapping W.
            weights=[sum(sign*F(31**(j-4),31**(later-4)) for j,(who,sign) in slots.items()
                         if who==x) for x in range(2)]
            need(weights==[u,-v] and u+v==(1+q)*(1+(t if end==N else 0))
                 and u-v==(1-q)*((1-t) if end==N else -1),"paid square multiplicities")
            total=2*sum(31**j*(2**(int(j>=N-9)+int(j>=N-4))) for j in range(end+1))
            ratio=F(31**(later-4),total)
            peak=F(1,(8 if end==N else 2)*31**(end-later+4))
            need((1-F(1,31))*peak < ratio < peak,"every paid level and both read flags")
    # All k>=15, including a change of rank by just one among 29,791
    # axes. This bound also allows noncommutation of old and new rules.
    tmax=F(1,31**20)
    smaller=(1-q)*(1-tmax)
    larger=(1+q)*(1+tmax)
    tails=[R(j,2) for j in (1,2,3)]
    need(tetra>F("0.0000789") and tails[0]<F("0.00247") and
         tails[1]<F("0.00000149") and tails[2]<F("3e-10"),"heat enclosures")
    loss=larger*(tails[1]+2*D*tails[2])
    lower=smaller*tetra-loss
    upper=larger*tails[0]+loss
    need(lower>F("0.000059") and upper<F("0.0025"),"strict relative order on both horizons")
    # Differences of log traces use a common intermediate denominator.
    # The unchanged feedback term is included before cancellation.
    # exp(-beta)>1/3 follows from exp(1)<3.
    flo=2*F("0.000059")*(1-F(1,31))/(3*b*425*8*31**18)
    fhi=2*F("0.0025")/(beta*359*8*31**18)
    need(flo>0 and 2*5952*fhi<F("4e-29"),"uniform nonzero bounded complete-price gap")
    # The same paid sector can be toggled at either meter, retaining
    # the four visible decisions in the five-block implementation.
    counts=Counter()
    for mask in product((0,1),repeat=4):
        r=sum(w*x for w,x in zip((1,30,30,708),mask))
        if r==0:
            continue
        costs={}
        for e0,e15 in product((0,1),repeat=2):
            x,y=r+192*e15,r+192*e0
            delta=31*(x+y-2*r)
            costs[e0,e15]=delta
            a=F(8*(x-y),25*(x+y))
            v=F(y-x,2*(x+4*y))
            counts[(a==v==0,delta//5952)]+=1
            need((a==v==0)==(e0==e15) and (a==0 or a*v<0),"forward and inverse field tests")
        need(costs[0,0]<costs[0,1]==costs[1,0]<costs[1,1],
             "opposite extremizers for prefix and complete execution")
    need(counts==Counter({(True,0):15,(True,2):15,(False,1):30}),
         "price selection and equality of the two field weights")
    print("execution square 0/10, ordered vertex factor, lower heat",theta,float(tetra))
    print("execution all tails, unit rank bounds",*map(float,tails+[lower,upper]))
    print("execution full price per rank, two toggles",float(flo),float(fhi),float(2*5952*fhi))
    print("execution visible choices, unequal intermediate choices",counts[True,0],counts[False,1])
    # A stricter pulse inventory on the same full 234 input. Every pair
    # has four X, four Y and a central endpoint even on unreachable rows.
    def packet(f,g):
        return "XXY"+("YX" if f else "XY")+("YX" if g else "XY")+"Y"
    for f,g,m,s,i in product(range(2),range(2),range(4),range(2),range(3)):
        word=packet(f,g)
        need(word.count("X")==word.count("Y")==4,"balanced execution on every input")
        U=I
        for w in word:
            U=component(i,m,s,w)@U
        flip=m!=3 and (m+s)%3!=i and f==g
        need(np.array_equal(U,center if flip else I),"two independent local orders")
    # Reversing the order of each of two pairs also flips the price
    # preference between the same two stopping horizons. No noncommuting
    # claim here: the changed choices differ on a nested 5952-space.
    v=F(1,31)
    gain=(1-v)*(1+v**2)*(1-v**21)
    lag=(1+v)*(1+v**2)*(1+v**21)
    need(gain*tetra-lag*tails[1]>F(".000074") and lag*tails[0]<F(".00255"),
         "strict order for the two balanced pairs")
    # g=0,f=1 is XXYYXXYY, no bit-dependent Y in the old frames.
    # The remaining homogeneous blocks of (I,I-H) are 11 and 01.
    from math import prod
    n0=44
    up=F(7639320226,10**10)
    need(2*(1-lo)<up and sum(up**j/fac(j) for j in range(15))
         +up**15/fac(15)/(1-up/16)<F(215,100),"golden exponential for the restored edge")
    restore=4*31*33*up**5*F(215,100)/(22**6*prod(range(n0,n0+5)))
    restore+=31*265*F(215,100)*(up/22)**42/prod(range(n0,n0+42))
    err=F(984,10**16)
    need(restore<err,"one application of the 3--4 edge restoration and angular tail")
    brackets=[]
    for a in (1,0):
        word=packet(a,1)
        pair=record_series(15,word,terms=17,exact=True)
        val=record_series(15,word,terms=17)[0]
        need(float(pair[0])<val<float(pair[1]),"balanced real matrices and exact coefficient tail")
        trial=record_series(120,word,terms=8)[0]*254*255/BETA**2
        close(trial/record_response("XXXYYYXY"),1.,"same leading 6--7--8 response",.004)
        brackets.append(pair)
        print("execution balanced pure",word,*map(float,pair),val,trial)
    a,d=brackets
    inside=F(192,961)
    s0=(1-inside)*a[0]-2*err,(1-inside)*a[1]+2*err
    s1=s0[0]+inside*d[0],s0[1]+inside*d[1]
    ratio=s0[0]/s1[1],s0[1]/s1[0]
    need(0<s0[0] and F(".8002081706")<ratio[0]<ratio[1]<F(".8002081747"),
         "unequal full angular slopes with four X and four Y on every paid input")
    print("execution balanced angular slopes, ratio",*map(float,s0+s1+ratio))


def record_preference():
    """Full heat inequalities on all clock lengths. A two-edge comparison
    does not distinguish different signs on a single old axis. Four
    traversals of that same arrow are needed before choosing the role.
    """
    from itertools import combinations,product as it
    from fractions import Fraction as F
    from math import factorial as fac,isqrt
    B=10**30
    root=isqrt(5*B*B)
    lo,hi=F(root-B,2*B),F(root+1-B,2*B)
    beta,b=2*(1-hi),F(764,1000)
    need(lo*(1+lo)<1<hi*(1+hi) and b>2-2*lo,"golden bounds")
    n=(9,11,13)
    c=[F(1,35-i) for i in n]
    T=sum(n[i]*n[j]*c[i]*c[j] for i,j in it(range(3),repeat=2) if i!=j)+sum(
        n[i]*c[i]**2 for i in range(3))
    need(T<F(133,100),"all spatial contractions")
    def R(d,q):
        head=sum(b**j/fac(j) for j in range(q,17))+b**17/fac(17)/(1-b/18)
        return 4*T*head*(b/22)**(2*d)/(fac(d-1)*fac(d))/(1-(b/22)**2/(d*(d+1)))
    execution_price(n,c,lo,hi,beta,b,R)
    # s is the later of two changed slots at one end. The other
    # position is four steps earlier. The 3-pair path reaching
    # another Y has an ascent of length 3 with two required turns.
    short=(1+F(1,31**4))*R(2,2)
    from math import comb
    turns=sum(comb(h+3,5)*b**(h+6)/fac(h+5) for h in range(2,17))
    turns+=comb(20,5)*b**23/fac(22)/(1-b/15)
    mix=(1+F(1,31**2))*2*T*hi**2*turns/22**6
    six=R(3,6)/10+R(3,2)/31**4
    long=(1+F(1,31**4))*R(4,2)
    # Optional simultaneous alteration on the input. Its latest
    # changed Y is at least 10 levels earlier, even with k=1.
    past=(1+F(1,31**4))*R(1,2)/31**10
    gap2=[]
    gap4=[]
    for i,j in combinations(range(3),2):
        pair=n[i]*n[j]*c[i]*c[j]
        gap2.append(2*lo*c[i]*c[j]*pair*beta**4/fac(3))
        gap4.append(lo**2*(c[i]*c[j])**2*pair**2*beta**8/fac(7))
    need(min(gap2)>short+past and min(gap4)>mix+six+long+past,
         "strict decrease of whole heat on the same complete clock")
    # Independent algebraic check of all nonzero signed products:
    # q=U/V. The coefficient of sqrt(5) in a quadratic annihilator
    # requires 160704 times the linear term plus 555841 times the
    # quadratic term to vanish. Modulo two only the middle row remains.
    import sympy as sy
    p0=(sy.sqrt(5)-1)/2
    def score(i):
        r=p0*22*c[i]
        return 4*n[i]*13*c[i]/22*r**3/(1-r)
    t=sy.Rational(555841,321408)+sy.Rational(265837,4821120)*sy.sqrt(5)
    need(sy.simplify(score(1)-t*score(0))==0 and math.gcd(555841,160704)==1,
         "the signed products have no short rational relation")
    for x,y in it(((1,0),(0,1),(1,1)),repeat=2):
        need(any(j%2 for j in (x[0]*y[0],x[1]*y[0]+x[0]*y[1],x[1]*y[1])),
             "the middle product cannot vanish modulo two")
    print("record full price test two, four, mixed, six, longer, earlier",
          *map(float,(min(gap2),min(gap4),mix,six,long,past)))
    print("record margins before the common positive scale",float(min(gap2)-short-past),
          float(min(gap4)-mix-six-long-past))


def record_equal_signs():
    """Strict price preference among lifts with the same sharp role
    on the calibrated reversal. Compare the full heat, including all
    lengths, on the changed output block.
    """
    from itertools import combinations,product as it
    from fractions import Fraction as F
    from math import factorial as fac,comb,isqrt
    A=10**30
    v=isqrt(5*A*A)
    lo,hi=F(v-A,2*A),F(v+1-A,2*A)
    lb,b=2*(1-hi),2*(1-lo)
    n=(9,11,13)
    c=[F(1,35-i) for i in n]
    d=[x*y for x,y in zip(c,n)]
    # B_s conjugated by diag(sqrt(n_i*c_i)), so all loop
    # products simplify in the rational entries of this matrix.
    B=np.array([[d[j] if i!=j else F(0) for j in range(3)] for i in range(3)],dtype=object)
    P=[np.linalg.matrix_power(B,k) for k in range(8)]
    T=F(133,100)
    def R(j):
        head=sum(b**h/fac(h) for h in range(2,17))+b**17/fac(17)/(1-b/18)
        return 4*T*head*(b/22)**(2*j)/(fac(j-1)*fac(j))/(1-(b/22)**2/(j*(j+1)))
    def cost(i,j,x,y):
        return 2*x**3*y**8/fac(7)*d[i]*d[j]*(c[i]*c[j])**3*(1+y*d[3-i-j]/4)
    price={(i,j):cost(i,j,lo,lb) for i,j in combinations(range(3),2)}
    gap=min(price[0,2],price[1,2])-cost(0,1,hi,b)
    # Three up and three down. Lower and upper crossed pairs of
    # different zones have to be the very same unordered pair.
    remainder={k:F(0) for k in price}
    for h in range(4,8):
        for i,j in price:
            bound=F(0)
            for u in range(1,h):
                for v in range(1,h-u+1):
                    for r in range(h-u-v+1):
                        t=h-u-v-r
                        bound+=P[u][i,j]*P[v][j,i]*(r+1)*(t+1)*(
                            P[r][i,i]*P[t][j,j]+P[r][i,j]*P[t][j,i])
            remainder[i,j]+=bound*2*b**(h+6)*hi**2*(c[i]*c[j])**2/22**2/fac(h+5)
    rem=sum(remainder.values())-min(remainder.values())
    head=sum(b**h/fac(h) for h in range(2,17))+b**17/fac(17)/(1-b/18)
    def tail(q):
        # Choose two nonempty end groups of the unique monotone ascent.
        return T*hi**2*b**(q+6)*comb(q+3,5)/22**6/fac(q+5)/(1-b/(q-1))
    early=tail(8)+sum(T*hi**2*b**(h+6)*comb(h+3,5)/22**6/fac(h+5) for h in range(2,8))
    far=(F(1,31**2)+F(1,31**4))*early
    # At four vertical pairs, cut just before an ascent from a
    # lowest vertex. Range 3 or 4, hence at most seven choices in total.
    paths=0
    for w in it((1,-1),repeat=8):
        x=np.cumsum((0,)+w)
        if w[0]>0 and x[-1]==0 and x.min()==0 and x.max()>=3:
            paths+=int(x.max())-2
    need(paths==7,"vertical paths reaching two Y's three levels apart")
    E=7*(1+F(1,31**2)+F(1,31**4))*T*head*(b/22)**8/fac(7)
    above=F(31,8)*(1+F(1,31**2))*R(5)
    other=(1+F(1,31**4))*R(3)/31**8
    lost=rem+tail(8)+far+E+above+other
    need(lost<gap,"no other lift is as cheap in the full matched comparison")
    print("record true equality, orientation gap, other 6/8/long/input, margin",
          *map(float,(gap,rem,tail(8),far,E,above,other,gap-lost)))


def record_balance():
    """Two true sharp equality tests on identical histories. Use the
    same partition function for both blocks. Evaluate all original rows
    before taking any of the internal equations out.
    """
    from itertools import product as it
    B=record_vector("XYXY")
    for m,j in it(range(3),range(4)):
        if j==m:
            continue
        a=[int(m!=i) for i in range(3)]
        f=[int(j!=i) for i in range(3)]
        need(len({x^y for x,y in zip(a,f)})==2,
             "one stored object, including a new value outside the reference triple")
        if j==3:
            continue
        tr=3-m-j
        e=lambda i: -1 if i+m==1 and m<2 else 1
        chi=lambda i,j: 1 if i==j else -1
        need(all(e(i)==chi(m,i)*chi(2,i)*chi(2,m) for i in range(3)),
             "the price assignment is fixed also on the diagonal")
        d=sum(e(i)*B[1-i] for i in (0,1) if tr in (i,2))
        close(d,B[j]-B[m],"one and the same sign after the strict price test")
    x,dx,g,H=phase_bump_state(np.array([.48,.42,.57,.55]),np.array([.02,0.]))
    rows=phase_original_rows(x,dx)
    close(rows[1],0.,"the flat active ruler has no physical or auxiliary gradient")
    close(rows[:,16:64],0.,"all independent connection slots")
    close(rows[:,66:],0.,"all independent constraints")
    need(abs(rows[0,64])>.01 and abs(rows[0,0])>.0001,
         "nontrivial weak ruler on the same finite coefficients")
    C=record_response("earlier")/record_response("equal")
    for k in (15,60,120):
        n=2*k+14
        scale=(BETA/22)**8/math.prod(range(n,n+8))/31**2
        base=C*scale*n*(n+1)/((n+8)*(n+9))
        hyp=record_series(k,"earlier",terms=12)[0]/record_series(k,"equal",terms=12)[0]
        ratio=scale*hyp
        if k==15:
            need(0<ratio<1.e-28,"vanishing relative price already at fifteen true operations")
        if k==120:
            close(ratio/base,1.,"ratio at a longer genuine separation",.015)
        norm=np.linalg.norm(2*(ratio*rows[0]+rows[1])/(1+ratio),np.inf)
        print("record true equality ratios and all 74 on one active bump",k,
              ratio,base,norm,np.linalg.norm(rows.sum(axis=0),np.inf))
    # Minimax error bound is tight for the two scalar outputs.
    x=2/(1+ratio)
    close(abs(ratio*x-1)+ratio*abs(x-1),1-ratio,"one common normalization cannot repair this pair")
    # The exact interaction contrast has fixed distance from any
    # unitary confined to new letters already emitted at that vertex.
    i,j=spin_axes()
    close(np.linalg.norm(p*(np.eye(4)-i.T@j),2),p*np.sqrt(2),"uniform Gram gap")
    print("record lower bound to any common single-letter implementation",p/np.sqrt(2))


def record_blind():
    """On a fixed m a common unknown old name is not a reference.
    The raw displacement is a perfect first comparison, but two
    different truths can leave literally the same pair of new names.
    """
    from itertools import product as it
    G=scene.matrix.__globals__
    basis=G["NAMES"]
    def action(q):
        return np.eye(16,dtype=int)[:,[basis.index((b,G["mul"](g,q))) for b,g in basis]]
    e,i,j,k=map(action,G["Q"])
    z=i@i
    axes=i,j,k
    for m in range(3):
        for sharp in (False,True):
            leaves={}
            for g in range(16):
                for s,t,x,y in it(range(2),range(2),range(3),range(3)):
                    def name(s,x):
                        ans=(m+s)%3
                        diff=ans!=x
                        d=(z if diff else e) if sharp else axes[x].T@axes[ans]
                        need((d[g,g]==1)==(not diff),"same first predicate on every name")
                        return int(np.argmax(d[:,g])),diff
                    a,b=name(s,x)
                    c,d=name(t,y)
                    leaves.setdefault((a,c),set()).add(b^d)
            ambiguous=sum(len(c)>1 for c in leaves.values())
            need((ambiguous==0)==sharp,"agreement of two verdicts is a stronger physical question")
    print("record agreement of two verdicts on each unknown name separates displacement from the central action")


def record_schedule():
    """Independent contraction for a repeated sharp question of arbitrary
    length. Compute the relative changes from the actual products first.
    D includes unknown lifts and all presentations, not just m=i.
    """
    a,b=[M.astype(int) for M in spin_axes()]
    R=(a,b,a@b)
    I=np.eye(4,dtype=int)
    n=np.array([9,11,13])
    r=22*p/(35-n[:2])
    d=13*n[:2]/(22*(35-n[:2]))
    def profile(w,m,s,i):
        x=R[(m+s)%3]
        y=R[i]
        if w in ("equal","earlier","signed"):
            t=R[m] if w=="earlier" else y
            if w=="signed" and i+m==1 and m<2:
                t=-y
            h=x@R[m]
            return [x,t,-x@R[m]@x.T,y,-I,t,h.T,y]
        return [x if t=="X" else I if t=="C" else y for t in w]
    def from_comparisons(w,m):
        # Use only equality of two names after a single altered current
        # reference. The old name is the same but unknown in the two
        # queries. All four coordinate columns give the same answers.
        def name(s,where,replacement):
            base=profile(w,m,s,2)
            if where is not None:
                base[where]=profile(w,m,s,replacement)[where]
            X=I
            for op in base:
                X=op@X
            return X
        def same(a,b):
            q=np.all(a==b,axis=0)
            need(q.min()==q.max(),"the old name is not supplied")
            return int(q[0])
        width=len(profile(w,m,0,2))
        mask=None
        y=np.ones((2,width,2),dtype=int)
        for s in (0,1):
            base=name(s,None,0)
            for i in (0,1):
                words=[name(s,j,i) for j in range(width)]
                active=[j for j,g in enumerate(words) if not same(g,base)]
                if mask is None:
                    mask=active
                need(active==mask,"same actual reference positions")
                for j in active:
                    y[s,j,i]=2*same(words[j],words[active[-1]])-1
        change=y[0]!=y[1]
        first=max(j for j in mask if np.any(change[j]))
        score=0.
        for i in range(2):
            if not change[first,i]:
                continue
            total,k=0.,0
            sign=1
            for j in range(first,width):
                if j in mask:
                    k+=1
                    sign*=y[0,j,i]
                digit=0 if k%2 else (-1)**(k//2)*sign
                total+=digit*r[i]**(j-first+1)
            total+=digit*r[i]**(width-first+1)/(1-r[i])
            score+=4*d[i]*total
        return width-first-1,score
    def assess(w):
        scores=[]
        for m in range(3):
            ops=[]
            for s in range(2):
                step=np.array([profile(w,m,s,i) for i in range(3)])
                acc=I
                adj=[]
                for row in step.transpose(1,0,2,3):
                    after=row[2]@acc
                    adj.append(after.T@row@acc)
                    acc=after
                for i in range(3):
                    total=I
                    for A in step[i]:
                        total=A@total
                    need(np.array_equal(total,I if (m+s)%3==i else -I),
                         "true comparison of one subject is independent of the schedule")
                ops.append(np.array(adj))
            cols=np.array(ops)[:,:,:2]
            pulse=np.where(np.any(cols[0,:,0]!=I,axis=(1,2)))[0]
            bits=np.sum(cols[0]*cols[1],axis=(-1,-2))
            need(np.all(abs(bits)==4),"same projective query on every use")
            changes=bits[pulse]!=bits[pulse[-1]]
            j=np.where(np.any(changes,axis=1))[0][-1]
            start=pulse[j]
            D=0.
            for i in range(2):
                if not changes[j,i]:
                    continue
                rot=I
                u=0.
                for k,V in enumerate(cols[0,start:,i],1):
                    rot=V@rot
                    u+=np.trace(rot)*r[i]**k
                u+=np.trace(rot)*r[i]**(k+1)/(1-r[i])
                D+=d[i]*u
            scores.append((len(step[0])-start-1,D))
            close(np.array(from_comparisons(w,m)),np.array(scores[-1]),
                  "the whole leading price coefficient is recovered from binary comparisons alone")
        dist=min(j for j,v in scores)
        return dist,sum((n[i]-1)*v**2 for i,(j,v) in enumerate(scores) if j==dist)/13
    for w,a in (("XYXY",2),("YXYX",3),("XYXXXYYY",6),("XXXYXYYY",4),("XXXYYYXY",2),
                ("equal",2),("signed",2),("earlier",4)):
        dist,S=assess(w)
        need(dist==a,"position of last change in the calibrated conjugation")
        close(S,record_response("XYXY" if w=="YXYX" else w),
              "the general repeated query coincides with the separate physical formulas")
        print("record full order at the first real return",w,dist,S)


def record_field_rows(observed, scale, gain, h, complete, solution, inspect):
    # Observed comes from the unmerged ordered matrices of the same 16
    # names; X,D and both A are still independent. Only the linear heat
    # term is tested numerically on the refining fields here.
    raw=observed[:,:,0]/(16*scale*4*gain*h*h)
    weights=np.array([[1.,1.],[2./3,4./3],[0.,2.]])
    separated=np.einsum("ka,raj->krj",weights,raw)
    close(separated[:,0],separated[:,1],"history selection, all 74 variations in both name codes",3.e-10)
    close(separated[0],complete,"stationary visible source, common scale",3.e-10)
    close(separated[2],2*raw[:,1],"limit even when the first equation loses its gain")
    close(separated[1],(2*complete+separated[2])/3,"unequal source before internal reduction",3.e-10)
    if solution:
        need(min(np.linalg.norm(separated[1,:,:16],axis=1))>.01,
             "asymmetric history selection detected on a nonvacuum frame")
        print("recheck real 74 rows, h, common maximum and unequal frame",
              h,np.max(abs(separated[0]-complete)),np.linalg.norm(separated[1,:,:16],axis=1))
    for x,y in ((769,961),(123,155),(833,897)):
        a0,a1=2*x/(x+y),2*y/(x+y)
        together=np.einsum("a,raj->rj",np.array([a0,a1]),raw)
        close(together[0],together[1],"paired gates on both original old-name lifts",3.e-10)
        close(together,a0*complete+(a1-a0)*raw[:,1],"correct clock before eliminating 32 internal rows",4.e-10)
        if solution:
            defect=np.linalg.norm(together[:,:16],axis=1)
            need(min(defect)>.0001,"field residual under the changed full slope")
            label="program" if (x,y)==(833,897) else "arity"
            print(label,"refined 74 rows h, rank ratio and both frame residuals",h,x,y,*defect)
    weighted=record_weights()
    currents=np.einsum("ka,raj->krj",weighted,raw)
    avg=np.mean(weighted[:2],axis=1)
    ok,unequal=currents[:2]/avg[:,None,None]
    close(ok,complete,"one record, both complete name codes, 74 original rows",3.e-10)
    close(currents[2],0.,"the flat record never has a field denominator")
    close(currents[3]/weighted[3,0],complete,"same required current comparison on both rulers",3.e-10)
    close(unequal[0],unequal[1],"same two uncalibrated terms in both old codes",3.e-10)
    paired=currents[4:]/np.mean(weighted[4:],axis=1)[:,None,None]
    close(paired[0],complete,"same eight movements on one record, all original variations",3.e-10)
    close(paired[1,0],paired[1,1],"two unequal current comparisons on exactly the two old codes",3.e-10)
    if solution:
        need(min(np.linalg.norm(unequal[:,:16],axis=1))>.01,
             "the nonvacuum solution detects unequal tests")
        need(min(np.linalg.norm(paired[1,:,:16],axis=1))>.002,
             "the nonvacuum solution detects the two different assignments on the eight present movements")
        print("record solution h, common error, unequal frame (four and eight)",h,
              np.max(abs(ok-complete)),np.linalg.norm(unequal[:,:16],axis=1),
              np.linalg.norm(paired[1,:,:16],axis=1))
    if inspect:
        print("record all 74 with full and zero currents", h,
              np.max(abs(ok-complete)),np.max(abs(currents[2])),np.max(abs(paired[0]-complete)))


def record_trials():
    record_limits()
    picked=record_weights()
    ratio=picked[1]/np.mean(picked[1])
    print("record gain constants before the scale of the actual clock",picked)
    matched=picked[5]/np.mean(picked[5])
    print("record unbalanced Einstein coefficients",1.5*ratio,1.5*matched)
    # Every counted slot is an actual action. Choose the 15 operations
    # on the 32 old names of the two real programs. Compare both senses
    # of traversal, with each of the two charged confirming readers.
    pair_intervals={}
    for word in ("XYXY","XYXXXYYY","live","earlier","equal","signed"):
        for forward in ((False,True) if word in ("XYXY","XYXXXYYY") else (False,)):
            b,L,N,offsets=record_clock(15,word,forward)
            d=32*sum(31**j*2**(int(j>=N-9)+int(j>=N-4)) for j in range(N+1))
            feedback=-3*(d-128*31**N)*math.log1p(-z*p**2)
            print("record clock, direction, L,N, all states per vertex, full feedback",
                  word,forward,L,N,d,feedback)
            S=record_series(15,word,forward,terms=16)[0]
            lo,hi=record_series(15,word,forward,terms=16,exact=True)
            need(lo<S<hi and (hi<0 if forward else lo>0) and hi-lo<abs(lo)/4000,
                 "proved sign of the whole derivative for the real fifteen actions")
            if word in ("earlier","equal"):
                pair_intervals[word]=(lo,hi)
            n=2*L+2
            logK=math.log(2*n)-BETA+n*math.log(BETA)-math.lgamma(n+1)-2*L*math.log(22)
            bounds=[(logK+(b-1)*math.log(31)+math.log(float(s)*32*p**3/(BETA*k*d)))
                    /math.log(10) for s,k in zip(sorted([abs(lo),abs(hi)]),(425,359))]
            print("record full derivative factor and log10 price difference",
                  word,forward,float(lo),float(hi),bounds)
    from fractions import Fraction as F
    bottom,top=pair_intervals["earlier"],pair_intervals["equal"]
    ratios=[F(1,31**2)*(q/22)**8/math.prod(range(44,52))*bottom[i]/top[1-i]
            for i,q in enumerate((F(763932,10**6),F(763933,10**6)))]
    need(F(59,10**31)<ratios[0]<ratios[1]<F(60,10**31),"strict two-block gain ratio")
    print("record exact bounds for two true comparisons",list(map(float,ratios)))
    for word in ("XYXY","XYXXXYYY","XXXYXYYY","live","earlier","equal","signed"):
        # Long words here test coefficient extraction, not the cost of
        # preparing fields. For forward w=8 avoid rounding a very small
        # residual multiplied by the tenth rising factorial.
        for forward in ((False,True) if word=="XYXY" else (False,)):
            d=2+2*record_clock(120,word,forward)[3][0] if forward else 2
            S,C,W=record_series(120,word,forward,terms=12)
            expect=record_response(word,forward)
            close(C[d]/expect,1.,"two independently contracted ends of a single mark",2.e-7)
            close(S/(W[d]*expect),1.,"large-length charged series",.012)
            print("record k=120 finite leading, scaled series, analytic limit",
                  word,forward,C[d],S/W[d],expect)
        if word not in ("signed","equal"):
            old=record_series(15,"held" if word=="live" else word,left=(0,1,2),terms=8)[1]
            close(old,0.,"no angular coefficient for an unchanged role")
    for left,right in (((2,0,1),(2,0,1)),((2,0,1),(1,2,0)),((1,0,1),(1,2,1))):
        S,C,W=record_series(120,left=left,right=right,terms=6)
        expect=record_response(left=left,right=right)
        close(C[2]/expect,1.,"unmatched tests with all three first sectors and real multiplicities",2.e-7)
    S,C,W=record_series(120,"live",left=(2,0,1),terms=6)
    close(C[2],picked[5,1],"opposite permutation, eight movements on each contact",2.e-7)
    print("record nonvacuum 00 residual at 1.21",
          *[(1/3-1.5*(r[0]+49*r[1])/225)/1.21**2 for r in (ratio,matched)])
    # The independent equations before contraction.
    x,dx,g,H=phase_bump_state(np.array([.48,.42,.57,.55]),np.array([.02,.02]))
    E=phase_original_rows(x,dx)
    s=E.sum(axis=0)
    close(s[16:64],0.,"the two internal connections and the common one")
    close(s[66:],0.,"independent multiplier equations")
    y=s[64:66]*(p-x[64:66]**2)/(4*a)
    close(y,3*.02*np.trace(product(scene.eta,H)),"physical field directions")
    need(min(abs(y))>.01 and abs(s[0])>.0001,"both field rows and one coframe direction")
    close(.5*s[0],E[0,0],"both rulers contribute to the time-frame variation")
    # Integrated probes, per unit amplitude and its square, on the common scale.
    from fractions import Fraction as F
    fac=math.factorial
    J=F(16**12*fac(24)**2,fac(49))**3*F(16**12*144*fac(22)**2,fac(45)*47)
    target=np.array([float(6*J),float(6*J),float(12*J)])
    print("record integrated tests per amplitude and square",target,
          "vs orientation only",target*picked[2,0])
    print("record unequal tests, common normalization",target*[ratio[0],ratio[1],1.],
          target*[matched[0],matched[1],1.])


def recheck_nominal(programs,axes,P0,T0):
    """Use only the actual t=1 part of the original 15 operations.
    A wrong certificate in the odd sector cannot be hidden by the
    inaccessible label or by a mixture of the ready columns."""
    from itertools import product as it
    I=np.eye(32,dtype=int)
    Z=axes[0]@axes[0]
    odd=(I-Z)/2
    names=[u@v for v in (I,)+axes for u in (I,Z)]
    errors=[]
    for W in programs:
        ready=product(I-T0,W,P0,odd)
        charge=np.sum(ready**2)
        need(charge>0,"the actual wrong-port component contains the spin sector")
        for j,op in enumerate(names):
            # The comparison travels backwards at the exit. The two
            # signs accepted by the two readers are opposite on E_-.
            wrong=2*p**6*np.sum(product(I-Z@op.T,ready)**2)
            close(wrong,2*p**6*charge*(4 if j==0 else 0 if j==1 else 2),
                  "false acceptance seen on the same preparation and old actions")
            if j!=1:
                errors.append(wrong)
        # The same actual two actions, now with only three subjects.
        # m supplies the context. For all x,i, including the third x
        # never requested by the work bit, the verdict is equality.
        for m in range(3):
            j,k=(m+1)%3,(m+2)%3
            def encode(x):
                return (axes[m],Z@axes[m],axes[k])[(x-m)%3]
            table={}
            for x,i in it(range(3),repeat=2):
                T=axes[i].T@encode(x)
                table[x,i]=T
                # On sharp old names this reads the group displacement
                # using only the internal beginning and mark.
                ok=(np.diag(T)+np.diag(axes[k].T@T))
                need(np.all(ok==int(x==i)),"three subjects and a contextual first test")
            need(np.array_equal(table[m,m].T@table[m,k],table[j,m].T@table[j,k]),
                 "the relative displacement is the same for two different verdict pairs")
            def verdict(x,i):
                return not np.array_equal(table[x,i],I) and not np.array_equal(table[x,i],axes[k])
            need((verdict(m,m)^verdict(m,k))!=(verdict(j,m)^verdict(j,k)),
                 "the two verdict pairs differ")
            need(np.array_equal(table[j,m].T@table[m,m],table[j,k].T@table[m,k]) and
                 (verdict(m,m)^verdict(j,m))!=(verdict(m,k)^verdict(j,k)),
                 "same obstruction with the actual s=0, t=1 and a single common reference")
            # The actual nominal trial with both ports and one common
            # old m. The two contacts are implemented in chronological
            # order using the very same W and its unprepared columns.
            A=axes[m]@P0+encode(j)@(I-P0)
            D=axes[m]@T0+encode(j)@(I-T0)
            for i in range(3):
                work=product(D.T,axes[i],W,axes[i].T,A)
                expected=product(T0,W,P0)+product(I-T0,W,I-P0)
                ordinary=expected+product(Z,W-expected)
                close(work,ordinary,"all columns pass through both active contacts")
                for sign,Q in ((0,Z),(1,I)):
                    R=2*p**6*np.sum((W-product(Q,work))**2,axis=0)
                    actual=8*p**6*np.sum(product(odd,expected if sign==0 else W-expected)**2,axis=0)
                    close(R,actual,"same two nominal certificates on every basis name")
                # Frame transport is valid separately on each retained
                # component, for every right action including the blank.
                for U in (axes[i],Z):
                    J=product(programs[1],programs[0].T)
                    close(product(J,U),product(U,J),"no variation in the complete price")
        # The six-subject alternative is exact on all sharp old names,
        # including the nominal verdict. It violates pairwise descent.
        for m in range(3):
            u=[axes[i].T@v@axes[m] for v in (I,Z) for i in range(3)]
            truth=[int(np.array_equal(v,I)) for v in u]
            need(truth.count(1)==1 and truth[m]==1 and np.array_equal(u[m+3],Z),
                 "genuine comparison when the negative lift is a distinct subject")
            i=(m+1)%3
            need(np.array_equal(u[m].T@u[i],u[m+3].T@u[i+3]) and
                 (truth[m]^truth[i])!=(truth[m+3]^truth[i+3]),
                 "two different answers with the same relative displacement")
    # No permutation assumption on the three changed subjects.
    for t in it(*[tuple(i for i in range(3) if i!=m) for m in range(3)]):
        for B in it(range(4),repeat=3):
            if all(B[i]==B[t[i]] for i in range(3)):
                need(len(set(B))==1,"nominal edges connect all three roles")
    print("recheck actual 15 operations, smallest false positive mass except for Z",
          min(errors),"three-subject contextual and six-subject controls")


def recheck_handoff(programs,axes,P0,T0):
    """A single eight-call contact. At 5 and 7 the third input at
    fixed delay is M4 and M6. The inverted contact reuses the same
    two inputs. These can be noncommuting choices on one archive."""
    from itertools import product as it, permutations
    I=np.eye(32)
    Z=axes[0]@axes[0]
    odd=(I-Z)/2
    J=np.eye(2)
    F=np.diag([1.,0.])
    H=np.array([[9.,12.],[12.,16.]])/25
    need(np.linalg.norm(F@H-H@F)>.6,"genuinely noncommuting controls")
    # Execute the original eight calls, with no extra moves or flags.
    # The three true reference cases include a hidden second port.
    def contact(A,B,X,Y):
        x,y=np.kron(J,X),np.kron(J,Y)
        u=np.kron(J-A,X)+np.kron(A,Y)
        v=np.kron(J-B,Y)+np.kron(B,X)
        return word_product([x,x,x,y,u,y,v,y])
    norm=[]
    for W in programs:
        T=product(I-T0,W,P0,odd)
        const=4*p**6*np.sum(T*T)
        need(const>0,"the actual t=1 port carries the odd sector")
        norm.append(float(const))
        for i,r in it(range(3),repeat=2):
            j=(i+1)%3
            X,Y=axes[i],axes[r]
            Xexit=product(axes[i],T0)+product(axes[j],I-T0)
            truth=(i!=r)^(j!=r)
            for A,B in ((F,F),(H,H),(F,H),(H,F),(0*J,J),(J,0*J)):
                entry=contact(A,B,X,Y)
                other=contact(A,B,Xexit,Y)
                blank=contact(A,B,Z,Y)
                work=np.kron(J,W)
                close(product(blank.T,work,blank),work,"blank contact cancels on the full work")
                U=product(other.T,work,entry)
                close(product(np.kron(J,T0),work-U,np.kron(J,P0)),0.,
                      "no false negative when the exit question is unchanged")
                err=product(np.kron(J,I-T0),work-product(np.kron(J,Z if truth else I),U),
                            np.kron(J,product(P0,odd))).reshape(2,32,2,32)
                gram=2*p**6*np.einsum("aibj,aicj->bc",err,err)
                close(gram,const*product((B-A).T,B-A),"quadratic error of the paid confirmations")
                if np.array_equal(A,B):
                    close(product(np.kron(J,I-T0),work-product(np.kron(J,Z if truth else I),U),
                                  np.kron(J,P0)),0.,"the even sector also passes")
    sizes=(9,11,13)
    dims=np.array(sizes)-1
    # In an orthonormal basis of W_i all 31 coordinates are retained.
    Hcols=[]
    starts=np.cumsum([1]+list(dims))
    for i,n in enumerate(sizes):
        V=np.zeros((n,31))
        V[:,0]=a
        for j in range(1,n):
            t=p*math.sqrt(n/((n-1)*j*(j+1)))
            V[:j,starts[i]+j-1]=t
            V[j,starts[i]+j-1]=-j*t
        gamma=p-p*p/(n-1)
        close(product(V,V.T),(1-gamma)*np.eye(n)+gamma,"actual h_x Gram matrix")
        Hcols.append(V)
    frame=np.vstack(Hcols)
    need(np.linalg.eigvalsh(product(frame.T,frame)).min()>p*p,
         "the initial columns span the entire second cell")
    # On W_i tensor W_i the simultaneous permutation average is
    # the projection onto the normalized identity. On a mixed pair
    # carrying just one W_i the average vanishes. Check the central
    # projections D_i D_j on the actual 31^2 coordinates.
    mask=np.zeros((3,31))
    for i in range(3):
        mask[i,starts[i]:starts[i+1]]=1.
    def central(i):
        v=mask[i]
        diag=1-np.kron(1-v,1-v)
        line=np.diag(v).ravel()/math.sqrt(dims[i])
        return diag,line
    for i in (0,1):
        d1,v1=central(i)
        d2,v2=central(2)
        close([np.sum(v1*v2),np.linalg.norm(v1*d2),np.linalg.norm(v2*d1)],0.,
              "the invariant identity tensors drop from the product")
        e=np.kron(mask[i],mask[2])+np.kron(mask[2],mask[i])
        close(d1*d2,e,"the central projector is precisely the two ordered sectors")
        need(int(sum(e))==(192,240)[i],"central ranks on the full controller")
    # Each of the three horizontal windows uses the same B_s^2.
    spatial=np.zeros((33,33))
    U=np.zeros((33,3))
    start=np.cumsum([0]+list(sizes))
    for i,n in enumerate(sizes):
        si=slice(start[i],start[i+1])
        U[si,i]=1/math.sqrt(n)
        for j,m in enumerate(sizes):
            if i!=j:
                spatial[si,start[j]:start[j+1]]=1/math.sqrt((35-m)*(35-n))
    recheck_thermal(spatial,frame,U,sizes)
    arity_probe(programs,axes,P0,T0,frame)
    coverage_fixed()
    coverage_uncut(spatial,frame,U,sizes)
    coverage_readback(spatial,frame,sizes)
    coverage_flags(programs,axes,P0,T0,Hcols)
    D=product(U.T,spatial,spatial,U)
    close(product(spatial,spatial),product(U,D,U.T),"all intermediate vertices summed coherently")
    need(D.min()>0,"every horizontal amplitude, including return to a zone")
    count=record_clock(15,"XXXYXYYY")[2]-15
    need(count==27,"M5 through the cell immediately before the final contact birth")
    weights={}
    extended=0.
    # For a common control on M235 or M245 the reduced frame is
    # diagonal in this basis after summing over the prepared vertices.
    reach=np.zeros((31,31,31))
    gap=1.
    for i,r in it(range(3),repeat=2):
        # A single coherent pair, not nine independent sector trials.
        th=sum((D[r,j]*D[j,i]/sizes[j])*product(V.T,V) for j,V in enumerate(Hcols))
        w=np.r_[p*np.sum(D[r]*D[:,i]),
                np.repeat(p*p*D[r]*D[:,i]/dims,dims)]
        close(th,np.diag(w),"full Schmidt coefficients on M3 and M4")
        need(w.min()>0,"the previous cell is paired with a full partner")
        V=Hcols[r]
        # Contract the other 26 copies of the same h_y before squaring.
        density=product(V.T,product(V,V.T)**(count-1),V)/sizes[r]**2
        slots=[0]+list(range(starts[r],starts[r+1]))
        smallest=np.linalg.eigvalsh(density[np.ix_(slots,slots)]).min()
        need(smallest>p**4/13**2,"uniform positivity including the common blank")
        gap=min(gap,smallest)
        fir=product(Hcols[i].T,Hcols[i])
        close(fir,np.diag(np.diag(fir)),"first input of the common triple")
        close(density,np.diag(np.diag(density)),"fifth input of the common triple")
        pair=product(th,th.T)
        close(pair,product(th.T,th),"either partner can be retained")
        reach+=(D[i,r]/sizes[i])**2*np.einsum(
            "i,j,k->ijk",np.diag(fir),np.diag(pair),np.diag(density))
        for x in Hcols[i]:
            pref=(D[i,r]/sizes[i])**2
            # The two stationary masks are D0 D2 and D1 D2. Their
            # supports are disjoint. Compute the cost of interchanging
            # them inside the same verdict in units of the odd prefactor.
            for j in range(3):
                if i!=j and 2 in (i,j):
                    extended+=pref*p*p*np.sum(w[starts[j]:starts[j+1]]**2)*np.trace(density)
            for j in range(3):
                if len({i,j,r})!=3:
                    continue
                pr=pref*np.sum(x[starts[i]:starts[i+1]]**2)
                pr*=np.sum(w[starts[j]:starts[j+1]]**2)
                pr*=np.trace(density[starts[r]:starts[r+1],starts[r]:starts[r+1]])
                weights[i,j,r]=weights.get((i,j,r),0.)+pr
    need(set(weights)==set(permutations(range(3))) and min(weights.values())>0,
         "all formerly invisible directions appear in the original two readouts")
    all3=sum(weights.values())
    hidden=sum(np.einsum("i,j,k->ijk",mask[i],mask[j],mask[k]) for i,j,k in permutations(range(3)))
    need(hidden.sum()==5760 and reach.min()>0,"full range for M235 and M245")
    close(np.sum(hidden*reach)/all3,1.,"all hidden sectors tested in both choices")
    coverage_contact(programs,axes,P0,T0,contact,Hcols,D,mask,count,reach)
    # On M234 and M345 the equal-zone pair occupies two input
    # positions. The projector onto three distinct marks has zero mass.
    for j in range(31):
        need(not hidden[:,j,j].any() and not hidden[j,j,:].any(),"both consecutive triples miss H")
    print("recheck fixed addresses 235,245: full frame, least eigenvalue and weight on H",
          reach.size,reach.min(),np.sum(hidden*reach))
    cyclic=sum(v for (i,j,r),v in weights.items() if j==(i+1)%3)
    need(0<cyclic<all3 and extended>0,"both unequal laws fail in the same pairs of slots")
    print("recheck same-clock transfer, odd scales on both true programs, least density",norm,gap)
    print("recheck summed false mass on the odd input, cyclic, full, two active masks",
          [[float(v*scale) for v in (cyclic,all3,extended)] for scale in norm])



def coverage_contact(programs,axes,P0,T0,contact,Hcols,D,mask,count,unconditional):
    """One change of reader, at the inverse fifth gate. Each contact
    uses its OWN first Y record, including after a changed question."""
    from itertools import product as it
    from functools import lru_cache
    I=np.eye(32)
    Z=axes[0]@axes[0]
    odd=(I-Z)/2
    J=np.eye(2)
    A=np.diag([1.,0.])
    B=np.array([[9.,12.],[12.,16.]])/25
    R=np.array([[0.,1.],[1.,0.]])
    K=(J-A)@(J-B)+A@B
    change=A-B
    def full_projection(X):
        return np.kron(X,I)
    def apply(C,Y):
        return np.kron(C,Y)
    def norm(E):
        E=E.reshape(2,32,2,32)
        return np.einsum('aibj,aicj->bc',E,E)
    # Check the full matrix of error masses, including both signs,
    # when the operators do not commute. The blank path is not reset.
    for W in programs:
        for i,r,rp,t in it(range(3),range(3),range(3),range(2)):
            X,Y,Xt,Yp=axes[i],axes[r],axes[(i+t)%3],axes[rp]
            T=product((I-T0 if t else T0),W,P0,odd)
            weight=np.sum(T*T)
            need(weight>0,"both true work outcomes are present")
            initial=contact(A,A,X,Y)
            star=contact(B,A,Z,Yp)
            for V in (J,R):
                go=contact(V@B@V.T,V@A@V.T,Xt,Yp)
                diff=int(i!=r)^int((i+t)%3!=rp)
                err=product(go.T,apply(J,T),initial)-(-1)**diff*product(star.T,apply(J,T))
                need(np.linalg.norm(A@B-B@A)>0,"two distinct noncommuting controls")
                if (i+t)%3==rp:
                    predicted=2*change.T@change
                else:
                    gap=V@K.T@V.T-K.T
                    moved=V@change@V.T
                    predicted=gap.T@gap+change.T@change+moved.T@moved
                close(norm(err)/weight,predicted,"one surviving handoff and both old lamps")
    def issue(i):
        return i,(i+2)%3,(i+1)%3
    # A retained blank or any compatible M2 permits the exchange.
    # The record at the first Y of this contact is r or blank.
    def control(owner,m,t,h2,h3,h4,q):
        last=q if m!=3 and t and h2 in (3,m) else h4
        return int((h2,h3,last)!=issue(owner))
    @lru_cache(None)
    def run(m,t,r,f,g):
        X=Z if m==3 else axes[(m+t)%3]
        Y=axes[r]
        return word_product([X,X,X,Y,Y if f else X,Y,X if g else Y,Y])
    # All holders of either position, also two different questions.
    # On any histories in the stated algebra H(234) is absent.
    for m,t,r,h2,h3,h4 in it(range(4),range(2),range(3),range(4),range(4),range(4)):
        if len({h2,h3,h4})==3 and 3 not in (h2,h3,h4):
            continue
        for q,u,v in it((r,3),(0,2),(0,2)):
            f=control(u,m,t,h2,h3,h4,q)
            g=control(v,m,t,h2,h3,h4,q)
            sign=int(m!=3 and (m+t)%3!=r)
            need(np.array_equal(run(m,t,r,f,g),Z if sign else I),
                 "whole old record, either holder, every true subject")
            if not f or not g:
                need(m!=3 and t==1 and h2==m and r==(m+1)%3,
                     "a differing call can only occur at identical axes")
    # Keep the two normalised hypotheses separate. Effective exposure
    # takes place only at a contrast of the actual two pulses.
    raw=np.zeros((31,31,31))
    tested=np.zeros_like(raw)
    for i,r in it(range(3),repeat=2):
        col=Hcols[r]
        density=product(col.T,product(col,col.T)**(count-1),col)/len(col)**2
        pair=sum((D[r,j]*D[j,i]/len(Y))*product(Y.T,Y) for j,Y in enumerate(Hcols))
        first=product(Hcols[i].T,Hcols[i])
        full=(D[i,r]/len(Hcols[i]))**2*np.einsum(
            "i,j,k->ijk",np.diag(first),np.diag(pair@pair.T),np.diag(density))
        raw+=full
        if r!=(i+1)%3:
            tested+=full
    close(raw,unconditional,"same input, same ordinary Y marker at the other end",1.e-22)
    expected=sum(np.einsum("i,j,k->ijk",mask[i],np.ones(31),mask[(i+1)%3])
                 for i in range(3))
    need(raw.min()>0 and int(expected.sum())==9176,"full marginal includes every direction")
    good=expected==0
    need(tested[good].min()>0 and abs(tested[~good]).max()<1.e-31,
         "only the cross-question frame misses W_i tensor M tensor W_tau(i)")
    weights=[]
    for owner in (0,1,2):
        a0,b0,c0=issue(owner)
        h=np.einsum("i,j,k->ijk",mask[a0],mask[b0],mask[c0])
        need(h.sum()==960 and (h*expected).sum()==960,"all affected sectors invisible")
        weights.append(float((raw*h).sum()))
    # One changed Y in a contact distinguishes the actions on the
    # actual triple. It no longer constitutes a single constant question.
    for i in (0,2):
        r=(i+1)%3
        X=axes[r]
        other=axes[i]
        same=word_product([X]*8)
        for slot in (4,6):
            altered=word_product([other if j==slot else X for j in range(8)])
            close(product(odd,(altered-same).T,altered-same,odd),2*odd,
                  "one changed axis has a measurable noncentral effect")
    print("coverage all active wires, tested rows on t=1, three positive but silent masses",
          raw.size,int(good.sum()),weights)
    print("coverage actual t=1 density lower bounds before the common positive factors",
          raw.min(),tested[good].min())


def coverage_readback(B,H,sizes):
    """The same lamp and an actual return to the incomplete comparison.
    The accepted branch is fixed only on its true diagonal inputs.
    The three-cell rank is computed on the old births, never on a
    freely prepared memory. A first-only return serves as a control."""
    idx=np.repeat(np.arange(3),sizes)
    b=product(B,B)
    e=np.eye(31)[0]
    I=np.eye(31)
    Q=I-np.outer(e,e)
    t=(H-a*e)/p
    lam=2*p**3
    positive=[]
    triangular=[]
    fields=product(b,b)
    mn=1.
    for y,ty in enumerate(t):
        h=H[y]
        k=p*e+a*ty
        n=p*e-a*ty
        v=a*e-p*ty
        U=Q-np.outer(ty,ty)
        plus=np.outer(k,k)+p*U
        minus=np.outer(n,n)+p*U
        no=I-lam*(plus+minus)
        close(product(minus,h[:,None]),0.,"a true T0 has no negative response")
        close(np.linalg.eigvalsh(minus),[0.]+[p]*29+[1.],"one-dimensional refusal-free kernel")
        close(plus+minus,2*(p*p*np.outer(e,e)+p*Q),"sum of the two actual lamp effects")
        need(np.linalg.eigvalsh(no).min()>0,"both rejections retained")
        good=np.outer(h,k)+a*U
        cut=np.outer(e,k)+a*U
        first=np.outer(k,k)+a*U
        for X in (good,cut,first):
            close(product(X.T,X),plus,"three distinct updates, one and the same response")
        close(product(good,h[:,None]),2*a*p*h[:,None],"truth on the next use")
        for bad in (cut,first):
            xx=product(bad,h[:,None])
            err=lam*lam*float(product(xx.T,minus,xx)[0,0])
            need(err>0,"a true first answer can be lost on its own immediate recheck")
            mn=min(mn,err)
        close(product(np.outer(e,n).T,np.outer(e,n))+p*U,minus,
              "the other completion and the same positive response")
        close(product(plus,v[:,None]),0.,"plane complement is lost on success")
        positive.append(good)
        triangular.append(cut)
        close(product(good,e[:,None])[:,0],p*h,"one new letter on the blank branch")
    # No update on just the measured pair can restore the first h_y
    # on success for an entire zone. The pair signals sum to zero,
    # whereas the Gram matrix of the desired first factors is positive.
    signal=np.einsum("ij,k->ijk",t,e)+np.einsum("j,ik->ijk",e,t)
    for i in range(3):
        hh=H[idx==i]
        close(signal[idx==i].sum(axis=0),0.,"the sum is zero before every common output isometry")
        need(np.linalg.eigvalsh(product(hh,hh.T)).min()>0.,
             "independent original letters cannot have that relation")
    # A conditional return need not act by its own positive effect.
    # Derive the compressed effects from the actual exchange on L.
    eye=np.eye(62)
    swap=np.roll(eye,31,axis=0)
    for h in H:
        y=(h-a*e)/p
        c=np.vstack((p*np.outer(y,e),a*Q))
        for sign in (-1.,1.):
            w=p*e+sign*a*y
            need(np.linalg.norm(w)>0.,"real normalized even/odd pair")
            close(product(c.T,(eye+sign*swap),c),np.outer(w,w)+p*(Q-np.outer(y,y)),
                  "two retained lamps compressed on the actual reference")
        on=lam*(np.outer(p*e+a*y,p*e+a*y)+p*(Q-np.outer(y,y)))
        need(np.linalg.norm(product(on,on)-on)>.1,"the effect is not its own probability-preserving update")
    # The actual first word contributes h_x on slot 2. The returned
    # register, slot 3, the two B^2 blocks and the last anchored z
    # give columns in the other two slots. The two unaltered variants
    # give M3=e_* and M3=h_x. Mesh and detector labels are not fitted.
    def reach(maps):
        vals=[]
        branches=[]
        for x,h in enumerate(H):
            L=np.einsum("yij,j->yi",maps,h)
            for z in [0,9,20]:
                G=product(L.T*(b[x]*b[:,z]),H)
                V=np.vstack((a*fields[x,z]*e,b[x,z]*h,math.sqrt(lam)*G))
                vals.append(np.linalg.svd(V,compute_uv=False)[-1])
                row=[]
                for j in range(3):
                    if j!=idx[x]:
                        mask=np.diag(product(t[idx==j].T,t[idx==j]))>1.e-9
                        row.append(np.linalg.norm(G[:,mask]))
                branches+=row
        return min(vals),min(branches),max(branches)
    full=reach(positive)
    alt=reach(triangular)
    need(full[0]>1.e-6 and full[1]>1.e-6,"all three sectors in a real successful return")
    need(alt[0]<1.e-12 and alt[2]<1.e-15,"no new foreign mark in the triangular return")
    for j in range(3):
        y=np.flatnonzero(idx==j)[0]
        w=product(H,positive[y].T)
        for i in range(3):
            close(H[idx==i].mean(axis=0),a*e,"the zone means are a single vector")
            close(w[idx==i].mean(axis=0),a*p*H[y],"all means sent to the current y")
            if i!=j:
                need(np.linalg.norm(w[idx==i].mean(axis=0)[1:])>.1,
                     "preserving all the original x would violate linearity")
        d=sizes[j]-1
        for z in np.flatnonzero(idx==j):
            K=positive[z]
            v=np.einsum("ij,bj->bi",K,H[(idx==j)&(np.arange(33)!=z)])
            close(v.sum(axis=0),(d-1)*a*p*H[z],"same-zone sum forced by the one-dimensional plane")
        need((d-1)*a*p>1,"identical returns on the other letters contradict contractivity")
    # Check the uniform lower bound on the conditional frame by its
    # Gram matrix, including the W_i paired with the same W_i.
    lower=np.linalg.eigvalsh(product(H.T,H))[0]**2*full[0]**2
    print("coverage recheck instrument, least false second mass, conditional smallest singular value",
          mn,full[0],lower,"rank and alternative upper bound",31**3,31**3-5760)
    # The successful map at input e_* requires a y-dependent output
    # even after adjoining an arbitrary purifying system. Keeping the
    # next fresh letter on this very step forces an excess in F.
    floor=lam*p**4*(p-p**2/8)
    for j in range(3):
        mask=idx==j
        out=H[mask]*p*math.sqrt(lam)
        variance=np.mean(np.sum((out-out.mean(axis=0))**2,axis=1))
        close(variance,lam*p**4,"minimal dispersion is attained for a common archive")
        coef=p-p**2/(sizes[j]-1)
        need(coef*variance>=floor-1.e-13,"feedback strictly exceeds the golden value")
    print("coverage single fresh birth, feedback excess floor before work probability",floor)


def coverage_flags(programs,axes,P0,T0,Hcols):
    """Two opposite flags after a single handed-off inverse contact.
    Test both true works on every even character. Resolve the four
    table entries only from absence of a simultaneous response."""
    from fractions import Fraction as F
    from itertools import product as it
    I=np.eye(32)
    Z=axes[0]@axes[0]
    even=(I+Z)/2
    fixed=product(even,I+sum(axes))/4
    chars=[product(even,I+Q)/2-fixed for Q in axes]
    close(sum(chars)+fixed,even,"all four even characters retained")
    least=1.
    for W in programs:
        for j,E in enumerate(chars):
            close(product(E,E),E,"even character")
            for l in range(3):
                close(product(axes[l],E),E if l==j else -E,"actual right regular character")
            S=np.linalg.svd(product(I-T0,W,P0,E),compute_uv=False)
            need(S[1]>.23 and S[2]<1.e-12,"true t=1 response on both initial copies")
            least=min(least,S[1])
    def pulse(X,x5,x7,y8,y7,y5):
        return word_product([X,X,X,y5,y5 if x5 else X,y7,X if x7 else y7,y8])
    for i,j,g in it(range(3),range(3),range(2)):
        x=axes[j]
        close(product(pulse(axes[i],g,g,x,x,x),even),
              product(pulse(Z,g,g,x,x,x),even),"common initial call on all even characters")
    # Y5, Y7 can change independently in a single amplitude sum.
    # Old positions 3 and 4 lie in v, the first reverse Y lies in w.
    # This is about simultaneous flags, not their classical XOR.
    for i,w in it(range(3),range(4)):
        h=(i+1)%3
        for b5,b7,g5,g7 in it((0,1),repeat=4):
            clear=True
            for u,v in it(range(3),repeat=2):
                R=axes[v if w==3 else w]
                A=pulse(axes[h],g5,g7,R,axes[v],axes[u])
                B=pulse(Z,b5,b7,R,axes[v],axes[u])
                # A character maps one of the three axes to +1 and
                # the other two to -1. No q8 branch has been dropped.
                for l,E in enumerate(chars):
                    flip=((g5^g7)*(h!=l))^((g5^b5)*(u!=l))^((g7^b7)*(v!=l))
                    close(product(A.T,E),(-1)**flip*product(B.T,E),"relative even sign")
                    clear=clear and not flip
                    if l==0 and w==1 and i==0:
                        for W in programs:
                            T=product(I-T0,W,P0,E)
                            # Both native D's are the swap in this sector.
                            # Each click multiplies the alternating vector by -2ap.
                            amp=KMAX*a*p/math.sqrt(2)*product(A.T-B.T,T)
                            close(np.linalg.norm(amp)**2,
                                  2*KMAX**2*p**3*flip*np.sum(T*T),
                                  "double flag mass on work t=1")
            need(clear==(b5==b7==g5==g7),"one transfer fixes both last-wire laws")
    # Marked runs. Within each non-anchored run the functional obtained
    # by summing t_y^l matches every constant history with value 1.
    # For any mixed run, two mismatching factors cost at most 3/d.
    k=15
    N=k+27
    q=k+10
    mx=0
    for x,y,w,y5,y7 in it(range(4),range(4),range(4),range(3),range(3)):
        i=x if x<3 else y if y<3 else 0
        j=y if y<3 else i
        r=w if w<3 else y7
        zones=[i,i]+[j]*7+[r]*(q-9)+[y7]*2+[y5]*2+[i]*(N-q-4)
        flags=zones.copy()
        flags[1:4]=[x,y,y]
        flags[q-1]=w
        need(len(zones)==N and zones[-11]==i,"the same two true anchors")
        jumps=[l for l in range(N-1) if zones[l]!=zones[l+1]]
        mx=max(mx,len(jumps))
        for h in jumps:
            need((flags[h],flags[h+1])==(zones[h],zones[h+1]),
                 "no ambiguous crossing through a blank")
        bounds=[0]+[h+1 for h in jumps]+[N]
        for l,m in zip(bounds,bounds[1:]):
            if l and m<N:
                need(sum(t!=3 for t in flags[l:m])>=2,"every inner run has a partner")
    need(mx==5,"nearest paths have at most five forced changes")
    for H in Hcols:
        T=H[:,1:]/p
        G=product(T,T.T)
        d=len(T)-1
        close(G,(1+1/d)*np.eye(d+1)-1/d,"simplex at each marked arrival")
        for l in range(2,N):
            same=1+d*(-1/d)**l
            need(3/d<same,"bound on the mixed contraction")
            close(np.sum(G**l,axis=0)/same,1.,"coherent minimum aligned")
    # Stochastic conjugation has off-zone steps 1/(35-n_i).
    sizes=(9,11,13)
    for i,j in it(sizes,sizes):
        if i==j:
            continue
        r=33-i-j
        need(F(r,35-r)<=F(13,22) and F(35-i,j)<=F(26,9),
             "two-step and unrestricted bounds relative to the compulsory crossing")
    u=F(764,1000*43)
    excess=43*u*u/(1-u)+u/22+5*(13*u/22+F(26,9)*u*u/(1-u))
    need(excess/(1-excess)<F(78,1000),"all higher orders at once for N at least 42")
    # 0.61803398<p<0.61803399, sqrt(p)<0.786152.
    lo,hi=F(61803398,10**8),F(61803399,10**8)
    ah=F(786152,10**6)
    need(lo+lo**2<1<hi+hi**2 and hi<ah**2 and 2*hi**2<F(764,1000),
         "outward golden upper endpoints")
    need(1-hi**2-hi**4-4*ah*hi**4>F(115,1000)**2,"physical lower bound on the same work")
    print("coverage paired anchors, largest crossing count, uniform relative remainder, port floor",
          mx,float(excess/(1-excess)),float(least))


def coverage_uncut(B,H,U,sizes):
    """Compute a particular matrix element of the unrestricted thermal
    clock. Project only the final output to prove a nonzero vector.
    Use two independent ways to get each coefficient through order 8."""
    N,f,top=42,32,8
    n=sum(sizes)
    idx=np.repeat(np.arange(3),sizes)
    c=1./(35-np.array(sizes)[idx])
    I=np.eye(n)
    gram=product(H,H.T)
    def poly(X):
        A=np.zeros((top+1,n,n))
        A[0]=X
        return A
    def multiply(A,B):
        return np.array([np.einsum("qij,qjl->il",A[:r+1],B[r::-1]) for r in range(top+1)])
    R={}
    for l in range(N,-1,-1):
        A=poly(I)
        T=poly(0.*I)
        T[1]=B+(np.diag(c) if l==N else 0.)
        if l<N:
            T[2:]=R[l+1][:-2]*np.outer(c,c)*gram
        for r in range(1,top+1):
            A[r]=np.einsum("qij,qjl->il",T[1:r+1],A[r-1::-1])
        R[l]=A
    # Scale each mandatory spatial factor by 22. Factor out all
    # common letter amplitudes, including the two readout scalars.
    A=R[0]
    M=poly(I)
    for l in range(1,f):
        M=multiply(M,22*c[:,None]*R[l])
    def block(K):
        return np.einsum("xi,qxy,yj->qij",U,K,U)
    totals=[]
    for j in range(3):
        P=poly(I)
        marked=np.zeros((n,n))
        ix=idx==j
        marked[np.ix_(ix,ix)]=(sizes[j]*np.eye(sizes[j])-1)/(sizes[j]-1)
        for l in range(f,N+1):
            E=R[l] if l!=f+1 else R[l]*marked
            P=multiply(P,22*c[:,None]*E)
        for i in range(3):
            if i==j:
                continue
            x=np.flatnonzero(idx==i)[0]
            v=(gram[x]-p)/p**2
            v[idx!=i]=0
            # V is inserted once on each of the two compared births.
            y=(multiply(multiply(A*v,M),P)-multiply(multiply(A,M)*v,P))[:,x,x]
            bA=A[:,x,x]-A[:,x,x+1]
            bM=M[:,x,x]-M[:,x,x+1]
            close(P[:,x,x],P[:,x+1,x],"the suffix erases Q_i")
            L=block(M)
            L[:,i,i]-=bM
            need(L.min()>-1.e-11,"all non-constant arrivals stay inside the cone")
            w=np.array([np.einsum("qj,qj->",L[:r+1,i],block(P)[r::-1,:,i])
                        for r in range(top+1)])
            predicted=np.convolve(bA,w)[:top+1]/sizes[i]
            close(y,predicted,"direct two insertions and cone decomposition",2.e-9)
            need(abs(y[0])+abs(y[1])<1.e-12 and y[2:].min()>0.,
                 "positive incompatible flags start at N+2 on the full clock")
            totals.append(y[2])
    print("coverage unrestricted anchored endpoints, scaled first nonzero term at N+2",
          min(totals),max(totals))


def relabel_algebra(i,j,l,r,t,q,z,H,frame,first_gate,second_gate):
    """Largest algebra on (t,q) remaining local under every vertex
    relabelling of the same apparatus.  All eliminations use integers;
    the last norm check uses the actual prepared golden columns."""
    slot=31*t+q
    old=np.column_stack((i,j,l))
    enc=(961*r+slot).reshape(31,31,31)
    flat=np.argsort(961*r+slot)
    raw=old[flat].reshape(31,961,3)
    need(np.array_equal(enc[tuple(raw.transpose(2,0,1))],np.arange(31**3).reshape(31,961)),
         "check both directions of the cut coordinates")
    hit=H[flat].reshape(31,961)
    need(np.all(hit==hit[:1]),"the order predicate ignores the spectator")
    h=hit[0]
    pair=np.arange(961)
    live=pair//31!=0
    last=pair%31!=0
    # The first two vertices in each zone exchange sign on one Helmert axis.
    # Projective signatures allow an independent sign for each generator.
    sign=np.array([1-2*(np.sum(raw==a,axis=2)%2) for a in (1,9,19)])
    def partition(x):
        return np.unique(x.reshape(-1,961),axis=1,return_inverse=True)[1].ravel()
    proj=partition(sign*sign[:,:1])
    can=proj[:,None]==proj
    exact=partition(sign)
    need(np.array_equal(can,exact[:,None]==exact),
         "no opposite signatures in any surviving pair of columns")
    need(not np.any(can&(live[:,None]^live)) and not np.any(can&(last[:,None]^last)),
         "all covariant pair changes keep both original occupations")
    # Character of the agreement subspace, and a signed change on two
    # actual columns with old middle equal to the blank.
    sig=sign[1]
    need([int(x[:,~h].sum()) for x in sign]==[19685,19525,19549],
         "one character for each relabelling, on the agreement block only")
    need(np.array_equal(raw[:2,0],[[0,0,0],[1,0,0]])
         and np.array_equal(raw[:2,31],[[0,1,0],[1,9,0]]),
         "two incoming blanks and the destinations of the same pair turn")
    need(np.array_equal(sig[:2,0]*sig[:2,31],[1,-1]) and not h[[0,31]].any(),
         "one agreement turn would need the unused input after relabelling")
    need(np.all(raw[:,:31,1]==0) and np.array_equal(raw[:,0,0],np.arange(31)),
         "all free values on a genuine blank input, all q when t=0")
    # The next adjacent swaps have a two by two reflection with
    # diagonal (1/k,-1/k) and off-diagonal sqrt(k^2-1)/k.
    # Check those matrices against h_x, then use only the integer
    # diagonal numerator and the exact adjacency of the nonzero entries.
    actions=[]
    for start,n in zip((1,9,19),(9,11,13)):
        for k in range(1,n):
            g=np.eye(31)
            u,v=start+k-2,start+k-1
            if k==1:
                g[v,v]=-1
            else:
                g[u,u],g[v,v]=1/k,-1/k
                g[u,v]=g[v,u]=math.sqrt(k*k-1)/k
                actions.append((u,v,k))
            perm=np.arange(33)
            a=start-1+(start>1)+(start>9)+k-1
            perm[a],perm[a+1]=a+1,a
            close(product(frame,g),frame[perm],"the actual adjacent vertex transposition")
    I,J=np.where(np.triu(can,1))
    x,y=raw[:,I],raw[:,J]
    for u,v,k in actions:
        ok=((x==y)|(((x==u)|(x==v))&((y==u)|(y==v)))).all(axis=-1)
        diag=np.full(31,k,dtype=np.int64)
        diag[u],diag[v]=1,-1
        d=diag[raw].prod(axis=-1)
        # Inside the original signature class take two isolated
        # diagonal entries of the same (r,r) block. Commutation gives
        # (d_i-d_j) K_ij = 0. Use the original classes throughout.
        B,C=np.nonzero(ok)
        single=np.ones((31,961),bool)
        single[B,I[C]]=False
        single[B,J[C]]=False
        kill=((d[:,I]!=d[:,J])&single[:,I]&single[:,J]).any(axis=0)
        can[I[kill],J[kill]]=can[J[kill],I[kill]]=False
    left=int(np.triu(can,1).sum())
    need(left==24 and not np.any(can&(h[:,None]^h)),
         "remaining possible entries do not join H to the agreement block")
    # For a surviving K_ij isolate column i in the equation (S K)_{b,j}
    # with row b outside the support of K acting on column j.
    # b has a singleton support, so the other side (K S)_{b,j}=0.
    before=can.copy()
    for ii,jj in zip(*np.nonzero(before & ~np.eye(961,dtype=bool))):
        x=raw[:,ii]
        others=np.flatnonzero(before[:,jj] & (pair!=ii))
        y=raw[:,others]
        for u,v,k in actions:
            block=(x==u)|(x==v)
            if not block.any():
                continue
            # On each of the three axes a swap is supported either on
            # the pair u,v or on a singleton. Its matrix fills each block.
            # Hence all rows reached from ii miss every other possible term.
            unique=~((x[:,None]==y)|(block[:,None]&((y==u)|(y==v)))).all(axis=2).any(axis=1)
            for pos in range(3):
                dst=x[unique&block[:,pos]].copy()
                dst[:,pos]=u+v-dst[:,pos]
                col=enc[tuple(dst.T)]%961
                if (before[col].sum(axis=1)==1).any():
                    can[ii,jj]=False
                    break
            if not can[ii,jj]:
                break
    need(np.array_equal(can,np.eye(961,dtype=bool)),"local reprogrammings must be diagonal")
    # A diagonal commutant is constant on each old sector triple.
    # The bipartite relation between those triples and the current pair
    # gives the exact components. Work over all 29791 inputs.
    sector=16*(z[i]+1)+4*(z[j]+1)+z[l]+1
    comp=pair.copy()
    while True:
        centers=np.full(64,961)
        np.minimum.at(centers,sector,comp[slot])
        dest=comp.copy()
        np.minimum.at(dest,slot,centers[sector])
        if np.array_equal(comp,dest):
            break
        comp=dest
    atom=2*live+last+h.astype(int)
    need(np.array_equal(comp[:,None]==comp,atom[:,None]==atom),
         "no further invariant splitting of any of the five atoms")
    need(np.array_equal(atom[slot],2*(j!=0)+(l!=0)+H.astype(int)),
         "the four visible truth values and their one invisible extension")
    weights=np.bincount(atom)
    need(np.array_equal(weights,[1,30,30,708,192]),"paired multiplicities before restoring r")
    # Every term of h_x^3 is charged. No selection of a sharp hidden input.
    wanted=[p**2,p**3,p**3,p**4,0.]
    for hx in frame:
        m=(hx[i]*hx[j]*hx[l])**2
        close(np.bincount(atom[slot],weights=m),wanted,"one issued vertical sees all four atoms")
    print("relabel sign classes, candidate entries, isolated pairs left, final nondiagonal",
          len(np.unique(exact)),len(I),left,int(np.triu(can,1).sum()))
    print("relabel local atom widths and signed trace on agreement",*weights,
          *[int(x[:,~h].sum()) for x in sign])
    # Distinct trials: all three relabellings versus a physical input swap.
    # The latter is not part of the given alphabet. It is composed with C,
    # without giving access to an independently prepared triple.
    remap=(961*j+31*i+l)
    need(np.array_equal(remap[remap],np.arange(31**3)),"actual exchange is an involution")
    s1,t1=divmod(first_gate[31*j+i],31)
    r1,q1=divmod(second_gate[31*s1+l],31)
    need(np.array_equal(961*r1+31*t1+q1,(961*r+slot)[remap]),
         "the swapped first pair is read by the very same second gate")
    need(np.array_equal((z[t1]+z[q1]==2)&(z[t1]!=z[q1]),H[remap]),
         "the actual pair mask in the changed presentation")
    hidden=(z[i]>=0)&(z[j]>=0)&(z[l]>=0)&(z[j]!=z[i])&(z[j]!=z[l])
    need(np.array_equal(hidden&hidden[remap],hidden&(z[i]!=z[l])),
         "only distinct triples could survive both presentations")
    need(not any((960*w)%31==0 for w in range(1,7)),
         "no common reader can hide a positive whole number of these triples")
    sizes=np.array([9,11,13])
    weights=np.sqrt(sizes/(35-sizes))
    spatial=np.outer(weights,weights)
    np.fill_diagonal(spatial,0.)
    D=product(spatial,spatial)
    n=27
    contrasts=[]
    for s,X in enumerate(np.split(frame,(9,20))):
        for b,V in enumerate(np.split(frame,(9,20))):
            th=sum(D[b,c]*D[c,s]*product(Y.T,Y)/sizes[c]
                   for c,Y in enumerate(np.split(frame,(9,20))))
            tail=np.sum(product(V,V.T)**n)/sizes[b]**2
            terms=([1,2],[0,2],[])[s]
            expected=p**6*sum((D[b,c]*D[c,s])**2/(sizes[c]-1) for c in terms)
            for hx in X:
                v=hx[i]*th[j,l]
                need(not np.any(v[H]),"the first wiring has zero error on the coherent input")
                actual=np.sum(v[H[remap]]**2)
                close(actual,expected,"the old-pair swap opens just the specified amplitudes")
                need((actual>0)==(s!=2),"strict separation before multiplication by the odd factor")
            contrasts.append((D[s,b]/sizes[s])**2*tail*expected)
    print("relabel old-input exchange, positive coherent questions, largest squared mass",
          sum(v>0 for v in contrasts),max(contrasts))


def arity_wiring(frame=None):
    """Two pair permutations on the old slots, before looking at the
    encoded pair. No table is given on triples. Check the pullback on
    every coordinate, including the paid complement of the input space L."""
    z=np.repeat([-1,0,1,2],[1,8,10,12])
    u,v=np.indices((31,31))
    a,b=z[u],z[v]
    def on(d,x,y):
        return (d==x)|(d==y)
    def matching(src,dst):
        need(np.array_equal(np.sort(src.ravel()),np.sort(dst.ravel())),
             "equal sizes for every input and output fibre")
        perm=np.zeros(961,dtype=int)
        perm[np.argsort(src.ravel(),kind="stable")]=np.argsort(dst.ravel(),kind="stable")
        need(np.array_equal(np.sort(perm),np.arange(961)),"bijective pair wiring")
        return perm
    # C on 23. Type 1 needs outer w, type 2 middle w, type 3 largest w.
    types=(1*(on(a,0,2)&(b==1))+2*((a==1)&(b==0))+3*((a==2)&(b==0)))
    tag0=np.repeat([0,1,2,3,0],[1,10,10,6,4])
    tag2=np.repeat([0,1,0,3],[11,10,6,4])
    need(len(tag0)==len(tag2)==31,"one input slot")
    required=(b==0)*tag0[u]+(b==2)*tag2[u]
    def coded(x):
        return x+4*(u==0)+8*(v==0)
    C=matching(coded(types),coded(required))
    def target(t):
        return ((t==1)&on(b,0,2))|((t==2)&(b==1))|((t==3)&(b==2))
    M,N=target(tag0[u]),target(tag2[u])
    need(not (M&N).any() and M.sum()==372 and N.sum()==248,
         "second permutation can implement both requests")
    # D on 24. Preserve the fourth blank exactly, even as a labelled subspace.
    D=matching(2*M+N+3*(v==0),2*(b==2)+(b==0)+3*(v==0))
    need(np.array_equal(np.bincount(types.ravel()),[585,200,80,96]),
         "the same three sizes without the inactive part")
    i,j,l=np.indices((31,31,31)).reshape(3,-1)
    def step(U,i,j):
        return divmod(U[31*i+j],31)
    k,t=step(C,i,j)
    r,q=step(D,k,l)
    need(np.array_equal(i==0,k==0) and np.array_equal(j==0,t==0)
         and np.array_equal(l==0,q==0),"which presence marks are retained")
    s,l1=step(np.argsort(D),r,q)
    i1,j1=step(np.argsort(C),s,t)
    need(all(np.array_equal(x,y) for x,y in zip((i,j,l),(i1,j1,l1))),
         "actual inverse steps restore the three named cells")
    # Read the largest gap between two nonblank sectors on the last two wires.
    def ends(x,y):
        return ((z[x]==0)&(z[y]==2))|((z[x]==2)&(z[y]==0))
    H=ends(t,q)
    a,b,c=z[i],z[j],z[l]
    hidden=(a>=0)&(b>=0)&(c>=0)&(a!=b)&(b!=c)
    intrinsic=((b==1)&on(a,0,2)&on(c,0,2))|((b==0)&on(a,1,2)&(a==c))
    need(np.array_equal(H,intrinsic) and not (H&~hidden).any() and H.sum()==5952,
         "full pullback of the two ordinary controls")
    # On the encoded side the unused slot is empty on 192 marked axes.
    # All preimages of these axes have three occupied cells.
    need((H&(r==0)).sum()==192 and (H&(i==0)).sum()==0,
         "the exact failure of occupation conservation")
    # At each position the performed permutation transports the old colour.
    # The parity assigned to the old record is read on the inverse code.
    occ=(i>0).astype(int)+(j>0)+(l>0)
    after=(r>0).astype(int)+(t>0)+(q>0)
    need(np.array_equal(occ,(i1>0).astype(int)+(j1>0)+(l1>0))
         and np.any((occ-after)%2),"pulled-back colour, not the physical wire count")
    for new,power in ((0,1),(1,2)):
        need(np.all((occ+new+1-occ-power)%2==0),"parity including the next letter")
    # Comparison using only symmetric sector tests and a conditional interchange.
    swap=on(a,0,1)&on(b,0,1)&(a!=b)
    i2,j2=np.where(swap,j,i),np.where(swap,i,j)
    need(np.array_equal(i,np.where(swap,j2,i2)) and np.array_equal(j,np.where(swap,i2,j2)),
         "involutive, preserves the number at both positions")
    J=ends(j,l)
    R=ends(j2,l)
    Hswap=J^R
    need(np.array_equal(Hswap,swap&(c==2)) and not (Hswap&~hidden).any(),
         "nonzero operator with no failed question on the actual input")
    need(J.sum()==R.sum()==5952 and Hswap.sum()==1920 and (J&R).sum()==4992,
         "equal ranks with opposite signed changes on 960+960 axes")
    def mixed(x):
        m=x.astype(int).reshape(31,31,31)
        return (m-m[:1]-m[:,:1]-m[:,:,:1]+m[:1,:1]+m[:1,:,:1]+m[:,:1,:1]-m[0,0,0])
    for X in (H.astype(int),J.astype(int)-R):
        need(np.array_equal(mixed(X).ravel(),X) and np.any(X),"full third difference")
    # Two positive ranks, either using the original middle occupancy or
    # allowing every input of the control. These are two whole experiments.
    F=t!=0
    allaxes=np.ones_like(F)
    need(np.array_equal(F,j!=0) and F.sum()==28830 and (F&~H).sum()==22878,
         "the optional visible test is used, even on the issued columns")
    # The unused physical port is r. On each unencoded input slot E
    # denotes the blank. A common rank change needs at least rank(H)/31
    # moved marks, even if C and D are rematched within their fibres.
    lost=[]
    for free in (i,j,l):
        E=free==0
        moved=int((E & (r!=0)).sum())
        need(E.sum()==(r==0).sum()==31**2 and not (E&H).any(),
             "blank has full multiplicity and avoids H")
        need(moved==int((~E & (r==0)).sum()) and moved>=int(H.sum())//31,
             "lost and acquired blank dimensions in the two encodings")
        lost.append(moved)
    need(lost==[620,930,930],"particular stable bijections in this calculation")
    if frame is not None:
        relabel_algebra(i,j,l,r,t,q,z,H,frame,C,D)
        # The old one-sided test is a predicate of the prepared columns.
        # For all x and all y the inner products are strictly positive, so
        # one projection of the duplicated letter has rank 31, with the
        # independent remaining factor giving rank 961. Test the actual
        # frame, not 31 orthogonal substitutes for the golden states.
        overlaps=product(np.vstack((np.eye(31)[0],frame)),frame.T)
        need(np.min(overlaps)>0 and np.linalg.matrix_rank(frame)==31,
             "each tested old line reaches its whole two-slot complement")
        for row in overlaps:
            need(np.linalg.matrix_rank(row[:,None]*frame)==31,
                 "each contracted diagonal has full first-factor span")
        # A single vertical preparation h_x^3, no added intermediate call.
        # Evaluate the possible intermediate question as a quadratic form.
        for hx in frame[-13:]:
            v=(hx[i]*hx[j]*hx[l])**2
            close([v[i==0].sum(),v[r==0].sum(),v[(i==0)&(r!=0)].sum()],
                  [p,p**2,p**3],"retention after decoding does not preserve this marginal")
            close(v[(i==0)&(i2!=0)].sum(),0.,"swap preserves the same blank")
        print("arity spectator, minimum displaced, actual, one vertical before/current/loss",
              int(H.sum())//31,*lost,p,p**2,p**3)
    print("arity pair permutations, reached test, swap gap, re-encoding gap, moved marked blanks",
          C.size,D.size,J.sum(),Hswap.sum(),H.sum(),int((H&(r==0)).sum()))
    return ((J,R),(allaxes,~H),(F,F&~H)),hidden,occ


def arity_probe(programs,axes,P0,T0,frame):
    """Only the eight actual X/Y calls, including the reverse contact.
    Test the four possible branch pairs as operators. The factor 4 p^6
    is obtained by using the odd part of the same two confirmations."""
    from itertools import product as it
    pairs,hidden,occ=arity_wiring(frame)
    d=31
    I=np.eye(32,dtype=int)
    Z=axes[0]@axes[0]
    odd=(I-Z)/2
    # Joint input of (655). Its diagonal as a positive sum is enough
    # for detecting a zero on a scalar-sector disagreement.
    def sqdiag(F):
        return np.sum(F*F,axis=0)
    R=np.einsum("xa,xb->xab",frame,frame)
    mass=sqdiag(R)[:,:,None]+sqdiag(R)[None,:,:]
    mass[:,0,:]+=1.
    need(np.array_equal(mass.ravel()==0,hidden),
         "all and only the missing sector triples, including the one-blank faces")
    need(np.array_equal(np.bincount(occ),[1,90,2700,27000]),"four occupation spaces")
    # The quotient of the columns by the all-occupied part.  Eliminate
    # M* M, then *WW and WW*, then the middle single.  No huge Gramian.
    rank=int(np.linalg.matrix_rank(frame[:,1:]))
    need(rank==30 and 31**2+2*rank*30+rank==int((occ<=2).sum())==2791,
         "projection of L onto all tensors with at least one blank")
    # Unused directions of the two induced planar projectors in the
    # charge proof. Evaluate the signed trace with integers, without
    # interpreting it as probabilities.
    w=(-1)**occ*30**(3-occ)
    for a0,a1 in pairs:
        need(np.dot(mass.ravel(),a0^a1)==0,"one actual record, not an independent injection")
        need(np.dot(w,a0)-np.dot(w,a1)==int(a1.sum())-int(a0.sum()),
             "rank term of the third finite difference")
    need(np.all((pairs[0][0]^pairs[0][1])<=hidden),
         "same-occupation case is unrecognized on every reachable sector")
    def seq(X,Y,f,g):
        return [X,X,X,Y,Y if f else X,Y,X if g else Y,Y]
    for W,i,r in it(programs,range(3),range(3)):
        j=(i+1)%3
        X,Y=axes[i],axes[r]
        out=axes[i]@T0+axes[j]@(I-T0)
        truth=int((i!=r)^(j!=r))
        target=product(I-T0,W,P0,odd)
        charge=4*p**6*np.sum(target*target)
        need(charge>0,"live odd component on the accepted input")
        for f,g in it((0,1),repeat=2):
            def run(x,y):
                calls=seq(x,y,f,g)
                need(len(calls)==8 and all(np.trace(op)==0 for op in calls),
                     "the pair operations did not displace an X/Y")
                return word_product(calls)
            U=product(run(out,Y).T,W,run(X,Y))
            empty=run(Z,Y)
            close(product(empty.T,W,empty),W,"the actual inverse contact on the empty branch")
            err=2*p**6*np.sum(product(I-T0,W-product(Z if truth else I,U),P0,odd)**2)
            close(err,charge*(f!=g),"paid false-answer coefficient on each pair")
            if f==g:
                close(product(T0,W-U,P0),0.,"correct unaltered question")
                close(product(I-T0,W-product(Z if truth else I,U),P0),0.,"correct altered question")
        for first,last in pairs:
            for start,finish in ((first,last),(last,first)):
                need(np.dot(mass.ravel(),start^finish)*charge==0,"both handoffs on L")
                need(int((start^finish).sum())*charge>0,"crossed control on an out-of-scope injection")
    print("arity real confirmations, full/low/unreadable, occupation ranks",
          d**3,int((occ<=2).sum()),int(hidden.sum()),np.bincount(occ))


def coverage_fixed():
    """Effective input subspace at fixed sites 234 under a common
    question. The rank witness uses the exact spatial excursion
    recurrence through excess six. Map Z[p] to F_101 and conjugate
    the spatial weights by the vertex degree before reducing. No
    eigenvalue threshold or separate measurement of a path length."""
    from fractions import Fraction as F
    from itertools import product as it
    P=101
    g=next(x for x in range(P) if (x+x*x-1)%P==0)
    sizes=(9,11,13)
    zone=np.repeat(np.arange(3),sizes)
    c=np.array([pow(35-sizes[i],-1,P) for i in zone],dtype=np.int64)
    n=len(zone)
    I=np.eye(n,dtype=np.int64)
    B=c[:,None]*(zone[:,None]!=zone)
    G=np.full((n,n),g,dtype=np.int64)
    # A common invertible change on M, leaving G in the erased pairs
    # equal to the physical Gram matrix. Last contrast = minus sum.
    H=np.zeros((31,n),dtype=np.int64)
    H[0]=1
    start=1
    for i,m in enumerate(sizes):
        points=np.flatnonzero(zone==i)
        G[np.ix_(points,points)]=(g-g*g*pow(m-1,-1,P))%P
        H[start:start+m-1,points[:-1]]=np.eye(m-1,dtype=np.int64)
        H[start:start+m-1,points[-1]]=-1
        start+=m-1
    np.fill_diagonal(G,1)
    q=6
    val={}
    for r in range(3):
        R=np.zeros((q+1,n,n),dtype=np.int64)
        R[0]=I
        # More than q/2 edges above level 4 cannot affect these terms.
        for j in range(4+q//2-1,1,-1):
            x=c*(zone==r) if 5<=j+1<=9 else c
            Pj=np.zeros_like(R)
            Pj[1]=B
            Pj[2:]=R[:-2]*np.outer(x,x)*G%P
            for h in range(1,q+1):
                R[h]=np.einsum("kij,kjl->il",Pj[1:h+1],R[h-1::-1])%P
            if j<=4:
                val[r,j]=R.copy()
    def rank(rows):
        pivots=[]
        for x in rows:
            x=x%P
            for j,v in pivots:
                if x[j]:
                    x=(x-x[j]*v)%P
            t=np.flatnonzero(x)
            if len(t):
                j=t[0]
                pivots.append((j,(x*pow(int(x[j]),-1,P))%P))
        return len(pivots)
    pairs=[np.outer(v,v) for v in H.T]
    E=np.eye(31,dtype=np.int64)
    ranks=[]
    for a in (0,9,20):
        L=np.zeros((q+1,n,31*31),dtype=np.int64)
        for r in range(3):
            U=val[r,2][:,a,:]*c%P
            V=val[r,3]
            UV=np.array([np.einsum("ki,kij->ij",U[:j+1],V[j::-1])%P for j in range(q+1)])
            for y in np.flatnonzero(zone==r):
                W=val[r,4][:,:,y]*c%P
                for j in range(q+1):
                    Q=np.einsum("kij,kj->ij",UV[:j+1],W[j::-1])%P
                    L[j,y]=(H@Q@H.T%P).reshape(-1)
        rows=L.reshape(-1,961)
        target=pairs+[np.outer(v,e) for v in (E[0],H[:,a]) for e in E]
        ranks.append(rank(rows))
        need(ranks[-1]==rank(np.vstack((rows,np.asarray(target).reshape(-1,961))))==94,
             "all three families from the actual common-question histories")
    d=31**3
    live=31**2+2*33*31-33
    need(live==2974 and d-live==26817,"joint span and sharp rank defect")
    # Scalar controls. Compare endpoint equality on a present middle
    # record with equality through that record. No table of hidden bits.
    dims=(1,8,10,12)
    eq=lambda x,y:x==y and x!=0
    hidden=direct=via=0
    for u,v,w in it(range(4),repeat=3):
        size=dims[u]*dims[v]*dims[w]
        inert=0 not in (u,v,w) and v not in (u,w)
        direct_bit=eq(u,w) and eq(v,v)
        via_bit=eq(u,v) and eq(v,w)
        need(direct_bit==via_bit or inert,"all displayed records agree")
        hidden+=size*inert
        direct+=size*direct_bit
        via+=size*via_bit
    need((hidden,direct,via)==(11760,9240,3240),"unseen diagonal sectors and their two extensions")
    need(F(via,direct)==F(27,77),"unsummed gain ratio with the other side continuing")
    # In the full projector class the sharp rank loss is attained by
    # I versus P_L. Both ranks are positive, all allowed tangents vanish.
    A,B=F(3*d,d+live),F(3*live,d+live)
    err=F(1,3)-(A+49*B)/225
    rev=F(1,3)-F(15,2)/(3*(A+4*B))
    need(A+B==3 and A/B==F(d,live) and err>0>rev,"two independent regular solutions")
    print("coverage exact 234, F101 root, local dimensions, joint, missing, diagonal",
          g,ranks,live,d-live,hidden)
    print("coverage maximal rank loss, normalized ratio and two residuals",A/B,err,rev)
    # Every projection onto the middle vertex between two nonzero
    # B_s^2 transfers yields an actual product column. No projector
    # intervention is assumed in the unmarked calculation above.
    need(rank(H.T)==31 and np.all(((zone[:,None]!=zone).astype(int)@
                                  (zone[:,None]!=zone).astype(int))>0),
         "each separated intermediate site would expose all three slots")


def coverage_fixed_price(r):
    """The b=6 calculation with the 3--4 edge cut only as an estimate.
    Above it, on fixed 234, any two commuting projectors contribute
    by their joint multiplicities. Restore the removed edge and both
    log tails for EVERY term of the interpolation, including the target."""
    from fractions import Fraction as F
    from math import prod
    beta=F(7639320226,10**10)
    d=31**3
    h=5760
    n=44
    # Half of the two-comparison allowance with safe rounding.
    single=F(984,10**16)
    cross=4*31*33*beta**5*F(215,100)/(22**6*prod(range(n,n+5)))
    rem=31*265*F(215,100)*(beta/22)**42/prod(range(n,n+42))
    need(cross+rem<single,"uniform price error per restored edge and log tail")
    short=r[0]
    long=r[1]
    def price(j,both,one):
        # j=4 has A=0, B=1 outside the common part. j=5 is reversed.
        q=F(one,h)
        v=F(d-both-one,d)
        w=1-v-q
        need(w*d+q*(d-h)==both and v>=0 and q>=0,"full multiplicity decomposition")
        err=single*(1+v+q+abs(w))
        val=lambda k:v*long[k]+q*r[j][k]+w*short[k if w>=0 else 1-k]+(2*k-1)*err
        return val(0),val(1)
    def ratio(x,y):
        need(min(x[0],y[0])>0,"both complete angular brackets remain positive")
        return x[0]/y[1],x[1]/y[0]
    ext=ratio(price(4,2974,d-2974),price(5,2974,d-2974))
    cmp=ratio(price(5,3240,6000),price(4,3240,6000))
    print("coverage fixed 234, 42 ticks, restored full ratios, extreme and two comparisons",
          *map(float,ext+cmp))
    need(F(100171508,10**7)<ext[0]<ext[1]<F(100171527,10**7),
         "maximal rank loss at fixed addresses with both tails")
    need(F(35064925,10**8)<cmp[0]<cmp[1]<F(35064929,10**8),
         "both binary tests with real crossed contacts")

    def general_price(both,only5,only7):
        f=F(d-both-only5-only7,d)
        u,v=F(only5,h),F(only7,h)
        s=1-f-u-v
        need(f>=0 and u>=0 and v>=0 and s*d+(u+v)*(d-h)==both,
             "four full multiplicities before restoring the edge")
        tail=single*(1+f+u+v+abs(s))
        def end(i):
            return f*long[i]+u*r[5][i]+v*r[4][i]+s*short[i if s>=0 else 1-i]+(2*i-1)*tail
        return end(0),end(1)
    for first,last in arity_wiring()[0]:
        both=int((first&last).sum())
        only5=int((first&~last).sum())
        only7=int((last&~first).sum())
        direct=general_price(both,only5,only7)
        reverse=general_price(both,only7,only5)
        bound=ratio(direct,reverse)
        limit=F(both+only7,both+only5)
        print("arity, full k=15 derivative ratio and limit",both,only5,only7,*map(float,bound),limit)
        bounds={(4992,960,960):(999999986,1000000014,F(1)),
                (23839,5952,0):(800208058,800208063,F(769,961)),
                (22878,5952,0):(793548327,793548333,F(123,155))}
        lo,hi,expected=bounds[both,only5,only7]
        need(F(lo,10**9)<bound[0]<bound[1]<F(hi,10**9) and limit==expected,
             "outward rational enclosures and the actual limiting gain")

    # Rates in general_price have their individual Z in the unit.
    # For one fixed, fully paid apparatus the Z cancels before summation.
    # Keep the edge and logarithm allowances separately in every summand.
    from itertools import product as cartesian
    A,B=d,d-5952
    def bracket(i,j):
        return general_price(min(i,j),max(i-j,0),max(j-i,0))
    q={(i,j):bracket(i,j) for i,j in cartesian((A,B),repeat=2)}
    def total(programs):
        return tuple(sum(q[p][s] for p in programs) for s in range(2))
    def weighted(programs):
        x,y=(sum(p[n] for p in programs)//31 for n in (1,0))
        lower,upper=ratio(total(programs),total([(j,i) for i,j in programs]))
        return x,y,lower,upper
    base=[(A,A),(B,B),(A,B)]
    # On the old blank question at slot 5, different programs disagree
    # on an entire H block at the first or the second working address.
    for u in cartesian((A,B),repeat=2):
        for v in cartesian((A,B),repeat=2):
            need(sum(abs(i-j) for i,j in zip(u,v))==(int(u[0]!=v[0])+int(u[1]!=v[1]))*5952,
                 "paid mismatched directions on the two nested controls")
    for bank in (base,base+[(B,A)]):
        x,y,l,r=weighted(bank)
        need(x-y==(bank.count((A,B))-bank.count((B,A)))*(B-A)//31,
             "full programmed rank imbalance")
        if len(bank)==3:
            need((x,y)==(2499,2691) and F(x,y)==F(833,897)
                 and F('0.9286510')<l<r<F('0.9286512'),"three distinct settings")
            need(F(8*(x-y),25*(x+y))==-F(256,21625) and F(y-x,2*(x+4*y))==F(32,4421),
                 "three programs, exact calibrated solutions fail in both directions")
        else:
            need((x,y)==(3460,3460) and F('0.99999998')<l<1<r<F('1.00000002'),
                 "both independent settings on the two sheets")
        print("execution fixed program count, full weights, 42-tick ratio, limit",
              len(bank),x,y,float(l),float(r),F(x,y))


def recheck_thermal(B,H,U,sizes):
    """Test the spatial sums with all temporary births. The variable
    u orders the same paths by their extra length. It is removed in
    the heat integral. The complete action itself is not cut."""
    n=sum(sizes)
    I=np.eye(n)
    idx=np.repeat(np.arange(3),sizes)
    zones=[np.flatnonzero(idx==j) for j in range(3)]
    c=1./(35-np.array(sizes)[idx])
    C=np.diag(c)
    gram=product(H,H.T)
    need(gram.min()>0,"every erased spin-free pair has positive overlap")
    def masked(k,j,r):
        if 5<=j<=9 or k+10<=j<=k+14:
            return c*(idx==r)
        return c
    # Excursions at heights j or higher. Only the time and the
    # specified common reference restrict their temporary edges.
    def green(k,r,u):
        N=k+27
        R={N:np.linalg.inv(I-u*(B+C))}
        for j in range(N-1,0,-1):
            g=masked(k,j+1,r)
            R[j]=np.linalg.inv(I-u*B-u*u*np.outer(g,g)*gram*R[j+1])
            need(R[j].min()>0,"all vertex pairs contribute")
            close(R[j],R[j].T,"symmetric excursion matrix")
        return R
    # Test a nonzero argument in the convergent interval. In the
    # proof the same rank follows for every sufficiently small u>0.
    minpair=minlast=mingap=1.
    for r in range(3):
        R=green(15,r,p)
        ix=zones[r]
        need(np.linalg.eigvalsh(R[1]).min()>0,"all h_x can be separated")
        need(np.linalg.eigvalsh(R[5][np.ix_(ix,ix)]).min()>0,
             "with M5 controlled, the unused M6 separates the M5 inputs")
        for y in ix:
            last=product(R[6][np.ix_(ix,ix)].T,(R[5][y,ix]*c[ix])[:,None]*H[ix])
            minlast=min(minlast,np.linalg.svd(last,compute_uv=False)[-1])
            for x in range(n):
                D=R[2][x]*c
                E=R[4][:,y]*c
                mid=product(H.T*D,R[3],H*E[:,None])
                minpair=min(minpair,np.linalg.svd(mid,compute_uv=False)[-1])
                # The 2-d kernel of H^t is in the zone-constant space.
                Q=product(U.T/E,np.linalg.inv(R[3]),U/D[:,None])
                positive=np.linalg.inv(Q)
                need(positive.min()>0,"inverse of the three-zone compression")
                mingap=min(mingap,positive.min())
    need(min(minlast,minpair,mingap)>0.,"entire third input and both earlier cells recovered")
    print("recheck unrestricted extra lengths, minimum M3-M4 and M6 singular values, inverse gap",
          minpair,minlast,mingap)
    # Direct coefficients of the thermal tail at all existing work
    # slots. A pair of equal-zone records is contracted with the
    # invariant tensor in W_i⊗W_i. No swap or gate is executed.
    k=15
    N=k+27
    r=0
    Q=15
    M={}
    for j in range(N,6,-1):
        P=np.zeros((Q+1,n,n))
        P[1]=B
        if j==N:
            P[1]+=C
        else:
            g=masked(k,j+1,r)
            P[2:]=np.outer(g,g)*gram*M[j+1][:-2]
        F=np.zeros_like(P)
        F[0]=I
        for s in range(1,Q+1):
            F[s]=np.einsum("kij,kjl->il",P[1:s+1],F[s-1::-1])
        need(F.min()>=0,"return coefficients have no cancellation")
        for y in zones:
            need((F[:,y[0],y[0]]>=F[:,y[0],y[1]]-1.e-14).all(),
                 "the within-zone contrast is nonnegative at each order")
        M[j]=F
    def tail(x,switches):
        # Keep the y7 column, then sum through every intervening
        # vertex. The two individual cells may contain negative dot
        # products even though their complete contraction is positive.
        pair={8:r}
        for b in range(k//2):
            pair[10+2*b]=1+min(b,switches)%2
        t=np.zeros((Q+1,n))
        t[0,zones[r][0]]=1
        for j in range(7,N+1):
            R=M[j]
            if j in pair:
                z=pair[j]
                block=idx==z
                local=(gram-p)*np.outer(block,block)/math.sqrt(sizes[z]-1)
                R=R*local
            t=np.stack([np.einsum("ki,kij->j",t[:l+1],R[l::-1]) for l in range(Q+1)])
            if j==N:
                break
            g=masked(k,j+1,r)
            if j+1==N-10:
                g=g*(np.arange(n)==x)
            elif j+1 in pair:
                g=g*(idx==pair[j+1])
            elif j not in pair:
                g=g*a
            t*=g
        answer=t[:,x]
        start=2+switches+int(idx[x]!=r)
        need((answer[:start]==0).all() and answer[start]>0,
             "one flip between each two prescribed blocks, including entry and exit")
        need((answer>=0).all(),"all paired tail coefficients are nonnegative")
        return answer
    least=1.
    for x in (0,9,20):
        moments=[]
        for cnt in (0,2,4,6):
            terms=tail(x,cnt)
            weight=np.array([BETA**j/math.prod(range(N+1,N+1+j)) for j in range(Q+1)])
            row=weight*terms
            prob=row/row.sum()
            moments.append([sum(prob[j]*math.prod(BETA*k/(N+j+l) for l in range(1,t+1))
                              for j in range(Q+1)) for t in range(4)])
        least=min(least,np.linalg.svd(moments,compute_uv=False)[-1])
    need(least>1.e-10,"finite check of the moment separation before passage to the limit")
    print("recheck retained pairs, first 16 tail coefficients, k=15, least moment singular value",least)


def recheck_late_price(k=15,terms=17,exact=True,by_bit=False):
    """The controller can use the same old triple, the newer sixth
    cell or the actual bit-dependent input. Sum the fresh sectors
    on their own birth edge before inversion. No memory is removed."""
    from itertools import product as it
    from functools import lru_cache
    w="XXXYYYXY"
    cut,L,N,_=record_clock(k,w)
    need((cut,N)==(6,k+27),"unchanged clock for the two holders")
    if by_bit:
        # The seventh call now changes with the bit. The part after
        # the reversed fourth call is still exactly the same.
        cut,L=7,k+4
    mul,inv,sub,prior,push,tr,skip,empty,diag,base,top,roles,I,den=record_series(
        k,w,terms=terms,exact=exact,kernel=True)
    ns=terms+2
    sizes=(8,10,12,1)
    states=[]
    def store(A,Y,total=None):
        states.append((A,Y,tr(Y) if total is None else total+tr(Y)))
        return len(states)-1
    def axis(m,s):
        return roles[(m+s)%3] if m<3 else I
    def at5(m,s,f,g):
        X=axis(m,s)
        # The old frame X^g is applied AFTER the birth of M6.
        return [(X if g else I)@(q if f else X) for q in roles]
    def at6(m,s,g):
        X=axis(m,s)
        return [X@q@X.T for q in roles] if g else roles
    @lru_cache(None)
    def leaf(m,f,g):
        def upper(t):
            G=at5(m,t,f,g)
            return prior(prior(top,roles),[x.T for x in G])
        us=[at6(m,s,g) for s in (0,1)]
        return middle(us,upper(0),upper(1),g)

    @lru_cache(None)
    def upper_pair(m,g0,f0,g1,f1):
        def upper(t,f):
            fifth=[axis(m,t).T]*3 if not f else roles
            return prior(prior(prior(top,roles),fifth),roles)
        us=[[axis(m,t)]*3 if g else roles for t,g in enumerate((g0,g1))]
        a0,a1=upper(0,f0),upper(1,f1)
        U,V=prior(a0,us[0]),prior(a1,us[1])
        M=sub(push(skip(a0,1,None),us[0],factor=22**2),
              push(skip(a1,1,None),us[1],factor=22**2))
        return U,V,mul(mul(skip(V,0,-1),M),skip(U,0,-1))

    @lru_cache(None)
    def seventh(m,left,upper):
        # q is the first actual Y record of the returning contact.
        # Descend across its own birth before inverting at the last
        # field slot. The initial branch and every return share q.
        D=tuple(x.copy() for x in base)
        E=tuple(x.copy() for x in base)
        M=empty(ns-1),diag(ns-1)
        for q,choice in enumerate(upper):
            A,B,T=upper_pair(m,*choice)
            for out,child in ((D,A),(E,B)):
                for x,y in zip(out,push(child,roles,member=q)):
                    x[2:]-=y[:-2]
            for x,y in zip(M,push(T,roles,member=q,factor=22**2)):
                x+=y
        us=[[axis(m,t)]*3 if g else roles for t,g in enumerate(left)]
        return sweep(us,inv(D),inv(E),M,None,L-2)

    def middle(us,a0,a1,g):
        U,V=prior(a0,us[0]),prior(a1,us[1])
        M=sub(push(skip(a0,1,None),us[0],factor=22**2),
              push(skip(a1,1,None),us[1],factor=22**2))
        return sweep(us,U,V,M,g,L-1)

    def sweep(us,U,V,M,g,start):
        for j in range(start,0,-1):
            T=mul(mul(skip(V,0,-1),M),skip(U,0,-1))
            if j>1:
                lag=min(j-1,L-j)
                if by_bit:
                    gate=roles if lag==1 else None
                else:
                    gate=roles if lag==2 or lag==1 and not g else None
                M=push(T,gate,factor=22**2)
                U,V=prior(U,gate),prior(V,gate)
        result=[]
        for u in us:
            A=prior(U,u)
            Y=mul(skip(A,0,-1),push(T,u,factor=22**2))
            result.append(store(A,Y))
        return result
    @lru_cache(None)
    def lower(parts):
        # Each part names the next cell sector (-1 = the whole cell),
        # the child, and the exact operator on that birth.
        D=tuple(x.copy() for x in base)
        K=empty(ns-1),diag(ns-1)
        total=0
        for member,id_,op in parts:
            A,Y,S=states[id_]
            if op is None:
                gate=None
            elif op=="Y":
                gate=roles
            elif len(op)==2:
                gate=[axis(*op)]*3
            else:
                gate=at5(*op)
            for x,y in zip(D,push(A,gate,member=member)):
                x[2:]-=y[:-2]
            if any(t.any() for t in Y):
                for x,y in zip(K,push(mul(Y,skip(A,0,-1)),gate,member=member)):
                    x[2:]+=y[:-2]
            total=total+(31 if member==-1 else sizes[member])*S
        A=inv(D)
        Y=mul(skip(A,0,-1),K)
        return store(A,Y,total)
    def contraction(first,second,renew=True):
        result=0
        for s in range(2):
            layer={}
            for m,i,j,l in it(range(4),repeat=4):
                f=int((i,j,l) in first)
                def arm(d):
                    g=int((i,j,d) in second)
                    return d,leaf(m,f,g)[s],(m,s,f,g)
                if renew:
                    h=lower(tuple(arm(d) for d in range(4)))
                else:
                    # The second command reads the very same three old
                    # addresses. No selection on the sixth cell.
                    g=int((i,j,l) in second)
                    h=lower(((-1,leaf(m,f,g)[s],(m,s,f,g)),))
                layer[m,i,j,l]=lower(((-1,h,"Y"),))
            for depth in (3,2,1,0):
                layer={key:lower(tuple((j,layer[key+(j,)],(key[0],s) if key else None)
                                       for j in range(4))) for key in it(range(4),repeat=depth)}
            result=result+(-1)**s*states[layer[()]][2]
        return result
    if by_bit:
        def cycle(k,i,j,l):
            return int(k is None or (i,j,l)!=(k,(k+2)%3,(k+1)%3))
        def fixed_memory(entering,finishing):
            result=0
            for s in range(2):
                layer={}
                for m,i,j,l in it(range(4),repeat=4):
                    def port(d):
                        # The s=1 inputs are retained even though the
                        # sharp verification starts on s=0.
                        late=d if m!=3 and i in (m,3) else l
                        gs=tuple(cycle(entering,i,j,t) for t in (l,late))
                        def exit_choice(q):
                            recent=q if m!=3 and i in (m,3) else l
                            return tuple(cycle(k0,i,j,t) for t in (l,recent)
                                         for k0 in (entering,finishing))
                        h=seventh(m,gs,tuple(exit_choice(q) for q in range(4)))[s]
                        h=lower(((-1,h,"Y"),))
                        h=lower(((-1,h,(m,s,gs[s],0)),))
                        return d,h,"Y"
                    layer[m,i,j,l]=lower(tuple(port(d) for d in range(4)))
                for depth in (3,2,1,0):
                    layer={key:lower(tuple((j,layer[key+(j,)],(key[0],s) if key else None)
                                          for j in range(4))) for key in it(range(4),repeat=depth)}
                result=result+(-1)**s*states[layer[()]][2]
            return result
        rows=tuple(fixed_memory(i,j) for i,j in ((0,2),(2,0),(0,0),(None,None)))
        intervals=[record_price_interval(v,cut,L,den,terms,exact) for v in rows]
        seventh.cache_clear()
        upper_pair.cache_clear()
        lower.cache_clear()
        states.clear()
        return intervals,rows
    no=frozenset()
    full=frozenset(it(range(4),repeat=3))
    all3=frozenset(z for z in full if len(set(z))==3 and 3 not in z)
    half=frozenset(((0,1,2),(1,2,0),(2,0,1)))
    def evaluate(rows):
        return record_price_interval(rows,cut,L,den,terms,exact)
    u=contraction(full,full)
    v=contraction(no,no)
    one=contraction(half,all3)
    two=contraction(all3,half)
    visible=full-all3
    rows=(u,v,one,two,contraction(visible,full,False),
          contraction(full,visible,False),contraction(visible,visible,False))
    result=[evaluate(t) for t in rows]
    lower.cache_clear()
    leaf.cache_clear()
    states.clear()
    return result,rows


def recheck_late(pure):
    from fractions import Fraction as F
    r,rows=recheck_late_price()
    coverage_fixed_price(r)
    u,v,a0,a1=rows[:4]
    need(r[0]==pure,"identical exact interval at every order for the homogeneous S")
    need((v[:9]==0).all() and (v[9]!=0).any(),
         "the actual L starts eight degrees later at the common cut")
    for row,count in ((a0,5760),(a1,2880)):
        need((row[:3]*31**3==count*u[:3]).all(),
             "exact common coefficients before the two adjacent birth edges matter")
    need(r[3][0]>0,"positive returning meter at the changed last control")
    lo,hi=r[2][0]/r[3][1],r[2][1]/r[3][0]
    need(F(20000000879,10**10)<lo<hi<F(20000001314,10**10),
         "same-zone comparisons do not force equality even with a real handoff")
    total=31**3
    seen=total-5760
    for i,count in ((4,total),(5,seen),(6,seen)):
        need((rows[i][:3]*total==count*u[:3]).all(),
             "the fixed-address transfer keeps the rank coefficient")
    f0,f1=r[4][0]/r[5][1],r[4][1]/r[5][0]
    s0,s1=r[6][0]/r[0][1],r[6][1]/r[0][0]
    need(F(12396904820,10**10)<f0<f1<F(12396904860,10**10),
         "even switching holders inside each word is invisible from the root")
    need(F(8066530147,10**10)<s0<s1<F(8066530173,10**10),
         "the balanced nominal words also violate equality")
    print("recheck common addresses 234, 17 terms and tails, inside and completed",
          float(f0),float(f1),float(s0),float(s1))
    v,_=recheck_late_price(k=120,terms=8,exact=False)
    close(v[4][0]/v[5][0],total/seen,"leading transfer normalization",1.e-8)
    print("recheck fixed addresses 234, inside, k=120",v[4][0]/v[5][0])
    n=2*(120+6)+2
    for count,(q,coef,weights) in zip((5760,2880),v[2:]):
        target=record_response("XXXYYYXY")*count/31**3
        close(coef[2],target,"the last control supplies the first nonsuppressed term",1.e-7)
        close(q/(target*weights[2]),1.,"actual positive coefficient on the long program",.004)
    print("recheck crossed comparison with no change of zone, full ratios, k=15 and 120",
          float(lo),float(hi),v[2][0]/v[3][0])


def recheck_fibres():
    """Resolve the mixed rule directly before any heat average. In
    particular, at the three birth levels one must sum the incoming
    blocks BEFORE inverting. The off-diagonal history terms are kept.
    The scalar below is the first order in the remote resolvent, with
    its own K_L, prior to any approximation by the rank fractions."""
    from itertools import product as it
    short="XXXYYYXY"
    long="XXXYXYYY"
    words=(long,short)
    masks=tuple(it(range(4),repeat=3))
    all3=frozenset(z for z in masks if len(set(z))==3 and 3 not in z)
    half=frozenset(((0,1,2),(1,2,0),(2,0,1)))
    rest=frozenset(masks)-all3
    dims=(8,10,12,1)
    def rank(mask):
        return sum(math.prod(dims[i] for i in z) for z in mask)
    def parts(k,terms,exact=False):
        pfx=[{},{}]
        for w,block in zip(words,pfx):
            record_series(k,w,terms=terms,prefix=block,exact=exact)
        return pfx
    def response(P,selected,scope):
        # Columns in the scope all have the same distance to the second
        # active contact. One may not mix their factorial units.
        tag=int(scope<=selected)
        need(scope and (tag or not scope&selected),"one length for the angular insertion")
        block=P[tag]
        ns,b,L=(block[t] for t in ("ns","b","L"))
        mul,tr,push,inv,skip,base=(block[t] for t in ("mul","tr","push","inv","skip","base"))
        # There are at least three free cells on every higher trace.
        def share(x):
            a,r=divmod(x,31**3)
            need(r==0,"unconditioned exact trace before the branch")
            return a*rank(scope)
        exact=block["den"]!=1
        if exact:
            rows=np.vectorize(share,otypes=[object])(block["upper"])
        else:
            rows=block["upper"]*(rank(scope)/31**3)
        for s in range(2):
            # Cache each repeated leaf under the same word and old m.
            layer={}
            for m,z in it(range(4),masks):
                A,T=P[int(z in selected)][s,m]
                layer[(m,)+z]=(A,T if z in scope else None)
            for depth in range(4,-1,-1):
                out={}
                for key,(A,T) in layer.items():
                    if T is not None:
                        rows+=(-1)**s*math.prod(dims[i] for i in key)*tr(T)
                    if not depth:
                        continue
                    prev=key[:-1]
                    if prev not in out:
                        out[prev]=[tuple(x.copy() for x in base),None]
                    D=out[prev][0]
                    for x,y in zip(D,push(A,member=key[-1])):
                        x[2:]-=y[:-2]
                    if T is not None:
                        if out[prev][1] is None:
                            out[prev][1]=tuple(np.zeros_like(x) for x in T)
                        for x,y in zip(out[prev][1],push(mul(T,skip(A,0,-1)),member=key[-1])):
                            x[2:]+=y[:-2]
                layer={}
                for key,(D,K) in out.items():
                    A=inv(D)
                    layer[key]=A,None if K is None else mul(skip(A,0,-1),K)
        if exact:
            return rows
        n=2*L+2
        weights=np.array([BETA**j/math.prod(range(n,n+j)) for j in range(ns-2)])
        coef=rows[1:,0]/(4*31**(b-1))
        return weights@coef,coef
    empty=frozenset()
    full=frozenset(masks)
    # Decisive coefficients separately in Z[p]. Keep the denominator
    # of each order including the real number of every prior birth.
    E=parts(15,7,exact=True)
    ml=response(E,empty,full)
    mv=response(E,empty,rest)
    mt=response(E,full,full)
    ma=response(E,all3,all3)
    mc=response(E,all3,rest)
    need(np.array_equal(mv+response(E,empty,all3),ml),"exact sum on all old names")
    need(np.array_equal(ma[:6]*31**3,mt[:6]*rank(all3)),"exact short-order window")
    need(np.array_equal(mv[:6],mc[:6]),"exact visible long-order window")
    P=parts(15,14)
    l,cl=response(P,empty,frozenset(masks))
    t,ct=response(P,frozenset(masks),frozenset(masks))
    for w,cf in zip(words,(cl,ct)):
        ref=record_series(15,w,terms=len(cf))[1]
        close((cf-ref)/(1+abs(ref)),0.,"direct Schur contraction on the true coefficient scale",8.e-13)
        close(cf[:5],ref[:5],"absolute error at all leading orders",5.e-13)
    v0,c0=response(P,empty,rest)
    v1,c1=response(P,all3,rest)
    frozen,cf=response(P,empty,all3)
    close((c0+cf-cl)/(1+abs(cl)),0.,"common work decomposes at its actual derivative",8.e-13)
    active,ca=response(P,all3,all3)
    reduced,_=response(P,half,half)
    other,_=response(P,half,frozenset(masks)-half)
    # A changed rule in the other block must leave the selected
    # component, cross a differing gate and return before it matters.
    close(c0[:5],c1[:5],"no short crossing between two control sectors")
    close(ca[:5],ct[:5]*rank(all3)/31**3,"cut is exact through index four")
    ratio=(BETA/22)**8/31**2/math.prod(range(44,52))
    both=l*ratio/(v1*ratio+active)
    unequal=(reduced+other*ratio)/(v1*ratio+active)
    need(7.195e-29<both<7.197e-29 and .49999998<unequal<.50000002,
         "the direct calculation reproduces both full clock bounds")
    need(v0>0 and v1>0 and frozen>0 and active>0,"all four partial gain signs")
    close(v0/v1,1.,"independent hidden equation restores a common leading source",1.e-7)
    # Same delay for the last input, but the two complete comparisons
    # are run separately on the two rulers. Their laws may now depend
    # on M2 and M3 alone. Include every crossing of their birth edges.
    rm0=frozenset(z for z in masks if set(z[:2])=={0,2})
    rm1=frozenset(z for z in masks if set(z[:2])=={1,2})
    need((rank(rm0),rank(rm1))==(31*192,31*240),"actual invariant dimensions")
    def linked(Q):
        return response(P,Q,Q)[0]+ratio*response(P,Q,full-Q)[0]
    q=linked(rm0)/linked(rm1)
    need(.79999999<q<.80000001,"no error on separate rulers and unequal field gains")
    print("recheck own readers only, actual derivative ratio before angular tail",q)
    print("recheck direct prefix contraction, partial visible, hidden and ratios",
          v0,v1,frozen,active,both,unequal)
    # Independent stationary equation for the hidden angular motion.
    # Its old compression is genuinely inside the interval on readiness.
    for c in (p**2+p**4-4*a*p**4,p**2+p**4+4*a*p**4,0.,1.):
        P0=np.diag([1.,0.])
        r=math.sqrt(c*(1-c))
        Q=np.array([[c,r],[r,1-c]])
        K=product(P0,Q)-product(Q,P0)
        dQ=product(K,Q)-product(Q,K)
        close(np.trace(product(P0,dQ)),2*c*(1-c),"actual commutator stationarity test")
        need((np.max(abs(K))==0)==(c==0 or c==1),"independent angle cannot be ignored")


def recheck_confirmation():
    """A first conclusive equality on the two coherent parts of one
    record. Use the whole right regular representation, never a
    preferred input name or a conditional division by success."""
    from itertools import product as it
    G=scene.matrix.__globals__
    Q=G["Q"]
    names=G["NAMES"]
    def right(q):
        return np.eye(16,dtype=int)[:,[names.index((c,G["mul"](g,q))) for c,g in names]]
    I,X,Y,V=map(right,Q)
    Z=X@X
    axes=X,Y,V
    nameset=[s@u for u in (I,X,Y,V) for s in (I,Z)]
    for op in nameset[1:]:
        need(np.array_equal(op,Z) or np.array_equal(op@op,Z),
             "a nonidentity relative name generates the central sign")
    # The first comparison held at a true match. All permissible
    # inputs on the second encounter are still tested separately.
    for m in range(3):
        index=list(it(range(2),range(3)))
        good=[i==(m+s)%3 for s,i in index]
        for central in (False,True):
            D=[(I if ok else Z) if central else axes[i].T@axes[(m+s)%3]
               for (s,i),ok in zip(index,good)]
            def packet(M):
                return np.vstack((a*I,p*M))
            bad=np.hstack([packet(M) for ok,M in zip(good,D) if not ok])
            yes=np.hstack([packet(M) for ok,M in zip(good,D) if ok])
            # Orthogonal projection onto all possible confirmations.
            U,sigma,_=np.linalg.svd(bad,full_matrices=False)
            K=product(U[:,sigma<1.e-10],U[:,sigma<1.e-10].T)
            close(product(K,bad),0.,"all unequal columns annihilated")
            if central:
                effect=product(yes.T,K,yes)
                close(np.diag(effect),2*p**3,"one first conclusive equality, no knowledge of g")
                need(np.linalg.norm(product(bad.T,yes))>0,"not a deterministic one-shot test")
            else:
                close(product(K,yes),0.,"displacement has no such conclusive equality")
                # If the work bit survives as a visible label, a different
                # character of the quotient may be selected on each part.
                # The old name g is still unavailable.
                for ((s,i),ok,d) in zip(index,good,D):
                    B=(I+Z)@(I+axes[(m+s)%3])@(I-axes[(m+s+1)%3])/8
                    close(product(B,B),B,"even one-dimensional character per c")
                    close(product(B,d),(1 if ok else -1)*B,"same verdict in each indicated fibre")
                    eig=np.hstack((p*B,a*B))
                    close(product(eig,eig.T),B,"contractive test")
                    read=product(eig,packet(d))
                    close(np.diag(product(read.T,read)),p**3/2 if ok else 0.,
                          "a retained bit permits conclusive equality for a noncentral shift")
            # Gauge-dependent reference: extract the relative difference
            # of the two parts, including arbitrary noncentral factors.
            if not central:
                continue
            base=axes[m]
            blank=[axes[i]@axes[(m+s)%3] for s,i in index]
            actual=[d@base@q for d,q in zip(D,blank)]
            for i,j in it(range(6),repeat=2):
                rel=I if good[i]==good[j] else Z
                need(np.array_equal(actual[j].T@actual[i],rel@blank[j].T@blank[i]),
                     "a moving common reference cancels before the readout")
    lo=p**2+p**4-4*a*p**4
    hi=p**2+p**4+4*a*p**4
    need(0<lo<hi<1,"both field ports supply all right-name components")
    print("recheck confirmation, maximal sharp central mass, displacement mass, both-port bounds",
          2*p**3,0.,lo,hi)


def recheck_clock():
    """Both programs have four real X and four live Y calls. The
    first three X are identical; the same frozen prefix controls
    positions 5 and 7 on entry and the inverse positions on return."""
    from itertools import product as it
    G=scene.matrix.__globals__
    names=G["NAMES"]
    def right(q):
        return np.eye(16,dtype=int)[:,[names.index((c,G["mul"](g,q))) for c,g in names]]
    I,X,Y,V=map(right,G["Q"])
    axes=X,Y,V
    Z=X@X
    words=("XXXYXYYY","XXXYYYXY")
    def sign(m,s,i):
        return int(m!=3 and (m+s)%3!=i)
    def hist(word,m,s,ref):
        out=[I]
        for j,letter in enumerate(word):
            op=(Z if m==3 else axes[(m+s)%3]) if letter=="X" else axes[ref[j]]
            need(np.trace(op)==0,"no waiting slot on any name")
            out.append(op@out[-1])
        return np.array(out)
    for m in range(4):
        truth=list(it(range(2),range(3)))
        for word in words:
            endpoints={}
            for s,i in truth:
                end=hist(word,m,s,[i]*8)[-1]
                need(np.array_equal(end,Z if sign(m,s,i) else I),
                     "the same ternary verdict on the entire old basis")
                endpoints[s,i]=end
                need(np.array_equal(hist("XXXXYYYY",m,s,[i]*8)[-1],I),"grouped control")
            for s,i,t,j in it(range(2),range(3),range(2),range(3)):
                rel=endpoints[t,j].T@endpoints[s,i]
                need(np.array_equal(rel,Z if sign(m,s,i)^sign(m,t,j) else I),
                     "all pairs of verdicts with the old name hidden")
    weights=(8,10,12,1)
    def active(z):
        return len(set(z))==3 and 3 not in z
    def even(z):
        return z in ((0,1,2),(1,2,0),(2,0,1))
    def rank(test):
        return sum(math.prod(weights[x] for x in seq) for seq in it(range(4),repeat=3) if test(seq))
    need(rank(active)==5760==2*rank(even),"unconditional trace multiplicities")
    # All chronological substitutions at any one site including
    # changes in the births before the program has been selected.
    for base,j,alt in it(range(3),range(8),range(3)):
        ref=[base]*8
        ref[j]=alt
        for z in it(*[(x,3) for x in ref[:3]]):
            need(not active(z),"no switching of program on a single changed reference")
    for m,s in it(range(3),range(2)):
        ref=[2]*8
        ref[4]=0
        last=[hist(w,m,s,ref)[-1] for w in words]
        need(np.all(np.diag(last[0].T@last[1])==0),
             "a real counterfactual test on the hidden triple would distinguish the words")
    print("recheck same verdict on all constant pairs, H ranks and paid denominator",
          rank(even),rank(active),sum(weights)**3)


def recheck_unseen():
    """Sector exclusion with exactly the K(9,11,13) scene and the
    actual h_x. Average over zone permutations. A surviving component
    cannot carry two different nontrivial zone factors at the root."""
    from itertools import permutations
    sizes=(9,11,13)
    H=np.zeros((31,33))
    H[0]=a
    r=1
    t=0
    zones=[]
    for n in sizes:
        D=np.eye(n)-np.ones((n,n))/n
        # An orthonormal basis for the zero-sum part.
        U=np.linalg.qr(D[:,:n-1])[0]
        H[r:r+n-1,t:t+n]=p*math.sqrt(n/(n-1))*U.T
        close(product(U,U.T),D,"archive projector")
        zones.append((slice(r,r+n-1),slice(t,t+n)))
        r+=n-1
        t+=n
    A=np.ones((33,33))
    for _,s in zones:
        A[s,s]=0
    dist=(A.sum(axis=1)+2)**(-.5)
    B=dist[:,None]*A*dist[None,:]
    births=np.zeros((33,31,33))
    births[np.arange(33),:,np.arange(33)]=H.T
    blockers=[]
    for k,(q,w) in enumerate(zones):
        pi=np.eye(33)
        pi[w,w]=1/sizes[k]
        blockers.append(np.eye(33)-pi)
        # Generators of the actual root symmetry with an identity
        # action on the already received first M and old work.
        for b in range(w.start,w.stop-1):
            P=np.eye(33)
            P[[b,b+1]]=P[[b+1,b]]
            U=np.eye(31)
            U[q,q]=(sizes[k]-1)/(sizes[k]*p*p)*product(H[q,w],P[w,w],H[q,w].T)
            close(product(P,B),B,"actual horizontal transfer")
            close(product(P,np.diag(dist**2)),product(np.diag(dist**2),P),"actual conductances")
            close(product(U,H),product(H,P),"covariant birth and its adjoint")
            close(product(U.T,U),np.eye(31),"all 31 memory directions")
            close(np.einsum('xy,ij,yjb->xib',P,U,births),
                  np.einsum('xib,by->xiy',births,P),"growth intertwines the zone action")
        close(H[q,w].mean(axis=1),0.,"zero singlet on each marked sector")
    for i,j in permutations(range(3),2):
        close(product(blockers[i],blockers[j]),0.,"two independent nontrivial zones excluded")
    close(np.einsum('xib,xic->bc',births,births),np.eye(33),"full isometry")
    # An actual path from an arbitrary vertex, with horizontal moves
    # between each of the three births: cancellation is before norms.
    for i,j,k in permutations(range(3)):
        q,s=zones[i]
        r,t=zones[j]
        u,v=zones[k]
        block=product(B[v,t]*H[r,t][0],B[t,s])
        close(block,0.,"the intermediate nonempty direction has zero mean")
    print("recheck exclusion at layer four, old root and all zone generators",33,30)


def coverage_price(pure):
    """Complete derivative at the seventh call. The new upper Y record
    is summed before inversion. Compare to the homogeneous calculation
    at a different cut and to an independent closed-path coefficient."""
    from fractions import Fraction as F
    from itertools import product as it
    from math import prod
    n=(9,11,13)
    d=(8,10,12)
    k,L,N=15,19,42
    length=2*L+2
    def weight(i):
        return F(960*d[i]*(31-d[(i+1)%3]),31**4)
    def lead(i):
        b=[x*13/(22*(35-x)) for x in n[:2]]
        r=[22*p/(35-x) for x in n[:2]]
        C=2*sum(v*t*(1-2*t)/(1-t) for v,t in zip(b,r))
        need(C<0 and min(r)>.5,"two surviving geometric tails have the same sign")
        return C*C/13*float(weight(i))
    # Each altered slice contributes 960 times its own d_i times
    # an odd number. These valuations cannot cancel even if all other
    # entries of the two tables are arbitrary.
    need([y&-y for y in d]==[8,2,4],"distinct powers of two in the old marker")
    for i in range(3):
        j=(i+2)%3
        u=d[(i+1)%3]
        for x,y,t in it((0,1),repeat=3):
            s=x+d[i]*y+d[j]*t
            Delta=d[i]*d[i]*d[j]*((s+u)*(31-s-u)-s*(31-s))
            need(Delta==960*d[i]*(31-u-2*s) and (31-u-2*s)%2==1,
                 "no choice of the other three values erases this contribution")
    need(weight(0)/weight(2)==F(14,23),"two equally ranked controls give unequal gains")
    v,w=recheck_late_price(k=k,terms=19,exact=True,by_bit=True)
    # A unique climb and descent, two horizontal steps. No excursions
    # are possible here. Reconstruct BOTH exact coefficients of 1,p.
    den=3432*120
    two=sum(F(x*y,(35-x)*(35-y))*F(22**2,(35-x)*(35-y))**L
            for x in n for y in n if x!=y)
    u0,u1=1,0
    for _ in range(L):
        u0,u1=u1,u0-u1
    for row,i in zip(w,(0,2,0,None)):
        part=0 if i is None else weight(i)
        scale=2*part*two*den**length*4*31**6
        need(tuple(row[1])==(scale*u0,scale*u1),"direct unbroken loop in the golden ring")
    need(any((w[0][j]!=w[2][j]).any() for j in range(5,20)),
         "the other holder still affects the finite series")
    beta_lo,beta_hi=F(7639320224,10**10),F(7639320226,10**10)
    poly=lambda t:t*t-6*t+4
    need(poly(beta_lo)>0>poly(beta_hi),"true beta bracket")
    ratio=lambda t:(t/22)**4/(31*prod(range(length,length+4)))
    need(v[3][0]<=ratio(beta_lo)*pure[0]<=ratio(beta_hi)*pure[1]<=v[3][1],
         "the checked homogeneous S interval is enclosed at the seventh cut")
    lo,hi=v[0][0]/v[1][1],v[0][1]/v[1][0]
    need(F(6086954359,10**10)<lo<hi<F(6086954361,10**10),
         "two simultaneous angular bounds with the SAME full denominator")
    need(F(5451709655,10**15)<v[0][0]<v[0][1]<F(5451709657,10**15)
         and F(8956383329,10**15)<v[1][0]<v[1][1]<F(8956383331,10**15),
         "both derivatives nonzero including both tails")
    # Absolute bounds do not replace the common denominator by an
    # independent logarithm. 359 D* <= Z <= 425 D* and exp(beta)<2.15.
    width=64*sum(31**l*2**(int(l>=N-9)+int(l>=N-4)) for l in range(N+1))
    def factor(t):
        return F(2*31**6,22**(2*L)*math.factorial(length-1))*t**(length-1)
    unit=factor(beta_lo)/(F(215,100)*425*width),factor(beta_hi)/(359*width)
    print("coverage both orientations, full angular enclosures",
          [list(map(float,x)) for x in v[:3]],"ratio",float(lo),float(hi))
    print("coverage full D*, absolute partials, common feedback",width,
          [[float(q[0]*unit[0]),float(q[1]*unit[1])] for q in v[:2]],
          -3*(width-256*31**N)*math.log1p(-z*p**2))
    test,_=recheck_late_price(k=120,terms=8,exact=False,by_bit=True)
    for j,i in enumerate((0,2,0)):
        close(test[j][1][2]/lead(i),1.,"closed paths and conditional variance agree",1.e-7)
    rho=test[0][0]/test[1][0]
    close(rho,14/23,"the physical k=120 calculation, without a claim on its remainder",1.e-6)
    print("coverage true length 120, eight coefficients, limit constants and ratio",
          lead(0),lead(2),rho)
    return float(hi)


def recheck_price():
    """Rigorous all-orders enclosures, including the visits below the
    three controlling cells. The H fraction weights the linear term
    of the derivative at a cut, never the two log partition functions."""
    from fractions import Fraction as F
    from math import prod, factorial
    k=15
    long,short="XXXYXYYY","XXXYYYXY"
    b,L,N,_=record_clock(k,short)
    n=2*L+2
    need((b,L,N)==(6,21,42) and record_clock(k,long)[:3]==(4,25,42),
         "two equal-duration, four X and four Y clocks")
    lo,hi=2*(1-F(61803398876,10**11)),2*(1-F(61803398874,10**11))
    need((1-hi/2)**2<hi/2 and (1-lo/2)**2>lo/2,
         "rational bracket of the golden weight")
    ex=F(215,100)
    need(sum(hi**j/factorial(j) for j in range(15))+hi**15/factorial(15)/(1-hi/16)<ex,
         "explicit exponential boundary")
    ratio=lambda t: (t/22)**8/(31**2*prod(range(n,n+8)))
    # S from this routine includes the angular tail for a homogeneous
    # word. Comparison at the same cut involves two angular tails.
    l,r=[record_series(k,w,terms=17,exact=True) for w in (long,short)]
    need(0<l[0]<l[1] and 0<r[0]<r[1],"full positive angular slopes")
    recheck_late(r)
    cover=coverage_price(r)
    l=ratio(lo)*l[0],ratio(hi)*l[1]
    cross=F(8*31*33,22**6)*hi**5*ex/prod(range(n,n+5))
    tail=31*265*ex*(hi/22)**(2*L)/prod(range(n,n+2*L))
    need(cross<F(2,10**13) and tail<F(1,10**80),"all returns and higher angular powers")
    def mixed(a):
        # Use the common cut at b=6 for both the mixed derivative
        # and the reference convex combination. Each has its own
        # higher angular terms even before moving the long cut to b=4.
        return (1-a)*l[0]+a*r[0]-cross-2*tail,(1-a)*l[1]+a*r[1]+cross+2*tail
    h=F(5760,31**3)
    first,second=mixed(F(192,31**2)),mixed(F(240,31**2))
    linked=first[0]/second[1],first[1]/second[0]
    need(F(79999999,10**8)<linked[0]<linked[1]<F(80000001,10**8),
         "unequal gains despite full correct comparisons with a renewed cell")
    print("recheck original clock, separate meters, rigorous ratio",list(map(float,linked)))
    j=mixed(h)
    u=mixed(h/2)
    bounds=(l[0]/j[1],l[1]/j[0])
    half=(u[0]/j[1],u[1]/j[0])
    need(0<F(7195,10**32)<bounds[0]<bounds[1]<F(7197,10**32),
         "the scalar equation is suppressed on the common price")
    need(F(49999998,10**8)<half[0]<half[1]<F(50000002,10**8),
         "finite price resolution of the unequal nondegenerate rulers")
    d=32*sum(31**j*2**(int(j>=N-9)+int(j>=N-4)) for j in range(N+1))
    # Two simultaneous meter blocks of working width 32 each.
    feedback=-6*(d-128*31**N)*math.log1p(-z*p**2)
    print("recheck true width per ruler, two-block feedback",d,feedback)
    print("recheck common K_short units, long and short",list(map(float,l)),list(map(float,r)))
    print("recheck crossing allowance, high powers",float(cross),float(tail))
    print("recheck full 15-step mixed ratios",list(map(float,bounds)),list(map(float,half)))
    for w in (long,short):
        b,L,_,_=record_clock(120,w)
        n=2*L+2
        trial=record_series(120,w,terms=8)[0]*n*(n+1)/BETA**2
        close(trial/record_response(w),1.,"finite consistency of the actual leading constant",.004)
        print("recheck leading coefficient and real k=120 check",w,record_response(w),trial)
    return float(bounds[1]),cover


def recheck_fields(rho,cover):
    from fractions import Fraction as F
    from math import factorial as fac
    J=F(16**12*fac(24)**2,fac(49))**3*F(16**12*144*fac(22)**2,fac(45)*47)
    q=np.array([float(6*J),float(6*J),float(12*J)])
    loc=np.array([.48,.42,.57,.55])
    def original(amp):
        x,dx,g,H=phase_bump_state(loc,np.array(amp))
        rows=phase_original_rows(x,dx)
        need(rows.shape==(2,74),"two whole unweighted sources")
        close(rows[:,16:64],0.,"the two independent connections")
        close(rows[:,66:],0.,"eight multipliers")
        return rows,x
    rows,_=original([.02,.02])
    collapsed,_=original([.02,0.])
    close(collapsed[1],0.,"the other ruler on the flat solution")
    full=31**3
    visible=full-5760
    for s in (1.,.5,.8,2.,full/visible,visible/full,cover,1/cover,14/23,23/14,
              full/2974,27/77,769/961,123/155,rho):
        weights=2*np.array([s,1.])/(1+s)
        total=np.einsum("j,ji->i",weights,rows)
        close(total[:16],rows.sum(axis=0)[:16],"equal total coframe response")
        close(total[64:66],weights*rows.sum(axis=0)[64:66],"independent measured scalar rows")
        physical=q*np.r_[weights,1.]
        print("recheck one scale, integrated responses per amplitude and its square",physical)
    need(abs(collapsed.sum(axis=0)[64])>.01,"nonzero unweighted scalar equation")
    need(np.linalg.norm(weights[0]*collapsed[0],np.inf)<1.e-26,
         "every one of 74 entries of the weak block is suppressed even off shell")
    tau=F(121,100)
    correct=F(1,3)/tau**2
    need(correct==F(3,2)*(1+49)/225/tau**2,"nonvacuum exact target")
    defect=correct-F(1+2*49,225)/tau**2
    need(defect!=0,"unequal gains fail on a solution, without a singular row removal")
    # Conversely a solution of the asymmetric system with both fields
    # nonzero, and the lapse residual in the target system.
    need(correct==F(1+2*121,27**2)/tau**2,"solution at the two nonzero unequal weights")
    reverse=correct-F(3,2)*F(1+121,27**2)/tau**2
    need(defect*tau**2==-F(8,75) and reverse*tau**2==F(20,243),
         "the error remains in both directions, for every positive time")
    need(F(1,3)-F(4+5*49,3*225)==-F(8,225),"the stationary asymmetric pair fails on the target")
    need(F(4+5*9,3*49)==F(1,3) and F(1,3)-F(3,2)*F(1+9,49)==F(4,147),
         "a regular solution of the asymmetric pair fails on the target as well")
    need(F(1,3)-F(2*7**2+1,225)==-F(8,75) and F(2*11**2+1,27**2)==F(1,3),
         "the reversed weights on both regular solutions with exchanged fields")
    a0,a1=3*F(full,full+visible),3*F(visible,full+visible)
    need(F(1,3)-(a0+49*a1)/225==F(4608,134555),
         "operationally identical fixed-address readers fail on the target solution")
    b2=1/(3*(a0+4*a1))
    need((a0+4*a1)*b2==F(1,3) and F(1,3)-F(15,2)*b2==-F(576,25183),
         "a solution with both original fields fails the target in the other direction")
    a0,a1=F(42,37),F(69,37)
    need(a0+a1==3 and F(1,3)-(a0+49*a1)/225==-F(72,925),
         "same full-rank inputs, the target fails the measured source")
    amp=F(37,9*(14+4*23))
    need((a0+4*a1)*amp==F(1,3) and F(1,3)-F(15,2)*amp==F(9,212),
         "the measured source fails the target, both waves remain live")
    for x,y in ((769,961),(123,155)):
        A,B=F(3*x,x+y),F(3*y,x+y)
        forward=F(1,3)-(A+49*B)/225
        scale=F(x+y,9*(x+4*y))
        backward=F(1,3)-F(15,2)*scale
        need(A+B==3 and (A+4*B)*scale==F(1,3) and forward<0<backward,
             "the two regular waves distinguish the laws in both directions")
        print("arity exact coefficients and two lapse residuals",A,B,forward,backward)
    print("coverage independent nonvacuum residuals in both directions", -F(72,925),F(9,212))
    print("recheck independent nonvacuum profiles, both lapse residuals",float(defect),float(reverse))


def recheck():
    recheck_confirmation()
    recheck_clock()
    recheck_unseen()
    recheck_fibres()
    recheck_fields(*recheck_price())


def same_record():
    recheck()
    record_ternary()
    record_faithful()
    record_actual()
    record_shadow()
    record_hidden()
    record_pair()
    record_preference()
    record_pair(equality=True)
    record_equal_signs()
    record_blind()
    record_schedule()
    record_balance()
    record_trials()


def serial_test(coef):
    same_record()
    phase_price()
    registration_transfer()
    arm_choice()
    marked_spectrum()
    open_cut_current()
    open_tower_price()
    terminal_return_law()
    growing_record()
    causal_access()
    exact_access()
    filled_assignment()
    late_response()
    exchange_choice()
    port_returns()
    tower_test()
    recorded_variations()
    no_idle_execution()
    same_stage_test()
    clock, first = {}, {}
    for alt in (0, 1):
        curves = []
        for neg in (0, 1):
            word = returning_word(alt)[0][3:]
            suffix, starts = serial_writes(32, neg, True)
            T, ret, visits, offsets, H, edges, work = assembled_clock(word, suffix, starts)
            same_suffix(visits)
            through_blocks(T, suffix, starts, word)
            need((sum(H),edges,work)==(12384,72704,295616), "identical complete clock sizes and actual gross")
            row = ready_span(word, suffix, starts, H, T, alt)
            print("ready return mod 1000039", alt, neg, row, flush=True)
            first[alt, neg] = row[-2]
            need(row[3] == 151, "two adjacent overlaps without a second preparation")
            clock[alt,neg] = serial_moments(visits)
            L = len(H)
            need(L == 100, "old ready indicator is already zero")
            start = np.zeros((T.shape[0], 4))
            start[:32] = kron(np.eye(2)[:, :1], GOLD[:, :1], np.eye(2)[:, 1:], np.eye(4))
            value = start
            data, witness = [], []
            for t in range(1, L+94):
                value = T@value
                if t==113:
                    serial_last_order(value,offsets,word,neg,suffix,ret[0][1],visits)
                if 103<=t<=111:
                    mass = active_reentry(value, offsets, alt, neg, t, witness)
                    if t==103:
                        close(4*mass/p**3, f, "one event yields the entire signed field")
                if t==L-1:
                    # The last command only updates the work parity.
                    # Read u from the second tape and c from the fourth.
                    bits = value[offsets[-2]:]
                    ix = np.arange(512)
                    f = 0.
                    for c in (0,1):
                        select = ((ix&4)!=0)&((ix&1)==c)
                        close((bits[(ix&1)==c]**2).sum(axis=0),p**(1+c),"c distribution on the same record")
                        rate = (bits[select]**2).sum(axis=0)/p**(1+c)
                        q = (p+p*p*(-1)**(c+alt))**2
                        close(rate,KMAX*(q if c else 1-q),"registered phase test before the last toggle")
                        f += 4*rate[0]
                    close(f,32*p**3-p**3*np.trace(word_product(word)),"all names from one ready label")
                    print("serial two bits",alt,neg,f,flush=True)
                data.append(np.sum(value[:32]**2, axis=0))
            close(data[L-1], p**6, "same first literal return")
            root = np.zeros((T.shape[0], 32))
            root[:32] = np.eye(32)
            for k in range(L):
                root = T@root
            close(root[:32], p**3*word_product(word), "the first old response and its signed trace")
            curves.append(np.array(data))
            print("serial", alt, neg, L, sum(H), edges, work, np.trace(root[:32]), flush=True)
        delta = curves[0]-curves[1]
        close(delta[:192], 0., "root probabilities through the first 192 ticks")
        need(np.min(abs(delta[192])) > 2.e-4, "a later root test distinguishes both orders")
        print("serial at 193", alt, curves[0][192, 0], curves[1][192, 0], flush=True)
    for neg in (0,1):
        prime = 1000039
        need((first[1,neg]-first[0,neg]+12800*pow(370275,12,prime))%prime == 0,
             "the two old-name probabilities reproduce the change of the full trace")
    serial_price(clock, coef)


def signed_scalar(h, sample, info, weights, orders, polar):
    """A real additional flag on each active edge, including in turns.
    Its eight values at the two sets of midpoints are free controls.
    No discrete gradient represents the added one-form.
    """
    pts, sizes, nb, spec, edge, opposite, marked = info
    loc, end, axis, sign = spec
    mid = h*(loc+end)/4
    split = (mid == 0).all(axis=1)
    changed = {(n, powers): w*a**(n+2*sum(powers)) for (n, powers), w in weights.items()}
    density = 4*sum(w for (n, _), w in changed.items() if n == 2)
    factor = (8*p**6*16/scene.old.L)*4*density*h*h
    picked = np.zeros((3, 82))
    for label in (0, 1):
        block, db, ids = scene.links(h, sample, label, spec)
        q = .15*(1+axis)+(-1)**label*mid[np.arange(len(mid)), (axis+1) % 4]
        angle = ALPHA+sign*h*q
        # The common a is already in changed. New settings are h*q.
        scale = np.cos(angle)/a
        hit = np.flatnonzero(ids[1:] >= 0)
        db[ids[1+hit]] *= scale[hit, None, None, None]
        need(not db[ids[1:][split], 6:].any(), "six and only six original link variables")
        db[ids[1:][split], 6] = (-(sign*np.sin(angle)/a)[split, None, None]*block[1:][split])
        block[1:] *= scale[:, None, None]
        back, dback = scene.turn(block, db, ids, edge, opposite, sizes)
        state = sample(h*pts/2)
        col, out = named_ends(state, label)
        dcol, dout = (x.imag/scene.tiny for x in named_ends(
            state[0]+1j*scene.tiny*np.eye(74)[scene.rows], label))
        out = out[:sizes[4]]
        data = sizes, nb, edge, block, db, ids, back, dback, col, dcol
        parts = [np.zeros((len(out), len(grid), 4, 4)) for grid in scene.TEST]
        derivs = [np.zeros((len(out), len(grid), len(scene.rows), 4, 4)) for grid in scene.TEST]
        for (n, powers), weight in changed.items():
            if not n:
                continue
            f, df = scene.transport(powers, data)
            parts[n-1] += weight*np.einsum("xik,xgkj->xgij", out, f[..., :4, :])
            derivs[n-1][:len(df)] += weight*np.einsum("xik,xgrkj->xgrij", out[:len(df)],
                                                       df[..., :4, :])
            derivs[n-1][0] += weight*np.einsum("rik,gkj->grij", dout, f[0, :, :4], optimize=True)
        base, _ = opposite_source(orders, polar, data, out, dout, changed, parts, derivs, 0)
        rows = np.stack([base[2], *base[1]])
        need(not rows[:, marked >= 0, 7:].any(), "no slot beyond the seventh at an edge")
        for i in scene.AXES:
            picked[:, 74+4*label+i] += rows[:, marked == i, 6].sum(axis=1)
        rows[:, marked >= 0, 6] = 0.
        add_arms(picked[:, :74], marked, label, rows)
    picked /= factor
    need(abs(picked[1:]).max() < 1.e-59, "both complete response tails after adding the flag")
    return picked[0]+picked[2]


def source(h, sample, info, weights, coef, old, solution, codes, questions, inspect=False):
    # The two-mode reporter is a cross-check. For the actual unmerged
    # word keep the odd terms and all powers on the original labels.
    pts, sizes, nb, spec, edge, opposite, marked = info
    ans = np.zeros(74)
    raw = []
    trace_rows, matrices, b, alt, coeff, profiles, copies, orders, polar = old
    response = np.zeros(2)
    choices = np.zeros((3, 74))
    rebuilt = np.zeros((7, 74))
    closed = np.zeros((2,74))
    literal = np.zeros_like(closed)
    marked_old_rows = np.zeros((2, 74))
    signed_old_rows = np.zeros((2, 2, 4, 74))
    both_names = np.zeros((2,2,74))
    staged = np.zeros((2, len(b), 74))
    pairs = np.zeros_like(staged)
    suppressed = np.zeros((len(b), 74))
    exact = np.zeros((len(b), 74))
    scale = 2*p**3*(a*p)/scene.old.L
    gain = 4*sum(x for (n, _), x in weights.items() if n == 2)
    for label in (0, 1):
        block, db, ids = scene.links(h, sample, label, spec)
        block, db = lifted_profile(block, db, h, sample, label, spec)
        back, dback = scene.turn(block, db, ids, edge, opposite, sizes)
        state = sample(h*pts/2)
        col, out = named_ends(state, label)
        dcol, dout = (x.imag/scene.tiny for x in named_ends(
            state[0]+1j*scene.tiny*np.eye(74)[scene.rows], label))
        out = out[:sizes[4]]
        v = np.zeros(len(out))
        d = np.zeros((len(out), len(scene.rows)))
        data = sizes, nb, edge, block, db, ids, back, dback, col, dcol
        parts = [np.zeros((len(out), len(grid), 4, 4)) for grid in matrices]
        derivs = [np.zeros((len(out), len(grid), len(scene.rows), 4, 4)) for grid in matrices]
        for (n, powers), weight in weights.items():
            if not n:
                continue
            need(n in (1, 2, 3, 4), "no dropped longer word")
            f, df = scene.transport(powers, data)
            parts[n-1] += weight*np.einsum("xik,xgkj->xgij", out, f[..., :4, :])
            derivs[n-1][:len(df)] += weight*np.einsum("xik,xgrkj->xgrij", out[:len(df)],
                                                       df[..., :4, :])
            derivs[n-1][0] += weight*np.einsum("rik,gkj->grij", dout, f[0, :, :4])
            if n % 2:
                continue
            C = scene.TEST[n-1]*weight/gain
            v += np.einsum("xik,xgkj,gij->x", out, f[..., :4, :], C, optimize=True)
            d[:len(df)] += np.einsum("xik,xgrkj,gij->xr", out[:len(df)],
                                     df[..., :4, :], C, optimize=True)
            d[0] += np.einsum("rik,gkj,gij->r", dout, f[0, :, :4], C)
        base, change = opposite_source(orders, polar, data, out, dout, weights, parts, derivs, label,
                                       terminal=(questions,marked,(closed,literal)))
        transfer_old_rows(derivs, marked_old_rows, marked, label)
        phase_observed_rows(derivs, signed_old_rows, marked, label)
        both_names[label] = literal if label == 0 else literal-both_names[0]
        clean, restore, measured, span, response[label], alternatives = base
        add_arms(choices, marked, label, alternatives)
        corrupted, shifted, witness, _, mixed, _ = change
        factor = p**3 if label else 1.
        close(mixed, factor*response[label], "separate unvaried local response", 1.e-22)
        close(corrupted, factor*clean, "full old field receives the wrong relative weight", 2.e-20)
        if inspect:
            print("original one-bit flip mass, field and bounds", label, *span, flush=True)
        rows = np.stack([clean, restore[0], restore[label], measured, witness,
                         shifted[label], factor*measured])
        add_arms(rebuilt, marked, label, rows)
        powers = new_block(parts, derivs, matrices, b, scale, trace_rows)
        def collect(response):
            return np.einsum("jk,kxr->jxr", response, powers)
        for version in (0, 1):
            # Only the second measure has the two noncommuting spin turns.
            add_arms(staged[version], marked, label, collect(profiles[version*label]))
            add_arms(pairs[version], marked, label, collect(copies[version*label]))
        current = collect(b)
        add_arms(exact, marked, label, current)
        # Same physical states even during all eight operations on
        # the second label. Recompute its thermal coefficients.
        if label == 1:
            current = collect(alt)
        add_arms(suppressed, marked, label, current)
        if inspect and label == 0:
            print("old columns in the full trace", len(out)*2*16*16, flush=True)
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
    frame_access(state[0, :16].reshape(4, 4), weights, choices, rebuilt[0], h, codes)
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
    # Separate order registers. All addresses add inside one full trace.
    record_field_rows(signed_old_rows, scale, gain, h, complete, solution, inspect)
    phase_rows(signed_old_rows, scale, gain, h, complete, solution, inspect)
    old_flagged = marked_old_rows/(16*scale*p**3*4*gain*h*h)
    close(old_flagged, -complete, "all 74 rows via one field and an old ready flag", 3.e-10)
    if inspect:
        print("transfer: old flag, both orders on all signed field rows",
              np.max(abs(old_flagged+complete), axis=1))
    transfer_fields(delta, weight*ans, gain*scene.SLOPE*weight, h, complete, inspect)
    arm_fields(delta, weight*ans, gain*scene.SLOPE*weight, h, complete, inspect)
    old_rows = thermal_rows(exact, suppressed, b, coeff, scale, gain, h, complete, inspect, solution)
    # The stages are rectangular at birth. Use their own gain (the common
    # sign of the first coefficient is in the test map). Do not transplant
    # the padded-clock price. Each variant uses its own exact Z.
    factor = BIRTH_GAIN*16*scale*4*gain*h*h
    assembled = staged[:, 1:].sum(axis=1)/factor
    correction = staged[:, 2:].sum(axis=1)/factor
    for item in assembled:
        close(item, old_rows, "full 74 rows, both orders on growing clocks", 2.e-9)
    need(np.max(abs(correction)) < 1.e-84, "short excursions suppressed after actual gain")
    if solution:
        print("growing, frame l2 on both orders", h, *np.linalg.norm(assembled[:, :16], axis=1), flush=True)
    if inspect:
        print("correction to normalized leading response", np.linalg.norm(correction, ord=1, axis=1),
              np.linalg.norm(correction[0]-correction[1], ord=1), flush=True)
    pair_factor = BIRTH_GAIN*16*scale*4*gain*h*h
    guarded = pairs[0].sum(axis=0)/pair_factor
    unwitnessed = pairs[1].sum(axis=0)/pair_factor
    close(guarded, old_rows, "two old copies, source after checking actual membership", 2.e-9)
    field15 = np.r_[40:64, 65, 70:74]
    need(np.linalg.norm(unwitnessed[field15]) < 1.e-59, "dormant directions can erase one measure")
    if solution:
        need(np.linalg.norm(unwitnessed[:16]) > .2, "failure survives at the Einstein equation")
        print("old matched copies, raw then actual membership", h, np.linalg.norm(unwitnessed[:16]),
              np.linalg.norm(guarded[:16]), flush=True)
    norm = (8*p**6*16/scene.old.L)*4*gain*h*h
    # The extra parity bit is independent of all the data now.
    # rho is from the actual zeroing of five word bits and the answer.
    scale_old = 64*p**6*(a*p)**6/scene.old.L
    closed /= scale_old*4*gain*h*h
    literal /= scale_old*4*gain*h*h
    both_names /= scale_old*4*gain*h*h
    controlled_response(both_names,unwitnessed,h,solution)
    close(literal[0], old_rows, 'the old two-time equality on the observed history',2.e-9)
    close(closed[0], old_rows, "one cyclic question, all 74 rows on both old labels",2.e-9)
    print("one old cyclic question, frame norm and next unweighted time change",
          h,np.linalg.norm(closed[0,:16]),np.linalg.norm(closed[1]),flush=True)
    main_term = rebuilt[0]/norm
    late = rebuilt[1:3]/norm
    observed = rebuilt[3]/norm
    weak, tail, expectation = rebuilt[4:]/norm
    close(weak, expectation, "wrong transfer on the second measure, before and after reduction", 2.e-9)
    need(abs(tail).max() < 1.e-61, "higher returns do not hide the changed Einstein equation")
    if solution:
        need(np.linalg.norm(weak[:16]+tail[:16]) > .16, "two old eight-command endpoints are insufficient")
        print("only checking completed words, change in frame equation at", h,
              np.linalg.norm(weak[:16]+tail[:16]), flush=True)
    close(observed, old_rows, "all 74 rows using only the final bit and the two old names", 2.e-9)
    close(main_term, old_rows, "both queried orientations give the same 74 normalized rows", 2.e-9)
    need(abs(late).max() < 1.e-61, "all longer terms after normalization")
    if inspect:
        print("opposite claims, leading error and higher on both words",
              np.max(abs(main_term-old_rows)), np.sum(abs(late), axis=1), flush=True)
    if solution:
        print("opposite physical records at", h, np.linalg.norm(main_term[:16]), flush=True)
    print("from same terminal probabilities, both densities", h, *(response/norm), flush=True)
    return observed+late[1], response/norm, literal[0]


ROLEREAD, BLIND = profile_origin()


def signed_endpoints(kind):
    from check_q8_exchange import Q, mul, OCTET
    data = scene.matrix(kind)
    old = np.eye(16)
    odd = old[:,::2]-old[:,1::2]
    left = np.asarray([product(odd.T,old[:,data[i,1]],odd)/2 for i in range(4)])
    right = []
    for r in (1,2,3):
        perm = [OCTET.index(mul(g,Q[r])) for g in OCTET]
        R = kron(np.eye(2),np.eye(8)[:,perm])
        right.append(product(odd.T,R,odd)/2)
    right = np.array(right)
    for X in left:
        for Y in right:
            close(product(X,Y),product(Y,X),"independent action on the unmeasured input")
    close(-np.einsum("aij,bji->ab",right,right)/8,np.eye(3),"real part of two right factors")
    return left,right


def two_port_control():
    # At an active pair an anti-order relay must overfill a real input,
    # even with an arbitrary unitary dilation and unused failure outputs.
    for kind in ("XXX","ZZZ"):
        data = scene.matrix(kind)
        eye = np.eye(16)
        X = eye[:,data[3,1]]
        Y = eye[:,data[1,1]]
        g = product(Y,X)
        odd = eye[:,::2]-eye[:,1::2]
        x = odd/np.sqrt(2)
        incoming = np.vstack([a*x, -p*product(X.T,x)])
        close(product(incoming.T,incoming),np.eye(8),"unit amplitude on old names")
        for ratio in (0.,p**2,.5,1.):
            D = (1-ratio)*g+ratio*product(X,Y)
            box = np.block([[a*eye,-p*X],[p*Y,a*D]])
            out = product(box,incoming)
            close(product(out.T,out),(1+4*p**3*ratio**2)*np.eye(8),
                  "whole column overfill, first two ordered commands")
            if ratio==0.:
                close(product(box.T,box),np.eye(32),"true histories return every input")
            else:
                need(np.linalg.norm(out[:,0])>1.05,"not a contraction on the old joint register")
    print("golden square, false reverse fraction and mass excess",p**2,4*p**7,flush=True)


def moving_payload(x, inverse=False):
    """The old fields come first, then the two independent sets
    of three right coefficients on each of the four displacements."""
    e = x[:16].reshape(4,4)
    b = np.linalg.inv(e)
    volume = np.sqrt(np.linalg.det(e))
    B = x[74:].reshape(2,3,4,5,5)
    out = []
    for label in (0,1):
        H = np.eye(5,dtype=x.dtype)
        H[4,:4] = np.einsum("a,ab->b",x[66+4*label:70+4*label],scene.eta)
        J = 2*np.eye(5)-H
        if inverse:
            A = np.einsum("ai,rauv->riuv",e,B[label])/volume
            out.append(np.einsum("ab,ribc,cd->riad",H,A,J))
        else:
            A = volume*np.einsum("ia,riuv->rauv",b,B[label])
            out.append(np.einsum("ab,ribc,cd->riad",J,A,H))
    return np.r_[x[:74],np.ravel(out)]


def hidden_quadratic(x, fixed=False):
    B = x[74:].reshape(2,3,4,5,5)
    e = np.eye(4) if fixed else x[:16].reshape(4,4)
    b = np.linalg.inv(e)
    y = np.zeros((2,4)) if fixed else x[66:74].reshape(2,4)
    C = np.zeros((2,5,4),dtype=x.dtype)
    C[:,:4] = product(scene.eta,b.T)
    C[:,4] = np.einsum("ij,aj->ai",b,y)
    T = np.einsum("ariuv,arjvw->aijuw",B,B)
    return -np.linalg.det(e)*np.einsum("iu,aijuv,avj->",b,(T-T.swapaxes(1,2))[...,:4,:],C)/4


def hidden_reference(x):
    from check_vacuum_source import pullback
    old = scene.old.continuum(pullback(x[:74]),np.zeros((4,162)))
    return old+hidden_quadratic(x,True)


def all_hidden_changes(x,f):
    d = np.zeros(len(x))
    for k in range(len(x)):
        v = x.astype(complex)
        v[k] += 1.e-19j
        d[k] = f(v).imag/1.e-19
    return d

def signed_blocks(x,h,label,old,linked=False):
    # Spatially constant data; both labels, all turns and both signs.
    # For a varying field the proof transports differences as in Кв29.
    left,right = old
    B = x[74:].reshape(2,3,4,5,5)[label]
    e = x[:16].reshape(4,4)
    b = np.linalg.inv(e)
    row = np.pad(np.linalg.det(e)*b, ((0,0),(0,1)))
    col = np.vstack([product(scene.eta,b.T), np.einsum("ij,j->i",b,x[66+4*label:70+4*label])])
    d = np.zeros((4,5,5),dtype=x.dtype)
    d[:,:4,:4] = np.einsum("ir,ruv->iuv",x[16:64].reshape(2,4,6)[label],scene.old.bases)
    d[:,:4,4] = e.T
    step = np.zeros((40,40),dtype=x.dtype)
    back = np.zeros_like(step)
    I = np.eye(5)
    for i in range(4):
        X = d[i]*h/2
        hidden = h*np.einsum("rij,ruv->iujv",right,B[:,i]).reshape(40,40)
        P = kron(np.eye(8),np.linalg.solve(I-X,I+X))+hidden
        M = kron(np.eye(8),np.linalg.solve(I+X,I-X))-hidden
        if linked:
            # In the linked shear test omega is zero. Split the
            # exact translation in half on each side of the nilpotent.
            R = kron(np.eye(8),I+X)
            L = kron(np.eye(8),I-X)
            P = product(R,np.eye(40)+hidden,R)
            M = product(L,np.eye(40)-hidden,L)
        if not np.iscomplexobj(x):
            for Y in (P,M):
                need(scene.c0**23*np.linalg.norm(Y,2)<1,"actual dilation before (Кв16)")
        step += product(kron(left[i],I),P-M)
        back += (product(P,M)+product(M,P))/8
    cells = -np.einsum("jab,icb->ijac",left,left)/8
    cells[np.arange(4),np.arange(4)] = 0.
    old_arm = np.einsum("ijac,uj,iv->aucv",cells,col,row).reshape(40,40)
    return old_arm,step,back


def hidden_jet(x,h,weights,old):
    """Differentiate tr(A times the sum of paths) before imposing
    the internal equations. Use ambient complex probes on the three
    matrix arguments only after computing the full path derivative."""
    pi2 = sum(v for (n,powers),v in weights.items() if n==2)
    current = moving_payload(x,True)
    value = 0.
    gradients = []
    for label in (0,1):
        blocks = signed_blocks(current,h,label,old)
        need(np.linalg.norm(blocks[1],ord=2)<.9 and np.linalg.norm(blocks[2]-np.eye(40))<.12,
             "old signed step and nontrivial immediate return")
        deriv = np.zeros((3,40,40))
        for (n,powers),w in weights.items():
            # The n=0,1,3 identities are tested on unnormalized
            # matrices. Their differentials vanish identically by the
            # old left trace and its real pairing with right products.
            seq = [0]
            for i,t in enumerate(powers):
                if i:
                    seq.append(1)
                seq.extend([2]*t)
            whole = product(*(blocks[k] for k in seq))
            if n not in (2,4):
                need(abs(np.trace(whole))<1.e-13,"a zero-order or odd term cannot reappear")
                continue
            factor = w/(16*pi2*h**2)
            value += factor*np.trace(whole)
            for j,k in enumerate(seq):
                tail = seq[j+1:]+seq[:j]
                deriv[k] += factor*product(*(blocks[m] for m in tail))
        gradients.append(deriv)
    def linearization(y):
        physical = moving_payload(y,True)
        return sum(np.einsum("aij,aji->",gradients[label],
                      np.asarray(signed_blocks(physical,h,label,old))) for label in (0,1))
    return value, all_hidden_changes(x, linearization)

def same_role(x,weights):
    """A fixed old role on four occupied payload columns only.
    Arbitrary action remains on a fifth direction. Differentiate the
    whole family, including its moving annihilating row.
    """
    def family(y):
        z = y.copy()
        data = y[74:].reshape(2,3,4,5,5)
        for label in (0,1):
            origin = y[66+4*label:70+4*label]
            row = np.r_[-np.einsum("a,ab->b",origin,scene.eta),1]
            B = z[74:].reshape(2,3,4,5,5)[label]
            B[:] = np.einsum("ria,b->riab",data[label,:,:,:,4],row)
        return z
    center = family(x)
    close(hidden_quadratic(center),0.,"unseen fifth input at leading order")
    close(all_hidden_changes(x,lambda v: hidden_quadratic(family(v))),0.,
          "all original variations and all admissible changes of the old complement")
    unconstrained = all_hidden_changes(center,hidden_quadratic)
    need(max(abs(unconstrained[74:]))>.0001,
         "equal responses in the centre alone do not control the derivative")
    rng = np.random.default_rng(125)
    active = x.copy()
    active[74:] = rng.normal(size=600)*.08
    B = family(active)[74:].reshape(2,3,4,5,5)
    _,right = signed_endpoints("XXX")
    for label in (0,1):
        col,_ = scene.ends(x[:74],label)
        for i in range(4):
            V = np.einsum("dij,duv->iujv",right,B[label,:,i]).reshape(40,40)
            close(product(V,np.kron(np.eye(8),col)),0.,"each old input, no new direct mark")
            need(np.linalg.norm(V)>.01,"a nontrivial action is left unseen")
            D = np.zeros((5,5))
            D[:4,4] = x[:16].reshape(4,4)[:,i]
            # On a longer path this is no longer an unused direction.
            need(np.linalg.norm(product(V,np.kron(np.eye(8),product(D,col))))>.000001,
                 "a shifted later payload can detect it")
    print("one crossing, all 4 input columns, ambient variation before restriction",
          max(abs(unconstrained[74:])),flush=True)
    ref = all_hidden_changes(np.r_[x[:74],np.zeros(600)],hidden_reference)
    old = signed_endpoints("ZZZ")
    moved = moving_payload(center)
    checks = []
    for h in (1/16,1/32,1/64):
        _,slope = hidden_jet(moved,h,weights,old)
        total = all_hidden_changes(x,lambda z: np.einsum("a,a->",slope,moving_payload(family(z))))
        checks.append([np.max(abs(total[:74]-ref[:74])),np.max(abs(total[74:]))])
        print("role retained with a live fifth direction, h, 74 and 120",h,*checks[-1],flush=True)
    rate = np.array(checks[:-1])/np.array(checks[1:])
    need(np.min(rate)>3.94 and np.max(rate)<4.06,"lift include variation of the four column span")

def constrained_memory(weights):
    # One actual hidden control linked across two spatial directions.
    # Both insertions square to zero. Even the full immediate returns
    # are unchanged, before and after varying a real shear.
    _,right = signed_endpoints("XXX")
    coefficient = .31
    time = 1.21
    size = time**(1/3)
    x = np.zeros(674)
    x[:16] = np.diag([1,size,size,size]).ravel()
    B = x[74:].reshape(2,3,4,5,5)
    B[0,0,1,1,0] = B[0,0,2,0,3] = coefficient
    variation = np.zeros_like(x)
    variation[11] = variation[14] = 1
    close(hidden_quadratic(x),0.,"on the unperturbed expanding frame")
    close(hidden_quadratic(x+1.e-19j*variation).imag/1.e-19,-coefficient**2/4,
          "metric shear detects the linked control")
    d = all_hidden_changes(x,hidden_quadratic)
    close(np.einsum("a,a->",x[74:],d[74:]),0.,"the one free memory equation is satisfied")
    need(np.linalg.norm(d[74:])>.01,"the full set of independent controls would detect it")
    h = 1/32
    for axis in (1,2):
        N = h*kron(right[0],B[0,0,axis])
        close(product(N,N),0.,"vanishing square")
        for deformation in (-.01,0.,.01):
            e = (x[:16]+deformation*variation[:16]).reshape(4,4)
            H = np.eye(5)
            H[:4,4] = h*e[:,axis]
            M = kron(np.eye(8),H)
            half = (np.eye(40)+M)/2
            inverse = 2*np.eye(40)-half
            W = product(half,np.eye(40)+N,half)
            V = product(inverse,np.eye(40)-N,inverse)
            for S,T in ((W,V),(V,W)):
                need(np.linalg.norm(S,ord=2)*scene.c0**23<1,"same real contraction reserve")
                close(product(S,T),np.eye(40),"whole immediate return on all inputs")
                diag = np.einsum("aiaj->aij",S.reshape(8,5,8,5))
                close(diag,H if S is W else np.linalg.inv(H),"all signed old diagonal blocks")
            need(np.linalg.norm((W-M)[:5])>.0001,"a different old role detects the hidden action")
            X = np.vstack([product(scene.eta,np.linalg.inv(e).T),np.zeros((1,4))])
            branch = np.einsum("i,aj->iaj",np.eye(8)[:,0],X).reshape(40,4)
            actual = product(W,branch).reshape(8,5,4)
            # The old role is 0 on both sides. The other three are wrong.
            wrong = np.sum(actual[[1,2,3,5,6,7]]**2)
            need(wrong>1.e-6,"the very same single crossing fails the old role test")
            close(wrong,h*h*np.sum(product(half[:5,:5],B[0,0,axis],
                      half[:5,:5],X)**2),"error seen without a fifth input")
    # This is the extra term at a constant jet. It is independent
    # of the spacetime derivatives in the limiting action.
    old = signed_endpoints("XXX")
    pi2 = sum(w for (n,_),w in weights.items() if n==2)
    for h in (1/16,1/32,1/64):
        results = []
        for direction in (variation,np.r_[np.zeros(74),x[74:]]):
            Q,R,L = signed_blocks(x+1.e-19j*direction,h,0,old,linked=True)
            v = 0.
            for (n,powers),w in weights.items():
                if n not in (2,4):
                    continue
                mat = Q
                for k,count in enumerate(powers):
                    if k:
                        mat = product(mat,R)
                    mat = product(mat,*([L]*count))
                v += w*np.trace(mat).imag/(1.e-19*16*pi2*h*h)
            results.append(v)
        print("linked transfer, derivative on shear and actual memory at",h,*results,flush=True)
        close(results,[-coefficient**2/4,0.],"the old comparison itself detects false cancellation",h*h*.002)
    print("one linked memory equation is zero, but metric shear is",
          float(d[11]+d[14]), "Einstein shear correction",coefficient**2/8,flush=True)


def hidden_transfer(state,weights):
    two_port_control()
    constrained_memory(weights)
    rng = np.random.default_rng(116)
    x = np.r_[state,rng.normal(size=600)*.079]
    same_role(x,weights)
    y = moving_payload(x)
    close(moving_payload(y,True),x,"independent preimages of all hidden controls")
    q = hidden_quadratic(x)
    close(hidden_quadratic(y,True),q,"fixed quadratic form after the measured change of frame")
    need(abs(q)>.001,"a nontrivial new term before the internal equations")
    d = all_hidden_changes(x,hidden_quadratic)
    need(np.linalg.norm(d[:16])>.001,"discarding the internal equations would be wrong")
    close(np.einsum("a,a->",x[74:],d[74:]),2*q,"the radial memory variation")
    normalized = all_hidden_changes(y,lambda s: hidden_quadratic(moving_payload(s,True)))
    close(normalized[:74],0.,"all original directions lifted with the transformed controls fixed")
    close(normalized,all_hidden_changes(y,lambda s: hidden_quadratic(s,True)),
          "all 674 directions in a common moving frame")
    ref = all_hidden_changes(y,hidden_reference)
    old = signed_endpoints("XXX")
    errors = []
    for h in (1/16,1/32,1/64):
        value,rows = hidden_jet(y,h,weights,old)
        errors.append([abs(value-hidden_reference(y)),max(abs(rows[:74]-ref[:74])),
                       max(abs(rows[74:]-ref[74:]))])
        print("old action plus quaternion controls, 74 and 600, h, errors",h,*errors[-1],flush=True)
    rate = np.array(errors[:-1])/np.array(errors[1:])
    need(np.min(rate)>3.94 and np.max(rate)<4.06,"convergence on the full constant-field family")
    blank = y.copy()
    blank[74:] = 0
    B = blank[74:].reshape(2,3,4,5,5)
    B[:] = rng.normal(size=(2,3,4,1,1))*.03*np.eye(5)
    close(all_hidden_changes(blank,hidden_reference)[74:],0.,
          "zero source even on nonzero central flat directions")
    close(all_hidden_changes(blank,hidden_reference)[:74],ref[:74],
          "same original equation at, and away from, a stationary hidden section")


def old_mask_data():
    """The old order test is one sharp cyclic bit. Use only the
    multiplications of the actual two-side permutations. The question
    on noncentral words differs between the two trial instruments.
    """
    questions = {}
    from itertools import combinations as selections, permutations
    for kind in ("III","XXX","ZZZ"):
        U = scene.matrix(kind)
        Z = scene.comp(U[0,1], U[0,1])
        mul = scene.comp
        g0 = [U[l,1] for l in range(4)]
        def inv(u):
            return tuple(np.argsort(u).tolist())
        def pack(mask):
            result = scene.I
            for i in range(4):
                if mask & (1<<i):
                    result = mul(result,g0[i])
            return result
        # A negative sign can be entered on the first letter or
        # by two equal letters for the empty mask.
        names = list(dict.fromkeys(mul(s,pack(v)) for s in (scene.I,Z) for v in range(16)))
        n = len(names)
        need(n==(16 if kind=="III" else 32),"full transformations versus initial old names")
        pos = {w:j for j,w in enumerate(names)}
        ct = np.array([[pos[mul(h,w)] for w in names] for h in names])
        cen = pos[Z]
        need(np.all(ct[cen,ct[cen]]==np.arange(n)), "central order bit")
        g = [pos[u] for u in g0]
        profile = np.array([sum((1<<i)*int(mul(w,L)!=mul(L,w))
                                for i,L in enumerate(g0)) for w in names])
        for i in range(4):
            mask = (ct[g[i]]!=ct[:,g[i]])
            need(np.all(ct[g[i],mask]==ct[cen,ct[mask,g[i]]]),"order is a literal central change")
        if kind!="III":
            order = [v if bin(v).count("1")%2==0 else v^15 for v in range(16)]
            need(np.array_equal(profile,np.tile(order,2)) and
                 [order[order[v]] for v in range(16)]==list(range(16)),"reversible four answers")
            need([v for v in range(16) if order[v] in (0,15)]==[0,15],
                 "both witness-independent addresses")
            need(ct[15,15]==0,"the four old operations square to +1")
            for i in range(16):
                for j in range(16):
                    count = sum(1 for k in range(4) for l in range(k+1)
                                if i>>k&1 and j>>l&1)
                    need(ct[i,j]==((i^j)+16*(count%2)), "normal sign including repeated letters")
            if kind=="XXX":
                # Form the highest-degree part of products of k actual
                # linear combinations. No exterior matrices are inserted.
                e = np.array([[3,1,-1,2],[1,2,2,0],[-2,1,0,4],[0,0,3,2]])
                for k in range(1,5):
                    for cols in selections(range(4),k):
                        coeff = np.zeros(32,int)
                        coeff[0] = 1
                        for j in cols:
                            a = np.zeros(32,int)
                            for i in range(4):
                                a[ct[:,g[i]]] += coeff*e[i,j]
                            coeff = a
                        for rows in selections(range(4),k):
                            label = sum(1<<u for u in rows)
                            determinants = 0
                            for indices in permutations(rows):
                                parity = sum(x>y for j,x in enumerate(indices) for y in indices[j+1:])
                                determinants += (-1)**parity*math.prod(e[u,j] for u,j in zip(indices,cols))
                            need(coeff[label]-coeff[label+16]==determinants,"minors from the old order only")
        Y, X = g0[1],g0[3]
        for A in (0,15):
            active = Y if A else scene.I
            for flip in (0,1):
                first, third = (X,Y) if flip else (Y,X)
                old = scene.I
                for letter in [first, active, first, third, third, active, active, active]:
                    old = mul(letter,old)
                need(old==(Z if A and flip else scene.I),"the eight commands on the actual history")
        # Every old prefix has a suffix of length at most four signed
        # letters with a sharp answer different from a competing prefix.
        reached = {0}
        for _ in range(4):
            reached.update({ct[pos[cmd],w] for w in list(reached) for cmd in U.values()})
        need(reached==set(range(n)),"suffixes on the scene before a stop")
        f = ((profile^7)%3==1).astype(int)
        f[0],f[cen]=1,0
        # In III permit unrelated decisions on the other two central names.
        if kind=="III":
            f[g[0]],f[ct[cen,g[0]]]=1,0
        need(np.all(f[ct]==f[ct.T]), "old question is cyclic")
        need(len(set(map(tuple,f[ct].T)))==n, "one yes/no question distinguishes every profile")
        if kind!="III":
            need(np.array_equal(f-f[ct[cen]],np.eye(32,dtype=int)[0]-np.eye(32,dtype=int)[cen]),
                 "odd part of an arbitrary cyclic question")
        for i in range(4):
            for j in range(4):
                t = ct[pos[inv(g0[j])],g[i]]
                perm = ct[ct[t], t]
                need(perm[0]==(cen if ct[g[i],g[j]]!=ct[g[j],g[i]] else 0),
                     "effect at the one old identity")
                arm = ct[ct[pos[inv(g0[i])]],g[j]]
                reverse = ct[ct[pos[inv(g0[j])]],g[i]]
                need(np.array_equal(f[ct[arm][:,perm]],f[ct[reverse]]),
                     "all old inputs under the two assignments")
                pairs = f[reverse]-f[arm]
                if kind!="III":
                    target = [scene.exchange(U,w,i,j)//16 for w in names]
                    need(np.array_equal(pairs,target), "actual old word, both arbitrary cyclic answers")
                else:
                    need(pairs[0]==0, "no leading constant in III")
                    for r in range(4):
                        need(pairs[g[r]]*16==scene.exchange(U,g0[r],i,j),
                             "III keeps its independent angular obstruction")
        print("cyclic sign bit, old type, memory size, number of passing classes",kind,n,sum(f),flush=True)
        questions[kind] = (ct, g, f)
    return questions


def closed_bit_trial(old):
    """The old field arm has one successful name. Return to some
    other *ready* name is part of the observed output. Use the full
    orthogonal contractor on all failure slots for both old questions.
    """
    ct, gen, f = old
    N = len(f)
    eye = np.eye(N)
    e = eye[:,0]
    flip = eye[:,ct[16]]
    big = np.eye(2*N)
    ready = big[:,:N]
    rng = np.random.default_rng(4113)
    h = rng.normal(size=N)
    # A generic old field word, tested before any stationarity.
    h /= 1.2*np.sum(abs(h))
    A = eye[:,ct[gen[1]]]
    B = eye[:,ct[gen[2]]]
    M = np.einsum("i,ijk->kj",h,eye[ct])
    rho = (a*p)**6
    original = rho*product(f[None,:],A.T,M,B)[0]
    switched = rho*product(f[None,:],B.T,M,A)[0]
    q0 = ct[ct[16,gen[2]],gen[1]]
    need(np.allclose(switched,original[ct[ct[q0],q0]]),"same honest answers for either assignment")
    # All arguments to the left of a pending claim are unrestricted.
    # Test an arbitrary realization off the two occupied columns.
    arbitrary = original.copy()
    v = rng.normal(size=N)
    v[[0,16]]=0.
    arbitrary += (.29/np.linalg.norm(v))*v
    other = arbitrary.copy()
    other[[2,3,5]] = other[[3,5,2]]
    rows = (original, arbitrary, other)
    results = []
    for number,base in enumerate(rows):
        info = []
        for c in (0,1):
            row = (product(flip,base[:,None])[:,0] if not c else base.copy())
            K = np.outer(e,row)
            D = p*eye+p**2*K
            j = np.linalg.norm(row)
            need(j<.7, "strict contraction")
            sqrt = math.sqrt(1-j*j)
            L = eye+(sqrt-1)*np.outer(e,e)
            R = eye-np.outer(row,row)/(1+sqrt)
            T = np.block([[K,L],[R,-K.T]])
            if number:
                m = np.linalg.qr(rng.normal(size=(N,N)))[0]
                T[:,N:] = product(T[:,N:],m)
            full = product(np.kron(GOLD.T,big),np.block([[big,0*big],[0*big,T]]),np.kron(GOLD,big))
            port = np.vstack([ready,0*ready])
            work_id = np.eye(4*N)
            old_ready = product(port,port.T)
            close(product(full.T,full),work_id,"retain each unqueried column and flag")
            close(product(port.T,full,port),D,"rank one field arm, actual direct reference")
            E = product(full.T,old_ready,full)
            rotor = product(work_id-2*E,work_id-2*old_ready)
            turn = kron(FRESH, work_id)+(-1)**c*kron(DIFFERENCE,rotor)
            x = turn[:,0]   # the only prepared name, u=0
            u = x[len(work_id):]
            m = np.sum(u*u)/KMAX
            hit = np.sum(product(port.T,u[:,None])[1:]**2)/KMAX
            q = m if c else 1-m
            k = (math.sqrt(q)-p)/p**2
            loss = hit/q
            close(k,row[0],"recover the signed old coefficient")
            close(loss,p**4*(np.dot(row,row)-k*k),"the entire unprepared row")
            normal = product(D.T,D)
            # Only a quadratic polynomial is needed, even at a repeated root.
            two = np.array([[q, math.sqrt(hit)],[math.sqrt(hit),p*p+loss]])
            reduced = np.r_[np.linalg.eigvalsh(two),np.full(N-2,p**2)]
            close(np.linalg.eigvalsh(normal),np.sort(reduced),"all old input eigenvalues")
            expected = np.r_[np.arccos(np.clip(2*reduced-1,-1,1))]
            op = work_id
            for degree in range(1,10):
                op = product(rotor,op)
                close(np.trace(op),2*N+2*np.sum(np.cos(degree*expected)),
                      "full rotor from one preparation and three bits",5.e-10)
            # Including later, field-dependent effects of off-row changes.
            info.append([q,hit,k,np.trace(normal),np.trace(turn)])
        ans = np.array(info)
        trace_delta = ans[0,3]-ans[1,3]
        close(trace_delta,2*p**3*(base[16]-base[0]),"cancellation of the squared term")
        close(np.sum(ans[:,4]),4*N*2+4*trace_delta,"the actual pair before the final tape")
        print("one ready name, ordinary conditional responses, wrong ready name, contrast",number,
              *ans[:,0], *ans[:,1],trace_delta,flush=True)
        results.append(ans)
    fixed, changed, permuted = results
    close(changed,permuted,"arbitrary other columns with the same old answers")
    close(changed[:,0],fixed[:,0],"u alone did not see the change")
    need(min(abs(changed[:,1]-fixed[:,1]))>.001,"the extra bit has to be observed for exact price")


def old_bit_rows(data,second):
    """Assemble the regular old action directly on the signed masks.
    The input of the field branch is the identity or the old sign
    of the exchanged pair. Off these columns no calibration is used
    to recover the normalized leading term.
    """
    ct, gen, f = data
    n = len(f)
    if second:
        # A genuinely different cyclic bit on another carrier.
        f = f.copy()
        f[np.arange(32)%16!=0] = 1-f[np.arange(32)%16!=0]
    need(f[0] and not f[16] and np.all(f[ct]==f[ct.T]), "agrees on the active eight")
    group = [0]
    tables = []
    for k in range(5):
        values = np.zeros((2,2,len(group),4,4,n),int)
        for t,w in enumerate(group):
            for i,gi in enumerate(gen):
                for j,gj in enumerate(gen):
                    to = ct[ct[ct[16,gi],w],gj]
                    for c in (0,1):
                        g0 = ct[16,to] if i!=j and c==0 else to
                        up = f[ct[g0]]
                        down = f[ct[16,ct[g0]]]
                        values[0,c,t,i,j] = up+down
                        values[1,c,t,i,j] = up-down
        effect = values[1,0,...,0]-values[1,1,...,0]
        need(np.array_equal(values[0,0],values[0,1]), "even word coefficients cancel before differentiation")
        if k:
            close(effect,2*scene.TEST[k-1],"old cyclic question on all signed histories")
        else:
            need(not effect.any(),"zero displacement")
        tables.append(values)
        if k==4:
            break
        new = [None]*len(scene.TEST[k])
        for i in range(4):
            targets,signs = scene.STEPS[k][i]
            for r,(t,s) in enumerate(zip(targets,signs)):
                reached = ct[gen[i],group[r]]
                if s<0:
                    reached = ct[16,reached]
                need(new[t] in (None,reached), "signed group step at a real placement")
                new[t] = reached
        group = new
    return tables


def old_bit_source(tables,even,deven,odd,dodd,shape):
    """Hidden rows retained for the terminal backward comparison.
    Difference of the two signed answers is taken before multiplying
    by the small lattice coefficients. Include the derivative of
    the first later visit of the actual four consecutive births.
    """
    rho = (a*p)**6
    prefactor = rho/(2*scene.old.L)
    slot = []
    nx,nc = shape
    leading = np.zeros(shape)
    problem = ((even,deven),([even[0]]+odd,[deven[0]]+dodd))
    for c in (0,1):
        row = np.zeros((nx,4,4,32))
        for parity,(source,derivative) in enumerate(problem):
            for val,dx,T in zip(source,derivative,tables):
                row += prefactor*np.einsum("xgij,gijr->xijr",val,T[parity,c])
                if not c:
                    delta = T[parity,0,...,0]-T[parity,1,...,0]
                    leading += prefactor*np.einsum("gij,xgnij->xn",delta,dx)
        old = row[...,0]
        q = (p+p*p*old)**2
        norm = np.einsum("xijk,xijk->xij",row,row)
        wrong_name = q*p**4*(norm-old**2)
        close((np.sqrt(q)-p)/p**2,old,"inverting the two conditional answers on the block")
        close(wrong_name/q+p**4*old**2,p**4*norm,"wrong returned name resolves the remaining invariant")
        need(np.max(norm)<.01, "actual arm is a contraction on the whole block")
        first = np.zeros(shape)
        for parity,(source,derivative) in enumerate(problem):
            for dx,T in zip(derivative,tables):
                # d tr(Q) on each actual arm, including the square.
                weight = 2*p**3*T[parity,c,...,0]
                extra = 2*p**4*np.einsum("xijk,gijk->xgij",row,T[parity,c])
                first += prefactor*np.einsum("xgij,xgnij->xn",weight[None]+extra,dx)
        slot.append((row,first))
    first,other = slot
    dk = first[0].copy()
    for i in range(4):
        for j in range(4):
            if i!=j:
                dk[:,i,j] = dk[:,i,j,np.arange(32)^16]
    close(dk,other[0],"the entire squared part including all other old names")
    close(first[1]-other[1],2*p**3*leading,"unscaled full contact derivative",3.e-17)
    # The common factor 8 from the dedicated parity and Spin
    # is kept here, both in the old numerator and in the gain.
    return np.stack((64*p**6*leading,-32*a*p**4*first[1]))


def serial_last_order(value, offsets, word, neg, suffix, inlet, visits):
    """One coherent effect between the two real stages 0 and 13.
    The first thirteen maps must be calibrated in this implementation.
    """
    fixed = word_product(word[:13])
    active = np.arange(32)&8==0
    early = value[:32]
    other = product(fixed.T,value[offsets[13]:offsets[14]])
    close(early[active],-(-1)**neg*a*p*other[active],"the actual last new input on c=0")
    y = a*early[active]+p*other[active]
    close(product(y.T,y),p**(7 if neg else 13)*np.eye(4),"the old order from one short reentry")
    seq = word_product(suffix)
    for c in (0,1):
        U = product(seq,kron(DIFFERENCE,np.diag(np.eye(2)[c]),np.eye(8)),inlet)
        close(np.trace(U),8*p**3,"unchanged trace, a separate parity bit and Spin")
        lag,K = visits[-1]
        need(lag==13,"last path to the seam")
        close(np.trace(K@U),-(-1)**neg*8*a*p**4*(1-c),"the first late thermal term")
    print("two-stage reading at 113 and first late coefficient",neg,np.sum(y[:,0]**2),
          -(-1)**neg*8*a*p**4,flush=True)


def previous_visit(data, kind):
    """One observed trajectory, with the initial label still marked.
    At a visit replay the *same* word on two successive old names.
    From each name measure only equality of the old names before/after.
    """
    from check_q8_exchange import NAMES
    ct, gen, _ = data
    U = scene.matrix(kind)
    op = np.empty((32,16),int)
    zperm = np.array(scene.comp(U[0,1],U[0,1]))
    # Build the signed classes by actual chronological encounters.
    codes = np.zeros((32,8),int)
    codes[0] = [2,2,2,4,4,2,2,2]
    codes[16] = [4,2,4,2,2,2,2,2]
    for g in range(32):
        if g%16:
            signed = [j+1 for j in reversed(range(4)) if g>>j & 1]
            if g>=16:
                signed[0]*=-1
            codes[g,:len(signed)] = signed
        rep = scene.I
        for letter in codes[g]:
            if letter:
                rep = scene.comp(U[abs(letter)-1,int(np.sign(letter))],rep)
        op[g] = rep
    need(np.array_equal(op[16:],zperm[op[:16]]),"same actual central sign on all names")
    need(len(set(map(tuple,op)))==32,"faithful action of the old encounters")
    anchor = np.asarray(U[0,1])
    lookup = np.full((16,16,16),-1,int)
    for t in range(16):
        t1 = anchor[t]
        need(NAMES[t1][0]!=NAMES[t][0],"the earlier ordinary crossing changes side")
        lookup[t,op[:,t],op[:,t1]] = np.arange(32)
        q = (op[:,t]==t) & (op[:,t1]==t1)
        need(q[0] and q.sum()==1,"one actual pair detects every nonidentity")
        need(np.array_equal(np.flatnonzero(op[:,t]==t)%16,[0,15 if kind=="XXX" else 14]),
             "one marked observation can miss a real change")
        need(np.array_equal(lookup[t,op[:,t],op[:,t1]],np.arange(32)),
             "unique old name from the two time-labelled observations")
    # The 32 histories used for the two fields are never taken to be
    # independent endpoint masks at a fixed displacement.
    for g in range(32):
        for i in range(4):
            need(np.array_equal(op[ct[gen[i],g]],np.asarray(U[i,1])[op[g]]),
                 "same multiplication as in the old agreement arm")
    # Signed incidence rows of the two scalar addresses and their four
    # single-letter changes. No Clifford multiplication in the replay.
    eye = np.eye(32,dtype=int)
    sign = eye-eye[ct[16]]
    scal = sign[[0,15]]
    vec = np.stack([sign[ct[gen,s]] for s in (0,15)])
    flat = np.vstack([scal,vec.reshape(8,32)])
    need(np.array_equal(flat@flat.T,2*np.eye(10)) and not flat.sum(axis=1).any(),
         "the ten old signed readings have disjoint supports and zero sums")
    return scal, vec, op, lookup, codes


def labelled_walk(history, kind):
    """An integral word on the star with four positive and negative directions.
    Every use of the two active groups of eight controls is part of this word.
    """
    scal, vec, op, lookup, codes = history
    S, V = scal.sum(0),vec.sum(0)
    counts = np.zeros((9,32,9,32),np.int64)
    for i in range(4):
        for sig in (1,-1):
            leaf = 1+2*i+int(sig<0)
            state = scal[0]-scal[1]+vec[0,2]+vec[1,3]
            pt = 4+state[:,None]+sig*scal[0,None,:]
            pt += sig*np.outer(V[i],S)
            for A in range(2):
                q = np.outer(vec[A,i], vec[A,(i+1+A)%4])
                pt += (1-2*A)*(q-q.T)
            need(pt.min()>0, "the old table is strictly positive")
            counts[0,:,leaf,:] = pt
            counts[leaf,:,0,:] = pt.T
    # Euler circuit of the old recorded transitions, with no reset.
    size = 9*32
    full = counts.reshape(size,size)
    need(np.array_equal(full.sum(0),full.sum(1)),"arrival equals departure at each old address")
    outgoing = [np.repeat(np.arange(size),row).tolist() for row in full]
    path, stack = [],[0]
    while stack:
        cur = stack[-1]
        if outgoing[cur]:
            stack.append(outgoing[cur].pop())
        else:
            path.append(stack.pop())
    path = np.array(path[::-1])
    N = len(path)-1
    need(N==counts.sum() and path[0]==path[-1],"one closed tour, every transition exactly once")
    g = path[:-1]%32
    # One encounter per step, or a zero-shift turn if the slot is empty.
    leaf = path//32
    sense = np.sign(np.diff(leaf))
    branch = np.maximum(leaf[1:],leaf[:-1])-1
    move = sense*(1-2*(branch%2))*(branch//2+1)
    old = codes[g]
    one = np.ones((N,1),int)
    steps = np.concatenate([old,-old[:,::-1],one,old,-old[:,::-1],-one,move[:,None]],axis=1)
    need(steps.shape==(N,35),"actual width including the earlier encounter and undo")
    # o -> B -> role -> C -> o, and o -> B -> o -> C -> o at zero.
    # Compute the displacement and permutation once for every such segment.
    U = scene.matrix(kind)
    d = np.zeros((9,4),int)
    A = np.tile(np.arange(16),(9,1))
    for (i,s),u in U.items():
        A[s*(i+1)] = u
        d[s*(i+1),i] = s
    points = np.vstack((np.zeros((1,4),int),np.repeat(np.eye(4,dtype=int),2,0)*np.tile([1,-1],4)[:,None]))
    displacement = np.cumsum(d[steps],axis=1)
    mask = (displacement[:,7]%2)@np.array([1,2,4,8])
    need(np.array_equal(mask,g%16),"the intermediate marked address is prescribed by displacement")
    need(not displacement[:,[15,33]].any() and np.array_equal(displacement[:,-1],
         np.diff(points[leaf],axis=0)), "each marked comparison returns before moving")
    # Every piece except the final move is immediately cancelled on return.
    # Keep the actual initial name throughout, including any changed sign.
    starts = np.empty(N+1,int)
    starts[0]=0
    for t,j in enumerate(move):
        starts[t+1] = A[j,starts[t]]
    start = starts[:-1]
    cur = start.copy()
    for t in range(steps.shape[1]):
        cur = A[steps[:,t],cur]
        if t==7:
            first = cur.copy()
        elif t==16:
            second = cur.copy()
        elif t==24:
            third = cur.copy()
    need(np.array_equal(cur, starts[1:]) and np.array_equal(second,A[1,start]),
         "no reset of a retained name or counter")
    found = lookup[start, first, third]
    need(np.array_equal(found,g),"decode the actual old action from one path")
    yes = (first==start)&(third==second)
    need(np.array_equal(yes,g==0),"equality on two real observations agrees only at the identity")
    need(np.any((first==start)&(third!=second)), "one old name by itself misses changes")
    # A closed displacement may induce the central sign. The same word twice
    # restores it and leaves normalized frequencies unchanged.
    need(starts[-1] in (0,1),"old order may return on the opposite central sign")
    if starts[-1]:
        again = lookup[start^1,first^1,third^1]
        need(np.array_equal(again,g),"the second turn restores the old name")
    addr = 32*leaf[:-1]+found
    actual = np.bincount(size*addr+np.roll(addr,-1),minlength=size**2).reshape(full.shape)
    need(np.array_equal(actual,full),"recover every signed incidence from the observed word")
    # The counted data, not the auxiliary tour ordering, determine the fields.
    pairs = actual.reshape(9,32,9,32)[0].transpose(1,0,2)[1:]
    joint = pairs/pairs.sum((1,2))[:,None,None]
    theta = decode_visits(joint, history, 1.)
    need(abs(np.linalg.det(theta[:16].reshape(4,4)))>1.e-11 and
         np.linalg.norm(theta[64:66])>.01 and np.linalg.norm(theta[66:])>.01 and
         np.linalg.norm(theta[16:40])>.01 and np.linalg.norm(theta[40:64])>.01,
         "an actual full frame, two nonzero amounts, shifts and two angular data sets")
    print("one previous word, old frame, visits, scene edges, old sign, first-only misses, fields",
          kind,N,140*N,starts[-1],np.count_nonzero((first==start)&~yes),*theta[64:66],flush=True)

def decode_visits(joint, history, h):
    """First eight oriented incidences of a site, ordered (+0,-0,+1,...).
    Their points at the far end may be different. All four angular rows
    below refer to the positive links, not to their negative neighbours.
    """
    scal,vec = history[:2]
    S,V = scal.sum(0),vec.sum(0)
    total = abs(scal).sum(0)
    near, far = joint.sum(axis=-1),joint.sum(axis=-2)
    mu = near.mean(axis=0)
    mass = abs(scal)@mu
    plus = np.maximum(scal,0)@mu
    minus = np.maximum(-scal,0)@mu
    psi = a*(np.sqrt(plus)-np.sqrt(minus))/(np.sqrt(plus)+np.sqrt(minus))
    shifts = np.einsum("aig,g->ai",vec,mu)/mass[:,None]
    denom = (near@total)*(far@total)
    ends = np.einsum("ig,kgl,l->ki",V,joint,S)/denom[:,None]
    frame = (ends[::2]-ends[1::2]).T/h
    scalar_pairs = (near@abs(scal).T)*(far@abs(scal).T)
    spatial = np.einsum("aig,kgl,ajl->kaij",vec,joint[::2],vec)
    spatial /= scalar_pairs[::2,:,None,None]
    K = (spatial-spatial.swapaxes(-1,-2))@scene.eta
    angular = np.stack([scene.eta[i,i]*K[...,i,j] for i,j in scene.old.pairs],axis=-1)
    return np.r_[frame.ravel(),angular.transpose(1,0,2).ravel(),psi,shifts.ravel()]


def old_distribution(state, history):
    scal,vec = history[:2]
    psi = state[64:66]
    m = 1/128
    odds = scene.old.odds(psi)
    center = m/2*(abs(scal).sum(0)+((odds-1)/(odds+1))@scal)
    offset = np.einsum("ai,aig->g",state[66:].reshape(2,4),vec)
    width = 1/20
    end = (width*abs(vec).sum((0,1))+m*offset)/2
    spare = 1-abs(scal).sum(0)-abs(vec).sum((0,1))
    mu = center+end+(1-2*m-8*width)*spare/12
    neutral = m/2*abs(scal).sum(0)+width/4*abs(vec).sum((0,1))+(1-2*m-4*width)*spare/12
    return mu, neutral


def realize_star(central, neighbours, links, history, h):
    """A positive two-point law on all eight marked edges. The right inverse
    fixes only its own extra coordinates; general perturbations need not
    have equal marginals on all incident edges.
    """
    scal,vec = history[:2]
    S,V = scal.sum(0),vec.sum(0)
    mu,neutral = old_distribution(central, history)
    frame = central[:16].reshape(4,4)
    out = []
    for i,position in enumerate(neighbours):
        nu,_ = old_distribution(position, history)
        axis = i//2
        s = 1-2*(i%2)
        base = np.outer(mu,neutral)+np.outer(neutral,nu-neutral)
        mA,nA = abs(scal)@mu,abs(scal)@nu
        ing = s*h*frame[:,axis]/2
        back = -s*h*position[:16].reshape(4,4)[:,axis]/2
        op = (np.outer(ing@V,S)+np.outer(S,back@V))
        base = base + op*(mA.sum()*nA.sum()/16)
        for label in (0,1):
            u = s*np.einsum("a,aij->ij",links[i,label],scene.old.bases)
            v = (u@scene.eta)/2
            base = base + product(vec[label].T,v,vec[label])*(mA[label]*nA[label]/4)
        out.append(base)
    return np.stack(out)


def old_chart(target, nbr, links, history, h):
    # The target includes the positive incidences as independent inputs.
    all_links = links.copy().astype(target.dtype)
    all_links[::2] = target[16:64].reshape(2,4,6).transpose(1,0,2)
    return realize_star(target,nbr,all_links,history,h)


def one_curve_connection(h, raw):
    """Real relative step from the observed order in the two directions."""
    pts = np.einsum("na,aij->nij",raw,scene.old.bases)
    I = np.eye(4)
    ang, _ = scene.cheap_word(scene.calibrated(raw,True))
    actual = np.linalg.solve(I-pts/2,I+pts/2)
    close(actual,ang,"the very same Cayley word in the old source")
    close(actual-I,pts@((I+actual)/2),"ordered response at the common midpoint")
    close(actual.swapaxes(-1,-2)@scene.eta@actual,scene.eta,"all old terminal products survive")
    wrong = np.linalg.solve(I-.25*pts,I+.75*pts)
    defect = wrong.swapaxes(-1,-2)@scene.eta@wrong-scene.eta
    need(np.max(abs(defect))>h*h*1.e-6, "wrong location already disturbs an old reading")
    return actual


def old_form(table, h, history, f):
    """Adjoint to an arbitrary change in all of the old frequencies,
    including changes which do not respect the chosen section.
    """
    scal,vec = history[:2]
    V,S = vec.sum(0),scal.sum(0)
    total = abs(scal).sum(0)
    mu = table.sum(axis=2).mean(axis=0)
    points = decode_visits(table,history,h)
    node = np.zeros(32)
    for label in (0,1):
        positive = np.maximum(scal[label],0)
        negative = np.maximum(-scal[label],0)
        plus,minus = positive@mu,negative@mu
        dlog = positive/plus-negative/minus
        node += f[64+label]*a*math.sqrt(plus*minus)/(math.sqrt(plus)+math.sqrt(minus))**2*dlog
        y = points[66+4*label:70+4*label]
        costs = f[66+4*label:70+4*label]
        node += (costs@vec[label]-(costs@y)*abs(scal[label]))/(plus+minus)
    def scaled(P,Q,at):
        m,n = at@P.sum(1),at@P.sum(0)
        raw = Q/(m*n)
        return raw-np.sum(raw*P)*(at[:,None]/m+at[None,:]/n)
    grad = np.zeros_like(table)
    for i,P in enumerate(table):
        axis = i//2
        orientation = 1-2*(i%2)
        e = orientation*f[:16].reshape(4,4)[:,axis]/h
        grad[i] = node[:,None]/8+scaled(P,np.outer(e@V,S),total)
        if orientation<0:
            continue
        for label in (0,1):
            t = f[16:64].reshape(2,4,6)[label,axis]
            val = np.zeros((4,4))
            for c,(l,r) in zip(t,scene.old.pairs):
                val[l,r] = c*scene.eta[l,l]*scene.eta[r,r]
            adj = product(vec[label].T,val-val.T,vec[label])
            grad[i] += scaled(P, adj, abs(scal[label]))
    # Variations of a normalized table have zero sum per edge.
    return grad-grad.mean(axis=(1,2),keepdims=True)


def check_old_source(h, sample, f, hist, expected):
    """Combine the physical 74-row source with the actual old marked data.
    f lives on the six independent angles of every transfer. Connect
    those to the *observed* antisymmetric incidence by its exact Jacobian.
    """
    star = np.repeat(np.eye(4),2,0)*np.tile([1,-1],4)[:,None]
    near = sample(np.zeros((1,4)))[0]
    nbr = sample(star*h)
    links = h*sample(star*h/2)[:,16:64].reshape(8,2,4,6)[np.arange(8),:,np.arange(8)//2,:]
    # As in the stencil, the readings of the four independent positive
    # midpoints are sampled at the centre of their own translated lattices.
    target = near.copy()
    target[16:64] *= h
    ang = target[16:64].reshape(8,6)
    J = scene.derivative(scene.calibrated(ang,True), True)
    def raw_form(f):
        val = f.copy()
        val[16:64] = np.linalg.solve(J.swapaxes(1,2),f[16:64].reshape(8,6,1)).ravel()
        return val
    raw = raw_form(f)
    ref = expected.copy()
    ref[16:64] /= h
    table = old_chart(target,nbr,links,hist,h)
    close(table.sum((1,2)),1., "probability in each old pair")
    need(table.min()>1.e-6,"common positive reserve")
    close(table.sum(2),old_distribution(target,hist)[0],"consistent near marginals")
    for i,v in enumerate(nbr):
        close(table[i].sum(0),old_distribution(v,hist)[0],"consistent far marginal")
    measured = decode_visits(table,hist,h)
    close(measured,target,"the same old frame, independent angles, fields and shifts")
    one_curve_connection(h, measured[16:64].reshape(8,6))
    sign_projection(table,h,hist)
    form = old_form(table,h,hist,raw)
    err = old_form(table,h,hist,raw-ref)
    size = np.sum(abs(err))
    # A chart varying the old data in arbitrary, unconstrained directions
    # tests the whole adjoint, not only the 74 directions used by the lift.
    generator = np.random.default_rng(65537)
    for i in range(4):
        dirn = generator.normal(size=table.shape)
        dirn -= dirn.mean(axis=(1,2),keepdims=True)
        freq = decode_visits(table+1j*scene.tiny*dirn,hist,h).imag/scene.tiny
        charge = float(np.sum(form*dirn))
        close(charge,raw@freq,"arbitrary changes of all the old frequencies",
              max(1.,abs(charge))*1.e-10)
    # Nonzero variations in discarded directions of a real pair.
    spare = 1-abs(hist[0]).sum(0)-abs(hist[1]).sum((0,1))
    left,right = np.flatnonzero(spare)[:2]
    dead = np.zeros_like(table)
    dead[:,left,left]=dead[:,right,right]=1
    dead[:,left,right]=dead[:,right,left]=-1
    close(decode_visits(table+dead*table.min()/2,hist,h),target,"same charged field on other names")
    close(np.sum(form*dead),0,"unobserved old table entry has no leading row",2.e-8)
    jac = np.empty((74,74))
    result = np.empty(74)
    radius = 0.
    for i,dx in enumerate(np.eye(74)):
        tx = old_chart(target+1j*scene.tiny*dx,nbr,links,hist,h)
        tap = tx.imag/scene.tiny
        jac[i] = decode_visits(tx,hist,h).imag/scene.tiny
        result[i] = np.sum(tap*form)
        radius = max(radius,np.max(abs(tap)))
    close(jac,np.eye(74),"all edge and vertex changes have a simultaneous right inverse",1.e-10)
    close(result,raw,"all 74 old-source rows after the frequency lift",3.e-10)
    close(scene.pull(result,J),f,"also on the true control angles",3.e-10)
    need(np.linalg.matrix_rank(jac)==74,"no internal row has erased a probe")
    print("one trajectory, old incidence to 74, h, smallest mass, right inverse error,",
          "largest entry, angular row error, frequency remainder",
          h,table.min(),np.max(abs(jac-np.eye(74))),radius,np.max(abs(scene.pull(result,J)-f)),size,
          flush=True)
    return size


def charged_word_control(history,kind):
    """Compare input as an actual sequence of strokes and as a passive
    bit of a fixed machine. The eight operations here are active,
    distinct from the initially empty wire of the serial test.
    """
    _,_,_,_,codes = history
    actions = scene.matrix(kind)
    # The old signed generators are affine on four *bits*, so in this
    # test each of them is a sequence of real permutations X, CX.
    # Gauge: name = (-1)^z i^b j^d, the last bit is the side.
    from check_q8_exchange import NAMES, mul
    names = []
    for value in range(16):
        c,b,d,sign = [(value>>j)&1 for j in range(4)]
        names.append(NAMES.index((c,(-1)**sign*mul(2 if b else 1,3 if d else 1))))
    tobits = np.argsort(names)
    translations = []
    for letter in (0,1,-1,2,-2,3,-3,4,-4):
        real = np.asarray(scene.I if not letter else actions[abs(letter)-1,int(np.sign(letter))])
        table = tobits[real[names]]
        inv = table[0]
        affine = inv^np.bitwise_xor.reduce(
            np.array([np.where(np.arange(16)>>k&1,table[1<<k]^inv,0) for k in range(4)]),axis=0)
        need(np.array_equal(affine,table),"old literal four-bit action is affine")
        translations.append(table)
    need(all(len(set(row))==9 for row in zip(*translations)),
         "each actual old command is recognized on any one marked name")
    eye = np.eye(128)
    initial = np.array([0,2])
    J = eye[:,initial]
    P = product(J,J.T)
    # arm, old signed name (16), previous bit, discarded flag
    # The work reads equality to the old sign. Its matrix is identical
    # across the two actual histories and completed on every input.
    results = []
    matrices = []
    for label in (0,16):
        previous = np.eye(16)
        for t in codes[label]:
            previous = product(np.eye(16)[:,actions[t-1,1]],previous)
        A = kron(np.eye(2),previous,np.eye(4))
        parts = []
        for c in (0,1):
            wire = []
            for g in range(16):
                for x in range(2):
                    for fail in range(2):
                        wire.append(4*g+2*fail+(x^(g%2)^(1-c)))
            T = np.eye(64)[:,wire]
            fixed = product(kron(GOLD.T,np.eye(64)),np.block([[np.eye(64),0*T],[0*T,T]]),
                            kron(GOLD,np.eye(64)))
            W = product(A.T,fixed,A)
            moving = product(A,J)
            B = product(J.T,W,J)
            close(B,product(moving.T,fixed,moving),"charge and uncompute the real strokes")
            close(product(W.T,W),eye,"complete clock arm, including all old inputs")
            v = int(label!=0)^(1-c)
            close(B,p*np.eye(2)+p**2*np.outer([1,0],np.eye(2)[v]),"fixed code on the actual mark")
            E = product(W.T,P,W)
            D = product(eye-2*E,eye-2*P)
            O = kron(FRESH,eye)+(-1)**c*kron(DIFFERENCE,D)
            parts.append(O)
        hit = 8*p**3*sum(np.trace(q) for q in parts)
        change = hit-8*p**3*2*len(eye)
        close(change,64*p**6*(-1 if not label else 1),"the real pair response switches signs")
        results.append(change)
        matrices.append(parts)
    # A fixed machine with an input program bit retains both full blocks.
    # An initial choice of the bit affects the observed end, not the trace.
    for order in (0,1):
        direct = sum(np.trace(value) for row in [order,1-order] for value in matrices[row])
        close(8*p**3*direct,8*p**3*4*len(eye),"full trace of the two hidden program choices")
    print("actual charged eight, two first traces after constants, passive initial bit",
          kind,*results,sum(results),flush=True)
    return matrices


def integer_histories(sample, width, history, info):
    """Counted previous observations on every field address. Use the
    exact low-rank formula for the Euler multigraph, whose individual
    repetitions may be too numerous to materialize. Signs and marginals
    are integer. Division and the field word use the usual float solver.
    """
    scal,vec = history[:2]
    S,V = scal.sum(0),vec.sum(0)
    ext = 1-abs(scal).sum(0)-abs(vec).sum((0,1))
    neutral = 15*abs(scal).sum(0)+48*abs(vec).sum((0,1))+251*ext
    M = width**5
    scale = 2**17*225*width*M
    need(neutral.sum()==3840 and scale==2*width*3840**2*M, "integer path denominators")
    def entries(x):
        vals = sample(x)
        odds = scene.old.odds(vals[:,64:66])
        eta = np.rint(M*(odds-1)/(odds+1)).astype(np.int64)
        code = np.rint(M*vals).astype(np.int64)
        node = (15*abs(scal).sum(0)+96*abs(vec).sum((0,1))+187*ext)*M
        mass = node+15*(eta@scal+code[:,66:]@vec.reshape(8,32))
        need(np.all(mass.sum(1)==M*3840) and np.all(10*mass>6*M*neutral),
             "every signed law has positive margins with common reserve")
        need(np.max(abs(code[:,:64]))<=8*M and 2*width*15*15//5>225*8,
             "each individual ordered pair has positive integer count")
        return mass,code
    def measured(x):
        m,c = entries(x)
        plus,minus = m@np.maximum(scal.T,0),m@np.maximum(-scal.T,0)
        psi = a*(np.sqrt(plus)-np.sqrt(minus))/(np.sqrt(plus)+np.sqrt(minus))
        y = (m@vec.reshape(8,32).T).reshape(-1,2,4)/(plus+minus)[...,None]
        # Contraction with V_i S and V_{Ai} V_{Aj} annihilates
        # both terms carrying the neutral law. The factors 16 and 4
        # are the signed supports, checked below on the full matrices.
        e = (16*225*c[:,:16])/(scale*(2/128)**2)*2*width
        conn = (2*4*225*c[:,16:64])/(scale*(1/128)**2)*width
        return np.column_stack([e,conn,psi,y.reshape(-1,8)])
    # Direct verification of all entries with arbitrary precision integer
    # arithmetic at two marked sites. No cancellation between floats here.
    h = 1/width
    ij = np.array([[0.,0.,0.,0.],[h,0.,0.,0.]])
    m,c = entries(ij)
    _,base = entries(ij[1:]/2)
    for all_x in (info[0],info[3][0],info[3][1]):
        vals = all_x*h/2
        err = np.max(abs(measured(vals)-sample(vals)))
        need(err<=1.1/M+1.e-15, "raw registered inputs throughout the full collar")
    old = measured(ij)
    m0,m1 = [t.astype(object) for t in m]
    n = neutral.astype(object)
    counted = 2*width*(np.outer(m0,n)+np.outer(n,m1)-M*np.outer(n,n))
    signs = np.diag(scene.eta).astype(np.int64)
    count = counted+225*(np.outer(c[0,:16].reshape(4,4)[:,0]@V,S)-
                         np.outer(S,c[1,:16].reshape(4,4)[:,0]@V))
    for label in (0,1):
        omega = base[0,16+24*label:22+24*label]
        term = (omega@scene.old.bases.astype(np.int64).reshape(6,16)).reshape(4,4)
        count += 225*(vec[label].T@(term*signs[None,:])@vec[label])
    need(count.min()>0 and count.sum()==scale and
         np.all(count.sum(1)==(scale//(3840*M))*m0) and
         np.all(count.sum(0)==(scale//(3840*M))*m1),
         "one common Euler multigraph, exact margins including oriented counters")
    counted = count.astype(float)/scale
    direction = product(V,counted,S[:,None]).ravel()*128**2/4
    close(2*direction/h, old[0,:16].reshape(4,4)[:,0], "integer half-edge command",1.e-10)
    for lab in (0,1):
        A = product(vec[lab],counted,vec[lab].T)*128**2
        actual = (A-A.T)@scene.eta
        one = measured(ij[1:]/2)[0,16+24*lab:22+24*lab]
        close(actual,h*np.einsum("a,aij->ij",one,scene.old.bases),
              "integer ordered incidence, both physical labels",1.e-12)
    print("quantized previous history, width, old counts per orientation, quantization,",
          "minimum on sample edge",width,scale,1/M,count.min(),flush=True)
    return measured


def three_answers(data, kind):
    """The two endpoints of the old signed comparison are varied on
    ONE word. No hidden branch of the price is used as a preparation.
    """
    from itertools import permutations
    ct, gen, cyclic = data
    solutions = {}
    totals = 0
    for q in (np.arange(32)==0,cyclic):
        for i,j,k in permutations(range(4),3):
            word = ct[gen[i],gen[j]]
            def response(u,v):
                T = ct[ct[ct[16,gen[u]],word],gen[v]]
                S = ct[ct[ct[16,gen[v]],word],gen[u]]
                need(q[S]==q[ct[16,T]],"actual other end of the original exchange")
                return int(q[S])+2*int(q[T])
            ready = response(i,j),response(j,i),response(i,k)
            need(ready[0]==1 and ready[1]==2 and ready[2] in (0,3),
                 "three distinguishable old answers, same word")
            for target in range(4):
                pairs = [(x,y) for x in ready for y in ready if x^y==target]
                need(len(pairs)>=2,"two independent uses of the same old question suffice")
                solutions[target] = pairs[0]
            totals += 1
    # Only two records survive if the second registration is pure copying.
    linked = [0,3]
    need({x^y for x in linked for y in linked}=={0,3},
         "a relative answer on the sole wire cannot preserve all three values")
    # Even with all nine possible input pairs, a code depending on the
    # first comparison may suppress one of the four effective signs.
    adaptive = {x^y for x in (0,1,2) for y in range(4) if y!=x}
    need(adaptive=={1,2,3},"conditional access does not give a Cartesian product")
    print("three old answers, frame, fixed words tested, targets, linked, adaptive",
          kind,totals,sorted(solutions),linked,sorted(adaptive),flush=True)
    return solutions


def read_order(solutions):
    """Read the actual j-coordinate twice inside each chronological
    word. Two signed comparisons act, then return their four records
    across a genuine intervening operation on the old sign.
    """
    from check_q8_exchange import mul
    # side, i,j,sign, r,s, four charged pointers
    base = np.arange(1024)
    def bit(v,j):
        return (v>>j)&1
    def cx(v,i,j):
        return v^(bit(v,i)<<j)
    def old(v):
        return (-1)**(v>>3)*mul(1+bit(v,1),1+2*bit(v,2))
    labels = [old(i) for i in range(16)]
    def left(u):
        return np.array([labels.index(mul(u,q))+i%2 for i,q in enumerate(labels)])
    I,J = left(2),left(3)
    words = ("XXXXYYYY","XYXXXYYY")
    # X on the second arm is L_i. The realization by elementary
    # XORs drops only the phase carry of i. Y is L_j in both.
    def eight(v,which,record,affine):
        b = bit(v,5)
        before = v.copy()
        v = cx(v,2,record)
        count = 1
        for pos,letter in enumerate(words[which]):
            if letter=="X":
                v = cx(v,5,1) if affine else np.where(b,(v&~15)|I[v%16],v)
            elif affine:
                v = cx(cx(v,1,3),2,3)^4
                count += 2
            else:
                v = (v&~15)|J[v%16]
            count += 1
            if pos==1:
                v = cx(v,2,record)
                count += 1
                need(np.all((bit(v,record)^bit(before,record))==which),
                     "the second letter is physically visible even for b=0")
        need(np.array_equal(v,before^(which<<record)^((which*b)<<3)),
             "actual chronological Q8 comparison and signed endpoint on all inputs")
        return v,count
    def pair(v,code,n,affine):
        # d=r+s, first use not-d, second use d, then recover s.
        v = cx(v,4,5)^32
        v,h1 = eight(v,code%2,6+2*n,affine)
        v,h2 = eight(v^32,code//2,7+2*n,affine)
        return cx(v,4,5),4+h1+h2
    def hear(v):
        return cx(cx(v,6,8),7,9)
    def payload(v):
        return cx(cx(v,3,0),3,1)
    # Four pointers from (sqrt(p),p), including the actual X G X.
    flip = np.array([[0.,1.],[1.,0.]])
    prepare = product(flip,GOLD,flip)
    close(prepare@np.array([a,p]),[1,0],"two pointers for each old comparison")
    close(product(GOLD,prepare),np.eye(2),"dirty pointers are returned too")
    def verify_price(i,j,affine,expected):
        # Reassemble the actual elementary pulses, including both
        # orientations of all pointer wires. G is the only branching
        # gate. A scalar index denotes G, an array a full permutation.
        def flip_at(t):
            return base^(1<<t)
        def add(k,t):
            return cx(base,k,t)
        X = [add(5,1)] if affine else [np.where(bit(base,5),(base&~15)|I[base%16],base)]
        Y = [add(1,3),add(2,3),flip_at(2)] if affine else [(base&~15)|J[base%16]]
        def block(code,n):
            items = [add(4,5),flip_at(5)]
            for u in range(2):
                if u:
                    items.append(flip_at(5))
                copy = add(2,6+2*n+u)
                items.append(copy)
                for pos,op in enumerate(words[(code>>u)&1]):
                    items.extend(X if op=="X" else Y)
                    if pos==1:
                        items.append(copy)
            return items+[add(4,5)]
        prefix = [gate for t in range(6,10) for gate in [flip_at(t),t,flip_at(t)]]
        first,second = block(i,0),block(j,1)
        compare = [add(6,8),add(7,9)]
        # A pair performs its own inverse on the entire data space.
        body = first+second+compare+[add(3,0),add(3,1)]+compare+second+first
        pos = base.copy()
        for gate in body:
            pos = gate[pos]
        need(np.array_equal(pos,expected),"the whole pulse list agrees with the intervening test")
        count,gross = 0,0
        program = prefix+body+list(range(6,10))
        parity = np.bitwise_xor.reduce([bit(base,t) for t in range(10)])
        color = parity.copy()
        for gate in program:
            if isinstance(gate,int):
                next_color = 1-color
                need(np.array_equal(next_color[flip_at(gate)],color),
                     "both arrows carry the right integer exponent")
                charges = 5+color+next_color,6+color+next_color[flip_at(gate)]
            else:
                next_color = np.full_like(color,-1)
                next_color[gate] = color
                need(next_color.min()>=0,"every physical stage is onto")
                charges = (4+color+next_color[gate],)
            for twice in charges:
                need(not np.any(twice%2),"one integral charge at each arrow")
                gross += int(twice.sum()//2)
                count += len(twice)
            color = next_color
        need(np.array_equal(color,parity),"old two-CX probe preserves the seam color")
        return len(program),count,gross

    physical = {}
    for affine in (False,True):
        for i,j in np.ndindex(4,4):
            A,c = pair(base,i,0,affine)
            B,d = pair(A,j,1,affine)
            seen = hear(B)
            need(np.array_equal(seen>>6,hear(base^(i<<6)^(j<<8))>>6),
                 "the receiver can read both ternary answers without the original word")
            k = i^j
            need(np.all((seen[:64]>>8)==k) and ((k==0)==(i==j)),
                 "comparison of the two actual messages gives the two effective control bits")
            g,h = k%2,k//2
            live = bit(base,4)==bit(base,5)
            change = np.where(live,g,h)
            sign = base^(change<<3)
            need(np.array_equal(B%64,sign%64),"both old bits restored with prescribed real sign")
            C,e = pair(hear(payload(seen)),j,1,affine)
            D,f = pair(C,i,0,affine)
            need(np.array_equal(D,payload(sign)^(change<<3)),
                 "full old conjugation, including all sixteen pointer states")
            # 12 operations to clear the four golden pointers, four
            # to restore them, four for comparisons and their inverses.
            L = c+d+e+f+20
            need(L==(180 if affine else 116),"actual strokes outside the common payload")
            live_cost = verify_price(i,j,affine,D)
            need(live_cost==(L+2,(L+10)*len(base),(5*(L+10)//2+12)*len(base)),
                 "all charges from the actual elementary pulse list, including the two-CX test")
            if (i,j)==solutions[k]:
                physical[g,h] = B[:64]%64
        print("actual full charge, two-CX probe included, stages, arrows, gross",*live_cost,flush=True)
        print("read through literal orders, affine, basis, slots, edges, gross without payload",
              affine,len(base),L,(L+8)*len(base),(5*(L+8)//2+12)*len(base),flush=True)
    need(len(physical)==4,"all effective orders on the same space")
    return physical


def sign_slot(history, kind, measured):
    """Two permutations of the *same* eight CX instructions.
    No programmable real entry. In the dormant sector even the
    individual completed prefixes agree, including scratch.
    """
    from check_q8_exchange import NAMES, mul
    _, _, op, lookup, codes = history
    to_name = []
    for value in range(16):
        side,b,d,sign = [(value >> j)&1 for j in range(4)]
        to_name.append(NAMES.index((side,(-1)**sign*mul(2 if b else 1,3 if d else 1))))
    to_name = np.array(to_name)
    to_bits = np.argsort(to_name)
    state = np.arange(64)
    def cx(x, control, target):
        return x ^ (((x >> control)&1) << target)
    words = ("WYWXXYYY","XYXWWYYY")
    def eight(value, select):
        steps = []
        for letter in words[select]:
            control, target = {"X":(5,0),"W":(5,1),"Y":(0,3)}[letter]
            value = cx(value,control,target)
            need(len(np.unique(value))==len(value),"each individual permutation is paid")
            steps.append(value)
        return np.stack(steps)
    live = (state>>4==0)|(state>>4==3)
    syndrome = cx(state,4,5)
    need(np.array_equal(syndrome>>5,~live),"actual XOR of the two old records")
    schedule = {}
    for g,b in np.ndindex(2,2):
        # Negate d inside the first slot, restore it for the second.
        first = eight(syndrome ^ 32, g)
        second = eight(first[-1]^32,b)
        end = cx(second[-1],4,5)
        expected = state^(np.where(live,g,b)<<3)
        need(np.array_equal(end,expected),"independent old central signs, including both bad records")
        need(np.array_equal(end,measured[g,b]),"the measured old code determines the same slot")
        schedule[g,b] = (np.vstack([first,second]),measured[g,b])
    for i in (0,1):
        for active,inactive in ((live,~live),(~live,live)):
            def slot(v):
                return schedule[v,i] if active is live else schedule[i,v]
            one,two = slot(0),slot(1)
            need(np.array_equal(one[0][:,inactive],two[0][:,inactive]),
                 "all prefixes agree on the sector kept fixed")
            need(np.all((one[1][active]^two[1][active])==8),"the requested sign really changed")
    # Use the positive representative's *same* unsigned encounter list
    # for m and zm. For m=0 even the 8-role active word remains fixed.
    positive = codes[:16]
    need(np.all(positive[:,0]>0),"a real first crossing in each old name")
    moves = scene.matrix(kind)
    one = np.ones((16,1),int)
    acts = np.empty((2,2,4,16,16),int)
    for good,bad in np.ndindex(2,2):
        flipped = schedule[good,bad][1].reshape(4,16)%16
        # Determine the actual sign of each first letter on every old
        # input, by applying the eight-step permutation in its own frame.
        for q in range(4):
            signs = np.stack([to_name[flipped[q,to_bits[np.array(moves[j,1])]]]
                              for j in range(4)])
            change = int((flipped[q,0]>>3)&1)
            need(np.array_equal(signs,np.array([moves[j,1-2*change] for j in range(4)])),
                 "the old first move is exactly inverted by the real sign slot")
            old = positive.copy()
            old[:,0] *= (1-2*change)
            # Inverses and the repeated comparison use this very choice.
            segment = np.hstack((old,-old[:,::-1],one,old,-old[:,::-1],-one))
            v = np.broadcast_to(np.arange(16),(16,16))
            for step,signs in enumerate(segment.T):
                perms = np.array([moves[abs(j)-1,int(np.sign(j))] if j else scene.I for j in signs])
                v = np.take_along_axis(perms,v,axis=1)
                if step==7:
                    first = v.copy()
                elif step==16:
                    y = v.copy()
                elif step==24:
                    third = v.copy()
            starts = np.broadcast_to(np.arange(16),(16,16))
            need(np.array_equal(v,starts) and np.array_equal(y,np.broadcast_to(moves[0,1],v.shape)),
                 "unchanged old input and the correct second marked input")
            res = lookup[starts,first,third]
            need(np.array_equal(res,np.broadcast_to((np.arange(16)+16*change)[:,None],v.shape)),
                 "literal two-time recovery with the unchanged axis order")
            need(np.array_equal(first,op[res[:,0]]),"same signed action as the original old word")
            acts[good,bad,q] = res
    # Each bit of a joint action now has an independently verified old slot.
    print("old signs by order only, frame, complete basis, steps and visible labels",
          kind,len(state),len(schedule[0,0][0]),int(live.sum()),flush=True)
    return acts


def fixed_old_route(history, kind, acts):
    """Exact lifts of 74 independent differences with one unsigned route.
    Every visit is on the same eight spokes, without a reset.
    """
    scal,vec = history[:2]
    S,V = scal.sum(0),vec.sum(0)
    spare = np.eye(32,dtype=int)[3]
    need(np.all((abs(scal).sum(0)+abs(vec).sum((0,1)))[spare==1]==0),
         "mask 3 is a real unused two-letter address")
    N = 4096
    base = np.stack([4+(2-4*(d%2))*np.outer(V[d//2],S) for d in range(8)])
    def unsigned(count):
        return count.reshape(-1,2,16,2,16).sum((1,3))
    def lifted(count):
        # Each paid pair ab is visited once inside each of two opposed
        # three-step walks, with the two closing spare steps.
        return (count+count.sum(1)[:,None,:]*spare[None,:,None]+
                count.sum(2)[:,:,None]*spare[None,None,:]+N*np.outer(spare,spare))
    need(np.all(unsigned(base)==16) and np.all(base.sum((1,2))==N),"one fixed unsigned schedule")
    fixed = lifted(base)
    center = decode_visits(fixed/(4*N),history,1.)
    close(center,np.r_[np.eye(4).ravel(),np.zeros(58)],"the fixed older route starts flat")
    def split(count):
        need(count.min()>0 and np.all(unsigned(count)==16),"the old order of masks never changes")
        r = count.reshape(2,16,2,16).transpose(1,3,0,2).reshape(256,4)
        code = np.repeat(np.arange(1024),r.ravel())
        m,n = code//64,code//4%16
        return m+16*((code//2)%2), n+16*(code%2)
    def read(x,y,j,q,other):
        # starts 0 in x, and the actual neighbouring old name in y.
        a,b = other
        need(np.array_equal(a%16,x%16) and np.array_equal(b%16,y%16),"the same masked roles")
        neighbour = scene.matrix(kind)[j//2,1-2*(j%2)][0]
        take = lambda old,saved,start: acts[old//16,saved//16,q,old%16,start]
        r,s = take(x,a,0),take(y,b,neighbour)
        need(np.all(acts[0,0,q,3]==3),"real spare bridge visits")
        labels = np.stack([np.full_like(x,3),s,r,np.full_like(x,3),
                           np.full_like(x,3),np.full_like(x,3),r,s],axis=1)
        # Our forward move is at every even index, its inverse at every
        # odd one. Each pair of moves closes on the actual initial name.
        nxt = np.roll(labels,-1,axis=1)
        block = np.bincount((32*labels[:,::2]+nxt[:,::2]).ravel(),
                            minlength=1024).reshape(32,32)
        back = np.bincount((32*labels[:,1::2]+nxt[:,1::2]).ravel(),
                           minlength=1024).reshape(32,32)
        need(np.array_equal(block,back.T),"one actual walk with transposed reverse counts")
        return block
    raw = [split(c) for c in base]
    for k,s in enumerate(raw):
        need(np.array_equal(read(*s,k,0,s),fixed[k]),"exact counted centre reconstructed")
    delta = []
    for j in range(4):
        for i in range(4):
            delta.append((2*i,np.outer(V[j],S)))
    for A in range(2):
        for i in range(4):
            for j,k in scene.old.pairs:
                delta.append((2*i,np.outer(vec[A,j],vec[A,k])))
    for row in [*scal,*vec.reshape(8,32)]:
        delta.append((0,np.outer(row,spare)))
    need(len(delta)==74,"the whole old lift, including both shifts and both connections")
    response, bad_response = [],[]
    for idx,(j,ds) in enumerate(delta):
        measured, coupled = [],[]
        for sign in (1,-1):
            c = base[j]+sign*ds
            two = split(c)
            old = fixed.copy()
            old[j] = read(*two,j,0,raw[j])
            need(np.array_equal(old[j],lifted(c[None])[0]),"spare entries accounted for on all copies")
            for q in (1,2):
                need(np.array_equal(read(*two,j,q,raw[j]),fixed[j]),
                     "both unvisited sectors have their original exact table")
            need(np.array_equal(read(*two,j,3,raw[j]),old[j]),"second physical agreed copy")
            need(np.array_equal(read(*raw[j],j,1,two),old[j]),"a separate change of an inactive word")
            measured.append(decode_visits(old/(4*N),history,1.))
            true = base.copy()
            true[j] = c
            close(measured[-1],decode_visits(true/N,history,1.),"the bridge does not change readings")
            coupled.append(np.linalg.norm(read(*two,j,1,two)-fixed[j],ord=1))
        response.append((measured[0]-measured[1])*.5)
        bad_response.append(min(coupled))
    jac = np.array(response)
    close(jac,np.diag(np.diag(jac)),"all 74 independent paired controls by old order only")
    need(np.min(abs(np.diag(jac)))>3.e-4 and min(bad_response)>0,
         "full rank and literal failure if the two programs are forced together")
    print("fixed route, visits, old edges, only sign-order pairs, smallest step, crossed leakage",
          kind,8*N*8,8*N*8*140,len(jac),np.min(abs(np.diag(jac))),
          np.max(abs(jac-np.diag(np.diag(jac)))),flush=True)


def sign_projection(table,h,history):
    """The fixed unsigned design retains every real first variation.
    In particular the correction to an even-even perturbation has no
    growing 1/h loss. The inserted visits use the unused mask 3.
    """
    idle = np.eye(32)[3]
    U = .5*(np.eye(32)+idle[:,None])
    inv = 2*np.eye(32)-idle[:,None]
    close(product(inv,U),np.eye(32),"unwind the bridge without a small denominator")
    def span(t, left=U):
        return np.einsum("ajk,lk->ajl",np.einsum("ij,ajk->aik",left,t),left)
    def even(t):
        masses = t.reshape(-1,2,16,2,16).mean((1,3))
        return np.tile(masses,(1,2,2))
    base = span(table)
    close(decode_visits(base, history,h),decode_visits(table,history,h),
          "identical 74 coordinates on the routed history",2.e-10)
    close(span(base, inv),table,"the original table can also be read from the bridge")
    # Right lift on the *one local star*, with adjacent fields fixed.
    # For the global lift, the two H insertions at the two ends of
    # an edge are computed simultaneously as in realize_star.
    scal,vec = history[:2]
    S,V = scal.sum(0),vec.sum(0)
    meas = decode_visits(table,history,h)
    def lift(direction):
        law,neutral = old_distribution(meas+1j*scene.tiny*direction,history)
        dmu = law.imag/scene.tiny
        ds = np.repeat(np.outer(dmu,neutral)[None],8,axis=0)
        for i in range(4):
            change = .5*h*direction[:16].reshape(4,4)[:,i]
            dH = ((2/128)**2/16)*np.outer(change@V,S)
            ds[2*i] += dH
            ds[2*i+1] -= dH
            for j in (0,1):
                angle = direction[16:64].reshape(2,4,6)[j,i]
                C = product(np.einsum("n,nij->ij",angle,scene.old.bases),scene.eta)/2
                ds[2*i] += (1/128)**2/4*(product(vec[j].T,C,vec[j]))
        return ds
    def push(D):
        return decode_visits(table+1j*scene.tiny*D,history,h).imag/scene.tiny
    def reduce(D):
        z = even(D)
        return D-z+lift(push(z))
    r = np.random.default_rng(223)
    largest = 0.
    for _ in range(4):
        inp = r.uniform(-1,1,size=base.shape)
        inp -= inp.mean((1,2),keepdims=True)
        raw = span(inp,inv)
        fixed = reduce(raw)
        pinned = span(fixed)
        close(even(fixed),np.zeros_like(fixed),"zero change of every old unsigned address",2.e-12)
        close(even(pinned),np.zeros_like(fixed),"the actual unsigned bridge schedule is fixed",2.e-12)
        close(reduce(fixed),fixed,"bounded change is a projection",2.e-11)
        change = decode_visits(base+1j*scene.tiny*inp,history,h).imag/scene.tiny
        real = decode_visits(base+1j*scene.tiny*pinned,history,h).imag/scene.tiny
        close(change,real,"all changes can be transferred to permutations of signs",
              max(1.,np.max(abs(change)))*2.e-11)
        largest = max(largest,np.max(abs(pinned))/np.max(abs(inp)))
    # The independent directions include changes of each individual denominator.
    print("signed order projection of free old pair changes, h, max tested ratio",h,largest,flush=True)


def controlled_response(per_label, unmasked, h, solution):
    """Trace of (Ск42) computed before restriction of variations.
    Each previously measured signed derivative is inserted on all
    four states. The invisible contribution is NOT silently removed.
    """
    a0,a15 = per_label[:,0]
    # Unit of the first surviving 113-step response. Do not subtract
    # two h^-2 common frame terms to test the private field rows.
    later = per_label[:,1]
    private0 = np.r_[16:40,64,66:70]
    private15 = np.r_[40:64,65,70:74]
    close(later[0,private15],0.,"disjoint 113-step inputs (15)")
    close(later[1,private0],0.,"disjoint 113-step inputs (0)")
    common = later[0]+later[1]
    flipped = later[0]-later[1]
    private = np.r_[private0,private15]
    close(np.linalg.norm(common[private]),np.linalg.norm(flipped[private]),
          "opposite sign cannot cancel the private later rows")
    print("late 113 solution",solution,"h",h,"frame h^2",np.linalg.norm(common[:16])*h*h,
          "private 0,15",np.linalg.norm(later[0,private0]),np.linalg.norm(later[1,private15]),
          "scalar pair",common[64],common[65],flush=True)
    # The disjoint implementation retains -32 p^3 d tr Q_1. The
    # stored second coefficient is -32 a p^4 d tr Q_0 in the same units.
    only1 = a0+a15+common/(a*p)
    if solution:
        need(np.linalg.norm(only1[:16])*h*h > 1.e8,"one-contact frame term survives")
    print("disjoint c=1 solution",solution,"h",h,"frame h^2",
          np.linalg.norm(only1[:16])*h*h,"scalar pair",only1[64],only1[65],flush=True)
    # Apply the exact single-visit multipliers on the two addresses.
    # Both prices use their own Z in the gain. Higher harmonics are
    # estimated separately in the recorded-variation bound.
    r = 2*(1+math.cos(100*ALPHA))
    two = (r*a0+r*a15)/abs(r)
    one = (r*a0+0*a15)/abs(r)
    close(two,a0+a15,"recording, full 74 leading rows")
    close(one,unmasked,"recording, single twisted address",2.e-9)
    print("recorded 74 leading rows, solution",solution,"h",h,
          "both and twisted frame norms",np.linalg.norm(two[:16]),np.linalg.norm(one[:16]),
          "lost rows norm",np.linalg.norm(one[np.r_[40:64,65,70:74]]),flush=True)
    raw = np.array([a0+a15, a0-a15, a0-a15, a0+a15])
    visible = np.array([1,0,0,1])
    missing = 1-visible
    moving = np.einsum("i,ij->j",visible,raw)/2
    spare = np.einsum("i,ij->j",missing,raw)/2
    bundled = raw.mean(axis=0)
    close(bundled, unmasked, "linked old signs give the old missing equation",2.e-9)
    close(moving,a0+a15,"permutation on the occupied records alone")
    close(spare,a0-a15,"independent physical equation on the complementary records")
    close(2*bundled,moving+spare,"full equation and both physical choices")
    y15 = np.r_[40:64,65,70:74]
    need(np.linalg.norm(bundled[y15])<1.e-14,"linked price invisibility on all 29 rows")
    need(np.linalg.norm(moving[y15])>1.e-6,"response from the restored 29 rows at finite h")
    if solution:
        need(np.linalg.norm(spare[:16])>.45 and np.linalg.norm(moving[:16])<.01,
             "the wrong hidden sign fails on a shared nondegenerate field")
    print("old address controls, h, shared, separate live and hidden frame norm, second rows",
          h,*[np.linalg.norm(v[:16]) for v in (bundled,moving,spare)],np.linalg.norm(moving[y15]),flush=True)


def scaled_heat(size):
    """Same positive Laurent series, scaled by n! / chi^n.
    Avoids underflow before division by the physical gain.
    """
    chi = BETA/22.
    count = np.array([9., 11., 13.])
    c = 1/(35-count)
    v = np.sqrt(c*count)
    H = np.outer(v,v)
    np.fill_diagonal(H,0.)
    # 3 zone rows and their three transverse blocks
    A = np.zeros((6,6))
    A[:3,:3] = H
    cc = np.tile(c,2)[None,:,None]
    cur = np.zeros((size+1,6,6))
    cur[0] = np.eye(6)
    total = cur.copy()
    n = np.arange(1,size+1,dtype=float)[:,None,None]
    for j in range(1,size+1):
        side = np.zeros_like(cur)
        side[1:] += cur[:-1]*(n/chi)
        side[:-1] += cur[1:]*(chi/n)
        side[0] *= 2
        cur = (BETA/j)*(np.einsum("ij,njk->nik",A,cur)+cc*side)
        total += cur
    ans = math.exp(-BETA)*np.einsum("nii,i->n",total,np.r_[np.ones(3),count-1])
    need(np.all(ans>0),"all scaled coefficients keep the same sign")
    return ans


def order_totals(visits,limit):
    """Noncommutative sum grouped only by lap number, duration and
    field power. A long visit cannot occur twice by the cutoff."""
    out = np.zeros((limit+1,2))
    layer = {(0,0):np.eye(len(visits[0][2]))}
    count = 0
    while layer:
        count += 1
        future = {}
        for (time,degree),prev in layer.items():
            for gap,power,gate in visits:
                t,n = time+gap,degree+power
                if t<=limit:
                    need(n<=1,"at most one long turn")
                    v = product(gate,prev)
                    if (t,n) in future:
                        future[t,n] += v
                    else:
                        future[t,n] = v
        for (t,n),v in future.items():
            out[t,n] += (t/count)*np.trace(v)
        layer = future
    return out


def order_price(arms, sign, coef, L=132, pointers=1):
    """A=15, four labels, full work of (Ск184). A moving slot is
    before the first birth. During short returns neither copy can
    see it. Include the late dynamics of all the rejected states.
    """
    prefix = L-29
    chi = BETA/22
    scaled = scaled_heat(2*L+52)
    factor = 1.
    for i in range(90):
        if i:
            factor *= chi/i
        close(scaled[i]*factor/coef[i],1.,"same unscaled Hodge coefficient",3.e-12)
    # The carrier includes two statuses u,c, the full charged
    # 128-space, 4 Spin and all four nominal older labels.
    dim = (prefix+1+2+4+8+25*16)*4*128*4*4*pointers
    N = np.arange(L+1)
    cosine = np.cos(N*ALPHA)
    tables = []
    for c in range(2):
        visits,_ = polar_returns(c,False,prefix)
        table = order_totals(visits,L+25)
        short = order_totals(visits[2:],L+25)
        if L==132:
            close(table,clock_series(visits,L+25,1),"regrouping at all times of the reference clock")
            close(short,clock_series(visits[2:],L+25,1),"regrouping of short visits")
        close((table[L]-short[L])/L,[p**3,(-1)**c*p**3],"real earliest full passage")
        need(abs(short[L,0])>1,"the repeated short passages also contribute at L")
        need(not np.any(table[:L,1]) and not np.any(table[L+1:L+25,1]),
             "neither short returns nor mixed visits before their actual deadline")
        tables.append((table,short))
    tr = np.array([[(-1)**c*(np.trace(parts[c])-128) for c in range(2)] for parts in arms])
    # A fixed old sign is applied before any birth. It multiplies
    # exactly the paths visiting the long contact, not the short ones.
    trace = np.zeros((2,2,L+1))
    for g,b in np.ndindex(2,2):
        for who in range(4):
            choice = g if who in (0,3) else b
            for c,(table,short) in enumerate(tables):
                raw = 128*table[:L+1,0] + tr[choice,c]*table[:L+1,1]
                raw[-1] += (sign[who]-1)*(raw[-1]-128*short[L,0])
                trace[g,b] += 4*pointers*raw
    close(trace[0,0,:L],trace[1,1,:L],"all mixed shorter returns at the same clock")
    D = (trace[:,:,L]-trace[0,0,L])/L
    # Four Spin, no extra parity slot in the opposed simultaneous record.
    scale = 2*32*p**6*pointers
    close(D,2*scale*np.array([[0,-1],[1,0]]),"the actual price separates linked and address-only changes",
          2.e-11)
    weights = np.zeros(L+1)
    weights[0] = 1.
    for n in range(1,L+1):
        weights[n] = weights[n-1]*chi/n
    # a_L is smaller than one IEEE binary64 subnormal. The change
    # and its error are expressed in units of a_L, not rounded to zero.
    logco = math.log10(scaled[L])+L*math.log10(chi)-math.lgamma(L+1)/math.log(10.)
    thermal = (359+2*scaled[0])*2*dim+8*math.fsum(
        float(x) for x in (weights*scaled[:L+1]*cosine*trace[0,0]))
    need(359*2*dim<=thermal<=425*2*dim and logco< -330,"full partition function and suppressed gain")
    gain = abs(8*L*cosine[-1])*scale/(BETA*thermal)
    # Difference of two prices compared via the mean value of log.
    # Bound all remaining k>=L+25 by 2*dim and the coefficient ratio.
    tail = 8*2*dim*2*(chi/L)**25/(BETA*359*2*dim*gain)
    need(0<tail<1.e-70,"all unexpanded heat times vanish at the actual gain")
    need(abs(cosine[-1])>.5,"nondegenerate clock phase")
    print("old sign-order clock, L, work, Z, log10 aL, log10 visible price change, ratio tail, normalized",
          L,dim,thermal,logco,logco+math.log10(2*gain),tail,
          *(D/scale).ravel(),flush=True)


def main():
    paid()
    coef = book_clock()
    weights = scaled_weights(scene.HORIZON, p, scene.c0)
    old_turn_test(weights)
    info = enlarged_collar(scene.lattice())
    state, gradient = scene.fixture()
    group = old_mask_data()
    visits = [previous_visit(group[kind],kind) for kind in ('XXX','ZZZ')]
    for hist, kind in zip(visits,('XXX','ZZZ')):
        labelled_walk(hist,kind)
        arms = charged_word_control(hist,kind)
        measures = read_order(three_answers(group[kind],kind))
        acts = sign_slot(hist,kind,measures)
        fixed_old_route(hist,kind,acts)
        for L,points in ((132,1),(284,16),(414,16)):
            order_price(arms,copy_block(),thermal_coefficients(176)[0],L,points)
    closed_bit_trial(group["XXX"])
    cyclic = [old_bit_rows(group["XXX"],False),old_bit_rows(group["ZZZ"],True)]
    literal = []
    for (kind,hist) in zip(("XXX","ZZZ"),visits):
        ct, gen, _ = group[kind]
        op = hist[2]
        b = scene.matrix(kind)[0,1][0]
        answer = ((op[:,0]==0)&(op[:,b]==b)).astype(int)
        need(answer.sum()==1 and answer[0]==1,"both recorded times must agree")
        literal.append(old_bit_rows((ct,gen,answer),False))
    questions = cyclic, literal
    hidden_transfer(state,weights)
    coeff = thermal_coefficients(176)[0]
    profiles = growing_profiles(coeff)
    check_literal_birth(coeff)
    exact_reach()
    terminal_diagonal()
    contact_check()
    serial_test(thermal_coefficients(176,100)[0])
    recovered_price()
    old = (traced_names(weights, state), compressed_orders(), heat_polynomials(3),
           heat_polynomials(3, True), coeff, profiles, copy_profiles(coeff), ordered_matrices(), polar_profiles(coeff))
    target = scene.reference(state, gradient, scene.tiny)
    time = 1.21
    free_angles()
    codes = recorded_weights()
    continuum = {"solution": selected_solution(time), "off": scale_identity(state, gradient)}
    need(scene.independent_euler(time) < 1.e-12, "independent Einstein and matter equations")
    need(abs(target).sum() > 1.e-4, "nonzero off-shell target")
    for label, continuum_sample, expected in (
            ("off", lambda x: state+product(x, gradient), target),
            ("solution", lambda x: scene.field(time+np.einsum("ni,i->n", x, scene.P[0])), np.zeros(74))):
        results, extended = [], []
        errors, raw_error = [], []
        for width in (128, 256, 512):
            sample = integer_histories(continuum_sample, width, visits[0], info)
            h = 1/width
            actual, signal, old_first = source(h, sample, info, weights, coef, old, label == "solution", codes, questions,
                                    inspect=(width == 128))
            errors.append(abs(signal-continuum[label]))
            raw_error.append(check_old_source(h, sample, old_first, visits[0], expected))
            ref = expected.copy()
            ref[16:64] /= h
            omega = sample(np.zeros((1, 4)))[0, 16:64].reshape(8, 6)
            jac = scene.derivative(scene.calibrated(h*omega, True), True)
            error = abs(actual-scene.pull(ref, jac))
            results.append([error[scene.rows].sum(), error[16:64].sum()])
            with_flags = signed_scalar(h, sample, info, weights, old[-2], old[-1])
            delta = abs(with_flags[:74]-scene.pull(ref, jac))
            extended.append([delta[scene.rows].sum(), delta[16:64].sum(),
                             np.linalg.norm(with_flags[74:])])
            print("additional scalar flags, node, link, own eight and frame", label, width,
                  *extended[-1], np.linalg.norm(with_flags[:16]), flush=True)
            print(label, width, " ".join("%.10g" % x for x in results[-1]), flush=True)
        rate = np.array(raw_error[:-1])/np.array(raw_error[1:])
        need(np.all((rate>1.8)&(rate<2.3)), "on the independent old frequency observations")
        speeds = np.array(extended[:-1])/np.array(extended[1:])
        need(np.all((speeds > (3.5, 1.8, 1.8)) & (speeds < (4.5, 2.3, 2.3))),
             "all 82 rows, including eight independently varied scalar controls")
        print("old response errors for both fields", label, errors, flush=True)
        rate = np.array(errors[:-1])/np.array(errors[1:])
        need(np.all((rate > 3.8) & (rate < 4.2)), "the two individual responses from the old record")
        ratio = np.array(results[:-1])/np.array(results[1:])
        need(np.all(ratio > (3.5, 1.8)) and np.all(ratio < (4.5, 2.3)), "all 74 rows")


if __name__ == "__main__":
    main()
