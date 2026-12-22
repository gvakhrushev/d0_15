#!/usr/bin/env python3
"""D0-POSTCORE-HISTORY-REFINEMENT-MAXIMALITY-NOGO-001. Two unweighted extensions."""
from golden_arithmetic import positive, powphi
from vp_root_r3_multiscale_tower import scene


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    graph = scene()
    edges = [(i, j) for i, row in enumerate(graph) for j in row]
    walks = [len(graph[j]) for i, j in edges]
    no_return = [len(graph[j] - {i}) for i, j in edges]
    assert len(edges) == 718
    assert (min(walks), min(no_return)) == (20, 19)
    assert (sum(walks), sum(no_return)) == (15708, 14990)
    assert all(a == b+1 for a, b in zip(walks, no_return))
    a, b = powphi(3)
    assert positive((min(no_return)-a, -b))
    print("PASS_MIN_SUCCESSOR  all walks >= 20, no immediate return >= 19")
    print("PASS_TWO_COMPLETIONS  length-two counts differ by 718")
    # Retaining a single successor per incoming edge changes the hypothesis.
    forced = [min(graph[j] - {i}) for i, j in edges]
    assert sum(k in graph[j] and k != i for (i, j), k in zip(edges, forced)) == len(edges)
    assert positive((a-1, b))
    print("PASS_POSTCORE_E2_HISTORY_REFINEMENT")


if __name__ == "__main__":
    main()
