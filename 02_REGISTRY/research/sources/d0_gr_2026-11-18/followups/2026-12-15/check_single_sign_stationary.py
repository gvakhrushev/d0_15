"""JU22. Independent second selector gating LR on active words only.

The first selector always controls the fields. The second changes only
the response. We test the two source components separately, before any
fixed gain, baseline and SITE sum, at the section v=0 of the JU19 marks.
"""
from collections import defaultdict

import numpy as np

from check_single_sign_colors import (ETA, K, ONE, ZERO, assign, cayley, close,
                                      coords, eye, generators, matter_class, mm,
                                      names, p, plus, require, scene, source_at, tr)


d = 1/64
m = p**16
a = 1-320*m
s = 2*m*d
step = 1e-24


def exact():
    P = K(0, 1)
    mass = P**16
    live = [w for w in range(2048) if bin(w).count("1") == 5][:320]
    idle = sum((P**(11+bin(w).count("1")) for w in range(2048) if w not in live), ZERO)
    require(idle == ONE-320*mass and idle.sign() > 0, "actual inactive mass")
    # First selector idle: LR runs on both possible second events.
    # First selector active: LR runs only on the second idle event.
    require(idle*(idle+320*mass) == idle, "center weight unaffected")
    for x in (ZERO, P**2, ONE):
        v = x-P**2
        mark, signal = ZERO, ZERO
        for direction, weight, polarity in ((1, x, 1), (-1, ONE-x, 1),
                                             (1, P, 1), (-1, P**2, 1),
                                             (1, ONE, -1), (-1, ONE, -1)):
            for second, run in ((idle, 1), (ONE-idle, 0)):
                mark += weight*direction*second
                signal += weight*direction*second*run*polarity
        require(mark == 2*v and signal == idle*mark, "unchanged mark and matched response")


def batches(groups):
    # In a given observation row, the only possible origins are the
    # SITE and its four forward neighbors. Subdivide each link color by
    # the origin parity key solely for this simultaneous derivative test.
    for group in groups:
        split = defaultdict(list)
        for item in group:
            kind, z, _, _, _ = item
            split[matter_class(coords[z]) if kind == "M" else 0].append(item)
        for pack in split.values():
            touched = np.zeros(256, dtype=int)
            for kind, z, role, _, _ in pack:
                touched[z] += 1
                if kind != "u":
                    for i in range(4):
                        if kind == "X" or i != role:
                            touched[plus[i] == z] += 1
            require(touched.max() == 1, "at most one variable per output row")
            yield pack


def tangent(base, entries, values):
    u, X, psi = [np.zeros_like(v) for v in base]
    for kind, z, role, k, j in entries:
        if kind == "u":
            u[z, k, role] = values[j]
        elif kind == "X":
            psi[z, k] = values[j]
        else:
            X[z, role] += values[j]*generators[k]
    return u, X, psi


def move(base, velocity, h):
    u, U, psi = base
    du, X, dp = velocity
    return u+h*du, mm(cayley(h*X), U), psi+h*dp


def derivative(base, velocity):
    du, X, dp = velocity
    trial = [Y+1j*step*DY for Y, DY in zip(base, (du, mm(X, base[1]), dp))]
    return source_at(trial, True).imag/step


def stationary(base, groups):
    # At v=0 the four active modes cancel at EVERY Y. The derivative
    # of the active term in Y vanishes. Its explicit v-row is the true
    # two-endpoint difference times m and the second selector mass a.
    seen = set()
    unit = np.ones(len(names))
    errors, defects = [], []
    for pack in batches(groups):
        seen.update(j for *_, j in pack)
        W = tangent(base, pack, unit)
        k = pack[0][3]
        X = generators[k] if pack[0][0] == "M" else np.zeros((4, 4))
        h = 2*d/(1+np.sqrt(1+tr(mm(X, X))*d*d/2))
        direct = (source_at(move(base, W, h))-source_at(move(base, W, -h)))/(2*d)
        # Fixed Z: Y(v)=Cayley(-s*v) Z on links, Z-s*v on scalars.
        center = source_at(move(base, W, -1j*step*s), True).imag/(step*s)
        residual = a*direct+a*center
        wrong = direct+a*center
        close(wrong, -(1-a)*center, "missing second gate", 2e-10)
        errors.append(np.max(abs(residual)))
        defects.append(np.max(abs(wrong)))
    require(seen == set(range(2688)) and max(errors) < 2e-10 and max(defects) > .1,
            "all internal directions, normalized by s")
    print("internal directions", len(seen), "max error", max(errors),
          "ungated defect", max(defects))


def joint(Z, groups):
    rng = np.random.default_rng(80)
    entries = [item for group in groups for item in group]
    W = tangent(Z, entries, rng.uniform(-.2, .2, len(names)))
    Y = move(Z, W, -s)
    active = np.zeros((256, 4, 1, 1))
    for kind, z, role, _, _ in entries:
        if kind == "M":
            active[z, role] = 1
    # JU19 recovery of the link tangent from the unconditioned mark.
    U = Y[1]
    h = 2*d/(1+np.sqrt(1+tr(mm(generators, generators))*d*d/2))
    even = sum(cayley(t*G)+cayley(-t*G)-2*eye for t, G in zip(h, generators))
    raw = U+s*mm(W[1], U)+2*m*active*mm(even, U)
    M = (1-24*m*active)*U
    recovered = M/(1-24*m*active)
    delta = raw-recovered-2*m*active*mm(even, recovered)
    inverse = mm(ETA, recovered.swapaxes(-1, -2), ETA)
    decoded = (Y[0]+s*W[0], mm(cayley(mm(delta, inverse)), recovered), Y[2]+s*W[2])
    for field, check in zip(Z, decoded):
        close(field, check, "prescribed Z at finite v", 2e-13)
    # Arbitrary simultaneous external and internal perturbations.
    external = (rng.normal(size=Z[0].shape),
                np.einsum("...k,kij->...ij", rng.normal(size=(256, 4, 6)), generators),
                rng.normal(size=Z[2].shape))
    shifted_Z = move(Z, external, 1j*step)
    shifted_Y = move(shifted_Z, W, -1j*step*s)
    observed = a*(source_at(shifted_Y).imag/step+s*derivative(Z, W))
    target = a*derivative(Z, external)
    close(observed, target, "joint internal and external rows", 2e-10)
    require(np.all(abs(target.mean(axis=1)) > 1e-5), "two nonzero external responses")
    print("external max error", np.max(abs(observed-target)), "idle", a, "s", s)


if __name__ == "__main__":
    exact()
    center, colors = scene(), assign()
    stationary(center, colors)
    joint(center, colors)
