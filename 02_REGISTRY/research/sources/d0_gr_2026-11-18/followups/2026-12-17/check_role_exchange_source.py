"""Compare the complementary-slot reading with actual dressed affine loops.
Use 80 raw perturbations and both signs of the finite step, with a nonlinear
higher-order contribution at every face. This is the signed table, not a clock.
"""
from itertools import permutations
import numpy as np
from check_ruler_loop import eta, eye, need, p, mul
from check_affine_source import bases, axes, pairs, odds
from check_vacuum_source import fixture


def sign(indices):
    return (-1)**sum(a > b for i, b in enumerate(indices) for a in indices[:i])


alt = np.zeros((4,)*4)
for item in permutations(axes):
    alt[item] = sign(item)


def other(i, j):
    k, l = [u for u in axes if u not in (i, j)]
    return (k, l) if sign((i, j, k, l)) > 0 else (l, k)


def setup():
    state, slopes = fixture()
    state = np.r_[state, 1.05, .8, .3, -.4, 1.1, .7]
    speeds = .09*np.random.default_rng(436).normal(size=(4, 6))
    return state, np.column_stack((slopes, speeds))


def data(value, dressed):
    e = value[:, :16].reshape(-1, 4, 4)
    length = odds(value[:, 64:66])
    y = value[:, 66:74].reshape(-1, 2, 4)
    c = value[:, 74]
    B = value[:, 75:79].reshape(-1, 2, 2)
    if dressed:
        e = c[:, None, None]*e
        length = length/c[:, None]
        y = (B @ y)/c[:, None, None]**3
    return e, length, y


def chart_test():
    x, _ = setup()
    tiny = 1.e-18
    raw = x+1j*tiny*np.eye(len(x))
    def chart(v):
        e, length, y = data(v, True)
        return np.column_stack((e.reshape(-1, 16), v[:, 16:64], np.log(length),
                                y.reshape(-1, 8), v[:, 74:]))
    jac = chart(raw).imag.T/tiny
    def inverse(v):
        c = v[:, 74]
        e = v[:, :16]/c[:, None]
        log_length = v[:, 64:66]+np.log(c)[:, None]
        psi = np.sqrt(p)*np.tanh(log_length/4)
        B = v[:, 75:79].reshape(-1, 2, 2)
        y = np.linalg.solve(B, v[:, 66:74].reshape(-1, 2, 4))*c[:, None, None]**3
        return np.column_stack((e, v[:, 16:64], psi, y.reshape(-1, 8), v[:, 74:]))
    need(np.max(abs(inverse(chart(x[None, :]))-x)) < 1.e-14, "inverse value")
    back = inverse(chart(x[None, :])+1j*tiny*np.eye(len(x))).imag.T/tiny
    need(np.max(abs(mul(back, jac)-np.eye(80))) < 1.e-12, "left inverse")
    # The two raw psi coordinates include d log(ell)/d psi. Retain them
    # in the physical Jacobian and test the field-coordinate chart separately.
    field = jac.copy()
    field[:, 64:66] *= (p-x[64:66]**2)/(4*np.sqrt(p))
    need(np.linalg.cond(field) < 12, "field chart")
    need(np.linalg.norm(jac, 2) < 6 and np.linalg.norm(back, 2) < 3, "raw coordinate norms")
    need(np.max(abs(mul(jac, back)-np.eye(80))) < 1.e-12, "inverse on all 80 axes")
    # Last 6 columns change only the physical coefficients, holding the
    # dressed 74 inputs fixed. They are not fixed-coordinate variations.
    need(np.min(np.linalg.norm(back[:74, 74:79], axis=0)) > 1.e-6,
         "five nontrivial compensations")
    print("80-axis raw condition %.7g field %.7g" %
          (np.linalg.cond(jac), np.linalg.cond(field)),
          "raw direct %.6g inverse %.6g" % (np.linalg.norm(jac, 2), np.linalg.norm(back, 2)))


def numerical(h, state, slopes, tiny):
    # Return the integrated first variations divided by h^4. The raw
    # rotational inputs are unscaled Cayley entries, hence one order larger.
    ans = np.zeros((3, len(state)))
    node = np.r_[0:16, 64:len(state)]
    batch = state+1j*tiny*np.eye(len(state))[node]

    def sample(x, site):
        if site and np.all(x == 0):
            return batch
        return (state+h*(x @ slopes))[None, :]

    def edge(x, i, step, s, site, dressed):
        end = x+step*eye[i]
        e, rho, _ = data(sample(x, site), dressed)
        f, sig, _ = data(sample(end, site), dressed)
        mid = (x+end)/2
        raw = h*sample(mid, False)[:, 16:64].reshape(-1, 2, 4, 6)[:, s, i]
        if not site and np.all(mid == 0):
            raw = raw+1j*tiny*np.eye(6)
        v = step*.5*np.einsum("ni,ijk->njk", raw, bases)
        lin = (sig[:, s]/rho[:, s])[:, None, None]*np.linalg.solve(eye-v, eye+v)
        m = np.zeros((len(lin), 5, 5), dtype=complex)
        m[:, :4, :4] = lin
        m[:, :4, 4] = step*h*.5*(e[:, :, i]+np.einsum("nij,nj->ni", lin, f[:, :, i]))
        m[:, 4, 4] = 1
        return m

    def loop(x, i, j, step, s, site, dressed):
        m = edge(x, i, step, s, site, dressed) @ edge(
            x+step*eye[i], j, step, s, site, dressed)
        n = edge(x, j, step, s, site, dressed) @ edge(
            x+step*eye[j], i, step, s, site, dressed)
        return m @ np.linalg.inv(n)-n @ np.linalg.inv(m)

    def compare(x, i, j, step, s, site):
        val = sample(x, site)
        e, _, y = data(val, False)
        u = loop(x, i, j, step, s, site, False)
        k, l = other(i, j)
        eps = np.einsum("na,nc,acdf->ndf", e[:, :, k], e[:, :, l], alt)
        coeff = val[:, 75:79].reshape(-1, 2, 2)[:, s]
        jy = np.einsum("nb,nba->na", coeff, y)
        angle = np.einsum("nij,nij->n", eps, u[:, :4, :4] @ eta)*val[:, 74]**2
        shift = np.einsum("nij,ni,nj->n", eps, u[:, :4, 4], jy)
        result = angle+shift
        changed = result+val[:, 79]*result**2
        # Independent calculation with two ordered covector probes.
        E, _, Y = data(val, True)
        inv = np.linalg.inv(E)
        v = loop(x, i, j, step, s, site, True)
        def direct(a, b):
            z = np.column_stack((inv[:, b] @ eta, np.einsum("ni,ni->n", inv[:, b], Y[:, s])))
            return np.linalg.det(E)*np.einsum("ni,nij,nj->n", inv[:, a], v[:, :4], z)
        base = direct(i, j)-direct(j, i)
        need(np.max(abs(result-base)) < 2.e-14, "finite value with variable calibration")
        return np.array([result.imag, base.imag, changed.imag])/(16*tiny*h*h)

    for step in (-1, 1):
        for s in (0, 1):
            for i, j in pairs:
                for corner in (np.zeros(4), eye[i], eye[j], eye[i]+eye[j]):
                    ans[:, node] += compare(-step*corner, i, j, step, s, True)
                for direction, other_axis in ((i, j), (j, i)):
                    first = 16+24*s+6*direction
                    for corner in (0, 1):
                        x = -step*(.5*eye[direction]+corner*eye[other_axis])
                        ans[:, first:first+6] += compare(x, i, j, step, s, False)
    return ans


def main():
    chart_test()
    state, slopes = setup()
    errors = []
    for h in (1/16, 1/32, 1/64, 1/128):
        actual, target, nonlinear = numerical(h, state, slopes, 1.e-18)
        diff = abs(actual-target).sum()
        need(diff < 2.e-9, "all 80 variations")
        need(abs(actual[-1]) == 0 and min(abs(actual[:-1])) > 1.e-9, "live coefficients")
        err = abs(nonlinear-actual)
        parts = [err[np.r_[0:16, 64:80]].sum(), err[16:64].sum()]
        errors.append(parts)
        print("h", h, "l1 match %.5g" % diff, "quadratic error node %.5g raw %.5g" % tuple(parts))
    ratio = np.array(errors[1:])/np.array(errors[:-1])
    need(np.max(abs(ratio[:, 0]-.25)) < .05, "nonlinear node error")
    need(np.max(abs(ratio[:, 1]-.5)) < .05, "nonlinear raw edge error")
    print("GR_closed=false")


if __name__ == "__main__":
    main()
