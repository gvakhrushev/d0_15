"""Strong projection compatibility for terminal effects and for one clock tick.

Real matrices suffice for the example. In the comparison tree Spin is passive.
The ZC12c test retains all four Spin inputs at one root.
"""
import numpy as np

import check_prefix_isometry as clock
from check_single_preparation import (
    I, d, eye, slots, z, gates, rotate, preparation, state, recorded,
    feedback, mul, check, need,
)


def projection(basis):
    return mul(basis, basis.T)


def ordinary_numbers(basis):
    # Old classical number for each normalized real input and each pair sum.
    i, j = np.triu_indices(basis.shape[1], 1)
    x = np.column_stack((basis, basis[:, i]+basis[:, j]))
    return x/np.sqrt((x*x).sum(axis=0))


def test_cut(W, basis, questions, shell, expected):
    E, P = projection(W), projection(basis)
    check(mul(P, P), P, "physical projector")
    check(mul(P, W), W, "old prefixes retained")
    residual = []
    signals = []
    inputs = ordinary_numbers(I)
    for Q in questions:
        R0 = mul(W.T, Q, W)
        R = mul(P, Q, P)
        # Even the enlarged cuts give the very same old compressed effects.
        check(mul(W.T, R, W), R0, "old statistics")
        error = mul(W.T, R) - mul(R0, W.T)
        check(error.T, mul(P-E, Q, W), "naturality defect, full matrix")
        # A purifying reference can see the off-diagonal block that is
        # absent from all conditional tests on W alone.
        Z = I-2*E
        check(mul(mul(Z, R), Z)-R,
              -2*(mul(E, mul(R, I-E))+mul(I-E, mul(R, E))), "reference phase")
        check(np.linalg.norm(R-mul(mul(Z, R), Z))**2,
              8*np.linalg.norm(error)**2, "one protected phase")
        change = mul(mul(Z, R), Z)-R
        signals.append(np.max(abs(np.sum(inputs*mul(change, inputs), axis=0))))
        residual.append(np.linalg.norm(error))
    passes = max(residual) < 1e-10
    need(passes == (max(signals) < 1.e-10), "classical reference for admission")
    need(passes == expected, "intertwining on every leaf")
    need(passes == (np.linalg.norm(mul(P-E, shell)) < 1e-10), "reached leaf span")


def comparison():
    prep = preparation(state(np.array([.92, -.28, .63, -.32, .11, -.51])))
    steps = [prep, np.kron(rotate(.38), np.eye(4*d)), gates[1],
             np.kron(np.eye(4), np.kron(rotate(.29), eye))]
    columns = [I[:, :1]]
    for u in steps:
        columns.append(mul(u, columns[-1]))

    def prefixes(t, labels):
        return np.column_stack([recorded(columns[t][:, 0], label)[0] for label in labels])

    active = columns[:2] + [prefixes(2, [(0,), (1,)]),
                            prefixes(3, [(0, 0), (1, 1)]), I[:, :0]]
    labels = list(np.ndindex(2, 2, 2))
    terminal = prefixes(4, labels)

    def cost(t, basis):
        ports = active.copy()
        ports[t] = basis
        eig = feedback(steps, ports, False)
        return -np.log1p(-z*eig).sum()

    base = cost(2, active[2])
    q = np.sum(columns[4][slots[:, 1], 0]**2)
    check(base, -np.log1p(-z*np.array([1., 1., q, 1-q])).sum(), "cut price", 1e-18)
    for t, W in enumerate(active[:-1]):
        suffix = mul(*reversed(steps[t:]))
        # Q is the entire reversed detector sector, including unused outputs.
        questions = [projection(suffix[slots[label], :].T) for label in labels]
        check(sum(questions), I, "all reported leaves")
        alive = [j for j, (c, b, f) in enumerate(labels) if t < 3 or c == b]
        shell = mul(suffix.T, terminal[:, alive])
        check(mul(shell.T, shell), np.eye(len(alive)), "orthogonal terminal columns")
        # Show directly that Q_leaf W reaches every living column, and only it.
        for j, Q in enumerate(questions):
            image = mul(Q, W)
            if j in alive:
                v = shell[:, [alive.index(j)]]
                need(np.linalg.norm(image) > .01, "positive conditional mass")
                check(mul(projection(v), image), image, "one reached direction per leaf")
            else:
                check(image, np.zeros_like(image), "closed at b")

        test_cut(W, W, questions, shell, True)
        outside = I-projection(shell)
        dark = outside[:, [np.argmax(np.diag(outside))]]
        need(np.linalg.norm(dark) > .01, "unused direction outside the shell")
        test_cut(W, np.column_stack([W, dark/np.linalg.norm(dark)]), questions, shell, True)
        extra = mul(I-projection(W), shell[:, :1])
        rank_one = np.column_stack([W, extra/np.linalg.norm(extra)])
        test_cut(W, rank_one, questions, shell, False)
        test_cut(W, I, questions, shell, False)
        if t == 2:
            for name, enlarged in (("rank one", rank_one), ("full", I)):
                delta = cost(t, enlarged)-base
                need(abs(delta) > .01*z, "enlargement changes the feedback determinant")
                print(f"before b, {name}: unchanged old effects, delta J = {delta:.12g}")
        if t == 3:
            # Naturality for live prefixes alone cannot prevent reopening.
            reopened = prefixes(3, list(np.ndindex(2, 2)))
            test_cut(W, reopened, questions, shell, True)
            delta = cost(t, reopened)-base
            need(abs(delta) > .1*z, "reopening changes the price")
            print(f"after b, reopened mismatches: live tests pass, delta J = {delta:.12g}")


def krylov():
    steps, M = clock.clock()
    n = len(steps)
    shifts = np.zeros(n, dtype=int)
    shifts[[0, n-4]], shifts[[1, n-5]] = 1, -1
    for name, offsets in (("unit", 0*shifts), ("reciprocal", shifts),
                          ("common", np.ones_like(shifts))):
        layers = clock.paid(steps, offsets)
        # B is prepared by calibrated conditional commands, which have
        # the same projective action in these three realizations.
        scale = clock.p**(offsets.mean())
        check(clock.product(layers)/scale**n, M, "normalized whole turn")
        before, after, rates = [], [], []
        # After permuting columns by time modulo n, the full Krylov matrix
        # [J,LJ,...,L^(2mn-1)J] consists of n diagonal blocks B_t.
        orbit = [clock.root]
        for _ in range(2*clock.m-1):
            orbit.append(mul(M, orbit[-1]))
        B = np.column_stack(orbit)
        failures = []
        for t, L in enumerate(layers):
            turn = clock.product(layers[t:]+layers[:t])
            check(mul(turn.T, turn)/scale**(2*n), clock.eye, "normalized whole-turn norms")
            need(np.min(np.linalg.eigvalsh(mul(B.T, B))) > .01, "Krylov block invertible")
            defect = mul(L.T, L, B)-B
            check(defect, (clock.p**(2*offsets[t])-1)*B, "phase response on every column")
            if np.linalg.norm(defect) > 1e-10:
                failures.append(t)
            probes = ordinary_numbers(B)
            rates.extend(np.sum(mul(L, probes)**2, axis=0))
            before.append(mul(B.T, B))
            after.append(mul(B.T, mul(L.T, mul(L, B))))
            B = mul(steps[t], B)
        need(failures == np.flatnonzero(offsets).tolist(), "all and only incorrect phases")
        before, after = np.stack(before), np.stack(after)
        norm = lambda x: x/np.trace(x, axis1=1, axis2=2).sum()
        drift = np.linalg.norm(norm(before)-norm(after))
        joint = np.asarray(rates)/np.sum(rates)
        expected = 1/len(rates)
        need((np.max(abs(joint/expected-1)) < 1.e-11) == (name != "reciprocal"),
             "old classical frequencies in one pooled sample")
        need((drift < 1.e-12) == (name != "reciprocal"), "protected reference")
        need((abs(scale-1) < 1.e-12) == (name != "common"), "spectral normalization")
        print(f"{name}: rank {n*len(B)}, failed phases {len(failures)}, "
              f"reference drift {drift:.6g}, radius {scale:.7f}")


if __name__ == "__main__":
    comparison()
    krylov()
