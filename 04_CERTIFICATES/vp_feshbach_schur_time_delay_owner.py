#!/usr/bin/env python3
"""D0-FESHBACH-SCHUR-TIME-DELAY-OWNER-001. Check an exact 3+30 block sum.

In a basis adapted to P and Q, a permutation sends active site 0 through
the archive and back. Other active sites can return directly. The internal
block is nilpotent. This tests the bookkeeping without assuming convergence
for an arbitrary operator or attaching physical duration to the exponent.
"""
from vp_archive_neumann_tick_owner import archive_path, check_split, circulation_count, require


def block_column(permutation, word, start):
    """Apply the projected permutation from right to left to a basis column."""
    def sector(i):
        return "P" if i < 3 else "Q"

    index = start
    for left, op, right in reversed(word):
        require(op == "U", "Unknown operation")
        if sector(index) != right:
            return None
        index = permutation[index]
        if sector(index) != left:
            return None
    return index


def main():
    require(check_split(3, 30) and not check_split(3, 28), "Zone decomposition")
    for length in (1, 2, 3, 4, 30):
        # Split all 30 archive coordinates among at most three active paths.
        # length = 30 uses just one. Other lengths leave a second disjoint path.
        cycles = [(0, *range(3, 3 + length)), (1, *range(3 + length, 33)), (2,)]
        u = {i: j for c in cycles for i, j in zip(c, c[1:] + c[:1])}
        require(set(u) == set(u.values()) == set(range(33)), "Permutation")
        for i in range(3, 33):
            require(block_column(u, ("QUQ",) * 30, i) is None, "Archive power 30 vanishes")
        for i, cycle in enumerate(cycles):
            direct = block_column(u, ("PUP",), i)
            hits = []
            for k in range(31):
                word = archive_path(k)
                require(circulation_count(word) == k, "Internal circulations")
                j = block_column(u, word, i)
                if j is not None:
                    hits.append((k, j))
            if len(cycle) == 1:
                require(direct == i and hits == [], "Direct summand is needed")
            else:
                require(direct is None and hits == [(len(cycle) - 2, i)], "Archive return")
        if length == 1:
            require(block_column(u, archive_path(0), 0) == 0, "Zero-order archive return")
            require(block_column(u, ("PUP",), 0) is None, "Zero order is distinct from direct")
    print("PASS_FESHBACH_SCHUR_TIME_DELAY_OWNER  PUP + archive sum = identity for the five permutations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
