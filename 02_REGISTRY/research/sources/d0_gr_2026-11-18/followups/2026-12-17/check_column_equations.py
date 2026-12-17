"""One-column equations with no address sampler.  No finite differences of small logs."""
import numpy as np
from check_single_stencil import data, fixture, need

z = 2.**-20
rt = np.sqrt(2.)


def f(x, lam):
    return x/(1-lam*x*x)


def inv(y, lam):
    return 2*y/(1+np.sqrt(1+4*lam*y*y))


def distribute(v, A, B, lam):
    m = v.size
    g = A/np.sqrt(m+1)
    weights = np.r_[g, v]
    p = B/np.sum(weights**-2)
    for _ in range(6):
        w = inv(p/weights, lam)
        dp = ((1-lam*w*w)**2/(1+lam*w*w)/weights**2).sum()
        p -= ((w/weights).sum()-B)/dp
    return p, inv(p/v, lam)/v


def packing(X, M):
    q = np.concatenate([np.ravel(x) for x in X])/np.sqrt(M)
    need(np.sum(q*q) < .95, "reserve")
    return np.r_[q, np.zeros(M-q.size-1), np.sqrt(1-np.sum(q*q))]


def local(m, stress=False):
    # Source x,y; two independent readings r=x+y, w=r*y at every site.
    # All local anchors, A,B and the m allocation amplitudes are independent.
    rng = np.random.default_rng(m)
    x = .19*rng.normal(size=m)
    y = .09*rng.normal(size=m)
    M = 16*m
    lam = (z/M/(1-z/2))**2 if not stress else .8
    eta = M/(2*(M-1))
    u = np.zeros((3, m))
    U = np.zeros(2)

    def decode():
        A, B = np.sqrt(1+U)
        a = np.sqrt(1+u[0])
        r = x+y+u[1]/a
        w = (r*y+u[2])/a
        v = (a+w)/rt
        p, t = distribute(v, A, B, lam)
        return a, r, w, v, A, B, p, t

    for _ in range(15):
        a, r, w, v, A, B, p, t = decode()
        c = t*f(t*v, lam)/rt
        # Reverse reactions in (u,U). No term through t by stationarity.
        dv0 = (1-w/a-y*u[1]/a**3)/(2*a)
        u = np.array([inv(-c*dv0/eta, lam)/eta,
                      np.sqrt(3)*inv(-np.sqrt(3)*c*y/a**2, lam),
                      inv(-c/a, lam)])
        U = inv(-p*np.array([(B-t.sum())/A**2, 1/B])/(2*eta), lam)/eta
    a, r, w, v, A, B, p, t = decode()
    inputs = (a, x, y, r, w, t, A, B)
    column = packing(inputs, M)
    need(abs(np.sum(column*column)-1) < 1.e-13, "one preparation")

    # Direct residuals in original (non-orthogonalized) controls.
    residual = (B-t.sum())/np.sqrt(m+1)
    K = f(A*residual, lam)
    rate = f(t*v, lam)
    D0 = eta*f(eta*u[0], lam)
    D1 = f(u[1]/np.sqrt(3.), lam)/np.sqrt(3.)
    D2 = f(u[2], lam)
    DA, DB = eta*f(eta*U, lam)
    raw = (2*a*D0+(r-x-y)*D1+w*D2+t*rate/rt,
           -a*D1, -a*D1-r*D2, a*D1-y*D2, a*D2+t*rate/rt,
           v*rate-A*K/np.sqrt(m+1),
           2*A*DA+residual*K, 2*B*DB+A*K/np.sqrt(m+1))
    vertical = np.concatenate([np.ravel(g) for i, g in enumerate(raw) if i not in (1, 2)])
    gain = 2/(3*m+1)**2
    err = np.max(abs(vertical))/gain
    need(err < 1.e-7, "joint stationary equations")
    # Verify both remaining covectors, including all reactions of r,w.
    cx = rate*t/rt*y/a
    cy = rate*t/rt*(y+r)/a
    need(np.max(abs(np.array([cx-raw[1], cy-raw[2]]))) < 1.e-9*gain, "source transfer")
    need(np.min(t) > 0 and np.ptp(t) > 0, "positive, nonuniform allocation")

    def potential(a, x, y, r, w, t, A, B):
        contrasts = np.r_[eta*(a*a-1), a*(r-x-y)/np.sqrt(3), a*w-r*y,
                          eta*(A*A-1), eta*(B*B-1), (a+w)*t/rt,
                          A*(B-t.sum())/np.sqrt(m+1)]
        return -.5*np.log1p(-lam*contrasts**2).sum()/lam

    # Numerically recomputing tiny residuals from raw amplitudes costs O(eps).
    for _ in range(3):
        q = [rng.normal(size=np.shape(b)) for b in inputs]
        observed = potential(*[b+1.e-20j*d for b, d in zip(inputs, q)]).imag/1.e-20
        predicted = sum(np.sum(b*d) for b, d in zip(raw, q))
        need(abs(observed-predicted) < 2.e-12, "one-column directional derivative")
    print("m=%d, stress=%s, normalized vertical max %.3g, p %.8g, max |u| %.3g" %
          (m, stress, err, p, np.max(abs(u))))


def stencil():
    # W values from the actual symmetric affine stencil, at u=0. Only
    # the t block is solved here; the full raw test above uses a shorter DAG.
    point, _ = fixture()
    _, W = data(point)
    v = (1+W)/rt
    m = v.size
    lam = (z/2**20/(1-z/2))**2
    p, t = distribute(v, 1., 1., lam)
    need(max(abs(v*f(t*v, lam)-p)) < 1.e-14, "48 tag equations")
    need(abs(f((1-t.sum())/np.sqrt(m+1), lam)/np.sqrt(m+1)-p) < 1.e-14, "load")
    c = t*f(t*v, lam)/rt
    g = 2/(3*m+1)**2
    need(np.max(abs(c/g-1)) < .05, "measured loop weights")
    print("48 true loop outputs: normalized weights %.7f..%.7f" % (min(c/g), max(c/g)))


if __name__ == "__main__":
    for n in (48, 192, 768):
        local(n)
    local(48, stress=True)
    stencil()
