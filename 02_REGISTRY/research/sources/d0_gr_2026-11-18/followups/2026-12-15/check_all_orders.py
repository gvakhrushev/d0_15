"""Schur reduction of the marked clock at and beyond the first response.

Use the entire measured clock, unequal stage weights and both Hodge grades.
All series below are finite coefficient arrays at infinity, not evaluations
at large spectral parameter. The auxiliary cycles have zero U derivative.
"""
import numpy as np

from check_first_response import (I, L, N, P, close, first, mul, need, p, paid,
                                  recovered, scene, sectors, slots, tensor, v)
from check_common_reader import G, proj


def chains(weights, order):
    """A,B,C are the outgoing, incoming and crossing Green coefficients."""
    w = G[:, 1]
    J = (proj(tensor(v, v, v)), proj(tensor(w, v, v)),
         tensor(np.eye(2), proj(w), proj(v)), P)
    close(sum(J), I, "G3 all birth details")
    alpha, beta = weights[5], weights[4]
    A, B, C = np.zeros((3, order+1, 8, 8))
    for j, label in enumerate(J):
        # Centre 5 -> router children 6 -> helper 7 -> CX 8 -> j -> ... -> 4.
        s = weights[[6, 7, 8, *range(j, 5)]]
        H = np.diag(1-s*s)+np.diag(s[:-1], 1)+np.diag(s[:-1], -1)
        power = np.eye(len(s))
        for k in range(1, order+1):
            A[k] += alpha**2*power[0, 0]*label
            B[k] += beta**2*power[-1, -1]*label
            C[k] += alpha*beta*power[0, -1]*label
            power = mul(H, power)
    close(C[:L-1], 0., "no earlier crossing")
    close(C[L-1], np.prod(weights[3:])*P, "shortest birth chain")
    return A, B, C


def reduced(U, K, weights, order):
    """Return the matrix pairing with dU for each d(2 Tr R^k)."""
    A, B, C = chains(weights, order)
    D = np.zeros_like(A)
    D[0] = I-weights[5]**2*mul(K, K)
    for i in range(1, order+1):
        cross = mul(U, mul(C[i], K))
        D[i] = mul(K, mul(A[i], K))+mul(U, mul(B[i], U.T))+cross+cross.T
    # Invert t I - sum D_i t^{-i}. Include all repeated passages.
    inv = np.zeros_like(A)
    inv[1] = I
    for k in range(2, order+1):
        inv[k] = sum(mul(D[i], inv[k-1-i]) for i in range(k-1))
    returning, crossing = np.zeros((2, order+1, 8, 8))
    for k in range(2, order+1):
        for i in range(1, k):
            returning[k] += 4*k*mul(mul(B[i], U.T), inv[k-i])
            crossing[k] += 4*k*mul(mul(C[i], K), inv[k-i])
    return returning, crossing


def direct(R, weights, order):
    # The only moving block of X is X[5,4]=s4 U first. X*X is fixed.
    # Thus d(2 Tr R^k)=4 k s4 Tr(first (R^{k-1})[4,5] dU).
    raw = np.zeros((order+1, 8, 8))
    power = np.eye(N)[:, slots[5]]
    for k in range(1, order+1):
        raw[k] = 4*k*weights[4]*mul(first, power[slots[4]])
        power = mul(R, power)
    return raw


def scene_coefficients(f):
    """h(t)=Tr_33 |f(B_s+t C_s)|² with the original scene. No commutation."""
    E, c, B = scene((9, 11, 13))
    need(len(E) == 359, "G14 additional modes")
    coeff = np.convolve(f, np.conj(f)).real
    h = np.zeros_like(coeff)
    powers = [np.eye(33)]
    for coefficient in coeff:
        for k, value in enumerate(powers):
            h[k] += coefficient*np.trace(value)
        old = powers
        powers = [mul(B, value) for value in old]+[np.zeros_like(B)]
        for i, value in enumerate(old):
            powers[i+1] += c[:, None]*value
    close(h[-1]/(abs(f[-1])**2*sum(c**(len(h)-1))), 1., "top scene term")
    return h


def check():
    U, q = recovered(8)
    # A proper rotation on unprepared columns. Keep the whole prepared
    # state and use a completion with nonzero radial response already at L.
    born = tensor(v, v, v)
    state = mul(U, born)
    for index in (3, 4):
        z = I[index]-born[index]*born
        U = mul(U, I-2*proj(z)/np.vdot(z, z))
    close(mul(U, born), state, "same prepared LC1 column")
    costs = (1., p, .82)
    weights = np.array([.83, .61, 1.1, .92, .86, .88, .78, .98, .99])
    K = sum(k*E for k, E in zip(costs, sectors))
    R, _, _ = paid(U, costs, weights)
    order = 2*L+4
    raw = direct(R, weights, order)
    returning, crossing = reduced(U, K, weights, order)

    def tangent(array):
        # Coefficients of the functional on all dU=X U, X skew.
        product = np.einsum("ij,kjl->kil", U, array)
        return (product-product.transpose(0, 2, 1))/2

    actual, predicted = tangent(raw), tangent(returning+crossing)
    for k in range(1, order+1):
        scale = max(1., np.linalg.norm(actual[k]))
        close((actual[k]-predicted[k])/scale, 0., "full clock order %d" % k)
    close(actual[:L], 0., "JD4 subthreshold")
    first_row = 4*L*np.prod(weights[3:])*tangent(mul(P, K)[None])[0]
    close(actual[L], first_row, "JD4 response")
    close(tangent(returning)[:L+1], 0., "one-sided return invisible at threshold")
    need(np.linalg.norm(tangent(returning)[L+1]) > .001,
         "omitting incoming Green term spoils later orders")

    Y = mul(U, born)
    Yq = mul(sectors[1]/q-sectors[0]/(1-q), Y)/2
    X = np.outer(Yq, Y)-np.outer(Y, Yq)
    for m in (L//2, L+2):
        f = np.array([p**(m-i) for i in range(m+1)])
        h = scene_coefficients(f)

        def row(table):
            return np.einsum("k,kij,ji->", h, table[:len(h)], X)

        slope = row(actual)
        need(abs(slope) > 1.e-11, "nonzero radial row")
        close(row(predicted)/slope, 1., "two-grade scene derivative", 1.e-7)
        simple = h[L]*np.trace(mul(first_row, X))
        if 2*m == L:
            close(simple/slope, 1., "JD4 with scene", 1.e-7)
        else:
            need(abs(simple/slope-1) > .001, "higher orders change the radial row")
            need(abs(row(tangent(crossing))/slope-1) > .01,
                 "dropping the one-sided term changes the physical scene derivative")
        print(f"m={m}, dZ={slope:.10g}, one-sided contribution={row(tangent(returning)):.10g}")


if __name__ == "__main__":
    check()
    print("Measured clock, all-order Schur rows, JD4 and higher returns OK. "
          "GR_closed=false")
