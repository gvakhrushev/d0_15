"""Masked NPS2 registration on e,r,t,c. The physical flag |0> is named B=1.

All four original parity registers retain their signs. The last WORK bit c
stays in the computational basis, with no final G. Entropies are in nats.
"""
import numpy as np

from check_binary_seal import bits, inverse
from check_marked_input import CX, G, close, entropy, mul, need, p, power, tensor, v
from check_sealed_register import clock, d, passive, references, rows


def seal(clean, dirty):
    # Desired rotations in units of 2 theta: zero for c=1 and integer
    # multiples of 16 on c=0. Every inverse Walsh coefficient is integral.
    u = bits(4)
    H = 1 - 2*((u @ u.T) % 2)
    mask = (1-u[:, -1])*np.where(u[:, :-1].any(axis=1), dirty, clean)
    coeff = H @ mask
    need(np.array_equal(H @ coeff, d*mask), "integer Walsh angles")
    ket = np.tile(mul(inverse, v), (d, 1))
    flip = np.stack([CX[:2, :2], CX[2:, 2:]])
    for a, word in zip(coeff, u):
        # One CX per group parity represents k successive controls using
        # the unchanged source bits. Power by squaring shortens only the test.
        controls = np.flatnonzero(word)
        for i in controls:
            ket = np.einsum("nij,nj->ni", flip[u[:, i]], ket)
        R = np.linalg.matrix_power(G if a >= 0 else inverse, 2*abs(int(a)))
        ket = mul(R, ket.T).T
        for i in controls[::-1]:
            ket = np.einsum("nij,nj->ni", flip[u[:, i]], ket)
    # Exact identity for zero exponent. Do not count floating roundoff
    # as a new occupied direction of the cut.
    angle = 2*d*mask*np.arctan2(G[1, 0], G[0, 0])
    target = np.stack([np.sin(angle), np.cos(angle)])
    close(ket.T[::-1], target, "native controlled flag", 2.e-10)
    return target


def law(q, b, tau, eps):
    """Unconditional NPS2 law M, with the clean-column correction g F."""
    s = (1+b)/2
    h = .5+b*b*(q-.5)
    g = s**4*(tau-eps)

    def split(M, F):
        A = s*eps*M + g*F
        D = s*M - A
        return np.array([[D[0], 0., D[1], D[2]],
                         [A[0], (1-s)*M[0], A[1]+(1-s)*M[1], A[2]+(1-s)*M[2]]])

    M = np.array([1-h, h*s, h*(1-s)])
    masses = split(M, np.array([1-q, q, 0.]))
    response = split(b*b*np.array([-1., s, 1-s]), np.array([-1., 1., 0.]))
    return masses, response, g


def actual(A, flag, k):
    cols, derivative, q, dq = clock(A)
    # Undo only the final G on c. No other operation uses c in the bank.
    remove = tensor(np.eye(8), G.T)
    cols, derivative = mul(remove, cols), mul(remove, derivative)
    weights, overlaps = references(k)
    b = p**(3*k)
    tau, eps = flag[1, 0]**2, flag[1, 2]**2
    masses, slope, g = law(q, b, tau, eps)
    joint, direction, amplitude = (np.zeros((2, 4)) for _ in range(3))
    for i, idx in enumerate(rows):
        for B in (0, 1):
            w = weights*flag[B]**2
            joint[B, i] = np.sum(cols[idx]**2, axis=0) @ w
            direction[B, i] = 2*np.sum(cols[idx]*derivative[idx], axis=0) @ w
            amplitude[B, i] = v[1-B]*(passive[idx] @ mul(cols[idx], flag[B]*overlaps))
    close(joint, masses, "complete distribution")
    close(direction, dq*slope, "actual forward and reverse rotations")
    close(joint.sum(), 1., "no postselection")
    occupied = masses > 0
    need(occupied.sum() == 7 and not occupied[0, 1], "only B=0,01 forbidden")
    close(joint[0, 1], 0., "c=1 forces B=1")
    # Both flag bands contribute on the clean c=0 column, even though
    # every other reference string has zero passive contraction.
    scale = p**(12*k+1)
    raw = np.array([passive[idx] @ cols[idx, 0] for idx in rows])
    close(raw[[1, 3]], 0., "no passive numerator at 01 or 11")
    h = np.sum(amplitude[occupied]**2/joint[occupied])
    for B in (0, 1):
        close(amplitude[B]/np.sqrt(scale), v[1-B]*flag[B, 0]*raw/np.sqrt(p),
              "passive amplitude at each label")
    valid = [0, 2]
    factor = p*tau/masses[1, valid] + p**2*(1-tau)/masses[0, valid]
    close(h/scale, raw[valid]**2 @ factor/p, "RC3 normalized by actual masses")
    need(0 < h/scale <= 1/weights[0], "uniform passive return bound")
    return q, b, g, masses, slope


def response(b, g, masses, slope, limit):
    occupied = masses > 0
    # Four-cell exchange and a signed background of total variation b^2.
    exchange = g*np.array([[1., 0., -1., 0.], [-1., 0., 1., 0.]])
    close(np.sum(abs(slope-exchange))/2, b*b, "remaining signed mass")
    tv = np.sum(abs(slope))/2
    need(tv <= 2*g+b*b+1.e-14, "arbitrary fixed joint charge")
    z = masses[occupied]
    signal = slope[occupied] @ np.log(z)
    ratio = (masses[1, 2]*masses[0, 0])/(masses[1, 0]*masses[0, 2])
    lower = g*np.log(ratio) - b*b*np.log(max(z)/min(z))
    need(signal >= lower-1.e-14, "negative joint entropy slope")
    # The adversarial table attaining the worst possible slope among
    # all tables with oscillation <= limit on the same output alphabet.
    tariff = np.where(slope < 0, limit, 0.)
    close(np.sum(tariff*slope), -limit*tv, "sharp bounded charge")
    need(lower > limit*(2*g+b*b), "signal beats every bounded test tariff")
    need(signal-(signal/tv+1)*tv < 0, "no fixed setting beats unbounded charges")
    return signal/tv


def check(clean, dirty, k, limit):
    marker = seal(clean, dirty)
    tau, eps = marker[1, 0]**2, marker[1, 2]**2
    need(0 < eps < tau <= 1, "strict false positives and clean gain")
    b = p**(3*k)
    P0, dP0, g = law(.39, b, tau, eps)
    worst = response(b, g, P0, dP0, limit)
    # All masses are affine on the whole collar, and the support stays
    # fixed. Hence d²(-H)/dq² = sum_i P_i'^2/P_i > 0, and TV is constant.
    right = law(.44, b, tau, eps)[0]
    close(right, P0+.05*dP0, "affine law on the collar")
    need(np.array_equal(right > 0, P0 > 0), "fixed support")
    for n in (3, 4, 8, 9):
        q, b, g, P, dP = actual(power(G, n), marker, k)
        close(dP, dP0, "constant derivative on the collar")
        need(.39 <= q <= .44 and response(b, g, P, dP, limit) >= worst,
             "endpoint lower bound at native powers")
        step = 1.e-5
        plus, minus = (law(q+x, b, tau, eps)[0] for x in (step, -step))
        measured = (entropy(minus.ravel())-entropy(plus.ravel()))/(2*step)
        close(measured, dP[P > 0] @ np.log(P[P > 0]), "direct entropy response", 1.e-9)
    print(f"k={k}, tau={tau:.9g}, epsilon={eps:.9g}, min slope/TV={worst:.6f}")


if __name__ == "__main__":
    check(0, 7, 4, 1.)
    check(7, 9308, 8, 5.)
    print("Masked registration, both flag bands and worst fixed joint charge. GR_closed=false")
