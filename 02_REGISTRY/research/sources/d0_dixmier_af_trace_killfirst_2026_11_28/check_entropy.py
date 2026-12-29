"""Finite controls for RESULT_RU.md §§5–18. Run with python3 -B -W error.

Exact Q(phi) tests use the repository arithmetic. Matrix and entropy checks
use floating point. No finite test computes an infimum over tunnels.
"""
import heapq
import math
import sys
from fractions import Fraction as F
from pathlib import Path

if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE.")

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "04_CERTIFICATES"))
from golden_arithmetic import add, mul, positive, powphi, scale, value

ONE, P = powphi(0), powphi(-1)
p = value(P)
H = -p*math.log(p) - p*p*math.log(p*p)
fib = [0, 1]
for _ in range(260):
    fib.append(fib[-1] + fib[-2])


def require(test, message):
    if not test:
        raise ValueError(message)


def close(x, y, message):
    x, y = np.asarray(x), np.asarray(y)
    require(x.shape == y.shape and np.isfinite(x).all() and np.isfinite(y).all()
            and np.allclose(x, y, atol=2e-10, rtol=2e-11), message)


def sub(x, y):
    return add(x, scale(-1, y))


def words_and_weights():
    # Enumerate raw legal prefixes, independently of Fibonacci recurrences.
    raw = [""]
    total = 0
    sorted_values = []
    for k in range(17):
        complete = [v for v in raw if not v.endswith("1")]
        require(len(complete) == fib[k+1], "code boundary count")
        require(len(raw) == fib[k+2], "raw rank")
        require(add(scale(len(complete), powphi(-k)),
                    scale(len(raw)-len(complete), powphi(-k-1))) == ONE,
                "raw mass")
        for m in range(1, k+1):
            count = {}
            for v in complete:
                count[v[:m]] = count.get(v[:m], 0) + 1
            for v in {v[:m] for v in raw}:
                require(count.get(v, 0) == fib[k-m+1-int(v[-1])], "left module")
        total += len(complete)
        require(total == fib[k+3]-1, "cumulative rank")
        sorted_values.extend([H*p**k]*len(complete))
        raw = [v+c for v in raw for c in "01" if not (v.endswith("1") and c == "1")]
    # Check all partial ranks by splitting the most massive leaf.
    heap = [0]
    info = 0.0
    for k, weight in enumerate(sorted_values, 1):
        d = heapq.heappop(heap)
        mass = p**d
        entropy_change = mass*math.log(mass)
        for j in (1, 2):
            child = p**(d+j)
            entropy_change -= child*math.log(child)
            heapq.heappush(heap, d+j)
        require(abs(weight-entropy_change) < 1e-13, "one split")
        info += weight
        require(-1e-10 <= math.log(k+1)-info <= -2*math.log(p)+1e-10,
                "partial rank")
    close(info, -math.fsum(p**d*d*math.log(p) for d in heap), "leaf entropy")
    unit = add(P, scale(2, powphi(-2)))
    for k in range(240):
        lhs = scale(fib[k+1], mul(unit, powphi(-k)))
        rhs = sub(ONE, scale((-1)**(k+1), powphi(-2*k-2)))
        require(lhs == rhs, "Binet mass")
    require(abs(1/H-1) > .4, "visit-only law must differ")
    print(f"Word tree: {total} partial ranks, 240 exact level identities")


def finite_readings():
    full = {0}
    for i in range(11):
        full |= {x ^ (1 << i) for x in full}
    even = {x for x in full if bin(x).count("1") % 2 == 0}
    weight = mul(scale(F(6, 5), powphi(2)), powphi(-2))
    mu2 = scale(len(full), weight)
    require(mu2 == (F(12288, 5), 0), "ledger trace")
    require(scale(len(even), weight) == (F(6144, 5), 0), "permutation control")
    masses = [ONE]
    for _ in range(11):
        masses = [mul(x, y) for x in masses for y in (P, powphi(-2))]
    counted = (0, 0)
    for x in masses:
        counted = add(counted, mul(x, weight))
    require(counted == weight != mu2, "prefixes are not independent copies")
    sizes = (9, 11, 13)
    edges = sum(a*b for i, a in enumerate(sizes) for b in sizes[:i])
    top = sub(scale(edges, powphi(-2)), powphi(-5))
    alg = add(scale(F(1, 3), powphi(-3)), mul(mu2, powphi(-6)))
    gap = sub(top, alg)
    require(gap == (F(-156109, 5), F(289442, 15)) and positive(scale(-1, gap)),
            "signed seam")
    require(math.lcm(F(1, 3).denominator, mu2[0].denominator) == 15, "denominator")
    delta = scale(F(1, 2), powphi(-3))
    require(positive(sub(powphi(-4), delta)) and positive(sub(delta, powphi(-6)))
            and positive(sub(ONE, mul(delta, powphi(2)))), "time and trace thresholds")
    print("Exact readings: full 12288/5, even 6144/5, prefix 6/5, signed gap < 0")


def block_diag(x, y):
    return np.block([[x, np.zeros((len(x), len(y)))],
                     [np.zeros((len(y), len(x))), y]])


def left(x, y):
    # Row-major coordinates are weighted by sqrt(trace of a minimal projection).
    return block_diag(np.kron(x, np.eye(len(x))), np.kron(y, np.eye(len(y))))


def inclusion_and_layers(a, b):
    c = a+b
    units = np.eye(c*c+a*a)
    corner = np.arange(c*c).reshape(c, c)
    xx = units[:, corner[:a, :a].ravel()]
    zz = units[:, corner[a:, a:].ravel()]
    ww = units[:, c*c:]
    j = np.column_stack((math.sqrt(p)*xx+p*ww, zz))
    diff = p*xx-math.sqrt(p)*ww
    first = units[:, np.r_[corner[:a, a:].ravel(), corner[a:, :a-b].ravel()]]
    second = np.column_stack((diff, units[:, corner[a:, a-b:a].ravel()]))
    return j, first, second


def hermitian(rng, size):
    x = rng.normal(size=(size, size))+1j*rng.normal(size=(size, size))
    return (x+x.conj().T)/2


def norm(x):
    return np.linalg.norm(x, ord=2)


def mm(x, y):
    # Explicit contractions avoid backend-dependent floating flags in matmul.
    return np.einsum("ij,jk->ik", x, y, optimize=False)


def comm(d, x):
    return mm(d, x)-mm(x, d)


def gns():
    rng = np.random.default_rng(20261229)
    v = np.array([p, -math.sqrt(p)])
    d = np.outer(v, v)/H
    x0 = np.diag([1, 0])
    close(norm(comm(d, x0)), math.sqrt(p**3)/H, "initial separation")
    require(norm(comm(np.zeros((2, 2)), x0)) == 0, "old metric obstruction")
    for n in range(2, 121):
        a, b = fib[n], fib[n-1]
        require((a+b)**2 + a*a == fib[2*n+1], "GNS rank")
        require(a*b+b*(a-b) == fib[2*n-2] and a*a+b*b == fib[2*n-1],
                "split ranks")
        if n >= 3:
            require(fib[2*n-2] % a != 0, "two-sided obstruction")
    worst = 0
    marked, rest = np.ones((1, 1)), np.zeros((1, 1))
    for n in range(2, 7):
        a, b = fib[n], fib[n-1]
        j, first, second = inclusion_and_layers(a, b)
        basis = np.column_stack((j, first, second))
        close(mm(basis.T, basis), np.eye(fib[2*n+1]), "orthogonal coordinates")
        require((first.shape[1], second.shape[1]) == (fib[2*n-2], fib[2*n-1]),
                "actual layer ranks")
        old = d
        low, high = (1/(H*p**k) for k in (2*n-3, 2*n-2))
        d = mm(mm(j, old), j.T) + low*mm(first, first.T) + high*mm(second, second.T)
        frequencies = [0.] + [1/(H*p**k) for k in range(2*n-1)
                               for _ in range(fib[k+1])]
        close(np.linalg.eigvalsh(d), frequencies, "whole sorted spectrum")
        u, v = hermitian(rng, a), hermitian(rng, b)
        before = left(u, v)
        included = left(block_diag(u, v), u)
        close(mm(included, j), mm(j, before), "representation inclusion")
        close(comm(d, included), mm(mm(j, comm(old, before)), j.T), "commutator support")
        # A wrong assignment of one column vector must break module invariance.
        if n == 3:
            f = first.copy()
            f[:, 0] = second[:, 0]
            require(norm(comm(mm(f, f.T), included)) > 1e-4, "bad split undetected")
        # Track the two A1 cylinder projections through the GNS construction.
        marked, rest = block_diag(marked, rest), marked
        proj = left(marked, rest)
        for k, layer in ((2*n-3, first), (2*n-2, second)):
            image = mm(proj, layer)
            close(mm(layer, mm(layer.T, image)), image, "projection invariance")
            close(np.trace(mm(layer.T, image)), fib[k], "relative prefix rank")
            require(layer.shape[1]-fib[k] == fib[k-1], "complement rank")
        gap = low - np.linalg.eigvalsh(old)[-1]
        close(gap, low*(1-p), "frequency gap")
        for _ in range(3):
            x, w = hermitian(rng, a+b), hermitian(rng, a)
            ex, ev = p*x[:a, :a]+p*p*w, x[a:, a:]
            z = left(x, w)
            ez = left(ex, ev)
            close(mm(mm(j.T, z), j), ez, "trace expectation as compression")
            lip = norm(comm(d, z))
            require(norm(comm(old, ez)) <= lip+1e-10, "L contraction")
            coupling = mm(z, j)-mm(j, ez)
            err = max(norm(x-block_diag(ex, ev)), norm(w-ex))
            require(err <= norm(coupling)/p+1e-10, "positive index bound")
            require(norm(coupling)*gap <= lip+1e-10, "spectral gap bound")
            worst = max(worst, err*p*gap/lip)
    require(0 < worst <= 1, "degenerate test")
    print(f"GNS: exact ranks to 120, matrices to {len(d)}, "
          f"largest error/bound in samples {worst:.6f}")


def tree_control():
    # Integer leaf weights give exact masses before taking logarithms.
    rng = np.random.default_rng(87)
    for j in range(24):
        masses = [int(x) for x in rng.integers(1, 150, size=64)]
        if j == 0:
            masses = [1]*64
        total = sum(masses)
        nodes = []
        paths = [[total] for _ in masses]

        def split(i, stop):
            if stop-i == 1:
                return
            pivot = i+1 if j == 0 else int(rng.integers(i+1, stop))
            x, y = sum(masses[i:pivot]), sum(masses[pivot:stop])
            lam = (x*math.log1p(y/x)+y*math.log1p(x/y))/total
            nodes.append((x, y, lam))
            for t in range(i, stop):
                paths[t].append(x if t < pivot else y)
            split(i, pivot)
            split(pivot, stop)

        split(0, len(masses))
        sums = np.cumsum(sorted((v for _, _, v in nodes), reverse=True))
        close(sums[-1], sum(m*math.log(total/m) for m in masses)/total, "entropy")
        for k, s in enumerate(sums, 1):
            worst = sum(m*math.log(total/min(w for w in path if k*w >= total))
                        for m, path in zip(masses, paths))/total
            large = [z for x, y, z in nodes if min(x, y)*k >= total]
            require(len(large) < k and sum(large) <= worst+1e-10
                    and worst <= sum(large)+1+1e-10, "large children")
            require(worst-1-1e-10 <= s <= math.log1p(k)+1e-10, "tree bound")
            if k >= 3:
                t = k*math.log(k)
                j_t = sum(m*math.log(total/min(w for w in path if t*w >= total))
                          for m, path in zip(masses, paths))/total
                require(s <= j_t+(1+math.log(t))/math.log(k)+1e-10, "upper sandwich")
    # Compute the comb example by actual sorted finite weights and then
    # evaluate its analytic bounds beyond explicit enumeration.
    seq = [math.log(2)]
    previous = 2
    for j in (1, 2):
        m = previous**j
        for k in range(2, m+1):
            v = (k*math.log(k)-(k-1)*math.log(k-1))/(previous*m)
            seq.extend([v]*previous)
        seq.sort(reverse=True)
        k = math.floor(previous*math.sqrt(m))
        require(sum(seq[:k]) <= math.log(previous)+k*(1+math.log(m))/(previous*m)
                + 1e-10, "comb dip")
        previous *= m
        close(math.fsum(seq), math.log(previous), "comb endpoint")
    print("Tree: 24 finite partitions, arbitrary cuts and two comb stages")


def same_trials():
    # Quenched vs averaged count on the same set of trials. Enumerate
    # classes by the count of the rarer symbol, without simulated samples.
    h2 = -math.log(p**2+p**4)
    rate = (H+h2)/2
    require(h2 < rate < H, "distinct critical rates")
    for n in (8, 64, 512):
        m = math.ceil(math.exp(rate*n))
        pairs, hits, total = [], [], []
        for rare in range(n+1):
            prob = p**(n+rare)
            mass = math.comb(n, rare)*prob
            total.append(mass)
            hits.append(-mass*math.expm1(m*math.log1p(-prob)))
            pairs.append(mass*(m*prob))
        close(math.fsum(total), 1, "word probabilities")
        close(math.fsum(pairs), m*math.exp(-h2*n), "all matches")
    require(math.fsum(hits) < 0.2 and math.fsum(pairs) > 500, "rare multiple hits")
    print(f"Same trials, n={n}: hit probability {math.fsum(hits):.6f},"
          f" expected matches {math.fsum(pairs):.4f}")

    def prices(mu):
        return np.array([-sum(x*math.log(x) for x in mu),
                         -math.log(sum(x*x for x in mu)),
                         1-sum(x*x for x in mu)])

    def refine(mu, i):
        return mu[:i]+[mu[i]*p, mu[i]*p**2]+mu[i+1:]

    for mu in ([p, p*p], [p, p**3, p**4]):
        fine = refine(mu, 0)
        z = sum(x*x for x in mu)
        diff = prices(fine)-prices(mu)
        close(diff, [mu[0]*H, math.log(z/(z-2*p**3*mu[0]**2)),
                     2*p**3*mu[0]**2], "single split")
        product = [x*y for x in mu for y in (p, p*p)]
        gain = prices(product)-prices(mu)
        close(gain, [H, h2, 2*p**3*z], "independent extra letter")
    require(not math.isclose((prices(refine([p, p*p], 0))-prices([p, p*p]))[1],
                             diff[1]), "collision price depends on the other leaves")
    require(scale(2, powphi(-3)) == sub(ONE, add(powphi(-2), powphi(-4))),
            "finite total inequality surcharge")
    old = 0.
    for k in range(1, 121):
        z = add(scale(fib[k+1], powphi(-2*k)), scale(fib[k], powphi(-2*k-2)))
        exact = add(scale(fib[k+1], powphi(-k)), scale(fib[k], powphi(-k-2)))
        require(mul(powphi(-k), exact) == z, "raw collision sum")
        j = -math.log(value(z))
        require(j > old and k*(-math.log(p))-1e-11 <= j <= -(k+1)*math.log(p)+1e-11,
                "raw envelope")
        require(abs(j-old-H*fib[k]*p**(k-1)) <= 2*p**(2*(k-1))+1e-12,
                "summable layer difference")
        old = j


def coherent_credit():
    # Exponents of each weight in (13). Test all assumptions separately.
    for s, u, r, success, violations in (
        (0, (1, 2), (1, 2), 1., ()),
        (0, (0, 1), (1, 2), p, ()),
        (0, (3, 2), (2, 2), 1., ("output",)),
        (0, (1, 0), (1, 1), 1., ("work",)),
        (2, (1, 2), (2, 3), 1., ("input",)),
    ):
        failed = []
        if s > 0:
            failed.append("input")
        if u[0] > 1 or u[1] > 2:
            failed.append("output")
        if positive(sub(add(*(powphi(-v) for v in r)), ONE)):
            failed.append("work")
        require(tuple(failed) == violations, "credit control")
        k = p**(np.array(r)-(s+np.array(u))/2)
        close(k, math.sqrt(success)*np.sqrt([p, p*p]), "absolute vs normalized")
    require(1/math.sqrt(p) > 1, "noncontractive test")
    # A nontrivial split after a complete first step, then a merger with
    # two parents and parallel edges. Use the actual endpoint marginals.
    for table in (np.array([[p*p, 0], [p**3, 0], [0, p*p]]),
                  np.array([[p*p, p**3], [p**3, p**4]])):
        old, new = table.sum(axis=0), table.sum(axis=1)
        a, b = np.sqrt(old), np.sqrt(new)
        k = table/np.outer(b, a)
        close(norm(k), 1, "contraction")
        close(np.einsum("i,ij,j->", b, k, a), 1, "coherent transfer")
        if len(new) == 3:
            close(mm(k.T, k), np.eye(2), "refinement isometry")
            close(-sum(new*np.log(new))+sum(old*np.log(old)), p*H, "paid split")
        else:
            # Split the first edge again, reverse one phase.
            k[0, 0] *= p-p*p
            require(abs(np.einsum("i,ij,j->", b, k, a)) < 1, "opposite phases")
    print("Credit: literal refinement, merger, cancellation and isolated failed bounds")


def exact_charge_gap():
    p2, p5 = powphi(-2), powphi(-5)
    ell = sub(p2, p5)
    b0 = sub(scale(359, p2), p5)
    require(positive(sub(scale(484, ell), add(b0, ONE))), "charge bound")

    def r(n, m):
        return sub(scale(n-359, p2), scale(m*m-1, p5))

    g, q, d = r(427, 17), scale(-1, r(405, 14)), scale(2, powphi(-17))
    for z in (g, q):
        require(positive(z) and positive(sub(ONE, z)), "nontrivial gap")
    require(positive(sub(g, d)) and positive(sub(scale(3, ell), d)), "small interval")
    require(positive(sub(mul(sub(g, d), q), mul(d, p5))), "sharp slope bound")
    require(17**2+138 == 427 and 1+138+220 == 359, "upper witness")
    require(14**2+209 == 405 and 1+209+149 == 359, "lower witness")
    for m in range(22):
        # Monotone bisection with exact surd signs, no floating floor.
        lo, hi = 0, 512
        require(positive(scale(-1, r(lo, m))) and positive(r(hi, m)), "bracket")
        while hi-lo > 1:
            mid = (lo+hi)//2
            if positive(r(mid, m)):
                hi = mid
            else:
                lo = mid
        zero = r(lo, m) == (0, 0)
        require(zero == (m == 1) and (not zero or lo == 359), "zero branch")
        lower = lo-int(zero)
        require(not positive(sub(g, r(hi, m))), "smaller positive shift")
        require(not positive(add(q, r(lower, m))), "smaller negative magnitude")
    print(f"Exact 22 charge brackets: -{value(q):.12f}, 0, +{value(g):.12f}")


def phase_response():
    # Compute the two returned amplitudes of the 718-dimensional dilation
    # on the only mixed pair; the other 357 channels are scalar blocks.
    def scalar_echo(t, charge):
        z = np.exp(1j*charge*t)
        c, s = math.sqrt(1-p*p), p
        return 0.5*(abs(c*c+z*s*s-1)**2+abs(c*s*(z-1))**2)

    for x in (0., 0.003, p, 1.):
        omega = np.sqrt([1-x, x])
        proj = np.outer(omega, omega)
        identity = np.eye(2)
        ell = p*p-p**5
        w = p*p*identity-p**5*proj
        s = p*identity+(math.sqrt(ell)-p)*proj
        c = math.sqrt(1-p*p)*(identity-proj)+math.sqrt(1-ell)*proj
        u = np.block([[c, -s], [s, c]])
        close(mm(u.T, u), np.eye(4), "dilation")
        close(mm(s, s), w, "edge effect")
        k2 = np.diag([1., 0.])
        # Pair carries charges 1 and 0. Remaining charges are 2, 0, 0 and 354 ones.
        b = np.trace(mm(k2, w))+(4+354)*p*p
        shift = b-(359*p*p-p**5)
        close(shift, p**5*x, "continuous freedom")
        grad = comm(k2, w)
        close(np.sum(abs(grad)**2), 2*shift*(p**5-shift), "attained gradient")
        if 0 < x < 1:
            require(np.linalg.norm(grad) > 0, "rotation must be visible")
        for t in (0., -2.4, 2.4, math.pi):
            v = np.diag([1, 1, np.exp(1j*t), 1])
            echo = mm(mm(u.T, v), u)[:, :2]-np.eye(4)[:, :2]
            j = 0.5*np.sum(abs(echo)**2)+scalar_echo(t, 2)+354*scalar_echo(t, 1)
            close(j, (w[0, 0]+354*p*p)*(1-math.cos(t))+p*p*(1-math.cos(2*t)),
                  "full phase response")
            if t == math.pi:
                close(b-j/2, 4*p*p, "half-turn deficit")
                require(b-j/2 >= 4*ell, "half-turn lower bound")
    print("Phase: full return in mixed and scalar blocks, half-turn and sharp slope")


def formula_bounds():
    # Rational enclosures for the pre-existing expression in Book 02.
    # No reference measurement or proposed decimal digits enter the calculation.
    unit = 10**40
    root = math.isqrt(5*unit*unit)
    require(root*root < 5*unit*unit < (root+1)**2, "sqrt bounds")
    pl, ph = F(root-unit, 2*unit), F(root+1-unit, 2*unit)
    # log(phi) = 2 atanh(p^3). Bound the positive tail geometrically.
    def partial(y):
        return 2*sum(y**j/j for j in range(1, 61, 2))
    a, z = pl**3, ph**3
    hl, hh = partial(a), partial(z)+2*z**61/(61*(1-z*z))
    # sin(12/5): successive terms decrease from the very first term.
    angle = F(12, 5)
    sl = sum((-1)**i*angle**(2*i+1)/math.factorial(2*i+1) for i in range(20))
    sh = sl+angle**41/math.factorial(41)
    require(0 < sl < sh < 1 and 0 < hl < hh < 1, "series ranges")
    tl, th = 359*pl**2-ph**5, 359*ph**2-pl**5
    dl, dh = pl**17*(1+hl*sl), ph**17*(1+hh*sh)
    bl, bh = tl+dl, th+dh
    require(0 < dl < dh < 2*pl**17 and bl > 0, "formula is inside the gap")
    require(2*dl*(pl**5-dh) > F(816338, 10**8)**2, "slope digits")
    for name, l, h in (("b0", tl, th), ("shift", dl, dh), ("b*", bl, bh),
                       ("alpha*", 1/bh, 1/bl)):
        scale10 = 10**24
        lo, hi = int(l*scale10), int(h*scale10)+1
        require(0 < l < h and hi == lo+1, "certified interval width")
        def fixed(n):
            return f"{n//scale10}.{n%scale10:024d}"
        print(f"{fixed(lo)} < {name} < {fixed(hi)}")


if __name__ == "__main__":
    words_and_weights()
    gns()
    finite_readings()
    tree_control()
    same_trials()
    coherent_credit()
    exact_charge_gap()
    phase_response()
    formula_bounds()
