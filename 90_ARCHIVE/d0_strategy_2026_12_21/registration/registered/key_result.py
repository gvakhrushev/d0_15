"""Check the registered law and both sets of occupied counterexamples."""
from pathlib import Path
import runpy

p=Path(__file__).resolve().parent
c=runpy.run_path(str(p / "2026-12-18/check_gr_execution.py"))
c["early_replay"]()
c["service_law"]()
c["vertex_law"]()
c["provenance_law"]()
c["early_full_clock"]()
c["actual_birth"]()
