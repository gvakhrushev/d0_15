"""JO7 overlaps on the full small RC1 router of JF3, one Spin column.

The square block below is a representative preserving both leaf Gram
matrices (actual state, passive direction). This tests the return and
registered moments, not the heat or duration of the expanded JO circuit.
"""
import numpy as np

from check_measured_ledger import (N, born, clock, close, cut_and_visits, mul,
                                   need, p, proj, sectors, slots, z)
from check_pointer_echo import check as pointer, power, v


def representative(m, w):
    """Retain 0 with its tail, 10 and the entire unused 11 address."""
    state = np.zeros_like(born)
    for sector, mass, returned in zip(sectors[:2], m, w):
        passive = mul(sector, born)
        axis = passive/np.linalg.norm(passive)
        # Rotate the event bit to obtain a perpendicular in the same sector.
        x, y = axis.reshape(2, 4)
        perpendicular = np.concatenate([-y, x])
        coeff = np.sqrt(returned/(passive @ passive))
        need(0 <= coeff**2 <= mass, "sector Gram matrix")
        state += coeff*axis+np.sqrt(mass-coeff**2)*perpendicular
    direction = born-state
    U = np.eye(8)-2*proj(direction)/(direction @ direction)
    close(mul(U, born), state, "actual square output")
    return U


def check(m, w):
    T = clock(representative(m, w))
    P, visits, coherent = cut_and_visits(T, m[1])
    leakage = mul(np.eye(N)-P, mul(T, P))
    F = mul(leakage.T, leakage)
    last = slots[-1]
    rho = visits[last, last]
    row = T[0, last]
    addresses = (slice(0, 16), slice(16, 32))
    actual = np.array([row[s] @ mul(rho[s, s], row[s]) for s in addresses])
    close(actual, w, "each recorded absolute root return")
    R = sum(w)
    h = sum(w/m)
    close(row @ mul(P[last, last], row), h, "normalized RC3 return")
    close(np.trace(mul(visits, F)), 1-R, "JF3 accumulated archive")
    close(np.trace(mul(P, mul(T[:, last], mul(rho, T[:, last].T)))), R,
          "one return without discarding the other addresses")
    bias = abs(m[1]-.5)
    need(abs(R-h/2) <= bias*h+1.e-12, "first moment stability")
    spec, vec = np.linalg.eigh(F)
    weights = np.sum(vec*mul(visits, vec), axis=0)
    # All visits enter, but powers with positive order see only the last one.
    close(weights.sum(), len(slots), "one density per stage")
    close(spec[-2:], [1-h, 1.], "two leakage eigenvalues")
    close(spec[:-2], 0., "no other leakage")
    for k in (1, 2, 3, 11, 127):
        moment = weights @ (spec**k)
        gap = 1-(1-h)**k
        close(moment, 1-(gap*R/h if h else 0.), "exact state-weighted moment")
        need(abs(moment-(1-gap/2)) <= bias*gap+1.e-12, "all orders stability")
    for rate in (z, .25):
        values = -np.log1p(-rate*spec)
        J = -np.log1p(-rate)-np.log1p(-rate*(1-h))
        close(values.sum(), J, "full determinant per Spin column")
        need(abs(weights @ values-J/2) <= bias*np.log1p(rate*h/(1-rate))+1.e-13,
             "state-weighted logarithm")
    # Only the registration creates entropy. Later isometries preserve it.
    H = -m @ np.log(m)
    for i, slot in enumerate(slots):
        eigen = np.linalg.eigvalsh(visits[slot, slot])
        live = eigen[eigen > 1.e-12]
        close(-live @ np.log(live), H if i >= 5 else 0., "single registration")
    need(-1.e-13 <= np.log(2)-H <= 4*bias**2+1.e-13, "entropy approaches log two")
    wrong = coherent @ mul(F, coherent)
    close(wrong, 1-sum(np.sqrt(w))**2, "failure to dephase the recorded labels")
    if R:
        need(abs(wrong-(1-R)) > .001, "coherent return differs")
    return h, R


def main():
    delta = power(5)[1, 0]**2
    keys = [power(i) for i in (1, 2, 4, 5)]
    for n in (8, 9):
        q = p**2+p**3*(power(n) @ v)[1]**2
        for b in (p**6, p**18, 0.):
            a_star = (1-delta)*(1+b)*(1+p**6)/4
            m1 = .5+b*(1-2*delta)*(q-.5)
            w = a_star**2*np.array([p**2, p**3])*np.array([1-q, q])**2
            h, _ = check(np.array([1-m1, m1]), w)
            if b == p**6:
                _, _, measured, physical = pointer(n, n, keys)
                close([m1, h], [measured, physical], "literal JO7 circuit")
    h, R = check(np.array([.8, .2]), np.array([.32, .02]))
    need(abs(R-h/2) > .08, "unequal masses are not a uniform occupation")
    check(np.array([.5, .5]), np.zeros(2))
    print("Measured RC1, JO7, single-pass archive, moments and logarithm. "
          "Unequal and coherent controls. GR_closed=false")


if __name__ == "__main__":
    main()
