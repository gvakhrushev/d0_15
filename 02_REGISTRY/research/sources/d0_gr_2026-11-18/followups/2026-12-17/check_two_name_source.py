"""Differentiate the two-name test at all 74 fields and four reader inputs.

Compare the actual two routes and the four separately priced coordinates
with a pullback of the continuum Euler operator in the measured units.
The two sets of reader controls interact, including in the response to a
perturbation at the terminal point.
"""
import numpy as np

from check_open_routes import (a, tiny, z, eye, eta, old, rows, pull, need, gradient,
                               sequences, reference, fixture, connection_hessian)

xi, gamma, ref_weight = .6875, .5, 1/576
fields = 78
gain = old.p*np.sqrt(5)*old.L*gamma*xi**16*ref_weight


def factor(x, y):
    # A joint reader with real marked vector of Euclidean norm <= 1/24.
    u, v = x[..., 74:76], y[..., 76:]
    q = (.48 + .17*np.sin(u[..., 0]+v[..., 0]) + .09*np.cos(u[..., 1]-v[..., 1])
         + .04*np.sin(u[..., 0]*v[..., 1]))
    need(np.all((q.real > .17) & (q.real < .79)), "joint sensitivity")
    return q


def scale(x, response=None):
    e = x[..., :16].reshape(x.shape[:-1]+(4, 4))
    if response is None:
        response = factor(x, x)
    return np.sqrt(response*np.linalg.det(e)**3)


def change_units(x, response=None):
    c = scale(x, response)
    y = x[..., :74].copy()
    y[..., :16] *= c[..., None]
    t = np.sqrt(old.odds(x[..., 64:66])/c[..., None])
    y[..., 64:66] = a*(t-1)/(t+1)
    y[..., 66:74] /= c[..., None]
    return y


def inverse(y, params, response=None):
    x = np.concatenate((y, params))
    if response is None:
        response = factor(x, x)
    c = (response*np.linalg.det(x[:16].reshape(4, 4))**3)**(1/14)
    x[:16] /= c
    t = np.sqrt(old.odds(x[64:66])*c)
    x[64:66] = a*(t-1)/(t+1)
    x[66:74] *= c
    return x


def readout(vf, vl, ls, ii, jj, sign, first, second, a1, a2, b):
    # Evaluate the actual minors by replacing a column. Nothing on the
    # two success outputs ever queries the inverse of the field frame.
    select = np.arange(len(ls))
    ex, ey = (data[..., :16].reshape(len(ls), -1, 4, 4) for data in (vf, vl))
    for e in (ex, ey):
        need(np.max(xi*np.linalg.norm(e, axis=-2)) < 1, "common column attenuation")
    y = vl[..., 66:74].reshape(len(ls), -1, 2, 4)[select, :, ls, :]
    top = first[..., :4, :]*a1[..., None, None] - second[..., :4, :]*a2[..., None, None]
    t = top[..., :4]*np.diag(eta) + top[..., 4:5]*y[..., None, :]
    h = np.broadcast_to(eye, t.shape)
    kappa = factor(vf, vl)
    value = sign[:, None]*np.linalg.det(ex)*np.linalg.det(ey)
    total = np.zeros((3,)+t.shape[:2])
    for k in range(4):
        x, v = np.broadcast_to(ex, t.shape).copy(), np.broadcast_to(ey, t.shape).copy()
        x[select, :, :, ii] = t[..., k]
        v[select, :, :, jj] = h[..., k]
        trial = value*np.linalg.det(x)*np.linalg.det(v)
        issued = kappa*trial
        delta = b*gain*issued.real
        need(np.max(abs(delta)) < .05, "actual probability")
        g = 2*old.a0-1
        ratio = (1+2*delta/g)/(1-z*z*delta*(g+delta)/old.D0)
        total += np.array([issued.imag*ratio, issued.imag, kappa.imag*trial.real*ratio])
    return total


def example():
    x, dx = fixture()
    rng = np.random.default_rng(52841)
    return (np.r_[x, rng.normal(size=4)*.6],
            np.c_[dx, rng.normal(size=(4, 4))*.37])


def prepare(x, dx):
    meas = change_units(x)
    need(np.max(abs(inverse(meas, x[74:])-x)) < 1.e-14, "two-sided coordinate map")
    jac = change_units(x+1j*tiny*np.eye(fields)).imag/tiny
    lift = np.array([inverse(meas+1j*tiny*delta, x[74:]).imag/tiny for delta in np.eye(74)])
    need(np.max(abs(np.einsum("ik,kj->ij", lift, jac)-np.eye(74))) < 5.e-14, "right lift at fixed readers")
    fiber = np.array([inverse(meas, x[74:]+1j*tiny*u).imag/tiny for u in eye])
    need(np.max(abs(np.einsum("ik,kj->ij", fiber, jac))) < 1.e-14, "all independent constant-frame changes")
    ref = reference(meas, np.einsum("ik,kj->ij", dx, jac), tiny)
    target = np.einsum("ik,k->i", jac, ref)
    need(np.min(abs(target)) > 1.e-7, "exercise all 78 axes")
    print("scale %.8g, min %.7g, lift %.7g" % (scale(x), np.min(abs(target)),
                                               np.linalg.norm(lift, ord=np.inf)))
    return target, fiber


def grad(h, vals, slopes, seqs):
    return gradient(h, vals, slopes, seqs, readout=readout, size=fields)


def paired():
    x, dx = example()
    target, fiber = prepare(x, dx)
    seqs = list(sequences((0, 1), (1, 0), (1, 1), "common"))
    series = []
    print("Two direct inputs, 192 addresses. Nodes, angles, reader controls, fiber, response.")
    for n in (128, 256, 512, 1024, 2048, 4096):
        h = 1/n
        ans, jac = grad(h, x, dx, seqs)
        ref = target.copy()
        ref[16:64] /= h
        diff = abs(ans[0]-pull(ref, jac))
        need(np.max(abs(ans[0, 74:]-ans[2, 74:])) < 1.e-13, "both ends of reader")
        report = [diff[rows].sum(), diff[16:64].sum(), diff[74:].sum(),
                  abs(np.einsum("ik,k->i", fiber, ans[0])).sum(), abs(ans[0, 74:]).sum()]
        print(n, " ".join("%.8g" % v for v in report), flush=True)
        series.append(report)
    seq = np.array(series)
    need(np.max(abs(seq[-1, :4]/seq[-2, :4] - [.25, .5, .25, .25])) < .02,
         "symmetric response on every row")
    need(seq[-1, 0] < .005 and seq[-1, 1] < .1 and seq[-1, 2] < .0001 and
         seq[-1, 3] < .001 and seq[-1, 4] > .01, "full absolute errors")


def single():
    x, dx = example()
    target, fiber = prepare(x, dx)
    seqs = list(sequences((0, 1), (1, 0), (1, 1), "one"))
    hess = connection_hessian(change_units(x)[:16].reshape(4, 4))
    print("One direction, 96 addresses. Angles before, after, nodes, fiber, reader controls.")
    history = []
    for n in (256, 512, 1024, 2048, 4096):
        h = 1/n
        ans, jac = grad(h, x, dx, seqs)
        angular = h*np.linalg.solve(jac.swapaxes(-1, -2),
                                    ans[0, 16:64].reshape(8, 6, 1)).reshape(2, 24)
        history.append((h, ans[0], jac, angular))
    series = []
    for (h, before, jac, coarse), (_, _, _, fine) in zip(history, history[1:]):
        center = x.copy()
        center[16:64] -= 2*np.linalg.solve(hess, (coarse-fine).T).T.ravel()
        after, adj = grad(h, center, dx, seqs)
        ref = target.copy()
        ref[16:64] /= h
        diff = abs(after[0]-pull(ref, adj))
        report = [abs(before-pull(ref, jac))[16:64].sum(),
                  diff[16:64].sum(), diff[rows].sum(), abs(np.einsum("ik,k->i", fiber, after[0])).sum(),
                  diff[74:].sum()]
        print(round(1/h), " ".join("%.8g" % v for v in report), flush=True)
        series.append(report)
    seq = np.array(series)
    need(np.max(abs(seq[-1, 1:]/seq[-2, 1:] - .5)) < .05, "one-sided recovery")
    need(seq[-1, 0] > .05 and seq[-1, 1] < .04 and np.max(seq[-1, 2:]) < .02,
         "correction at fixed readers")


def actual_starts():
    # Use only rates available at the measured endpoints. The derivative of
    # a reader control belongs to the base and to EVERY neighbor ending here.
    x, dx = example()
    seqs = list(sequences((0, 1), (1, 0), (1, 1), "common"))
    offsets = np.array([points[0, -1] for *_, points in seqs])
    starts = np.unique(np.vstack((np.zeros(4), -offsets)), axis=0)
    need(len(starts) == 13, "all incoming addresses")
    delta = 1j*tiny*np.eye(fields)
    print("Measured rates at nearby receivers. Nodes, angles, readers, omitted terms.")
    seq = []
    for n in (256, 512, 1024, 2048):
        h = 1/n
        ans, jac = grad(h, x, dx, seqs)
        ref, near = np.zeros(fields), np.zeros(fields)
        for center in starts:
            raw = x+h*center @ dx
            at_x = raw+(delta if not center.any() else delta*0)
            ends = center+offsets
            at_y = (x+h*np.einsum("ni,ij->nj", ends, dx))[:, None, :]
            at_y = at_y+np.all(ends == 0, axis=1)[:, None, None]*delta[None, :, :]
            held = factor(at_x, at_y).mean(axis=0)
            measured = change_units(at_x, held)
            need(np.max(abs(inverse(measured[0].real, raw[74:], held[0].real)-raw)) < 1.e-13,
                 "invert actual measured scale")
            J = measured.imag/tiny
            local = change_units(raw+delta).imag/tiny
            cov = reference(change_units(raw), np.einsum("ik,kj->ij", dx, local), tiny)
            cov[16:64] /= h
            part = np.einsum("ik,k->i", J, cov)
            if center.any():
                need(not np.any(part[:76]), "neighbor changes receiver controls only")
                near += part
            ref += part
        diff = abs(ans[0]-pull(ref, jac))
        line = [diff[rows].sum(), diff[16:64].sum(), diff[74:].sum(), abs(near).sum()]
        seq.append(line)
        print(n, " ".join("%.8g" % v for v in line), flush=True)
    history = np.array(seq)
    need(np.max(abs(history[-1, :3]/history[-2, :3]-[.25, .5, .25])) < .03,
         "transfer with neighboring calibration")
    need(history[-1, 2] < .0001 and history[-1, 3] > .01, "do not freeze endpoints")


def field_leak():
    x, _ = example()
    def wrong_input(u):
        return change_units(u, .2*np.linalg.det(u[:16].reshape(4, 4))**(-3.5))
    # This path changes the physical frame and both scalar variables.
    enlarged = x.copy()
    enlarged[:16] *= 1.02
    enlarged[66:74] /= 1.02
    t = np.sqrt(old.odds(x[64:66])/1.02)
    enlarged[64:66] = a*(t-1)/(t+1)
    need(np.linalg.norm(x-enlarged) > .03 and
         np.max(abs(wrong_input(x)-wrong_input(enlarged))) < 1.e-14,
         "positive field-dependent sensor erases a family")
    jac = np.array([wrong_input(x+1j*tiny*v).imag/tiny for v in np.eye(fields)])
    need(np.linalg.matrix_rank(jac) == 73, "rank defect with an extra field signal")
    print("Negative control: local measured rank", np.linalg.matrix_rank(jac))


if __name__ == "__main__":
    paired()
    single()
    actual_starts()
    field_leak()
    print("PASS forward readers and full 78 variations. GR_closed=false")
