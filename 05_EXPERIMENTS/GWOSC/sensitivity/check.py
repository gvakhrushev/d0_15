"""Offline replication of the GWOSC v25 sensitivity calculation in Book 07 §07.48."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import NamedTuple, Optional

from bounds import PRIMARY, CONTROLS, predictions, rmse, squared_error, switches

HERE = Path(__file__).resolve().parent
PASSPORT = HERE.parent
ROOT = PASSPORT.parents[1]
MANIFEST = PASSPORT / "gwosc_manifest.json"
SELECTED = PASSPORT / "ligo_current_mass_defect_results.csv"
REFERENCE = HERE / "reference.json"
PIN = "781bb3c1811dddc342f093c9f8ee803a78e7f21e894410d6ac328907fa28371a"
COEFFICIENTS = (PRIMARY, *CONTROLS)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def decode(raw):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError(f"duplicate JSON key {k}")
            result[k] = v
        return result

    def invalid(token):
        raise ValueError(f"nonfinite number {token}")

    return json.loads(raw, parse_float=F, parse_constant=invalid, object_pairs_hook=unique)


class Event(NamedTuple):
    eid: str
    name: str
    release: str
    a: F
    b: F
    final: F
    spin: F
    total: Optional[F]

    def observations(self):
        if self.total is None:
            raise ValueError(f"{self.eid}: missing total after component cut")
        return {"A": 1 - self.final / (self.a + self.b), "B": 1 - self.final / self.total}


def field(row, key, units):
    value = row[key]
    if value is None:
        return None
    if type(value) not in (int, F) or row[key + "_unit"] not in units:
        raise ValueError(f"invalid value or unit for {key}")
    return F(value)


def select(events):
    """Apply the original completeness gate before requiring any new input."""
    seen = set()
    complete, excluded = [], Counter()
    for eid, row in sorted(events.items()):
        name, version, release = row["commonName"], row["version"], row["catalog.shortName"]
        stem, _, suffix = eid.rpartition("-v")
        # Four common names omit the HHMMSS suffix. The key retains it.
        if (type(version) is not int or version < 1 or suffix != str(version)
                or not re.fullmatch(r"GW[0-9]{6}(?:_[0-9]{6})?", stem)
                or name not in (stem, stem.split("_")[0]) or name in seen
                or not isinstance(release, str) or not release or release == "all"):
            raise ValueError(f"invalid or duplicate event {eid}")
        seen.add(name)
        masses = [field(row, key + "_source", ("M_sun",))
                  for key in ("mass_1", "mass_2", "final_mass", "total_mass")]
        a, b, final, total = masses
        spin = field(row, "chi_eff", ("",))
        prob = field(row, "p_astro", ("",))
        far = field(row, "far", ("1/yr", "yr^-1"))
        if (any(m is not None and m <= 0 for m in masses)
                or (spin is not None and abs(spin) > 1)
                or (prob is not None and not 0 <= prob <= 1)
                or (far is not None and far < 0)):
            raise ValueError(f"invalid physical or search field for {eid}")
        if None in (a, b, final):
            excluded["missing_mass"] += 1
        elif spin is None:
            excluded["missing_spin"] += 1
        elif prob is None and far is None:
            excluded["missing_p_astro_and_far"] += 1
        else:
            complete.append(Event(eid, name, release, a, b, final, spin, total))
    return complete, dict(excluded)


def match_selected(common, path):
    """Match identities and the source fields, without scoring rounded CSV predictions."""
    expected = [(e.eid, e.name, e.release, e.a, e.b, e.final, e.spin) for e in common]
    with path.open(encoding="utf-8", newline="") as stream:
        rows = [(r["event_id"], r["event_name"], r["catalog"], F(r["m1_source"]),
                 F(r["m2_source"]), F(r["final_mass_source"]), F(r["chi_eff"]))
                for r in csv.DictReader(stream)]
    if sorted(rows) != expected:
        raise ValueError("published selection disagrees with reconstructed events")


def read_catalog(path, metadata):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("GWTC-v25.json SHA-256 mismatch")
    events = decode(raw)["events"]
    if not isinstance(events, dict) or len(events) != metadata["event_count"]:
        raise ValueError("incorrect catalog size")
    return events


def identity(rows):
    return digest([[e.eid, e.release] for e in rows])


def score(complete):
    """Compute each prediction once, before changing M or cutting on the response."""
    outside = {k: [] for k in COEFFICIENTS}
    errors = {}
    for e in complete:
        predicted = predictions(e.a, e.b, e.spin)
        for k, p in predicted.items():
            if p is None:
                outside[k].append(e.eid)
        if min(e.a, e.b) < 3:
            continue
        if None in predicted.values():
            raise ArithmeticError(f"{e.eid}: undefined prediction after component cut")
        errors[e.eid] = {
            label: {k: squared_error(p, y) for k, p in predicted.items()}
            for label, y in e.observations().items()
        }
    return outside, errors


def summarize(rows, errors):
    by_release = Counter(e.release for e in rows)
    block = {
        "n": len(rows), "event_release_sha256": identity(rows),
        "by_release": dict(by_release),
        "changed_mass": sum(e.a + e.b != e.total for e in rows),
    }
    for label in ("A", "B"):
        block["negative_" + label] = [e.eid for e in rows if e.observations()[label] < 0]
        block[label] = {}
        for group in ("all", *sorted(by_release)):
            entries = [errors[e.eid][label] for e in rows if group == "all" or group == e.release]
            block[label][group] = [rmse([r[k] for r in entries]) for k in COEFFICIENTS]
    return block


def differences(common, errors, label, rival):
    return {e.eid: errors[e.eid][label][PRIMARY] - errors[e.eid][label][rival]
            for e in common}


def compute(events, selected=SELECTED):
    complete, excluded = select(events)
    passed = [e for e in complete if min(e.a, e.b) >= 3]
    common = [e for e in passed if e.final <= e.a + e.b]
    match_selected(common, selected)
    outside, errors = score(complete)
    report = {
        "sha256": PIN, "events": len(events), "coefficients": list(COEFFICIENTS),
        "complete": {
            "n": len(complete), "event_release_sha256": identity(complete),
            "excluded": excluded, "outside_domain": outside,
            "missing_total": [e.eid for e in complete if e.total is None],
        },
        "below_cut": [e.eid for e in complete if min(e.a, e.b) < 3],
        "mass_cut": summarize(passed, errors),
        "common": summarize(common, errors),
        "switches": {},
    }
    witnesses = {}
    for k in CONTROLS:
        a, b = (differences(common, errors, label, k) for label in ("A", "B"))
        report["switches"][k], witnesses[k] = switches(a, b, k)
    report["witness_sha256"] = digest(witnesses)
    return report, witnesses


def check_reference(report, path):
    expected = decode(path.read_bytes())
    if canonical(expected) != canonical(report):
        raise ValueError("recomputed report differs from reference.json")


def brief(report):
    print("events -> complete -> mass cut -> common:",
          report["events"], report["complete"]["n"], report["mass_cut"]["n"], report["common"]["n"])
    print("RMSE in order:", *report["coefficients"])
    for name in ("common", "mass_cut"):
        for label in ("A", "B"):
            print(report[name]["n"], label, *report[name][label]["all"])
    print("rival  winner_A  winner_B  replace_A  replace_B  drop_A  drop_B")
    for k, item in report["switches"].items():
        counts = [item[a]["minimum"] for a in ("replace_A", "replace_B", "drop_A", "drop_B")]
        print(k, item["winner_A"], item["winner_B"], *counts)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, help="offline copy of the same pinned GWTC-v25.json")
    parser.add_argument("--check", action="store_true", help="short checked table instead of full checked JSON")
    args = parser.parse_args(argv)
    try:
        metadata = decode(MANIFEST.read_bytes())
        if (metadata["version"], metadata["status"], metadata["sha256"], metadata["event_count"]) != (
                "v25", "PINNED", PIN, 492):
            raise ValueError("unexpected GWOSC manifest")
        path = args.catalog or ROOT / metadata["local_path"]
        try:
            events = read_catalog(path, metadata)
        except FileNotFoundError:
            print(f"MISSING_DATA: {path}", file=sys.stderr)
            return 2
        report, witnesses = compute(events)
    except ArithmeticError as exc:
        print(f"RESULT_MISMATCH: {exc}", file=sys.stderr)
        return 4
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as exc:
        print(f"INPUT_MISMATCH: {exc}", file=sys.stderr)
        return 3
    try:
        check_reference(report, REFERENCE)
    except (OSError, ValueError, TypeError) as exc:
        print(f"RESULT_MISMATCH: {exc}", file=sys.stderr)
        return 4
    if args.check:
        brief(report)
        print("PASS_GWOSC_SENSITIVITY")
    else:
        print(json.dumps({"status": "PASS_GWOSC_SENSITIVITY", "report": report,
                          "witnesses": witnesses}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
