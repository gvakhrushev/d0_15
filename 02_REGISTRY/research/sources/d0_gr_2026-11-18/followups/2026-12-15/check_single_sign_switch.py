"""JU. Shared compact sign input and the eight actual A12 decoder rows.

Use the ideal partial signed permutations of check_compact_julia at each
fixed SITE, not the old A11 anchor observables. A13 logical counts and
the extra literal G/CX/SourceI calls are reported separately. No compiled
price for the two source tests, their banks, READY or the clock is inferred.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import sys

from check_compact_julia import (D, K, ONE, PHI, S, ZERO, addresses, compile_palette,
                                 direct, faces, geometry, load, matter, nu_h_inv2,
                                 require, rotations, shared as shared_slot, sites)

sys.path.insert(0, str(direct/"round13"))
from reversible_selectors import (first_success_plan, first_success_word, make_plan,
                                  pattern_gate, prefix_word, row_word, selector_word)


def logical_counts(plan):
    """A13 row_word, collecting the long comparisons without expanding them."""
    layout = plan["layout"]
    n = len(layout["fair"])+len(layout["rank"])
    controls = layout["palette"]+layout["kind"]
    counts = Counter(g[0] for g in prefix_word(plan))
    counts += counts
    for j, row in enumerate(plan["rows"]):
        pattern = row["palette"]+(row["kind"] << len(layout["palette"]))
        toggle = pattern_gate(controls, pattern, layout["row_flag"][0], layout["pattern_work"])
        one = Counter()
        for cmd in toggle:
            one[cmd[0]] += 2
        for threshold, mask in row["boundaries"]:
            k = int(threshold)
            require(0 < k <= 2**n, "A13 comparison range")
            if k == 2**n:
                one.update(X=2)
            else:
                # Comparison and inverse, each computes and uncomputes
                # the borrow chain around one final CX.
                one.update(X=4*bin(k).count("1"), CX=4*n+2, CCX=4*n)
            one.update(CCX=bin(mask).count("1"))
        if j in (0, 1, len(plan["rows"])-1):
            require(Counter(g[0] for g in row_word(plan, row)) == one, "streamed A13 row")
        counts.update(one)
    return counts


def selection(f, q):
    # Direct SITE control, no rank conversion. Split only after compiling
    # the common palette, retaining both attempt rates and every abort row.
    coeff = [q if r == s else q/2 for _, r, s in matter]
    rows = []
    for weights in ([f], coeff):
        for site in sorted(sites, key=lambda s: s["SITE_index"]):
            inv = F(site["inverse_PF_once"])
            row = [w*(inv/2**55)/2 for w in weights for _ in range(2)]
            row += [(ONE-sum(row, ZERO))/2]*2
            if len(row) == 4:
                row = [w/3 for _ in rotations for w in row]
                require(all(sum(row[k:k+4], ZERO) == K(F(1, 3)) for k in (0, 4, 8)),
                        "uniform shifts retained even on identity")
            rows.append(row)
    table = compile_palette(rows)
    tau = F(1833540453013061829267, 2361183241434822606848)
    require(F(table["ready_probability_rational"]) == tau and
            (table["fair_bits_r"], table["golden_coins_n"]) == (121, 1), "common cap")
    for weights, part in zip(rows, table["partitions"]):
        counts = part["counts_ready_then_abort"]
        require(len(counts) == len(weights)+1 and
                all(sum(map(int, col)) == 2**121 for col in zip(*counts)), "all prefixes")
        for pair, w in zip(counts, [c*tau for c in weights]+[K(1-tau)]):
            a, b = map(int, pair)
            require(min(a, b) >= 0 and K(b, a-b) == w*2**121, "actual Golden masses")
    total = Counter()
    for i, expected in enumerate(((267, 3000832, 2994690, 1263168),
                                  (270, 16437760, 16431618, 6532168))):
        plan = make_plan(dict(table, partitions=table["partitions"][256*i:256*(i+1)]))
        count = logical_counts(plan)
        require((plan["wire_count"], count["CCX"], count["CX"], count["X"]) == expected,
                "direct SITE counts for one attempt")
        total.update({k: 7*v for k, v in count.items()})
        first = first_success_plan(7, plan["label_width"])
        total.update(g[0] for g in first_success_word(first))
        print("one SITE selector", (12, 66)[i], "labels", dict(count), "wires", plan["wire_count"])
    require(14*121+94 == 1788 and 14+6 == 20, "fair and Golden inputs before two pairs")
    print("A13 logical labels, seven attempts and first success per sign", dict(total))


def shared():
    geometry()  # signed partial involutions, including the two CAR factors
    require(sorted(perm[shared_slot] for perm in rotations) == [0, 1, 2],
            "both signs use the same cyclic shift of the three copies")
    f = K(nu_h_inv2*D**3)
    q = K(nu_h_inv2*D*S**2/4)*PHI
    for site in sites:
        a = addresses(site)
        # Both the source and the image of each geometric swap use
        # a link in the second copy. Matter uses a coframe in that copy.
        slots = [v for _, v in faces(a)]
        second = {v[i] for v in slots for i in (2, 3)}
        require(all(1025 <= z <= 2048 for z in second), "second copy link sector")
        for _, r, s in matter:
            support = {a[f"u/{r}"], a[f"u/{s}"]}
            require(not support & second and all(1 <= z <= 1024 for z in support),
                    "both ends of every matter swap are disjoint")
        inv = F(site["inverse_PF_once"])
        require(all((2**55-w*inv).sign() > 0 for w in (f, 20*q)), "common cap")
    # With U,V the partial swaps, U^3=U, V^3=V and UV=VU=0.
    # Each completion U +/- (I-U^2) or V +/- (I-V^2) is an involution.
    # These are all possible joint spectral blocks, including unused space.
    for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        for w in (u, v):
            pair = [w+d*(1-w*w) for d in (-1, 1)]
            require(all(abs(z) == 1 for z in pair) and sum(pair) == 2*w,
                    "signed identity completions")
    # Joint readout (I+sU_completed)(I+tV_completed)/4 in the basis
    # I,U_completed,V_completed,U_completed*V_completed. Multiplication
    # uses only the two involution identities and their commutation.
    signs = list(product((-1, 1), repeat=2))
    rows = [(1, s, t, s*t) for s, t in signs]
    for i, j in product(range(4), repeat=2):
        coeff = [sum(rows[i][k]*rows[j][k ^ l] for k in range(4)) for l in range(4)]
        require(coeff == [4*(i == j)*c for c in rows[i]], "joint spectral projectors")
    for i in range(4):
        require([sum(r[i]*r[j] for r in rows) for j in range(4)] ==
                [4*(i == j) for j in range(4)], "identity and both marginal operators")
    # Contrast with the old two rank-two swaps sharing an anchor 0.
    swap_u, swap_l = (1, 0, 2), (2, 1, 0)
    require(swap_u[swap_l[0]] != swap_l[swap_u[0]], "shared anchor would fail")
    selection(f, q)


def address(s, t, a, b):
    # Three actual CX: a -> S, a -> T, a -> b. The fresh pairs'
    # disagreements are copied into their second bits before this step.
    return (s ^ a) | ((t ^ a) << 1) | ((a ^ b) << 2)


def original(index):
    x, y, z = index & 1, (index >> 1) & 1, index >> 2
    return 1023 ^ (1-x) ^ (4*(1-y)) ^ (10*z)


def decoder():
    data = load("round12/TEN_SIGN_REPORT_PALETTE.json")
    keys = [original(j) for j in range(8)]
    require(keys == [1018, 1019, 1022, 1023, 1008, 1009, 1012, 1013], "A12 sign rows")
    require(all(data["palette_keys"][j] == [-1, j] for j in keys), "sigma minus")
    parts = [data["partitions"][j] for j in keys]
    beta = [K(*part["weights"][0]) for part in parts]
    require(len(set(beta)) == 8, "eight different output laws")
    restricted = compile_palette([[p, ONE-p] for p in beta])
    require(restricted["partitions"] == parts and restricted["fair_bits_r"] == 94
            and restricted["golden_coins_n"] == 6, "same Golden thresholds and abort rows")
    coefficients = load("round12/SELECTOR_COMPILATION.json")["original_report_coefficients"]["-1"]
    cf, cq = (K(*coefficients[j]) for j in ("1,0", "0,1"))
    for s, t in product(range(2), repeat=2):
        positions = []
        total = ZERO
        for a, b in product(range(2), repeat=2):
            j = address(s, t, a, b)
            positions.append(j)
            before = 1023 ^ (1-s) ^ (4*(1-t))
            require(original(j) == before ^ (15*a) ^ (10*b), "two signs plus constants")
            total += (1-2*a)*beta[j]
        # This equality holds for each joint outcome. No independence
        # of the two signs is used, including at a coherent input.
        require(len(set(positions)) == 4 and total == 4*((2*s-1)*cf+(2*t-1)*cq),
                "four columns per outcome, no joint term")
    plan = make_plan(restricted)
    require(len(plan["layout"]["palette"]) == 3 and plan["wire_count"] == 215,
            "three-bit logical address")
    counts = Counter(g[0] for g in selector_word(plan))
    require(logical_counts(plan) == counts == {"X": 2800, "CX": 14142, "CCX": 15254},
            "A13 forward postprocessor")
    print("A13 logical postprocessor", dict(counts), "wires", plan["wire_count"])


def port(degree):
    # Keep d=A xor A' and e=B xor B' on the two second members via CX.
    # For exponent n*(A xor d e READY REPORT), start with n/2 G,
    # enter the A character via one CX, walk the four-bit Gray cycle,
    # then undo the A character. No negative rotation is a primitive.
    require(degree > 0 and degree % 16 == 0, "integer Walsh exponents")
    unit = degree//16
    order = [j ^ (j >> 1) for j in range(16)]
    powers = [unit*((-1)**bin(g).count("1")-8*(g == 0)) for g in order]
    for a, ap, b, bp, flag, out in product(range(2), repeat=6):
        x = (a ^ ap) | ((b ^ bp) << 1) | (flag << 2) | (out << 3)
        exponent, parity = degree//2, a
        for g, nxt, power in zip(order, order[1:]+[0], powers):
            change = g ^ nxt
            require(change > 0 and change & (change-1) == 0, "Gray CX")
            exponent += (1-2*parity)*power
            parity ^= int(bool(change & x))
        parity ^= a
        event = a ^ ((a ^ ap) & (b ^ bp) & flag & out)
        require(parity == 0 and exponent == degree*event, "all columns with A fallback")
    counts = (degree//2+sum(map(abs, powers)), 2+len(order), 4*sum(n < 0 for n in powers))
    require(counts == (30*unit, 18, 36), "forward Gray word")
    # Three address CX, two disagreements, and G^-1=Z G Z on the port.
    whole = counts[0]+1, counts[1]+5, counts[2]+4
    require(whole == (30*unit+1, 23, 40) and sum(whole) == 30*unit+64, "literal added calls")
    # Exact kappa_n=sin^2(n theta) in Q[p]; no floating-point angle reduction.
    p = K(0, 1)
    prev, current = ZERO, p**2
    for _ in range(1, degree):
        prev, current = current, 2*p**2+2*(ONE-2*p**2)*current-prev
    q = p**2+p**5*current
    in_band = (q-F(39, 100)).sign() > 0 and (F(44, 100)-q).sign() > 0
    # The same classification holds throughout the ideal sign range:
    # |S|, |T| and the common READY factor are at most one.
    coeff = load("round12/SELECTOR_COMPILATION.json")["original_report_coefficients"]["-1"]
    radius = 4*p**9*current*sum((K(*coeff[j]).absolute() for j in ("1,0", "0,1")), ZERO)
    require(radius.sign() > 0 and all((q-edge-radius).sign() == (q-edge+radius).sign() != 0
                                       for edge in (F(39, 100), F(44, 100))),
            "whole ideal signal stays on the same side of both band edges")
    print("degree", degree, "RAW additions G,CX,SourceI", whole, "forward", sum(whole),
          "null q in (.39,.44)", in_band)
    return sum(whole), in_band


if __name__ == "__main__":
    shared()
    decoder()
    for n, calls, inside in ((32, 124, True), (256, 544, True), (512, 1024, False)):
        require(port(n) == (calls, inside), "degree-dependent counts and null band")
