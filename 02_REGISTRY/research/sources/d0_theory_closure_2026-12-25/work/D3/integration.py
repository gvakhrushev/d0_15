"""Д3. Проба сборки. Git refs, индекс, дерево и PR остаются прежними.

По умолчанию только закреплённый набор. --live читает актуальные головы
тех же PR и проверяет тексты событий. Нужны все коммиты локально.
"""
import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import subprocess
import sys

MAIN = "a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f"
REPO = "gvakhrushev/d0_15"
PINS = {
    486: "69813b0ec266794e42ae8492d01adda11659d74b",
    488: "256d3d715bcd45230117f159df82b8ba2faa845f",
    489: "5b602a669262f468fa12f60de64f8d3cf63651cf",
    491: "1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d",
    492: "ef360e967da5f6687d3c141fc4da36a95dd9c917",
    493: "3310592ee9a5beb5177843ea7c196eaaabfc13d6",
    494: "bc3584a2679bd4623465823ac334329a4e38b969",
    495: "10ed0f348db911e4cce3ac319c643bcc1371d9be",
    496: "1c28a106512a599fcb6c4b86f04287956154ac55",
    497: "e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1",
    498: "007ac95990e752858d338789c6af86dee3d0dff8",
    499: "d27967d30fc92692a2c19c1779918ae5be20b024",
    500: "423b13e2baa76c49ce450f484a7a4def5a8a9456",
    501: "a8e8d7282f62b088fc19b301874760cf2bbf7d52",
    502: "e6daed78cb62b339a4ad4014527c0f734b8b1d43",
    503: "edbecfb90baeaff520bf30a0744e77a845d34df1",
    504: "d8159bc852f792d0fa4f3295d66bed82216997e3",
    505: "3fde3b4fa5fdbe8c818b40dfd8cf8c94d0e0146b",
    506: "823eb25671ccf4bfbf8e5902900e0fd6559cb555",
    507: "1bf77d6caf66d370db9c80f63b67a40aac0b9c6f",
    508: "e63004df09a994c60b2d6e19789b43ac348bd210",
    509: "98066ba5756130d9dbfb3011d887145fdb37fb9d",
    510: "7793c2582e763167ebb6e2fcb05a56720ac40702",
    511: "01e40bbb0a2928555179c975a9144b20de725840",
}
HOLD = [498, 502]
PARENT = {
    486: 0,
    488: 0,
    489: 0,
    491: 489,
    492: 491,
    493: 492,
    494: 492,
    495: 489,
    496: 489,
    497: 492,
    498: 491,
    499: 492,
    500: 492,
    501: 492,
    502: 492,
    503: 492,
    504: 492,
    505: 492,
    506: 492,
    507: 489,
    508: 489,
    509: 489,
    510: 489,
    511: 489,
}
BUDGET = "5494f94f81e294fa1892788ab69f3f5c46b72fe3"
ROOT = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
ENV = os.environ.copy()
for key in ("AUTHOR", "COMMITTER"):
    prefix = "GIT_"+key+"_"
    ENV.update({prefix+"NAME": "Verification", prefix+"EMAIL": "check@example.invalid",
                prefix+"DATE": "2026-12-27T00:00:00Z"})


def git(*args):
    p = subprocess.run(["git", "-c", "diff.renameLimit=6000", *args], text=True, cwd=ROOT,
                       stdout=subprocess.PIPE, env=ENV)
    if p.returncode:
        raise RuntimeError((args, p.stdout[:2400]))
    return p.stdout.strip()


@lru_cache(None)
def merge(tip, sha, number):
    tree = git("merge-tree", "--write-tree", tip, sha).splitlines()[0]
    return git("commit-tree", tree, "-p", tip, "-p", sha, "-m", "Test PR #"+str(number))


def fold(tip, refs, order):
    for number in order:
        tip = merge(tip, refs[number], number)
    return tip


def budget(base, head, name, checker, negative=False):
    p = subprocess.run([sys.executable, "-B", "-", base, head], input=checker, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT)
    print(name, p.stdout.strip(), flush=True)
    if p.returncode:
        if negative and p.stderr.strip() == "Tracked growth exceeds 20 MiB":
            print("  over limit in this order")
            return
        raise RuntimeError((name, p.stderr))
    if negative:
        print("  current all-in-one tree fits")


def check_events(table, heads):
    sys.path.insert(0, str(ROOT / "tools"))
    from validate_pr_contract import validate_event, ContractError
    keys = {x["headRefName"]: x["headRefOid"] for x in table.values()}
    keys["main"] = MAIN
    events = {"synchronize": [], "ready_for_review": []}
    for n, rec in sorted(table.items()):
        for action, problems in events.items():
            new = action == "ready_for_review"
            base = keys[rec["baseRefName"]] if new else rec["baseRefOid"]
            payload = {"number": n, "draft": False if new else rec["isDraft"], "body": rec["body"],
                       "head": {"ref": rec["headRefName"], "sha": heads[n]}, "base": {"sha": base}}
            event = {"action": action, "pull_request": payload}
            try:
                validate_event(event, ROOT)
            except ContractError as err:
                problems.append(n)
                print(n, action, str(err)[:100])
                # Model a metadata-only correction on a local copy.
                body = rec["body"]
                if new:
                    body = re.sub("(?mi)^Baseline: .*$", "Baseline: "+chr(96)+base+chr(96), body)
                if n == 492:
                    body = re.sub("(?mi)^Lifecycle: .*$", "Lifecycle: "+chr(96)+"REVIEW"+chr(96), body)
                payload["body"] = body
                validate_event(event, ROOT)
    print("local simulation only, fields needing changes", events, flush=True)


def current():
    fields = "number,body,headRefOid,headRefName,isDraft,baseRefOid,baseRefName"
    prs = json.loads(subprocess.check_output(["gh", "pr", "list", "--repo", REPO,
                                             "--limit", "100", "--json", fields]))
    table = {p["number"]: p for p in prs if p["number"] in PINS}
    if set(table) != set(PINS):
        raise ValueError(("review changed roster", set(PINS)-set(table)))
    live = {n: table[n]["headRefOid"] for n in PINS}
    actual = git("ls-remote", "origin", "refs/heads/main").split()[0]
    if actual != MAIN:
        raise ValueError(("review new main", actual))
    for n, parent in PARENT.items():
        expected_base = table[parent]["headRefName"] if parent else "main"
        if table[n]["baseRefName"] != expected_base:
            raise ValueError(("review new PR base", n))
    for n in PINS:
        if live[n] != PINS[n]:
            git("merge-base", "--is-ancestor", PINS[n], live[n])
            print("updated", n, live[n])
    check_events(table, live)
    return live


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--minimal", action="store_true",
                        help="Defer only #498. Stop if the resulting stack exceeds its budget.")
    args = parser.parse_args()
    refs = current() if args.live else PINS
    hold = HOLD[:1] if args.minimal else HOLD
    print("deferred", hold)
    assert git("rev-parse", refs[488]+":tools/check_tree_budget.py") == BUDGET
    checker = git("cat-file", "blob", BUDGET)
    # A. Single cumulative change after the archive phase.
    snap = fold(MAIN, refs, [486])
    archive = fold(snap, refs, [488])
    allin = fold(archive, refs, [n for n in refs if n > 488])
    budget(MAIN, snap, "#486", checker)
    budget(snap, archive, "#488", checker)
    budget(archive, allin, "aggregate", checker, negative=True)
    # B. Keep the largest follow-up(s) separate. Preserve all parents.
    series = dict(refs)
    for n in sorted(PARENT, reverse=True):
        parent = PARENT[n]
        if not parent or n in hold:
            continue
        series[parent] = merge(series[parent], series[n], n)
    for n in (492, 491, 489):
        parent = PARENT[n]
        budget(refs[parent] if parent else archive, series[n], "stack #"+str(n), checker)
    core = merge(archive, series[489], 489)
    budget(archive, core, "base series", checker)
    tip = core
    for n in hold:
        trial = merge(tip, refs[n], n)
        budget(tip, trial, "then #"+str(n), checker)
        assert git("merge-base", tip, refs[n]) == git("merge-base", core, refs[n])
        budget(tip, refs[n], "retarget #"+str(n), checker)
        tip = trial
    for sha in refs.values():
        git("merge-base", "--is-ancestor", sha, tip)
    tree = git("rev-parse", tip+"^{tree}")
    assert git("rev-parse", allin+"^{tree}") == tree
    print("heads retained", len(refs), "identical tree", tree)
    print("synthetic only", tip)


if __name__ == "__main__":
    main()
