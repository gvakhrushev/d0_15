"""Verify the historical refactor merge in a full Git clone, without checking out source code."""

import argparse
import ast
import csv
from collections import Counter
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = "256d3d715bcd45230117f159df82b8ba2faa845f"
SOURCE = "87a0259de250c3dfd9c0f79cb9693bbfb1651231"
REVIEWED = "99ed74ce2a377c5652a3d945944bedfc2283c6df"
JOIN = "8608f166be10871ceb37ea9412c2b76c467708be"
CATALOGUE = "02_REGISTRY/INTERNAL_CATALOG_AUDIT.md"
CITED = "3b162c2f9b1b9a0f0543385dbc21a6a36104d020"


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT).decode()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def entries(commit):
    # -z preserves original names, including non-ASCII paths and whitespace.
    result = {}
    for row in git("ls-tree", "-rz", commit).split("\0"):
        if row:
            value, name = row.split("\t", 1)
            result[name] = value
    return result


def text(commit, path):
    return git("cat-file", "blob", commit + ":" + path)


def support(commit):
    data = csv.reader(text(commit, "02_REGISTRY/formal_support.csv").splitlines())
    require(next(data) == ["lean_module", "lean_file", "role", "referenced_by"], "support columns")
    return Counter((module, path, role) for module, path, role, _ in data)


def imports(commit):
    lines = text(commit, "03_FORMALIZATION/D0/All.lean").splitlines()
    return Counter(line for line in lines if line.startswith("import "))


def programs(commit):
    # Read the literal table. Never import the historical runner.
    module = ast.parse(text(commit, "04_CERTIFICATES/vp_run_all_core_tracks.py"))
    tables = [
        node.value
        for node in module.body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.target.id == "CORE_TRACK_CERTIFICATES"
    ]
    require(len(tables) == 1, "expected a single runner table")
    return ast.literal_eval(tables[0])


def verify(ref):
    tip = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()
    require(git("merge-base", "--all", SOURCE, REVIEWED).splitlines() == [BASE], "merge base")
    require(git("rev-list", "--count", REVIEWED + ".." + SOURCE).strip() == "49", "source history")
    parents = git("show", "-s", "--format=%P", JOIN).split()
    require(parents == [REVIEWED, SOURCE], "wrong parents or order")
    require(
        git("rev-parse", JOIN + "^{tree}") == git("rev-parse", REVIEWED + "^{tree}"),
        "history join changed the reviewed tree",
    )
    require(not git("rev-list", "-1", JOIN, "--not", tip), "the specified revision lacks the join")

    base, source, reviewed = map(entries, (BASE, SOURCE, REVIEWED))
    omitted = base.keys() - source.keys()
    require(len(omitted) == 9959 and omitted <= reviewed.keys(), "retained paths")
    require(sum(base[p] != reviewed[p] for p in omitted) == 20, "updated retained paths")
    require(source.keys() - reviewed.keys() == {CATALOGUE}, "catalogue exception")
    require(source[CATALOGUE] == entries(CITED)[CATALOGUE], "catalogue object")
    url = f"https://github.com/gvakhrushev/d0_15/blob/{CITED}/{CATALOGUE}"
    require(url in text(REVIEWED, "00_CORE_PAPER/D0_CORE_PAPER.md"), "catalogue link")

    rows = []
    for path, item in sorted(source.items()):
        if base.get(path) == item:
            continue
        if path == CATALOGUE:
            result = "cited"
        elif reviewed[path] == item:
            result = "identical"
        elif reviewed[path] == base.get(path):
            result = "base"
        else:
            result = "revised"
        rows.append(("M" if path in base else "A", result, path))
    require(
        Counter(row[:2] for row in rows)
        == {
            ("A", "cited"): 1,
            ("A", "revised"): 94,
            ("M", "identical"): 2,
            ("M", "base"): 16,
            ("M", "revised"): 21,
        },
        "source paths",
    )

    for read, size in ((support, 244), (imports, 882)):
        original = read(SOURCE)
        require(sum(original.values()) == size and not (original - read(REVIEWED)), read.__name__)
    batch = programs(SOURCE)
    require(len(batch) == 32 and programs(REVIEWED)[: len(batch)] == batch, "program order")
    require(all("04_CERTIFICATES/" + name in reviewed for _, name in batch), "program paths")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="HEAD", help="revision that must contain the merge")
    parser.add_argument(
        "--paths", action="store_true", help="show dispositions for 95 new and 39 edited paths"
    )
    args = parser.parse_args()
    try:
        rows = verify(args.ref)
    except (ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Cannot verify the refactor history: {error}") from error
    if args.paths:
        for row in rows:
            print(*row, sep="\t")
    print("Verified 49 commits. Reviewed tree unchanged. All 9959 omitted paths retained.")
    print("Historical inventories: 244 module entries, 882 imports, 32 program names in order.")


if __name__ == "__main__":
    main()
