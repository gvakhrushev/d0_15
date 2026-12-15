"""Exact SC6 budget for eight disjoint selector events at one SITE.

Require a positive nonzero multiple of Xi plus a constant on all seven-bit
inputs. Each slot is READY AND REPORT. Unused selectors reject. The full
target word acts by G^512 on acceptance and I on rejection on every column.
Separate cyclic Gray blocks and a merged Walsh synthesis have different
budgets. Each deterministic reader has a fixed pair before it reads.
The merged RAW comparison retains eight full Gray cycles and charges
four SourceI for every negative run, without further circuit rewrites.

There is no angle alias: 2*cos(2*arg G)=2*p^3=2*sqrt(5)-4 has a
conjugate below -2, impossible for a root of unity plus its inverse.
In a one-axis word with CX from unchanged controls to the port, port Z
and G, commuting X,Z to the end leaves signed G runs, each sign a Walsh
character up to a constant. The residual Pauli cannot absorb a nonzero
integer angle discrepancy, even allowing global phase. Thus the integer
Walsh coefficients of the required exponent bound the G count from below.
"""
from collections import Counter, defaultdict
from itertools import permutations, product
import json
from pathlib import Path

import numpy as np

from check_exchange_kernel import mul, need, one, p, xi


owner = (Path(__file__).resolve().parents[3] / "d0_two_agent_pilot_2026-11-13"
         / "open/round49/SC6_ACTIVE_PORT_OWNER_CHECK.json")
terms = json.loads(owner.read_text(encoding="utf-8"))["term_normal_forms"]
selectors = tuple(int(row["selector"], 2) for row in terms)
edges = tuple(row["call_indices"] for row in terms)
signs = tuple(row["sign"] for row in terms)
AND = (0, 0, 0, 1)
NAND = (1, 1, 1, 0)
original = tuple(AND if s == 1 else NAND for s in signs)


def character(x):
    return (-1)**bin(x).count("1")


def table(t):
    """Truth table 00,01,10,11, with each slot expanded into two RAW wires."""
    return np.array([t[2*(i == 3)+(j == 3)] for i, j in product(range(4), repeat=2)])


def mixed(t):
    return t[3]-t[2]-t[1]+t[0]


def gray_audit(t, selector):
    # (1142–1145). Keep the controls unchanged; each CX toggles the
    # current parity. A negative run costs two Z, each two SourceI.
    pattern = np.zeros(512, dtype=np.int64)
    pattern[16*selector:16*(selector+1)] = table(t)
    words = np.arange(512)
    gray = words ^ (words >> 1)
    walsh = np.array([character(i) for i in words])[gray[:, None] & words]
    coeff = walsh @ pattern
    need(np.all(coeff != 0), "all 512 runs live")
    parity = np.ones(512, dtype=np.int64)
    exponent = np.zeros(512, dtype=np.int64)
    for power, change in zip(coeff, gray ^ np.roll(gray, -1)):
        need(change > 0 and change & (change-1) == 0, "one physical CX")
        exponent += power*parity
        parity[words & change != 0] *= -1
    need(np.all(parity == 1) and np.array_equal(exponent, 512*pattern),
         "all accepted and rejected columns, including port parity")
    return int(abs(coeff).sum()), len(coeff), 4*int((coeff < 0).sum())


def branch_budget():
    need(len(set(selectors)) == len(set(map(frozenset, edges))) == 8, "distinct selectors and pairs")
    need(all(bin(s).count("1") == 2 for s in selectors), "each selector has weight p^7")
    # Each required pair occurs once. Its mixed difference times the
    # selector mass has common magnitude; distinct weights cannot mix.
    masses = set()
    power = one
    for w in range(6):
        for k in (1, 2):
            masses.add(mul((k, 0), power))  # cancel the common p^5
        power = mul(power, p)
    need(len(masses) == 12, "weight and gain are forced to be uniform")
    need([w for w, n in Counter(bin(i).count("1") for i in range(32)).items() if n >= 8]
         == [2, 3], "the two possible selector classes")
    for raw in product(range(2), repeat=7):
        yp, ym, a, c, xp, xm, b = raw
        need(sum(s*raw[i]*raw[j] for s, (i, j) in zip(signs, edges))
             == xi(a, b, c, xp, xm, yp, ym), "eight nonzero mixed differences")

    choices = defaultdict(list)
    cost = {}
    for t in product(range(2), repeat=4):
        s = mixed(t)
        if not s:
            continue
        choices[s].append(t)
        # The five selector controls contribute 32 duplicates of each
        # absolute coefficient, half negative for every nonzero selector.
        G, CX, phase = gray_audit(t, selectors[0])
        need((CX, phase) == (512, 1024) and G % 32 == 0, "fixed auxiliary calls")
        cost[t] = G//32
        if abs(s) == 1:
            u, v = t[2]-t[0], t[1]-t[0]
            slack = cost[t]+7*(u+v)-(16 if s == 1 else 30)
            need(slack >= 0 and (slack == 0) == (t in (AND, NAND)), "dual budget")
    need([len(choices[s]) for s in (-2, -1, 1, 2)] == [1, 4, 4, 1], "Boolean tables")
    need([cost[choices[s][0]] for s in (2, -2)] == [40, 36], "XNOR and XOR")
    calls = [gray_audit(t, s) for t, s in zip(original, selectors)]
    need(tuple(map(sum, zip(*calls))) == (5888, 4096, 8192), "literal SC6 counts")
    need(all((sum(c), c[1], sum(table(t))) ==
             (row["native_calls"], row["columns"], row["accepted_columns"])
             for c, row, t in zip(calls, terms, original)), "B49 owner")
    # All eight pairs are required. Every slot must have zero total
    # linear coefficient, so summing the preceding slacks removes u,v.
    valid = []
    for word in product(*(choices[s] for s in signs)):
        linear = [0]*7
        for (i, j), t in zip(edges, word):
            linear[i] += t[2]-t[0]
            linear[j] += t[1]-t[0]
        if not any(linear):
            valid.append(word)
            need((sum(cost[t] for t in word)*32 <= 5888) == (word == original),
                 "separate budget forces exactly SC6")
    return valid


def selector_frames():
    """All injections into eight of the ten five-bit words of weight two.

    Permute coordinates to put the first edge at 00011, the second at
    00101 or 01100 according to whether they intersect. Complementing
    every word covers weight three, changing only overall Walsh signs.
    """
    names = [i for i in range(32) if bin(i).count("1") == 2]
    heads = np.arange(16)[:, None]
    sign = np.array([character(i) for i in range(32)], dtype=np.int32)
    seen = set()
    for second in (5, 12):
        rest = [x for x in names if x not in (3, second)]
        for tail in permutations(rest, 6):
            frame = sign[heads & (3, second, *tail)]
            # The other 16 rows repeat by even weight. Order is irrelevant.
            key = tuple(sorted(frame @ (1 << np.arange(8))))
            if key not in seen:
                seen.add(key)
                yield frame


def merged_route(word, names):
    """Direct audit using actual 19-control masks in the eight cyclic tours."""
    coeff = Counter()
    for (i, j), t, s in zip(edges, word, names):
        data = table(t)
        for k in range(512):
            g = k ^ (k >> 1)
            mask = (g >> 4) | (((g >> 2) & 3) << (5+2*i)) | ((g & 3) << (5+2*j))
            coeff[mask] += sum(character(g & (16*s+b))*v for b, v in enumerate(data))
    # Execute each combined power at its first occurrence. Keep all CX
    # transitions, including transitions out of masks with zero power.
    gates = sum(abs(x) for x in coeff.values())
    return gates, gates+4096+4*sum(x < 0 for x in coeff.values())


def merged(valid):
    # Each pair contributes 3*3 harmonics involving both slots. No other
    # pair can cancel these. Single-slot and empty harmonics can coincide.
    # The factor 512 for nine controls already cancels the Walsh divisor.
    private = 8*9*32
    need(2*private > 3760 and 4*private+4096 > 13240,
         "double gain loses on private harmonics alone, including half negative runs")
    coeff = np.zeros((len(valid), 8, 8), dtype=np.int32)
    H = np.array([[character(i & j) for j in range(16)] for i in range(16)])
    phase = np.array([1, 1, -1])
    for k, word in enumerate(valid):
        for e, ((i, j), t) in enumerate(zip(edges, word)):
            block = (H @ table(t)).reshape(4, 4)
            need(np.all(abs(block[1:, 1:]) == 1), "private harmonics")
            need(np.all(block[1:, 0] == block[1, 0]*phase) and
                 np.all(block[0, 1:] == block[0, 1]*phase), "one-slot harmonics")
            coeff[k, (0, 1+i, 1+j), e] = block[0, 0], block[1, 0], block[0, 1]
    base = np.array([sum(t[0] for t in word) for word in valid])
    need(Counter(base) == {2: 4, 3: 80, 4: 216, 5: 80, 6: 4}, "all affine backgrounds")
    idx = valid.index(original)

    def counts(frames):
        # At most 8*16 per coefficient. Even the complete sum fits in int32.
        totals = np.full((len(frames), len(valid)), private, dtype=np.int32)
        fees = np.full_like(totals, 4096+2*private)
        fees3 = fees.copy()
        for j in range(8):
            factor = 2 if j == 0 else 6
            x = frames @ coeff[:, j].T
            totals += factor*abs(x).sum(axis=1)
            # Weight two repeats each row. Every nonempty slot uses
            # x,x,-x. Complemented selectors instead give opposite
            # row pairs, hence exactly half the nonzero runs are negative.
            neg = (x < 0).sum(axis=1)
            pos = (x > 0).sum(axis=1)
            fees += 8*(neg if j == 0 else 2*neg+pos)
            fees3 += 2*factor*(neg+pos)
        return totals, totals+fees, totals+fees3

    def minima(cost):
        return [cost[:, base == j].min() for j in range(2, 7)]

    exact = np.array([[character(i & s) for s in selectors] for i in range(16)])
    fixed, raw, raw3 = counts(exact[None, :])
    need(minima(fixed) == [4056, 3984, 3744, 4160, 4528],
         "merged original selector list")
    need(minima(raw) == [13520, 13472, 13184, 13648, 13992], "merged full Gray price")
    need(fixed[0, idx] == fixed.min() and raw[0, idx] == raw.min()
         and raw[0, base == 2].min() < 18176, "old budget fails after merging")
    for k in (idx, np.flatnonzero(base == 2)[0]):
        need(merged_route(valid[k], selectors) == (fixed[0, k], raw[0, k]), "weight two audit")
        need(merged_route(valid[k], [31-s for s in selectors]) == (fixed[0, k], raw3[0, k]),
             "weight three audit")
    frames = np.array(list(selector_frames()))
    need(len(frames) == 10080, "distinct row multisets")
    low = np.full((3, 5), 100000)
    high = np.zeros(3, dtype=np.int64)
    gap = np.full(3, 100000)
    for start in range(0, len(frames), 128):
        for i, cost in enumerate(counts(frames[start:start+128])):
            low[i] = np.minimum(low[i], minima(cost))
            high[i] = max(high[i], cost[:, idx].max())
            gap[i] = min(gap[i], (cost[:, base != 4].min(axis=1)-cost[:, idx]).min())
    need(low.tolist() == [[3856, 3920, 3488, 4112, 4320],
                          [13232, 13304, 12864, 13496, 13696],
                          [13232, 13308, 12860, 13500, 13696]], "global minima by background")
    need(high.tolist() == [3760, 13240, 13220] and gap.tolist() == [176, 168, 176],
         "strict separation from all different backgrounds at any fixed assignment")


if __name__ == "__main__":
    merged(branch_budget())
    print("SC6 separate budget 5888 G + 4096 CX + 8192 SourceI. "
          "Merged Walsh: <=3760 G at SC6, >=3856 G for other backgrounds. "
          "Fixed Gray RAW gaps >=168 (p^7), >=176 (p^8). GR_closed=false")
