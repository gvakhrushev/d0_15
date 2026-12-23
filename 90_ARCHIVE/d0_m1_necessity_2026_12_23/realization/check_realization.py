"""First-return test with two occupied records of a turn.

Runs the native small clock, including rejected addresses, and lifts its
charged body to four movable marker pairs and two held letters. The field
test uses the separate, original signed price calculator. Neither finite
experiment proves a continuum limit. See README.md for the composition.
"""
from contextlib import redirect_stdout
from fractions import Fraction as Q
from functools import lru_cache
import io
from itertools import permutations, product
from math import comb, isqrt, log1p
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18"
sys.path.insert(0, str(SOURCE))
import check_gr_execution as gr  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from check_criteria import audit  # noqa: E402
from check_access import graph_test, marker_test, panel_test, sharp_test  # noqa: E402


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def pair_at(x, offset):
    return (x >> offset) & 3


def proper(x):
    return (x == 1) | (x == 2)


def native(which):
    """Read the old and new addresses by following the actual sparse clock.

    Each of its 4096 word histories has a private path after the 12 births.
    Return the delivered command, the actual permutation at first handover,
    and the number of P -> Q transitions on that path on the first pass.
    """
    unit = np.arange(4)
    last = np.array([0, 2, 1, 3]) if which else unit
    with redirect_stdout(io.StringIO()):
        clock = gr.complete_birth([unit, unit, last], which, mode="port")
        price = gr.whole_receipt(clock, which)
    S, g, P = (clock[key] for key in ("S", "g", "P"))
    L, end = clock["ticks"], g.shape[0]
    check((L, end) == (44, 4097), "native clock version")
    addr = np.empty((L+1, end), dtype=np.int64)
    addr[L] = S.shape[0] + np.arange(end)
    addr[L-1] = S.shape[1] + g.indices
    for k in range(L-1, 0, -1):
        addr[k-1] = S.indices[addr[k]-2]
    old = 13
    order = np.argsort(addr[old, 1:])
    body = addr[old:old+31]
    x = body[:, 1:][:, order] - body[:, :1] - 1
    active = P.diagonal()[body[:, 1:][:, order]].astype(bool)
    # The two bodies are physical calls, not alternative settings.
    check(np.all(np.sort(x, axis=1) == np.arange(4096)), "occupied words at each stage")
    check(np.all(active[[0, 7, 8, 15, 22, 23, 30]]), "all added contacts must be open")
    check(np.array_equal(x[0], x[30]), "paid return to the starting position")
    delay = active[:-1] & ~active[1:]
    costs = delay[:15].sum(axis=0)
    check(np.array_equal(costs[x[15]], delay[15:].sum(axis=0)), "actual inverse traversal")
    check(clock["ones"] == 2048 + 2*int(costs.sum()), "native determinant including the births")
    fixed = sum((last[c], a, b) == (a, b, c) for a, b, c in product(range(4), repeat=3))
    check(fixed == (2 if which else 4), "independent cyclic coincidence count")
    return pair_at(x[7], 2), x[15], costs, price, fixed


def lifted(native_data):
    """All 2^18 starts. x contains the native 12 bits, including h0,h1.
    Extra six bits are a, t0, t1, c in that order. No clean registers.

    In the small clock the bit m is available from the old location and
    the old j before the late pair is submitted. The tariff for beta can
    depend on the holder physically present after W. The two tariff choices
    here are not a replacement for the field table.
    """
    commands, maps, fees = (np.stack([v[k] for v in native_data]) for k in range(3))
    n = 1 << 18
    word = np.arange(n, dtype=np.int64)
    x, a, c = word >> 6, (word >> 5) & 1, word & 1
    h0, h1 = pair_at(x, 8), pair_at(x, 0)
    t0, t1 = pair_at(word, 3), pair_at(word, 1)
    z, old_j = pair_at(x, 10), pair_at(x, 6)
    m = ((z == 2) ^ (old_j == 2)).astype(np.int64)
    good_h = proper(h0) & proper(h1)
    good_t = proper(t0) & proper(t1)
    legal = good_h & good_t & proper(z)
    weight = np.array([bin(i).count("1") for i in range(n)])
    # The labelled shear is uncomputed before transmission, on all formats.
    shear = word ^ ((24*(h0 == 2)*proper(t0)) | (6*(h1 == 2)*proper(t1)))
    check(np.array_equal(shear[shear], word) and np.array_equal(weight[shear], weight),
          "invertible gates on AB and BA with all other inputs retained")
    hold_h = np.where(m == 0, h0, h1) == 2
    hold_t = np.where(m == 0, t0, t1) == 2
    count = {}
    samples = {}
    for mode, both in product(("direct", "comparison"), (True, False)):
        # The crossed control is physically computed at the exchange.
        use = hold_h if mode == "direct" else hold_t[shear]
        check(np.array_equal(use[legal], (hold_h if mode == "direct"
                                          else (hold_h ^ hold_t))[legal]), "actual control")
        inside = legal & (a != c)
        W = word ^ (33*(inside & use))
        check(np.array_equal(W[W], word), "two-letter switch is an involution")
        check(0 < (W != word).sum() < inside.sum(), "the exchange is genuinely controlled")
        for policy in ((0, 0), (1, 1), (0, 1), (1, 0)):
            # Index everything by the actual state after the first W.
            order = np.where(a, policy[1], policy[0])
            delivered = commands[order, x]
            h_return = maps[order, x]
            fired = good_h & proper(delivered)
            b = (delivered == 2).astype(np.int64)
            check(np.array_equal(fired, good_h & proper(z)), "all format refusals")
            check(np.array_equal(b[legal], (order ^ m)[legal]), "command from the turn")
            # The native permutation has no other payload difference at the return.
            expected_h = x ^ (fired * np.where(b, 3 << 8, 3))
            check(np.array_equal(h_return, expected_h), "real first marker comes from the clock")
            change_t = (fired & good_t & both)*np.where(b, 24, 6)
            turn = (h_return << 6) | ((word & 63) ^ change_t)
            check(np.array_equal(turn[turn], word), "complete intermediate permutation")
            if both:
                # Two local readers know their own prepared pair and
                # return the same actual polarity or a format rejection.
                for before0, before1 in ((h0, h1), (t0, t1)):
                    a0 = before0[turn] != before0
                    a1 = before1[turn] != before1
                    check(np.all((a0 ^ a1)[legal]) and np.array_equal(a0[legal], b[legal]),
                          "read the submitted signal by either marker")
                check(np.all((hold_h ^ hold_h[turn])[legal] == (hold_t ^ hold_t[turn])[legal]),
                      "two records change together")
            V = W[turn[W]]
            check(np.array_equal(V[V], word), "second call returns every borrowed input")
            check(np.array_equal(weight[V], weight), "unnormalized golden masses preserved")
            wrong = a[V] != a
            expect = inside & (order[W] == 1) & ((mode == "direct") or not both)
            check(np.array_equal(wrong, expect), "first return, including the swapped holder")
            check(np.array_equal(a[V] ^ c[V], a ^ c), "inequality remains checkable")
            check(np.array_equal(a[V] ^ a, c[V] ^ c), "two physical outputs")
            # All outputs except the last c are available. V^-1 = V.
            demand = a[V].reshape(-1, 2)
            conflicts = np.count_nonzero(demand[:, 0] != demand[:, 1])
            check(bool(conflicts) == bool(wrong.any()), "no alternative decoder after hiding c")
            if not wrong.any():
                # Every old preparation tensored with the full fresh vector
                # J is fixed at the first return: the exponent is the number
                # of B's after removing the held a.
                check(np.all((weight-a)[V] == weight-a), "raw first-return embedding")
            if mode == "comparison" and both and policy[0] == policy[1]:
                for state in (0, 1):
                    keep = legal & (m == state)
                    samples[state, policy[0]] = tuple(row[keep] for row in
                        (hold_h, hold_t, hold_h[turn], hold_t[turn]))
                # With a common setting the full first permutation factors as
                # identity on (a,c) times the motion on the remaining cells.
                for bit in (32, 1):
                    check(np.array_equal(V[word ^ bit], V ^ bit), "full old input stays separate")
            # Both traversals paid before normalizing. Added shear, W and t
            # gates have P=I at both ends. Their lengths are common across settings.
            visits = fees[order[W], x[W]]
            paid = int(visits.sum()+visits[V].sum())
            expected = 64*sum(int(fees[u].sum()) for u in policy)
            check(paid == expected, "two full permutations of the actual charged addresses")
            check(np.array_equal(np.bincount(weight[V]),
                                 np.array([comb(18, k) for k in range(19)])), "no lost support")
            count[mode, both, policy] = (paid, int(wrong.sum()), int(conflicts))
    marker_test(samples)
    left = count["direct", True, (0, 0)]
    right = count["direct", True, (1, 1)]
    side = count["comparison", True, (1, 1)]
    control = count["comparison", False, (1, 1)]
    check(right[0] == side[0] and right[1] > 0 and side[1] == 0 and control[1] == right[1],
          "recorded change does not require a veto, but withholding one copy restores it")
    delta = right[0] - left[0]
    old, new = (run[4] for run in native_data)
    independent = 64*2*(2*3-4)*(old-new)
    check(delta == independent == 512 and left[1] == 0, "same nonzero paid contrast")
    scaled = -log1p(-gr.z)*33*delta
    gr.close(64*(native_data[1][3]-native_data[0][3]), scaled, "full reference price")
    print(f"port: {n} starts x {len(count)} settings, charged P->Q exits {left[0]}, {right[0]}")
    print(f"old-letter errors direct, comparison, withheld: {right[1]}, {side[1]}, {control[1]}")
    print(f"coincidences {old}, {new}; contrast on 33 sites: {33*delta} j(1), j(1) = -log(1-z)")


def local_table():
    """Which two registered bits can both be issued for each initial m?"""
    names = list(product((0, 1), repeat=4))
    def no_error(memory, m, b, other, compare):
        h = memory[:2]
        t = memory[2:]
        # Run both W and both individual marker operations on the prepared
        # pair (A,B). A diagonal pair could never detect a change.
        u, v = (1, 0) if (h[m] ^ (t[m] if compare else 0)) else (0, 1)
        out = list(memory)
        out[1-b] ^= 1
        out[3-other] ^= 1
        use = out[m] ^ (out[2+m] if compare else 0)
        return (v if use else u) == 0

    use = {}
    # 0 direct, 1 joint on the two common versions, 2 joint plus
    # one crossed reading before the same old handover.
    for mode, left, right in product(range(3), range(2), range(2)):
        def legal(reverse):
            for x, m in product(names, (0, 1)):
                early = m ^ reverse
                first, second = early ^ (1-left), early ^ (1-right)
                pairs = [(first, first), (second, second)]
                if mode == 2:
                    pairs.append((first, second))
                if not all(no_error(x, m, u, v, mode != 0) for u, v in pairs):
                    return False
            return True
        use[mode, left, right] = any(legal(r) for r in (0, 1))
    for left, right in product(range(2), repeat=2):
        check(use[0, left, right] == use[2, left, right], "one crossed input reinstates the bound")
    return use


def assignment_test():
    """Exhaust all subsets of four ranks, including both signs of the count gap."""
    tables = list(product((0, 1), repeat=4))
    positions = {t: set(permutations(t)) for t in tables}
    works = local_table()
    sharp_test(works)
    rows = ["case,goal,left_fits,right_fits"]
    bad_if_paired = 0
    uneven = 0
    for k, (a, b, shield) in enumerate(product(tables, tables, product(range(3), repeat=4))):
        ok = any(all(works[s, x, y] for s, x, y in zip(shield, f, g))
                 for f, g in product(positions[a], positions[b]))
        left, right = sum(a), sum(b)
        l = left <= right+shield.count(1)
        r = right <= left+shield.count(1)
        rows.append(f"{k},{int(ok)},{int(l)},{int(r)}")
        bad_if_paired += ok and not all(works[s, x, y] for s, x, y in zip(shield, a, b))
        uneven += ok and left != right
    report = audit("\n".join(rows))
    check(report["ok"] and report["cases"] == 20736 and len(report["keep"]) == 2,
          "exact capacity, each signed inequality has its own witness")
    check(bad_if_paired and uneven, "orientation and actual allocation matter")
    print(f"assignment: 20736 cases, {uneven} feasible despite unequal counts, "
          f"{bad_if_paired} missed by fixed matching")


def surface(n, i, j, d, harmonic):
    """The sampled coframe and both Cayley generators in the unmodified order.
    f = 4xy + d x² + harmonic (x⁴-6x²y²+y⁴). No floating point evaluation.
    """
    @lru_cache(None)
    def read(p):
        x, y = (Q(2*k+step+1, 2*n) for k, step in zip((i, j), p[2:4]))
        f = 4*x*y+d*x*x+harmonic*(x**4-6*x*x*y*y+y**4)
        gx = (4*y+2*d*x+harmonic*(4*x**3-12*x*y*y))/n
        gy = (4*x+harmonic*(4*y**3-12*y*x*x))/n
        v = [0]*74
        v[0], v[4] = Q(1, 2)+f, -Q(1, 2)+f
        v[1] = v[5] = v[10] = v[15] = v[64] = v[65] = 1
        for start in (16, 40):
            v[start+1:start+5] = [gx, gy, -gx, -gy]
        row = [z*n**6 for z in v]
        check(all(a.denominator == 1 for a in row), "exact dyadic physical inputs")
        return tuple(int(a) for a in row)
    return read


def expected(n, i, j, d, harmonic):
    """Unrounded first derivatives, proved uniformly in check_stencil."""
    x, y = (Q(2*v+1, 2*n) for v in (i, j))
    densities = [Q(0)]*74
    densities[5] = 2*d+Q(8*harmonic, n*n)
    densities[1] = -densities[5]
    for k in (23, 25, 47, 49):
        densities[k] = 2*harmonic*x/n
        densities[k+1] = 2*harmonic*y/n
    return densities


def nearby(n, i, j, d, old, original, markers):
    """A literal one-unit change in the v column at one node.

    Inspect every downstream variation at the changed node and a neighbor
    from the resulting record. Test both reverse bills before division.
    """
    m, s = n**6, isqrt(n)
    T = s*m*m
    U = 32*(2*T)**4//n**8
    loose = s//32
    first = 576*(16*T)**3*(n//16)**4//2
    count = 0
    for row, step in ((1, -1), (5, 1), (5, -1)):
        forward = original[row][int(step > 0)]
        check((forward > 0) == (row == 1 or step == 1), "full bill decreases or increases")
        check(abs(forward)//32 >= 96*n**40, "growing number of unmatched entries")
        for dx in (0, 2):
            def revised(offset):
                site = (offset[0], offset[1], offset[2]+dx, offset[3])
                entries = list(old(site))
                if site == (0, 0, 0, 0):
                    entries[row] += step
                return tuple(entries)

            after = gr.issued_differences(n, revised, markers, widths=(m, T))
            if not dx:
                check(after[row][int(step < 0)] == -forward, "actual reversal before division")
            target = expected(n, i+dx//2, j, d, 1)
            need = 0
            for k, pair in enumerate(after):
                for side, raw in zip((-1, 1), pair):
                    check(Q(abs(raw), 32) <= first*loose, "both alternative endpoints issued")
                    check(abs(Q(side*raw, U)-target[k]) <= Q(11000000, n**4),
                          "mixed partial errors after a second change")
                    need = max(need, (abs(raw)//32+first-1)//first)
                    count += 1
            check(need <= (1 if not d else loose), "all neighboring comparisons")
    return count


def alternating(n, markers, shifted):
    """On the same sequence of node and link resolutions, alternate a
    flat clock with a small common connection. All data converge to flat.
    """
    amp = Q(1, 16) if shifted else Q(0)
    s = isqrt(n)
    T, m = s*n**12, n**6
    U = 32*(2*T)**4//n**8
    frame = [0]*74
    for k in (0, 5, 10, 15, 64, 65):
        frame[k] = m
    frame[16] = frame[40] = int(n**4*amp)
    changes = gr.issued_differences(n, lambda _: tuple(frame), markers, widths=(m, T))
    strong = (31, 38, 55, 62)
    for k, pair in enumerate(changes):
        main = amp/2 if k in strong else amp/(4*n) if k in (67, 71) else 0
        for orientation, z in zip((-1, 1), pair):
            value = Q(orientation*z, U)
            check(abs(value-main) <= Q(1, n), "all signed connection probes")
            check(abs(value) <= Q(9, 256), "loose levels can admit the perturbed links")
            if not shifted:
                check(not z, "exact regular flat level")
            if shifted and k in strong and n >= 4096:
                check(value > Q(9, 8*s), "tight levels reject the perturbation")
    return sum(map(len, changes))


def field_test():
    """Test both signs individually, on the actual T=M² sqrt(n) clock.

    q D2 is factored out of every count including the last-position count.
    We sample nodes. Uniform estimates, the full norm and the reverse limit
    in the paper do not follow from this finite check.
    """
    with redirect_stdout(io.StringIO()):
        markers = gr.literal_retention()
    runs = neighbours = links = 0
    for n in (1024, 4096, 16384, 65536, 262144, 1048576, 4194304):
        s = isqrt(n)
        T = s*n**12
        U = 32*(2*T)**4//n**8
        G = 576*(16*T)**3*(n//16)**4
        check(16*G*s*8 == 9*U, "measured allowance of a single terminal position")
        check(16*T*(G//2) == (U//32)*18*n**12, "all ranks including the final block")
        check((s//32)*16*G*256 == 9*U, "unchanged widths with a doubling suffix")
        needed = [0]*4
        if n <= 65536:
            links += alternating(n, markers, (n.bit_length()//2)%2 == 0)
        for i, j in ((-1, 0), (n//128, -n//512)):
            for run, (harmonic, d) in enumerate(product((0, 1), (Q(0), Q(1, 64)))):
                read = surface(n, i, j, d, harmonic)
                if not d and not harmonic:
                    ref = gr.mixed_wave(n, i, j, centres=True)
                    for p in ((0, 0, 0, 0), (1, -2, 2, -2)):
                        check(read(p) == ref(p), "same shifted native wave and links")
                raw = gr.issued_differences(n, read, markers, widths=(n**6, T))
                check(len(raw) == 74 and all(len(pair) == 2 for pair in raw), "all signs")
                if harmonic and n in (1024, 4096) and i == -1:
                    neighbours += nearby(n, i, j, d, read, raw, markers)
                expected_rows = expected(n, i, j, d, harmonic)
                nonzero = set()
                for a, pair in enumerate(raw):
                    for side, delta in zip((-1, 1), pair):
                        runs += 1
                        check(isinstance(delta, int) and delta % 32 == 0, "both polarities")
                        if delta:
                            nonzero.add((a, side))
                        signed = Q(side*delta, U)
                        check(abs(signed-expected_rows[a]) <= Q(11000000, n**4),
                              "integer probe against independent unrestricted variation")
                        if a in (1, 5):
                            raw_trace = 2*d+Q(8*harmonic, n*n)
                            target = (-1 if a == 1 else 1)*raw_trace
                            f = Q(read((0,)*4)[0], n**6)-Q(1, 2)
                            c = Q(1, 2) + (f if a == 5 else -f)
                            check(signed == target*(1+side*c/(2*n**6)),
                                  "exact orientation-specific threshold error")
                            check(abs(signed-target) <= Q(18, s*n**4), "two-sided rounding bound")
                            if target:
                                check(target*signed > 0, "nonzero issued work sign")
                        # Count actual observations per polarity, with no averaging of signs.
                        excess, last = abs(delta)//32, G//2
                        total_width = (s//32)*last
                        if d and a == 5 and side == 1:
                            check(9*excess > 8*total_width, "positive probe exceeds eight ninths")
                            # No field equation, approximation or averaging in this test.
                            front = total_width-excess
                            check(9*front < total_width and 0 <= front,
                                  "critical coverage on an actual signed command")
                        needed[run] = max(needed[run], (excess+last-1)//last)
                        check(excess <= (s//32)*last, "pair comparison on the doubling suffix")
                        check((excess > last) == (d != 0 and n > 1024 and a in (1, 5)),
                              "exact components exceeding the old allowance")
                if not harmonic:
                    rows = set(product((1, 5), (-1, 1))) if d else set()
                    check(nonzero == rows, "quadratic control before adding harmonic term")
                    for a, orientation in ((1, -1), (5, 1)):
                        left, right = raw[a]
                        check(right-left == orientation*4*d*U, "signed difference in the control")
        least = (s+35)//36
        check(needed == [0, least, 1, least], "actual minimum on the requested nodes")
        print(f"n={n}, minimum terminal blocks {needed}, direct 1, comparison {s//32}")
    print(f"signed checks: {runs} baseline, {neighbours} after a change, {links} alternating links")


def main():
    graph_test()
    panel_test()
    assignment_test()
    lifted([native(i) for i in range(2)])
    field_test()


if __name__ == "__main__":
    main()
