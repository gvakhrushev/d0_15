"""Measured RC1 moments for the equal-length A67 terminal branches.

One copy per untouched input column. U is a full real logical block,
not an atomic native synthesis. All three children keep the entire bank.
"""
import numpy as np

from check_common_reader import CX, G, Z, close, mul, need, p, power, proj, tensor, v


def birth(dim):
    return tensor(np.eye(dim), v[:, None])


I = np.eye(8)
labels = (0, 0, 1, 2)  # r,t = 00 or 01, 10, 11
sectors = [np.diag(np.tile(np.equal(labels, i), 2).astype(float)) for i in range(3)]
router = np.vstack(sectors)
helper = birth(24)
cx = tensor(np.eye(12), CX)  # tail controls the new helper, separately per child
born = tensor(v, v, v)
P = tensor(np.eye(4), proj(G[:, 1]))             # tail detail
Q = tensor(np.eye(2), proj(G[:, 1]), proj(v))   # head detail
L = 5  # U, router, helper birth, first CX, closing CX


def recovered(k):
    """Actual NPS2 bank followed by a common block-diagonal sector recovery."""
    A = power(G, k)
    encode = mul(CX, mul(tensor(np.eye(2), G), CX))
    U = mul(tensor(mul(A.T, Z), encode),
            mul(tensor(CX, np.eye(2)), tensor(A, np.eye(4))))
    q = p**2+p**3*mul(A, v)[1]**2
    state = mul(U, born)
    for sector, mass in zip(sectors[:2], (1-q, q)):
        x, y = mul(sector, state), mul(sector, born)
        close(x@x, mass, "AD1")
        axis = x/np.sqrt(mass)-y/np.linalg.norm(y)
        U = mul(I-2*proj(axis)/(axis@axis), U)
    close(mul(U.T, U), I, "full completion")
    return U, q


def measured(U, q):
    # Stages 0..7 before each operation. Compute the whole RC1 incidence
    # backwards from the actual leaf, with no projection onto reached labels.
    refs = [birth(1), birth(2), birth(4), I, router, helper, np.eye(48)]
    calls = [*refs[:3], U, router, helper, cx]
    sizes = [1, 2, 4, 8, 8, 24, 48, 48]
    starts = np.cumsum([0]+sizes)
    rows = [slice(a, b) for a, b in zip(starts, starts[1:])]
    T = np.zeros((starts[-1], starts[-1]))
    B = np.eye(48)
    for i in range(7, 0, -1):
        J = refs[i-1]
        T[rows[i], rows[i-1]] = calls[i-1]
        defect = np.eye(sizes[i])-mul(J, J.T)
        T[rows[i], rows[-1]] = mul(mul(defect, B.T), cx)
        B = mul(B, J)
    T[rows[0], rows[-1]] = mul(B.T, cx)
    close(mul(T.T, T), np.eye(143), "RC1 all stages")

    # RC3 uses the reached space within each leaf after the actual last CX.
    x = np.ones(1)
    for op in calls+[cx]:
        x = mul(op, x)
    leaves = x.reshape(3, 16)
    close((leaves**2).sum(axis=1), [1-q, q, 0.], "all labels, invalid included")
    passive = B.reshape(3, 16)
    h = sum((y@w)**2/(y@y) for y, w in zip(leaves[:2], passive[:2]))
    close(h, p+p**3, "RC3 saturation")
    return T


def serial(U):
    # Independent reduced construction. Four full-width delay edges after
    # U include the wrap. Each detail returns to its own birth slot.
    T = np.zeros((47, 47))
    T[1:3, :1] = birth(1)
    T[3:7, 1:3] = birth(2)
    T[7:15, 3:7] = birth(4)
    T[15:23, 7:15] = U
    T[23:, 15:39] = np.eye(24)
    T[0, 39:] = born
    T[1:3, 39:] = tensor(proj(G[:, 1]), v, v)
    T[3:7, 39:] = tensor(np.eye(2), proj(G[:, 1]), v)
    T[7:15, 39:] = P
    close(mul(T.T, T), np.eye(47), "serial unitary")
    return T


def split():
    # An explicit change of coordinates on the complete stage space.
    # A router defect visits three layers, a helper defect visits two.
    missing = np.eye(24)[:, np.all(router == 0., axis=1)]
    extra = tensor(np.eye(24), G[:, 1:2])
    frame = np.zeros((143, 143))
    frame[:23, :23] = np.eye(23)
    frame[23:47, 23:31] = router
    frame[23:47, 47:63] = missing
    for i, step in enumerate((np.eye(48), cx)):
        layer = frame[47+48*i:95+48*i]
        layer[:, 31+8*i:39+8*i] = mul(step, mul(helper, router))
        layer[:, 63+16*i:79+16*i] = mul(step, mul(helper, missing))
        layer[:, 95+24*i:119+24*i] = mul(step, extra)
    close(mul(frame.T, frame), np.eye(143), "complete orthogonal splitting")
    return frame


def moments(T):
    values = []
    power_n = np.eye(len(T))
    for _ in range(3*L):
        power_n = mul(T, power_n)
        values.append(np.trace(power_n))
    return np.array(values)


def check(U, q, frame):
    full, reduced = measured(U, q), serial(U)
    model = np.zeros_like(full)
    model[:47, :47] = reduced
    model[47:95, 47:95] = np.roll(np.eye(48), 16, axis=0)
    model[95:, 95:] = np.roll(np.eye(48), 24, axis=0)
    close(mul(full, frame), mul(frame, model), "RC1 serial plus defect cycles")

    raw = moments(full)
    orders = np.arange(1, len(raw)+1)
    fixed = 48*(orders % 3 == 0)+48*(orders % 2 == 0)
    close(raw-fixed, moments(reduced), "all moments including multiple wraps")
    close(raw[:L-1], fixed[:L-1], "early heat from fixed cycles only")
    leading = np.array([L*np.trace(mul(P, U)), (L+1)*np.trace(mul(Q, U))])
    close(raw[L-1:L+1]-fixed[L-1:L+1], leading, "first two variable harmonics")
    close(fixed[L-1:L+1], [0, 96], "keep both constant terms at order six")
    return leading


def main():
    close(mul(router.T, router), I, "exhaustive measured split")
    frame = split()
    results = []
    for k in (8, 9):
        U, q = recovered(k)
        leading = check(U, q, frame)
        results.append(leading)
        # Same prepared column and saturated J, opposite first harmonic.
        # A hypothesis on the unused completion is essential.
        other = mul(U, I-2*P)
        close(mul(other, born), mul(U, born), "same output on the common input")
        close(check(other, q, frame), leading*[-1., 1.], "hidden completion")
        need(abs(leading[0]) > 1., "nonzero leading contrast at fixed q")
    need(min(abs(results[0]-results[1])) > .1, "both moments vary")
    print("RC1 measured split, saturated RC3 and two heat harmonics OK. GR_closed=false")


if __name__ == "__main__":
    main()
