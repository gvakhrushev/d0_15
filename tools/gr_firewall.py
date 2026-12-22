"""Scope control for the single native D0 -> GR argument on PR 334.

The assumption list belongs to the statement of the theorem in the existing
consumer. Its deletion is a claim requiring review, never an acceptance.
No result registry, task state or inferred mathematical truth is written here.
"""
from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = "02_REGISTRY/research/"
ARGUMENT = RESEARCH + "D0_GR_CLOSURE_CONTRACT_RU.md"
SOURCES = RESEARCH + "sources/d0_gr_2026-11-18/"
RUN = SOURCES + "followups/2026-12-18/check_gr_execution.py"
LEAN = SOURCES + "followups/2026-12-18/D0GRExecution.lean"
INTAKE = "02_REGISTRY/gr_assembly/applications.json"
TASK = "EXP-A4D-JOINT-RESPONSE-DECOUPLING-MICROSTRUCTURE"
BEFORE = "c729c9df84a9987ed86a9385814fedc6b6ba89ed"
HEADING = "### Что требуется вывести из D0"
PROOF = "### Сквозной вывод"
BRANCH = "exp/a4d-joint-response-continuation-2026-10-16"


def git_bytes(root, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        env=dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1"),
    )


def git(root, *args):
    return git_bytes(root, *args).decode("utf-8")


def revision(root, name):
    return git(root, "rev-parse", "--verify", "--end-of-options", name + "^{commit}").strip()


def parts(text):
    lines = text.splitlines()
    if lines.count(HEADING) != 1 or lines.count(PROOF) != 1:
        raise ValueError("firewall: missing or ambiguous statement of the full argument")
    start, end = lines.index(HEADING), lines.index(PROOF)
    rows = tuple(s.strip() for s in lines[start + 1:end] if s.strip())
    proof = "\n".join(lines[end + 1:])
    if start >= end or any(not s.startswith("- ") for s in rows) or len(rows) != len(set(rows)):
        raise ValueError("firewall: preserve the ordered hypotheses of the full theorem")
    required = (Path(RUN).name, Path(LEAN).name, r"\tag{Ск16}", r"\tag{Ск17}")
    if any(x not in proof for x in required):
        raise ValueError("firewall: missing end-to-end proof or replay")
    return rows, proof.strip()


def science(paths):
    return {p for p in paths if p.startswith((
        RESEARCH, "01_BOOKS/", "03_FORMALIZATION/D0/", "04_CERTIFICATES/",
        "05_EXPERIMENTS/", "02_REGISTRY/gr_assembly/sources/",
    )) or Path(p).name.startswith("D0_GR_") or p == "00_WORK/tasks/" + TASK + ".md"}


def python_checks(code):
    """Compare the reachable verification, ignoring unused helpers and printing."""
    try:
        module = ast.parse(code)
    except SyntaxError as exc:
        raise ValueError("firewall STOP: invalid end-to-end calculation") from exc
    functions = {f.name: f for f in module.body if isinstance(f, ast.FunctionDef)}
    # A standard entry point is essential in the existing combined replay.
    entry = ast.dump(ast.parse("__name__ == '__main__'", mode="eval").body)
    if "main" not in functions or not any(
            isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "main"
            for item in module.body if isinstance(item, ast.If) and ast.dump(item.test) == entry
            for node in item.body if isinstance(node, ast.Expr) for node in (node.value,)):
        return set()
    pending, seen, checks = ["main"], set(), set()
    def record(args):
        # A constant truth value or an immediate reflexive equality cannot
        # witness the effect of changing a physical input.
        if not any(isinstance(node, ast.Name) for arg in args for node in ast.walk(arg)):
            return
        if (len(args) == 1 and isinstance(args[0], ast.Compare) and len(args[0].ops) == 1
                and ast.dump(args[0].left) == ast.dump(args[0].comparators[0])):
            return
        key = tuple(ast.dump(arg) for arg in args)
        if len(key) == 1 or key[0] != key[1]:
            checks.add(key)
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        for node in ast.walk(functions[name]):
            if isinstance(node, ast.Assert):
                record([node.test])
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                call = node.func.id
                if call in functions:
                    pending.append(call)
                if call in ("need", "close") and node.args:
                    # Ignore descriptions. Deleting an assertion is not a new check.
                    record(node.args[:1 if call == "need" else 2])
    return checks


def lean_checks(code):
    # Conservative detection only. The separate Lean replay checks the statement.
    text = re.sub(r"--[^\n]*|/-[\s\S]*?-/", "", code)
    return {re.sub(r"\s+", " ", statement).strip() for statement in
            re.findall(r"(?ms)^\s*(?:theorem|lemma)\s+[^\s:({]+\s*(.+?)\s*:=\s*by\b", text)
            if not re.search(r":\s*True\s*$", statement)}


def changed_check(before, after, path):
    if not after.strip():
        return False
    checks = python_checks if path == RUN else lean_checks
    if Path(path).name == "GRFinish.lean":
        # A direct application need not use tactic syntax. The pinned Lean
        # consumer verifies its actual type and elaborated dependencies.
        def checks(text):
            code = re.sub(r"--[^\n]*|/-[\s\S]*?-/", "", text)
            return {re.sub(r"\s+", " ", statement).strip() for statement in
                    re.findall(r"(?ms)^\s*(?:theorem|lemma)\s+[^\s:({]+\s*(.+?)\s*:=", code)}
    return bool(checks(after) - checks(before))


def assess(paths, old, new, *, initial=False, reviewed=(), proposed=False, typed_replay=False):
    """old/new are Git blob readers. Check a single research delta, never a PASS count."""
    touched = science(paths)
    if not touched:
        return {"decision": "outside", "scientific_promotion": False}
    if ARGUMENT not in touched:
        raise ValueError("firewall STOP: isolated result, no change to " + ARGUMENT)
    current, proof = parts(new(ARGUMENT))
    result = dict(remaining=list(current), scientific_promotion=False)
    if initial:
        if (not current or not {RUN, LEAN} <= touched or HEADING in old(ARGUMENT)
                or not python_checks(new(RUN)) or not lean_checks(new(LEAN))):
            raise ValueError("firewall STOP: incomplete or repeated initial composition")
        decision = "prototype"
    else:
        previous, prior = parts(old(ARGUMENT))
        if proof == prior or not set(proof.splitlines()) - set(prior.splitlines()) - {
                "> " + row[2:] for row in previous} - {""}:
            raise ValueError("firewall STOP: changed labels without changing the proof")
        if reviewed:
            decision = "reviewed route change"
            result["evidence"] = sorted(reviewed)
        elif proposed and not previous and not current:
            # After the Markdown list empties, the assembly can still retain
            # physical hypotheses. The caller checked their identity and delta.
            decision = "proposed substitution"
        else:
            removed = len(previous) - len(current)
            if removed <= 0 or previous[removed:] != current:
                raise ValueError("firewall STOP: same physical inputs, renamed input or skipped first premise")
            if any(("> " + row[2:]) not in proof.splitlines() for row in previous[:removed]):
                raise ValueError("firewall STOP: carry the exact removed premise into the proof as a quotation")
            decision = "proposed substitution"
            result["claimed_substitutions"] = list(previous[:removed])
    # One argument, not a succession of independently labelled reports.
    additions = sorted(p for p in touched - {ARGUMENT, RUN, LEAN}
                       if not old(p) and new(p))
    if additions:
        raise ValueError("firewall STOP: detached research additions: " + ", ".join(additions))
    if (RUN in touched and not python_checks(new(RUN))) or (LEAN in touched and not lean_checks(new(LEAN))):
        raise ValueError("firewall STOP: lost end-to-end replay")
    if not typed_replay and not any(path in touched and changed_check(old(path), new(path), path)
                                    for path in (RUN, LEAN)):
        raise ValueError("firewall STOP: unchanged end-to-end check")
    return dict(result, decision=decision)


def reviewed_changes(model, before, after):
    """Use only independently pinned receipts already validated by gr_assembly."""
    owner = model["contract"]["task_bindings"].get(TASK)
    if not owner:
        return []
    out = []
    for table in ("applications", "attempts"):
        prior = {x["id"]: x for x in before[table]}
        for entry in after[table]:
            row = model[table].get(entry["id"])
            if (not row or not row.get("_accepted") or entry == prior.get(entry["id"])
                    or entry != {k: v for k, v in row.items() if not k.startswith("_")}):
                continue
            if table == "applications":
                if (row["obligation"] != owner["slot"]
                        or model["results"][row["result"]]["interface"] != owner["interface"]):
                    continue
            elif (row["interface"], row["work_key"]) != (owner["interface"], owner["work_key"]):
                continue
            out.append(entry["id"])
    return out


def main_ref(root):
    return next((ref for ref in ("refs/remotes/origin/main", "refs/heads/main")
                 if not subprocess.run(["git", "-C", str(root), "show-ref", "--verify", "--quiet", ref],
                                       check=False).returncode), None)


def in_main(root, rev, main):
    return main and not subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), "merge-base", "--is-ancestor", rev, main],
        check=False).returncode


def automatic_main_merge(root, base):
    """A staged merge has no parents yet. Trust only Git's exact conflict-free result."""
    pending = root / git(root, "rev-parse", "--git-path", "MERGE_HEAD").strip()
    if not pending.is_file() or base != revision(root, "HEAD"):
        return False
    sides = pending.read_text(encoding="ascii").splitlines()
    if len(sides) != 1 or not in_main(root, sides[0], main_ref(root)):
        return False
    try:
        tree = git(root, "merge-tree", "--write-tree", base, sides[0]).strip()
        return tree == git(root, "write-tree").strip()
    except subprocess.CalledProcessError:
        # Conflict or older Git. Keep the full check.
        return False


class GitTree:
    """Read the exact commit or index, including copies of pinned evidence."""
    def __init__(self, root, rev):
        self.root, self.rev, self.tree = root, rev, None

    def __contains__(self, path):
        if self.tree is None:
            args = ("ls-tree", "-rz", "--name-only", self.rev) if self.rev else ("ls-files", "-z")
            self.tree = set(git(self.root, *args, "--").split("\0"))
        return path in self.tree

    def blob(self, path):
        return git_bytes(self.root, "cat-file", "blob", self.rev + ":" + path) if path in self else b""

    def __call__(self, path):
        return self.blob(path).decode("utf-8")


def compare(model, base, ref=None, *, cached=False, paths=None, historical=False):
    root = model["root"]
    base = revision(root, base)
    dest = "" if cached else revision(root, ref or "HEAD")
    if paths is None:
        revs = ("--cached", base) if cached else (base, dest)
        paths = set(git(root, "diff", "--no-renames", "--name-only", "-z", *revs, "--").split("\0")) - {""}
        # Already reviewed on main. As in check_line, always inspect the
        # complete argument and both replays, even on a clean merge.
        if cached and not paths.intersection((ARGUMENT, RUN, LEAN)) and automatic_main_merge(root, base):
            paths = set()

    old, new = GitTree(root, base), GitTree(root, dest)
    import gr_finish
    if (not historical and "contract" in model) or (historical and old(gr_finish.POLICY)):
        strict = historical or (cached and git(root, "branch", "--show-current").strip() == BRANCH)
        return gr_finish.checkpoint(root, paths, old, new, strict=strict)
    reviewed = ()
    if INTAKE in paths and ARGUMENT in paths and base != BEFORE:
        reviewed = reviewed_changes(model, json.loads(old(INTAKE)), json.loads(new(INTAKE)))
    return assess(paths, old, new, initial=base == BEFORE, reviewed=reviewed)


def check_line(model, head, main=None):
    """Check each PR checkpoint. A good early delta cannot redeem later detours."""
    root = model["root"]
    head = revision(root, head)
    if "contract" in model and head != revision(root, "HEAD"):
        # A remote line can have newer accepted exclusions than our checkout.
        from gr_assembly import load
        model = load(root, read=GitTree(root, head))
    lines = git(root, "rev-list", "--first-parent", "--parents", "--reverse",
                BEFORE + ".." + head).splitlines()
    if not lines or lines[0].split()[1:2] != [BEFORE]:
        raise ValueError("firewall STOP: cannot trace PR 334 to its pre-prototype parent")
    last = None
    main = main or main_ref(root)
    for line in lines:
        child, parent, *merges = line.split()
        if merges and all(in_main(root, rev, main) for rev in merges):
            # Main is separately reviewed. Include conflict resolutions and actual MVP changes.
            names = git(root, "diff-tree", "--cc", "--no-commit-id", "-r",
                        "--name-only", "-z", child)
            protected = git(root, "diff", "--name-only", "-z", parent, child, "--", ARGUMENT, RUN, LEAN)
            paths = set((names + protected).split("\0")) - {""}
        else:
            paths = None
        delta = compare(model, parent, child, paths=paths, historical=True)
        if delta["decision"] != "outside":
            last = delta
    if not last:
        raise ValueError("firewall STOP: no integrated prototype in the research line")
    rows, _ = parts(git(root, "cat-file", "blob", head + ":" + ARGUMENT))
    if list(rows) != last["remaining"]:
        raise ValueError("firewall STOP: inputs changed outside a research checkpoint")
    return dict(last, head=head)


def ci_revisions(event=None):
    """Use the actual merge parents for both the assembly and the narrow Lean run."""
    if event is None:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    pr = event["pull_request"]
    base, head = pr["base"]["sha"], pr["head"]["sha"]
    parents = git(ROOT, "rev-list", "-1", "--parents", "HEAD").split()
    if len(parents) == 3 and parents[2] == head:
        # An open PR can retain an older base SHA across a concurrent main merge.
        # Trust a newer base only on GitHub's exact PR merge ref with that head.
        merge_ref = f"refs/pull/{event.get('number')}/merge"
        synthetic = os.getenv("GITHUB_SHA") == parents[0] and os.getenv("GITHUB_REF") == merge_ref
        if parents[1] == base or synthetic:
            if parents[1] != base and not in_main(ROOT, base, parents[1]):
                raise ValueError("firewall STOP: PR merge base diverged from the event base")
            return parents[1], parents[0]
    return git(ROOT, "merge-base", base, head).strip(), head


def ci_check(model):
    if (model["root"].resolve() != ROOT or not os.getenv("GITHUB_HEAD_REF")
            or not os.getenv("GITHUB_EVENT_PATH")):
        return None
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    base, checked = ci_revisions(event)
    line = None
    if event.get("number") == 334 and os.getenv("GITHUB_HEAD_REF") == BRANCH:
        line = check_line(model, event["pull_request"]["head"]["sha"], base)
    if "contract" not in model:
        return line
    delta = compare(model, base, checked)
    return line if delta["decision"] == "outside" else delta


def focus(model):
    rows, _ = parts((model["root"] / ARGUMENT).read_text(encoding="utf-8"))
    return {"argument": ARGUMENT, "first_unresolved": rows[0] if rows else None,
            "remaining": list(rows), "scientific_promotion": False}
