"""Explicit real SC6 rotation on 19 controls. The target is the SourceI port."""
from collections import Counter

from check_binary_modes import DATA, N, labels, pairs, need, sign, walsh


def modes():
    # Lift the eight local Walsh tables to the shared 19-bit address.
    literal = Counter()
    truth = [0]*N
    for n, (u, (i, j)) in enumerate(zip(labels, pairs)):
        invert = n % 4 >= 2
        for bits in range(DATA):
            a, b = (bits >> (2*i)) & 3, (bits >> (2*j)) & 3
            truth[u*DATA+bits] = int((a == b == 3) ^ invert)
        support = [16*u+x for x in range(16) if (x == 15) ^ invert]
        for k in range(512):
            mask = (k >> 4)*DATA + ((k >> 2) & 3)*4**i + (k & 3)*4**j
            literal[mask] += sum(sign(k, x) for x in support)
    need(literal.pop(0) == 64, "removed DC")
    return literal, truth


def tour(literal):
    # Each sign starts and ends at the empty mask. Break distance ties by
    # the smaller integer mask. CX toggles differing bits from low to high.
    weight = bytes(bin(k).count("1") for k in range(N))
    for polarity in (1, -1):
        here = 0
        todo = sorted(k for k, v in literal.items() if polarity*v > 0)
        while todo or here:
            dest = min(todo, key=lambda k: weight[here ^ k]) if todo else 0
            while here != dest:
                diff = here ^ dest
                bit = diff & -diff
                yield "CX", bit
                here ^= bit
            if here:
                todo.remove(here)
                for _ in range(abs(literal[here])):
                    yield "G", 0
        yield "Z", 0   # exactly two SourceI on this port


def verify():
    literal, truth = modes()
    coeff = [0]*N
    mask = z = 0
    tags = 2*N-1  # low 19 controls, target bit N, affine constant 2*N
    counts = Counter()
    # At control c the accumulated matrix is X^(mask dot c) Z^z G^f(c).
    # Since Z is used only at mask zero, commuting X past Z adds no signs.
    for gate, bit in tour(literal):
        counts[gate] += 1
        if gate == "CX":
            need(0 < bit < N and not bit & (bit-1), "one control")
            mask ^= bit
            tags ^= bit
        elif gate == "Z":
            need(mask == 0, "no relative phase")
            z ^= 1
        else:
            need(gate == "G" and tags & N, "admissible target")
            coeff[mask] += 1-2*z
            tags ^= 2*N
        need(tags & (N-1) == (N-1) ^ mask, "control tags")
    need(mask == z == 0 and tags == 2*N-1, "closed frame and H")
    need(all(v == literal[k] for k, v in enumerate(coeff)), "exact signed modes")
    exponents = walsh(coeff)
    need(all(a == 512*b-64 for a, b in zip(exponents, truth)), "both port columns")
    g, cx, si = counts["G"], counts["CX"], 2*counts["Z"]
    need((g, cx, si) == (3680, 3086, 4), "literal inventory")
    need(g+cx+si == 6770 < 10034 and g+cx+si+64 < 10034, "budget")
    print("G, CX, SourceI =", g, cx, si, "total", g+cx+si,
          "or", g+cx+si+64, "with DC restored")


if __name__ == "__main__":
    verify()
