#!/usr/bin/env python3
"""Check the extension catalogue against its declared relation and pair annotations.

The original Lean list has eleven distinct codes and two empty lists by
definition. This check covers the larger CSV relation. The legacy label
'independent' means no edge was recorded between the two entries.
"""
import csv
from pathlib import Path
import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]

REQ = ["primitive_id", "mathematical_type", "minimal_input", "why_core_cannot_derive",
       "admissible_completion_class", "necessary_conditions", "sufficient_conditions",
       "counterexample_witness", "negative_controls"]
CELLS = {"independent", "subsumes", "component-of"}
# scope of the Lean theorem: these rows, in this order (order is load-bearing for primSig)
LEAN_11 = ["PRIM-SCENE-HISTORY-REFINEMENT-RULE", "PRIM-COMPARISON-MAP-XI-N", "PRIM-DIRAC-SCALE-SELECTION",
           "PRIM-PHYSICAL-MAGNITUDE-MAP", "PRIM-PHYSICAL-REDSHIFT-OBSERVABLE", "PRIM-FORCED-SMOOTHING-WINDOW",
           "PRIM-LEPTON-BRANCH-FIXING-OPERATOR", "PRIM-PERRON-PHI3-CARRIER", "PRIM-NONCOMMUTING-TRIPLE",
           "PRIM-FINITE-SPECTRAL-TRIPLE-REP", "PRIM-BARYON-PHYSICAL-LABEL-TRANSFER"]


def read(name, *, plain=False):
    with (ROOT / "02_REGISTRY" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f, strict=True) if plain else csv.DictReader(f, strict=True))


def require(test, message):
    if not test:
        raise AssertionError(message)


def load():
    raw = read("frontier/extension_primitive_derive_edges.csv", plain=True)
    edges, excluded, section = [], {}, "edges"
    for r in raw[1:]:
        if not r or not any(c.strip() for c in r):
            continue
        require(len(r) == 5, f"malformed relation {r}")
        if r[0].startswith("# core_excluded"):
            require(section == "edges", "duplicate exclusion header")
            section = "excluded"
        elif section == "edges":
            edges.append(dict(zip(("src", "dst", "relation", "owners", "just"), r)))
        else:
            require(r[0] not in excluded, f"duplicate exclusion {r[0]}")
            excluded[r[0]] = r[1]
    require(section == "excluded", "missing exclusions")
    return (read("frontier/extension_primitives.csv"),
            read("frontier/extension_primitive_independence_matrix.csv", plain=True),
            edges, excluded, read("frontier/extension_primitive_pair_justifications.csv"),
            {r["claim_id"] for r in read("claims.csv")})


def check(P, M, edges, excluded, pairs, claim_ids):
    """All structural checks; raises AssertionError on any violation."""
    ids = [p["primitive_id"] for p in P]
    N = len(ids)
    require(ids[:11] == LEAN_11, "first 11 catalog rows must match the Lean primSig list IN ORDER")
    bad = [p["primitive_id"] for p in P if any(not (p.get(k) or "").strip() for k in REQ)]
    require(not bad, f"primitive missing required field: {bad}")
    require(len(set(ids)) == N, "duplicate primitive_id")
    sigs = [(p["primitive_id"], p["mathematical_type"], p["minimal_input"]) for p in P]
    require(len({pair[1:] for pair in sigs}) == N, "signature collision (Nodup fails)")
    # matrix alignment
    require(M[0][1:] == ids, "matrix columns != catalog order")
    body = M[1:]
    require(len(body) == N and all(len(r) == N + 1 for r in body), f"matrix not {N}x{N}")
    require([r[0] for r in body] == ids, "matrix rows != catalog order")
    idx = {p: i for i, p in enumerate(ids)}
    for i in range(N):
        require(body[i][i + 1] == "self", f"diagonal not self at {ids[i]}")
        for j in range(N):
            if i != j:
                require(body[i][j + 1] in CELLS, f"illegal cell {body[i][j+1]} at ({ids[i]},{ids[j]})")
    # matrix <-> ledger exact match
    mat_sub = {(ids[i], ids[j]) for i in range(N) for j in range(N) if i != j and body[i][j + 1] == "subsumes"}
    mat_cmp = {(ids[i], ids[j]) for i in range(N) for j in range(N) if i != j and body[i][j + 1] == "component-of"}
    led = {(e["src"], e["dst"]) for e in edges}
    require(len(led) == len(edges) and all(e["just"].strip() for e in edges), "duplicate or unexplained edge")
    require(all(e["relation"] == "subsumes" for e in edges), "ledger relation must be 'subsumes'")
    require(led == mat_sub, f"ledger != matrix subsumes cells: {led ^ mat_sub}")
    require({(b, a) for a, b in led} == mat_cmp, "component-of cells not the exact converses")
    require(all(a in idx and b in idx for a, b in led), "ledger references unknown primitive")
    # every edge owner exists in the canonical registry
    for e in edges:
        owners = [o.strip() for o in e["owners"].replace("+", ",").split(",")]
        require(owners, f"edge {e['src']}->{e['dst']} cites no D0 owner claim")
        missing = [o for o in owners if o not in claim_ids]
        require(not missing, f"edge {e['src']}->{e['dst']} cites unregistered owner(s): {missing}")
    # derive-relation transitively closed (a subsuming bundle subsumes its components' components)
    for a, b in led:
        for c, d in led:
            if b == c:
                require((a, d) in led, f"missing transitive edge {a}->{d}")
    # The retained induced graph has no recorded edge.
    require(set(excluded) <= set(ids), "excluded row not in catalog")
    core = [p for p in ids if p not in excluded]
    for a, b in led:
        require(not (a in core and b in core), f"derive-edge inside the core: {a}->{b}")
    touched = {x for e in led for x in e}
    for p, reason in excluded.items():
        require(p in touched, f"excluded row {p} incident to no registered edge (exclusion unjustified)")
        owners = [t.strip("().,;") for t in reason.split() if t.startswith("D0-")]
        require(owners and all(o in claim_ids for o in owners), f"exclusion of {p} cites no existing registry owner: {owners}")
    # pair-justifications file: every unordered pair, exactly once, verdict consistent with the matrix
    require(len(pairs) == N * (N - 1) // 2, f"pair file has {len(pairs)} rows, expected {N*(N-1)//2}")
    seen = set()
    for row in pairs:
        a, b = row["a"], row["b"]
        require(a in idx and b in idx and a != b, f"bad pair ({a},{b})")
        key = frozenset({a, b})
        require(key not in seen, f"duplicate pair ({a},{b})")
        seen.add(key)
        if (a, b) in led or (b, a) in led:
            s, d = (a, b) if (a, b) in led else (b, a)
            require(row["verdict"] == f"derive-edge {s}->{d}", f"pair ({a},{b}) verdict inconsistent with ledger")
        else:
            require(row["verdict"] == "independent", f"pair ({a},{b}) verdict inconsistent with matrix")
        require(len((row["justification"] or "").strip()) >= 40, f"pair ({a},{b}) justification missing/placeholder")
    return ids, core, led


def main() -> int:
    print("STRUCTURE_FIXED_BEFORE_NUMBER: compare every pair and its reverse with the registered relation.")
    P, M, edges, excluded, pairs, claim_ids = load()
    ids, core, led = check(P, M, edges, excluded, pairs, claim_ids)
    print(f"PASS_PRIMITIVES {len(ids)} distinct type and input signatures")
    print(f"PASS_INDEPENDENCE {len(led)} registered edges and their converses checked")
    print(f"PASS_CORE {len(core)} entries with no recorded edges between them")
    print(f"PASS_PAIRS {len(pairs)} consistent annotations")
    print("PASS_LEAN_SCOPE first eleven IDs in order. No logical independence inference.")

    # NEGATIVE CONTROLS - planted mutations must FAIL the check (a check that
    # cannot fail is worthless; each mutation attacks the CONCLUSION).
    import copy
    def must_fail(mutate, label):
        p2, m2, e2, x2, q2 = copy.deepcopy(P), copy.deepcopy(M), copy.deepcopy(edges), dict(excluded), copy.deepcopy(pairs)
        mutate(p2, m2, e2, x2, q2)
        try:
            check(p2, m2, e2, x2, q2, claim_ids)
        except AssertionError:
            print(f"PASS_NC  {label} -> caught"); return
        raise SystemExit(f"NEGATIVE CONTROL FAILED: {label} was NOT caught")
    must_fail(lambda p, m, e, x, q: p[0].update(counterexample_witness=""), "blanked required field")
    def flip(p, m, e, x, q):
        i, j = [r[0] for r in m[1:]].index(e[0]["src"]) , m[0][1:].index(e[0]["dst"])
        m[1 + i][1 + j] = "independent"
    must_fail(flip, "derive-edge hidden as 'independent' (silent weakening)")
    must_fail(lambda p, m, e, x, q: e.pop(0), "ledger edge dropped while matrix keeps it")
    def core_edge(p, m, e, x, q):
        x.pop("PRIM-GRADING-NEUTRAL-CURRENT-OPERATOR")
    must_fail(core_edge, "subsumed component smuggled into the core")
    must_fail(lambda p, m, e, x, q: q.pop(), "pair-justification row dropped (unverified conjunct 4)")
    def relabel_pair(p, m, e, x, q):
        tgt = next(r for r in q if r["verdict"].startswith("derive-edge"))
        tgt["verdict"] = "independent"
    must_fail(relabel_pair, "derive-edge pair relabeled independent in the pairs file")
    def reorder(p, m, e, x, q):
        p[3], p[4] = p[4], p[3]
    must_fail(reorder, "Lean-owned first-11 order broken (rows 4/5 swapped)")

    must_fail(lambda p, m, e, x, q: e.append(e[0]), "duplicate edge")
    must_fail(lambda p, m, e, x, q: e[0].update(owners="D0-FAKE-999"), "unknown reference")
    must_fail(lambda p, m, e, x, q: p[1].update(mathematical_type=p[0]["mathematical_type"],
                                               minimal_input=p[0]["minimal_input"]), "copied signature")
    print("PASS_TOTAL_EXTENSION_PRIMITIVE_MINIMALITY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
