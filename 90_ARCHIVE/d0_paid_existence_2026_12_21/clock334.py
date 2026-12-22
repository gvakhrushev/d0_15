"""Frozen #334 clock used by the #458 and #461 replays, independent of checkout depth."""
import hashlib
from pathlib import Path
import sys

source = Path(__file__).resolve().with_name("clock_a1242e63.py")
data = source.read_bytes()
if (hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != "7c141ee6de3a9291862a58d3b21a8e6425cea981"
        or hashlib.sha256(data).hexdigest() != "0c2420394adfbb2503c5ef66b2d5d796d08bc83624493b555b5cf7fdf33d3f23"):
    raise RuntimeError("Unexpected #334 clock. Restore the original a1242e63 blob.")
# The frozen file looks for scene modules in its original neighbouring directory.
scene = "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-17"
sys.path.insert(0, str(source.parents[2] / scene))
import clock_a1242e63 as c

if Path(c.__file__).resolve() != source:
    raise RuntimeError("A different clock module is already loaded")
