"""Replay from the checkout only. The proof directory stays free of oleans."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FORMAL = ROOT / "03_FORMALIZATION"
COMMON = ROOT / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18"
SOURCES = (COMMON / "D0GRExecution.lean", ROOT / "02_REGISTRY/gr_assembly/GRFinish.lean",
           HERE.parent / "issuance/D0IssuedComparison.lean")
ORDER = ("D0Response", "D0Comparison", "D0Paired", "D0Application", "D0Measurement",
         "D0Scale", "D0Schedule", "D0Full", "D0Threshold", "D0Occurrence", "D0Holder", "D0Cross",
         "D0Rounding", "D0History", "D0Access", "D0AccessPrice", "D0AccessBound",
         "D0Origin", "D0Transfer", "D0Warning")
ALLOWED = {"Classical.choice", "propext", "Quot.sound"}


def declarations(path):
    """Each named theorem in these files is at the start of a line."""
    stack = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(("namespace ", "section ")):
            stack.append(tuple(line.split()[:2]))
        if line.startswith("end "):
            if stack.pop()[1] != line.split()[1]:
                raise RuntimeError(line)
        if line.startswith("theorem "):
            scope = [name for kind, name in stack if kind == "namespace"]
            yield ".".join(scope + [line.split()[1]])
    if stack:
        raise RuntimeError(f"unclosed scope in {path.name}")


def run_lean():
    env = os.environ.copy()
    def lean(*cmd):
        p = subprocess.run(cmd, cwd=FORMAL, env=env, text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT)
        if p.returncode:
            raise SystemExit(p.stdout)
        return p.stdout.strip()

    print(lean("lean", "--version"), flush=True)
    path = lean("lake", "env", "printenv", "LEAN_PATH").splitlines()[-1]
    local = tuple(HERE / (name+".lean") for name in ORDER)
    if set(local) != set(HERE.glob("*.lean")):
        raise SystemExit("proof file list changed")
    with TemporaryDirectory(prefix="d0-realization-") as tmp:
        env["LEAN_PATH"] = tmp + os.pathsep + path
        options = ("lean", "-j2", "--root="+tmp)
        for src in SOURCES + local:
            dest = Path(tmp) / src.name
            dest.write_bytes(src.read_bytes())
            strict = ("-DwarningAsError=true",) if src in local else ()
            lean(*options, *strict, "-o", str(dest.with_suffix(".olean")), str(dest))
            print("compiled", src.stem, flush=True)
        names = [name for module in local for name in declarations(module)]
        target = "D0.Response."
        for end in ("occurrence", "Schedule.conclusion_iff", "Schedule.image_iff",
                    "first_confirmation", "joint_or_single", "saving", "threshold",
                    "crossed_iff", "crossed_finish", "separate_not_crossed",
                    "rounded_plane", "bill_from_either", "measured_lower", "nonstationary",
                    "History.short", "History.retained", "History.full_price", "History.affected",
                    "History.paid_history", "History.same_launch",
                    "Access.Setup.can_iff", "Access.Setup.forced", "Access.recover_local",
                    "Access.orbit", "Access.locked", "Access.counter", "Access.finish_linked",
                    "Access.exact_capacity", "Access.attained", "Access.audit_eq",
                    "Access.ninth", "Access.survives", "Access.both_limits",
                    "Access.Origin.project", "Access.Origin.Word.components", "Access.Origin.price",
                    "Access.Origin.finish", "Access.Origin.survives_growth", "Access.Origin.raw_power",
                    "Access.Origin.fibre", "Access.Origin.transfer_iff", "Access.Origin.scaled",
                    "Access.Origin.finish_transfer", "Access.Origin.sharp",
                    "Access.Origin.warning_iff", "Access.Origin.finish_warning"):
            if target+end not in names:
                raise SystemExit("missing audit target "+end)
        audit = Path(tmp) / "Audit.lean"
        audit.write_text("import D0Warning\n" +
                         "".join("#print axioms "+n+"\n" for n in names), encoding="utf-8")
        result = lean(*options, "-DwarningAsError=true", str(audit))
        all_used = set()
        for name in names:
            match = re.search(r"^'"+re.escape(name)+
                              r"' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])$",
                              result, re.MULTILINE)
            if not match:
                raise SystemExit("missing axiom report for "+name+"\n"+result)
            used = {x.strip() for x in (match.group(1) or "").split(",") if x.strip()}
            if not used <= ALLOWED:
                raise SystemExit(f"{name} has unexpected axioms {used-ALLOWED}")
            all_used.update(used)
        print(f"{len(names)} named theorems, axioms {sorted(all_used)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--lean", action="store_true", help="only Lean modules and axioms")
    mode.add_argument("--python", action="store_true", help="only symbolic and finite checks")
    args = parser.parse_args()
    if not args.lean:
        for file in (HERE.parent / "issuance/check_issuance.py", HERE / "check_stencil.py",
                     HERE / "check_origin.py", HERE / "check_realization.py"):
            subprocess.run([sys.executable, "-B", "-W", "error", str(file)], cwd=ROOT, check=True)
    if not args.python:
        run_lean()


if __name__ == "__main__":
    main()
