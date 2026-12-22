"""Check the 74 local variations at an interior site and actual link midpoints.
Read a homogeneous vector on both loop orientations. Compare the determinant
price and the signed table with the pullback of the existing continuum density.
"""
import numpy as np
import check_affine_source as old
from check_ruler_loop import eta, z, eye, need


def pullback(v):
    e = v[:16].reshape(4, 4)
    inv = np.linalg.inv(e)
    alpha = v[66:].reshape(2, 4) @ inv.T
    rows = np.array([[alpha[s, j]*inv[i] for i, j in old.ordered] for s in (0, 1)])
    return np.concatenate((v[:66], np.linalg.det(e)*rows.ravel()))


def fixture():
    state, slopes = old.fixture()
    return state[:74], slopes[:, :74]


def reference(state, slopes, tiny):
    # First-order Euler coefficients. The velocity terms are affine.
    def density(x, dx):
        padded = np.pad(dx, ((0, 0), (0, 88)))
        return old.continuum(pullback(x), padded)
    out = np.array([density(state+1j*tiny*v, slopes).imag/tiny for v in np.eye(74)])
    for mu in old.axes:
        x = state+1j*tiny*slopes[mu]
        base = density(x, slopes)
        for k in range(66):
            ds = slopes.copy()
            ds[mu, k] += 1
            out[k] -= (density(x, ds)-base).imag/tiny
    need(np.min(abs(out)) > 1.e-8, "all 74 rows nonzero away from a solution")
    return out


def numerical(h, state, slopes, tiny):
    # Row 0 uses the full two-outcome log determinant. Row 1 is the
    # affine value used inside the separately paid echo table.
    ans = np.zeros((2, 74))
    node = np.r_[0:16, 64:74]
    batch = state+1j*tiny*np.eye(74)[node]
    def sample(x, site):
        if site and np.all(x == 0):
            return batch
        return (state+h*(x @ slopes))[None, :]

    def edge(x, i, sign, s, site):
        end = x+sign*eye[i]
        v, w = sample(x, site), sample(end, site)
        mid = (x+end)/2
        raw = h*sample(mid, False)[:, 16:64].reshape(-1, 2, 4, 6)[:, s, i]
        if not site and np.all(mid == 0):
            raw = raw+1j*tiny*np.eye(6)
        a = sign*.5*np.einsum("ni,ijk->njk", raw, old.bases)
        rho = old.odds(w[:, 64+s])/old.odds(v[:, 64+s])
        lin = rho[:, None, None]*np.linalg.solve(eye-a, eye+a)
        m = np.zeros((len(lin), 5, 5), dtype=complex)
        m[:, :4, :4] = lin
        m[:, :4, 4] = sign*.5*h*(v[:, i:16:4]+
                                  np.einsum("nij,nj->ni", lin, w[:, i:16:4]))
        m[:, 4, 4] = 1
        need(np.max(np.linalg.norm(m, axis=(1, 2))) < old.K and
             np.max(np.linalg.norm(np.linalg.inv(m), axis=(1, 2))) < old.K,
             "common dilation reserve")
        return m

    def compare(x, i, j, sign, s, site):
        m = edge(x, i, sign, s, site) @ edge(x+sign*eye[i], j, sign, s, site)
        n = edge(x, j, sign, s, site) @ edge(x+sign*eye[j], i, sign, s, site)
        d = m @ np.linalg.inv(n)-n @ np.linalg.inv(m)
        v = sample(x, site)
        e = v[:, :16].reshape(-1, 4, 4)
        inv = np.linalg.inv(e)
        y = v[:, 66:].reshape(-1, 2, 4)[:, s]
        alpha = np.einsum("nk,nk->n", inv[:, j], y)
        probe = np.column_stack((inv[:, j] @ eta, alpha))
        need(np.max(np.abs(np.linalg.det(e))*np.linalg.norm(inv[:, i], axis=1)*
                    np.linalg.norm(probe, axis=1)) < old.L, "common detector reserve")
        cols = np.broadcast_to(e, (max(len(e), len(d)), 4, 4)).astype(complex)
        cols[:, :, i] = np.einsum("nij,nj->ni", d[:, :4], probe)
        val = np.linalg.det(cols)
        dq = old.b0*val
        cost = -np.log1p(z*z*dq*(1-2*old.a0-dq)/old.D0)
        return np.array([cost.imag/(2*old.gain_factor), val.imag/16])/(tiny*h*h)

    for sign in (-1, 1):
        for s in (0, 1):
            for i, j in old.ordered:
                for start in (np.zeros(4), eye[i], eye[j], eye[i]+eye[j]):
                    ans[:, node] += compare(-sign*start, i, j, sign, s, True)
                for direction, other in ((i, j), (j, i)):
                    first = 16+24*s+6*direction
                    for corner in (0, 1):
                        x = -sign*(.5*eye[direction]+corner*eye[other])
                        ans[:, first:first+6] += compare(x, i, j, sign, s, False)
    return ans


def main():
    tiny = 1.e-18
    state, slopes = fixture()
    ref = reference(state, slopes, tiny)
    errors = []
    for h in (1/16, 1/32, 1/64, 1/128):
        goal = ref.copy()
        goal[16:64] /= h
        diff = abs(numerical(h, state, slopes, tiny)-goal)
        part = np.array([diff[:, np.r_[0:16, 64:74]].sum(axis=1),
                         diff[:, 16:64].sum(axis=1)])
        errors.append(part)
        print("h", h, "l1 26 node rows, 48 raw rotations (det, signed)",
              " ".join("%.6g" % a for a in part.ravel()))
    ratios = np.array(errors[1:])/np.array(errors[:-1])
    need(np.max(abs(ratios[:, 0]-.25)) < .04, "second order nodes")
    need(np.max(abs(ratios[:, 1]-.5)) < .04, "first order raw rotations")
    print("GR_closed=false")


if __name__ == "__main__":
    main()
