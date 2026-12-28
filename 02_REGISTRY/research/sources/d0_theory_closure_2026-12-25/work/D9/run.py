"""Reproduce the deterministic finite parts of the D9 proof."""

from pathlib import Path
import subprocess
import sys


def main():
    here = Path(__file__).resolve().parent
    for filename in (
        "check_geometry.py",
        "check_corners.py",
        "check_range.py",
        "check_normal.py",
        "check_hodge.py",
        "check_projection.py",
        "check_metric.py",
        "check_tail_free.py",
        "check_tail_counter.py",
        "check_compact_threshold.py",
        "check_two_sides.py",
        "check_one_side.py",
        "check_one_four.py",
        "check_six.py",
        "check_one_mark.py",
        "check_late_bit.py",
        "check_three_grids.py",
        "check_sum.py",
        "check_rare.py",
        "check_levels.py",
        "check_smoothed.py",
        "check_old_pressure.py",
        "check_nostore.py",
        "check_current.py",
        "check_alternating.py",
        "check_no_phi.py",
        "check_observed.py",
        "check_open_loss.py",
        "check_closed_cost.py",
        "check_one_net.py",
        "check_flat_closed.py",
        "check_two_closed.py",
        "check_mean.py",
        "check_shear_archive.py",
        "check_slabs.py",
        "check_secant.py",
        "check_volume.py",
        "check_mixed.py",
        "check_layer.py",
        "check_layer_int.py",
        "check_boxing.py",
        "check_nullbox.py",
        "check_skew_sum.py",
        "check_pair.py",
        "check_unit.py",
        "check_two_weights.py",
        "check_six_flux.py",
        "check_unit_filter.py",
        "check_flux_edges.py",
        "check_flux_tensor.py",
        "check_flux_diag.py",
        "check_majority.py",
        "check_two_legs.py",
        "check_return_vote.py",
        "check_discrimination.py",
    ):
        print(f"--- {filename} ---", flush=True)
        subprocess.run([sys.executable, "-B", str(here / filename)], check=True)


if __name__ == "__main__":
    main()
