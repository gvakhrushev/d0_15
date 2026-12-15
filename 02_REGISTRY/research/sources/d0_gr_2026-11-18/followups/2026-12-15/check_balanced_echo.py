"""Balanced NPS2 echo. Exact Q(sqrt(p)) amplitudes and two independent legs.

The original y registers remain coherent. No Z signs act on them. One
additional G|u> per WORK wire is retained without a readout.
"""
from itertools import product

import numpy as np
import sympy as sp

from check_local_reference import a, amplitude, need, one, p, zero


I = np.array([[one, zero], [zero, one]], dtype=object)
G = np.array([[a, -p], [p, a]], dtype=object)
Z = np.array([[one, zero], [zero, -one]], dtype=object)
J = np.array([[zero, -one], [one, zero]], dtype=object)
v = G[:, 0]
CX = np.kron(I, I)[[0, 1, 3, 2]]
W = np.kron(G, G)
j = W[:, 0]
mu = (p**2, p**3)
b = p**6
s = (one+b)/2
alpha = s*s
weights = np.array([alpha, s*(one-s), s*(one-s), (one-s)**2], dtype=object)


def bank(n):
    R = np.linalg.matrix_power(G, n)
    F = np.kron(R.T @ Z, I) @ CX @ np.kron(R, I)
    gen = np.kron(J, I)
    return F, F @ gen - gen @ F


def physical(F, B):
    """Every k=2 reference word, both full WORK wires and the untouched witnesses."""
    blank = Z @ G @ Z @ v
    need(np.array_equal(blank, I[:, 0]), "fresh copy wire")
    tag = CX @ np.kron(I, G) @ CX
    witness = W.T @ j
    need(np.array_equal(witness, np.kron(I[:, 0], I[:, 0])), "passive projector")
    mass, amp, bare = ([zero, zero] for _ in range(3))
    for y in product((0, 1), repeat=4):
        u = 2*(y[0] ^ y[1]) + (y[2] ^ y[3])
        # The same parity obtained by CX into a blank target is used
        # twice, once for WORK and once for an independent witness wire.
        output = np.kron(F @ W[:, u], blank).reshape(2, 4)
        copied = (output @ CX.T).reshape(4, 2)
        state = np.kron(B.T @ copied, v) @ tag.T
        need(all(x == zero for x in state[:, 3]), "no 11")
        for i in range(2):
            leaf = state[:, 2*i:2*i+2]
            prob = amplitude(y)**2
            mass[i] += prob*(leaf.ravel() @ leaf.ravel())
            # The two appearances of amplitude(y) come from preparation
            # and passive compression. Normalization occurs after summing.
            term = prob*v[i]*(j @ leaf @ v)
            amp[i] += witness[u]*term
            bare[i] += term
    return mass, amp, bare


def formula(F, B):
    mass, amp, bare = physical(F, B)
    forward, reverse = F @ j, B @ j
    for i in range(2):
        cols = (F @ W)[i::2]
        need(mass[i] == weights @ np.sum(cols*cols, axis=0), "full mixed mass")
        overlap = forward[i::2] @ reverse[i::2]
        need(amp[i] == alpha*a*v[i]*overlap, "passive amplitude")
        need(amp[i]**2 == alpha**2*mu[i]*overlap**2, "squared return numerator")
    need(sum(mass, zero) == one, "exhaustive 0/10")

    def value(row):
        return sum((x*x/m for x, m in zip(row, mass)), zero)

    return value(amp), value(bare), mass


def check_finite():
    F, X = bank(8)
    q = (F @ j)[1::2] @ (F @ j)[1::2]
    dq = 2*((X @ j)[1::2] @ (F @ j)[1::2])
    h, bare, mass = formula(F, F)
    need(h != bare, "omitting the witnesses changes h")
    need(mass[1] == (one-b*b)/2+b*b*q, "finite k NPS2 background")
    need(dq != zero, "nonzero event direction")
    ratio = [(one-q)/mass[0], q/mass[1]]
    A = mu[0]*ratio[0]-mu[1]*ratio[1]
    D = mu[0]*ratio[0]**2-mu[1]*ratio[1]**2
    coeff = mu[0]*(one-q)/mass[0]**2-mu[1]*q/mass[1]**2
    need(A-b*b*D == (one-b*b)*coeff/2, "forward gain including the denominator")
    need(h == alpha**2*(mu[0]*ratio[0]*(one-q)+mu[1]*ratio[1]*q), "matched h")
    for forward, reverse in ((True, False), (False, True), (True, True)):
        dF = X if forward else X-X
        dB = X if reverse else X-X
        dh = zero
        for i, m in enumerate(mass):
            U, dU = (F @ W)[i::2], (dF @ W)[i::2]
            x, dx, dy = U[:, 0], dU[:, 0], (dB @ j)[i::2]
            dm = 2*(weights @ np.sum(U*dU, axis=0))
            du = (dx @ x)+(x @ dy)
            dh += mu[i]*(2*ratio[i]*du-ratio[i]**2*dm)
        want = (-A+D*b*b if forward else zero) + (-A if reverse else zero)
        need(dh == dq*want, "separate finite d h / alpha^2")
    # A free sector rotation in B leaves the head law unchanged but
    # destroys the return at a quarter turn on the unobserved event.
    wrong = np.kron(J, I) @ F
    loss, _, same = formula(F, wrong)
    need(same == mass and loss == zero and h != zero, "unmatched independent reverse")
    need(formula(F, bank(9)[0])[0] != h, "distinct physical NPS2 legs")


def symbolic():
    # Arbitrary width n at the uniform limit. The two marginal derivatives
    # of |<P_i Bj,P_i Fj>|^2 at matching are q_i*dq_i on each side.
    n, q, x, y, z = sp.symbols("n q x y z", positive=True)
    g = (sp.sqrt(5)-1)/2
    same = 2*4**(-n)*(g**2*(1-q)**2+g**3*q**2)
    dh = 2*4**(-n)*(g**3*q-g**2*(1-q))*(x+y)
    need(sp.simplify(dh-same.diff(q)*(x+y)/2) == 0, "arbitrary n matched slope")
    need(sp.simplify(g**2*(1-q)-g**3*q-g*(g-q)) == 0, "threshold q=p")
    price = -sp.log(1-z)-sp.log(1-z+z*same)
    need(sp.simplify(price.diff(q)*(x+y)/2+z*dh/(1-z+z*same)) == 0,
         "independent RC3 price derivatives")
    need(dh.subs(y, -x) == 0, "opposite legs can cancel the entire slope")
    # On the stated collar and k >= 2, |m_i-1/2| <= p^12/2 < .01.
    # Compare both gains after dividing by mu_0; mu_1/mu_0=p.
    need(g**12/2 < sp.Rational(1, 100), "finite background bound")
    for exponent in (1, 2):
        need(56*49**exponent > g*44*51**exponent, "strict reverse and forward gains")


if __name__ == "__main__":
    symbolic()
    check_finite()
    print("Balanced JA90 echo, k=n=2 exact and uniform n symbolic. "
          "No-witness and independent-reverse controls. GR_closed=false")
