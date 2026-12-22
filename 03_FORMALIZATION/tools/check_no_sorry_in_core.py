#!/usr/bin/env python3
from pathlib import Path
import argparse
import csv
import re
import sys

LEAN_ROOT = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
D0 = LEAN_ROOT / "D0"
ASSUMPTION_LEDGER = REPO / "02_REGISTRY" / "assumptions.csv"

CORE_FORBIDDEN = ["sorry", "admit", "axiom", "unsafe", "Float", "constant", "opaque"]
CORE_DIRS = {"Core", "Combinatorics", "Topology", "Algebra", "Gauge"}
# Ledger categories describe the kind of input. Their presence does not prove it.
ALLOWED_TYPES = {
    "CONDENSED_BRIDGE",
    "QFT_RG_BRIDGE",
    "EMPIRICAL_DATA",
    "SMOOTH_LIMIT",
    "MACRO_LIMIT",
    "PHYSICS_DICTIONARY",
    "LIE_ALGEBRA_LIBRARY_GAP",
    "CARTAN_COMPACTNESS_CRITERION",
    "SUBFACTOR_INDEX_QUANTIZATION",
    "LATTICE_GENUS_THEOREM",
    "NONCOMMUTATIVE_GEOMETRY_THEOREM",
    "VON_NEUMANN_MODULAR_THEOREM",
    "QM_FOUNDATIONS_THEOREM",
    "QM_RECONSTRUCTION_THEOREM",
    "EMERGENT_GRAVITY_PROGRAM",
    "DIVISION_ALGEBRA_CLASSIFICATION",
    "LATTICE_GAUGE_RIGOR",
    "NONCOMMUTATIVE_INTEGRAL_THEOREM",
    "QUANTUM_METRIC_CONVERGENCE",
    "SYMBOLIC_DYNAMICS_CLASSIFICATION",
    "TRANSCENDENCE_THEOREM_LINDEMANN_WEIERSTRASS",
    "K_THEORY_GAP_LABELLING_THEOREM",
    "SPECTRAL_GRAPH_CHARACTERISATION",
}
# Internal forcing targets are explicit hypotheses in their domain modules.
INTERNAL_TARGET_TYPES = {
    "D0_INTERNAL_FORCING_TARGET",
    "COMPLEXITY_NAVIGATION_POTENTIAL",
    "SPECTRAL_PACKAGING_SYMMETRY",
}
FORBIDDEN_TYPES = {"CORE", "FOUNDATION", "UNSPECIFIED", ""}


def strip_comments(text: str) -> str:
    """Return `text` with every Lean comment and string literal blanked out, so
    that forbidden-token scans only see real code.

    Removes:
      * `--` line comments (to end of line),
      * `/- ... -/` block comments — including the `/-!` and `/--` doc-comment
        variants, which all open with `/-` — and they NEST,
      * `"..."` string literals (their contents).

    Without this, the naive `\\bconstant\\b` scan false-positives on the English
    word "constant" (or "axiom", "sorry", ...) inside a docstring even though it
    is not a Lean keyword. Newlines are preserved and removed regions collapse to
    whitespace so adjacent code tokens stay separated.
    """
    out: list[str] = []
    i, n = 0, len(text)
    depth = 0          # block-comment nesting depth
    in_line = False    # inside a `--` line comment
    in_string = False  # inside a "..." string literal
    while i < n:
        c = text[i]
        two = text[i:i + 2]
        if in_line:
            if c == "\n":
                in_line = False
                out.append(c)
            i += 1
        elif depth > 0:
            if two == "/-":
                depth += 1
                i += 2
            elif two == "-/":
                depth -= 1
                i += 2
                if depth == 0:
                    out.append(" ")
            else:
                if c == "\n":
                    out.append(c)
                i += 1
        elif in_string:
            if c == "\\":
                i += 2  # skip escaped char (e.g. \" or \\)
            elif c == '"':
                in_string = False
                out.append(" ")
                i += 1
            else:
                if c == "\n":
                    out.append(c)
                i += 1
        else:
            if two == "--":
                in_line = True
                i += 2
            elif two == "/-":
                depth = 1
                i += 2
            elif c == '"':
                in_string = True
                i += 1
            else:
                out.append(c)
                i += 1
    return "".join(out)


def read_code(path: Path) -> str:
    return strip_comments(path.read_text(encoding="utf-8"))


def load_assumptions():
    with ASSUMPTION_LEDGER.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    by_name = {row["lean_name"]: row for row in rows}
    by_file = {}
    for row in rows:
        by_file.setdefault(row["lean_file"].replace("\\", "/"), []).append(row)
    return rows, by_name, by_file


def is_core_file(rel: Path) -> bool:
    return rel.parts and rel.parts[0] in CORE_DIRS


def assumption_errors(row: dict[str, str]) -> list[str]:
    """Check the same rules on actual rows and on the certificate mutations."""
    aid = row.get("assumption_id", "")
    typ = row.get("assumption_type", "")
    name = row.get("lean_name", "")
    path = row.get("lean_file", "").replace("\\", "/")
    failures = []
    if typ in FORBIDDEN_TYPES or typ not in (ALLOWED_TYPES | INTERNAL_TARGET_TYPES):
        failures.append(f"assumption ledger {aid}: bad type {typ!r}")
    if row.get("status") != "EXPLICIT":
        failures.append(f"assumption ledger {aid}: expected EXPLICIT")
    if not name or not path:
        failures.append(f"assumption ledger {aid}: missing Lean declaration or path")
    if typ not in INTERNAL_TARGET_TYPES:
        if not name.startswith("D0.Bridge.BridgeAssumption."):
            failures.append(f"assumption ledger {aid}: missing BridgeAssumption namespace")
        if not path.startswith("D0/Bridge/") or ".." in Path(path).parts:
            failures.append(f"assumption ledger {aid}: lean_file must be under D0/Bridge/")
    return failures


def check_sources(*, core: bool, bridge: bool, all_modules: bool) -> list[str]:
    """Check each selected file once, including any bridge bookkeeping."""
    failures = []
    by_file = {}
    if bridge:
        rows, _, by_file = load_assumptions()
        if not rows:
            failures.append("empty assumption ledger")
        for row in rows:
            failures.extend(assumption_errors(row))
    for path in sorted(D0.rglob("*.lean")):
        rel = path.relative_to(D0)
        in_bridge = bridge and rel.parts[0] == "Bridge"
        if not (all_modules or in_bridge or (core and is_core_file(rel))):
            continue
        code = read_code(path)
        for token in CORE_FORBIDDEN:
            if re.search(rf"\b{re.escape(token)}\b", code):
                failures.append(f"{rel}: forbidden token {token!r}")
        if re.search(r"\bset_option\s+autoImplicit\s+true\b", code):
            failures.append(f"{rel}: set_option autoImplicit true is forbidden")
        if in_bridge and "structure " in code and "BridgeAssumption" in code:
            if path.relative_to(LEAN_ROOT).as_posix() not in by_file:
                failures.append(f"{rel}: BridgeAssumption structure missing from ledger")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", action="store_true")
    parser.add_argument("--bridge", action="store_true")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--all-modules", action="store_true")
    args = parser.parse_args()

    if not (args.core or args.bridge or args.all or args.all_modules):
        args.all = True

    failures = check_sources(core=args.core or args.all, bridge=args.bridge or args.all,
                             all_modules=args.all_modules or args.all)

    if failures:
        print("FAIL")
        for failure in failures:
            print(failure)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
