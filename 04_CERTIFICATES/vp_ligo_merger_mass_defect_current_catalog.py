#!/usr/bin/env python3
"""Book 07 §07.48. Compare the fixed loss formula with one versioned GWOSC table.

Default and synthetic runs never write results. Use --mode clean_BBH_run
--fetch --check to reproduce the published comparison without changing it.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import tarfile
import tempfile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
PASSPORT_DIR = ROOT / "05_EXPERIMENTS" / "GWOSC"
MANIFEST = PASSPORT_DIR / "gwosc_manifest.json"
RESULTS_CSV = PASSPORT_DIR / "ligo_current_mass_defect_results.csv"
ANOMALIES_CSV = PASSPORT_DIR / "ligo_current_mass_defect_anomalies.csv"
SUMMARY = PASSPORT_DIR / "ligo_current_mass_defect_summary.json"
SKIP_TOKEN = "SKIP_GWOSC_EXTERNAL_DATA_REQUIRED"
READY_PENDING_TOKEN = "READY_PENDING_DATA_GWOSC_MERGER_MASS_DEFECT"
PASS_TOKEN = "PASS_LIGO_D0_MERGER_MASS_DEFECT_CURRENT"
FAIL_TOKEN = "FAIL_LIGO_D0_MERGER_MASS_DEFECT_CURRENT"
PHI_INV = 2.0 / (1.0 + 5.0**0.5)
MASS_FIELDS = ("mass_1_source", "mass_2_source", "final_mass_source")


def checked(raw, expected):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("GWOSC SHA-256 mismatch")
    return raw


def fetch(data):
    """Read only the named JSON member, verifying both archive and table."""
    path = ROOT / data["local_path"]
    if path.exists():
        checked(path.read_bytes(), data["sha256"])
        return
    with urlopen(data["download_url"], timeout=180) as response:
        archive = checked(response.read(data["archive_bytes"]+1), data["archive_sha256"])
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as bundle:
        member = bundle.getmember(data["archive_member"])
        if not member.isfile():
            raise ValueError("Expected a regular GWTC table")
        raw = checked(bundle.extractfile(member).read(), data["sha256"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(raw)
    Path(tmp.name).replace(path)


def manifest_probe(data):
    path = ROOT / data["local_path"]
    if not data.get("sha256") or not path.is_file():
        return SKIP_TOKEN, {"missing": "verified GWOSC table"}
    checked(path.read_bytes(), data["sha256"])
    return READY_PENDING_TOKEN, {"table": data["archive_member"]}


def loss(m1, m2, spin, coefficient):
    if not (m1 > 0 and m2 > 0 and math.isfinite(m1+m2) and -1 <= spin <= 1):
        raise ValueError("Expected positive masses and physical spin")
    eta = m1*m2/(m1+m2)**2
    xi = eta*(3/8 + coefficient*(4*eta-1) + spin/8 + spin*spin/3)
    return eta, 1-math.sqrt(1-xi) if 0 <= xi < 1 else None


def d0_loss_fraction(m1, m2, chi_eff):
    return loss(m1, m2, chi_eff, PHI_INV)


def spin_only_loss_fraction(m1, m2, chi_eff):
    return loss(m1, m2, chi_eff, 0)[1]


def evaluate(events, *, historical=False, all_events=False):
    """Select on catalog fields before testing prediction validity."""
    selected, excluded = [], []
    seen = set()
    for event_id, event in sorted(events.items()):
        name = event["commonName"]
        version = event["version"]
        if not name or name in seen or not event_id.endswith(f"-v{version}"):
            raise ValueError(f"Duplicate or unversioned event {event_id}")
        seen.add(name)
        row = dict(event_id=event_id, event_name=name, catalog=event["catalog.shortName"])
        masses = [event[k] for k in MASS_FIELDS]
        spin = event["chi_eff"]
        if historical and spin is None:
            spin = 0.0  # reproduce the old convention only for the sensitivity table
        if None in masses:
            excluded.append(dict(row, reason="missing_mass"))
            continue
        if any(event[k+"_unit"] != "M_sun" for k in MASS_FIELDS):
            raise ValueError(f"Unexpected mass unit for {event_id}")
        m1, m2, final = masses
        if any(not math.isfinite(m) or m <= 0 for m in masses):
            raise ValueError(f"Invalid mass in {event_id}")
        if spin is None:
            excluded.append(dict(row, reason="missing_spin"))
            continue
        if not historical and event["p_astro"] is None and event["far"] is None:
            excluded.append(dict(row, reason="missing_p_astro_and_far"))
            continue
        observed = (m1+m2-final)/(m1+m2)
        eta, predicted = d0_loss_fraction(m1, m2, spin)
        baseline = spin_only_loss_fraction(m1, m2, spin)
        if not all_events and (min(m1, m2) < 3 or observed < 0):
            reason = "component_below_3" if min(m1, m2) < 3 else "negative_mass_defect"
            excluded.append(dict(row, reason=reason, prediction_outside_domain=predicted is None))
            continue
        selected.append(dict(
            row, m1_source=m1, m2_source=m2, chi_eff=spin, final_mass_source=final,
            eta=eta, loss_frac_obs=observed, loss_frac_d0=predicted, loss_frac_spin_only=baseline,
            residual=predicted-observed if predicted is not None else None,
        ))
    return selected, excluded


def comparison(rows, excluded):
    report = {
        "selected": len(rows), "excluded": dict(Counter(r["reason"] for r in excluded)),
        "selected_by_release": dict(Counter(r["catalog"] for r in rows)),
        "excluded_outside_formula": [r["event_id"] for r in excluded if r.get("prediction_outside_domain")],
        "invalid_selected": [r["event_id"] for r in rows
                             if r["loss_frac_d0"] is None or r["loss_frac_spin_only"] is None],
    }
    if report["invalid_selected"] or len(rows) < 5:
        return dict(report, beats_both=False)
    n = len(rows)
    mean = math.fsum(r["loss_frac_obs"] for r in rows)/n

    def rmse(key):
        return math.sqrt(math.fsum((r.get(key, mean)-r["loss_frac_obs"])**2 for r in rows)/n)

    d0, spin, constant = rmse("loss_frac_d0"), rmse("loss_frac_spin_only"), rmse("mean")
    predicted_mean = math.fsum(r["loss_frac_d0"] for r in rows)/n
    x = [r["loss_frac_obs"]-mean for r in rows]
    y = [r["loss_frac_d0"]-predicted_mean for r in rows]
    norm = math.hypot(*x)*math.hypot(*y)
    correlation = math.fsum(a*b for a, b in zip(x, y))/norm if norm else None
    return dict(report, correlation=correlation, mean_observed_loss_fraction=mean,
                rmse_d0=d0, rmse_spin_only_negative_control=spin,
                rmse_mean_baseline=constant, beats_both=d0 < min(spin, constant))


def selftest():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    assert abs(PHI_INV - (5**0.5-1)/2) < 1e-15
    assert d0_loss_fraction(1, 1, 0) == (0.25, 1-math.sqrt(29/32))
    eta, fraction = d0_loss_fraction(35, 30, -0.04)
    assert eta == 42/169 and 0 < fraction < 1
    assert abs(fraction-spin_only_loss_fraction(35, 30, -0.04)) > 1e-6
    assert d0_loss_fraction(35, 3, 0)[1] is None
    assert manifest_probe({"status": "READY", "local_path": "", "sha256": ""})[0] == SKIP_TOKEN
    try:
        d0_loss_fraction(35, 30, 9.9)
    except ValueError:
        return
    raise AssertionError("Unphysical spin accepted")


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    return round(value, 12) if isinstance(value, float) else value


def table(rows, fields):
    f = io.StringIO()
    writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rounded(row) for row in rows)
    return f.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", default="manifest_only",
                        choices=("manifest_only", "synthetic", "gwosc_current", "clean_BBH_run", "all_catalog_run"))
    parser.add_argument("--fetch", action="store_true")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--check", action="store_true")
    output.add_argument("--write", action="store_true")
    args = parser.parse_args()
    selftest()
    if (args.check or args.write) and args.mode not in ("clean_BBH_run", "gwosc_current"):
        parser.error("Published outputs use clean_BBH_run")
    if args.mode == "synthetic":
        print("PASS_LIGO_MERGER_MASS_DEFECT_SYNTHETIC")
        return 0
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if args.fetch:
        fetch(data)
    token, detail = manifest_probe(data)
    if args.mode == "manifest_only" or token == SKIP_TOKEN:
        print(token, detail)
        return int(args.check or args.write)
    raw = checked((ROOT/data["local_path"]).read_bytes(), data["sha256"])
    events = json.loads(raw)["events"]
    if len(events) != data["event_count"]:
        raise ValueError("Unexpected GWTC event count")
    unfiltered = args.mode == "all_catalog_run"
    selected, excluded = evaluate(events, all_events=unfiltered)
    report = comparison(selected, excluded)
    if len(selected) < 5:
        print(SKIP_TOKEN, "fewer than five usable events")
        return int(args.check or args.write)
    status = PASS_TOKEN if report["beats_both"] else FAIL_TOKEN
    if report["beats_both"]:
        status += "_ALL" if unfiltered else "_CLEAN_BBH"
    summary = {"snapshot": data["source_url"], "sha256": data["sha256"],
               "events": len(events), "status": status, args.mode if unfiltered else "clean_BBH_run": report}
    if not unfiltered:
        summary["all_catalog_run"] = comparison(*evaluate(events, all_events=True))
        summary["historical_zero_spin_fallback_no_search_gate"] = comparison(
            *evaluate(events, historical=True))
    summary_text = json.dumps(rounded(summary), ensure_ascii=False, sort_keys=True,
                              allow_nan=False, indent=2) + "\n"
    print(status)
    print(summary_text, end="")
    if args.write or args.check:
        outputs = {
            SUMMARY: summary_text,
            RESULTS_CSV: table(selected, list(selected[0])),
            ANOMALIES_CSV: table(excluded, ["event_id", "event_name", "catalog", "reason",
                                           "prediction_outside_domain"]),
        }
        for path, content in outputs.items():
            if args.check and path.read_text(encoding="utf-8") != content:
                raise ValueError(f"Stale GWOSC artifact {path.name}")
            if args.write:
                path.write_text(content, encoding="utf-8")
    return int(not report["beats_both"])


if __name__ == "__main__":
    raise SystemExit(main())
