#!/usr/bin/env python3
"""Run the shared §04.15 matrix check under its second registered name."""
import contextlib
import io
import json
from pathlib import Path

from cert_runtime import output_path
from vp_meson_defect_transfer_algebra import main as _algebra_main

PASS_TOKEN = "PASS_MESON_POSITIVE_DEFECT_TRANSFER"
FAIL_TOKEN = "FAIL_MESON_POSITIVE_DEFECT_TRANSFER"


def verdict_for(returncode):
    return PASS_TOKEN if returncode == 0 else FAIL_TOKEN


def run(delegate):
    buf = io.StringIO()
    error = None
    try:
        with contextlib.redirect_stdout(buf):
            rc = delegate()
    except Exception as exc:
        rc, error = 1, repr(exc)
    return dict(claim="D0-MESON-POSITIVE-DEFECT-TRANSFER-001",
                status=verdict_for(rc), returncode=rc,
                delegate="vp_meson_defect_transfer_algebra.py",
                delegate_stdout=buf.getvalue(), delegate_error=error)


def main():
    # A stale success message from the delegate must never mask its exit.
    def broken():
        print(PASS_TOKEN)
        raise ArithmeticError("bad response")

    for control in (broken, lambda: 1, lambda: 2):
        if run(control)["status"] != FAIL_TOKEN:
            raise AssertionError("the public name swallowed a failure")
    results = run(_algebra_main)
    path = output_path(__file__, Path(__file__).with_suffix(".results.json").name)
    path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(results["status"])
    if results["delegate_error"]:
        print(results["delegate_error"])
    return 0 if results["status"] == PASS_TOKEN else 1


if __name__ == "__main__":
    raise SystemExit(main())
