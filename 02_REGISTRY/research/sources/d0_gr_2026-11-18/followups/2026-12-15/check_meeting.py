"""Opposite-layer meeting on the full paid RC1 clock, L=6 and m=3.

One untouched input column per spectator. The arm flags below are a
dilation of the tested block, not extra stages of the original clock.
"""
import numpy as np
from scipy import sparse as sp

from check_first_response import (I, L, N, P, close, mul, need, p, paid,
                                  recovered, router, sectors, slots, tensor, v)
from check_common_reader import G


m = L//2
start, stop = slots[3+m-3], slots[3+L-3]  # address 3 is immediately after t
weights = np.array([.86, .73, .91, .69, .87, .98, .81, .77, .92])
alpha, beta = np.prod(weights[3:6]), np.prod(weights[6:])
born = tensor(v, v, v)


def gram(A):
    return mul(A.conj().T, A)


def block(R, dim=1):
    """Retain all eight inputs and the full three 8-column children."""
    cols = slice(dim*start.start, dim*start.stop)
    rows = slice(dim*stop.start, dim*stop.stop)
    X = np.eye(dim*N)[:, cols]
    for _ in range(m):
        close(X[rows], 0., "no earlier meeting")
        X = mul(R, X)
    return X[rows]


def flags(U, q, costs, F, B):
    # A golden selector and its inverse. Both successful paths give the
    # same flag. Keep the other selector output and both failure records.
    scale = p*p
    left, right = scale*F/p, scale*B/(p*p)
    loss = sum(np.sqrt(1-(p*alpha*k)**2)*E for k, E in zip(costs, sectors))
    reject0 = mul(router, mul(loss, U))
    reject1 = mul(router, I-P+np.sqrt(1-beta**2)*P)
    close(gram(left)+gram(reject0), I, "forward arm")
    close(gram(right)+gram(reject1), I, "backward arm")
    yes = G[0, 0]*v[0]*left+G[1, 0]*v[1]*right
    no = G[0, 1]*v[0]*left+G[1, 1]*v[1]*right
    close(yes, scale*(F+B), "common success, all inputs")
    close(gram(yes)+gram(no)+p*gram(reject0)+p*p*gram(reject1), I,
          "no postselection in the full dilation")
    # The backward defect is invisible on this single input.
    close(mul(B, born), 0., "passive tail")
    law = (mul(yes, born).reshape(3, 8)**2).sum(axis=1)
    prediction = np.array([1-q, q, 0.])*(scale*alpha*np.array(costs))**2
    close(law, prediction, "retained 0,10,11")
    if costs[0] == costs[1]:
        close(law[1]/law.sum(), q, "undistorted H.1 law")
    else:
        need(abs(law[1]/law.sum()-q) > .01, "price filtering changes the law")


def meeting(U, q, costs):
    K = sum(k*E for k, E in zip(costs, sectors))
    R, _, response = paid(U, costs, weights)
    F = alpha*mul(router, mul(K, U))
    B = beta*mul(router, P)
    close(block(R), F+B, "full paid meeting")
    flags(U, q, costs, F, B)
    # A permanent which-arm mark destroys only the cross terms, even
    # when the two registered labels have the same value.
    marked = np.vstack([F, B])
    close(gram(marked), alpha**2*mul(U.T, mul(K*K, U))+beta**2*P,
          "distinguishable arms")
    same, different = np.trace(gram(F+B)), np.trace(gram(marked))
    close(same-different, 2*response, "coherent term")
    for i, E in enumerate(sectors):
        part = slice(8*i, 8*(i+1))
        cross = np.trace(mul(F[part].T, B[part]))
        close(cross, alpha*beta*costs[i]*np.trace(mul(P, mul(E, U))),
              "sector cross term")
        if i == 2:
            need(abs(cross) > .001, "11 matters on unprepared columns")
    return same, different


def ordered(tags, indices):
    A = np.eye(2)
    for j in indices:
        A = mul(tags[j], A)
    return A


def auxiliary(U, costs, tags, labels):
    """One two-dimensional memory with an independent unitary on each edge."""
    R, X, _ = paid(U, costs, weights)
    # All outgoing blocks share the edge tag, including every closing
    # component. Insert each sector label before the router's edge tag.
    tagged = tensor(X, np.eye(2)).astype(complex)
    for j, layer in enumerate(slots):
        cols = slice(2*layer.start, 2*layer.stop)
        tag = tensor(np.eye(layer.stop-layer.start), tags[j])
        if j == 5:
            tag = mul(tag, sum(tensor(E, D) for E, D in zip(sectors, labels)))
        tagged[:, cols] = mul(tagged[:, cols], tag)
    close(gram(tagged), tensor(gram(X), np.eye(2)), "unchanged defect loops")
    H = tagged+tagged.conj().T+np.eye(2*N)-gram(tagged)
    if all(np.array_equal(t, np.eye(2)) for t in [*tags, *labels]):
        close(H, tensor(R, np.eye(2)), "untagged baseline")
    # Compare the entire meeting block before taking the auxiliary trace.
    forward = ordered(tags, [3, 4])
    backward = ordered(tags, [6, 7, 8]).conj().T
    F = sum(k*tensor(mul(router, mul(E, U)), mul(tags[5], mul(D, forward)))
            for k, E, D in zip(costs, sectors, labels))
    B = tensor(mul(router, P), backward)
    close(block(H, 2), alpha*F+beta*B, "ordered memory on the two arms")
    A = ordered(tags, [5, 6, 7, 8, 3, 4])
    eff = sum(k*np.trace(mul(D, A))*E for k, E, D in zip(costs, sectors, labels))
    trace = np.trace(mul(P, mul(eff, U))).real
    close(np.trace(mul(B.conj().T, F)).real, trace, "effective sector weights")
    # Sparse powers, retaining both memory inputs, all labels and clocks.
    h = sp.csr_matrix(H)
    step = sp.eye(2*N, format="csr")
    traces = []
    for _ in range(L):
        step = h@step
        traces.append(step.diagonal().sum())
    return np.array(traces), 2*L*alpha*beta*trace


def main():
    U, q = recovered(8)
    other = mul(U, I-2*P)
    close(mul(U, born), mul(other, born), "same Y")
    for costs in ((1., 1., 1.), (1., p, p), (1., p, p*p)):
        a, b = meeting(U, q, costs)
        c, d = meeting(other, q, costs)
        close(b, d, "which-arm mark kills the response")
        need(abs(a-c) > .01, "meeting sees a changed completion")

    rng = np.random.default_rng(334)

    def unitary():
        return np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]

    fixed = [np.eye(2)]*len(slots)
    tags = [unitary() for _ in slots]
    labels = [unitary() for _ in sectors]
    A = ordered(tags, [5, 6, 7, 8, 3, 4])
    dark = [mul(np.eye(2)[::-1], A.conj().T)]*3
    costs = (1., p, p*p)
    for edges, records in ((fixed, fixed[:3]), (tags, labels), (tags, dark)):
        x, a = auxiliary(U, costs, edges, records)
        y, b = auxiliary(other, costs, edges, records)
        close(x[:-1], y[:-1], "all shorter moments", 1.e-9)
        close(x[-1]-y[-1], a-b, "full tagged winding", 1.e-9)
        if records is dark:
            close(a, 0., "a traceless memory turn extinguishes the signal")
        else:
            need(abs(a-b) > .001, "nonzero winding contrast")
    print("RC1 two arms, success and failure, 0/10/11, ordered memory OK. GR_closed=false")


if __name__ == "__main__":
    main()
