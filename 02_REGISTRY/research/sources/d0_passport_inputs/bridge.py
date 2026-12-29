"""Compile the actual bridge in an empty module directory, then import and test it."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

from inputs import HERE, LEAN, MODULE, PROJECT, ROOT, THEOREMS, read, require

NAMES = [MODULE + "." + name for name in sorted(set(THEOREMS.values()) | {
    "auxiliary_extension_does_not_add_core_physics", "constrained_embedding_preserves_constraint"
})] + ["D0Audit.Passport." + k for k in ("values", "witness", "affine_offset")]


def versions(raw):
    text = raw.decode()
    yield "original", raw
    yield "comments", "".join("-- " + line for line in text.splitlines(keepends=True)).encode()
    # These changes keep the article and all status tokens intact.
    decl = "nonreciprocal_active_dynamics_has_formalism_bridge"
    statement = "Jsymp * Jsymp = (-1 : Matrix (Fin 2) (Fin 2) Int)"
    before = "theorem " + decl + " :\n    " + statement + " := by decide"
    for name, old, new in [
        ("dimensions", "⟨3, 3, 3, BridgeStatus.passport⟩", "⟨3, 4, 4, BridgeStatus.passport⟩"),
        ("proposition", before, "theorem " + decl + " : True := by trivial"),
        ("assumption", before, "axiom " + decl + " : " + statement),
    ]:
        require(text.count(old) == 1, "unexpected edit target " + name)
        yield name, text.replace(old, new).encode()


def environment():
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    env["LEAN_PATH"] = subprocess.check_output(
        ["lake", "env", "printenv", "LEAN_PATH"], cwd=PROJECT, text=True, env=env).strip()
    return env


def compile_and_read(raw, env):
    """Return a stage and an explanation. Each trial recompiles the sole provider."""
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        local = dict(env, LEAN_PATH=str(root) + os.pathsep + env["LEAN_PATH"])
        src = root / "AuditedPassport.lean"
        src.write_bytes(raw)
        consumer = root / "Inspect.lean"
        consumer.write_text((HERE / "Inspect.lean").read_text() + "\n" +
                            "".join(f"#print axioms {key}\n" for key in NAMES))
        for stage, path in (("provider", src), ("consumer", consumer)):
            cmd = ["lean", "-DwarningAsError=true", "-R", str(root),
                   "-o", str(path.with_suffix(".olean")), str(path)]
            result = subprocess.run(cmd, cwd=PROJECT, env=local, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, timeout=300)
            if result.returncode:
                return stage, result.stdout.replace(str(root), "<scratch>")
        for name in NAMES:
            quoted = re.escape("'" + name + "'")
            found = re.findall(quoted + r" depends on axioms:\s*\[([^\]]*)\]", result.stdout)
            none = result.stdout.count(f"'{name}' does not depend on any axioms")
            if len(found) + none != 1:
                return "axioms", "missing or duplicate report for " + name
            if found:
                extra = set(re.split(r",\s*", found[0])) - {"propext", "Classical.choice", "Quot.sound"}
                if extra:
                    return "axioms", name + " uses " + ", ".join(sorted(extra))
        return "verified", f"{len(NAMES)} typed declarations"


def audit(mutations=False):
    source = read(ROOT, LEAN)
    env = environment()
    expected = {"original": "verified", "comments": "consumer", "dimensions": "consumer",
                "proposition": "consumer", "assumption": "axioms"}
    results = {}
    for name, raw in versions(source):
        if not mutations and name != "original":
            break
        stage, msg = compile_and_read(raw, env)
        require(stage == expected[name], f"{name} failed at {stage}\n{msg}")
        if stage == "consumer":
            require("error" in msg.lower(), "missing Lean diagnostic")
        if stage == "axioms":
            require("nonreciprocal_active_dynamics_has_formalism_bridge" in msg, msg)
        results[name] = stage
        print(name, stage, msg.splitlines()[0], flush=True)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mutations", action="store_true")
    audit(parser.parse_args().mutations)
