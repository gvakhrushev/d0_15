"""Replay unchanged passport programs on isolated copies and record project file reads."""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile

from bridge import versions
from inputs import (BRIDGE, H, HERE, LEAN, METRIC, Q, REG, ROOT, THEOREMS, TOWER,
                    digest, inventory, links, read, require, rows)

# The first process executes the file normally. A second one runs the same bytes
# with CPython's audit hook, reporting open events only under its temporary root.
TRACE = r"""
import atexit, json, os, sys
prefix = os.getcwd() + os.sep
events = []
def record(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes)):
        return
    path = os.path.abspath(os.fsdecode(args[0]))
    if path.startswith(prefix):
        events.append([path[len(prefix):], args[1], args[2]])
sys.addaudithook(record)
atexit.register(lambda: print("OPEN_EVENTS", json.dumps(events), file=sys.stderr))
sys.argv = sys.argv[1:]
file = os.path.abspath(sys.argv[0])
with open(file, "rb") as src:
    code = compile(src.read(), file, "exec")
exec(code, {"__name__": "__main__", "__file__": file, "__package__": None})
"""
REFERENCE = HERE / "observations.json"


def run(folder, program, traced):
    cmd = [sys.executable, "-I", "-S", "-B"] + (["-c", TRACE] if traced else []) + [program]
    p = subprocess.run(cmd, cwd=folder, capture_output=True, timeout=30)
    err = p.stderr.decode().replace(str(folder), "<scratch>")
    err = err.replace(sysconfig.get_path("stdlib"), "<stdlib>")
    events = []
    if traced:
        err, mark, tail = err.rpartition("OPEN_EVENTS ")
        require(mark, "missing read log")
        events = json.loads(tail)
    return (p.returncode, p.stdout.decode(), err), events


def execute(data, program):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        for path, raw in data.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes(raw)
        plain, _ = run(root, program, False)
        observed, events = run(root, program, True)
        require(plain[:2] == observed[:2] and
                plain[2].splitlines()[-1:] == observed[2].splitlines()[-1:],
                "traced result changed")
        require(all((root / path).read_bytes() == buf for path, buf in data.items()),
                "input was modified")
        require(events and events[0][:2] == [program, "r"], "program not read")
        reads = []
        for i, (path, mode, flags) in enumerate(events):
            require((flags & (os.O_ACCMODE | os.O_CREAT | os.O_TRUNC | os.O_APPEND)) == os.O_RDONLY,
                    "unexpected flags " + str(events))
            # In CPython 3.9 Path.open delegates to a custom opener. Its os.open
            # generates a second event with mode=None for the same file.
            if mode is None:
                require(i and events[i-1][:2] == [path, "r"], "unpaired descriptor open")
                continue
            require(mode == "r", "unexpected open mode")
            if path not in (program, "<string>"):  # traceback lookup of source or wrapper
                reads.append(path)
        rc, out, err = plain
        return dict(rc=rc, stdout=out, stderr=err, reads=reads, events=events)


def changed(registry, cid, op):
    table = rows(registry)
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(table[0]))
    writer.writeheader()
    require(sum(r["claim_id"] == cid for r in table) == 1, "unknown target " + cid)
    for row in table:
        if row["claim_id"] != cid:
            writer.writerow(row)
        elif op == "duplicate":
            writer.writerows([row, row])
        elif op is not None:
            writer.writerow({**row, **op})
    return out.getvalue().encode()


def challenges(original):
    """Program, label, deleted or changed payloads, expected original behavior."""
    yield Q, "baseline", {}, "pass"
    yield Q, "no project files", {f: None for f in (*TOWER, REG)}, "pass"
    for f in TOWER:
        yield Q, "drop " + Path(f).name, {f: None}, "pass"
    yield Q, "no registry", {REG: None}, "pass"
    yield H, "baseline", {}, "pass"
    yield H, "no registry", {REG: None}, "absent"
    yield H, "no provider", {LEAN: None}, "absent"
    for name, src in versions(original[LEAN]):
        if name != "original":
            yield H, name, {LEAN: src}, "pass"
    for token in (b"s41567-026-03317-0", b"Moessner"):
        require(token in original[LEAN], "metadata absent")
        yield H, "omit " + token.decode(), {LEAN: original[LEAN].replace(token, b"")}, "assert"
    for i, cid in enumerate([*THEOREMS, METRIC]):
        script = Q if cid == METRIC else H
        for label, op in [
            ("absent", None), ("unrelated", {"claim_id": "D0-UNRELATED-CONTROL-001"}),
            ("duplicate", "duplicate"), ("promote", {"release_status": "CORE-FORMALIZED"}),
            ("open", {"release_status": "OPEN"}),
            ("other release", {"release_status": "BRIDGE-CLOSED"}),
            ("other Lean status", {"lean_status": "LEAN_PROVED"}),
            ("other module", {"lean_module": "D0.Unrelated"}),
            ("other theorem", {"lean_theorem": "unrelated_statement"}),
            ("other certificate", {"python_cert": "vp_unrelated.py"}),
            ("overclaim", {"notes": "Nature confirms D0"}),
        ]:
            variant = changed(original[REG], cid, op)
            rejected = (cid == BRIDGE and label in ("promote", "open") or
                        script == H and label == "overclaim")
            expected = "assert" if rejected else "pass"
            if label != "overclaim":
                try:
                    links(variant)
                except ValueError as exc:
                    require(cid in str(exc), "unexpected rejection " + str(exc))
                else:
                    raise ValueError("new link check missed " + cid + " " + label)
            yield script, f"row {i} {label}", {REG: variant}, expected


def audit(full=False):
    programs = inventory()
    original = {f: read(ROOT, f) for f in (REG, LEAN, Q, H, *TOWER)}
    out = dict(programs=programs, rows=[*THEOREMS, METRIC],
               sha256={k: digest(v) for k, v in original.items()},
               stdout={}, cases=[])
    bases = {}
    for program, label, edits, expected in challenges(original):
        scope = (program, REG, *TOWER) if program == Q else (program, LEAN, REG)
        inputs = {f: edits.get(f, original[f]) for f in scope if edits.get(f, True) is not None}
        res = execute(inputs, program)
        rc, stdout, stderr = res["rc"], res["stdout"], res["stderr"]
        last = stderr.strip().splitlines()[-1] if stderr else ""
        caption = Path(program).stem + " " + label
        reads = [] if program == Q else [LEAN]
        if program == H and LEAN in inputs and (label == "no registry" or not label.startswith("omit ")):
            reads += [REG]
            if REG in inputs and label not in ("row 0 promote", "row 0 open"):
                reads += [REG]
        require(res["reads"] == reads, f"observed read list changed: {caption} {res}")
        if expected == "pass":
            require(rc == 0 and "PASS_" in stdout and not stderr, caption + ": " + stderr)
        else:
            kind = "AssertionError:" if expected == "assert" else "FileNotFoundError:"
            require(rc == 1 and last.startswith(kind), caption + ": " + stderr)
        key = digest(stdout.encode())
        out["stdout"][key] = stdout
        if label == "baseline":
            bases[program] = key
        elif expected == "pass":
            if program == H and label in ("row 0 absent", "row 0 unrelated", "row 0 other release"):
                require(key != bases[program], "status message lost")
            else:
                require(key == bases[program], caption + ": changed output")
        case = dict(program=program, case=label,
                    edits={p: None if raw is None else digest(raw) for p, raw in edits.items()},
                    rc=rc, stdout_sha256=key, last_error=last, reads=res["reads"])
        if full:
            case.update(stderr=stderr, opens=res["events"])
        out["cases"].append(case)
    return out


def reference():
    """The full trace retains version-specific tracebacks and raw open flags."""
    data = json.loads(REFERENCE.read_text())
    for item in data["cases"]:
        stderr = item.pop("stderr")
        attempts = item.pop("opens")
        require((stderr.rstrip().splitlines() or [""])[-1] == item["last_error"],
                "recorded traceback drift")
        require(attempts[0][:2] == [item["program"], "r"], "source trace absent")
        require([p for p, m, _ in attempts if p not in (item["program"], "<string>")
                 and m == "r"] == item["reads"], "inconsistent trace")
        key = item["stdout_sha256"]
        require(digest(data["stdout"][key].encode()) == key, "inconsistent transcript")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--full", action="store_true", help="also print tracebacks and all local opens")
    group.add_argument("--compare", action="store_true", help="compare with the committed observation")
    args = parser.parse_args()
    result = audit(args.full)
    if args.compare:
        require(result == reference(), "input or observation drift")
        print("Identical cases:", len(result["cases"]))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
