"""Rebuild only the proof slice used by the M1 argument. No repository files are written."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PIN = "48cd60ffbfd11c680928a394749c80b2fd14a6d3"
LIST_HASH = "c121a9a35c5f6473ca25e82f08c9d1abf0611f1f043acba9d912bcbb1cbba1c3"
OUTPUTS = {
    "golden.json": "200710fea5aa7582fe863645a1e70e34ac4f25139c30f2f7a984999aef5ad977",
    "golden-lean.txt": "c57581e5f1ac34e083bc6b0f3255ef2197fd9fd28d04f1414c6309100dcb6a6e",
    "resolution.json": "5d23f3a6ff971b4f26aea05ccf6685acc77941a374a0b72034ba076dc7f34b3e",
    "resolution-lean.txt": "6d363a31a20dff8da290bf9c3993afa49883a211fefd2861366f9525c85a09ad",
    "phi.json": "2b01aca73c19085ffbfd712e0f6274e78279d49283f8aa2083af164f6175cb31",
    "repeat.json": "b1f6e0499d236f8b7858a9c3856b56dcc4e1d84c1a9cd760f5b9bcded4075911",
    "phi-lean.txt": "eba0b72bd32107f658a0e5b68348232e2fb897040b6a451bec2cbb4a23277c95",
    "constant.json": "33e2a658f845e6670c575f7e82e3815997538049b2d198b8a8312e49583e6469",
    "responses.json": "7b3d8d35fc89fd58e3e43a5daa400bf2fa3fbf130820bdd8d6a6125b964a4c39",
    "lean.txt": "4991320d99d7b21b302e3627dfcc2ac38d566d77c17bdbd2d5ca9b7f5e431a1b",
    "relays.json": "266187ebc603b0967231ade25904b4fd2a58eb5d597faf43952059692eab95fc",
    "frames.json": "65d64360bbc6abb71793f2ee4e5d8f6d02b13e06e7ca32cae4c8c525e66c2c2d",
    "limits.json": "b76264a1aaca5bc6d6873d2e278b22e795ea5ec6271993e436bed8f42e6fb08c",
    "clock.json": "78a380d65a89590a030058fd373bdf135682c930081f6d6fec6e46475cf32cac",
    "accepted-family.json": "edc82a8edabd165107b7f46428e95c9bc2cf56e3b67259b2cb467b6121d09047",
}
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
ORDER = ["D0M1Device", "D0M1Price", "D0M1Independence", "D0M1Controls", "D0M1Detector",
         "D0Necessary", "D0Endpoint", "D0Resolution", "D0History", "D0RawLimit",
         "D0FromContacts", "D0NoSector", "D0OldDelivery", "D0FirstReturn", "D0Origin",
         "D0Switches", "D0PaidPanel", "D0PhysicalLimit", "D0TwoSided", "D0OpenClock",
         "D0InvariantPair", "D0Constant",
         "D0PhiAddress", "D0PhiCut", "D0PhiRate", "D0PhiFlow",
         "D0PhiMinimum", "D0PhiLimit", "D0PhiLayout", "D0PhiReach",
         "D0PhiNames", "D0PhiNatural", "D0PhiJoint", "D0PhiOpen",
         "D0PhiRelay", "D0PhiWitness", "D0PhiReceipt", "D0PhiBalance",
         "D0PhiRepeat", "D0PhiOrder", "D0PhiSwap", "D0PhiAssay",
         "D0PhiAgreement", "D0PhiToggle", "D0PhiRobust", "D0PhiThreshold",
         "D0PhiScalar", "D0PhiQuestion",
         "D0PhiSingle", "D0PhiSignal", "D0PhiMemory", "D0PhiTransport",
         "D0PhiPrice", "D0PhiExtension", "D0PhiDecision", "D0PhiDigits",
         "D0PhiMeter", "D0PhiBill", "D0PhiGrowing", "D0PhiAperture",
         "D0PhiVerdict", "D0PhiSector", "D0PhiCriterion",
         "D0PhiInterval", "D0PhiQuantize", "D0PhiGoldenBill",
         "D0PhiGoldenClock", "D0PhiGoldenVerdict", "D0PhiReceiptOnly", "D0M1Audit"]


def ensure(ok, msg):
    if not ok:
        raise SystemExit(msg)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def run(argv, cwd=None, env=None):
    output = subprocess.run(list(map(str, argv)), cwd=cwd, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if output.returncode:
        sys.stderr.write(output.stdout)
        raise SystemExit(f"Failed ({output.returncode}) {argv[0]}")
    return output.stdout


def calculations(root):
    return [
        ("check_clock.py","clock.json",[]), ("check_limits.py","limits.json",["--repo",root]),
        ("check_frames.py","frames.json",["--repo",root]), ("check_relays.py","relays.json",[]),
        ("check_constant.py","constant.json",["--repo",root]),
        ("check_phi.py","phi.json",["--repo",root]),
        ("check_repeat.py","repeat.json",["--repo",root]),
        ("check_resolution.py","resolution.json",[]),
        ("check_golden_price.py","golden.json",[])
    ]


def coverage(root):
    cases = calculations(root)
    programs = ["check_wave.py", *(row[0] for row in cases)]
    reports = ["responses.json", *(row[1] for row in cases)]
    expected = {name for name in OUTPUTS if name.endswith(".json")} - {"accepted-family.json"}
    ensure(len(programs) == len(set(programs)) and
           set(programs) == {path.name for path in HERE.glob("check_*.py")},
           "Mismatch between archive and calculation list")
    ensure(len(reports) == len(set(reports)) and set(reports) == expected,
           "Missing or repeated calculation report")


def inputs(root):
    coverage(root)
    manifest = HERE / "SOURCES.sha256"
    ensure(digest(manifest) == LIST_HASH, "Changed list of upstream inputs")
    files = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        fingerprint, name = line.split("  ", 1)
        path = root / name
        ensure(path.is_file() and digest(path) == fingerprint,
               f"Expected {name} at {PIN}")
        files.append(name)
    ensure(len(files) == len(set(files)), "Duplicate input")
    for name, checksum in OUTPUTS.items():
        ensure(digest(HERE/"checks"/name) == checksum, "Changed archived result "+name)
    accepted = json.loads((HERE/"checks/accepted-family.json").read_text(encoding="utf-8"))
    ensure(accepted["stop"] and accepted["quantifier"] == "one admitted family" and
           accepted["lean"]["remaining_inputs"] == ["Limits","Admission","Work"] and
           not accepted["scientific_promotion"], "Upstream scope changed")
    print(f"Verified {len(files)} original files at {PIN}", flush=True)
    return files


def check_result(root, tmp):
    dest = tmp / "calculation.json"
    text = run([sys.executable,"-B",HERE/"check_wave.py","--repo",root,"--out",dest])
    previous = HERE/"checks/responses.json"
    ensure(dest.read_bytes() == previous.read_bytes(),
           "Exact geometry or integer counts changed")
    print(text, end="", flush=True)
    for program, output, flags in calculations(root):
        data = run([sys.executable,"-B",HERE/program,*flags])
        ensure(data == (HERE/"checks"/output).read_text(encoding="utf-8"),
               "Unexpected result in "+program)
        print("Verified", output, flush=True)


def check_mathlib(project, root):
    package = project/".lake/packages/mathlib"
    ensure((package/".lake/build/lib/lean").is_dir(),
           "Supply --lake with a built 03_FORMALIZATION directory at the pinned Mathlib revision")
    for f in ("lake-manifest.json","lean-toolchain","lakefile.lean"):
        ensure(digest(project/f) == digest(root/"03_FORMALIZATION"/f), "Wrong Lean setup "+f)
    manifest = json.loads((project/"lake-manifest.json").read_text(encoding="utf-8"))
    expected = next(row["rev"] for row in manifest["packages"] if row["name"]=="mathlib")
    ensure(run(["git","rev-parse","HEAD"],cwd=package).strip() == expected,
           "Wrong Mathlib revision")
    version = run(["lean","--version"],cwd=project).strip()
    print(version,flush=True)
    print("Mathlib", expected,flush=True)
    search = run(["lake","env","printenv","LEAN_PATH"],cwd=project).strip().split(os.pathsep)
    deps = [str((project/path).resolve()) for path in search if path and
            (project/path).resolve() != (project/".lake/build/lib/lean").resolve()]
    ensure(not any((Path(path)/"D0").exists() for path in deps),
           "Unexpected D0 cache in dependency search path")
    return deps


def audit(report):
    code = (HERE/"lean/D0M1Audit.lean").read_text(encoding="utf-8")
    requested = re.findall(r"^#print axioms (\S+)$", code, re.M)
    names = re.findall(r"^'([^']+)' (?:depends on axioms|does not depend on any axioms)", report, re.M)
    ensure(requested and len(requested)==len(set(requested)), "Empty or duplicated audit list")
    ensure(names == requested, f"Audit list differs ({len(requested)} expected, {len(names)} found)")
    groups = re.findall(r"depends on axioms:\s*\[([^\]]*)\]", report)
    ensure(len(groups)==report.count("depends on axioms:"), "Unparsed axiom group")
    used = {name.strip() for group in groups for name in group.split(",") if name.strip()}
    ensure(used <= ALLOWED, "Unexpected axioms "+str(sorted(used-ALLOWED)))
    ensure("sorryAx" not in report and "native_decide" not in report, "Untrusted dependency")
    declared = set()
    for module in ORDER[:-1]:
        text = (HERE/"lean"/(module+".lean")).read_text(encoding="utf-8")
        ns = re.search(r"^namespace (\S+)",text,re.M).group(1)
        declared.update(ns+"."+x for x in re.findall(r"^(?:@\[simp\] )?theorem (\w+)",text,re.M))
        ensure(not re.search(r"\b(sorry|admit|native_decide|axiom|unsafe)\b",text),
               "Check for unsupported proof mechanisms in "+module)
    ensure(declared.issubset(set(names)), "Missing axiom report "+str(declared-set(names)))
    print("Axiom reports",len(names),"/ new theorems",len(declared),"/ dependencies",
          ", ".join(sorted(used)),flush=True)


def check_lean(root, project, files, tmp):
    deps = check_mathlib(project,root)
    src = tmp/"lean"
    src.mkdir()
    env = dict(os.environ, LEAN_PATH=os.pathsep.join([str(src)]+deps))
    originals = [root/f for f in files if f.startswith("03_FORMALIZATION/D0/") and f.endswith(".lean")]
    common = [next(root/f for f in files if f.endswith("/"+m+".lean"))
              for m in ("D0GRExecution","GRFinish")]
    items = []
    for file in originals+common:
        dest = src/(file.relative_to(root/"03_FORMALIZATION") if file in originals else Path(file.name))
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(file,dest)
        items.append(dest)
    ensure(len(ORDER) == len(set(ORDER)) and set(ORDER) == {f.stem for f in (HERE/"lean").glob("*.lean")},
           "Mismatch between archive and Lean build order")
    known = set()
    for m in ORDER:
        path=src/(m+".lean")
        shutil.copyfile(HERE/"lean"/path.name,path)
        required = set(re.findall(r"^import (\w+)$",path.read_text(encoding="utf-8"),re.M))
        missing = required.intersection(ORDER) - known
        ensure(not missing, f"Compile {sorted(missing)} before {m}")
        known.add(m)
        items.append(path)
    print("Starting with an empty D0 module directory",flush=True)
    for num,path in enumerate(items,1):
        args = ["lean","--root="+str(src)]
        if path.stem in ORDER:
            args.append("-DwarningAsError=true")
        if path.stem!="D0M1Audit":
            args.extend(["-o",path.with_suffix(".olean")])
        args.append(path)
        result=run(args,cwd=project,env=env)
        print(f"{num}/{len(items)} {path.stem}",flush=True)
        if path.stem=="D0M1Audit":
            audit(result)
            baseline = (HERE/"checks/lean.txt").read_text(encoding="utf-8")
            supplement = (HERE/"checks/phi-lean.txt").read_text(encoding="utf-8")
            additional = (HERE/"checks/resolution-lean.txt").read_text(encoding="utf-8")
            direct = (HERE/"checks/golden-lean.txt").read_text(encoding="utf-8")
            ensure(result==baseline+supplement+additional+direct,
                   "The theorem types or printed axiom dependencies changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    auto = HERE/"repo" if (HERE/"repo").is_dir() else HERE.parents[1]
    parser.add_argument("--repo",type=Path,default=auto)
    parser.add_argument("--lake",type=Path,help="Prebuilt Lean project with the pinned Mathlib")
    options=parser.add_mutually_exclusive_group()
    options.add_argument("--lean-only",action="store_true")
    options.add_argument("--python-only",action="store_true")
    options.add_argument("--inputs-only",action="store_true")
    opt=parser.parse_args()
    root=opt.repo.resolve()
    files=inputs(root)
    if opt.inputs_only:
        return
    with tempfile.TemporaryDirectory(prefix="d0-m1-replay-") as temp:
        tmp=Path(temp).resolve()
        if not opt.lean_only:
            check_result(root,tmp)
        if not opt.python_only:
            project=(opt.lake or root/"03_FORMALIZATION").resolve()
            check_lean(root,project,files,tmp)
    print("Verified the selected scope. No change to the A-D or public status.",flush=True)


if __name__=="__main__":
    main()
