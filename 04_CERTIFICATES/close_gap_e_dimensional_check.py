#!/usr/bin/env python3
"""D0-GAP-E-PORT-EXHAUSTION-001. Test the binary alphabet rule and the cap separately."""
import argparse
from itertools import product

from window_forcing_check import primitive_profiles


def alphabet_sizes(cap):
    return [len(set(product((0, 1), repeat=k))) for k in range(1, cap + 1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grant-port-cap", action="store_true",
                        help="evaluate the theorem conditional on the two-profile cap")
    controls = parser.add_mutually_exclusive_group()
    for flag in ("mut-portpower-includes-6", "mut-pmax-3", "mut-grant-cap-without-ladder"):
        controls.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()

    counts = primitive_profiles()
    profiles = {v for v in counts if len(v) == 1}
    if profiles != {(0,), (1,)}:
        print("FAIL current-data detector", profiles)
        return 1
    if args.mut_pmax_3:
        profiles.add((2,))  # history
    sizes = alphabet_sizes(len(profiles))
    if args.mut_portpower_includes_6:
        sizes.append(6)
    if args.mut_grant_cap_without_ladder:
        sizes.remove(2)
    print(f"profiles={sorted(profiles)} sizes={sizes} zones={[9 + x for x in sizes]}")
    if sizes != [2**k for k in range(1, len(profiles) + 1)] or 6 in sizes:
        print("FAIL claimed alphabets are not the full binary ladder")
        return 1
    if args.mut_pmax_3:
        print("CONTROL third profile admits size eight and zone seventeen")
        return 3 if sizes == [2, 4, 8] else 1
    if sizes != [2, 4] or alphabet_sizes(3) != [2, 4, 8]:
        print("FAIL two-profile bound or three-profile control")
        return 1
    if args.grant_port_cap:
        print("PASS conditional on the binary ladder and two-profile cap")
        return 0
    print("RESULT: HONEST-OPEN rc=2 Physical detectors must justify the profile and alphabet restrictions.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
