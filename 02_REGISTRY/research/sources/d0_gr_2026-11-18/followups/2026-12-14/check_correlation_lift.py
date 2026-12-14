"""JB26–32. A two-bit test of the fixed-AD1 lift with a correlated input.

The bank and nonlinear marks are examples. The test does not impose a joint
preparation law, construct the seven geometric banks or select a total price.
"""
from pathlib import Path

import numpy as np

from check_fixed_record import (CX, G, I, Z, a, apply, close, ell, front,
                                need, p, prior, tensor, v)

need(prior.blob(Path(__file__).with_name("check_fixed_record.py")) ==
     "d3ffaa3a2a8a87bdb7d3949a0924590aeaf03434", "IZ input")

centre = np.full(2, p**2)
cross = np.array([1., -1., -1., 1.])
table = np.array([.08, .11, .12, .19])
flags = np.array([[p, p**2], [p**2, p]])
alpha = (1+p**9)/2
weights = alpha**2*p*v**2*ell**2  # JB9, three-bit parity
z = 2.**-20
old = np.array([.2, .7, .7, 1.])


def product(x):
    return tensor(*([1-u, u] for u in x))


def law(x, tau):
    # This extension of IT30 holds both one-bit means fixed at each x.
    probs = product(x)+tau*p**3*cross
    need(min(probs) > 0., "interior SAM")
    return probs


def event_gate():
    gate = np.zeros((8, 8))
    for i, q in enumerate(table):
        u, w = np.sqrt(1-q), np.sqrt(q)
        gate[2*i:2*i+2, 2*i:2*i+2] = [[u, -w], [w, u]]
    close(gate.T@gate, np.eye(8), "event rotation")
    return gate


def iz22(src, f, i, g):
    # Twice IZ22. Each signed power uses G and G^{-1}=ZGZ.
    for controls in ((), (i,), (f,), (i, f)):
        for control in controls:
            src = apply(src, CX, control, g)
        if len(controls) == 1:
            src = apply(src, Z, g)
        for _ in range(2):
            src = apply(src, G, g)
        if len(controls) == 1:
            src = apply(src, Z, g)
        for control in reversed(controls):
            src = apply(src, CX, control, g)
    return src


def columns(x, tau, xi):
    # Three independent preparations, not a copy gate on an unknown SAM.
    # e uses 0,1. f takes bit 2 of the second and bit 5 of the third.
    # Bits 3,4 remain in WORK. r is the only report. g is a retained flag.
    # Event rotations and the reversible AND are logical test unitaries,
    # not a claim of exact finite G/CX synthesis.
    psi = np.sqrt(law(x, tau))
    src = tensor(psi, psi, psi, I[0], I[0], v, I[0])
    selected = front(src, (2, 5))[0]
    close((selected**2).sum(axis=1), product(x), "JB26 reloaded bit law")
    for sites in ((0, 1, 6), (2, 5, 7)):
        src = apply(src, event_gate(), *sites)
    src = apply(apply(src, CX, 6, 8), Z, 6)
    unflagged = front(src, (8,))[0]
    if xi == 0.:
        ccx = np.eye(8)
        ccx[[6, 7]] = ccx[[7, 6]]
        src = apply(src, ccx, 7, 8, 9)
    else:
        src = iz22(src, 7, 8, 9)
    # A single possible future question reads (e,f,g) without r.
    joint = front(src, (6, 7, 9, 8))[0]
    actual = (joint**2).sum(axis=1).reshape(2, 2, 2, 2)
    Q, R = law(x, tau)@table, product(x)@table
    expected = np.zeros_like(actual)
    for e, pe in enumerate((1-Q, Q)):
        for f, pf in enumerate((1-R, R)):
            for i in range(2):
                p1 = f*i*(1-xi**2)
                expected[e, f, :, i] = pe*pf*flags[e, i]*np.array([1-p1, p1])
    close(actual, expected, "JB26 joint table with retained conditional bit")
    Y = front(src, (8,))[0].T
    masses = (Y**2).sum(axis=0)
    q = p**2+p**3*Q
    close(masses, [1-q, q], "JB26 AD1")
    bound = np.sqrt(actual[..., 0]*actual[..., 1]).sum()
    close(bound, a*p*(1-(1-xi)*R), "JB27 JB1 bound")
    close(Y[:, 0]@Y[:, 1], bound, "JB27 common sign and overlap")
    close(unflagged[0]@unflagged[1], a*p, "JB27 missing flag loses R")
    return Y/np.sqrt(masses), Q, R, q


def axis(x, tau, xi):
    Y, Q, R, q = columns(x, tau, xi)
    B = Y*np.sqrt(weights)
    # Reduced QR gives the two nonzero eigenvalues on the actual WORK.
    frame, upper = np.linalg.qr(B)
    spectrum, axes = np.linalg.eigh(upper@upper.T)
    w = np.einsum("ij,j->i", frame, axes[:, 1])
    close(np.einsum("ij,j->i", B, np.einsum("ij,i->j", B, w)),
          spectrum[1]*w, "JB28 maximal axis in WORK")
    u = q*(1-q)
    C = a*p*(1-(1-xi)*R)
    gap = np.sqrt((weights[0]-weights[1])**2+4*weights.prod()*C**2/u)
    close(spectrum, (weights.sum()+np.array([-gap, gap]))/2, "JB28 spectrum")
    W = np.sum(z*old/(1-z+z*spectrum[1]*old))
    gain = 2*W*weights.prod()*C*a*p*(1-xi)/(u*gap)
    need(gain > 0., "positive gain")
    return w, gain


def price(x, tau, w, xi):
    Y, Q, R, q = columns(x, tau, xi)
    h = weights@(np.einsum("ij,i->j", Y, w)**2)
    # Subtract the constant rank term and the value at h=0 before differencing.
    return -np.log1p(z*old*h/(1-z)).sum(), Q, R, q


def lift(A, a_tau, l, m):
    # Physical rows first, then dQ. Return both the lift and its true pivot.
    inv = np.linalg.inv(A)
    vertical = np.r_[-inv@a_tau, 1.]
    pivot = m-l@inv@a_tau
    need(abs(pivot) > 1.e-12, "singular constrained lift")
    base = np.vstack((inv, np.zeros(2)))
    L = base-np.outer(vertical, l@inv)/pivot
    close(np.column_stack((A, a_tau))@L, I, "JB30 actual decoded lift")
    close(np.r_[l, m]@L, np.zeros(2), "JB30 fixed event")
    close(np.r_[l, 0.]@L, (m/pivot)*l@inv, "JB31 product response")
    return L, pivot


def check(xi):
    close(np.sqrt(law(centre, 0.)), tensor(v, v), "JB26 T1")
    w, gain = axis(centre, 0., xi)
    axis(centre, .23, xi)
    # A second complete correlated draw in place of a product reload fails.
    need(abs((law(centre, .23)-product(centre))@table) > .001,
         "JB26 second correlated draw changes R")
    r = p**2
    dx = np.array([[r-1, -r, 1-r, r], [r-1, 1-r, -r, r]])
    l, m = dx@table, p**3*(cross@table)
    A = np.array([[1.1, .17], [-.09, .88]])
    a_tau = np.array([.035, -.021])
    # Real vertex marks have a mixed term. A decoder acts on their mean.
    bits = np.array([[0., 0.], [0., 1.], [1., 0.], [1., 1.]])
    marks = (bits-centre)@A.T+np.outer(np.prod(bits-centre, axis=1), a_tau/p**3)
    L, pivot = lift(A, a_tau, l, m)
    need(abs(pivot/m-1) > .01, "JB31 mark correction matters")
    close(L, np.linalg.inv(np.block([[A, a_tau[:, None]],
                                     [l[None, :], np.array([[m]])]]))[:, :2],
          "JB30 direct constrained solve")
    Q0 = product(centre)@table
    for direction in (*I, np.array([.27, -.61])):
        delta = L@direction

        def endpoint(t):
            x = centre+t*delta[:2]
            tau = (Q0-product(x)@table)/m  # exactly the same Q at both ends
            raw = law(x, tau)@marks
            field = raw+.2*raw**2
            J, Q, R, q = price(x, tau, w, xi)
            close(q, p**2+p**3*Q0, "JB29 fixed AD1 on the curve")
            return np.r_[field, tau, Q, R, J/gain]

        def secant(t):
            return (endpoint(t)-endpoint(-t))/(2*t)

        step = 1.e-4
        d = (4*secant(step/2)-secant(step))/3
        dR = m/pivot*l@np.linalg.solve(A, direction)
        close(d, np.r_[direction, delta[2], 0., dR, dR],
              "JB29–31 fixed axis and positive return sign", tol=3.e-8)

    # m!=0 does not ensure that the constrained lift exists.
    singular = A@(l*m/(l@l))
    full = np.vstack((np.column_stack((A, singular)), np.r_[l, m]))
    need(np.linalg.matrix_rank(full) == 2, "JB32 dependent physical rows")
    try:
        lift(A, singular, l, m)
    except ArithmeticError as error:
        need(str(error) == "singular constrained lift", "wrong rejection")
    else:
        raise ArithmeticError("JB32 accepted zero pivot")
    # Even with invertible physical rows and pivot, m=0 can kill the gain.
    flat = table.copy()
    flat[3] -= cross@flat
    L0, _ = lift(A, a_tau, dx@flat, p**3*(cross@flat))
    close(np.r_[dx@flat, 0.]@L0, 0., "JB32 additive table loses product row")
    lift(A, a_tau, np.zeros(2), m)  # a zero gradient is not a singular lift
    print(f"JB26–32: xi={xi:.8f}, Q={Q0:.8f}, m={m:.8f}, m_eff={pivot:.8f},"
          f" dJ/dR at fixed Q={gain:.8g}. GR_closed=false")


if __name__ == "__main__":
    gate = np.eye(8)
    gate[6:, 6:] = np.linalg.matrix_power(G, 8)
    word = np.column_stack([iz22(col, 0, 1, 2) for col in np.eye(8)])
    close(word, gate, "JB27 IZ22 all eight columns, including signed amplitudes")
    need(0 < gate[6, 6] < 1, "JB27 imperfect distinguishing flag")
    check(0.)
    check(gate[6, 6])
