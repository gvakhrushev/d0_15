"""Rebuild the consumer against GRFinish and check all new theorem dependencies.

Run from a checkout with the repository's Lean toolchain and Python dependencies.
The archive can be built with a fresh Lean output directory. D0/Mathlib caches
are read through Lake. The original supplied files in Downloads are not needed.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FORMAL = ROOT / "03_FORMALIZATION"
ASSEMBLY = ROOT / "02_REGISTRY/gr_assembly/GRFinish.lean"
SELECTION = ROOT / "90_ARCHIVE/d0_paid_existence_2026_12_21/Selection.lean"
CLOCK = ROOT / ("02_REGISTRY/research/sources/d0_gr_2026-11-18/"
                "followups/2026-12-18/D0GRExecution.lean")
ALLOW = {"propext", "Classical.choice", "Quot.sound"}
MODULES = ("Fresh Switches Receipt Collisions Precision Work Ranks Probe Sorted "
           "Sparse Recurrence Joint Presence OneReturn Criterion TwoPorts Rays "
           "Packets Minimax Relay Chain Retained Orientation Intervals Harmonic "
           "Calibration Rates Menus Fold Detector Schedule Pricing TwoSided Uniform "
           "Recheck Carry Kept Five Delayed Visibility "
           "Volume Batch Register Tag Bundles Balance Ledger Reissue "
           "Common Names Cylinder Aperture Projection Pair Ancestry History "
           "Halt Ladder Delivery Positive LongRead "
           "TailEvent Sheet Repeat ReturnName JointAnswer TailTrials Strain WeakRows "
           "Agreement Symmetric Replacement Reproduce OneTrial TrialFinish "
           "Ports Endpoint Decoder Flag Signal Merged SignalFinish Projected "
           "SignedPairs ReceiptLimit LocalMean MeanFinish "
           "Guess Cascade Borrow OneMore BorrowFinish Permitted Reversible "
           "TwoOrders MixedCard WordReading WordFinish "
           "PairAverage TwoSweeps Walsh Exposure Survival SweepFinish "
           "Filling Reserve RareFinish Cofinal "
           "Diameter Channels Rebind Unseen CutFinish Coherence Clearance "
           "CommonCode Orbit ReturnCost CodedBill OneCode Socket "
           "Toll IntegerFees FirstMoment FeesAtWork TailPower Unstable PowerTransfer "
           "Join WireBill NamedLink Anchor DirectFee OrderBill OrderCost SingleBranch CopyMean "
           "Flow PastFlow LogFlow PathCharge HistoryFlow PairedFlow Interfere "
           "PointerFlow Allot CreditFlow ClockFlow GoldenFlow WorkFlow "
           "DetailFlow ExchangeFlow TowerFlow CheckFlow "
           "TailTransfer Pivotal Vital RestoreOld Windows Detection TagBit WindowFinish "
           "Columns ColumnFinish NewLight Quiet AnyRecord QuietFinish "
           "LocalCode Behind ExtraName AtTheCut OldAction Bright OneRoot Affinity CoarseRead "
           "Dated BorrowedPair OneDate DatedFinish "
           "PrivateLine PrivateReader PublicOrigin PrivateDates SharedVerdict BlindFlag "
           "ControlQuestion TwoOutputs Blackwell Frequencies "
           "EarlierRecord EarlierPrice EarlierUse "
           "SignReference GoldenSigns SwitchSign SignedOrigin OriginFrame SignedBill SignPorts LocalTransfer "
           "RoleOrder OldOrder SameSwitch RolePorts OrderApplication "
           "SingleCall RowLoss ShiftOrder FourUses Contrast RankWeights MeasuredRank "
           "RankCapacity RankBound RankUse BlindWeight "
           "LocalMark ReadBack MarkedTurn AddressCheck SpareAnswer MarkUse "
           "BornBit BornLimit TwoColumns BornUse Peak OneScore PairedRead PrefixShift "
           "ScoreBill Carried ScoredStage ScoredLimit").split()


def run(*args, cwd=ROOT, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            text=True, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(f"{args} failed with {result.returncode}\n{result.stdout}")
    return result.stdout


def theorems(source):
    # The archive uses namespaces and one anonymous noncomputable section.
    stack = []
    for line in source.read_text().splitlines():
        if line.startswith("namespace "):
            stack.append(line.split()[1])
        elif line.startswith("end "):
            if line.split()[1] != stack.pop():
                raise ValueError(f"Unexpected namespace in {source}")
        elif line.startswith(("theorem ", "lemma ")):
            yield ".".join(stack + [line.split()[1]])
    if stack:
        raise ValueError(f"Open namespace in {source}")


def audit(build, env):
    names = [item for m in MODULES for item in theorems(HERE / f"{m}.lean")]
    if not names or len(set(names)) != len(names):
        raise ValueError("Empty or repeated declarations")
    report = build / "Dependencies.lean"
    report.write_text("".join(f"import {m}\n" for m in MODULES) +
                      "".join(f"#print axioms {name}\n" for name in names))
    out = run("lean", "-j2", "-DwarningAsError=true", str(report), env=env, cwd=FORMAL)
    got, axioms = set(), set()
    for name, words in re.findall(
            r"'([^']+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",
            out):
        got.add(name)
        axioms.update(s.strip() for s in words.split(",") if s.strip())
    if got != set(names) or not axioms <= ALLOW:
        raise ValueError(f"Review dependencies\n{out}")
    print(f"{len(got)} theorems, axioms {sorted(axioms)}")


def lean(build, reuse):
    if not reuse:
        for module in ("D0.Foundation.VerifiabilityNecessity",
                       "D0.Representation.OrientationZoneDescentNoGo"):
            run(sys.executable, "-B", "tools/lean_task_build.py", "narrow", module)
    path = run("lake", "env", "printenv", "LEAN_PATH", cwd=FORMAL).strip().splitlines()[-1]
    env = dict(os.environ, LEAN_PATH=str(build) + os.pathsep + path)
    sources = [HERE / f"{m}.lean" for m in MODULES]
    if set(sources) != set(HERE.glob("*.lean")):
        raise ValueError("The replay must include every local Lean module")
    if not reuse:
        for src in [CLOCK, ASSEMBLY, SELECTION, *sources]:
            options = ["-DwarningAsError=true"] if src in sources else []
            print(f"Compiling {src.name}", flush=True)
            run("lean", "-j2", *options, "-R", str(src.parent),
                "-o", str(build / (src.stem + ".olean")), str(src), env=env, cwd=FORMAL)
    audit(build, env)


def checks():
    for check in ("charges.py", "delay.py", "observer.py", "volume.py", "history.py",
                  "tail.py", "currents.py", "periodic.py", "waves.py", "agreement.py", "flags.py",
                  "means.py", "memory.py", "sweep.py", "cuts.py", "old_zero.py",
                  "wire_cycle.py", "raw_fee.py", "joined.py", "flow.py", "pivotal.py"):
        value = json.loads(run(sys.executable, "-B", "-W", "error", str(HERE / check)))
        print(check, json.dumps(value, sort_keys=True))
    raw = run(sys.executable, "-B", "-W", "error", str(HERE / "check_access.py"))
    data = json.loads(raw)
    print(json.dumps({key: value for key, value in data.items() if key != "signed"},
                     sort_keys=True, ensure_ascii=False))
    print(f"{len(data['signed'])} profiles with both sides of all 74 rows")
    other = json.loads(run(sys.executable, "-B", "-W", "error", str(HERE / "series.py")))
    print(json.dumps({key: val for key, val in other.items() if key != "centres"}))
    for row in other["centres"]:
        if row["k"] == 12:
            print(row["profile"], row["peak"], row["legible"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    pick = parser.add_mutually_exclusive_group()
    pick.add_argument("--audit-built", type=Path,
                      help="only audit already compiled modules in this directory")
    pick.add_argument("--lean-only", action="store_true")
    pick.add_argument("--checks-only", action="store_true")
    options = parser.parse_args()
    if options.audit_built:
        lean(options.audit_built.resolve(), True)
        return
    if not options.lean_only:
        checks()
    if not options.checks_only:
        with tempfile.TemporaryDirectory(prefix="d0-independent-") as path:
            lean(Path(path), False)


if __name__ == "__main__":
    main()
