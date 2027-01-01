"""Measure accepted parts of the fixed D0 → GR statement, without a second ledger."""
from __future__ import annotations

from functools import lru_cache
import csv
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import generate_lean_views as views
import gr_finish as finish
import gr_firewall as guard
import gr_drafts
import gr_archive

SOURCES = guard.RESEARCH + "sources/"
PILOT = SOURCES + "d0_two_agent_pilot_2026-11-13/"
RESEARCH_ROOTS = (SOURCES, guard.RESEARCH + "certificates/", guard.RESEARCH, "03_FORMALIZATION/D0/",
                  "04_CERTIFICATES/", "05_EXPERIMENTS/", "90_ARCHIVE/")
GR_REFERENCES = tuple(s.encode() for s in (
    Path(guard.RUN).stem, Path(guard.LEAN).stem, "D0.GRFinish", "D0.Gravity.",
    Path(guard.ARGUMENT).name, Path(finish.SCOPE).name, Path(guard.SOURCES).name,
))


def required_inputs(model):
    """One proof method needs a union. Alternatives require only their intersection."""
    @lru_cache(None)
    def required(name):
        routes = [set().union(*(required(d) for d in m["requires"]))
                  for m in model["obligations"][name]["methods"]]
        return {name} | set.intersection(*routes)
    return required


def units(model):
    required = required_inputs(model)
    return set().union(*(required(n) for n in finish.target(model)["requires"]))


def counts(model, state):
    needed = units(model)
    n = len(needed & state["witnesses"].keys())
    total = len(needed)
    if (n == total) != state["goals"][finish.GOAL]:
        finish.stop("full GR coverage and accepted GR goal disagree")
    return {"accepted": n, "required": total, "percent": round(100 * n / total, 2)}


def review_policy(model):
    return "historical" if model.get("_legacy_reviews") else "external"


def report(model):
    # Only actual, independently validated applications. Never submission or simulations.
    from gr_assembly import evaluate
    state = evaluate(model)
    needed = units(model)
    witnesses = {}
    for name in sorted(needed & state["witnesses"].keys()):
        app = model["applications"][state["witnesses"][name]]
        review = app["review"]
        witnesses[name] = {"application": app["id"], "result": app["result"],
                           "reviewer": review["by"], "digest": review["digest"],
                           "decision": review["decision"]}
    return {"goal": finish.GOAL, **counts(model, state), "review_policy": review_policy(model),
            "witnesses": witnesses,
            "open": sorted(needed - witnesses.keys()), "assembly_complete": state["goals"][finish.GOAL],
            "scientific_promotion": False}


def delta(before, after):
    if finish.locked_scope(before) != finish.locked_scope(after):
        finish.stop("the GR question, its prerequisites or interfaces changed. No comparable percentage")
    old, new = report(before), report(after)
    gained = sorted(new["witnesses"].keys() - old["witnesses"].keys())
    lost = sorted(old["witnesses"].keys() - new["witnesses"].keys())
    reviewed = sorted(k for k, a in after["attempts"].items() if a["_accepted"]
                      and not before["attempts"].get(k, {}).get("_accepted"))
    # Compare exact sets. Rounding the display must never change a decision.
    return {"before": old, "after": new, "gained": gained, "lost": lost,
            "reviewed_exclusions": reviewed,
            "delta_pp": round(100 * (len(gained) - len(lost)) / old["required"], 2),
            "increased": bool(gained) and not lost, "scientific_promotion": False}


def compare(root, base, ref="HEAD", *, cached=False, task=None):
    """Read the two recorded Git trees (or the index), never a percentage in a PR."""
    from gr_assembly import load
    base = guard.revision(root, base)
    dest = "" if cached else guard.revision(root, ref)
    revs = ("--cached", base) if cached else (base, dest)
    paths = set(guard.git(root, "diff", "--no-renames", "--name-only", "-z", *revs, "--").split("\0")) - {""}
    old, new = guard.GitTree(root, base), guard.GitTree(root, dest)
    before = load(root, read=old)
    after = load(root, read=new)
    result = delta(before, after)
    result.update(base=base, ref="index" if cached else dest)
    result["scope"] = scope(before, after, paths, task, old)
    if result["scope"] == "outside":
        dependency = research_dependency(paths, new, old)
        if dependency:
            result.update(scope="GR dependency", dependency=dependency)
    return result


# Lean modules also use A4DName and D0GRName without separators.
GR_NAME = re.compile(r"(?:^|[./_-])(?:(?i:gr|ото)(?:$|[./_-])|(?i:a4d)|(?:D0)?GR[A-Z])"
                     r"|(?i:einstein|gravity|brinkmann|full42)")
LEAN_INDEXES = {p.relative_to(views.ROOT).as_posix() for p in (views.ALL, views.CLAIMMAP)}


def gravity_records(tree):
    """Trust only byte-exact projections of the three registry inputs at this revision."""
    with TemporaryDirectory() as tmp:
        registry = Path(tmp)
        for name in ("claims.csv", "assumptions.csv", "formal_support.csv"):
            source = "02_REGISTRY/" + name
            if source not in tree:
                return None
            (registry / name).write_bytes(tree.blob(source))
        try:
            imports = views.render_all(registry)
            entries, bindings = views.claim_records(registry)
            claims = views.render_records(entries, bindings)
            for path, text in ((views.ALL, imports), (views.CLAIMMAP, claims)):
                if tree.blob(path.relative_to(views.ROOT).as_posix()) != text.encode():
                    return None
        except (KeyError, AttributeError, ValueError, csv.Error):
            return None
    # Compare whole records. A theorem or status may change on a different
    # line from its module. Retain order and multiplicity on both sides.
    return tuple(row for group in (imports.splitlines(), entries, bindings) for row in group
                 if GR_NAME.search(row) or any(marker.decode() in row for marker in GR_REFERENCES))


def shared_indexes(paths, new, old):
    """Compare both complete index files and only accept unchanged GR records."""
    changed = paths & LEAN_INDEXES
    if not changed or "tools/generate_lean_views.py" in paths:
        return set()
    previous = gravity_records(old)
    return changed if previous is not None and previous == gravity_records(new) else set()


def research_dependency(paths, new, old):
    """Find a direct link to the GR proof, even inside a mixed books/experiment PR."""
    # Read only Git objects. Test the old tree too, so removing an import or
    # renaming a directory cannot erase the scope of the work under review.
    shared = shared_indexes(paths, new, old)
    for side, tree in (("after", new), ("before", old)):
        candidates, guides = {}, {}
        for path in sorted(paths, key=lambda p: (p.endswith(".md"), p)):
            root = next((r for r in RESEARCH_ROOTS if path.startswith(r)), None)
            if not root or path not in tree or path.startswith(PILOT):
                continue
            suffix = Path(path).suffix.lower()
            if suffix not in {".py", ".lean", ".md", ".tex", ".ipynb", ".jl", ".sage"}:
                continue
            package, nested, _ = path[len(root):].partition("/")
            # Top-level programme maps link many theories. A citation there is insufficient.
            if suffix == ".md" and not nested:
                continue
            if path not in shared:
                candidates[path] = path
            if nested:
                guides.setdefault(root + package + "/README.md", path)
        # Prefer direct use in a changed source. A later edit may affect only a helper.
        for source, path in [*candidates.items(), *guides.items()]:
            if source not in tree:
                continue
            data = tree.blob(source)
            for marker in GR_REFERENCES:
                if marker in data:
                    return {"side": side, "path": path, "source": source, "reference": marker.decode()}
    return None


def research_path(path):
    # Assembly research and decision files remain in scope even if reorganized.
    assembly = "02_REGISTRY/gr_assembly/"
    if path.startswith(assembly) and "/" in path[len(assembly):] and not path.startswith(assembly + "examples/"):
        return True
    if finish.protects(path) or path.startswith((
            guard.SOURCES, *finish.SATELLITES, "03_FORMALIZATION/D0/Gravity/",
            PILOT + "direct/", PILOT + "open/", SOURCES + "d0_native_execution_domain_2026-10-24/")):
        return True
    # Include new GR research notes, archives, proof sources and certificates,
    # even under another branch or an administrative PR title.
    if path.startswith((guard.RESEARCH, "03_FORMALIZATION/", "04_CERTIFICATES/",
                        "05_EXPERIMENTS/", "90_ARCHIVE/")):
        return bool(GR_NAME.search(path))
    return False


def scope(before, after, paths, task, old):
    """Classify by work binding and actual changes, independently of CONTROL labels."""
    packages = {p[len(SOURCES):].partition("/")[0] for p in paths if p.startswith(SOURCES)}
    for model in (before, after):
        for name, binding in model["contract"]["task_bindings"].items():
            if binding["slot"] in {"raw_response_terminal", "global_classification"}:
                continue
            if name == task or paths.intersection(binding.get("write_paths", [])):
                return "GR task"
        # A checker next to a registered GR proof can have a completely neutral name.
        # Do not extend that rule to shared books or general Lean foundations.
        if packages and any(e["path"].startswith(SOURCES) and
                            e["path"][len(SOURCES):].partition("/")[0] in packages
                            for result in model["results"].values() for e in result.get("evidence", [])):
            return "GR evidence"
    # This programme guide owns policy and other theory interpretations too.
    if any(research_path(p) for p in paths - {before["contract"]["route"]}):
        return "GR research"
    if finish.CONSUMER in paths and finish.CONSUMER in old:
        return "GR consumer"
    if guard.INTAKE in paths:
        def related(model):
            relevant = finish.ancestors(model)
            apps = {k: a for k, a in model["applications"].items() if a["obligation"] in relevant}
            keys = {b["work_key"] for b in model["contract"]["task_bindings"].values()
                    if b["slot"] in relevant}
            attempts = {k: a for k, a in model["attempts"].items() if a["work_key"] in keys}
            results = {a["result"]: model["results"][a["result"]] for a in (*apps.values(), *attempts.values())}
            return apps, attempts, results
        if related(before) != related(after):
            return "GR applications"
    return "outside"


def summary(change):
    before, after = change["before"], change["after"]
    def fmt(s):
        return f'{s["accepted"]}/{s["required"]} ({s["percent"]:.2f}%) · {s["review_policy"]}'
    lines = ["## D0 → GR · recorded acceptance", "",
             f'**{fmt(before)} → {fmt(after)} · {change["delta_pp"]:+.2f} pp**', "",
             f'Base `{change["base"]}` · checked `{change["ref"]}`',
             f'PR #{change["pr"]} · head `{change["head"]}`',
             "", f'Scope `{change["scope"]}` · gate `{change["gate"]}`', ""]
    if dep := change.get("dependency"):
        lines.append(f'- Changed `{dep["path"]}`. Found `{dep["reference"]}` in '
                     f'`{dep["source"]}` ({dep["side"]}).')
    for kind, side in (("gained", after), ("lost", before)):
        for name in change[kind]:
            witness = side["witnesses"][name]
            if change["gate"] == "withdrawal":
                lines.append(f'- Withdrew historical acceptance for `{name}` via `{witness["application"]}`.')
                continue
            decision = witness["decision"]
            link = f'https://github.com/gvakhrushev/d0_15/blob/{decision["ref"]}/{decision["path"]}'
            lines.append(f'- {kind} `{name}` via [`{witness["application"]}`]({link}) '
                         f'· recorded reviewer `{witness["reviewer"]}` · digest `{witness["digest"]}`')
    for name in change["reviewed_exclusions"]:
        lines.append(f'- Reviewed exclusion `{name}` · no positive credit')
    if not change["gained"] and not change["lost"]:
        lines.append("No change in accepted GR obligations.")
    if archive := change.get("archive_transfer"):
        lines.append(f'Archive copies verified against `{archive["tag"]}` · '
                     f'{archive["copies"]} files · SHA-256 `{archive["receipt"]}`.')
    if receipt := change.get("draft_material"):
        lines.append(f'Published as a research draft only · `{receipt["batch"]}` · '
                     f'{receipt["paths"]} files · SHA-256 `{receipt["receipt"]}`.')
    lines += ["", "Only a strict gain without losses advances the GR proof. "
              "A verified draft delivery carries no scientific credit. "
              "Other PRs show coverage for information. Time and effort are outside the metric.", ""]
    return "\n".join(lines)


def ci(root):
    from validate_pr_contract import TASK_RE
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    pr = event["pull_request"]
    match = TASK_RE.search(pr.get("body") or "")
    base, ref = guard.ci_revisions(event)
    change = compare(root, base, ref, task=match.group(1) if match else None)
    change.update(pr=event["number"], head=pr["head"]["sha"])
    batch = gr_drafts.declaration(pr.get("body"))
    if batch:
        change["draft_material"] = gr_drafts.verify(root, change, batch, match.group(1) if match else None)
        gate = "verified draft material"
    elif change["pr"] == gr_archive.NUMBER and change["head"] == gr_archive.HEAD:
        change["archive_transfer"] = gr_archive.verify(root, change, match.group(1) if match else None)
        gate = "verified archive transfer"
    elif change["scope"] == "outside":
        gate = "informational"
    elif change["lost"]:
        from gr_withdrawal import is_withdrawal
        gate = "withdrawal" if pr.get("draft") is True and is_withdrawal(root, base, ref) else "STOP"
    elif change["increased"]:
        gate = "increase"
    else:
        gate = "draft" if pr.get("draft") is True else "STOP"
    change["gate"] = gate
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as out:
            out.write(summary(change))
    return change


def run(args):
    from gr_assembly import load
    if args.ci:
        result = ci(args.repo_root)
    elif args.base or args.cached:
        result = compare(args.repo_root, args.base or "HEAD", args.ref or "HEAD", cached=args.cached)
    else:
        result = report(load(args.repo_root))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    if result.get("gate") == "STOP" or (args.require_increase and not result["increased"]):
        finish.stop("accepted GR obligations must strictly increase without losses. "
                    "Keep the proposal in Draft until its application has external acceptance.")
    return 0
