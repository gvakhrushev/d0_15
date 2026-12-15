"""JF calibration and its failure modes. One measured example, no price postulate."""
from itertools import product
from math import log, log1p

import numpy as np

from check_measured_ledger import born, check, close, mul, need, p, proj, recovered, sectors, tensor, z
from check_common_reader import unit


log_phi = -log(p)
q0 = p*p
lengths = np.array([1., 2.])
mu = np.array([p, p**3])


def law(x):
    return np.array([1-x, x])


def entropy(x):
    return -sum(w*log(w) for w in law(x) if w)/log_phi


def slope(x):
    return log((1-x)/x)/log_phi


def excess(x, costs):
    return law(x)@costs-entropy(x)


def kl(x, y):
    return sum(a*log(a/b) for a, b in zip(law(x), law(y)) if a)/log_phi


def calibration(q):
    # The tangent fixes the difference and equality fixes the intercept.
    a0 = entropy(q0)-q0*slope(q0)
    close([a0, a0+slope(q0)], lengths, "two-sided tangent")
    close(excess(q0, lengths), 0., "passive calibration")
    for x in (0., .17, q0, q, .74, 1.):
        close(excess(x, lengths), kl(x, q0), "calibrated formal weights")
    # A tilt of the tangent passes the entire one-sided test by positivity
    # of KL, but violates one threshold and fails just across the centre.
    for side in (-1, 1):
        costs = lengths+.4*side*np.array([-q0, 1-q0])
        need(np.min(costs-lengths) < -.1, "one threshold fails")
        for x in (q0, q0+side*.1, float(side > 0)):
            close(excess(x, costs), kl(x, q0)+.4*side*(x-q0), "one-sided tilt")
            need(excess(x, costs) >= -1.e-13, "one-sided success")
        need(excess(q0-side*.01, costs) < -.001, "two-sided failure")
    # Now keep *both* sides at every centre but move the price with q.
    # Every formal test is KL(x||q), whereas the actual price is flat.
    def moving(y):
        return -np.log(law(y))/log_phi

    close(moving(q0), lengths, "coincidence at calibration")
    for y in (q0, q-.001, q, q+.001):
        for x in (0., .1, q0, y, .6, 1.):
            close(excess(x, moving(y)), kl(x, y), "moving formal weights")
        close(excess(y, moving(y)), 0., "vanishing physical response")
    need(moving(q)[1] < 2., "field-dependent work passes despite a failed threshold")


def saddles(U, q):
    # H' is strictly decreasing. Bound the four possible linear slopes
    # on the whole interval, then compare them to measured RC1 and RC3.
    need(.39 <= q <= .44, "actual bank probability")
    need(0 < slope(.44) < slope(.39) < 1, "entropy derivative band")
    step = 1.e-5
    a, b = [unit(mul(E, born)) for E in sectors[:2]]

    def bank(x):
        angle = np.arcsin(np.sqrt(x))-np.arcsin(np.sqrt(q))
        turn = np.eye(len(born))+(np.cos(angle)-1)*(proj(a)+proj(b))
        turn += np.sin(angle)*(np.outer(b, a)-np.outer(a, b))
        return mul(turn, U)

    for l0, l1 in product((0., 1.), repeat=2):
        overlap = np.array([l0, l1])
        rot = sectors[2].copy()
        for E, aligned in zip(sectors[:2], overlap):
            work = np.eye(2) if aligned else np.array([[0., -1.], [1., 0.]])
            rot += mul(tensor(work, np.eye(4)), E)
        ledger, J = check(mul(rot, U), q, overlap)
        close(J, -log1p(-z)-log1p(-z*(1-mu@overlap)), "same measured cut")
        linear = l0/p-p*l1
        endpoints = linear-np.array([slope(.39), slope(.44)])
        need(np.prod(endpoints) > 0 and min(abs(endpoints)) > .06,
             "no radial zero for any of the four choices")

        def price(x):
            measured, determinant = check(mul(rot, bank(x)), x, overlap)
            close(determinant, J, "fixed occupied spaces")
            return measured/q0-entropy(x)

        close(price(q), ledger/q0-entropy(q), "ledger evaluated at real q")
        close((price(q+step)-price(q-step))/(2*step), linear-slope(q),
              "four radial derivatives", 2.e-9)


def rotations(q):
    # Work in the actual sector bases, using a complex, non-diagonal
    # positive excess. The transverse direction need not be an eigenvector.
    rng = np.random.default_rng(334)
    f = law(q)
    r = 4
    for i, E in enumerate(sectors[:2]):
        j = unit(born[np.diag(E) == 1])
        n = len(j)
        complement = np.eye(n)-proj(j)
        M = rng.normal(size=(n, n))+1j*rng.normal(size=(n, n))
        vperp = unit(mul(complement, M[:, 0]))
        R = mul(M, complement)
        # A correct passive expectation alone does not exclude mixing.
        bad = lengths[i]*np.eye(n)+.2*(np.outer(vperp, j)+np.outer(j, vperp.conj()))
        close(np.vdot(j, mul(bad, j)), lengths[i], "passive expectation survives")
        hostile = unit(j-vperp)
        costs = lengths.copy()
        costs[i] = np.vdot(hostile, mul(bad, hostile)).real
        need(excess(q0, costs) < -.07, "an off-diagonal coupling breaks calibration")
        for scale in (0., .3):
            A = lengths[i]*np.eye(n)+scale*mul(R.conj().T, R)
            close(A, A.conj().T, "Hermitian conditional work")
            close(mul(A, j), lengths[i]*j, "passive eigenvector")
            gap = np.vdot(vperp, mul(A, vperp)).real-lengths[i]
            need(gap >= -1.e-12, "nonnegative transverse gap")
            eigenvalues, axes = np.linalg.eigh(A)
            for k, a in enumerate(eigenvalues):
                costs = lengths.copy()
                costs[i] = np.vdot(axes[:, k], mul(A, axes[:, k])).real
                close(excess(q0, costs), law(q0)[i]*(a-lengths[i]),
                      "vary one state with the other passive")
                need(excess(q0, costs) >= -1.e-12, "spectral lower bound")

            def value(theta):
                u = np.cos(theta)*j+np.sin(theta)*vperp
                costs = lengths.copy()
                costs[i] = np.vdot(u, mul(A, u)).real
                lam = abs(np.vdot(j, u))**2
                close(lam, np.cos(theta)**2, "conditional overlap")
                close(excess(q, costs)-kl(q, q0), f[i]*gap*np.sin(theta)**2,
                      "rotation of the work excess")
                h = mu[i]*lam+mu[1-i]
                return excess(q, costs)-r*log1p(-z*(1-h))

            theta, step = .71, 1.e-4
            h = mu[i]*np.cos(theta)**2+mu[1-i]
            expected = np.sin(2*theta)*(f[i]*gap+r*z*mu[i]/(1-z+z*h))
            close((value(theta+step)-value(theta-step))/(2*step), expected,
                  "J plus work derivative", 1.e-10+1.e-8*abs(expected))
            need(value(0) < value(theta) < value(np.pi/2),
                 "strict return even for a zero work gap")


def two_prices(q):
    # JF14. The divergence has the reference distribution first, including
    # when the direction of the secant is reversed.
    costs = np.array([.74, 1.61])
    for x in (.16, .82):
        secant = (excess(q, costs)-excess(x, costs))/(q-x)
        delta = costs[1]-costs[0]-slope(q)-secant
        close(delta, kl(x, q)/(q-x), "signed KL correction")
        need(delta*(q-x) > 0 and abs(delta-kl(q, x)/(q-x)) > .001,
             "reversed KL gives a different slope")


def stable_centres(q):
    # JF19-21. Fix two independent complex work matrices. Find the lowest
    # eigenvector of each K with the same self-consistent feedback weight.
    rng = np.random.default_rng(143)
    j = [unit(born[np.diag(E) == 1]) for E in sectors[:2]]
    f, r = law(q), 4
    work = []
    for axis, offset in zip(j, (.74, 1.74)):
        n = len(axis)
        M = rng.normal(size=(n, n))+1j*rng.normal(size=(n, n))
        A = offset*np.eye(n)+2.e-5*(M+M.conj().T)
        close(A, A.conj().T, "complex work")
        out = mul(A, axis)
        need(np.linalg.norm(out-axis*np.vdot(axis, out)) > 1.e-6,
             "passive direction is not an eigenvector")
        work.append(A)

    def expectation(x, A):
        return np.vdot(x, mul(A, x)).real

    reference = np.array([expectation(x, A) for x, A in zip(j, work)])
    for b in (0, 1):
        h = 0.
        for _ in range(12):
            W = r*z/(1-z+z*h)
            K = [f[i]*work[i]-b*mu[i]*W*proj(j[i]) for i in range(2)]
            u = [np.linalg.eigh(k)[1][:, 0] for k in K]
            h = sum(m*abs(np.vdot(x, a))**2 for m, x, a in zip(mu, u, j))
        close(W, r*z/(1-z+z*h), "fixed feedback slope", 1.e-18)
        costs = np.array([expectation(x, A) for x, A in zip(u, work)])
        eps = 1.e-12
        for i, (x, a, k) in enumerate(zip(u, j, K)):
            x = x*np.exp(-1j*np.angle(np.vdot(a, x)))
            cosine = np.vdot(x, a).real
            y = 1-cosine**2
            need(.001 < y < .999, "nontrivial rotation to passive direction")
            v = (a-cosine*x)/np.sqrt(y)
            close(np.vdot(v, x), 0., "unit sphere tangent")
            close(mul(k, x), expectation(x, k)*x, "stationary axis")
            first = 2*np.vdot(v, mul(k, x)).real
            second = (2*(expectation(v, k)-expectation(x, k))
                      +4*b*mu[i]**2*W**2*y*(1-y)/r)
            need(abs(first) < eps and second > 0., "stable centre")

            def price(t):
                trial = np.cos(t)*x+np.sin(t)*v
                c = costs.copy()
                c[i] = expectation(trial, work[i])
                ht = h+mu[i]*(abs(np.vdot(a, trial))**2-cosine**2)
                return excess(q, c)-b*r*log1p(-z*(1-ht))

            dt = .002
            plus, zero, minus = price(dt), price(0.), price(-dt)
            close((plus-minus)/(2*dt), first, "arc slope", 1.e-10)
            close((plus+minus-2*zero)/dt**2, second, "arc curvature", 2.e-9)
            correction = b*mu[i]*W*y*(1-2*mu[i]*W*y*(1-y)/r)
            close(f[i]*(costs[i]-reference[i]),
                  -second*y/2-first*np.sqrt(y*(1-y))-correction,
                  "JF20 before imposing stability", 2.e-14)
            bound = eps*(y/2+np.sqrt(y*(1-y)))-correction
            need(f[i]*(costs[i]-reference[i]) <= bound <= eps, "JF20")
        delta = .0002
        need(excess(q, costs) >= excess(q0, reference)-delta, "JF19")
        need(excess(q0, costs) <= excess(q0, reference)+eps/min(f), "reference transfer")
        lower = 2*(q-q0)/log_phi-(delta+eps/min(f))/(q-q0)
        need(costs[1]-costs[0]-slope(q) >= lower > 0., "JF21 positive orientation")


if __name__ == "__main__":
    operator, probability = recovered(8)
    head = mul(sectors[1], mul(operator, born))
    close(head@head, probability, "occupied 10")
    calibration(probability)
    saddles(operator, probability)
    rotations(probability)
    two_prices(probability)
    stable_centres(probability)
    print(f"JF calibration, hostile controls, slopes, signed KL and JF19-21 at q={probability:.9f} OK. "
          "GR_closed=false")
