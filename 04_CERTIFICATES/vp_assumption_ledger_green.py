#!/usr/bin/env python3
"""D0-ASSUMPTION-LEDGER-GREEN-001. Check the real ledger guard and its failure cases."""

from pathlib import Path
import subprocess
import sys

TOOLS = Path(__file__).resolve().parents[1] / "03_FORMALIZATION" / "tools"
sys.path.insert(0, str(TOOLS))
import check_no_sorry_in_core as guard


def main():
    rows, _, _ = guard.load_assumptions()
    by_id = {row["assumption_id"]: row for row in rows}
    if not rows or len(by_id) != len(rows):
        raise ValueError("missing or duplicate assumptions")
    external = by_id["ASSUMP-LINDEMANN-LNPHI"]
    internal = by_id["ASSUMP-GLOBAL-LYAPUNOV-POTENTIAL"]
    if external["assumption_type"] != "TRANSCENDENCE_THEOREM_LINDEMANN_WEIERSTRASS":
        raise ValueError("transcendence reference changed")
    if internal["assumption_type"] != "COMPLEXITY_NAVIGATION_POTENTIAL":
        raise ValueError("internal navigation premise changed")
    subprocess.run([sys.executable, "-B", str(TOOLS / "check_no_sorry_in_core.py"), "--all"],
                   check=True)
    mutations = [
        dict(external, assumption_type="CORE"),
        dict(external, assumption_type="UNKNOWN"),
        dict(external, lean_file="D0/Spectral/X.lean"),
        dict(external, lean_file="D0/Bridge/../Spectral/X.lean"),
        dict(external, lean_name="D0.X"),
        dict(internal, status="PROVED"),
        dict(internal, lean_name=""),
    ]
    for row in mutations:
        if not guard.assumption_errors(row):
            raise ValueError(f"unsafe ledger mutation accepted {row}")
    print(f"{len(rows)} assumptions, {len(mutations)} negative controls. Declaration names checked in Lean.")
    print("PASS_ASSUMPTION_LEDGER_GREEN")


if __name__ == "__main__":
    main()
