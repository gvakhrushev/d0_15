"""Read the live passport inventory and check the actual bridge against registered types."""
from __future__ import annotations

import argparse

import bridge
import probe
import tower
from inputs import H, LEAN, Q, ROOT, REG, TOWER, inventory, links, read, require


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mutations", action="store_true",
                        help="also test four altered providers and replay the original programs")
    parser.add_argument("--require-object", action="store_true",
                        help="exit 2 if the metric passport has no concrete Dirac input")
    args = parser.parse_args()
    programs = inventory()
    print("Registered passports", sum(map(len, programs.values())), "programs", len(programs))
    for cid, target in links(read(ROOT, REG)).items():
        print(cid, target or "no Lean binding")
    if args.mutations:
        observed = probe.audit()
        require(observed == probe.reference(), "observation drift")
        print("Original passport cases", len(observed["cases"]))
    else:
        for program, scope in ((H, [H, LEAN, REG]), (Q, [Q, REG, *TOWER])):
            res = probe.execute({p: read(ROOT, p) for p in scope}, program)
            require(res["rc"] == 0 and "PASS_" in res["stdout"] and not res["stderr"],
                    "baseline failed " + program + " " + res["stderr"])
            require(res["reads"] == ([LEAN, REG, REG] if program == H else []),
                    "changed original reads")
            print("Observed", program, res["reads"])
    gap = tower.audit()
    if args.require_object and gap and not args.mutations:
        raise SystemExit(2)
    bridge.audit(args.mutations)
    if args.require_object and gap:
        raise SystemExit(2)
    print("Audit reproduced. Physical flow and metric limit remain open.")


if __name__ == "__main__":
    main()
