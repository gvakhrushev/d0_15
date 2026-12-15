"""Uniform adjacent-harmonic bound for the unweighted measured clock.

The threshold estimate uses rational inequalities. The separate numerical
test compares finite walk prefixes to the infinite squared resolvent on
K(9,11,13). It does not assume stationarity or a physical price rule.
"""
from fractions import Fraction as F

import numpy as np

from check_first_response import close, need, p, scene


N = 256
parts = (9, 11, 13)
tilt = 13  # store tilt^n times each coefficient, including in the resolvent


def uniform_bound():
    """Jensen with exp(-t)=39/40, then delete one positive temporal step."""
    upper = F(619, 1000)
    need(upper**2+upper > 1, "p below the rational upper bound")
    need(1/(1-upper) < F(21, 8), "resolvent scaling")
    need(22*(1/upper-1)+2 > 15, "unshifted spectrum")
    y = 1-F(21, 320)
    need(15*y > 14 and upper*40/39 < 1, "tilted spectrum and convergence")
    # H_n(d) = -f'_n(d) = r^n (n+d/s)/s^2, s^2=d^2-4.
    # -d (ln H_n)' = n d/s + 2 d²/s² + 4 d / (s³(n+d/s)).
    slope = F(81, 80)
    need(F(14**2, 14**2-4) < slope**2, "bound on d/s")
    need(2*slope**2+F(4, 14**2-4) < 3, "constant derivative terms")
    # 2 ln(26/22) <= 4/11. Trapezoidal upper bound on -ln y.
    log_bound = (1-y)*(1+1/y)/2
    # The right side decreases with n >= N. The p^-2 prefactor in F_n
    # accounts for +2 in the step deletion bound.
    expectation = 40*(F(4, 11*N)+(slope+F(3, N))*log_bound)
    ratio = upper*expectation/22
    need(ratio < F(2, 25), "uniform ratio below .08")
    # Without truncation the divided differences are positive mixtures
    # of H_n. For d>15, r<1/14 and H_{n+1}/H_n <= r(1+1/n).
    need(F(15)-F(1, 14) > 14 and (1+F(1, N))**2/14 < F(2, 25),
         "direct full resolvent bound")
    return ratio


def blocks():
    """The three constant-on-part vectors and their zero-sum complements."""
    _, c, B = scene(parts)
    Q = np.repeat(np.eye(3), parts, axis=0)/np.sqrt(parts)
    small = np.einsum("ia,ij,jb->ab", Q, B, Q)
    diagonal = c[np.cumsum(parts)-1]
    close(np.einsum("ia,ab,jb->ij", Q, small, Q), B, "scene block reduction")
    close(np.repeat(diagonal, parts), c, "constant temporal weights")
    return small, diagonal


def full(n, B, c):
    """Squared resolvent coefficient from all 33 eigenmodes."""
    q = 1/c
    D = np.diag(q/p)-np.sqrt(np.outer(q, q))*B
    d, axes = np.linalg.eigh(D)
    need(min(d) > 15, "scene resolvent is outside the cut")
    Q = np.einsum("ia,i,ib->ab", axes, q, axes)

    def f(x):
        s = np.sqrt(x*x-4)
        value = (2*tilt/(x+s))**n/s
        return value, value*(n+x/s)/s

    values, H = f(d)
    result = np.sum(np.diag(Q)**2*H)
    for i in range(3):
        for j in range(i):
            result += 2*Q[i, j]**2*(values[j]-values[i])/(d[i]-d[j])
    result += np.sum((np.array(parts)-1)*q*q*f(q/p)[1])
    return result/p**2


def step(values, c):
    """Temporal part of the Laurent recurrence, keeping only n >= 0."""
    out = np.zeros_like(values)
    out[1:] = tilt*values[:-1]
    out[:-1] += values[1:]/tilt
    # At n=0 the contributions from -1 and +1 are equal before scaling.
    out[0] *= 2
    return out*c


def walks(B, c):
    """Independently accumulate every truncation through order 1152."""
    stop = 1152
    orders = np.array([12, N, N+1, N+24])
    target = np.array([full(n, B, c) for n in orders])
    adjacent = np.array([full(n+1, B, c) for n in orders])
    matrix = np.zeros((stop+1, 3, 3))
    scalar = np.zeros((stop+1, 3))
    matrix[0], scalar[0] = np.eye(3), 1.
    mass = np.zeros(len(orders))
    moment = np.zeros_like(mass)
    next_mass = np.zeros_like(mass)
    previous = np.zeros_like(mass)
    for length in range(1, stop+1):
        sl = slice(0, length+1)
        block = matrix[sl]
        matrix[sl] = p*(np.einsum("ij,kjl->kil", B, block)+step(block, c[:, None]))
        scalar[sl] = p*step(scalar[sl], c)
        walk = np.trace(matrix, axis1=1, axis2=2) + np.sum(
            scalar*(np.array(parts)-1), axis=1)
        current = (length+1)*walk[orders]
        neighbor = (length+1)*walk[orders+1]
        # Delete a marked positive step. Multiplication by tilt restores
        # the different scaling on the two sides.
        bound = tilt*p*(length+1)*previous/(22*(orders+1))
        need(np.all(neighbor <= bound*(1+2.e-12)), "marked-step inequality")
        previous = current
        mass += current
        moment += length*current
        next_mass += neighbor
        need(np.all((orders[1:]+1)*next_mass[1:] <= .08*tilt*orders[1:]*mass[1:]),
             "all tested sharp horizons")
    close(mass/target, 1., "walk sum vs squared resolvent", 2.e-10)
    close(next_mass/adjacent, 1., "next harmonic vs squared resolvent", 2.e-10)
    need(np.all((moment[1:]/mass[1:]+2)/orders[1:] < 2.8), "full mean lengths")
    return (N+1)*adjacent[1]/(N*target[1]*tilt)


if __name__ == "__main__":
    bound = uniform_bound()
    measured = walks(*blocks())
    print(f"n >= {N} uniform bound {bound} < .08, full ratio at {N} = {measured:.9f}. "
          "GR_closed=false")
