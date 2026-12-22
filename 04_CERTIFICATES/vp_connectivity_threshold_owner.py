#!/usr/bin/env python3
"""Book 08 §08.49. Connected components of two specified finite graphs."""
from collections import deque

import numpy as np

ZONES = (9, 11, 13)


def adjacency(zones=ZONES):
    labels = np.repeat(range(len(zones)), zones)
    return (labels[:, None] != labels[None, :]).astype(int)


def components(a):
    unseen = set(range(len(a)))
    count = 0
    while unseen:
        queue = deque([unseen.pop()])
        count += 1
        while queue:
            for j in np.flatnonzero(a[queue.popleft()]):
                if j in unseen:
                    queue.append(j)
                    unseen.remove(j)
    return count


def isolate_vertex(a):
    cut = a.copy()
    cut[0, :] = cut[:, 0] = 0
    return cut


def main():
    a = adjacency()
    before = np.zeros_like(a)
    if a.shape != (33, 33) or a.sum() != 718 or (a != a.T).any() or a.trace():
        raise AssertionError("Wrong three-part graph")
    if (components(before), components(a), components(isolate_vertex(a))) != (33, 1, 2):
        raise AssertionError("Wrong component counts")
    if a[0].sum() != 24 or adjacency((9, 11, 15)).sum() == 718:
        raise AssertionError("Degree or changed-size control failed")
    print("PASS_CONNECTIVITY_THRESHOLD_OWNER", "edgeless=33 connected=1 isolated_vertex=2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
