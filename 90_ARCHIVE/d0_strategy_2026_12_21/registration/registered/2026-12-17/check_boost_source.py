"""Full angular chart and its response in the affine two-outcome determinant.

Differentiate all 26 node coordinates and 48 independent ANGLE controls.
The serial and parallel controls use different factors on the edge.
No division by a successful branch. Price derivatives use the full gain.
"""
from functools import lru_cache
import numpy as np

from check_vacuum_source import fixture, reference, numerical, old
from check_ruler_loop import eta, z, eye, p, need

tiny = 1.e-18
a = np.sqrt(p)
alpha = 14*np.arcsin(p)
c0 = np.cos(alpha)**2
b0 = np.tan(alpha)
kappa = p**1128
rows = np.r_[0:16, 64:74]
bases = old.bases
order = old.ordered
axes = old.axes
directions = (1, 2, 3)
angle_pos = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]


def times(*xs):
    out = xs[0]
    for u in xs[1:]:
        out = np.einsum("...ij,...jk->...ik", out, u)
    return out


def boost(j, s):
    u, v = np.cos(s), a*np.sin(s)
    den = u*u-v*v
    x, y = (u*u+v*v)/den, 2*u*v/den
    m = np.broadcast_to(eye, s.shape+(4, 4)).astype(s.dtype)
    m[..., 0, 0] = m[..., j, j] = x
    m[..., 0, j] = m[..., j, 0] = y
    return m


def cheap_word(s):
    out = eye
    factor = np.ones(s.shape[:-1], dtype=s.dtype)
    for k, (i, j) in enumerate(angle_pos):
        sign = 1 if i == 0 else -1
        u, v = np.cos(s[..., k]), b0*np.sin(s[..., k])
        den, diag = u*u-sign*v*v, u*u+sign*v*v
        m = np.broadcast_to(eye, u.shape+(4, 4)).astype(s.dtype)
        m[..., i, i] = m[..., j, j] = diag/den
        m[..., i, j] = sign*2*u*v/den
        m[..., j, i] = 2*u*v/den
        out = times(out, m)
        factor *= den
    return out, factor


def orientation(s, fast):
    if fast:
        return cheap_word(s)[0]
    b = [boost(j, s[..., j-1]) for j in directions]
    q = np.array(np.arcsin(p))
    out = times(*(times(x, x) for x in b))
    for j in directions:
        c = boost(j % 3+1, s[..., j+2])
        out = times(out, boost(j, q), c, c, boost(j, -q))
    return out


def chart(s, fast):
    b = orientation(s, fast)
    v = 2*np.linalg.solve(b+eye, b-eye)
    return np.stack([eta[i, i]*v[..., i, j] for i, j in angle_pos], axis=-1)


def derivative(s, fast):
    return chart(s[..., None, :]+1j*tiny*np.eye(6), fast).imag.swapaxes(-1, -2)/tiny


def calibrated(raw, fast):
    # Invert the exact word, not just its derivative at the identity.
    s = np.zeros_like(raw)
    for _ in range(5):
        s += np.linalg.solve(derivative(s, fast), (raw-chart(s, fast))[..., None])[..., 0]
    need(np.max(abs(chart(s, fast)-raw)) < 4.e-15, "six-dimensional inverse")
    need(np.max(abs(times(orientation(s, fast).swapaxes(-1, -2), eta, orientation(s, fast))-eta))
         < 6.e-14, "real angular word")
    return s


def half_shift(x):
    # Solve sin(2 arctan(tan(alpha) tan(t))) = x near zero.
    t = np.arctan(x/((1+np.sqrt(1-x*x))*b0))
    u, v = np.cos(t), b0*np.sin(t)
    a, b = u*u-v*v, u*u+v*v
    changed = 2*u*v/b
    need(np.max(abs(changed-x)) < 1.e-15, "shift calibration")
    return changed, (a*b).prod(axis=-1)


def scale_port(rho):
    t = np.arctan(np.tanh(np.log(rho)/4)/b0)
    u, v = np.cos(t), b0*np.sin(t)
    vacuum = (u-v)**2
    single = (u+v)**2
    need(np.max(abs(single/vacuum-rho)) < 1.e-14, "relative mass calibration")
    return single/vacuum, vacuum, single


def gradient(h, state, slopes, fast, whole=False):
    ans = np.zeros((4, 74))
    # 0. the signed value before the response law
    # 1. original uncompensated serial word or direct two-selector word
    # 2. compensated serial or direct two-selector word
    # 3. response derivative lost by freezing the factor
    batched = state+1j*tiny*np.eye(74)[rows]

    def sample(x, node):
        if node and not x.any():
            return batched
        return (state+h*(x @ slopes))[None, :]

    @lru_cache(None)
    def params(mid):
        raw = h*sample(np.array(mid), False)[0, 16:64].reshape(2, 4, 6)
        return calibrated(raw, fast)

    def edge(x, i, sign, label, node):
        end = x+sign*eye[i]
        first, last = sample(x, node), sample(end, node)
        mid = (x+end)/2
        settings = params(tuple(mid))[None, :, i, :]
        if not node and not mid.any():
            settings = settings+1j*tiny*np.eye(12).reshape(12, 2, 6)
        u = orientation(settings[:, label, :], fast)
        if sign < 0:
            u = np.linalg.inv(u)
        rho = old.odds(last[:, 64+label])/old.odds(first[:, 64+label])
        left, right = sign*.5*h*first[:, i:16:4], sign*.5*h*last[:, i:16:4]
        if whole:
            left, p1 = half_shift(left)
            right, p2 = half_shift(right)
            rho, forward, backward = scale_port(rho)
        linear = rho[:, None, None]*u
        out = np.zeros((len(linear), 5, 5), dtype=complex)
        out[:, :4, :4] = linear
        out[:, :4, 4] = sign*.5*h*(first[:, i:16:4]+np.einsum(
            "nij,nj->ni", linear, last[:, i:16:4]))
        out[:, 4, 4] = 1
        if fast:
            factor = cheap_word(settings[:, label, :])[1]
            if whole:
                return out, factor*p1*p2*forward, factor*p1*p2*backward
            return out, factor, factor
        loss = (1+p)*np.sin(settings)**2
        # The other label's settings affect both acquisition probabilities.
        return out, ((1-loss)**2).prod(axis=(1, 2)), ((1-loss**2)**2).prod(axis=(1, 2))

    def compare(x, i, j, sign, label, node):
        r = (edge(x, i, sign, label, node),
             edge(x+sign*eye[i], j, sign, label, node),
             edge(x, j, sign, label, node),
             edge(x+sign*eye[j], i, sign, label, node))
        m, n = times(r[0][0], r[1][0]), times(r[2][0], r[3][0])
        d = times(m, np.linalg.inv(n))-times(n, np.linalg.inv(m))
        point = sample(x, node)
        e = point[:, :16].reshape(-1, 4, 4)
        inv = np.linalg.inv(e)
        y = point[:, 66:].reshape(-1, 2, 4)[:, label]
        alpha = np.einsum("nk,nk->n", inv[:, j], y)
        probe = np.column_stack((inv[:, j] @ eta, alpha))
        w = np.linalg.det(e)*np.einsum("ni,nij,nj->n", inv[:, i], d[:, :4], probe)
        plain = r[0][1]*r[1][1]*r[2][1]*r[3][1]
        corr = r[0][2]*r[1][2]*r[2][2]*r[3][2]

        if whole:
            plus = r[0][1]*r[1][1]*r[2][2]*r[3][2]
            minus = r[0][2]*r[1][2]*r[2][1]*r[3][1]
            need(np.max(abs(plus-minus)) < 2.e-14 and
                 np.max(abs((plus-minus).imag)) < tiny*1.e-12, "both closed transports")
            plain, corr = plus, minus

        def response(v, scale):
            # Compute S'(a+delta) / S'(a) without adding delta to a.
            delta = old.b0*scale*v.real
            g = 2*old.a0-1
            return (v.imag/tiny)*(1+2*delta/g)/(1-z*z*delta*(g+delta)/old.D0)

        strength = c0**92*old.K**4 if whole else c0**24 if fast else kappa
        base = w.imag/tiny
        uncorrected = response(plain*w, strength if fast else p**744)
        corrected = response(corr*w, strength)
        dropped = response(corr.real*w, strength)
        return np.array([base, uncorrected, corrected, corrected-dropped])/(16*h*h)

    for sign, label in ((1, 0), (1, 1), (-1, 0), (-1, 1)):
        for i, j in order:
            for corner in (np.zeros(4), eye[i], eye[j], eye[i]+eye[j]):
                ans[:, rows] += compare(-sign*corner, i, j, sign, label, True)
            for direction, other in ((i, j), (j, i)):
                idx = [16+24*k+6*direction+t for k in (0, 1) for t in range(6)]
                for corner in (0, 1):
                    x = -sign*(.5*eye[direction]+corner*eye[other])
                    ans[:, idx] += compare(x, i, j, sign, label, False)
    jac = derivative(params((0.,)*4), fast).reshape(8, 6, 6)
    need(np.max(np.linalg.cond(jac)) < 5.3, "bounded inverse on all physical axes")
    return ans, jac


def pull(ref, jac):
    out = ref.copy()
    out[16:64] = np.einsum("nij,ni->nj", jac, out[16:64].reshape(8, 6)).ravel()
    return out


def test(fast, whole=False):
    x, slopes = fixture()
    origin = derivative(np.zeros(6), fast)
    target = 4*a*np.sqrt([5+np.sqrt(21)]*3+[5-np.sqrt(21)]*3)
    if fast:
        target = 2*abs(b0)*np.ones(6)
        need(abs(c0**24-.7959931779) < 2.e-10, "absolute angular throughput")
        need(np.linalg.norm(origin-2*b0*np.eye(6)) < 2.e-14, "generator signs")
    need(np.max(abs(np.linalg.svd(origin, compute_uv=False)-target)) < 5.e-14, "spectrum")
    ref = reference(x, slopes, tiny)
    errors = []
    levels = (16, 32, 64, 128, 256, 512, 1024) if whole else (16, 32, 64, 128)
    for count in levels:
        h = 1/count
        ans, j = gradient(h, x, slopes, fast, whole)
        old_signed = numerical(h, x, slopes, tiny)[1]
        need(np.max(abs(ans[0]-pull(old_signed, j))) < 4.e-9, "all 74 finite pullbacks")
        goal = ref.copy()
        goal[16:64] /= h
        diff = abs(ans[2]-pull(goal, j))
        need(np.min(abs(ans[2])) > 1.e-9, "all 74 responses nonzero off shell")
        error = [diff[rows].sum(), diff[16:64].sum(),
                 abs(ans[1]-ans[0]).sum(), abs(ans[2]-ans[0]).sum(), abs(ans[3]).sum()]
        errors.append(error)
        print("h", h, "nodes, angles, ordinary, actual, derivative",
              " ".join("%.6g" % a for a in error))
    ratio = np.array(errors[1:])/np.array(errors[:-1])
    if whole:
        # The first coarse ratio is 0.617, outside the asymptotic band.
        # Keep it in the record and require strict improvement on every
        # grid, plus tighter checks at the two finest refinements.
        need(np.max(ratio) < 1 and np.max(ratio[1:]) < .55, "coarse and fine decay")
        final = abs(ratio[-2:]-[.25, .5, .5, .5, .5])
        need(np.max(final) < .01, "fine full source including knot derivatives")
        need(errors[-1][0] < .00067 and errors[-1][1] < .107, "final absolute errors")
        print("PASS full factor and 74 variations. GR_closed=false")
        return
    need(np.max(abs(ratio[:, :3]-[.25, .5, .5])) < .06, "full-source convergence")
    if fast:
        need(np.max(abs(ratio[:, 3:]-.5)) < .06, "all turn amplitudes varied")
    else:
        need(np.max(abs(ratio[:, 3:]-.125)) < .025, "quartic loss in first variation")
    print("PASS 26 node rows and all 48 raw angles. GR_closed=false")


if __name__ == "__main__":
    print("Serial calibration")
    test(False)
    print("Parallel calibration, multiplier %.12g" % (c0**24))
    test(True)
    print("Whole affine circuit, multiplier %.12g" % (c0**92))
    test(True, True)
