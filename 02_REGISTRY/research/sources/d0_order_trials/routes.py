#!/usr/bin/env python3
"""Check the guide, its pinned references and its local reading routes in a Git revision."""
import argparse
from collections import Counter
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parent
REPO = SOURCE.parents[3]
DIR = SOURCE.relative_to(REPO).as_posix() + "/"
sys.path.insert(0, str(SOURCE.parent / "d0_materials_cleanup"))
import check_materials as md


def check(ref):
    sha = md.revision(REPO, ref)
    index = md.tree(REPO, sha)
    docs = {path for path in index if path.startswith(DIR) and path.endswith(".md")}
    start = DIR + "README.md"
    md.require(start in docs, "missing entry in " + sha)
    pages, unsupported = md.collect(REPO, index, docs)
    md.require(not unsupported, f"unsupported Markdown: {unsupported[:3]}")
    links = [(link, md.resolve(link)) for page in pages.values() for link in page.links]
    refs = md.lookup(REPO, {key for _, t in links if t.sha for key in (t.sha, t.key())})
    dirs = md.directories(index)
    todo = [start]
    seen = set()
    edges = {p: [] for p in docs}
    failures = []
    counts = Counter()
    objects = {}
    for link, t in links:
        counts[t.kind] += 1
        if t.kind in ("external", "service"):
            continue
        error, oid = md.problem(index, dirs, refs, t)
        if oid:
            if oid not in objects:
                content = next(md.objects(REPO, [oid]))[1]
                objects[oid] = md.page("", content, [])
            error = md.fragment_error(objects[oid], t.anchor)
            counts["ranges" if md.LINE.fullmatch(t.anchor) else "headings"] += 1
        if error:
            failures.append(md.describe(link, error))
        if t.kind == "local" and t.path in docs:
            edges[link.src].append(t.path)
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            todo.extend(edges[name])
    print(sha, len(docs), "documents,", len(links), "links,", dict(sorted(counts.items())))
    print(len(seen), "documents reachable from README.md")
    for row in failures:
        print(row)
    md.require(not failures, f"{len(failures)} link failures")
    md.require(seen == docs, f"unreachable: {sorted(docs-seen)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True, help="commit or ref with locally available pinned objects")
    check(parser.parse_args().ref)
