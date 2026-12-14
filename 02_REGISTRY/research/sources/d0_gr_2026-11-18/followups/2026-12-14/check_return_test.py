"""JB39. Coherent return test before the only E0 registration.

Alternative questions on the same pre-readout state, not extra leaves of the
measured execution. Checks finite identities, not access or a physical price.
"""
from pathlib import Path

import numpy as np

from check_fixed_record import (CX, G, I, Z, a, apply, close, need, p,
                                prior, tensor, v)

need(prior.blob(Path(__file__).with_name("check_fixed_record.py")) ==
     "d3ffaa3a2a8a87bdb7d3949a0924590aeaf03434", "IZ input")

delta = a-p
mu = np.array([p**2, p**3])
j = tensor(v, v)
perp = tensor(G[:, 1], v)


def norm2(psi):
    return np.vdot(psi, psi).real


def measurements(Y):
    # WORK has two bits. Copy the pointer (wire 2) into a clean birth.
    state = tensor(Y.ravel(), v)
    for gate, sites in ((G.T, (3,)), (CX, (2, 3)), (Z, (2,)),
                        (G.T, (2,)), (G, (3,))):
        state = apply(state, gate, *sites)
    minus = state.reshape(4, 2, 2)[:, 0, 1]
    close(minus, a*p*(Y[:, 0]-Y[:, 1]), "JB39 signed 01 amplitude")
    # Fixed passive WORK test, with no change of basis chosen from Y.
    tested = apply(apply(minus, G.T, 0), G.T, 1)
    P = norm2(minus)/(a*p)**2
    c = abs(tested[0])/(a*p)
    close(c, abs(np.vdot(j, Y[:, 0]-Y[:, 1])), "JB39 joint test")

    f = (abs(Y)**2).sum(axis=0)
    close(f.sum(), 1., "normalized input")
    need(min(f) > 0., "both leaves")
    base = p*f[0]+p**2*f[1]
    H = np.vdot(Y[:, 0], Y[:, 1])
    # Ordinary G and SourceI followed by G in the +i sector. The conjugate
    # sector uses conjugated amplitudes as well and gives the same law.
    ordinary = apply(Y.ravel(), G, 2)
    real = (base-norm2(ordinary[::2]))/(2*a*p)
    close(1-2*real, P, "JB39 ordinary head")
    for sign in (1, -1):
        src = Y if sign == 1 else Y.conj()
        phased = apply(src.ravel(), np.diag([1., sign*1j]), 2)
        rotated = apply(phased, G, 2)
        imag = (norm2(rotated[::2])-base)/(2*a*p)
        close(real+1j*imag, H, "JB39 two quadratures")
    return f, P, c, imag


def actual_h(Y, f):
    # Read E0 once on a separate run. The entire unread tail is retained.
    src = tensor(Y.ravel(), v)
    for gate, sites in ((CX, (2, 3)), (G, (3,)), (CX, (2, 3))):
        src = apply(src, gate, *sites)
    src = src.reshape(4, 2, 2)
    close(src[:, 1, 1], 0., "JB39 invalid 11")
    h = sum(abs(np.vdot(tensor(j, v)*v[i], src[:, i, :].ravel()))**2/f[i]
            for i in range(2))
    close(h, mu@(abs(j@Y)**2/f), "JB39 normalized passive leaves")
    return h


def verify(Y, exact=False):
    f, P, c, imag = measurements(Y)
    w = (f[0]-f[1])/(2*delta)+np.array([delta, -delta])/2
    phase = np.exp(-1j*np.angle(np.vdot(j, Y[:, 0]-Y[:, 1])))
    aligned = phase*Y
    h, target = actual_h(Y, f), mu@(w**2/f)
    # Distance to delta*j after the common phase correction. The two
    # frequencies are kept separate; joint success alone is insufficient.
    dist = np.sqrt(max(P-c*c, 0.)+(c-delta)**2)
    error = (np.sqrt(f)*dist+abs(P-delta**2)/2+abs(imag))/delta
    need(np.all(abs(j@aligned-w) <= error+1.e-11), "JB39 amplitude error")
    bound = mu@((np.sqrt(f)+abs(w))*error/f)
    need(abs(h-target) <= bound+1.e-11, "JB39 return error")
    if exact:
        close([P, c*c], [delta**2]*2, "JB39 calibrated frequencies")
        close(aligned[:, 0]-aligned[:, 1], delta*j, "JB39 common phase")
        close(j@aligned, w+1j*imag/delta, "JB39 missing quadrature")
        close(h-target, (imag/delta)**2*sum(mu/f), "JB39 complex excess")
    return f, h, target


def nps(A, B):
    # NPS11 with the two legs independent. The first WORK bit is the event.
    state = tensor(A@j, v)
    state = apply(apply(state, CX, 0, 2), Z, 0)
    Y = B.conj().T@state.reshape(4, 2)
    f, P, c, imag = measurements(Y)
    Q = norm2((A@j)[2:])
    close(f[1], p**2+p**3*Q, "NPS11 actual forward event")
    close([P, imag], [delta**2, 0.], "NPS11 automatic tests")
    close(c, delta*abs(np.vdot(B@j, A@j)), "NPS11 independent inverse")
    return Y


def example(beta):
    # Equal f_i and identical minus statistics for every admissible beta.
    q = .13
    w = (a+p)*(1-2*q)/2+np.array([delta, -delta])/2
    remainder = np.sqrt((1-w@w)/2-beta**2)
    return np.outer(j, w+1j*beta)+remainder*perp[:, None]


def check():
    real, complex_pair = example(0.), example(.19)
    f, h, target = verify(real, exact=True)
    close(h, target, "JB39 real recovery")
    f2, h2, _ = verify(np.exp(.63j)*complex_pair, exact=True)
    close(f2, f, "JB39 same frequencies")
    need(h2-h > .02, "JB39 complex counterexample")
    # Matching the joint count alone, with a displaced minus direction.
    gap = delta*j+.08*perp
    mean = gap*(f[0]-f[1])/(2*norm2(gap))
    unit = tensor(v, G[:, 1])
    mean += unit*np.sqrt(.5-norm2(gap)/4-norm2(mean))
    wrong = np.column_stack((mean+gap/2, mean-gap/2))
    fw, P, c, imag = measurements(wrong)
    close(fw, f, "JB39 same masses without marginal test")
    close([c, imag], [delta, 0.], "JB39 same joint success")
    need(P > delta**2+.006 and abs(verify(wrong)[1]-h) > .01,
         "JB39 joint test alone is insufficient")
    # Imperfect joint return, perturbed total minus mass and phase.
    rng = np.random.default_rng(39)
    def draw(shape):
        return rng.normal(size=shape)

    for complex_data in (False, True):
        for _ in range(4):
            data = draw((4, 4, 2))
            noise = draw((4, 2))
            if complex_data:
                data = data+1j*draw(data.shape)
                noise = noise+1j*draw(noise.shape)
            A, B = (np.linalg.qr(data[:, :, k])[0] for k in range(2))
            verify(nps(A, B))
            # A different inverse may fix the very same input ray.
            same = A@(np.eye(4)-2*np.outer(perp, perp))
            if complex_data:
                same *= np.exp(.37j)
            base = nps(A, same)
            _, observed, predicted = verify(base, exact=True)
            close(observed, predicted, "JB39 calibrated NPS11")
            for eps in (1.e-4, .002, .03):
                perturbed = base+eps*noise
                verify(perturbed/np.linalg.norm(perturbed))
    print(f"JB39: real h={h:.9f}, complex h={h2:.9f}, NPS11,"
          " both quadratures and perturbation bound OK. GR_closed=false")


if __name__ == "__main__":
    check()
