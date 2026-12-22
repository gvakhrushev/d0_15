"""Execute #461 against the exact #334 comparison it cites, also in a shallow checkout."""
import hashlib
from pathlib import Path
import sys

source = Path(__file__).with_name("check_gr_execution.py")
data = source.read_bytes()
if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != "4eb786f5523d33964099763f8dac1ef77fd9862a":
    raise RuntimeError("Unexpected revision of the #334 comparison")

# Only the entry point changed. Its dated dependencies retain their original location.
sources = source.resolve().parents[3] / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups"
before = sys.path[:]
try:
    sys.path.insert(0, str(sources / "2026-12-17"))
    from . import check_gr_execution as c
finally:
    sys.path[:] = before

__all__ = ["c"]
