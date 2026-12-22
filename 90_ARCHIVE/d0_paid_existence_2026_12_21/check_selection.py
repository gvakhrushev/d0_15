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
    # the actual 23886b1b owner, including the full turn and final exchange.
    owner = (Path(__file__).resolve().parents[2] /
             "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/"
             "2026-12-18/check_gr_execution.py")
    expected = "e3a6a63bfd224176038aa9c393ec7be9edb77f69f1dc2e98b12a4aa587e47112"
    if sha256(owner.read_bytes()).hexdigest() != expected:
        raise RuntimeError("Use the #334 owner at 23886b1b47c1e0538ec447f7ddd5b29169397805")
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


def delivered_response(v):
    """Read the old sign on the input and at full exchanges only.

    Compute each carrier's true open, unnormalized transfer. Its two
    columns are indexed by the initial signature. R is never a second g.
    """
    from scipy import sparse as sp

    p = v.p
    unit, swap = np.arange(4), np.array([0, 2, 1, 3])
    base = v.complete_birth([unit, swap], 1, mode="released")
    extended = v.complete_birth([unit, unit], 0, base,
                                (11, [unit, swap], 1), "released")
    initial = np.array([p, p*p])
    terminal = []
    for clock, previous in ((base, 0), (extended, base["ticks"])):
        # Replay the proposed #334 interval calculation before testing
        # whether a full exchange alone would suffice.
        v.ordered_calls(clock, previous)
        S, g = clock["S"], clock["g"]
        V = sp.block_diag((S, g), format="csr")
        assert np.all(np.diff(V.indptr)[2:] == 1)
        assert np.all(V.indices < np.arange(2, V.shape[0]))
        # Independent reconstruction from the tree, including the old g.
        multiplicity = np.bincount(V.indices, minlength=V.shape[1])
        assert set(multiplicity) == {1, 2}
        degree = multiplicity[V.indices]
        active = np.r_[clock["P"].diagonal(), np.ones(g.shape[0])]
        increment = (degree == 2)*(2-active[2:])
        assert np.allclose(V.data**2, p**increment, atol=2.e-14, rtol=0)
        nominal = np.r_[1, 2, increment]
        origin = np.zeros(V.shape[0], dtype=int)
        origin[1] = 1
        stage = np.zeros(V.shape[0], dtype=int)
        for y, x in enumerate(V.indices, start=2):
            origin[y] = origin[x]
            nominal[y] += nominal[x]
            stage[y] = stage[x]+1
        end = g.shape[0]
        mu = p**nominal[-end:]
        assert abs(mu.sum()-1) < 1.e-12 and list(origin[-end:]).count(0) == 1
        assert stage[-end:].min() == stage.max() == clock["ticks"]
        assert np.all(np.diff(stage) >= 0)
        # Propagate columns in chronological order, without observing P/Q.
        edges = np.r_[0, np.where(np.diff(stage))[0]+1, len(stage)]
        def issue(data):
            out = np.eye(2)
            for a, b, c in zip(edges, edges[1:], edges[2:]):
                parents = V.indices[b-2:c-2]-a
                assert parents.min() >= 0 and parents.max() < b-a
                out = data[b-2:c-2, None]*out[parents]
            actual = (out**2) @ initial
            factor = actual.sum()
            assert np.max(abs(actual/(mu*factor)-1)) < 1.e-11
            assert np.max(abs(out.T@out-factor*np.eye(2))) < 1.e-11
            return out, factor

        bare, total = issue(V.data)
        assert abs(total-1) < 1.e-12
        # Test both channels and their effects using unequal, unknown
        # receiver strengths. They act on already occupied terminal axes.
        sensor = np.array([.73, .41])
        local = sensor[origin[-end:]]
        assert np.max(abs(local[:, None]*bare-bare*sensor)) < 1.e-12
        assert np.max(abs(local[:, None]**2*bare-bare*sensor**2)) < 1.e-12
        lifted = bare.T @ (local[:, None]**2*bare)
        assert np.max(abs(lifted-np.diag(sensor**2))) < 1.e-12
        # One surplus unit on *each* release's final exchange. The raw
        # archive detector still respects the #334 intertwiners, because
        # each replacement final column has the same tariff.
        dates = [clock["ticks"]] + ([previous] if previous else [])
        extra = np.isin(stage[2:], dates)
        paid, z = issue(V.data*np.where(extra, p, 1.))
        R = paid.T @ (local[:, None]**2*paid)
        assert np.max(abs(R-z*lifted)) < 1.e-12
        assert abs(R[0, 0]/lifted[0, 0]-p**(2*len(dates))) < 1.e-12
        # For arbitrary inputs, even with a spectator, conditioning hides
        # this fee. Testing the raw operator is a different question.
        psi = np.array([[.1, .4j], [.2-.3j, .7]])
        def reduced(X):
            Y = X @ psi
            B = Y.conj().T @ Y
            return B/np.trace(B)
        assert np.max(abs(reduced(paid)-reduced(bare))) < 1.e-12
        # Remove the full signature test. A alone then passes even if
        # there is a real excess unit on every B at the last exchange.
        only_b = V.data.copy()
        only_b[-end+1:] *= p
        row = only_b[-end:]**2/g.data**2
        assert row[0] == 1 and np.max(abs(row[1:]-p**2)) < 1.e-12
        dist = mu*row
        assert dist[0]/dist.sum() > p and abs(dist.sum()-p-p**4) < 1.e-12
        # A local calibration depending on the release can conceal the
        # fee in a composed readout but fails the separate detector test.
        wanted = p**6
        rescaled = wanted/z
        assert 0 < rescaled < 1 and abs(rescaled*z-wanted) < 1.e-12
        assert abs(rescaled-wanted) > 1.e-3
        # Shift an entrance fee through BB, as in the #334 hostile case.
        # It passes every full-to-full test after the first release.
        shifted = V.data.copy()
        shifted[stage[2:] == 1] *= p
        bb, = np.flatnonzero((stage == 1) & (active == 0))
        shifted[bb-2] /= p
        shifted[V.indices == bb] *= p
        moved, prefix = issue(shifted)
        assert np.max(abs(moved-p*bare)) < 1.e-12
        assert abs(prefix-p*p) < 1.e-12
        # Use the actual paid path to A and all terminal B rows. The first
        # column is the initial sign, not a new trial at the first g.
        assert np.array_equal(np.flatnonzero(origin[-end:] == 0), [0])
        paths = np.flatnonzero(origin == 0)
        assert np.array_equal(stage[paths], np.arange(clock["ticks"]+1))
        assert np.array_equal(V.indices[paths[1:]-2], paths[:-1])
        factors = []
        for word, data in ((bare, V.data), (paid, V.data*np.where(extra, p, 1.)),
                           (moved, shifted)):
            record = (word**2) @ initial
            a_path = np.r_[1., np.cumprod(data[paths[1:]-2]**2)]
            assert abs(p*a_path[-1] - record[0]) < 1.e-12
            factors.append(two_readers(p, a_path, record))
        assert np.allclose(factors, [1, z, prefix], atol=1.e-12, rtol=0)
        print("Paired odds from root, leaves, plain, each g, shifted BB:",
              end, "%.12g %.12g %.12g" % tuple(factors))
        if previous:
            # Moving BOTH early deadlines to the previous g loses an
            # entrance fee. A fee at the last g remains visible.
            old = terminal[-1]
            assert abs(factors[1]/old[0]-p*p) < 1.e-12
            assert abs(factors[2]/old[1]-1) < 1.e-12
        terminal.append((z, prefix))
        print("Full exchange, leaves, raw A ratios (per exchange, shifted BB):",
              end, "%.12g %.12g" % (z, prefix))
        print("B-only excess, A share. Compensator for a fixed raw answer:",
              "%.12g %.12g" % (dist[0]/dist.sum(), rescaled))
    assert terminal[1][0] < terminal[0][0] < 1
    assert abs(terminal[1][1]-terminal[0][1]) < 1.e-12


def cross_ratio(odds_table):
    return odds_table[0, 1]*odds_table[1, 0]/(odds_table[0, 0]*odds_table[1, 1])


def two_readers(p, a_path, record):
    """Each pair of deadlines has its own normalization. Include all B.

    This models two possible connection schemes. The sparse word itself
    does not specify which one a physical reader receives.
    """
    # Unequal local efficiencies. The B operation is blind to the two
    # switches on A. Even its response to individual names can vary.
    left, right = (.73, .47), (.41, .37)
    b = record[1:] @ np.where(np.arange(len(record)-1) % 2, .62, .53)
    def read(through_end, L, R):
        odds_table = {}
        for i, j in product(range(2), repeat=2):
            deadline = -1 if through_end or i or j else 0
            a = p*a_path[deadline]*L[i]*R[j]
            pa, pb = a/(a+b), b/(a+b)
            assert pa > 0 and pb > 0 and abs(pa+pb-1) < 1.e-14
            odds_table[i, j] = pa/pb
        return odds_table
    shared = cross_ratio(read(False, left, right))
    assert abs(shared-a_path[-1]) < 1.e-12
    assert abs(cross_ratio(read(True, left, right))-1) < 1.e-12
    # Distinct sensitivities, constant within a reader. When both
    # answers are collected only at g, neither intervention signals.
    for late in (False, True):
        O = read(late, (.73, .73), (.41, .41))
        stable = all(abs(O[i, 0]-O[i, 1]) < 1.e-12 for i in range(2))
        assert stable == (late or abs(a_path[-1]-1) < 1.e-12)
    return shared


def private_switches():
    # No reader needs the other's record. Intervening on one encoding
    # or disabling one reader does not change the other verdict.
    def lines(x, y, i, j):
        l = None if i is None else ((x ^ i) != (y ^ i))
        r = None if j is None else (((x+j) % 2 + (y+j) % 2) == 1)
        return l, r
    for x, y, i, j in product(range(2), repeat=4):
        q = (x != y)
        assert lines(x, y, i, j) == (q, q)
        assert lines(x, y, i, None) == (q, None)
        assert lines(x, y, None, j) == (None, q)
    # Every choice of three readings is compatible with both scales.
    keys = list(product(range(2), repeat=2))
    fixed = dict(zip(keys, [F(2, 3), F(3, 4), F(4, 5), F(9, 10)]))
    for omit, z in product(keys, (F(1), F(1, 4))):
        O = dict(fixed)
        ratio = cross_ratio(O)
        O[omit] *= z/ratio if sum(omit) == 1 else ratio/z
        L, R = (O[0, 0], O[1, 0]/z), (1, O[0, 1]/(z*O[0, 0]))
        assert all(O[i, j] == L[i]*R[j]*(z if i or j else 1) for i, j in keys)
        assert all(O[k] == fixed[k] for k in keys if k != omit)
    # Simple falsification at a non-unit scale. A single joint change
    # to the early/early record can hide the entire loss.
    O = dict(zip(keys, [F(4), F(1), F(1), F(1)]))
    assert cross_ratio(O) == F(1, 4)
    O[0, 0] *= F(1, 4)
    assert cross_ratio(O) == 1 and len(set(O.values())) == 1
    print("Private switches, any omitted cell, shared vs delayed:", F(1, 4), 1)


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
    delivered_response(v)
    private_switches()
    causal_receipts(v, markers)


def causal_receipts(v, markers):
    """Use the full-turn counter, with its T=n**12, not the early rate.

    Test the graph of nearest-neighbour relays in #334. This graph need
    not be the physical dependency graph of the program deciding the
    matches. In particular a copy of the sign at each start changes it.
    """
    def ball(r):
        # Exact count on the unrestricted 4D integer grid. An upper
        # bound when the window clips the causal future of one site.
        return sum(2**k * comb(4, k)*comb(r, k) for k in range(5))

    seed = (0,)*4
    reach = {seed}
    for r in range(6):
        assert len(reach) == ball(r)
        reach |= {tuple(x[j]+s*(j == k) for j in range(4))
                  for x in reach for k in range(4) for s in (-1, 1)}

    # Relay across a cut: L_j is paired to R_{j+1}. One initially
    # extra L and one unused L at the far end. Their sites differ.
    for length in range(1, 9):
        L = set(range(length+1))
        R = set(range(1, length+1))
        matched = {(x, x+1) for x in range(length)}
        U = L - {x for x, _ in matched}
        W = R - {x for _, x in matched}
        assert U == {length} and W == set()
        assert len(L)-len(R) == len(U)-len(W)
        # Same local update on both sides, the sign arriving from 0.
        for sources in ({0}, L):
            cone = sources.copy()
            for tick in range(length+1):
                same_outside = (U-cone == W-cone)
                assert same_outside == (sources == L or tick >= length)
                if same_outside:
                    assert len(L)-len(R) == len(U & cone)-len(W & cone)
                cone |= {x+1 for x in cone if x < length}

    print("Full turn: n, row, residual, minimum affected starts,"
          " minimum grid radius, last relay distance")
    for n in (32, 64, 128, 256):
        def affine(x):
            values = [0]*74
            for j in (0, 5, 10, 15, 64, 65):
                values[j] = n**6
            values[64] += x[0]*n**5//8
            return tuple(values)
        signed = v.issued_differences(n, affine, markers)
        peak, area, missing = v.local_box(n, signed)
        assert len(signed) == 74 and peak == F(3, 16) and missing == [66]
        T = n**12
        cap = 96*192*(16*T)**3
        unit = 128*(2*T)**4//n**8
        for j, (minus, plus) in enumerate(signed):
            delta = 2*(minus-plus)
            assert F(delta, unit) == (F(3, 16) if j == 66 else 0)
        demand = 2*(signed[66][0]-signed[66][1])
        required = (demand+cap-1)//cap
        assert required == area[66] == (n**4+196607)//196608
        r = 0
        while cap*ball(r) < demand:
            r += 1
        assert cap*ball(r-1) < demand <= cap*ball(r)
        # Replay the actual one-step exchanges. At the sinks their
        # unused unmatched counterparts still depend on the sign.
        v.relayed_transfers(n, demand)
        left, sinks = demand, {}
        for pos in product(range(n//8), repeat=4):
            if pos != seed:
                sinks[pos] = min(cap, left)
                left -= sinks[pos]
                if left == 0:
                    break
        assert len(sinks) == required and sum(sinks.values()) == demand
        far = max(map(sum, sinks))
        assert far >= r and sum(v for x, v in sinks.items() if sum(x) < far) < demand
        print(n, 66, peak, required, r, far)


if __name__ == "__main__":
    print("Python", sys.version.split()[0], "NumPy", np.__version__)
    open_and_closed()
    separation()
    odds()
    trigger()
    fields()
    charging()
