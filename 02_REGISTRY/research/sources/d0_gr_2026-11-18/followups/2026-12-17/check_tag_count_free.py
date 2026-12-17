"""Adjacent count on the changing-rank free path, and on a measured law.
No random search. Seeded fixtures exercise both bounds, two different
contracts, the monitored journal, and the moving physical covector.
"""
from math import fsum, pi

import numpy as np

from check_free_path import B, B0, D, H, HP, I, K, L, N, bridge, closure, word
from check_tag_coverage import adj, close, frame, gram, mat, need, norm2, p, pro, tr, z
from check_tag_stationary import proj, rot

rng = np.random.default_rng(7338)


def j(a):
    return -np.log1p(-z*a)


def test_gaps(count, cost, msg):
    # The inequality concerns the ratio of positive excesses, not the
    # unnormalized absolute error of a determinant near 1.
    need(count > -3.e-11 and cost/z >= count-3.e-11 and
         cost/z <= (1+64*z)*count+3.e-11, msg)


def support():
    angle = np.linspace(0., pi/2, 1601)
    t = np.sin(angle)**2
    def f(x):
        # Curvature correction, evaluated by its convergent power series.
        return x-sum(z**(k-2)*x**k/k for k in range(2, 7))/64
    for a in np.linspace(0., pi/12, 161):
        s = np.sin(a)**2
        g = (1-s/(64*(1-z*s)))*np.sin(2*a)
        need(min(f(t)-f(s)-g*(angle-a)) > -1.e-12, "global support plane")
    for d in (3, 5, 9):
        k = d//2
        for L0 in (4, 5, 9):
            for _ in range(4):
                a = [frame(d, False)[:, :k] for i in range(L0+1)]
                def principal(x, y):
                    return np.arccos(np.clip(np.linalg.svd(mat(adj(x), y),
                                                             compute_uv=False), 0, 1))[::-1]
                lhs = np.cumsum(principal(a[0], a[-1]))
                rhs = sum(np.cumsum(principal(x, y)) for x, y in zip(a, a[1:]))
                need(min(rhs-lhs) >= -1.e-12, "leading angles")
    print("correction tested up to pi/2, 36 matrix chains with partial sums")


def leakage(cuts, gates):
    values = []
    for c, d, u in zip(cuts, cuts[1:], gates):
        y = mat(np.eye(len(c))-d, u, c)
        values.extend(np.linalg.eigvalsh(gram(y)))
    return fsum(values), fsum(j(np.array(values)))


def target(effect, diag=False):
    t = np.diag(effect) if diag else np.linalg.eigvalsh(effect)
    theta = np.arcsin(np.sqrt(np.clip(t, 0., 1.)))
    need(max(theta) <= pi/3, "working angle band")
    values = np.r_[np.ones(B0.shape[1]-N),
                   np.tile(np.sin(theta/L)**2, L), np.tile(np.sin(theta/K)**2, K)]
    return fsum(values), fsum(j(values))


def arrange(a, seed):
    effect = word(a)[0]
    # In this fixture the non-scalar direction of E is fixed.
    # Independent diagonalizations can jump on the repeated eigenspace.
    v = word(.63)[1]
    lam = mat(adj(v), effect, v)
    close(lam, np.diag(np.diag(lam)), "one joint frame of old marks")
    theta = np.arcsin(np.sqrt(np.diag(lam)))
    front = word(.63)[-1]
    Q = np.zeros_like(I)
    for i, angle in enumerate(theta):
        s = slice(8*i, 8*(i+1))
        Q[s, s] = np.kron(np.eye(4), rot(2, 0, 1, angle))
    front[3] = Q
    close(gram(mat(I-B, *reversed(front), H)), effect, "full old effect")
    gates = front+[adj(t) for t in reversed(front)]+closure()
    prefixes = [I]
    for u in gates:
        prefixes.append(mat(u, prefixes[-1]))
    cf = mat(adj(prefixes[L]), B0)
    rr = np.random.default_rng(seed)
    pos = bridge(mat(H, v), cf, theta, L, rr)[0]
    neg = bridge(mat(HP, v), cf, theta, K, rr)[0]
    cuts = [mat(u, r, adj(u)) for u, r in zip(prefixes, pos+neg[-2::-1])]
    close(cuts[0], cuts[-1], "physical cycle")
    close(cuts[L], B, "given opening")
    return gates, cuts, effect


def monitor(gates, cuts, expected):
    # Propagate both physical answers up to the first return to H.
    # A single density matrix already contains all unobserved trajectories.
    pos, neg = pro(H), np.zeros_like(I)
    alive, count = [], []
    for j0 in range(1500*len(gates)):
        t = j0 % len(gates)
        U, Q = gates[t], cuts[t+1]
        alive.append(tr(pos)+tr(neg))
        count.append(tr(mat(I-Q, U, pos, adj(U))))
        rho = mat(U, pos+neg, adj(U))
        pos, neg = mat(Q, rho, Q), mat(I-Q, rho, I-Q)
        if t+1 == len(gates):
            pos = np.zeros_like(I)
            if j0 in (len(gates)*v-1 for v in (4, 16, 64, 128, 512, 1500)):
                miss = D*len(gates)-fsum(alive)
                delta = expected-fsum(count)
                need(-3.e-10 <= delta <= miss+3.e-10, "stopped upper bound")
            if tr(neg) < 1.e-13:
                break
    need(abs(fsum(count)-expected) < 3.e-9, "the observed scalar is the whole first trace")
    return j0+1


def free():
    base = .63
    gates, cuts, e = arrange(base, 4)
    close(leakage(cuts, gates), target(e), "selected whole contribution")
    normal = []
    for a in (.63, 1.74):
        gates0, good, effect = arrange(a, 17)
        g, J = target(effect)
        d, R = target(effect, True)
        test_gaps(g-d, J-R, "old diagonals via convexity")
        need(g-d > 1.e-5, "an off-diagonal bare effect cannot saturate the diagonal bound")
        actual = norm2(effect-np.diag(np.diag(effect)))
        need(g-d >= actual*(1/L**3+1/K**3), "coherence bound")
        # Continuous variation across both bridges, and independent changes in rank.
        for k in (1, 2, L-1, L+1, L+K-1):
            for x in (.0001, .17, .93):
                bad = good.copy()
                S = rot(D, 0, 1, x)
                bad[k] = mat(S, bad[k], adj(S))
                m, value = leakage(bad, gates0)
                test_gaps(m-g, value-J, "two free arms")
                if m-g > 1.e-5:
                    normal.append((value/z-J/z)/(m-g))
        for r in range(D+1):
            bad = good.copy()
            bad[1] = pro(frame(D, False)[:, :r])
            bad[-2] = pro(frame(D, False)[:, :D-r])
            m, value = leakage(bad, gates0)
            test_gaps(m-g, value-J, "rank changes on both arms")
            # Enlargement is charged on the real return, even if the old angles fall.
            bad[L] = B+pro(I[:, 1:2])
            m, value = leakage(bad, gates0)
            test_gaps(m-g, value-J, "larger physical aperture")
            need(m-g >= .4, "rank enlargement cannot be free")
    need(normal, "nontrivial slopes")
    print("arbitrary ranks, both bridges and larger opening, ratio", f"{min(normal):.10f}",
          f"{max(normal):.10f}")
    # Keep the physical filters fixed while the actual program is changed.
    gj, jj = target(e)
    steps = monitor(gates, cuts, gj)
    need(steps > len(gates), "all return branches used")
    # A discontinuous sign on the same pair, cancelled on the next
    # physical gate. The final coherent effect is literally unchanged.
    bad = gates.copy()
    sign = np.diag(np.where(np.arange(D) < 8, -1., 1.))
    bad[2], bad[3] = mat(sign, bad[2]), mat(bad[3], sign)
    # Also impose the true reversal of the changed physical word.
    bad[L:2*L] = [adj(r) for r in reversed(bad[:L])]
    close(mat(*reversed(bad[:L])), mat(*reversed(gates[:L])), "physical sign cancellation")
    charged = leakage(cuts, bad)
    need(charged[0]-gj > .01, "finite change inside identical old endpoints")
    test_gaps(charged[0]-gj, charged[1]-jj, "sign change on the same word")
    print("same W with two opposite sign changes, excess", f"{charged[0]-gj:.7g}")
    errs = []
    for h in (.02, .01, .005):
        vals, pred, delta = [], [], []
        for side in (-1, 1):
            atoms, _, ee = arrange(base+side*h, 4)
            m, J = leakage(cuts, atoms)
            g, ideal = target(ee)
            test_gaps(m-g, J-ideal, "ordinary probes do not preserve exact optimality")
            vals.append(J)
            pred.append(ideal)
            delta.append(m-g)
        err = abs((vals[1]-vals[0])-(pred[1]-pred[0]))/(2*h*z)
        need(err <= (1+64*z)*max(delta)/(2*h)+2.e-9, "whole physical secant")
        errs.append(err)
    need(errs[2] < .09*errs[0] and abs(pred[1]-pred[0]) > z*h/100, "nonzero derivative")
    print("stopped steps", steps, "physical secant errors /z", *(f"{x:.7g}" for x in errs))


def monitored_law():
    # These are separate jobs. The first one has a compulsory empty stage.
    # The full law of the verdict is generally not the coherent effect.
    maximum = 0.
    total = 0
    for d, r in ((4, 2), (8, 3), (9, 4)):
        u = np.eye(d)[:, :r]
        for steps in (2, 3, 6):
            for rank in range(d+1):
                gates = [frame(d, False) for _ in range(steps+3)]
                cuts = [pro(u), pro(frame(d, False)[:, :rank])]
                cuts += [pro(frame(d, False)[:, :r]) for _ in range(steps-2)]
                cuts += [proj(d, d-1), proj(d, max(1, r-1)), proj(d, 0), cuts[0]]
                pos, bare = u[None, :, :], u
                for i in range(steps):
                    Q = cuts[i+1]
                    bare = mat(gates[i], bare)
                    y = np.einsum("ij,kjl->kil", gates[i], pos)
                    pos = np.concatenate([np.einsum("ij,kjl->kil", a, y)
                                          for a in (Q, np.eye(d)-Q)])
                E = np.einsum("kji,kjl->il", pos[len(pos)//2:], pos[len(pos)//2:])
                E0 = gram(mat(np.eye(d)-cuts[steps], bare))
                q = np.diag(E)
                mass, fee = leakage(cuts, gates)
                delta = mass-(d-1)-tr(E)
                sigma = norm2(E-np.diag(q))
                gap = fee-(d-1)*j(1)-fsum(j(q))
                need(delta > -1.e-12, "ledger lower bound")
                need(gap/z+1.e-10 >= (1-z)*delta+z*sigma/2, "chain lower bound")
                need(gap/z-1.e-10 <= delta/(1-z)+z*sigma/(2*(1-z)**2), "upper bound")
                R = norm2(E-E0)
                maximum = max(maximum, R)
                need(R <= (2*np.sqrt(steps*(steps-1)/2)+1)**2*delta+1.e-10,
                     "number of first adverse prefixes, not exponential histories")
                e = 8*p**3*norm2(E0-np.diag(np.diag(E0)))
                need(np.sqrt(sigma) <= np.sqrt(e/(8*p**3))+
                     (2*np.sqrt(steps*(steps-1)/2)+1)*np.sqrt(max(0., delta))+2.e-10,
                     "coherent old tag with measured law")
                # Use two purified root inputs and contract the exchange directly.
                rho = E.T/r
                swap = np.eye(r*r).reshape(r, r, r, r).transpose(0, 1, 3, 2).reshape(r*r, r*r)
                err = p**3*tr(mat(np.eye(r*r)-swap, np.kron(rho, rho), np.eye(r*r)-swap))
                close(err, 2*p**3*(tr(E)**2-tr(mat(E, E)))/r**2, "actual swap tag")
                total += 1
    need(maximum > .1, "measured and coherent contracts differ")
    print("measured jobs", total, "largest squared monitored/coherent gap", f"{maximum:.7g}")


if __name__ == "__main__":
    support()
    monitored_law()
    free()
