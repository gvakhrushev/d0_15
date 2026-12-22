"""Replay the price laws on the complete signed stencil."""
from pathlib import Path
import runpy

core = runpy.run_path(str(Path(__file__).resolve().parent / "2026-12-18/check_gr_execution.py"))
markers = core["literal_retention"]()
gains = core["admission_contacts"]()
core["timed_rotation"](gains)
core["receipt_slots"](gains)
core["active_excess"]()
whole = core["single_receipt"]()
fixed = core["fixed_contact"]()
core["calibrated_wave"](markers,gains,whole,fixed)
