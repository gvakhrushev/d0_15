"""Common attenuation on noncommuting stationary paths. Finite checks only."""
from itertools import product
import math

import numpy as np


def require(ok, label):
    if not ok:
        raise ArithmeticError(label)


def close(a, b, name, tol=2.e-10):
    e = np.max(np.abs(np.asarray(a)-np.asarray(b)))
    require(e < tol, f"{name}: {e}")


def turn(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s], [s, c]])


def data(L, a, high, z):
    b = math.atan(1/((1-z)*math.tan(a)))
    r = 2
    eye = np.eye(2*r)
    first = eye[:, :r]
    f = eye
    cuts = [first @ first.T]
    diagonal = []
    for j in range(L):
        v = turn(0.74*j+0.24)
        ang = np.array([b if j in high else a, a])
        c, s = [(v*op(ang)) @ v.T for op in [np.cos, np.sin]]
        f = f @ np.block([[c, -s], [s, c]])
        diagonal.append((np.linalg.inv(s), np.linalg.solve(s, c)))
        cuts.append(f[:, :r] @ f[:, :r].T)
    k = math.tan(a)/(1+(1-z)*math.tan(a)**2)
    t0 = k*np.kron(turn(math.pi/2), np.eye(r))
    for p, q in zip(cuts, cuts[1:]):
        loss = (p-q) @ (p-q)
        current = (q @ p-p @ q) @ np.linalg.inv(eye-z*loss)
        close(current, t0, "same current")
    return first, f[:, :r], cuts[1:-1], diagonal


def channel(x, y, cuts, t):
    acc = x
    for p in cuts:
        acc = (t*np.eye(len(p))+(1-t)*p) @ acc
    return y.T @ acc


def jacobi(diagonal, t):
    n, d = len(diagonal), len(diagonal[0][0])
    out = np.zeros((n*d, n*d))
    for i, (u, v) in enumerate(diagonal):
        idx = slice(i*d, (i+1)*d)
        out[idx, idx] += v
        if i:
            pre = slice((i-1)*d, i*d)
            out[pre, pre] += t*v
            out[idx, pre] = out[pre, idx] = -math.sqrt(t)*u
    close(out, out.T, "self-adjoint recurrence")
    return out


def singular(a):
    return np.linalg.svd(a, compute_uv=False)[-1]


def paid_record(x, y, cuts, z):
    # P_i-controlled shifts are on the incoming side of the next command.
    # The true return inverts all of them, before the fixed closing shift.
    size = 1 << (len(cuts)+1).bit_length()
    label = np.eye(size)
    roll = label.copy()
    roll[:-1, :-1] = np.roll(roll[:-1, :-1], 1, axis=0)
    mats = [x@x.T, *cuts, y@y.T]
    lifts = [np.kron(label, p) for p in mats]
    width = len(x)*size
    whole = np.eye(width)
    stream = np.kron(label[:, :1], x)
    base = paid = 0.
    for j, (p, q) in enumerate(zip(mats, mats[1:])):
        k = np.eye(len(x))-p
        step = np.kron(label, p)+np.kron(roll, k) if j else np.eye(width)
        whole = step @ whole
        di = p @ (np.eye(len(x))-q) @ p
        old, new = lifts[j], lifts[j+1]
        full = old @ step.T @ (np.eye(width)-new) @ step @ old
        close(full, np.kron(label, di), "every charged setting")
        base -= np.log1p(-z*np.linalg.eigvalsh(di)).sum()
        chol = np.linalg.cholesky(np.eye(width)-z*full)
        paid -= 2*np.log(np.diag(chol)).sum()
    close(paid, size*base, "charged price")
    close(whole.T@whole, np.eye(width), "unchanged monodromy on real inverse")
    idle = np.kron(label[:, -1:], x)
    close(whole @ idle, idle, "idle address preserves direct word")
    blocked = (lifts[-1] @ whole @ stream).reshape(size, len(x), -1)
    terminals = y.T @ blocked
    for t in (0., .23, .6, 1.):
        late = np.einsum("k,kab->ab", t**np.arange(size), terminals)
        close(late, channel(x, y, cuts, t), "paid shifts on the same inputs")
    # Erasure test of every adjacent pair in coherent superposition.
    p = cuts[0]
    mismatch = cuts[-1]
    require(np.linalg.norm(p-mismatch)>1.e-4, "distinct controls")
    for other in (p, mismatch):
        port = np.block([[p, 0*p], [0*p, other]])
        b = (math.sqrt(5.)-1)/2
        g = np.kron([[math.sqrt(b), -b], [b, math.sqrt(b)]], np.eye(len(x)))
        close((g.T @ port @ g)[len(x):, :len(x)], b*math.sqrt(b)*(other-p), "shared label")


def check_case(L, a, high, z, bad):
    x, y, cuts, diag = data(L, a, high, z)
    eye = np.eye(len(x))
    v = x
    for p in cuts:
        v = (eye-p) @ v
    require(singular(y.T @ v)>1.e-9, "all refusals")
    if len(high) >= 2:
        i, j = sorted(high)[:2]
        m, n = diag[i][1], diag[j][1]
        require(np.linalg.norm(m@n-n@m)>.01, "genuinely mixed high axes")
    paid_record(x, y, cuts, z)
    def read(t):
        return channel(x, y, cuts, t)
    def lowest(t):
        return np.linalg.eigvalsh(jacobi(diag, t))[0]
    require(lowest(0)>0 and singular(read(0))>1.e-10, "first endpoint")
    margin = singular(read(1))
    require(margin>.02, "last endpoint")
    # Only the number of rejected contacts is stored, without dephasing.
    record = np.zeros((L, *x.shape))
    record[0] = x
    for p in cuts:
        record = p @ record + (eye-p) @ np.roll(record, 1, axis=0)
    close(np.einsum("kia,kib->ab", record, record), np.eye(2), "counter isometry")
    coeffs = y.T @ record
    close(coeffs[-1], y.T @ v, "highest count")
    for t in np.linspace(0., 1., 21):
        close(np.einsum("k,kab->ab", t**np.arange(L), coeffs), read(t), "postponed query")
    if bad:
        require(lowest(1)<0, "conjugate point")
        lo, hi = 0., 1.
        for _ in range(64):
            t = (lo+hi)/2
            if lowest(t)>0:
                lo = t
            else:
                hi = t
        close(singular(read(hi)), 0, "lost old direction")
        if not high:
            # Two identical winding planes lose rank together. The determinant
            # is positive on both sides of the root.
            require(np.linalg.det(read(0))>0 and np.linalg.det(read(1))>0,
                    "endpoint determinants miss the multiple root")
    else:
        require(lowest(1)>0, "positive short chain")
        for subset in product([0, 1], repeat=L-1):
            m = x
            for p, use in zip(cuts, subset):
                if use:
                    m = p @ m
            require(singular(y.T @ m)>=margin-2.e-12, "all patterns")
    # Logarithmic number of real settings, sin(theta_max)<1.
    end = math.atanh(1-margin/(2*(L-1)))
    nodes = np.linspace(0., end, 1+math.ceil(2*end/margin))
    minimum = min(singular(read(np.tanh(u))) for u in nodes)
    if bad:
        require(minimum <= margin/4+1.e-10, "grid detects a zero")
    else:
        require(minimum >= margin-1.e-10, "grid accepts the short branch")


def price_angle(L, a):
    z = 2.**-20
    return -L * np.log1p(-z*math.sin(a)**2)


def controls():
    # A stationary transparent intermediate projector can remove the entire source.
    for q in (.27, .64):
        h = np.array([[1.], [0.]])
        y = np.array([[math.sqrt(1-q)], [math.sqrt(q)]])
        for t in (0., .4, 1.):
            close(channel(h, y, [np.eye(2)], t), math.sqrt(1-q), "trivial kernel")
        close(y.T @ (np.eye(2)-np.eye(2)) @ h, 0., "missing refusal branch")
        def cost(x, winding):
            return price_angle(7, (math.asin(math.sqrt(x))-winding*math.pi)/7)
        for winding in (0, 1):
            derivative = (cost(q+1.e-5, winding)-cost(q-1.e-5, winding))/2.e-5
            require((1-2*winding)*derivative>0, "opposite signs")
    # Even exact agreement on all basis vectors with nonzero norms can
    # miss a dark superposition.
    a = np.array([[.5, .5], [.5, .5]])
    require(np.min(np.linalg.norm(a, axis=0))>0 and singular(a)<1.e-15,
            "common test requires superpositions")


def main():
    for z in (2.**-20, .31):
        check_case(6, .14, set(), z, False)
        check_case(7, (math.pi-.72)/7, set(), z, True)
        check_case(6, .16, {1, 3}, z, True)
        check_case(8, .20, {0, 1, 5}, z, True)
        check_case(5, .19, {4}, z, True)
        if z==.31:
            # The endpoint at .23 lies outside the chosen .02 uniform window.
            a,b,c,d = data(8, .23, {0,1,5}, z)
            require(.011<singular(b.T @ a)<.012, 'separate near-degenerate window')
            require(np.linalg.eigvalsh(jacobi(d,1.))[0]<0, 'degenerate window detected')
    controls()
    print("OK common attenuation, Jacobi matrix, all-refusal branch, delayed counter and sign controls")


if __name__ == "__main__":
    main()
