"""Weighted terminal trace on JC1. Real stationary completions and both resonances.

The continuous orthogonal matrices are tests of the derivative, not a claim
of exact native synthesis or of an absolute terminal price.
"""
from itertools import combinations, product
from math import sqrt
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import G, close, mul, need, p, proj, tensor, v, z


low, high = (p**2+p**3*Q for Q in (.064, .194))
zero, one = np.eye(2)
w = G[:, 1]
born = tensor(v, v, v)  # WORK, head, tail
I = np.eye(8)
j0, j1 = tensor(v, zero, v), tensor(v, one, zero)
dark = tensor(v, zero, w)
frame = tensor(G, np.eye(2), w[:, None])
P = mul(frame, frame.T)


def complete(Y, D, sign, relative, swap):
    """Signed polar completion on the tail defect with a free orientation column."""
    F = mul(I-proj(Y), mul(D, frame))
    gram = mul(F.T, F)
    # Only the first two rows couple, because WORK is v on both outputs.
    values, axes = np.linalg.eigh(gram[:2, :2])
    need(min(values) > 0., "nonsingular active Gram")
    K = np.diag(np.sqrt(np.diag(gram)))
    K[:2, :2] = mul(axes*(np.sqrt(values)*[relative, 1]), axes.T)
    if swap:
        close(gram[:2, :2], values[0]*np.eye(2), "degenerate pair")
        K[:2, :2] = sqrt(values[0])*np.eye(2)[::-1]
    K *= sign
    close(mul(K, K), gram, "signed square root")
    V = mul(F, np.linalg.inv(K))
    domain = np.column_stack((born, frame))
    image = np.column_stack((Y, V))
    left = np.linalg.qr(image, mode="complete")[0][:, 5:]
    right = np.linalg.qr(domain, mode="complete")[0][:, 5:]
    U = mul(left, right.T)+mul(image, domain.T)
    if np.linalg.det(U) < 0:
        U -= 2*np.outer(left[:, 0], right[:, 0])
    close(mul(U.T, U), I, "completion is orthogonal")
    close(mul(U, born), Y, "actual preparation")
    # All completion variations U X for X skew with X born=0.
    H = mul(mul(P, mul(D, U)), I-proj(born))
    close(H, H.T, "all fixed-column derivatives")
    return U


def rows(k, q, t, sign=1, relative=1, swap=False):
    """t=sin(theta), a=t^2. Differentiate the full trace and JC2."""
    k0, k1, k2 = k
    D = tensor(np.eye(2), np.diag([k0, k0, k1, k2]))
    c = sqrt(1-t*t)
    u0 = c*j0+t*dark
    Y = sqrt(1-q)*u0+sqrt(q)*j1
    U = complete(Y, D, sign, relative, swap)
    W = 4*z/(1-z+z*(p*c*c+p**3))

    def trace(dU):
        return np.trace(mul(P, mul(D, dU)))

    def rotate(x, y):
        return np.outer(x, y)-np.outer(y, x)

    dq = -u0/(2*sqrt(1-q))+j1/(2*sqrt(q))
    radial = trace(mul(rotate(dq, Y), U))
    turn = trace(mul(rotate(dark, j0), U))
    feedback = 2*W*p*c*t
    for indices in ([0, 1, 4, 5], [2, 6]):
        for i, j in combinations(indices, 2):
            X = rotate(I[i], I[j])
            dtheta = (c*dark-t*j0)@mul(X, u0)
            close(trace(mul(X, U)), turn*dtheta, "sector derivative")
            dh = 2*p*c*(j0@mul(X, u0))+2*p**3*(j1@mul(X, j1))
            close(-W*dh, feedback*dtheta, "sector feedback")
    A, b, e = k0**2, p**2*k1**2, p*k2**2
    B = b+e
    # A second calculation uses the two active squared singular values.
    root = sqrt(A*(B-b*q-B*(1-q)*t*t))
    if not swap:
        S = sqrt(A+B-A*(1-q)*t*t-b*q+2*root)
        if relative < 0:
            # Rationalize the singular-value difference near a collision.
            gap = A*(1-(1-q)*t*t)-(B-b*q)
            S = np.hypot(gap, 2*sqrt(A*b*q*(1-q))*t)/S
        expected = sign*np.array([A*t*t-b+relative*A*(B*t*t-b)/root,
                                  -2*A*(1-q)*t*c*(1+relative*B/root)])/(2*S)
        close([radial, turn], expected, "two active singular values")
    return radial, turn, feedback


def safe():
    # Integer powers of p. Bound all exponents by their closest contenders.
    # q=p^(2j+1)/(1-p^(2i))^2 after inversion if i<0.
    need(p**3/(1-p**4)**2 < low < high < p, "first resonance excluded")
    close(p**3/(1-p**2)**2, p, "i=1 boundary")
    # 1=p^(2i+1)+p^(2j)*(1-q). Check j<0, j=0, j>0.
    need((1-high)/p**2 > 1 and p**3 < low and p+p**2*(1-low) < 1,
         "second resonance excluded")
    for k, q, sign, relative in product(((1., p, p), (1., 1., 1.), (.81, .66, .94)),
                                        (low, .417, high), (-1, 1), (-1, 1)):
        for t in (0., 1.):
            radial, turn, feedback = rows(k, q, t, sign, relative)
            close([turn, feedback], 0., "stationary sector endpoints")
            need(abs(radial) > .001, "nonzero radial response")
        rows(k, q, .6, sign, relative)
    radial, turn, _ = rows((1., 1., 1.), .417, p)
    close(radial, 0., "interior radial zero")
    need(abs(turn) > .1, "interior sector detects the zero")


def resonances():
    q = 1/(4*p)
    need(low < q < high, "first resonance in JC1")
    for sign in (-1, 1):
        close(rows((1., sqrt(p), p), q, 1., sign, -1), 0., "first resonance")
    k = (1., p**(-1.5), p**2.5)
    q = p**2+p**7
    need(low < q < high, "second resonance in JC1")
    radial, turn, feedback = rows(k, q, 0., swap=True)
    close([radial, feedback], 0., "degenerate completion")
    need(abs(turn) > .1, "sector response at exact degeneracy")
    # Approach the collision along the negative difference of singular values.
    # gamma is chosen to kill the complete internal derivative of J+gamma*Phi.
    limit = sqrt(p**2*k[1]**2*q*(1-q))
    previous = 1.
    for t in (.02, .002, .0002):
        radial, turn, feedback = rows(k, q, t, -1, -1)
        gamma = -feedback/turn
        close(turn+feedback/gamma, 0., "joint stationary sector")
        need(0 < gamma < .001*t and abs(radial) < .2*previous,
             "vanishing normalized radial response")
        need(abs(turn+limit) < 2*t*t, "nonzero limiting sector derivative")
        previous = abs(radial)


if __name__ == "__main__":
    safe()
    resonances()
    print("JC1 weighted trace, both signs, integral powers and two resonances OK. GR_closed=false")
