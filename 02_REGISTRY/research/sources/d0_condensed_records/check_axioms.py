#!/usr/bin/env python3
"""Report and check #print axioms on the just-built RecordTransfer import."""

import fcntl
from pathlib import Path
import re
import subprocess

FORMAL = Path(__file__).resolve().parents[4] / "03_FORMALIZATION"
PREFIX = "D0.Condensed.Records."
NAMES = """
continuous_readout_iff continuous_family_iff minimal_refinement profile_criteria
future_criteria verified_answers_iff beta_B beta_embed continuous_embed prefix_stage
actual_residue_control no_common_stage archive_profile_eq_iff continuous_liftDrop
cutEquiv cut_refine parse_decompose tape_parse goldenEquiv cut_eq_iff_tape
cost_last continuous_z range_z
cut_range adjacent label_separation read_record limitHomeo probe_naturality
no_reverse no_continuous_label selector_injective selector_discontinuous
step_pack interpretation transfer archive_verified archive_transfer archive_stage_programs
actual_profile sameAnswers_iff all_budgets_iff continuous_clipped clipped_visible
clipped_not_shift identity_control visible_transfer visible_first_stage last_lift first_stage_iff profile_eq_iff archive_memory_iff neither_diagram threshold_three sharp_bit
minimax label_budget sensor_iff archive_label_budget archive_sharp_bit small_budget
noisy_archive_transfer run_decoded noisy_run_archive discrete_z precision_depth no_coordinate_stage
""".split()
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def main():
    expected = [PREFIX + name for name in NAMES]
    source = "import D0.Condensed.RecordTransfer\n"
    source += """open D0.Condensed.Records
#guard parse (code (put true (put false allA))) 1 == false
#guard parse (code (put false (put true allB))) 1 == true
#guard play [false] [] == some false
#guard play [false] [(), ()] == none
#guard (show Option Bool from wordReader.profile [true, false] [()] ()) == some false
#guard (show Option Bool from wordReader.profile [true, false] [(), (), ()] ()) == none
"""
    source += "".join(f"#print axioms {name}\n" for name in expected)
    with (FORMAL / ".lake/d0-task-build.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = subprocess.run(["lake", "env", "lean", "--stdin"], cwd=FORMAL,
                                input=source, text=True, stdout=subprocess.PIPE)
    print(result.stdout, end="")
    result.check_returncode()
    rows = re.findall(r"'([\w.]+)' (?:does not depend on any axioms|"
                      r"depends on axioms:\s*\[([^\]]*)\])", result.stdout)
    if [name for name, _ in rows] != expected:
        raise SystemExit("Missing or unexpected #print axioms output")
    for name, body in rows:
        extra = {a.strip() for a in body.split(",") if a.strip()} - ALLOWED
        if extra:
            raise SystemExit(f"Unexpected axioms for {name}: {sorted(extra)}")
    print(f"{len(rows)} declarations checked against {sorted(ALLOWED)}")


if __name__ == "__main__":
    main()
