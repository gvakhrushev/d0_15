"""All 48 oriented cells at one base point, independent quadratic gate readings.
Use residual coordinates for the solves. One array entry per working address.
"""
import numpy as np
from check_affine_source import fixture, decode, odds, ordered, eye, eta, p, z, need

m, h, M = 48, .0625, 2**24
# Batch of equal stencils at 16 independent base points. The adjoints and
# tag equation are solved on the invariant diagonal, reporting one block.
copies = 16
alpha, tau = 2.**-6, 1/(copies*m)**2
lam = (z*alpha/(1-z/2)/M)**2


def data(point, slopes=None):
    if slopes is None:
        _, slopes = fixture()
    inputs, expected = [], []
    for sign in (-1, 1):
        for A in range(2):
            for idx, (i, j) in enumerate(ordered):
                d = sign*h
                e, _, _, Y = decode(point)
                parts = [e, eye[:, i], eye[:, j], Y[A, idx], d]
                actual = []
                for off, axis in [(0*eye[i], i), (eye[i], j),
                                  (eye[j], i), (0*eye[j], j)]:
                    a = point + d*(off @ slopes)
                    b = a + d*slopes[axis]
                    ea, _, pa, _ = decode(a)
                    eb, _, pb, _ = decode(b)
                    V = d*decode((a+b)/2)[1][A, axis]
                    l, r = ea[:, axis], eb[:, axis]
                    parts.extend([V, l, r, pa[A], pb[A]])
                    B = odds(pb[A])/odds(pa[A])*np.linalg.solve(eye-V/2, eye+V/2)
                    G = np.eye(5)
                    G[:4, :4], G[:4, 4] = B, d*(l+B@r)/2
                    actual.append(G)
                inputs.append(parts)
                a, b, c, f = actual
                loop = a@b@np.linalg.inv(c)@np.linalg.inv(f)
                D = loop - np.linalg.inv(loop)
                E = e.copy()
                E[:, i] = D[:4, :4] @ (eta@np.linalg.inv(e).T[:, j])
                expected.append(np.linalg.det(E) + Y[A, idx]@D[:4, 4])
    return [np.stack(s, axis=-1) for s in zip(*inputs)], np.array(expected)


# Store u as an independent coordinate. Every operation below is checked by
# a quadratic form in the actual readings, including the free local anchor.
def circuit(inputs, u=None):
    nodes, free = [], []

    class Gate:
        def __init__(self, value, parents=(), factor=0.):
            self.x, self.dep, self.factor = value, parents, factor
            self.grad = np.zeros(m)
            nodes.append(self)

        def __add__(x, y):
            if not isinstance(y, Gate):
                return x if y == 0 else x + constant(y)
            b = err()/a.x
            return Gate(x.x+y.x+b, [(x, 1), (y, 1), (a, -b/a.x)], 1/a.x)

        __radd__ = __add__

        def __neg__(x):
            return x*(-1.)

        def __sub__(x, y):
            return x + (-y)

        def __mul__(x, y):
            if not isinstance(y, Gate):
                if isinstance(y, np.ndarray):
                    return y*x
                b = err()/a.x
                return Gate(x.x*y+b, [(x, y), (a, -b/a.x)], 1/a.x)
            b = (x.x*y.x+err())/a.x
            return Gate(b, [(x, y.x/a.x), (y, x.x/a.x), (a, -b/a.x)], 1/a.x)

        __rmul__ = __mul__

        def __truediv__(x, y):
            b = (a.x*x.x+err())/y.x
            return Gate(b, [(x, a.x/y.x), (a, x.x/y.x), (y, -b/y.x)], 1/y.x)

    def err():
        return u[len(nodes)] if u is not None else 0.

    a = Gate(np.sqrt(1+err())*np.ones(m))
    a.factor = .5/a.x

    def constant(c):
        return a*float(c)

    def read(x):
        items = []
        for v in x.reshape(-1, m):
            t = Gate(v.copy())
            free.append(t)
            items.append(t)
        return np.array(items).reshape(x.shape[:-1]) if x.ndim > 1 else items[0]

    raw = [read(x) for x in inputs]
    I = np.vectorize(constant, otypes=[object])(eye)

    def inverse(A):
        # A is in the open cell with all leading principal minors nonzero.
        T = np.column_stack((A, I))
        det = a
        for r in range(4):
            q = T[r, r]
            det = det*q
            T[r] = T[r]/q
            for b in range(4):
                if b != r:
                    T[b] = T[b] - T[r]*T[b, r]
        return T[:, 4:], det

    def length(x):
        c = constant(np.sqrt(p))
        y = (c+x)/(c-x)
        return y*y

    e, i, j, y, d = raw[:5]
    dual, det = inverse(e)
    v = eta @ dual.T @ j

    def edge(first):
        V, left, right, u0, u1 = raw[first:first+5]
        U = inverse(I-V*.5)[0] @ (I+V*.5)
        B = U*(length(u1)/length(u0))
        return B, (left+B@right)*d*.5

    def after(a, b):
        return a[0]@b[0], a[1]+a[0]@b[1]

    def reverse(A):
        B = inverse(A[0])[0]
        return B, -(B@A[1])

    ab, bc, dc, ad = [edge(n) for n in (5, 10, 15, 20)]
    g = after(after(ab, bc), reverse(after(ad, dc)))
    back = reverse(g)
    w = det*(i @ dual @ (g[0]-back[0]) @ v) + y @ (g[1]-back[1])
    val = 1+a.x*w.x

    def backward(seed):
        w.grad += a.x*seed
        a.grad += w.x*seed
        for t in reversed(nodes):
            for b, c in t.dep:
                b.grad += t.grad*c
        return np.array([t.grad for t in free]), np.array([t.factor*t.grad for t in nodes])

    return val, backward, np.array([t.x for t in nodes])


def tag(v):
    # Solve s v² / (1 - lam*tau*s²*v²) = constant, sum s = m.
    d = 1/np.mean(v**-2)
    for _ in range(5):
        s = 2*d/(v*v + np.sqrt(v**4+4*lam*tau*v*v*d*d))
        d /= s.mean()
    need(abs(s.mean()-1) < 1.e-12, "tag normalization")
    return s


def solve(point):
    inputs, w = data(point)
    v, _, vals = circuit(inputs)
    need(np.max(abs(v-1-w)) < 4.e-14, "direct loop")
    u = np.zeros_like(vals)  # slots of free leaves are unused (zero)
    for it in range(11):
        v, backward, vals = circuit(inputs, u)
        s = tag(v)
        den = 1-lam*tau*(s*v)**2
        field, B = backward(s*s*v/den)
        rows = s*v*v/den
        if it < 10:
            u = -2*tau*B/(1+np.sqrt(1+4*lam*tau**2*B*B))
    res = np.sum(abs(u/(tau*(1-lam*u*u))+B))
    need(res < 2.e-10 and np.max(abs(rows-rows.mean())) < 1.e-12, "free rows")
    mass = copies*np.sum(vals**2)/M
    need(mass < .9, "norm slack")
    # Stencil inputs are perturbed separately. Neighbour identification
    # across different stencil positions is not imposed by this unit test.
    rng = np.random.default_rng(952)
    err = 0.
    for _ in range(3):
        du = rng.normal(size=u.shape)
        dx = [rng.normal(size=x.shape) for x in inputs]
        ds = rng.normal(size=m)
        ds -= ds.mean()
        dot = 1.e-20j
        z1 = [x+dot*y for x, y in zip(inputs, dx)]
        shifted, _, _ = circuit(z1, u+dot*du)
        q = (s+dot*ds)*shifted
        observed = np.sum(-np.log1p(-lam*tau*q*q)/(2*lam*tau)).imag/dot.imag
        pred = np.sum(field*np.vstack([x.reshape(-1, m) for x in dx])) + np.sum(B*du) + rows@ds
        err = max(err, abs(observed-pred))
    need(err < 1.e-9, "all independent coordinate pullbacks")
    need(np.max(abs(s-1)) > 1.e-5, "free tag is genuinely nonuniform")
    print("48 addresses, %d calibration rows, tag range %.7f..%.7f" %
          (u.size-field.size, min(s), max(s)))
    print("vertical l1 %.2g, adjoint error %.2g, norm mass %.5f" % (res, err, mass))


def both_signs():
    # Flat frame and trivial links. A time-dependent scalar has positive
    # energy. The D part of every real loop vanishes, but not its translation.
    point = np.zeros(162)
    point[:16] = eye.ravel()
    slopes = np.zeros((4, 162))
    slopes[0, 64] = np.sqrt(p)/4
    inputs, w = data(point, slopes)
    v, backward, vals = circuit(inputs)
    need(np.max(abs(w)) < 1.e-14 and np.max(abs(v-1)) < 1.e-14, "flat W")
    # At u=0 every check has zero slope. Both work names share the SAME
    # output wire. Their indicators are independent subject to one sum.
    pair = np.array([v, 2-v])
    rate = pair**2/(1-lam*pair**2/(2*m)**2)
    need(np.ptp(rate) < 1.e-13, "all indicator directions")
    c = rate/pair
    raw, internal = backward(c[0]-c[1])
    need(np.max(abs(raw)) + np.max(abs(internal)) < 1.e-12, "balanced detector")
    # Retain exactly one orientation as a control.
    raw1, _ = circuit(inputs)[1](v/(1-lam*tau*v**2))
    y_signal = np.max(abs(raw1[24:28]))  # e=16, i=4, j=4, then Y
    need(y_signal > 1.e-4, "missing orientation response")
    print("balanced reference: flat false zero, target T00 = 1.5, "
          "single orientation Y signal %.6g" % y_signal)


if __name__ == "__main__":
    solve(fixture()[0])
    both_signs()
