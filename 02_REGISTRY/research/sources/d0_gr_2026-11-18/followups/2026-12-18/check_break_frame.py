"""Read a frame from the same signed half-shifts as the affine transport.

The first test keeps all six flags of each Bu9 call on the entire parity
code. Further calls only touch fresh flags. For the long word we contract
its zero-flag block and account for all other flags by orthogonality.
Angles are continuous extensions of shared golden slots, not fitted gates.
"""
import numpy as np


def need(ok, why):
    if not ok:
        raise ValueError(why)


def close(x, y, why):
    need(np.allclose(x, y, rtol=3e-11, atol=2e-13), why)


p = (np.sqrt(5)-1)/2
a = np.sqrt(p)
G = np.array([[a, -p], [p, a]])
theta = np.arcsin(p)
alpha = 14*theta
tau = np.tan(alpha)
cB = np.cos(alpha)**2
gain = p*a**3*cB**64
back = np.linalg.matrix_power(G.T, 14)
read = np.kron(np.kron(G.T, G.T), np.kron(G.T, G.T))
names = 1 << np.arange(4)
sigma = np.array([-1, -1, 1, -1])
n = np.arange(16)
parity = np.array([i.bit_count() % 2 for i in range(16)])
f = np.where((n == 0) | (n == 15), 1, -1)
signs = np.ones((4, 16))
signs[:, 15] = sigma
walsh = (-1)**parity[n[:, None] & n]
cross = np.array([0, 1, 1, 0])
ret = np.kron(back, back)


def prep(u, v):
    # Both selector bits initially zero. Order 00,01,10,11.
    return np.stack([s(u)*t(v) for s in (np.cos, np.sin)
                     for t in (np.cos, np.sin)], axis=-1)


def full(i, s, raw=False):
    # Column for each data address n, all selectors and both copies of
    # their first XOR. Toggling bit i also toggles the fifth (parity) bit.
    hold = prep(s, -f*s)
    go = prep(signs[i]*s, signs[i]*f*s)
    if raw:
        # Whole masks through powers of the actual gate, without trigonometry.
        def column(table):
            basis = np.broadcast_to(np.array([1., 0.]), (16, 2)).copy()
            for idx, r in enumerate((walsh@table).astype(int)):
                pulse = np.linalg.matrix_power(G, 4*r)
                reverse = walsh[idx] < 0
                basis[reverse] = basis[reverse, ::-1]
                basis = basis@pulse.T
                basis[reverse] = basis[reverse, ::-1]
            return basis
        def pair(x, y):
            return np.einsum("ni,nj->nij", column(x), column(y)).reshape(16, 4)
        hold = pair(np.ones(16), -f)
        go = pair(signs[i], signs[i]*f)
    out = np.zeros((16, 4, 4, 4, 16))
    for u in range(4):
        for v in range(4):
            j = n ^ ((1 << i)*cross[v])
            need(np.array_equal(parity[j], parity ^ cross[v]), "physical parity")
            out[j, 3*cross[u], u, v, n] += hold[:, u]*go[:, v]
    out = np.einsum("xu,yv,nduvi->ndxyi", ret, ret, out, optimize=True)
    M = out.reshape(-1, 16)
    close(M.T@M, np.eye(16), "six flags and both homogeneous codes")
    return out[:, 0, 0, 0]


def marked(i, s):
    # Batch of settings, with arbitrary leading dimensions. Retain only
    # the two scalar XOR classes in the second pair.
    hold = prep(s, -f*s)@(ret[0]*(1-cross))
    trans = prep(signs[i]*s, signs[i]*f*s)
    stay = hold*(trans@(ret[0]*(1-cross)))
    move = hold*(trans@(ret[0]*cross))
    return (stay[..., None, :]*np.eye(16)
            + move[..., None, :]*np.eye(16)[n ^ (1 << i)])


def transfer(s):
    # s has indices (batch, component, name slot). On a coherent name
    # the second half uses sign + for its own slot and - for the others.
    slots = (names[:, None] & names) != 0
    direction = np.stack([np.ones((4, 4)), 2*slots-1], axis=1)
    gates = s[:, :, :, None, None]*direction[None, None, :, :, :]
    y = np.broadcast_to(np.eye(16)[:, [0, 15]], (len(s), 4, 16, 2))
    for i in range(4):
        blocks = marked(i, gates[:, i].reshape(len(s), 8, 4, 1))
        for layer in blocks.transpose(1, 0, 2, 3, 4):
            y = layer@y
    need(np.max(abs(y[:, :, np.setdiff1d(n, np.r_[0, 15, names, 15 ^ names])]))
         < 1e-13, "no unexpected degree")
    # Read odd parity and the all-zero result of reversing the four
    # golden letters on the name. The fifth name bit stays at one.
    port = y*read[0, names][None, :, None, None]*parity[None, None, :, None]
    return port.transpose(0, 2, 1, 3), y


def parameters(e, h):
    z = h*e/2
    return np.arctan(z/(tau*(1+np.sqrt(1-z*z))))


def check_frame(e, h, state):
    s = parameters(e, h)
    eps = 1e-18
    steps = np.eye(16).reshape(16, 4, 4)
    z = np.concatenate([s[None], s+1j*eps*steps,
                        parameters(e+1j*eps*steps, h)])
    port, physical = transfer(z)
    F = np.stack([port[..., 0][:, names],
                  port[..., 1][:, 15 ^ names]*sigma[None, :, None]], axis=1)
    close(port[..., 1][:, names], 0, "no upper to lower")
    close(port[..., 0][:, 15 ^ names], 0, "no lower to upper")
    d = np.array([1-(1+r*tau*tau)*np.sin(s)**2 for r in (1, -1)])
    D = np.prod(d)**2
    coeff = gain*h*D
    close(F[0]/coeff, e, "same marked frame")
    t = tau*np.tan(s)
    de = 4*tau*(1-t*t)/(h*np.cos(s)**2*(1+t*t)**2)
    logD = -2*sum((1+r*tau*tau)*np.sin(2*s)/u for r, u in zip((1, -1), d))
    de, logD = (x.reshape(16, 1, 1) for x in (de, logD))
    close(F[1:17].imag/(eps*coeff), (de*steps+logD*e)[:, None], "slot columns")
    close(F[17:].imag/(eps*coeff), (steps+logD/de*e)[:, None], "frame columns")
    # Arbitrary coherent names and both vacua entangled with a spectator.
    work = np.einsum("mna,mab->mnb", physical[0], state)
    all_outputs = np.einsum("jm,mnb->jnb", read[:, names], work)
    close(np.linalg.norm(all_outputs), np.linalg.norm(work), "name erasure unitary")
    projected = all_outputs[0]*parity[:, None]
    close(projected[names]/coeff, e@state[:, 0], "coherent vacuum")
    close(projected[15 ^ names]/coeff, sigma[:, None]*(e@state[:, 1]), "dual vacuum")
    need(0 < np.linalg.norm(projected) < np.linalg.norm(work) < 1, "real failures")
    # If the address is still readable, the off-diagonal interference is lost.
    uncombined = work*parity[None, :, None]
    tagged = np.linalg.norm(uncombined)**2*(p*a**3)**2
    need(abs(tagged-np.linalg.norm(projected)**2) > 1.e-3*coeff**2,
         "retaining the name must matter")
    return np.array([1-D, np.max(abs(logD/de)), np.max(abs(logD))])


def main():
    for i in range(4):
        for table in (signs[i], signs[i]*f, -f):
            close(walsh@(walsh@table), 16*table, "four-bit CX masking")
        close(full(i, 64*theta, raw=True), full(i, 64*theta), "actual G,CX masks")
        for s in (64*theta, -64*theta, .073, -.12):
            close(full(i, s), marked(i, np.array([s])), "complete pulse")
    close(read[0, names], p*a**3, "label coefficient")
    rng = np.random.default_rng(83174)
    e = np.eye(4)+.16*rng.normal(size=(4, 4))
    state = rng.normal(size=(4, 2, 3))+1j*rng.normal(size=(4, 2, 3))
    state /= np.linalg.norm(state)
    print("p a^3 c_B^64 =", gain)
    previous = None
    for m in (128, 256, 512, 1024):
        err = check_frame(e, 1/m, state)
        close(err, check_frame(e, -1/m, state), "reversal with the same losses")
        need(min(err) > 0, "nonconstant attenuation")
        if previous is not None:
            close_enough = np.max(abs(previous/err-[4, 4, 2])) < .04
            need(close_enough, "attenuation orders")
        print(f"h=1/{m}, 1-D, max frame and angle log slopes", err)
        previous = err
    print("PASS both marked frames, erasure and all 16 directions")


if __name__ == "__main__":
    main()
