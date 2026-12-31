"""The native GR endpoint. Read the assembly and §7, never maintain another status file."""
from __future__ import annotations

from difflib import SequenceMatcher
import json
import os
from pathlib import Path
import subprocess
import tempfile

import gr_firewall as guard

GOAL = "GR"
CONTRACT = "02_REGISTRY/gr_assembly/contract.json"
SCOPE = "02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md"
CONSUMER = "02_REGISTRY/gr_assembly/GRFinish.lean"
CHECK = "tools/CheckGRFinish.lean"
ROOT_THEOREM = "D0.GRFinish.Family.sameFamily"
APPLICATION = "two-verdicts-to-constitutive"
POLICY = "tools/gr_finish.py"
SATELLITES = ("90_ARCHIVE/d0_strategy_2026_12_21/", "90_ARCHIVE/d0_paid_existence_2026_12_21/")


def stop(reason):
    raise ValueError("GR finish STOP: " + reason)


def target(model):
    goal = next((g for g in model["contract"]["goals"] if g["id"] == GOAL), None)
    if goal is None or goal["outcome"] != "positive":
        stop("missing positive GR goal")
    return goal


def ancestors(model):
    """The cone is for scope only. Never turn alternative proofs into a conjunction."""
    todo = list(target(model)["requires"])
    seen = set()
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            for method in model["obligations"][name]["methods"]:
                todo.extend(method["requires"])
    return seen


def assumptions(app):
    return {key: b["assumption"] for key, b in app["hypothesis_map"].items() if "assumption" in b}


def pending(app, proof):
    # Quoting an outstanding input in the existing proof requests review only.
    quotes = set(proof.splitlines())
    return {key for key, text in assumptions(app).items() if "> " + text in quotes}


def plan(model, state, proof):
    closed = state["closed"]
    relevant = ancestors(model)
    complete = state["goals"][GOAL]
    if "gr_architectural_closure" in model["obligations"]:
        required = {"gr_architectural_closure", "gr_operational_realization", "positive_gr",
                    "constitutive", "physical_constraints", "soundness", "recovery",
                    "verification_core", "theory_transfer"}
        if target(model)["requires"] != ["gr_architectural_closure"] or not required <= relevant:
            stop("the scoped GR endpoint lost an existing requirement")
        if complete and not required <= state["witnesses"].keys():
            stop("the GR endpoint is missing accepted witnesses")
    frontier = []
    for name, ob in model["obligations"].items():
        if complete or name not in relevant or name in closed:
            continue
        ready = {m["id"] for m in ob["methods"] if set(m["requires"]) <= closed}
        if not ready:
            continue
        entries = [a for a in model["applications"].values() if a["obligation"] == name
                   and a["method"] in ready and a["review"]["state"] != "rejected"]
        for a in entries:
            awaiting = pending(a, proof)
            missing = sorted({b["obligation"] for b in a["hypothesis_map"].values()
                              if "obligation" in b} - closed)
            inputs = sorted(set(assumptions(a)) - awaiting)
            frontier.append({"target": name, "application": a["id"], "derive": inputs,
                             "quoted_for_review": sorted(awaiting), "missing_bindings": missing,
                             "next": "derive" if inputs else "bind" if missing else "review"})
        if not entries:
            frontier.append({"target": name, "next": "apply existing proof"})
    return {"goal": GOAL, "scope": SCOPE, "quantifier": "one admitted family",
            "accepted": {name: name in closed for name in
                         ("constitutive", "gr_operational_realization", "positive_gr", "gr_architectural_closure")
                         if name in relevant},
            "assembly_complete": complete, "stop": complete, "frontier": frontier,
            "conditional_consumer": ROOT_THEOREM, "scientific_promotion": False}


def preflight(model, view, key):
    matching = [row for row in view["frontier"] if key in row.get("derive", [])
                or (row["target"] == key and row["next"] == "apply existing proof")]
    if not matching:
        stop(f"{key} is outside the current open inputs or is awaiting review. See finish.")
    return [{"target": row["target"], "input": key,
             "quote": "> " + assumptions(model["applications"][row["application"]])[key]}
            if "application" in row else {"target": key, "next": row["next"]} for row in matching]


def protects(path):
    return (path == guard.ARGUMENT or path.startswith(guard.SOURCES + "followups/")
            or path.startswith(guard.RESEARCH + "D0_GR_")
            or (path.startswith(SATELLITES) and Path(path).name != "README.md"))


def locked_scope(model):
    """Same mathematical question, methods, carrier, maps and allowed assumptions."""
    obs = {k: model["obligations"][k] for k in ancestors(model)}
    interfaces = {o["interface"]: model["contract"]["interfaces"][o["interface"]] for o in obs.values()}
    owner = model["contract"]["task_bindings"].get(guard.TASK, {})
    return target(model), obs, interfaces, tuple(owner.get(k) for k in ("slot", "work_key", "interface"))


def advance(before, after, prior, current, old_proof, proof, reviewed):
    """Compare validated models. No credit for a relabel, a stronger goal or a fresh PASS."""
    scope = ancestors(before)
    if lost := (prior["closed"] - current["closed"]) & scope:
        stop("lost accepted GR inputs: " + ", ".join(sorted(lost)))
    if prior["goals"][GOAL]:
        stop("the scoped GR goal is discharged. Do not extend its finish line.")
    gained = (current["closed"] - prior["closed"]) & scope
    owner = before["contract"]["task_bindings"].get(guard.TASK, {})
    failures = [r for r in before["attempts"].values() if r["_accepted"]
                and (r["interface"], r["work_key"]) == (owner.get("interface"), owner.get("work_key"))]
    for r in failures:
        if r["id"] not in after["attempts"] or after["attempts"][r["id"]] != r:
            stop("cannot discard a reviewed exclusion during a GR proof")
    route = sorted(rid for rid in reviewed if rid in after["attempts"]
                   and all(old["question_digest"] != after["attempts"][rid]["question_digest"]
                           and old["result"] != after["attempts"][rid]["result"] for old in failures))
    proposals, bound = [], []
    # Focus only on the active application. Other projects keep their existing rules.
    app = before["applications"].get(APPLICATION)
    if app and app["review"]["state"] != "rejected" and app["obligation"] not in prior["closed"]:
        new = after["applications"].get(APPLICATION)
        if not new or new["obligation"] != app["obligation"] or new["method"] != app["method"]:
            stop("lost the active application or changed its target")
        outstanding, left = assumptions(app), assumptions(new)
        previous = before["results"][app["result"]]
        revised = after["results"][new["result"]]
        if not route and not gained and (previous["hypotheses"] != revised["hypotheses"]
                                        or previous["interface"] != revised["interface"]):
            stop("changed hypotheses or carrier require a reviewed route change")
        if not left.keys() <= outstanding.keys():
            stop("new or renamed physical assumption")
        if not route and not gained and any(outstanding[k] != text for k, text in left.items()):
            stop("rewriting a pending premise requires a reviewed route change")
        old_quotes = pending(app, old_proof)
        now_quotes = pending(new, proof)
        if not route and (old_quotes & left.keys()) - now_quotes:
            stop("a prior request for review disappeared")
        if not gained and not route:
            if new["review"]["state"] == "rejected":
                stop("a rejection alone is not a positive substitution")
            if set(new["hypothesis_map"]) != set(app["hypothesis_map"]):
                stop("preserve every named hypothesis until the route is reviewed")
            for key in outstanding.keys() - left.keys():
                replacement = new["hypothesis_map"][key]
                ref = replacement.get("evidence", {})
                excerpt = ref.get("excerpt", "")
                quote = "> " + outstanding[key]
                if not (ref.get("path") == guard.ARGUMENT and quote in excerpt.splitlines()
                        and excerpt in proof and excerpt.partition(quote)[2].strip()):
                    stop(f"{key} needs its exact quoted §7 substitution in pinned evidence")
                bound.append(key)
            proposals = sorted(now_quotes - old_quotes)
    if gained:
        return "accepted application", sorted(gained)
    if route:
        return "reviewed route change", route
    if bound or proposals:
        return "proposed substitution", sorted(set(bound + proposals))
    # After the first step apply already proved results, then wait for review.
    ready = {r["target"] for r in plan(before, prior, old_proof)["frontier"]
             if r["next"] == "apply existing proof"}
    supplied = [a["id"] for a in after["applications"].values()
                if a["obligation"] in ready and a["id"] not in before["applications"]
                and a["review"]["state"] == "proposed" and not assumptions(a)
                and all(b["obligation"] in current["closed"] for b in a["hypothesis_map"].values()
                        if "obligation" in b)]
    if supplied:
        return "proposed application", sorted(supplied)
    stop("no physical input removed or submitted for review, no accepted application or new reviewed exclusion")


def changed_ranges(before, after):
    """Source line numbers in the new file, including edits inside existing proofs."""
    matcher = SequenceMatcher(None, before.splitlines(), after.splitlines(), autojunk=False)
    return [(i + 1, j) for tag, _, _, i, j in matcher.get_opcodes() if tag != "equal" and i < j]


def parse_audit(output, changes):
    reached, detached, specialization = [], [], None
    for line in output.splitlines():
        if line.startswith("GR_REMAINS "):
            names = line.split(" ", 1)[1].removeprefix("#[").removesuffix("]")
            specialization = [name.rsplit(".", 1)[-1] for name in names.split(", ") if name]
        if line.startswith("GR_USED "):
            reached.append(line.split(" ", 1)[1])
        if line.startswith("GR_PRIOR "):
            name, lo, hi = line[len("GR_PRIOR "):].rsplit(" ", 2)
            if any(start <= int(hi) and int(lo) <= end for start, end in changes):
                detached.append(name)
    if "GR_CHECKED " + ROOT_THEOREM not in output.splitlines() or ROOT_THEOREM not in reached:
        stop("the Lean consumer was not checked")
    if detached:
        stop("changed Lean proofs outside the consumer: " + ", ".join(sorted(detached)))
    return {"consumer": ROOT_THEOREM, "uses": sorted(reached),
            "remaining_inputs": (["Limits", "Admission", "Work"] if specialization is None else specialization),
            "specialized": specialization is not None,
            "scope": "conditional on Limits, Admission and Work", "scientific_promotion": False}


def lean(root, base=None):
    """Compile the real §7 producer and the single consumer, in a private directory."""
    package = root / "03_FORMALIZATION"
    source = (root / guard.LEAN).read_text(encoding="utf-8")
    changes = []
    consumer = (root / CONSUMER).read_text(encoding="utf-8")
    prior = None
    if base:
        revision = guard.revision(root, base)
        previous = guard.git(root, "cat-file", "blob", revision + ":" + guard.LEAN)
        changes = changed_ranges(previous, source)
        if guard.git(root, "ls-tree", "--name-only", revision, "--", CONSUMER):
            old = guard.git(root, "cat-file", "blob", revision + ":" + CONSUMER)
            if old != consumer and "realization" in old:
                prior = compile_audit(package, previous, old, [])
    result = compile_audit(package, source, consumer, changes)
    if prior and not set(result["remaining_inputs"]) <= set(prior["remaining_inputs"]):
        stop("the Lean realization restored a previously removed input")
    return result


def compile_audit(package, source, consumer, changes):
    with tempfile.TemporaryDirectory(prefix="gr-finish-") as tmp:
        # Do not leave .oleans in the proof directory or accept an old consumer from Lake.
        paths = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"], cwd=package, text=True)
        env = dict(os.environ, LEAN_PATH=tmp + os.pathsep + paths.strip())
        checker = (package.parent / CHECK).read_text(encoding="utf-8")
        for path, text in ((guard.LEAN, source), (CONSUMER, consumer), (CHECK, checker)):
            file = Path(tmp) / Path(path).name
            file.write_text(text, encoding="utf-8")
            args = ["lean", "--root=" + tmp]
            if path != CHECK:
                args += ["-o", str(file.with_suffix(".olean"))]
            proc = subprocess.run([*args, str(file)], cwd=package, env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8")
            if proc.returncode:
                stop(f"Lean failed in {path}\n{proc.stdout[-4000:]}")
        return parse_audit(proc.stdout, changes)


def checkpoint(root, paths, old, new, *, strict=False):
    """Apply the same rule to the index, a commit and the PR merge candidate."""
    # Local import keeps the historical §7 guard usable on its own.
    from gr_assembly import evaluate, load

    outside = {"decision": "outside", "scientific_promotion": False}
    research = {p for p in paths if protects(p)}
    if strict:
        research.update(guard.science(paths))
    if CONSUMER in paths and old(CONSUMER):
        research.add(CONSUMER)
    if not research and not {guard.INTAKE, CONTRACT, SCOPE}.intersection(paths):
        return outside
    if SCOPE in paths:
        stop("the A–D statement is fixed for this route. Do not move it during the proof.")
    before = load(root, read=old)
    after = load(root, read=new) if {guard.INTAKE, CONTRACT}.intersection(paths) else before
    if locked_scope(before) != locked_scope(after):
        stop("changing the GR target or its prerequisites is not a proof step")
    if not research and guard.INTAKE not in paths:
        return outside
    app = before["applications"].get(APPLICATION)
    prior, current = evaluate(before), evaluate(after)
    reviewed = (guard.reviewed_changes(after, json.loads(old(guard.INTAKE)), json.loads(new(guard.INTAKE)))
                if guard.INTAKE in paths else [])
    if not research and not reviewed and (prior["closed"] & ancestors(before)) == (current["closed"] & ancestors(after)):
        # Leave other owners' intake alone. An added application aimed at the
        # same target is not an escape from the fixed set of hypotheses.
        if not app:
            return outside
        def relevant(m):
            # A review may reject an unsuccessful proposal without claiming progress.
            return {a["id"]: ({k: v for k, v in a.items() if k not in ("review", "_accepted")},
                              m["results"][a["result"]]["hypotheses"])
                    for a in m["applications"].values() if a["obligation"] == app["obligation"]}
        if relevant(before) == relevant(after):
            return outside
    if not strict and guard.INTAKE in paths and prior["closed"] - current["closed"]:
        from gr_withdrawal import is_withdrawal
        if isinstance(old, guard.GitTree) and is_withdrawal(root, old.rev, new.rev):
            return {"decision": "withdrawal", "lost": sorted(prior["closed"] - current["closed"]),
                    "scientific_promotion": False}
    previous, old_proof = guard.parts(old(guard.ARGUMENT))
    remaining, proof = guard.parts(new(guard.ARGUMENT))
    if len(remaining) > len(previous):
        stop("the authored list of physical assumptions grew")
    decision, ids = advance(before, after, prior, current, old_proof, proof, reviewed)
    if research:
        if guard.ARGUMENT not in paths:
            stop("a separate calculation did not change §7")
        if decision == "proposed substitution":
            additions = set(proof.splitlines()) - set(old_proof.splitlines())
            if not any(line.strip() and not line.lstrip().startswith(">") for line in additions):
                stop("an input quotation alone is not a derivation")
        # Only a validated change of route can override the authored order.
        reviewed_step = ids if decision in ("accepted application", "reviewed route change") else ()
        typed = CONSUMER in research and guard.changed_check(old(CONSUMER), new(CONSUMER), CONSUMER)
        guard.assess(paths, old, new, reviewed=reviewed_step, typed_replay=typed,
                     proposed=decision in ("proposed substitution", "proposed application"))
    return {"decision": decision, "inputs": ids, "remaining": list(remaining),
            "scientific_promotion": False}
