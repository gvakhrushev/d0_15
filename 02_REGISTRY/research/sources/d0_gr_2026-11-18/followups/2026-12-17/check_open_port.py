"""One controller, two independent switch banks, and a real finite open-port cycle.

No projectors of normalized conditional states are used as commands.  The
small fixtures test the transfer algebra, not the field compiler or admission.
"""
import numpy as np

p = (np.sqrt(5.)-1)/2
G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
z = 2.**-20


def need(test, what):
    if not test:
        raise AssertionError(what)


def near(a, b, what, tol=2.e-11):
    d = np.max(abs(np.asarray(a)-np.asarray(b)))
    need(d < tol, f"{what}: {d}")


def tape():
    # The same CX echo works for every tape. Character synthesis for all
    # digits as one control would be wasteful. Each bit controls only one group.
    X = np.array([[0., 1.], [1., 0.]])
    for bit in (0, 1):
        k = np.linalg.matrix_power(G, 2)
        cx = X if bit else np.eye(2)
        actual = cx @ k.T @ cx @ k
        near(actual, np.linalg.matrix_power(G, 4*bit), "one loaded digit")
    for width in range(1, 4):
        for addr in range(2**width):
            for w in range(2**width):
                for bit in (0, 1):
                    u = np.eye(2)
                    for mask in range(2**width):
                        s = 1-2*((mask & addr).bit_count() % 2)
                        x = X if (mask & w).bit_count() % 2 else np.eye(2)
                        t = X if bit else np.eye(2)
                        b = np.linalg.matrix_power(G, 2*s)
                        u = x @ t @ b.T @ t @ b @ x @ u
                    near(u, np.linalg.matrix_power(G, 4*bit*(2**width)*(addr == w)),
                         "controlled address echo")
    print("tape: CX echoes on all addresses up to three control bits")


def reader():
    rng = np.random.default_rng(295)
    for q in (.21, .45, .72):
        for scale in (0., .09):
            size = 5
            h = rng.normal(size=size-1)
            h = h/np.linalg.norm(h)
            a = np.zeros((size, size))
            a[0, 1:] = a[1:, 0] = scale*h
            effect = q*np.eye(size)+a
            lam, v = np.linalg.eigh(effect)
            k = np.vstack([(v*np.sqrt(1-lam))@v.T, (v*np.sqrt(lam))@v.T])
            W = np.linalg.qr(np.column_stack([k, rng.normal(size=k.shape)]))[0]
            W[:, :size] = k
            near(W.T@W, np.eye(len(W)), "orthogonal word")
            start = k.copy()
            start[size:] = 0
            start /= np.sqrt(1-q)
            for L in (1, 2, 8, 16):
                # Registers for the first click. Subsequent W*, W are
                # unconditional and do not change a used register's norm.
                wire = np.zeros((2*L+1, 2*size, size))
                wire[0] = start
                for j in range(L):
                    wire = W.T @ wire
                    wire[[0, 2*j+1], 0] = wire[[2*j+1, 0], 0]
                    wire = W @ wire
                    wire[[0, 2*j+2], size:] = wire[[2*j+2, 0], size:]
                out = wire.reshape(-1, size)
                near(out.T@out, start.T@start, "retained Gram")
                near(np.linalg.norm(wire[0, :, 0]), q**L, "empty amplitude")
                errs = wire[1:, :, 1:].reshape(-1, size-1)
                near(errs.T@errs, (1-q**(2*L))*(scale/(1-q))**2*np.outer(h, h),
                     "every marked input, all first-click records")
    print("reader: full Gram and two conditional errors on 24 examples")


def proj(v):
    return np.outer(v, v)


def term(g):
    return -np.log1p(-z*g)


def cycle(first, second, frozen=False, surplus=False):
    # One old input. W has two separate gates. B is an entire port
    # of rank two. Last active input is immediately followed by the archive.
    I = np.eye(4)
    w = [np.kron(np.linalg.matrix_power(G, i), np.eye(2)) for i in (first, second)]
    H = proj(I[:, 0])
    B = np.diag([1., 1., 0., 0.])
    C = np.kron(np.linalg.matrix_power(G, 2), np.linalg.matrix_power(G, 4))
    layers = w + [I, I, I, w[1].T, w[0].T, C]
    support = H
    cuts = [H]
    for u in w:
        support = u@support@u.T
        cuts.append(H if frozen else support)
    if surplus:
        cuts[-1] = I
    cuts.extend([B]+[np.zeros_like(I)]*4)
    length = len(layers)
    t = np.zeros((4*length,)*2)
    P = np.zeros_like(t)
    count = 0
    for j, u in enumerate(layers):
        k = (j+1) % length
        t[4*k:4*k+4, 4*j:4*j+4] = u
        P[4*j:4*j+4, 4*j:4*j+4] = cuts[j]
        if j < 2:
            count += np.linalg.norm(cuts[k]@u@(I-cuts[j]))**2
    leak = (np.eye(len(P))-P)@t@P
    price = np.sum(term(np.linalg.eigvalsh(leak.T@leak)))
    d = np.linalg.eigvalsh(t+t.T)
    q = 1-np.trace(B@support)
    if not frozen and not surplus:
        near(price, term(q)+2*term(1), "whole-port price", 1.e-18)
        near(count, 0, "early entries")
        # The cyclic journal starts at H, including its stop on return.
        transported = H.copy()
        steps, miss, crossings, gain = 0., 1., 0., 0.
        for j in range(16000):
            i = j % length
            k = (j+1) % length
            u = layers[i]
            steps += np.trace(transported)
            if i < 2:
                crossings += np.trace(cuts[k]@u@(I-cuts[i])@transported@(I-cuts[i])@u.T)
            gain += np.trace((I-cuts[k])@u@cuts[i]@transported@cuts[i]@u.T)
            evolved = u@transported@u.T
            transported = (I-cuts[k])@evolved@(I-cuts[k])
            if k:
                transported += cuts[k]@evolved@cuts[k]
            miss = np.trace(transported)
            if miss < 1.e-15:
                break
        near(steps, len(t), "stopped mean", 1.e-9)
        near(crossings, count, "observed early crossings", 1.e-10)
        near(gain, q+2, "whole journal")
    if surplus:
        near(count, 3, "extra active inputs")
        near(price, 4*term(1), "hidden compensation", 1.e-18)
    return price, d


def price_check():
    def rect(data):
        return data[0]-data[1]-data[2]+data[3]
    for frozen, surplus in ((False, False), (True, False), (False, True)):
        pairs = [cycle(i, j, frozen, surplus) for i in (1, -1) for j in (2, -2)]
        for _, spectrum in pairs:
            near(spectrum, pairs[0][1], "equal heat at every temperature")
        delta = rect([value for value, _ in pairs])
        if frozen or surplus:
            near(delta, 0, "no mixed response", 1.e-18)
        else:
            need(abs(delta) > z/10, "nonzero mixed response")
    print("clock: 12 full determinants, 4 stopped journals, fixed-cut and surplus controls")


if __name__ == "__main__":
    tape()
    reader()
    price_check()
