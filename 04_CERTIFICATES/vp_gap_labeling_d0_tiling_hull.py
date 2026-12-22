#!/usr/bin/env python3
"""D0-KTHEORY-001. Compare the 25 largest periodic spacings to the frozen labels."""

import json
from pathlib import Path

import numpy as np
from vp_ktheory_gap_labels_finite import GOLD, close_to_count, label

STATUS = "PASS_D0_GAP_LABELING_TILING_HULL"


def word_at_size(size, rule="ab"):
    word = "a"
    while len(word) < size:
        word = "".join(rule if c == "a" else "a" for c in word)
    if len(word) != size:
        raise ValueError("Use a whole substitution word")
    return word


def widest(word, coupling, count):
    """A single ring spectrum. The eigenvalues are numerical."""
    size = len(word)
    hop = np.diag(np.ones(size - 1), 1)
    hop[-1, 0] = 1
    potential = np.diag([coupling if c == "b" else 0.0 for c in word])
    spectrum = np.linalg.eigvalsh(potential + hop + hop.T)
    widths = np.diff(spectrum)
    order = np.argsort(-widths)
    if not np.isfinite(spectrum).all() or widths[order[count-1]] - widths[order[count]] < 1e-10:
        raise ArithmeticError("Unresolved spacing at the cutoff")
    return spectrum, sorted(int(i) + 1 for i in order[:count])


def witnesses(k, size, slope=GOLD, numerator=None):
    """One m must satisfy both tests if a finite slope is supplied."""
    return [label(m, slope) for m in range(-34, 35)
            if (numerator is None or (m*numerator - k) % size == 0)
            and close_to_count(k, size, label(m, slope), slope)]


def run_certificate():
    word = word_at_size(987)
    if word.count("a") != 610:
        raise AssertionError("Fibonacci approximant changed")
    spectrum, counts = widest(word, 1, 25)
    labels = []
    for idx, k in enumerate(counts):
        ((n, m),) = witnesses(k, len(word), GOLD, word.count("a"))
        labels.append({
            "gap_idx": idx,
            "lower_bound": round(float(spectrum[k-1]), 4),
            "upper_bound": round(float(spectrum[k]), 4),
            "ids": round(k / len(word), 6),
            "k0_label": {"n": n, "m": m},
            "trace_val": round(n + m*(5**0.5-1)/2, 6),
        })
    path = Path(__file__).resolve().parents[1] / "02_REGISTRY/gap_labels.json"
    if json.loads(path.read_text(encoding="utf-8")) != labels:
        raise AssertionError("Computed labels differ from gap_labels.json")
    print(STATUS, len(labels))


if __name__ == "__main__":
    run_certificate()
