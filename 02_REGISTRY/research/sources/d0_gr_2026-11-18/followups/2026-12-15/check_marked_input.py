"""Full NPS2 with one external classical bit marking the fresh input.

Compare the entropy increase of registration retaining WORK with the entropy
of the classical report alone, both conditioned on the bit. Units are nats.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import CX, G, Z, close, mul, need, p, power, proj, tensor, v
from check_measured_heat import I, born, sectors


d = len(I)
fresh = tensor(G, G, G)
prior = np.array([1, d-1])/d
# Split only the 0 label in the G basis, leaving 10 and 11 intact.
fine = [tensor(np.eye(2), np.diag([1, 0]), proj(g)) for g in G.T] + sectors[1:]


def entropy(weights):
    weights = np.asarray(weights)
    need(weights.min() >= -1.e-12, "positive spectrum")
    w = weights[weights > 1.e-13]
    return -w @ np.log(w)


def read(rho, tests):
    """Compute the CQ entropy from the actual quantum blocks of the report."""
    blocks = [mul(P, mul(rho, P)) for P in tests]
    masses = np.array([np.trace(b) for b in blocks])
    close(sum(masses), 1., "complete readout")
    after = sum(entropy(np.linalg.eigvalsh(b)) for b in blocks)
    return masses, after - entropy(np.linalg.eigvalsh(rho))


def body(A):
    # Original square body from JF before its optional sector recovery.
    encode = mul(CX, mul(tensor(np.eye(2), G), CX))
    U = mul(tensor(mul(A.T, Z), encode),
            mul(tensor(CX, np.eye(2)), tensor(A, np.eye(4))))
    return U, p**2 + p**3*mul(A, v)[1]**2


def check(U, q, tests):
    close(mul(U.T, U), I, "all WORK inputs including dirty r,t")
    cols = mul(U, fresh)
    pure = proj(cols[:, 0])
    rest = mul(cols[:, 1:], cols[:, 1:].T)/(d-1)
    rho = prior[0]*pure + prior[1]*rest
    close(rho, I/d, "bank independent of the bit")
    clean, first = read(pure, tests)
    dirty, second = read(rest, tests)
    law, untagged = read(rho, tests)
    if tests is fine:
        f = np.array([p*(1-q), p**2*(1-q), q, 0.])
        mixed = np.full(4, .25)
    else:
        f = np.array([1-q, q, 0.])
        mixed = np.array([.5, .25, .25])
    close(clean, f, "marked conditional report")
    close(law, mixed, "unconditional report")
    close(untagged, 0., "no entropy increase without the bit")
    close(dirty, (d*mixed-f)/(d-1), "complement including 11")
    joint = prior[:, None]*np.stack([clean, dirty])
    close(joint, np.stack([f, d*mixed-f])/d, "absolute tag/report masses")
    close(first, entropy(f), "pure conditional entropy")
    quantum = prior @ [first, second]
    classical = entropy(joint.ravel()) - entropy(prior)
    close(quantum, sum(entropy([x, 1-x]) for x in f)/d, "full CQ increment")
    if tests is sectors:
        close(quantum, 2*entropy([q, 1-q])/d, "unread tail")
    close(classical, prior @ [entropy(f), entropy(dirty)], "classical H(report | bit)")
    need(classical > quantum, "discarding WORK changes the functional")
    # Keeping the full original index as side information refines the tag.
    detailed = np.mean([read(proj(x), tests)[1] for x in cols.T])
    need(detailed > quantum + 1.e-5, "a hidden copy of the input index matters")
    return np.array([quantum, classical, detailed])


def slopes():
    # For the fine readout both negative entropies have slope
    # (L(q) - p L(p(1-q)) - p^2 L(p^2(1-q)))/d. L(x)=log(x/(N-x))
    # increases for N=1 (CQ) and N=rank=2 (classical). Since p+p^2=1,
    # q >= .39 > p^2 bounds both slopes strictly away from zero.
    lo, hi = .39, .44
    need(p**2 < lo < hi < 1, "positive-slope interval")

    def slope(q):
        N = np.array([1., 2.])

        def L(x):
            return np.log(x/(N-x))

        return (L(q) - p*L(p*(1-q)) - p**2*L(p**2*(1-q)))/d

    need(np.all(slope(lo) > 0), "uniform positive lower bounds")
    # Differentiate on the square body by a small change of its event angle.
    for q in (lo, (lo+hi)/2, hi):
        step = 1.e-5
        values = []
        for x in (q-step, q+step):
            angle = np.arcsin(np.sqrt((x-p**2)/p**3)) - np.arcsin(v[1])
            c, s = np.cos(angle), np.sin(angle)
            U, actual = body(np.array([[c, -s], [s, c]]))
            close(actual, x, "event angle calibration")
            values.append(check(U, x, fine)[:2])
        close((values[0]-values[1])/(2*step), slope(q), "fine negative slopes", 1.e-9)
    return slope(lo)


def main():
    close(fresh[:, 0], born, "fresh e,r,t")
    close(fine[0]+fine[1], sectors[0], "only the 0 tail is refined")
    for n in (1, 4, 8, 9):
        U, q = body(power(G, n))
        for tests in (sectors, fine):
            turn = sum(mul(P, tensor(power(G, j), np.eye(4)))
                       for j, P in enumerate(tests, 1))
            close(check(mul(turn, U), q, tests), check(U, q, tests),
                  "independent left sector rotations")
        # If WORK sees the bit, use fresh^* on the complement alone.
        # The marked law survives but the other seven columns are now
        # computational states, already diagonal for the coarse report.
        rest = mul(fresh.T, mul((I-proj(born))/(d-1), fresh))
        wrong = prior[0]*proj(mul(U, born)) + prior[1]*rest
        close(read(wrong, sectors)[0], [.5-q/d, .25+q/d, .25], "tag-controlled law")
        close(read(rest, sectors)[1], 0., "tag-controlled complement")
    print("Full square NPS2, four powers, unread and refined tails. "
          f"Fine negative slopes (CQ, classical) >= {slopes()}. GR_closed=false")


if __name__ == "__main__":
    main()
