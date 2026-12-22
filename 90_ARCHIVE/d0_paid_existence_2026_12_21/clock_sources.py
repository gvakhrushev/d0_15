"""Exact inputs for #458 and #461. Keep old trials independent of the live clock."""
from hashlib import sha256
from pathlib import Path
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups"
NAMES = ("affine_source", "boost_source", "car_source", "car_walks",
         "open_routes", "open_solution", "q8_exchange", "q8_source",
         "ruler_loop", "vacuum_source")
IMPORTS = "461654abd6b2fa2598fbf146c2cc82d8999a8fa487ba3200a55ace7842beffd9"
OLD = "a1242e6338b8087dc5ffcf5eb1dbdb6517fb5dcd"
PAIR = "fd133d59d829abef4c693de721bfb53c48016a6e"
BIT = "0322296df75c39b3622667044f9c62dcd2494076"
RECEIPT = "23886b1b47c1e0538ec447f7ddd5b29169397805"


def imports():
    files = {"check_" + n + ".py": (ROOT / "2026-12-17" / ("check_" + n + ".py")).read_bytes()
             for n in NAMES}
    signature = b"".join(name.encode() + b"\0" + sha256(data).digest()
                         for name, data in files.items())
    if sha256(signature).hexdigest() != IMPORTS:
        raise RuntimeError("The ten shared clock inputs have changed")
    return files


def archived(rev, name):
    # Read only the requested member. Never unpack over the live sources.
    with tarfile.open(HERE / "clocks_334.tar.xz", "r:xz") as snapshots:
        return snapshots.extractfile(f"{rev}/{name}").read()


def clock(rev, expected):
    if rev == OLD:
        data = (HERE / "clock_a1242e63.py").read_bytes()
    elif rev in (PAIR, BIT, RECEIPT):
        data = archived(rev, "check_gr_execution.py")
    else:
        raise KeyError(rev)
    if sha256(data).hexdigest() != expected:
        raise RuntimeError(f"Unexpected bytes for #334 at {rev}")
    return data


def stage(dest, rev, expected, filename="check_gr_execution.py"):
    """Keep the original directory layout and check any previously staged files."""
    scene = dest / "2026-12-17"
    scene.mkdir(exist_ok=True)
    for name, data in imports().items():
        path = scene / name
        if path.exists():
            if path.read_bytes() != data:
                raise RuntimeError(f"Different scene for #334 at {rev}: {name}")
        else:
            path.write_bytes(data)
    target = dest / "2026-12-18" / filename
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(clock(rev, expected))
    return target



if __name__ == "__main__":
    import sys

    if sys.argv[1:] != ["--lean"]:
        raise SystemExit("usage: python3 -B clock_sources.py --lean > D0GRExecution.lean")
    proof = archived(RECEIPT, "D0GRExecution.lean")
    if sha256(proof).hexdigest() != "1b8894328417b07f2cb236f7a6282d731c51846cd0bfc0b9329fa3f9d740006a":
        raise RuntimeError("Unexpected Lean source for #334 at " + RECEIPT)
    sys.stdout.buffer.write(proof)
