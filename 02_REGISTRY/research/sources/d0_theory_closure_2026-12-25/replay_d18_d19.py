"""Repeat nine finite draft checks in a complete checkout. No files are updated."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

WORK = Path(__file__).resolve().parent / "work" / "D10-D23"
CASES = {
    "loop": ("angle_pair", "start_contact", "thin_angles", "rare_ends"),
    "wave_planes": ("short_block", "form_active", "form_addresses",
                    "form_removal", "pair_contact"),
}
# The name, a NUL, the original stdout bytes and a NUL for each case in order.
EXPECTED = "32f497dc43aa43d1dc78aa5ded44cd318a58a2b2fa0e0f9709d11bd569a7e8ba"


def main():
    if not __debug__:
        raise SystemExit("Run without -O, -OO or PYTHONOPTIMIZE. The checks use assertions.")
    if len(sys.argv) != 1:
        raise SystemExit("Usage: python3 -B replay_d18_d19.py")
    digest = sha256()
    cases = []
    for group, names in CASES.items():
        for name in names:
            script = WORK / group / f"check_{name}.py"
            expected = (script.parent / f"{name}_expected.txt").read_bytes()
            digest.update(name.encode("ascii") + b"\0" + expected + b"\0")
            cases.append((script, expected))
    if digest.hexdigest() != EXPECTED:
        raise SystemExit("The set of original outputs has changed.")

    lines = size = 0
    for script, expected in cases:
        output = subprocess.check_output(
            [sys.executable, "-E", "-s", "-X", "utf8", "-B", "-W", "error", script],
            cwd=script.parent,
        )
        if output != expected:
            raise SystemExit(f"Output differs from the original record for {script.name}")
        lines += len(output.splitlines())
        size += len(output)
        print(f"{script.name} OK ({len(output)} bytes)", flush=True)
    print(f"{len(cases)} draft checks, {lines} lines, {size} bytes. GR_closed=false")


if __name__ == "__main__":
    main()
