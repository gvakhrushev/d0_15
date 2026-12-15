"""One joint registration of the parity tag and NPS2 report, with no filtering.

Reference columns with different parity strings are orthogonal. Their norms
and passive overlaps suffice for both the density and RC3. Entropies in nats.
"""
import numpy as np

from check_marked_input import G, body, close, entropy, mul, need, p, power, tensor, v


d = 16
birth = tensor(G, G, G, G)
passive = birth[:, 0]
# WORK order e,r,t,c. Read c only at r=0, read t only at r=1.
labels = [2*r + (t if r else c) for _, r, t, c in np.ndindex(2, 2, 2, 2)]
rows = [np.flatnonzero(np.equal(labels, i)) for i in range(4)]


def references(k):
    """Compute parity into a zero bit. Keep the source and sign its first half."""
    need(k > 0 and k % 2 == 0, "even reference length")
    half = tensor(*([v]*(k//2)))
    signs = tensor(*([np.array([1., -1.])]*(k//2)))
    pair = np.outer(half, half)
    parity = np.outer(signs, signs)
    ref = np.stack([pair * signs[:, None] * (parity == s) for s in (1, -1)])
    ref = ref.reshape(2, -1)
    masses = (1 + p**(3*k)*np.array([1., -1.]))/2
    close(mul(ref, ref.T), np.diag(masses), "orthogonal parity columns")
    # Swapping equal-length halves negates every odd-parity summand.
    # The even sum is the full signed mean (p-p^2)^(k/2).
    odd = ref[1].reshape(pair.shape)
    need(np.array_equal(odd, -odd.T), "exact cancellation by exchange")
    overlaps = np.array([p**(3*k//2), 0.])
    close(mul(ref, pair.ravel()), overlaps, "passive reference contraction")
    weights = tensor(*([masses]*4))
    close(weights[0], ((1+p**(3*k))/2)**4, "clean fraction")
    return weights, tensor(*([overlaps]*4))


def clock(A):
    """Differentiate the actual forward and backward e rotations together."""
    U, q = body(A)
    U = tensor(U, np.eye(2))
    J = tensor(np.array([[0., -1.], [1., 0.]]), np.eye(8))
    derivative = mul(U, J) - mul(J, U)
    x, y = mul(A, v)
    dq = 2*p**3*x*y
    return mul(U, birth), mul(derivative, birth), q, dq


def returns(cols, weights, overlaps, mark=0):
    """Normalize each occupied joint leaf only inside its RC3 contraction."""
    tagged = np.arange(d) == mark
    out = []
    for flag in (tagged, ~tagged):
        h = 0.
        for idx in rows:
            branch = cols[idx][:, flag]
            mass = (branch**2).sum(axis=0) @ weights[flag]
            amplitude = passive[idx] @ branch @ overlaps[flag]
            if mass > 1.e-14:
                h += amplitude**2/mass
            else:
                close(amplitude, 0., "empty leaf")
        out.append(h)
    return np.array(out)


def check_return(data, k, weights, overlaps):
    cols, _, q, _ = data
    f = [p*(1-q), p**2*(1-q), q, 0.]
    raw = sum((passive[idx] @ cols[idx, 0])**2/m for idx, m in zip(rows, f) if m)
    # Scale before comparison so even a tiny passive overlap is tested.
    gain = p**(12*k)/weights[0]
    close(returns(cols, weights, overlaps)/gain, [raw, 0.], "sealed RC3")
    need(raw > 0., "occupied clean return")
    # Without Z the passive overlap of each parity column is its probability.
    need(returns(cols, weights, weights)[1] > 1.e-9, "unsealed complement returns")
    wrong = returns(cols, weights, overlaps, mark=1)/gain
    need(wrong[0] == 0. and wrong[1] > 0., "mislabelled clean return")


def prices(data, weights):
    """Return conditional entropies and negative angular slopes for both cuts."""
    cols, deriv, q, dq = data
    f = np.array([p*(1-q), p**2*(1-q), q, 0.])
    df = dq*np.array([-p, -p**2, 1., 0.])
    alpha = weights[0]
    joint = np.zeros((2, 4))
    values = np.zeros(2)
    slopes = np.zeros(2)
    for tag, mask in enumerate((slice(0, 1), slice(1, None))):
        w = weights[mask]
        for i, idx in enumerate(rows):
            # Each full leaf is a single pure vector on WORK x reference.
            # Tracing reference gives this unnormalized 4 by 4 block.
            B, D = cols[idx, mask], deriv[idx, mask]
            block = mul(B*w, B.T)
            change = mul(D*w, B.T)
            change += change.T.copy()
            mass = np.trace(block)
            joint[tag, i] = mass
            if tag == 0:
                close([mass, np.trace(change)], alpha*np.array([f[i], df[i]]),
                      "marked probability and slope")
            if mass < 1.e-14:
                need(tag == 0 and i == 3, "only clean 11 is empty")
                continue
            spec, axes = np.linalg.eigh(block)
            values += [entropy(spec), entropy([mass])]
            pos = spec > 1.e-13
            ds = np.diag(mul(axes.T, mul(change, axes)))
            slopes += [ds[pos] @ np.log(spec[pos]), np.trace(change)*np.log(mass)]
    close(joint.sum(axis=1), [alpha, 1-alpha], "no postselection")
    values -= [entropy(weights), entropy([alpha, 1-alpha])]
    # With ALL references kept, joint registration dephases a pure state.
    # Subtract the first bit to isolate the conditional registration price.
    close(values[1], entropy(joint.ravel()) - entropy([alpha, 1-alpha]),
          "full pure reference gives H(report | tag)")
    close(joint.sum(), 1., "full joint law")
    return values, slopes, joint


def check(A):
    data = clock(A)
    _, deriv, q, dq = data
    f = np.array([p*(1-q), p**2*(1-q), q, 0.])
    df = dq*np.array([-p, -p**2, 1.])
    uniform = np.full(d, 1/d)
    base, slope, joint = prices(data, uniform)
    close(joint, np.stack([f, 4-f])/d, "uniform input law")
    close(base[0], sum(entropy([x, 1-x]) for x in f)/d, "traced-reference limit")
    for N, s in zip((1, 4), slope):
        close(s, df @ np.log(f[:3]/(N-f[:3]))/d, "limit negative slope")
    M = np.linalg.norm(deriv, 2)
    for k in (2, 4, 8, 10):
        weights, overlaps = references(k)
        check_return(data, k, weights, overlaps)
        values, slopes, table = prices(data, weights)
        # Each WORK input has law (1-b) I/2 + b |v><v|. The CX head
        # bias is the product of two biases. At r=1 the tail sees G^t.
        b = p**(3*k)
        eta = (1+b)**4-1
        head = .5 + b*b*(q-.5)
        output = np.array([(1-head)*(1+b*p**3), (1-head)*(1-b*p**3),
                           head*(1+b), head*(1-b)])/2
        alpha = ((1+b)/2)**4
        close(table, np.stack([alpha*f, output-alpha*f]), "finite joint law")
        doutput = b*b*dq*np.array([-1-b*p**3, -1+b*p**3, 1+b, 1-b])/2
        dclean = alpha*np.append(df, 0.)
        analytic = dclean[:3] @ np.log(f[:3]) + (doutput-dclean) @ np.log(table[1])
        close(slopes[1], analytic, "exact finite full-reference response")
        full = entropy(table.ravel())
        close(full, entropy([alpha, 1-alpha])+values[1], "full reference increase")
        need(np.max(abs(d*weights-1)) <= eta+1.e-14 < 1, "relative mass bound")
        need(np.max(abs(table.sum(axis=0)-.25)) <= eta/4, "finite reference law")
        # On each complementary block (1-eta)D_inf <= D_k <= (1+eta)D_inf.
        # Log monotonicity bounds the log change by L0 and |log(d D_k)| by L.
        # The same holds for the scalar masses with d replaced by d/4.
        L0 = -np.log1p(-eta)
        L = L0 - np.log1p(-max(f))
        error = eta*(np.log(4)/d + L + L0 - np.log1p(-1/d))
        hprime = abs(df @ np.log(f[:3]))
        # Pinching contracts trace norm. The dirty derivative changes by at
        # most 2 M eta, while its uniform value has trace norm at most 2 M/d.
        response = eta*hprime/d + 2*M*(eta*L + L0/d)
        need(np.max(abs(values-base)) <= error, "entropy bound")
        need(np.max(abs(slopes-slope)) <= response, "angular response bound")
        if k == 10:
            need(np.min(slope/dq) > response/abs(dq), "both finite slopes positive in q")
        if k == 4:
            h = 1.e-5
            c, s = np.cos(h), np.sin(h)
            rot = np.array([[c, -s], [s, c]])
            minus, plus = clock(mul(rot.T, A)), clock(mul(rot, A))
            close((plus[2]-minus[2])/(2*h), dq, "direct NPS2 q derivative")
            actual = (prices(minus, weights)[0]-prices(plus, weights)[0])/(2*h)
            close(actual, slopes, "finite reference derivatives", 1.e-9)


if __name__ == "__main__":
    for n in (3, 4, 8, 9):
        check(power(G, n))
    print("Sealed 4-bit word, k=2,4,8,10. Full and traced reference, "
          "finite response bounds and RC3 controls. GR_closed=false")
