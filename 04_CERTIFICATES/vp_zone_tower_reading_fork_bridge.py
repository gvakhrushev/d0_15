#!/usr/bin/env python3
"""Finite certificate for D0-ZONE-TOWER-READING-FORK-001 (BOOK_01 §01.20).

Exhaustively verifies:
1. All 16 maps Dyad -> Role, exactly 12 injections (8 edge isometries with d_H=1,
   4 diagonal/antipodal maps with d_H=2).
2. Metric preservation over V9 for all cross-sector weights w in {0, 1, 2, 5}:
   exact isometry iff d_H(f(0), f(1)) = 1; antiDiag d = (d, 1-d) is a scale-2
   homothety (d_H = 2), NOT a Hamming isometry.
3. Aut(Role) = (Z2 x Z2) semidirect S2 (order 8): preserves Hamming metric,
   uniform flip (1,1,False) moves every ordered pair (no M1-forced canonical
   embedding), image stabilizer orders are 2 (edge) vs 4 (antiDiag).
4. TaggedScene (33 vertices) vs collapsed V13 (13 vertices, 20 addresses lost).
5. Lean hygiene on ZoneTowerReadingForkBridge.lean (0 sorry, 0 custom axiom,
   0 native_decide, 0 admit, GR_closed=false).
"""

from __future__ import annotations

import itertools
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEAN_FILE = ROOT / "03_FORMALIZATION" / "D0" / "Foundation" / "ZoneTowerReadingForkBridge.lean"

DYAD = (0, 1)
ROLE = [(a, b) for a in DYAD for b in DYAD]


def dyad_dist(a: int, b: int) -> int:
    return 0 if a == b else 1


def role_hamming(p: tuple[int, int], q: tuple[int, int]) -> int:
    return dyad_dist(p[0], q[0]) + dyad_dist(p[1], q[1])


def act_role_aut(g: tuple[int, int, bool], p: tuple[int, int]) -> tuple[int, int]:
    f1, f2, swap = g
    a = (p[0] + f1) % 2
    b = (p[1] + f2) % 2
    return (b, a) if swap else (a, b)


def check_metric_axioms() -> None:
    for p in ROLE:
        assert role_hamming(p, p) == 0
        for q in ROLE:
            assert role_hamming(p, q) == role_hamming(q, p)
            assert (role_hamming(p, q) == 0) == (p == q)
            for r in ROLE:
                assert role_hamming(p, r) <= role_hamming(p, q) + role_hamming(q, r)


def check_embeddings_and_isometry() -> None:
    all_maps = [(p, q) for p in ROLE for q in ROLE]
    assert len(all_maps) == 16

    injections = [(p, q) for (p, q) in all_maps if p != q]
    assert len(injections) == 12

    edges = [(p, q) for (p, q) in injections if role_hamming(p, q) == 1]
    diags = [(p, q) for (p, q) in injections if role_hamming(p, q) == 2]
    assert len(edges) == 8
    assert len(diags) == 4
    assert len(edges) + len(diags) == len(injections)

    anti_diag = ((0, 1), (1, 0))
    edge0 = ((0, 0), (0, 1))
    assert anti_diag in diags
    assert edge0 in edges
    assert role_hamming(*anti_diag) == 2
    assert role_hamming(*edge0) == 1

    # Check antiDiag is a scale-2 homothety
    for d1 in DYAD:
        for d2 in DYAD:
            assert role_hamming(anti_diag[d1], anti_diag[d2]) == 2 * dyad_dist(d1, d2)

    # Check lifted V11 -> V13 metric preservation over V9 (using abstract V9 of size 9)
    v9 = [("v9", i) for i in range(9)]
    v11 = [("inl", v) for v in v9] + [("inr", d) for d in DYAD]

    def v11_dist(w: int, x, y) -> int:
        if x[0] == "inl" and y[0] == "inl":
            return 0 if x[1] == y[1] else 1
        if x[0] == "inr" and y[0] == "inr":
            return dyad_dist(x[1], y[1])
        return w

    def v13_dist(w: int, x, y) -> int:
        if x[0] == "inl" and y[0] == "inl":
            return 0 if x[1] == y[1] else 1
        if x[0] == "inr" and y[0] == "inr":
            return role_hamming(x[1], y[1])
        return w

    def lift(f_pair: tuple[tuple[int, int], tuple[int, int]], x):
        return x if x[0] == "inl" else ("inr", f_pair[x[1]])

    for w in (0, 1, 2, 5):
        for f_pair in all_maps:
            is_iso = all(
                v13_dist(w, lift(f_pair, x), lift(f_pair, y)) == v11_dist(w, x, y)
                for x in v11 for y in v11
            )
            assert is_iso == (role_hamming(f_pair[0], f_pair[1]) == 1)


def check_role_aut_and_reading_fork() -> None:
    aut_group = list(itertools.product(DYAD, DYAD, (False, True)))
    assert len(aut_group) == 8

    # Every element preserves role_hamming and is a bijection
    for g in aut_group:
        image = {act_role_aut(g, p) for p in ROLE}
        assert len(image) == 4
        for p in ROLE:
            for q in ROLE:
                assert role_hamming(act_role_aut(g, p), act_role_aut(g, q)) == role_hamming(p, q)

    # Transitivity on edge embeddings and on diagonal embeddings
    all_pairs = [(p, q) for p in ROLE for q in ROLE]
    edges = {(p, q) for (p, q) in all_pairs if role_hamming(p, q) == 1}
    diags = {(p, q) for (p, q) in all_pairs if role_hamming(p, q) == 2}
    assert {(act_role_aut(g, (0, 0)), act_role_aut(g, (0, 1))) for g in aut_group} == edges
    assert {(act_role_aut(g, (0, 1)), act_role_aut(g, (1, 0))) for g in aut_group} == diags

    # Uniform flip moves every ordered pair -> Reading-Fork No-Go
    flip_all = (1, 1, False)
    for p in all_pairs:
        moved = (act_role_aut(flip_all, p[0]), act_role_aut(flip_all, p[1]))
        assert moved != p

    # Image stabilizer orders: 2 for edge0, 4 for antiDiag
    def stab_card(pair: tuple[tuple[int, int], tuple[int, int]]) -> int:
        p, q = pair
        return sum(
            1 for g in aut_group
            if {act_role_aut(g, p), act_role_aut(g, q)} == {p, q}
        )

    assert stab_card(((0, 0), (0, 1))) == 2
    assert stab_card(((0, 1), (1, 0))) == 4


def check_tagged_scene_collapse() -> None:
    v9 = [("v9", i) for i in range(9)]
    v11 = [("inl", v) for v in v9] + [("inr", d) for d in DYAD]
    v13 = [("inl", v) for v in v9] + [("inr", r) for r in ROLE]
    tagged = [("z9", x) for x in v9] + [("z11", x) for x in v11] + [("z13", x) for x in v13]
    assert len(tagged) == 33
    assert len(v13) == 13
    assert len(tagged) - len(v13) == 20

    anti_diag = ((0, 1), (1, 0))

    def collapse(item):
        tag, val = item
        if tag == "z9":
            return ("inl", val)
        if tag == "z11":
            return val if val[0] == "inl" else ("inr", anti_diag[val[1]])
        return val

    images = {collapse(item) for item in tagged}
    assert len(images) == 13  # surjective onto V13, strictly non-injective


def check_lean_hygiene() -> None:
    assert LEAN_FILE.is_file(), f"Missing {LEAN_FILE}"
    text = LEAN_FILE.read_text(encoding="utf-8")
    # Strip block comments and line comments for keyword checks
    code = re.sub(r"/-.*?-/", "", text, flags=re.S)
    code = re.sub(r"--.*", "", code)
    for forbidden in (r"\bsorry\b", r"\badmit\b", r"\baxiom\b", r"\bnative_decide\b"):
        assert not re.search(forbidden, code), f"Forbidden token {forbidden} in {LEAN_FILE}"
    assert "GR_closed=false" in text
    assert "theorem zone_tower_reading_fork_master" in code


def main() -> int:
    check_metric_axioms()
    check_embeddings_and_isometry()
    check_role_aut_and_reading_fork()
    check_tagged_scene_collapse()
    check_lean_hygiene()
    print("PASS: D0-ZONE-TOWER-READING-FORK-001 (12 inj = 8 edge iso + 4 diag, stab 2 vs 4, 33->13 collapse, Lean clean)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
