"""Recover and compile the remaining Lean inputs of D0 pull request 402.

No checkout, installation, active source replacement or fallback to a live D0 cache.
The legacy comparison is intentionally a separate Lean invocation.
"""

import argparse
from collections import Counter
from hashlib import sha1, sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
BEFORE = "8b94198c8dfbdf5983ad0b350b058fb30bb68a54"
AUTHOR = "e9a3a87dd0ce46e74e4a41fcfad26e98e7e0fe39"
ANCHOR = "7ed8230095d06e965779ec0c5c59bbe2fddd746a"
REVIEW = "0f1c0a71f2d417c23bc44913bc1236f26e9df549"
PREFIX = "03_FORMALIZATION/"
INTAKES = "02_REGISTRY/research/sources/d0_proof_architecture_"
FIRST = INTAKES + "intake_2026_11_29/INPUTS.json"
SECOND = INTAKES + "compatible_intake_2026_12_05/manifest.json"
CERT = "02_REGISTRY/research/certificates/a4d_native_weighted_dirac_boundary.lean"
ALIAS = "D0.Research.NativeWeightedDiracBoundary"
TOOLS = ("lean-toolchain", "lake-manifest.json", "lakefile.lean")
MODULE = re.compile(r"D0(?:\.[A-Za-z0-9_]+)+")
IMPORT = re.compile(r"(?m)^[ \t]*(?:(?:private|meta|public)[ \t]+)*import[ \t]+(D0\.[^ \t\r\n]+)")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(repo, *args, data=None):
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repo), *args],
        input=data,
        stdout=subprocess.PIPE,
        check=True,
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1"),
    ).stdout


def unpack(raw, ids):
    result = {}
    stream = BytesIO(raw)
    for oid in ids:
        header = stream.readline()
        fields = header.split()
        require(
            header.endswith(b"\n") and len(fields) == 3 and fields[:2] == [oid.encode(), b"blob"],
            oid,
        )
        size = int(fields[-1])
        require(0 <= size <= len(raw), f"wrong object length {oid}")
        content = stream.read(size)
        require(len(content) == size and stream.read(1) == b"\n", f"short object {oid}")
        # Check the Git object identifier including its type and byte count.
        require(sha1(b"blob " + str(size).encode() + b"\0" + content).hexdigest() == oid, oid)
        result[oid] = content
    require(not stream.read(1), "unexpected trailing objects")
    return result


def collect(repo, oids):
    ordered = sorted(set(oids))
    require(all(re.fullmatch("[0-9a-f]{40}", s) for s in ordered), "invalid object name")
    raw = git(repo, "cat-file", "--batch", data="".join(s + "\n" for s in ordered).encode("ascii"))
    return unpack(raw, ordered)


def tree(repo, rev):
    out = {}
    data = git(repo, "ls-tree", "-rz", rev, "--", PREFIX, CERT, FIRST, SECOND)
    for entry in data.rstrip(b"\0").split(b"\0"):
        attr, path = entry.decode("utf-8").split("\t", 1)
        mode, kind, oid = attr.split()
        require(kind == "blob" and path not in out, path)
        out[path] = (mode, oid)
    return out


def path(mod):
    require(MODULE.fullmatch(mod), mod)
    return PREFIX + mod.replace(".", "/") + ".lean"


def check_intake(archive, review, first, second, added):
    require(first["source_head"] == second["source_head"] == AUTHOR, "source version")
    require(
        second["scientific_promotion"] is False and second["physical_GR_closed"] is False, "scope"
    )
    a, b, c = first["files"], second["included"], second["not_included"]
    require((len(a), len(b), len(c)) == (81, 38, 21), "intake sizes")
    require(
        {r["path"] for r in (*a, *b, *c)} == added and len(added) == 140, "incomplete partition"
    )
    for r in a:
        p = r["path"]
        require(archive[p] == review[p] == ("100644", r["git_blob"]), p)
    for r in (*b, *c):
        p = r["path"]
        require(
            path(r["module"]) == p and archive[p] == (r["source_mode"], r["source_git_blob"]), p
        )
    require(all(r["path"] not in review for r in c), "changed historical comparison")
    require(
        Counter(r["individual_build_status"] for r in c)
        == {"failed": 5, "skipped": 14, "passed": 2},
        "dispositions",
    )
    return {x["module"] for x in c}, [r["path"] for r in (*a, *b)]


def resolve(archive, blobs, mod):
    p = path(mod)
    mode, oid = archive[p]
    if mod == ALIAS:
        require(mode == "120000" and blobs[oid] == b"../../../" + CERT.encode(), "certificate link")
        mode, oid = archive[CERT]
    require(mode == "100644", p)
    return blobs[oid]


def closure(targets, archive, blobs):
    ordered = {}
    pending = set()

    def visit(m):
        require(m not in pending, "import cycle: " + m)
        if m in ordered:
            return
        pending.add(m)
        source = resolve(archive, blobs, m)
        for child in IMPORT.findall(source.decode("utf-8")):
            visit(child)
        pending.remove(m)
        ordered[m] = source

    for mod in sorted(targets):
        visit(mod)
    return ordered


def inputs(repo):
    revision = git(repo, "log", "-1", "--format=%T %P", ANCHOR).decode().split()
    require(
        AUTHOR in revision[2:]
        and revision[0] == git(repo, "rev-parse", revision[1] + "^{tree}").decode().strip(),
        "archive anchor",
    )
    git(repo, "merge-base", "--is-ancestor", ANCHOR, REVIEW)
    git(repo, "merge-base", "--is-ancestor", REVIEW, "HEAD")
    old, review = tree(repo, AUTHOR), tree(repo, REVIEW)
    added = set(
        git(
            repo,
            "diff",
            "--no-renames",
            "--name-only",
            "--diff-filter=A",
            "-z",
            BEFORE,
            AUTHOR,
            "--",
            PREFIX + "D0/",
        )
        .decode()
        .rstrip("\0")
        .split("\0")
    )
    docs = collect(repo, [review[p][1] for p in (FIRST, SECOND)])
    targets, active = check_intake(
        old, review, *(json.loads(docs[review[p][1]]) for p in (FIRST, SECOND)), added
    )
    support = PREFIX + "D0/Research/ProofArchitectureIntake.lean"
    blobs = collect(
        repo,
        [
            oid
            for p, (_, oid) in old.items()
            if p.startswith(PREFIX + "D0/") and p.endswith(".lean") or p == CERT
        ]
        + [review[support][1]]
        + [review[p][1] for p in active if old[p] != review[p]],
    )
    imports = blobs[review[support][1]].decode().splitlines()
    changed = [p for p in active if old[p] != review[p]]
    require(len(changed) == 2, "normalised files")
    for p in active:
        require("import " + p[len(PREFIX) : -5].replace("/", ".") in imports, p)
    for p in changed:
        a, b = blobs[old[p][1]], blobs[review[p][1]]
        require(a in (b + b"\n", b + b"\n\n") and b.endswith(b"\n"), p)
    require(old[CERT] != review[CERT], "expected two different historical certificate revisions")
    for f in TOOLS:
        require(old[PREFIX + f] == review[PREFIX + f], f)
    plan = closure(targets, old, blobs)
    different = [m for m in plan if m not in targets and old[path(m)] != review[path(m)]]
    require(len(plan) == 98 and len(different) == 17, "input graph")
    print(
        "140 additions: 119 integrated, 21 historical. Replay includes 77 dependencies, 17 with different versions."
    )
    return targets, plan


# The two role orders disagree only when B crosses C or D.
def check_signs():
    def sign(order, occupied, role):
        return (-1) ** sum(j in occupied for j in order[: order.index(role)])

    def phase(w):
        return (-1) ** (int("B" in w) * len(w.intersection("CD")))

    differences = []
    for i in range(16):
        w = {r for bit, r in enumerate("ABCD") if i & (1 << bit)}
        for role in set("ABCD") - w:
            j = sign("ABCD", w, role)
            k = sign("ACDB", w, role)
            require(j == phase(w) * k * phase(w | {role}), "creator sign")
            if j != k:
                differences.append((w, role, j, k))
    require(len(differences) == 12 and ({"C"}, "B", 1, -1) in differences, "sign witness")
    return len(differences)


NATIVE = "_private.D0.Geometry.ArchiveJuliaRaisingOperatorReadout.0.D0.Geometry.archiveCreatorPermSign._native.native_decide.ax_1_1"
REPORT = "b9379e6d671931bbee27b283df05096c9d34b84c512624215078b14919a993cb"
INSPECT = r"""open Lean Lean.Elab.Command

-- Audit the actual modules in the combined environment, including private theorems.
run_cmd do
  let target : List String := __TARGETS__
  let env ← getEnv
  let mut found : NameSet := {}
  for (n, ci) in env.constants do
    let some i := env.getModuleIdxFor? n | continue
    let fromModule := env.header.moduleNames[i]!
    if !target.contains fromModule.toString then continue
    found := found.insert fromModule
    if ci.isAxiom then
      unless n.toString == "__NATIVE__" do
        throwError "Unexpected axiom {n} in {fromModule}"
      IO.println s!"AXIOM\t{n}"
    if ci.isTheorem then
      let axioms ← collectAxioms n
      if axioms.contains `sorryAx then throwError "Admitted proof {n}"
      let deps := String.intercalate "," (axioms.toList.map toString)
      IO.println (String.intercalate "\t" ["THEOREM", toString fromModule, toString n, deps])
  for mod in target do
    unless found.contains mod.toName do throwError "Empty or missing module {mod}"
  IO.println "AUDIT_COMPLETE"
"""


def audit(targets, output):
    rows = []
    direct = []
    seen = set()
    finished = False
    for line in output.splitlines():
        if not line.strip():
            continue
        require(not finished, "records after completion")
        if line == "AUDIT_COMPLETE":
            finished = True
            continue
        if line.startswith("AXIOM\t"):
            direct.append(line.split("\t", 1)[1])
            continue
        kind, mod, name, deps = line.split("\t")
        require(kind == "THEOREM" and mod in targets and name not in seen, name)
        seen.add(name)
        require("sorryAx" not in deps, name)
        rows.append((mod, name, ",".join(sorted(deps.split(",")))))
    require(finished and direct == [NATIVE], "axioms or completion marker")
    require({m for m, _, _ in rows} == targets and len(rows) == 766, "theorem inventory")
    data = "".join("\t".join(row) + "\n" for row in sorted(rows)).encode()
    require(sha256(data).hexdigest() == REPORT, "different declarations or axiom dependencies")
    return data


def extract(dest, plan, targets):
    for mod, body in plan.items():
        filename = dest / path(mod)[len(PREFIX) :]
        filename.parent.mkdir(parents=True, exist_ok=True)
        with filename.open("xb") as out:
            out.write(body)
    script = "import Lean\n" + "".join("import " + m + "\n" for m in sorted(targets)) + "\n"
    script += INSPECT.replace("__TARGETS__", json.dumps(sorted(targets))).replace(
        "__NATIVE__", NATIVE
    )
    with (dest / "Inspect402.lean").open("xb") as out:
        out.write(script.encode())


def lean_env(repo, dest):
    formal = repo / PREFIX
    author = tree(repo, AUTHOR)
    for p in TOOLS:
        require(
            (formal / p).read_bytes() == git(repo, "cat-file", "blob", author[PREFIX + p][1]), p
        )
    packages = json.loads((formal / "lake-manifest.json").read_bytes())["packages"]
    libs = [str(dest)]
    for package in packages:
        pkg = formal / ".lake" / "packages" / package["name"]
        require(git(pkg, "rev-parse", "HEAD").decode().strip() == package["rev"], package["name"])
        lib = pkg / ".lake" / "build" / "lib" / "lean"
        require(not (lib / "D0").exists() and not (lib / "D0.olean").exists(), str(lib))
        libs.append(str(lib))
    env = dict(os.environ, LEAN_PATH=os.pathsep.join(libs), LEAN_NUM_THREADS="1")
    version = subprocess.check_output(["lean", "--version"], cwd=formal, env=env, text=True)
    require("version 4.30.0," in version, version)
    return env


def build(repo, dest, plan, targets):
    env = lean_env(repo, dest)
    args = ["lean", "-j1", "-R", str(dest)]
    for i, mod in enumerate(plan, 1):
        src = dest / path(mod)[len(PREFIX) :]
        obj = src.with_suffix(".olean")
        print(f"{i}/{len(plan)} {mod}", flush=True)
        subprocess.run([*args, "-o", str(obj), str(src)], cwd=repo / PREFIX, env=env, check=True)
        require(obj.is_file(), str(obj))
    output = subprocess.check_output(
        [*args, str(dest / "Inspect402.lean")], cwd=repo / PREFIX, env=env, text=True
    )
    data = audit(targets, output)
    with (dest / "theorems.tsv").open("xb") as out:
        out.write(data)
    print("766 theorem declarations including generated lemmas. 105 use native_decide. No sorryAx.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument(
        "--export", type=Path, help="retain sources and any build results in a new directory"
    )
    parser.add_argument(
        "--lean", action="store_true", help="compile and audit using preinstalled dependencies"
    )
    args = parser.parse_args()
    repo = args.repo.resolve()
    targets, plan = inputs(repo)
    print(f"Creator signs: {check_signs()} differences in 32 allowed insertions.")
    if args.export:
        dest = args.export.absolute()
        dest.mkdir()
        extract(dest, plan, targets)
        if args.lean:
            build(repo, dest, plan, targets)
    elif args.lean:
        with tempfile.TemporaryDirectory(prefix="lean-402-") as folder:
            dest = Path(folder).resolve()
            extract(dest, plan, targets)
            build(repo, dest, plan, targets)


if __name__ == "__main__":
    main()
