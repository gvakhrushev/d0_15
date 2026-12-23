"""A missing letter and an actual old root event at the first return.

Uses the unchanged occupied arrays of previous_letter. Exact masses in Z[p]
are independent of floating matrix products. No 65536 by 65536 dense matrix.
"""
from itertools import product

import numpy as np

from late import close, need, ones


def exact_degree(shared, switched, add, scale, power, mul):
    def law(mask, m):
        return add((0, 0), *(scale(1, power(m+ones(int(j)))) for j in np.flatnonzero(mask)))

    ids = []
    for row, wrong in zip(shared, switched):
        d = law(row, 8)
        ids.append(d)
        for a in (0, 1):
            loss = law(wrong[a], 8)
            need(loss == mul(d, power(2-a)), "error = opposite-letter mass times ambiguity")
            # β/ν − 1 = loss²/p³ = (π[!a]/π[a]) d².
            need(mul(mul(loss, loss), power(-3)) == mul(mul(d, d), power(1-2*a)),
                 "exact excess on a single old name")
    return ids


def normal(probe, out, count):
    old, width = probe.old, probe.width
    k = old//2
    p = probe.p
    pi = np.array([p, p*p])
    v = np.sqrt(pi)
    frame = np.array([v, [-p, np.sqrt(p)]]).T
    ids = np.arange(len(out))
    pre = np.argsort(out)
    need(np.array_equal(out[pre], ids) and np.array_equal(out//(width*2), ids//(width*2)),
         "all and only the prefixes in these rows")
    origin = (pre//width & 1).reshape(k, width, 2)
    shared = origin[:, :, 0] != origin[:, :, 1]
    need(int(shared.sum()) == count, "one flip per shared pair")
    b = np.arange(width)//(width//2)
    expect = np.where(shared[..., None], np.arange(2), b[None, :, None])
    need(np.array_equal(expect, origin), "actual inverse on each hidden completion")
    switched = (ids//width != out//width).reshape(k, 2, width)
    rho = probe.cond[0].reshape(-1, 2).sum(axis=1)
    law = np.outer(pi, rho).ravel()
    d = (shared*law).sum(axis=1)
    # Build states directly from the signed arrivals, at visible word t,
    # hidden letter c', input a. No use of the proposed decomposition.
    raw = np.sqrt(probe.cond.ravel()[pre]).reshape(k, width, 2)
    cols = raw[..., None]*np.eye(2)[origin]
    root = np.sqrt(law)
    f = shared * root
    g = (~shared)[..., None] * np.eye(2)[b] * np.tile(np.sqrt(rho), 2)[:, None]
    close(cols, f[..., None, None]*np.eye(2) + g[:, :, None, :]*v[None, None, :, None],
          "two hidden components")
    close(np.sum(f*f, axis=1), d, "hidden weight")
    close(np.sum(g*g, axis=1), (1-d)[:, None], "two equal remainders")
    close(np.einsum("it,ita->ia", f, g), 0, "disjoint supports")
    cross = np.einsum("itha,itjb->ihjab", cols, cols)
    D = d[:, None, None, None, None]
    eye = np.eye(2)
    close(cross, D*np.einsum("ha,jb->hjab", eye, eye)
          + (1-D)*np.einsum("h,j,ab->hjab", v, v, eye), "all four hidden matrix units")
    modes = np.einsum("itha,hu,ax->itux", cols, frame, frame)
    for j in (0, 1):
        close(np.einsum("ita,itb->iab", modes[:, :, 1], modes[:, :, j]),
              d[:, None, None]*np.outer(eye[1], eye[j]), "the old comparison algebra")
    # Send one ordinary letter per prefix, two where possible.
    ok = ~shared.any(axis=1)
    send = (ids//width % 2 == 0) | ok[ids//(2*width)]
    read = (out//width & 1)*ok[out//(2*width)]
    need(np.array_equal((ids//width)[send], (2*(out//(2*width))+read)[send]), "classical code")
    need(int(send.sum()) == width*(k+int(ok.sum())), "matching lower bound")
    return d, shared, switched, cols


def previous_root(probe, cols, switches, d):
    # This is row 1 of P_old R g after both passes and a real last handoff.
    root = np.asarray((probe.old_map @ probe.lift)[[1], :].toarray()).ravel()
    close(root, np.sqrt(probe.nu), "retained old B root, previous g included once")
    close(root @ root, 1, "unit click on the undivided input")
    signed = root.reshape(-1, 2)
    whole = np.einsum("ia,itha->ith", signed, cols)
    pi = np.array([probe.p, probe.p**2])
    v = np.sqrt(pi)
    target = np.einsum("ith,h->it", whole, v)
    close(whole, target[..., None]*v, "the hidden letter factors on this input")
    close(np.sum(target**2), 1, "visible projector has norm one")
    # Click of |target><target| on every signed OLD address, without
    # marking the new names, before the second V.
    hidden = np.einsum("it,itha->iha", target, cols)
    hit = np.sum(hidden**2, axis=1)
    r = np.sum(switches*probe.cond.reshape(-1, 2, probe.width), axis=2)
    close(r, d[:, None]*pi[::-1], "actual wrong output law")
    base = signed**2
    close((hit-base)/base, r*r/np.prod(pi), "minimum excess on each old name")
    close(hit.sum()-1, np.sum(base.sum(axis=1)*d**2), "one measured trace excess")
    need(np.array_equal(hit-base > 1e-13, r > 0), "a single root distinguishes every error")
    return float(hit.sum()-1)


def common(probe, cols, d):
    p = probe.p
    frame = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    index = np.arange(len(d))
    x = np.sqrt(probe.nu.reshape(-1, 2).sum(axis=1))
    for launch in (x, x*np.exp(1j*index), (index == np.argmax(d)).astype(float)):
        theta = np.sum(np.abs(launch)**2*d)
        # Hidden and input columns as v,w, common prefix, all visible words.
        states = np.einsum("i,itha,hu,ab->itub", launch, cols, frame, frame)
        flat = states.reshape(-1, 4)
        target = flat[:, 0]
        close(flat[:, 2], 0, "hidden v on the common input")
        # Use direct contractions here also on backends that warn on complex matmul.
        close(np.einsum("i,ij->j", target.conj(), flat), [1, 0, 0, theta],
              "actual cross terms on a shared prefix")
        close(np.einsum("ij,ik->jk", flat.conj(), flat),
              [[1, 0, 0, theta], [0, 1-theta, 0, 0],
               [0, 0, 0, 0], [theta, 0, 0, theta]], "common prefix channel")
        for s, t in ((0, 1), (np.sqrt(p), -p), (p, 1j*np.sqrt(p))):
            named = flat.reshape(-1, 2, 2) @ np.array([s, t])
            minimum = abs(s)**2+abs(t*theta)**2
            overlap = np.einsum("i,ij->j", target.conj(), named)
            close(np.sum(np.abs(overlap)**2), minimum, "attaining projector")
            # Read the actual full visible basis. Then forget all but parity.
            left = np.abs(target)**2
            right = np.sum(np.abs(named)**2, axis=1)
            close([left.sum(), right.sum()], 1, "both complete laws")
            raw = np.sum(np.sqrt(left*right))**2
            pair = np.stack([left, right]).reshape(2, -1, 2).sum(axis=1)
            coarse = np.sum(np.sqrt(pair[0]*pair[1]))**2
            need(minimum <= raw+1e-11 and raw <= coarse+1e-11, "postprocess including rejections")


def optimal(d):
    # For one prefix use the orthonormal visible modes Gv,Gw,F.
    r = 1-d
    best = (r+np.sqrt(r*r+4*d*r))/2
    rate = d*d/(1+d+np.sqrt(r*r+4*d*r))
    close((1-best)/2, rate, "optimal equal-prior error")
    need(3*d*d/8-1e-14 <= rate <= d*d/2+1e-14, "sharp bounds")
    V = np.array([[np.sqrt(r), 0], [0, np.sqrt(r)], [np.sqrt(d), 0]])
    W = np.array([[0., 0.], [0., 0.], [0., np.sqrt(d)]])
    for x, phase in product(np.linspace(-1, 1, 21), (1, 1j, (1+1j)/np.sqrt(2))):
        z = phase*np.sqrt(1-x*x)
        delta = np.array([[x, z], [np.conj(z), -x]])
        response = V @ delta @ V.T + W @ delta @ W.T
        values = np.linalg.eigvalsh(response)
        close(values**3-r*values, r*r*d*x, "binary contrast polynomial")
        contrast = np.sum(np.abs(values))/2
        need(np.sqrt(r)-1e-12 <= contrast <= best+1e-12, "angle independent bounds")
        if x == 0:
            close(contrast, np.sqrt(r), "least contrast")
        if abs(x) == 1:
            close(contrast, best, "greatest contrast")


def phase_control(p):
    # An extra orientation in equal superposition. Swap a,c and attach
    # a phase (-1)^((a+c)*j), which is removed on the next pass.
    v = np.array([np.sqrt(p), p])
    visible = np.zeros((4, 2))
    for a, c, j in product((0, 1), repeat=3):
        sign = (-1)**((a+c)*j)
        need(sign*(-1)**((c+a)*j) == 1, "inverse phase")
        visible[2*c+j, a] = sign*v[c]/np.sqrt(2)
    close(visible.T @ visible, np.eye(2), "a phase can transmit a perfect bit")
    close(visible[:, 0]**2, visible[:, 1]**2, "identical classical statistics")
    close(np.sum(visible**2, axis=0), 1, "full occupation despite the phase")


def compare(probe, tables, arithmetic):
    phase_control(probe.p)
    result = []
    tested = set()
    add, scale, power, mul = arithmetic
    for m, inside, wrong, claim, out, count in tables:
        d, shared, switches, cols = normal(probe, out, count)
        exact = exact_degree(shared, switches, *arithmetic)
        measured = previous_root(probe, cols, switches, d)
        common(probe, cols, d)
        total = add(*(mul(power(7+ones(i)), mul(w, w)) for i, w in enumerate(exact)))
        exact_bill = {0: (0, 0), 4: scale(4, power(31)),
                      1020: add(scale(16, power(22)), scale(-12, power(31)))}
        need(total == exact_bill[count], "full root excess in Z[p]")
        p = probe.p
        excess = {0: 0., 4: 4*p**31, 1020: 16*p**22-12*p**31}[count]
        close(measured, excess, "trace on actual old R row")
        for pair, value in zip(exact, d):
            close(value, pair[0]+pair[1]*probe.p, "exact ambiguous mass")
            if pair not in tested:
                optimal(value)
                tested.add(pair)
        # A label preserved as a physical classical bit on the actual
        # old output. A tag on an unrelated fresh bit spoils the null.
        names = np.arange(len(out))
        kept, _ = probe.read(out, (names//probe.width & 1).astype(bool))
        var = np.sum(switches*probe.cond.reshape(-1, 2, probe.width), axis=2).ravel()
        close(kept, 2*probe.p**4*np.dot(probe.nu, var*(1-var)), "persistence on the same port")
        need((kept > 1e-14) == (count > 0), "new A lights if the early pointer changes")
        stray, _ = probe.read(out, (names >> 1 & 1).astype(bool))
        need(stray > 0, "a tag on another position is not a quiet record")
        result.append({"m": m, "inside": inside, "wrong": wrong, "claim": claim,
                       "flips": count, "messages": len(d)+exact.count((0, 0)),
                       "root_excess": float(f"{excess:.11g}"), "exact": total})
    need([z["messages"] for z in result] == [256, 256, 255, 128]*2, "capacity on these arrays")
    for x in (0., .25, 2/3, .95, 1.):
        optimal(x)
    return {"first_port": result, "ambiguity_Zp": sorted(tested), "phase_counterexample": True}


if __name__ == "__main__":
    import contextlib
    import io
    import json
    from check_access import occupied_switches, add, scale, mul, power
    with contextlib.redirect_stdout(io.StringIO()):
        record, examples = occupied_switches()
        evidence = compare(record, examples, (add, scale, power, mul))
    print(json.dumps(evidence))
