"""JB39–42. Field secants on a two-bit bank, with no common support assumption.

The event rotations and nonlinear marks are finite test inputs. Neither
native synthesis nor the remaining physical costs follow from this check.
"""
from itertools import product

import numpy as np

from check_common_reader import (CX, G as gate, Z, close, mul, need, p, tensor,
                                 v as born, z)


bits = np.array(list(product((0., 1.), repeat=2)))
centre = np.full(2, p**2)
Y = np.array([.3, -.7])
omega = np.array([.7, -.1])
C, g = .126, .5
lo, hi = .064, .194
n = np.array([[p, p**2], [p**2, p]])
b = np.array([p**2, p**3])
old = np.array([.2, .7, .7, 1.])  # fixed spectrum of T_o


def marks(x):
    return np.array([x[0], (1+.4*x[0])*x[1]])


def decode(m):
    return np.array([m[0], m[1]/(1+.4*m[0])])


def preparations(s, shift):
    """Solve D(mean mark)=Y+s*shift, including both ends of the fibre."""
    table = np.array([marks(x) for x in Y+s*(bits-centre)])
    target = Y+s*shift
    x, y = centre+shift
    # The second decoded mean adds a times Cov(bit1, bit2) in bit units.
    a = .4*s/(1+.4*target[0])
    upper = min(x, y/(1+a*(1-x)))
    for fraction in (0., .19, .73, 1.):
        joint = upper*fraction
        u = (y-a*joint)/(1-a*x)
        pi = np.array([1-x-u+joint, u-joint, x-joint, joint])
        pi[abs(pi) < 1.e-15] = 0.
        close(pi.sum(), 1., "normalization")
        need(pi.min() >= 0., "feasible law")
        need((pi.min() == 0.) == (fraction in (0., 1.)), "boundary support")
        close(decode(pi@table), target, "nonlinear field at endpoint")
        d = np.linalg.norm(pi@bits-centre-shift)
        need(0 < d <= a/4, "mean of decoded marks would give a different field")
        yield pi, d


def response(Q):
    r0, r1 = np.sqrt(n)
    r, dr = (1-Q)*r0-Q*r1, -r0-r1
    f, df = (1-Q)*n[0]+Q*n[1], n[1]-n[0]
    return b@(r**2/f), b@(2*r*dr/f-r**2*df/f**2)


def price(h):
    return -np.log1p(z*(h*old-1)).sum()  # -log det N


def calibration():
    h, slope = response(C)
    W = (z*old/(1-z+z*h*old)).sum()
    gain = -W*slope
    need(gain > 0 and response(lo)[1] < slope < response(hi)[1] < 0, "strict gain")
    step = 1.e-5
    secant = (price(response(C+step)[0])-price(response(C-step)[0]))/(2*step)
    close(secant/gain, 1., "central derivative of log determinant", 1.e-9)
    # h'' is a sum of positive terms with affine denominators cubed.
    # Thus |h'| is largest at lo. N >= (1-z)I bounds both terms of J''.
    r0, r1 = np.sqrt(n)
    fmin = np.minimum(*[(1-q)*n[0]+q*n[1] for q in (lo, hi)])
    h2 = 2*b@((r0*r1*(r0+r1))**2/fmin**3)
    w = z*old/(1-z)
    M = (w@w)*response(lo)[1]**2+w.sum()*h2
    return gain, M


def null_test(state, j):
    """Alternative to the final E0, using the still untouched tail as helper."""
    columns = np.einsum("wit,t->wi", state.reshape(8, 2, 2), born)
    diff = columns[:, 0]-columns[:, 1]
    read = tensor(gate.T@Z, gate)@CX@tensor(np.eye(2), gate.T)
    branch = mul(state, read.T)[:, 1]
    close(branch, born.prod()*diff, "JB39 alternative 01 branch")
    failure = branch-j*(j@branch)
    close(branch@branch, (born.prod()*(born[0]-born[1]))**2, "JB39 difference norm")
    return columns, failure@failure


def columns(pi, table, angle):
    """Prepare SAM, rotate the event, execute CX, Z, B* and the real E0 tail."""
    j = tensor(born, born, born)
    axis = tensor(born, born)-np.sqrt(pi)
    load = np.eye(4)-2*np.outer(axis, axis)/(axis@axis)
    bank = np.zeros((8, 8))
    for i, Q in enumerate(table):
        u, w = np.sqrt(1-Q), np.sqrt(Q)
        bank[2*i:2*i+2, 2*i:2*i+2] = np.array([[u, -w], [w, u]])@gate.T
    A = mul(bank, tensor(load, np.eye(2)))
    # Rotate two unused axes independently of the preparation.
    frame = tensor(gate, gate, gate)
    R = np.eye(8)
    u, w = np.cos(angle), np.sin(angle)
    R[1:3, 1:3] = [[u, -w], [w, u]]
    B = mul(mul(A, frame), mul(R, frame.T))
    close(mul(B.T, B), np.eye(8), "orthogonal return")
    close(mul(B.T, mul(A, j)), j, "calibration on j")
    need(np.linalg.norm(A-B) > .1, "distinct reverse")
    state = tensor(mul(A, j), born, born)
    state = mul(tensor(np.eye(4), CX, np.eye(2)), state)
    state = mul(mul(B.T, tensor(np.eye(4), Z)), state.reshape(8, 4))
    f = (state.reshape(8, 2, 2)**2).sum(axis=(0, 2))
    Q = pi@table
    close(f, np.array([1-Q, Q])@n, "one original noisy report")
    work, eta = null_test(state, j)
    need(eta < 1.e-24, "JB39 zero failure")
    close(j@work, (1-Q)*np.sqrt(n[0])-Q*np.sqrt(n[1]), "JB40 signed columns")
    # A final rotation that moves j preserves both masses but fails JB39.
    displaced, failure = null_test(mul(tensor(Z, np.eye(4)), state), j)
    close((displaced**2).sum(axis=0), f, "unchanged reports")
    need(failure > .001, "uncalibrated return detected")
    encode = CX@tensor(np.eye(2), gate)@CX
    final = mul(state, encode.T).reshape(8, 2, 2)
    close(final[:, 1, 1], 0., "no 11")
    h = (born**2)@((j@np.einsum("wit,t->wi", final, born))**2/f)
    close(h, response(Q)[0], "JB40 calibrated return including unread tail")
    return h


def check(s, t, v, gain, M):
    gs = g*s
    error = .1*gs*s*np.array([1., -1., -1., 1.])
    delta = max(abs(error))
    table = C+gs*((bits-centre)@omega)+error
    need(lo <= min(table) <= max(table) <= hi, "regular strip")
    target = omega@v
    ends = []
    for sign in (-1, 1):
        rows = []
        for pi, d in preparations(s, sign*t*v):
            h = columns(pi, table, .83*sign)
            close(columns(pi, table, -.4*sign), h, "independent return angle")
            rows.append((pi, d, price(h)))
        ends.append(rows)
    worst = 0.
    for minus, plus in product(*ends):
        D = delta+gs*np.linalg.norm(omega)*max(minus[1], plus[1])
        for sign, (pi, _, _) in zip((-1, 1), (minus, plus)):
            need(abs(pi@table-(C+sign*gs*t*target)) <= D, "event error")
        observed = (plus[2]-minus[2])/(2*gain*gs*t)
        bound = D/(gs*t)+M*(gs*t*abs(target)+D)**2/(2*gain*gs*t)
        need(abs(observed-target) <= bound, "field secant bound")
        worst = max(worst, bound)
    # Same table and field step, opposite extreme preparations.
    left, right = ends[0][-1], ends[1][0]
    need(np.any((left[0] == 0.) != (right[0] == 0.)), "different supports")
    if t <= delta/gs:
        need(target > 0 and right[2] < left[2], "too small a step reverses the sign")
    return worst


def main():
    gain, M = calibration()
    for v in (np.array([.8, .6]), np.array([-.6, .8])):
        previous = .05
        for level in range(4):
            bound = check(.01/4**level, .06/2**level, v, gain, M)
            need(bound < previous, "shrinking normalized error")
            previous = bound
    for t in (.001, .0005):
        check(.01, t, np.array([.8, .6]), gain, M)
    print("JB39–42 calibrated columns, nonlinear field secants and sign reversal OK. GR_closed=false")


if __name__ == "__main__":
    main()
