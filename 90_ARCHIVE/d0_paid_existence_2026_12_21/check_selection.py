"""D0 #461. Stabilization of a comparison and selection at a fixed past.

Use the #334 integer displacements and admissions. The probability law for
the selection of orders is a separate mathematical input (SELECTION_RU.md).
"""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import comb, isqrt
from pathlib import Path
import sys

import numpy as np

from check_closure import core
from check_physical_necessity import c, original
from check_reproduction import contacts
from check_work_order import local

if not __debug__:
    raise SystemExit("Run without -O")


def open_and_closed():
    # Same primitive golden birth, same full final labels and unit work
    # coefficients on EVERY permutation step in both clocks.
    a, b = [c.complete_birth(local(3, j), j) for j in (0, 1)]
    assert (a["g"] != b["g"]).nnz == (a["bare"] != b["bare"]).nnz == 0
    assert a["size"] == b["size"] and a["middle"] == b["middle"]
    def K(clock):
        T = contacts(clock, 3, 1)
        counts = (T[:-1] & T[1:]).sum(axis=(1, 2))
        assert min(counts) == max(counts)
        return int(counts[0])
    assert (K(a), K(b)) == (4, 2)
    assert b["ones"]-a["ones"] == 4*(K(a)-K(b))
    print("Matched open weights, different closed counts:", a["ones"], b["ones"])


def separation():
    # The observed integers in a seven-node row. Bound 128 permits
    # arbitrary errors of two ticks. Isolate the other changed site by
    # choosing one of the FOUR coordinate directions (no wrap-around).
    n = 2**20
    m, d = n**6, isqrt(n)
    center = (0,)*4
    rows = [center]+[tuple(j*int(i == a) for i in range(4))
                     for a in range(4) for j in range(1, 7)]
    def sixth(x, axis):
        return sum((-1)**j*comb(6, j)*x[tuple(j*int(i == axis) for i in range(4))]
                   for j in range(7))
    for t, a in product((-2, 0, 2), range(4)):
        x = {p: m + n**4*p[1]**2//32 + t*(-1)**sum(p) for p in rows}
        assert sixth(x, a) == 64*t
        for sign in (-1, 1):
            y = x.copy()
            y[center] += d*sign
            assert abs(sixth(y, a)) > 128
            for z in rows[1:]:
                other = y.copy()
                other[z] -= d
                b = next(i for i in range(4) if z[i] == 0)
                assert abs(sixth(other, b)) > 128
    print("Sixth-difference separation: raw radius 128, shift", d)


def odds():
    # Exhaust a small, exact incidence system. Nine distinct parents,
    # several favourable proposals from each, both directions represented.
    U = list(product(range(3), repeat=2))
    masses = {x: F(i+1, 45) for i, x in enumerate(U)}
    assert sum(masses.values()) == 1
    m, r, d = 2, F(1, 3), 8
    out, parent = defaultdict(F), {}
    for x in U:
        for j, sign in product(range(m), (-1, 1)):
            y = list(x)
            y[j] += sign*d
            # Only one sign wins per coordinate.
            if sign == (-1)**(x[j]+j):
                y = tuple(y)
                assert y not in parent and y not in masses
                parent[y] = x
                out[y] += masses[x]*r/(2*m)
            else:
                out[x] += masses[x]*r/(2*m)
        out[x] += masses[x]*(1-r)
    assert sum(out.values()) == 1 and len(parent) == 18
    for y, x in parent.items():
        assert out[y] >= r*out[x]/(2*m)
    good = sum(out[x] for x in U)
    assert good*(1+r/2) <= 1
    # Correlated histories: the bound uses consecutive conditional masses.
    s, arrival = F(1), F(0)
    for i in range(1, 129):
        arrival += F(1, 2*i)
        s /= 1+F(1, 2*i)
        assert (1+arrival)*s <= 1
    assert np.isclose(float(s), .0781, atol=.001)
    print("Issued mass on nine centres", good, "distinct alternatives", len(parent))
    print("Conditional survival bound after 128 releases %.9f" % float(s))


def trigger():
    # Certified rational bounds for p, from p+p^2=1.
    l, u = F(618, 1000), F(619, 1000)
    assert l*l+l < 1 < u*u+u and 2*l > 1 > 2*u*u
    for r in (3, 10, 20, 40):
        assert F(2)**(r-1)*l**r > F(1, 2)
        assert F(2)**(r-1)*u**(2*r) < F(1, 2)
    # Deterministic allocation of 2m signed questions from golden cylinders.
    # Exact pairs a+b*p, p^2=1-p. Multiplication by p and p^2.
    def sign(v):
        a, b = v
        if not b:
            return a >= 0
        c0 = 2*a-b
        if b > 0:
            return c0 >= 0 or c0*c0 <= 5*b*b
        return c0 >= 0 and c0*c0 >= 5*b*b
    def split(x):
        a, b = x
        return (b, a-b), (a-b, 2*b-a)
    for m in (1, 2, 13, 74):
        leaves = [(1, 0)]
        while not sign((1-4*m*leaves[0][0], -4*m*leaves[0][1])):
            leaves = [y for x in leaves for y in split(x)]
        a, b, j = 0, 0, 0
        buckets = [[0, 0] for _ in range(2*m)]
        for v, w in leaves:
            if sign((2*m*a-j-1, 2*m*b)):
                j += 1
            buckets[j][0] += v
            buckets[j][1] += w
            a, b = a+v, b+w
        assert (a, b) == (1, 0)
        assert all(sign((4*m*v-1, 4*m*w)) for v, w in buckets)
    print("Golden prefix tests: 2p > 1 > 2p^2, each signed draw has mass >= 1/(4m).")


def curved(X):
    return c.scene.field(1.21+np.einsum("ij,j->i", X, c.scene.P[0]))


def joint_count(n, sample, markers, changes):
    # A node and its outgoing links have all affected loops in the
    # owner's joint support. Return the integer change of K in q*D2 units.
    inputs = {}
    for i, step in changes:
        point = [0]*4
        if 16 <= i < 64:
            point[((i-16)//6) % 4] = 1
        u = inputs.setdefault(tuple(point), np.zeros(74, dtype=int))
        assert u[i] == 0
        u[i] = step
    return -original(n, sample, markers, inputs)


def jumps(n, sample, markers):
    for i, sign in product(range(74), (-1, 1)):
        count = joint_count(n, sample, markers, [(i, sign*isqrt(n))])
        yield i, sign, F(count, 96*n**40)


def distinguishability(counts, b):
    # Ordered, independent runs. Check the actual integer comparator,
    # including ties, before using its concentration formula.
    changed = 0
    for v, w in product(counts, repeat=2):
        plus, minus = v+b >= w, v >= w+b
        assert plus-minus == int(-b <= v-w < b)
        changed += plus-minus
    assert all((v+b >= v) and (v < v+b) for v in counts)
    return F(changed, len(counts)**2)


def affine_controls(markers):
    # Goal from the continuum y equation at the origin, choices from
    # the independent integer experiment. One slot in each of m copies.
    n = 8
    b = 96*n**40
    print("case,goal,shared,one,two,four")
    for slope in (F(0), F(1, 4), F(1, 16), F(1, 32), F(1, 64)):
        def field(x):
            v = np.zeros((len(x), 74))
            v[:, :16] = np.eye(4).ravel()
            v[:, 64] = c.a*np.tanh(np.log1p(float(slope)*x[:, 0])/4)
            return v
        low, high = [joint_count(n, field, markers, [(66, r)]) for r in (1, -1)]
        assert (low, high) == (-4*slope*b, 4*slope*b)
        goal = int(3*slope/4 == 0)
        checks = [int(m*(high-low) < b) for m in (1, 2, 4)]
        print(slope, goal, int(high-high < b), *checks, sep=",")


def blind_bit(markers, lapse):
    # Restricted exact controls for the theorem, not a simulation of
    # uniform sampling on the entire spacetime volume.
    n = 8
    b = 96*n**40
    assert distinguishability([0, b], b) == F(3, 4)
    axes = (0, 5, 16, 64, 66, 70)
    print("Two independent runs, 4 of 6 overlapping inputs, n=8, response gap")
    for label, sample, expected in (("flat", "flat", 1), ("curved", curved, 1),
                                    ("affine", "affine", F(5, 9)), ("lapse", lapse, F(7, 9))):
        counts = [joint_count(n, sample, markers, zip(sites, word))
                  for sites in combinations(axes, 4)
                  for word in product((-1, 1), repeat=4)]
        assert len(counts) == 240
        p = distinguishability(counts, b)
        print(label, p, "pairs", len(counts)**2, "shared reconstruction", 1)
        assert p == expected

    # Each slot is in a separate old copy. Exhaust the signed block
    # by its two extreme counts. No bound on computation time is inferred.
    print("Two extremal orientations, m=floor(sqrt(n)), spread in reference units")
    print("n, m, curved e11, lapse e11, affine y, flat y")
    for n in (8, 16, 32, 64):
        b, m = 96*n**40, isqrt(n)
        spread = []
        for sample, i in ((curved, 5), (lapse, 5), ("affine", 66), ("flat", 66)):
            pair = [joint_count(n, sample, markers, [(i, s)]) for s in (-1, 1)]
            spread.append(F(m*abs(pair[1]-pair[0]), b))
        assert spread[0] < 1 <= spread[1] and spread[2:] == [2*m, 0]
        print(n, m, *("%.9g" % float(v) for v in spread))

    print("Affine and flat controls on m=n^2 different y addresses at time zero")
    print("n, m, affine gap, n*gap, flat gap, shared reconstruction")
    for n in (8, 16, 32, 64):
        b, m = 96*n**40, n*n
        for sign in (-1, 1):
            delta = [(66, sign)]
            assert joint_count(n, "flat", markers, delta) == 0
            assert joint_count(n, "affine", markers, delta) == -sign*b
        # y enters only at the base of each loop. No other y can affect
        # those terms. Every base has the same affine data on this slice.
        p = F(sum(comb(m, k)**2 for k in range(m+1)), 4**m)
        assert p == F(comb(2*m, m), 4**m)
        assert F(1, 4*m) <= p*p <= F(1, m+1)
        print(n, m, "%.10f %.10f" % (float(p), float(n*p)), 1, 1)
    # Four real joint calls, with every one of the 74 slots touched before
    # any internal equation is imposed. Cross terms must not be discarded.
    for sample in (curved, lapse):
        for sign in (-1, 1):
            steps = [(i, sign*(-1)**i) for i in range(74)]
            v = joint_count(32, sample, markers, steps)
            if sample is curved:
                assert abs(v) < 96*32**40
            else:
                assert abs(F(v, 96*32**40)-sign*F(2, 3)) < F(1, 1000)
    print("Four simultaneous 74-input changes evaluated by the original counter.")


def fields():
    markers = c.literal_retention()
    lapse = core(np.diag([1., -1., -1.])/16)
    affine_controls(markers)
    blind_bit(markers, lapse)
    print("n, d, maximum gain / reference on the curved solution and on the lapse, winning rows")
    for n in (8, 16, 32, 64):
        sol = list(jumps(n, curved, markers))
        off = list(jumps(n, lapse, markers))
        assert len(sol) == len(off) == 148
        top = max(v for _, _, v in sol)
        own = max(v for _, _, v in off)
        wins = [(i, s) for i, s, v in off if v >= 1]
        print(n, isqrt(n), "%.9g %.12g" % (float(top), float(own)), wins, flush=True)
        assert wins == [(5, -1)]
        assert abs(own/isqrt(n)-F(2, 3)) < F(1, n*n)
        assert top < 1
        # At flat data a two-coordinate excursion pays 96*n^41 units.
        # The full spectrum coefficient is 33*j(1)*(2*l-2)*q*D2.
        x, z = (0,)*4, (2, 0, 0, 0)
        u, v = np.zeros(74, dtype=int), np.zeros(74, dtype=int)
        u[66], v[64] = n**3, -n**3
        assert original(n, "flat", markers, {x: u, z: v}) == -96*n**41
        # Lower bounds 33*j(1)>=33/2^20 and log(phi)>1/3.
        assert 11*96*n**41 > 2**20*80*n**6
    print("1184 signed jumps and 4 saddle comparisons on original integer counts.")
    print("Conditional results. No M1 requirement of anonymous readout. GR_closed=false.")


def revised_clock():
    # The earlier tests still use clock334.c. Check this application on
    # the actual 0322296d owner, including the full turn and final exchange.
    owner = (Path(__file__).resolve().parents[2] /
             "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/"
             "2026-12-18/check_gr_execution.py")
    expected = "1ab5c388eeebd1cff19121d6b5cd759ccaa0a22375259896f30c1ea1a5a65b3c"
    if sha256(owner.read_bytes()).hexdigest() != expected:
        raise RuntimeError("Use the #334 owner at 0322296df75c39b3622667044f9c62dcd2494076")
    spec = spec_from_file_location("charged_clock", owner)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def renewal_clock(v, turn):
    """Compare one return against two same-time active/pending odds.

    All weights on the open clock come from squared occupied columns.
    There is one parent per reached name. No passive closing edge in K.
    """
    from scipy import sparse

    unit = np.arange(4)
    last = np.array([0, 2, 1, 3]) if turn else unit
    clock = v.complete_birth([unit, unit, last], turn, mode="locked")
    S, G, P = (clock[k] for k in ("S", "g", "P"))
    L, n = clock["ticks"], clock["size"]
    V = sparse.block_diag((S, G), format="csr")
    size = V.shape[0]
    assert V.shape == (n+G.shape[0], n)
    assert np.all(np.diff(V.indptr[:3]) == 0)
    assert np.all(np.diff(V.indptr[2:]) == 1)
    # Each column propagates forward, including the two roots A and B.
    M = V.multiply(V).tocsc()
    active = np.r_[P.diagonal(), np.ones(size-n)].astype(bool)
    assert np.allclose(M.sum(axis=0).A1, 1, rtol=0, atol=1.e-13)
    assert np.all(V.indices < np.arange(2, size))
    stage = np.zeros(size, dtype=int)
    for child, parent in enumerate(V.indices, start=2):
        stage[child] = stage[parent]+1
    A = np.unique(stage, return_index=True)[1]
    assert len(A) == L+1 and A[-1] == n and np.all(active[A])
    links = M.tocsr()
    assert np.array_equal(links.indices[A[1:]-2], A[:-1])
    assert np.all(links.data[A[1:]-2] == 1)

    def children(x):
        lo, hi = M.indptr[x:x+2]
        return M.indices[lo:hi], M.data[lo:hi]

    # B -> BA (already available) or BB (waiting). Use BA to test
    # the second release from a genuinely available initial name.
    b = [1]
    pending = []
    for j in (0, 1):
        ys, law = children(b[-1])
        y, = ys[active[ys]]
        q, = ys[~active[ys]]
        assert active[b[-1]] and stage[q] == stage[y] == j+1
        assert abs(law[ys == q].item()-v.p**2) < 1.e-14
        b.append(y)
        pending.append(q)

    # One fixed question about the first birth. Keep the positive early
    # receipt, or carry both labels to the final exchange and read them there.
    prob = np.zeros(size)
    prob[:2] = [v.p, 1-v.p]
    delayed = np.zeros(size, dtype=bool)
    hits = np.zeros(size, dtype=int)
    for y, x in enumerate(V.indices, start=2):
        prob[y] = prob[x]*links.data[y-2]
        delayed[y] = delayed[x] or y == pending[0]
        hits[y] = hits[x]+int(active[y])
    early = (stage == 1) & active
    late = stage == L
    e, d = prob[early].sum(), prob[late & delayed].sum()
    assert abs(d-v.p**4) < 1.e-12 and abs(e+d-1) < 1.e-12
    assert abs(prob[late & ~delayed].sum()-e) < 1.e-12
    # No absolute terminal calibration. Count only the named Q descendants.
    for j in range(L):
        raw = prob*np.where(stage > j, v.p**2, 1.)
        saved_odds = raw[late & delayed].sum()/raw[early].sum()
        final_odds = raw[late & delayed].sum()/raw[late & ~delayed].sum()
        assert abs(saved_odds*e/d-(v.p**2 if j else 1.)) < 1.e-12
        assert abs(final_odds*e/d-1) < 1.e-12
    # Independent cross-check by number of actual receipts. At closure
    # include paths still missing an answer, once, with their pending tag.
    margins = []
    for s in range(1, L):
        cut = active & ((hits == s) | (late & (hits < s)))
        assert (stage[cut] >= s).all() and abs(prob[cut].sum()-1) < 1.e-12
        assert (stage[cut & delayed] > s).all()
        assert abs(prob[cut & delayed].sum()-v.p**4) < 1.e-12
        assert abs(prob[A[s]]-v.p) < 1.e-12 and cut[A[s]]
        total = np.dot(prob[cut], np.where(stage[cut] > s, v.p**2, 1.))
        margins.append(v.p/total-v.p)
    assert min(margins) >= v.p**6-1.e-12
    print("Saved first receipt vs final reread, late mass, fees detected:",
          "%.12g" % d, L-1, 0, "minimum ordinal excess", "%.12g" % min(margins))

    # First-hit probabilities by forward propagation to the next P,
    # independently for every available start, including rejected inputs.
    fronts = M @ sparse.diags(active[:n].astype(float))
    stop = sparse.diags(active.astype(float))
    wait = sparse.diags((~active[:n]).astype(float))
    K = sparse.csr_matrix(V.shape)
    for _ in range(L):
        K += stop @ fronts
        fronts = M @ (wait @ fronts[:n])
        fronts.eliminate_zeros()
        if not fronts.nnz:
            break
    K.eliminate_zeros()
    assert fronts.nnz == 0 and np.max(np.diff(K.indptr)) == 1
    assert np.allclose(K.sum(axis=0).A1, active[:n], rtol=0, atol=1.e-12)
    end = np.flatnonzero(np.diff(K.indptr))
    start = K.indices
    assert np.all(stage[end] > stage[start])
    assert abs(K.data[(start == 1) & (stage[end] >= 2)].sum()-v.p**2) < 1.e-13
    assert np.array_equal(end[start == 0], [A[1]])
    origins = np.flatnonzero(active[:n])
    a_mask = np.isin(start, A[:-1])
    assert np.array_equal(end[a_mask], A[1:])

    def receipt(g):
        prod = np.r_[1., np.cumprod(g)]
        kernel = K.data * prod[stage[end]] / prod[stage[start]]
        row = np.bincount(start, weights=kernel, minlength=n)
        return kernel, row

    def fixed_cuts(g, r):
        rel = []
        for j in (0, 1):
            # Compare the ratio of two old names before and after
            # selection, on occupied columns at equal elapsed time.
            a0 = v.p * M[A[j+1], A[j]]
            q0 = (1-v.p) * v.p**j * M[pending[j], b[j]]
            after_a = a0*g[j]*r[A[j+1]]
            after_q = q0*g[j]
            rel.append((after_a/after_q)/(a0/q0))
        return np.array(rel)

    def hidden(g):
        # The second receiver may really select again, as in #458 (57).
        # The terminal effect can depend on the preceding named arrival.
        kernel, row = receipt(g)
        c0 = row[origins].min()
        r = np.ones(size)
        r[end] = c0/row[start]
        assert r.max() <= 1+1.e-13 and r.min() > 0
        got = np.bincount(start, weights=kernel*r[end], minlength=n)
        assert np.allclose(got[origins], c0, rtol=0, atol=1.e-12)
        # At g only A needs the next real transition, of unit weight in
        # this hostile control. Its terminal acceptance is c0.
        keep = (start == 1) | a_mask
        next_mass = np.r_[got, c0]
        twice = np.bincount(start[keep], weights=(
            kernel[keep]*r[end[keep]]*next_mass[end[keep]]), minlength=n)
        assert np.allclose(twice[np.r_[A[:-1], 1]], c0*c0, rtol=0, atol=1.e-12)
        h = fixed_cuts(g, r)
        assert g.min() >= h[1]*(1-(1-h[0])/v.p**2)-1.e-12
        return h

    assert np.allclose(hidden(np.ones(L)), 1, atol=1.e-12, rtol=0)
    misses = [[], []]
    for j in range(L):
        g = np.ones(L)
        g[j] = v.p**2
        h = hidden(g)
        assert min(h) < .9
        for i in (0, 1):
            if abs(h[i]-1) < 1.e-12:
                misses[i].append(j)
    assert misses == [[0], [1]]
    for power in (.99, v.p**2):
        assert max(hidden(np.full(L, power))) < 1-1.e-5
    # Without a common normalization across origins a loss only on the
    # real last exchange is invisible even in every conditional K row.
    g = np.ones(L)
    g[-1] = v.p**2
    lost, row = receipt(g)
    assert np.max(abs(lost/row[start]-K.data)) < 1.e-12
    assert np.max(abs(fixed_cuts(g, np.ones(size))-1)) < 1.e-12
    assert abs(row[A[-2]]-v.p**2) < 1.e-12 and abs(row[1]-1) < 1.e-12

    # Restore the actual last exchange and passive map only for the bill.
    # Include the old birth detail columns. Never use I-(PTP)*PTP for a loss.
    Q = sparse.eye(n, format="csr")-P
    def archive(amplitude):
        T = sparse.hstack((S, amplitude*(clock["R"] @ G)), format="csr")
        B = Q @ T @ P
        gram = (B @ B.T).tocsr()
        d = gram.diagonal()
        assert np.max(abs((gram-sparse.diags(d)).data), initial=0.) < 1.e-12
        return -33*np.log1p(-v.z*d).sum(), d
    whole, d0 = archive(1.)
    charged, d1 = archive(v.p)
    changed = abs(d0-d1) > 1.e-12
    assert changed.sum() == G.shape[0]-2
    assert np.allclose((d0-d1)[changed], v.p*(1-v.p**2), atol=1.e-12, rtol=0)
    lower = 33*v.z*changed.sum()*v.p*(1-v.p**2)
    # The final incoming block is orthogonal to its image. Bound the
    # normalized heat difference even if it has the unfavourable sign.
    assert np.max(abs((clock["R"] @ G)[-G.shape[0]:].data), initial=0.) == 0
    assert whole-charged >= lower > 1/22
    print("Renewal, turn, states, steps, active starts, stops:", turn, n, L,
          len(origins), len(end))
    print("Reselection conceals all", L, "single fees in both prior tables.",
          "Undetected by cut 0 / cut 1 alone:", misses)
    print("Last fee: conditional rows unchanged, affected modes, archive change, lower bound",
          changed.sum(), "%.12g %.12g" % (whole-charged, lower))
    print("Same order, full price gap greater than %.9f" % (lower-1/22-1.e-9))
    return whole, charged


def retained_gain(v, markers):
    """Use the actual integer counter, before division by the price gain."""
    for n in (64, 256):
        m, t = n**6, n**12*isqrt(n)
        gain = 32*(2*t)**4//n**8
        capacity = 16*192*3*(16*t)**3*(n//16)**4
        assert F(capacity, gain) == F(9, 8*isqrt(n))

        def compare(first_link=0, affine=False, centre=0):
            def sample(site):
                x = [0]*74
                for i in (0, 5, 10, 15, 64, 65):
                    x[i] = m
                x[16] = first_link
                if affine:
                    # The stored coordinate advances by two per lattice step.
                    x[64] += (2*centre+site[0])*(n**5//(2*isqrt(n)))
                return tuple(x)
            raw = v.issued_differences(n, sample, markers, widths=(m, t))
            assert len(raw) == 74 and all(len(pair) == 2 for pair in raw)
            assert max(abs(x) for pair in raw for x in pair) <= capacity
            return {i: tuple(F(x, gain) for x in pair)
                    for i, pair in enumerate(raw) if any(pair)}

        if n == 64:
            # Translation invariance covers the entire interior with its collar.
            old = compare(first_link=1)
            d = F(1, 2**25)
            assert old == {31: (-d, d), 38: (-d, d)}
            assert d/n**5 == F(1, 2**55)  # h^4 volume, K=h omega
            print("One link component within rounding, all 148 admitted.",
                  "Old nonzero signed counts / gain:", old)
        assert not compare()
        for x in (-n//32, 0, n//32):
            rows = compare(affine=True, centre=x)
            assert set(rows) == {66}
            a, b = rows[66]
            assert a == -b and F(1, 2) < a*isqrt(n) < 1
            if x == 0:
                assert a*isqrt(n) == F(3, 4)
            print("Sharp gain test, n, site, row 66 * sqrt(n), threshold * sqrt(n):",
                  n, x, a*isqrt(n), F(capacity*isqrt(n), gain))

    # Fixed schedule by binary address length. Verify the rational bound
    # p < 5/8 and p^6 < 1/16 without computing an underflowing power.
    u = F(5, 8)
    assert u*u+u > 1 and 16*u**6 < 1
    print("Fixed fee per address bit: 16*(5/8)^6 =", 16*u**6, "< 1")


def charging():
    v = revised_clock()
    x, y = [renewal_clock(v, t) for t in (0, 1)]
    # Same fees for each orientation. The heat terms cancel by conjugacy.
    for d in np.subtract(y, x):
        assert abs(d+132*np.log1p(-v.z)) < 1.e-12
    print("Two paid orders at fixed fee, total price differences:", np.subtract(y, x))
    v.early_measurement()
    markers = v.literal_retention()
    v.old_dial(markers)
    retained_gain(v, markers)


if __name__ == "__main__":
    print("Python", sys.version.split()[0], "NumPy", np.__version__)
    open_and_closed()
    separation()
    odds()
    trigger()
    fields()
    charging()
