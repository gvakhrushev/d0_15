#!/usr/bin/env python3
"""Finite controls for FIXED_READOUT_RU.md. Standard library, rational endpoints."""
from fractions import Fraction as Q
from itertools import permutations


def require(p, context):
    if not p:
        raise AssertionError(context)


def cuts(h):
    """Original raw histories stopped at the first crossing of the budget."""
    if h <= 0:
        yield ""
    else:
        for head, price in (("A", 1), ("B", 2)):
            for tail in cuts(h - price):
                yield head + tail


def code(raw):
    return "".join("0" if a == "A" else "10" for a in raw)


def prefix_profile(bits):
    """Use only the decoded h bits, with an implicit forced zero at the edge."""
    answers = ""
    while bits:
        if bits[0] == "1":
            require(len(bits) == 1 or bits[1] == "0", "invalid 11")
            answers += "B"
            bits = bits[2:]
        else:
            answers += "A"
            bits = bits[1:]
    return answers + "!"  # all later answers are the same stop symbol


def first_difference(left, right):
    return next(i for i, (a, b) in enumerate(zip(left, right)) if a != b)


def scalar_controls():
    """Enumerate every possible order, including nonmonotone scalar encodings."""
    words = [code(raw)[:4] for raw in cuts(4)]
    eps = [1, 4, 2, 3]
    envelope = [max(eps[i:]) for i in range(4)]
    expected = 2 * sum(f * e for f, e in zip((1, 1, 2, 3), envelope))
    def cost(i, j):
        return 2 * envelope[first_difference(words[i], words[j])]
    distances = {(i, j): cost(i, j) for i in range(8) for j in range(8) if i != j}
    def lower_bound(order):
        return sum(distances[a, b] for a, b in zip(order, order[1:]))
    require(len(words) == len(set(words)) == 8, words)
    require(min(map(lower_bound, permutations(range(8)))) == expected == 46, "scalar order")
    for padding in (Q(0), Q(1, 100)):
        span, weights = [Q(0)] * 6, [Q(0)] * 4
        for j in reversed(range(4)):
            weights[j] = 2 * envelope[j] + padding + span[j + 1]
            span[j] = weights[j] + span[j + 2]
        values = [sum(weights[j] for j, b in enumerate(w) if b == "1") for w in words]
        require(max(values) - min(values) == expected + 7 * padding, "span")
        for j in range(7):
            k = first_difference(words[j], words[j + 1])
            level = max(range(k, 4), key=eps.__getitem__)
            require(values[j + 1] - values[j] == 2 * eps[level] + padding, "gap")
            y = (values[j] + values[j + 1]) / 2
            possible = {w[:level + 1] for w, x in zip(words, values) if abs(y - x) <= eps[level]}
            require((len(possible) > 1) == (padding == 0), "closed noise endpoint")
    print("h=4 | 40320 orders | infimum 46 | closed midpoint collisions at zero slack")


# Endpoints enclose the true r. Every decision below uses Fraction, never float.
L, U = Q(618033988, 10**9), Q(618033989, 10**9)
require(0 < L < U < 1 and L*L + L < 1 < U*U + U, "bracket for r")


def sensor(kind, h):
    """Bounds on bit weights, threshold and closed final noise, no word argument."""
    if kind == "scalar":
        # b_j = 4^(-j). The largest tail after a zero is 4/15 times b_j.
        return 1, Q(1, 4), Q(19, 30), Q(1, 3) * Q(1, 4)**(h-1), Q(1, 4), lambda j: 1
    if kind == "linear":
        return 2, U, (1+U)/2, U**(h-1)/h, L, lambda j: Q(8, j+1)
    if kind == "clip":
        return 2, U, (1+U)/2, U**(h-1)/8, L, lambda j: 1
    if kind == "continuous":
        return 2, Q(2, 3), Q(9, 10), Q(2, 3)**(h-1)/12, Q(2, 3), lambda j: 1
    raise ValueError(kind)


def experiment(kind, h):
    m, upper, threshold, eps, lower, u = sensor(kind, h)
    low = [u(j) * lower**j for j in range(h)]
    high = [u(j) * upper**j for j in range(h)]

    def enclose(bits):
        """All infinite tails and all noise; two channels even allow forbidden tails."""
        box = []
        for c in range(m):
            js = [j for j in range(c, h, m) if bits[j] == "1"]
            start = h + (c-h) % m
            if m == 1 and bits[-1] == "1":
                start += 1
            tail = u(start) * upper**start / (1-upper**2)
            box.append((sum(low[j] for j in js) - eps, sum(high[j] for j in js) + eps + tail))
        return box

    def decode(box):
        """Interval execution. A comparison must hold on the whole input box."""
        box = list(box)
        answer = ""
        for j in range(h):
            c = j % m
            a, b = box[c]
            if b < threshold * low[j]:
                answer += "0"
            elif a > threshold * high[j]:
                answer += "1"
                box[c] = a-high[j], b-low[j]
            else:
                raise AssertionError(("undecided threshold", kind, h, j, answer))
        return answer

    count = 0
    for raw in cuts(h):
        bits = code(raw)[:h]
        recovered = decode(enclose(bits))
        require(recovered == bits, (kind, h, raw))
        expected = raw + "!" * (h+3-len(raw))
        actual = prefix_profile(recovered).ljust(h+3, "!")
        require(expected == actual, ("future profile", kind, h, raw))
        count += 1
    return count


def rectangles():
    """Three-channel construction. Enclose every boundary in a rational interval."""
    ratio = Q(4, 5)
    # m=2 requires unbounded span. At h=100, (3) already exceeds 6.
    lam_low, lam_high = Q(127, 100), Q(118, 100)
    require(lam_low**2 * U < 1 < lam_high**3 * L, "bracket for phi^(1/m)")
    require(2 * (lam_low - 1) * sum((lam_low * ratio)**i / 16 for i in range(100)) > 6,
            "two outputs at finite range")
    require(Q(1, 4)/(1 - lam_high * ratio) < 6, "three-output budget")
    root = (((Q(0), Q(0)), (Q(6), Q(6))),) * 3

    def split(box, powers):
        # Ideal length of axis c is r^powers[c]. Smallest exponent is longest.
        c = min(range(3), key=powers.__getitem__)
        k = sum(powers)
        gap = ratio**k / 4
        (a, b), (d, e) = box[c]
        require(b + gap < d, "insufficient space")
        left = (a + L * (d-gap-a), b + U * (e-gap-b))
        right = (left[0]+gap, left[1]+gap)
        threshold = (left[0]+gap/2, left[1]+gap/2)

        def child(bit):
            parts = list(box)
            parts[c] = (right, (d, e)) if bit else ((a, b), left)
            nxt = list(powers)
            nxt[c] += 1 + bit
            require(max(nxt)-min(nxt) <= 2, "aspect ratio")
            return tuple(parts), nxt

        return c, threshold, child(0), child(1)

    def decode(signal, h):
        state, raw = (root, [0]*3), ""
        while sum(state[1]) < h:
            c, threshold, smaller, larger = split(*state)
            if signal[c][1] < threshold[0]:
                raw += "A"
                state = smaller
            elif signal[c][0] > threshold[1]:
                raw += "B"
                state = larger
            else:
                raise AssertionError(("ambiguous signal", h, raw))
        return raw

    total = 0
    for h in range(1, 13):
        noise = ratio**(h-1)/16
        for raw in cuts(h):
            node = root, [0]*3
            for letter in raw:
                node = split(*node)[2 + int(letter == "B")]
            signal = [(low[0]-noise, high[1]+noise) for low, high in node[0]]
            require(decode(signal, h) == raw, ("rectangle decoder", h, raw))
            total += 1
    require(total == 984, "rectangles")
    print("m=2 | required span > 6 by h=100 | m=3 | span <= 6 | 984 noisy rectangles")



def controls():
    # Precision budget with h+6 input digits for the two golden channels.
    require(1 + 8*U**6 < 4*(1-U), "finite realization budget")
    # Use the scaled linear map under the coarser noise intended for clipping.
    # 0 and r^j e_j have distance 8 r^j/(j+1), hence a common midpoint from h=32.
    for h in (31, 32, 33):
        gap, eps = Q(8, h), Q(1, 8)  # in units r^(h-1)
        require((gap/2 <= eps) == (h >= 32), ("one late bit", h))
    print("h=31,32,33 | late-bit control | first midpoint collision at 32 for this pair")
    for kind in ("scalar", "linear", "clip", "continuous"):
        checked = sum(experiment(kind, h) for h in range(1, 13))
        require(checked == 984, ("count", checked))
        print(f"{kind} | h=1..12 | {checked} full noise boxes and stopped profiles")


if __name__ == "__main__":
    scalar_controls()
    controls()
    rectangles()
