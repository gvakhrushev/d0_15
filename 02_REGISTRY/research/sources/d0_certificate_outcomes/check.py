"""Read the audit snapshot or a saved tools/run_registered_certs.py result CSV."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

if __package__:
    from . import dependencies, inventory, outcomes, pointers
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import dependencies
    import inventory
    import outcomes
    import pointers

RUNNER = "b9568e96ec2f2001b96ec0da6805e737c504536bd2ccd4423c7fc9c83c243645"
SNAPSHOT = "1cc7a6992de75eafaacb1e1072604421b3f9aca2"


def report(*, results=None, claim=None, cert=None, root=inventory.ROOT):
    audit = inventory.inventory(root)
    pairs = audit["bindings"]
    modules = dependencies.audit(pairs, root)
    links = pointers.audit(pairs, root)
    issues = audit["issues"] + modules["issues"] + links["issues"]
    runner = Path(root) / "tools/run_registered_certs.py"
    if (not runner.is_file() or runner.is_symlink() or runner.parent.is_symlink()
            or sha256(runner.read_bytes()).hexdigest() != RUNNER):
        issues.append("runner changed, check classification and output format")
    owners = defaultdict(list)
    for item in pairs:
        owners[item["cert"]].append(item["claim_id"])
    reviews = {r["claim_id"]: r for r in audit["reviews"]}
    refs = audit["registered"]
    selected = set(owners)
    if claim is not None:
        if claim not in reviews:
            raise ValueError(f"not in the 130 archived claims: {claim}")
        selected = {n for n, ids in owners.items() if claim in ids}
    if cert is not None:
        if cert not in selected:
            raise ValueError(f"unknown or unrelated certificate: {cert}")
        selected = {cert}
    saved = results is not None
    rows = outcomes.load_results(results) if saved else refs
    # The native file can contain other types of entry points. They may not
    # borrow IDs in the selected population, including through renamed files.
    if saved:
        for name, row in rows.items():
            claimed = set(row["claims"].split(";")) & reviews.keys()
            extra = claimed.difference(owners.get(name, ()))
            if extra:
                issues.append(f"{name}: unexpected owner(s) {sorted(extra)}")

    programs = {}
    for name in sorted(selected):
        row = rows.get(name)
        seen = outcomes.interpret(refs[name], row)
        issues.extend(f"{name}: {reason}" for reason in seen["issues"])
        drift = modules["affected"].get(name, [])
        per_entry = [p for p in pairs if p["cert"] == name]
        ok = all(p["match"] for p in per_entry)
        original = all(p["snapshot_match"] for p in per_entry)
        # The scope refers to the original version or what the file reports.
        # Never silently apply an archived interpretation to different code.
        programs[name] = dict(
            seen, owners=owners[name], expected_sha256=refs[name]["sha256"],
            runner_owners=per_entry[0]["runner_owners"],
            entry_and_rows_match=ok, entry_and_rows_match_snapshot=original,
            current_sha256=per_entry[0]["current_sha256"], revision=per_entry[0]["revision"],
            changed_dependencies=drift,
            source="reported_no_execution_hash" if saved else "archive",
            evidence=({k: row[k] for k in outcomes.COLUMNS} if row else None),
        )

    ids = {i for name in selected for i in owners[name]}
    if claim is not None:
        ids = {claim}
    relevant = [p for p in pairs if p["claim_id"] in ids and p["cert"] in selected]
    chosen_reviews = []
    for ident in sorted(ids):
        review = reviews[ident]
        required = review["programs"].split(";")
        covered = all(n in programs and programs[n]["exact_log"] for n in required)
        chosen_reviews.append(dict(review, all_archived_logs_match=covered))
    summary = dict(
        claims=len(ids), bindings=len(relevant), programs=len(programs),
        other_csv_programs=len(rows.keys() - owners.keys()) if saved else 0,
        runner=dict(Counter(p["runner"] or "missing" for p in programs.values())),
        process=dict(Counter(p["process"] for p in programs.values())),
        verdict=dict(Counter(p["verdict"] for p in programs.values())),
    )
    return dict(snapshot=SNAPSHOT, results=str(results) if saved else None,
                population=dict(claims=len(reviews), bindings=len(pairs), programs=len(owners),
                                matched_bindings=sum(p["match"] for p in pairs)),
                snapshot_bindings=sum(p["snapshot_match"] for p in pairs),
                summary=summary, programs=programs, bindings=relevant, archival_reviews=chosen_reviews,
                dependencies=modules, experiment_pointers=links, issues=issues, auto_promote=False)


def render(data, show_all):
    pop, summary = data["population"], data["summary"]
    source = (f"Отчёт {data['results']} без SHA исполнения" if data["results"] else
              f"Архив {data['snapshot']}")
    print(source)
    print(f"Строк {pop['claims']}, привязок {pop['bindings']}, программ {pop['programs']}. "
          f"Известных привязок по реестру и файлам {pop['matched_bindings']}, "
          f"из них исходных {data['snapshot_bindings']}.")
    print(f"Выбрано {summary['claims']} / {summary['bindings']} / {summary['programs']}. "
          f"Вне области в CSV {summary['other_csv_programs']}.")
    print("Процессы", summary["process"], "Метки запуска", summary["runner"])
    print("Разбор", summary["verdict"])
    print("Изменения импортов", data["dependencies"]["affected"])
    for item in data["dependencies"]["changed"]:
        print(item["name"], item["expected_sha256"], "→", item["actual_sha256"])
    links = data["experiment_pointers"]
    print("Исходные указатели экспериментов", links["summary"])
    print("Сохранились в документах", links["retained"],
          "в том числе без файла", links["retained_missing_paths"])
    for file, item in links["revisions"]["files"].items():
        if item["revision"] != "snapshot":
            print(file, item["expected_sha256"], "→", item["actual_sha256"], item["revision"])
    for name, p in data["programs"].items():
        if not show_all and p["verdict"] == "review_only":
            continue
        print(f"{name}  rc={p['returncode']}  {p['runner']}  {p['data']}  {p['verdict']}")
        print(" ", p["scope"])
        if set(p["runner_owners"]) != set(p["owners"]):
            print("  Владельцы во всём реестре", p["runner_owners"])
    if show_all:
        print("\nИсходные рецензии. Последующие повторы приведены отдельно.")
        for r in data["archival_reviews"]:
            print(f"{r['claim_id']}  {r['mode']}  {r['programs']}")
            print(" ", r["checked"], r["scope_or_next_test"])
            if r["separate"]:
                print("  Отдельный запуск", r["separate"])
            if not r["all_archived_logs_match"]:
                print("  Полный набор исходных журналов в этой выборке не подтверждён.")
    for issue in data["issues"]:
        print("!", issue)
    print("Область выводов ограничена указанными записями. Статусы утверждений не меняются.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, help="native cert_results.csv, no replay")
    parser.add_argument("--claim", help="exact claim_id, all its programs")
    parser.add_argument("--cert", help="exact program basename, all its owners in scope")
    parser.add_argument("--json", action="store_true", help="include all selected reviews and logs")
    parser.add_argument("--all", action="store_true", help="also print the historical reviews")
    parser.add_argument("--expect", help="require a specific parsed verdict for one pinned record")
    args = parser.parse_args(argv)
    try:
        data = report(results=args.results, claim=args.claim, cert=args.cert)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    if args.expect is not None:
        matches = list(data["programs"].values())
        if len(matches) != 1:
            parser.error("--expect requires exactly one selected certificate")
        p = matches[0]
        if (p["verdict"] != args.expect or not p["exact_log"] or p["issues"]
                or p["verdict"] == "review_only" or p["changed_dependencies"]
                or not p["entry_and_rows_match_snapshot"]):
            data["issues"].append(f"cannot establish pinned record with verdict {args.expect!r}")
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        render(data, args.all or bool(args.claim or args.cert))
    return int(bool(data["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
