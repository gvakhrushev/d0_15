#!/usr/bin/env python3
"""D0-DSIGMA-ROLE-CYCLE-CARRIER-CANONICAL-NOGO-001. Orbits of oriented triangles."""
from itertools import product


def orbit_count(a, b, c, *, fix_first=False):
    """Adjacent transpositions generate each symmetric group.

    On the chosen vertex of one part, only a move by one in either
    direction can change the triangle. Fixing vertex zero in A removes
    the exchange (0 1) and splits the orbit.
    """
    sizes = (a, b, c)
    remaining = set(product(*(range(n) for n in sizes)))
    count = 0
    while remaining:
        count += 1
        stack = [remaining.pop()]
        while stack:
            x = stack.pop()
            for i, n in enumerate(sizes):
                for y in (x[i] - 1, x[i] + 1):
                    if not 0 <= y < n:
                        continue
                    if fix_first and i == 0 and min(x[i], y) == 0:
                        continue
                    target = x[:i] + (y,) + x[i+1:]
                    if target in remaining:
                        remaining.remove(target)
                        stack.append(target)
    return count


def main():
    scene = 9, 11, 13
    for sizes in ((2, 2, 2), (2, 3, 2), (3, 2, 4), scene):
        if orbit_count(*sizes) != 1 or orbit_count(*sizes, fix_first=True) != 2:
            raise ValueError(("orbit separation", sizes))
    roles = ("Code", "Canon", "Test", "History", "Access")
    if len(set(roles)) != 5 or len(list(product(*(range(n) for n in scene)))) != 1287:
        raise ValueError("role or triangle count")
    if len(roles) <= orbit_count(*scene):
        raise ValueError("need more roles than orbits")
    print("1287 triangles, one orbit. Marking one vertex gives two orbits.")
    print("PASS_DSIGMA_ROLE_CYCLE_CARRIER_NOGO")


if __name__ == "__main__":
    main()
