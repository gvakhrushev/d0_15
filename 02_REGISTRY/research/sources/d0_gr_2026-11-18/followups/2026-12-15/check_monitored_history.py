"""One stopped measured history, including the first label and every filter bit.

Enumerate physical alternating projections on the small measured RC1 of JF3.
Compare the complete joint entropy with a separate scalar survival recursion.
Prices and entropies are in base phi. No charge is assigned to other operations.
"""
from math import fsum, log, log1p

import numpy as np

from check_archive_echo import N, clock, close, cut_and_visits, mul, need, p, representative, slots


ell = -log(p)
mu = np.array([p**2, p**3])


def H(x):
    return -(x*log(x)+(1-x)*log1p(-x))/ell


def filters(z):
    """(probability per word, multiplicity, pass, cost per word)."""
    if z == p**2:
        return [(p, 1, False, 1.), (p**2, 1, True, 2.)]
    if z == p**3:
        return [(p**2, 1, False, 2.), (p**3, 1, True, 3.),
                (p**3, 1, False, 3.), (p**4, 1, False, 4.)]
    # Twenty balanced external coins per attempt, explicitly billed at
    # entropy. Only the all-zero word passes. Keep the failure multiplicity.
    need(z == 2**-20, "known filter")
    bill = 20*log(2)/ell
    return [(z, 1, True, bill), (z, 2**20-1, False, bill)]


def enumerate_history(m, w, z, cap):
    T = clock(representative(m, w))
    P, visits, _ = cut_and_visits(T, m[1])
    K = mul(np.eye(N)-P, mul(T, P))
    rho = visits[slots[-1], slots[-1]]
    paths = []
    coins = filters(z)
    close(fsum(mult*r for r, mult, _, _ in coins), 1., "all filter strings")
    close(fsum(mult*r for r, mult, ok, _ in coins if ok), z, "pass probability")

    def walk(x, j, probability, bill):
        # x is the unnormalized physical survivor. Each charged test is
        # either K from the leaf or K^* from the archive, never F twice.
        mass = x @ x
        if j == cap:
            paths.append((probability*mass, 1, bill))
            return
        step = K if j % 2 == 0 else K.T
        nxt = mul(step, x)
        failed = mass-nxt @ nxt
        need(0 < failed < mass, "strict physical split")
        for prob, mult, ok, cost in coins:
            factor = probability*prob
            paid = bill+cost
            if not ok:
                paths.append((factor*mass, mult, paid))
            else:
                # First orientation charges 10 for failure, second for survival.
                paths.append((factor*failed, 1, paid+[2., 1.]))
                walk(nxt, j+1, factor, paid+[1., 2.])

    for i, sub in enumerate((slice(0, 16), slice(16, 32))):
        block = rho[sub, sub]
        at = np.argmax(np.diag(block))
        x = np.zeros(N)
        terminal = x[slots[-1]]
        terminal[sub] = block[:, at]/np.sqrt(block[at, at])
        close(x @ x, m[i], "initial label retained externally")
        walk(x, 0, 1., np.full(2, 1.+i))
    close(fsum(r*n for r, n, _ in paths), 1., "all terminal histories")
    joint = -fsum(r*n*log(r) for r, n, _ in paths)/ell
    work = np.array([fsum(r*n*c[i] for r, n, c in paths) for i in (0, 1)])
    return joint, work


def chain(m, w, dw, z, cap):
    """Two independent derivatives with fixed m, including every survivor."""
    h = np.sum(w/m)
    f = 1-h
    df = -np.sum(dw/m[:, None], axis=0)
    info = H(m[1])
    work = np.full(2, 1+m[1])
    price = np.zeros(2)
    slope = np.zeros((2, 2))
    y, dy = w.copy(), dw.copy()
    t, dt = m.copy(), np.zeros_like(dw)
    cost = fsum(prob*mult*c for prob, mult, _, c in filters(z))
    for j in range(cap):
        close(t, m-w*(1-f**j)/h, "survival after j successes")
        close(y, w*f**j, "first failure at j")
        for i in (0, 1):
            x = y[i]/t[i]
            dx = (dy[i]-x*dt[i])/t[i]
            visited = z**j*t[i]
            info += visited*(cost+z*H(x))
            lengths = np.array([1+x, 2-x])
            work += visited*(cost+z*lengths)
            G = lengths-H(x)
            dG = np.array([1., -1.])+log(x/(1-x))/ell
            # Divide only the monitoring increment by z for conditioning.
            price += z**j*t[i]*G
            slope += z**j*(np.outer(G, dt[i])+t[i]*np.outer(dG, dx))
        t, dt = t-y, dt-dy
        y, dy = f*y, f*dy+np.outer(y, df)
    close(work-info, 1+m[1]-H(m[1])+z*price, "filter bills cancel once")
    return info, work, price, slope


def operands(qf, qb):
    # Fixed conditional directions on the two legs, JO7, a_* = 1/4.
    x, y = np.array([1-qf, qf]), np.array([1-qb, qb])
    w = mu*x*y/16
    dw = (mu*np.array([-1., 1.])/16)[:, None]*np.stack([y, x], axis=1)
    return w, dw


def check(z, cap):
    q = .41
    m = np.array([.5, .5])
    w, dw = operands(q, q)
    joint, paid = enumerate_history(m, w, z, cap)
    info, work, price, slope = chain(m, w, dw, z, cap)
    close(joint, info, "joint entropy vs chain rule")
    close(paid, work, "both coding orientations")
    close((paid-joint)-(1+m[1]-H(m[1])), z*price, "absolute net price")
    if not cap:
        close(slope, 0., "no extra test at cap zero")
        return
    for axis in np.eye(2):
        step = 2.e-5

        def observation(t):
            args = operands(*(q+axis*t))
            return chain(m, *args, z, cap)[2]

        close((observation(step)-observation(-step))/(2*step), slope @ axis,
              "independent leg derivative", 2.e-9)
        if z == p**2 and cap == 3:
            def direct(t):
                weights, _ = operands(*(q+axis*t))
                entropy, cost = enumerate_history(m, weights, z, cap)
                return cost-entropy

            close((direct(step)-direct(-step))/(2*step), z*slope @ axis,
                  "independent full RC1 enumeration derivative", 2.e-9)
    h, dh = sum(w/m), np.sum(dw/m[:, None], axis=0)
    archive = -dw.sum(axis=0)
    determinant = -z*dh/(1-z+z*h)
    need(min(archive) > 0 and min(determinant) > 0, "same orientation as B and J")
    for mixture in ([1., 0.], [0., 1.], [.37, .63]):
        response = z*(mixture @ slope)
        need(min(response) > 0, "positive price response")
        need(min(.2*archive+.3*determinant+.5*response) > 0, "positive mixed prices")
    # Without the witness, the conditional binary entropy at the first
    # paid test averages after pooling outcomes from both initial leaves.
    need(H(sum(w)) > sum(m[i]*H(w[i]/m[i]) for i in (0, 1))+1.e-4,
         "erasing the previous label loses conditional information")
    f = 1-sum(w/m)
    need(abs(sum(m-w)-f) > .001, "averaged f^j drops the eigenvalue-one part")


if __name__ == "__main__":
    for rate in (p**2, p**3, 2**-20):
        for M in (0, 1, 3, 12, 48):
            check(rate, M)
        m = np.array([.5, .5])
        args = operands(.41, .41)
        long = chain(m, *args, rate, 48)
        close(long[2], chain(m, *args, rate, 64)[2], "large finite caps")
        print(f"z={rate:.9g}, M=48, normalized slopes={long[3][:, 0]}")
    print("Full measured histories and both coding orientations. GR_closed=false")
