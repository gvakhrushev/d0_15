"""Read the live passport inventory and check the actual bridge against registered types."""
from __future__ import annotations

import argparse
import json

import bridge
import probe
import tower
from inputs import ROOT, REG, inventory, links, read, require


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mutations", action="store_true",
                        help="also test four altered providers and replay the original programs")
    args = parser.parse_args()
    programs = inventory()
    print("Registered passports", sum(map(len, programs.values())), "programs", len(programs))
    for cid, target in links(read(ROOT, REG)).items():
        print(cid, target or "no Lean binding")
    if args.mutations:
        observed = probe.audit()
        require(observed == json.loads(probe.REFERENCE.read_text()), "observation drift")
        print("Original passport cases", len(observed["cases"]))
    levels = tower.stages(tower.providers())
    print("Trace GNS dimensions", [s.size for s in levels])
    bridge.audit(args.mutations)


if __name__ == "__main__":
    main()
