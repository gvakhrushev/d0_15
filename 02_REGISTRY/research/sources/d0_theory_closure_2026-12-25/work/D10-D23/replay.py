"""Д10–23. Сверка с опубликованными выводами.

python3 -B replay.py                    # own scripts
python3 -B replay.py --sources          # checks at fixed Git revisions
python3 -B replay.py --sources C8 B54   # selected checks only
"""
import argparse
from difflib import unified_diff
from io import BytesIO
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
SRC = Path("02_REGISTRY/research/sources")
WORK = SRC / "d0_theory_closure_2026-12-25/work"
ORIGINAL = SRC / "d0_gr_2026-11-18"
C2 = "e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1"
B = "1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d"
PINS = {
    "C3": "4e53f21cf9e0b1cf4182ecc4f27805a554a8ad4e",
    "B44-front": "10473096d7d5a4037a7323f9b32cb663e3e58952",
    "D3": "c45ad6b7a3ab63a08a99acf385cb67ab9158c2d2",
    "D4": "d077c93ef51f49bbad3fa151b757c50c87282f7e",
    "D8": "a8c8f1c8919c4c789d75951cf5ec6b5aa01c1e83",
    "D9": "0f73f320f9508af5d4d712022e1c14826837f983",
    "C8": "b009996418bd942fb4d9a719fb8e53e2a0d94033",
    "C12": "3fde3b4fa5fdbe8c818b40dfd8cf8c94d0e0146b",
    "B54": B,
    "B46": B,
}
LOCAL = {
    "scalar_sum": "loop/check_scalar_sum.py",
    "one_origin": "loop/check_one_origin.py",
    "total_drift": "loop/check_total_drift.py",
    "three_totals": "loop/check_three_totals.py",
    "calibrated": "loop/check_calibrated.py",
    "fixed_a": "roles/check_fixed_a.py",
    "two_ends": "loop/check_two_ends.py",
    "two_signs": "roles/check_two_signs.py",
    "one_order": "roles/check_one_order.py",
    "walsh": "wave_planes/check_walsh.py",
    "availability": "roles/check_availability.py",
    "form_six_energy": "wave_planes/check_form_six_energy.py",
    "form_six_weak": "wave_planes/check_form_six_weak.py",
    "form_regular": "wave_planes/check_form_regular.py",
    "distance": "loop/check_distance.py",
    "contracted": "loop/check_contracted.py",
    "form_six": "wave_planes/check_form_six.py",
    "form_tangent": "wave_planes/check_form_tangent.py",
    "form_fixed": "wave_planes/check_form_fixed.py",
    "form_packet": "wave_planes/check_form_packet.py",
    "raised": "loop/check_raised.py",
    "origin_row": "loop/check_origin_row.py",
    "parity": "loop/check_parity.py",
    "slice_filter": "loop/check_slice_filter.py",
    "one_bit": "loop/check_one_bit.py",
    "gaps": "loop/check_gaps.py",
    "form_window": "wave_planes/check_form_window.py",
    "form_nest": "wave_planes/check_form_nest.py",
    "form_gauge": "wave_planes/check_form_gauge.py",
    "form_limit": "wave_planes/check_form_limit.py",
    "few_sources": "roles/check_few_sources.py",
    "directions": "price/check_directions.py",
    "one_table": "roles/check_one_table.py",
    "occupied": "roles/check_occupied.py",
    "return": "price/check_return.py",
    "first_cube": "wave_planes/check_first_cube.py",
    "orbit_small": "wave_planes/check_orbit_small.py",
    "finite_moments": "loop/check_finite_moments.py",
    "dissipation": "loop/check_dissipation.py",
    "local_price": "loop/check_local_price.py",
    "hidden": "loop/check_hidden.py",
    "one_meter": "loop/check_one_meter.py",
    "order_drift": "loop/check_order_drift.py",
    "iterate": "wave_planes/check_iterate.py",
    "missing": "wave_planes/check_missing.py",
    "wave_planes": "wave_planes/check_wave_planes.py",
    "curl_rate": "mixed_identity/check_curl_rate.py",
    "local_split": "mixed_identity/check_local_split.py",
    "boost": "stationary_law/check_boost.py",
    "scale_check": "loop/check_scale_check.py",
    "one_net": "loop/check_one_net.py",
    "three_moments": "stationary_law/check_three_moments.py",
    "shift": "stationary_law/check_shift.py",
    "all_shift": "stationary_law/check_all_shift.py",
    "full_s": "loop/check_full_s.py",
    "one_level": "loop/check_one_level.py",
    "origin": "roles/check_origin.py",
    "spatial": "path_contact/check_spatial.py",
    "tetra": "path_contact/check_tetra.py",
    "time_so3": "path_contact/check_time_so3.py",
    "one_start": "one_start/check.py",
    "contact": "role_contact/check.py",
    "path_contact": "path_contact/check.py",
    "capacity": "path_contact/check_capacity.py",
    "trace": "mixed_identity/check_trace.py",
    "phases": "role_phases/check.py",
    "roles": "roles/check_roles.py",
    "order": "role_audit/check_order.py",
    "two": "roles/check_two.py",
    "independence": "roles/check_independence.py",
    "visible": "role_check/check_roles.py",
    "dimension": "dimension/check.py",
    "price": "price/check_price.py",
    "price_corners": "price_corners/check.py",
    "loop": "loop/check_loop.py",
    "edges": "loop/check_edges.py",
    "sparse": "loop/check_sparse.py",
    "covariance": "bianchi/check_covariance.py",
    "issued": "bianchi/check_covariance.py",
    "jumps": "review_loop/check_review.py",
    "probes": "probes/check_probes.py",
    "equal": "probes_check/check_equal.py",
    "frame_rows": "frame_rows/check_rows.py",
    "relative": "relative/check.py",
    "mixed": "mixed_identity/check.py",
    "passive_transfer": "mixed_identity/check_transfer.py",
    "free": "mixed_identity/check_free.py",
    "passive_axes": "passive_axes/check.py",
    "stationary": "stationary/check_passive.py",
    "mass": "mass/check.py",
    "refinement": "refinement/check_refinement.py",
    "referee": "referee/check_referee.py",
    "paths": "path_test/check_paths.py",
    "transfer": "stationary_transfer/check.py",
    "law": "stationary_law/check.py",
    "scale": "stationary_law/check_scale.py",
    "corners": "stationary_law/check_corners.py",
    "ricci": "stationary_law/check_ricci.py",
    "depth": "stationary_law/check_depth.py",
    "children": "stationary_law/check_children.py",
    "radical": "stationary_law/check_radical.py",
    "null_row": "stationary_law/check_null_row.py",
    "average": "stationary_law/check_average.py",
    "name_bit": "loop/check_name_bit.py",
    "two_lines": "loop/check_two_lines.py",
    "one_source": "roles/check_one_source.py",
    "odd": "odd/check_odd.py",
    "twenty_four": "odd/check_twenty_four.py",
    "edge": "probes_edge/check_edge.py",
    "scales": "stationary_scales/check.py",
    "shell": "role_shell/check_shell.py",
    "bridge": "role_bridge/check_bridge.py",
    "axes": "axes/check.py",
    "axes_symbol": "long_audit/check.py",
}
# Targeted replays only. D3/integration.py inspects another set of Git refs.
CHOICES = {
    "C3": "angular inward rewave lags surface four exposure variance nested difference slowname gauss ringwork ripple storage static uniform beam excess",
    "B44-front": "dimension d3 d3b anti gain balance null_front s_bridge window mass readers dial corners readout lines twins curved_raw raw_twins raw_zero recovery units versions one_grid closed mean trace pairs anchors metric corner_price",
    "D3": "audit calibration mark neutral nine pulses saturation single_pair slab zero line shell faces one_bit direction spread spread_rows",
    "D4": "one_order mass_data mass_rows same_mass motion dust curl two_curls winding packets axial div transverse positive diagonal orbit cycles circle rest quotient levels one_div critical planes sign morrey orbit_step time_shift dini series six no_axis capacity frame_split continuous below band metric_band sample_planes log_band pairs",
    "D8": "calibration static static_law words blind bianchi impulse_shear one_name "
          "charge signal rosen burnett stored_temporal stored_transfer stored_wave regular resonance critical "
          "addresses diagonal_counter longitudinal subcritical three golden trap "
          "direction average sharp orders pair after active one_question center refusal polar four_torus four_symbols four_singular four_rank four_recoding "
          "pressure_id pressure negative_second negative_raw single response angular_response one_square drift trace same_price repeated_bit ray square_sum curlfree curlwave curlwave_raw first_slice "
          "price_null contact thin axis_lift alphabet flux_cut free_mask",
    "D9": "metric tail_free tail_counter compact_threshold two_sides one_side one_four six one_mark late_bit sum three_grids rare levels "
          "smoothed old_pressure nostore current alternating no_phi observed open_loss closed_cost one_net flat_closed two_closed mean shear_archive secant slabs volume "
          "mixed layer layer_int boxing nullbox skew_sum pair unit two_weights six_flux unit_filter flux_edges flux_tensor flux_diag",
    "C8": "plane_repair dual_plane stored_curl mixed_curl period_three gauge_peaks ring cubic_faces raw_scale rate all_waves zero_rate",
    "C12": "check",
    "B54": "odd",
    "B46": "exact step",
}


def archive(root, revision, paths):
    # No checkout, network access, or extraction of links.
    data = subprocess.check_output(
        ["git", "archive", "--format=tar", revision, "--", *map(str, paths)],
        cwd=next(p for p in HERE.parents if (p / '.git').exists())
    )
    with tarfile.open(fileobj=BytesIO(data), mode="r:") as bundle:
        for member in bundle:
            path = Path(member.name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(path)
            if member.isfile():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(bundle.extractfile(member).read())


def obtain(root, name):
    paths = [WORK / name]
    if name in ("C12", "C8"):
        paths.append(WORK / "B4-09")
    if name in ("B44-front", "D3", "D8", "D9"):
        paths.append(ORIGINAL)
    if name == "B46":
        paths.extend(WORK / f"B{i}" for i in (14, 31, 41, 42))
    if name == "D4":
        archive(root, C2, [WORK / "C2/c2_symbol.py"])
    archive(root, PINS[name], paths)
    return root / WORK / name


def reference(where, name, label):
    if name == "C3":
        script = f"exchange_{label}.py"
        full = (where / "exchange_output.txt").read_text()
        report = full.split(f"== {script} ==\n", 1)[1]
        return script, report.split("== exchange_", 1)[0]
    if name in ("D8", "D9"):
        script = f"check_{label}.py"
        full = (where / "OUTPUT.txt").read_text()
        block = full.split(f"--- {script} ---\n", 1)
        if len(block) != 2:
            raise ValueError(f"Missing {script} in OUTPUT.txt")
        if name == "D8" and label == "four_recoding":
            # The driver includes twenty nested reports at this pin.
            end = ("Executed all contraction and elimination checks. "
                   "See the statements for coefficient comparisons.\n")
            section, sep, rest = block[1].partition(end)
            if not sep or section.count(".py ---\n") != 20 or not rest.startswith("--- check_"):
                raise ValueError("Incomplete list of sub-reports")
            return script, section + sep
        return script, re.split(r"^--- .*?\.py ---\n", block[1], maxsplit=1, flags=re.M)[0]
    if name == "B44-front":
        script = f"check_{label}.py"
    elif name in ("B54", "B46"):
        script = f"{label}_check.py"
    else:
        script = f"{label}.py"
    outputs = [p for p in (where / f"{label}_{suffix}.txt"
                           for suffix in ("expected", "output")) if p.is_file()]
    if len(outputs) != 1:
        raise ValueError((name, label, outputs))
    return script, outputs[0].read_text()


def check(where, script, extra, expected, label, trim=False):
    env = dict(os.environ, PYTHONHASHSEED="0", OPENBLAS_NUM_THREADS="1",
               PYTHONIOENCODING="utf-8", OMP_NUM_THREADS="1")
    env.pop("PYTHONOPTIMIZE", None)
    if label in ("D3/one_bit", "D3/direction", "D3/spread_rows"):
        # The owner loads the pinned D8 issuers or D4 counter via git show.
        env["GIT_DIR"] = subprocess.check_output(
            ["git", "rev-parse", "--absolute-git-dir"], cwd=HERE, text=True
        ).strip()
    process = subprocess.run([sys.executable, "-B", script, *extra], cwd=where,
                             env=env, stdout=subprocess.PIPE, encoding="utf-8")
    result = process.stdout
    if trim:  # Same formatting as the upstream D8 runner.
        result = result.rstrip() + "\n"
    if process.returncode == 0 and result == expected:
        print(f"{label} — совпало", flush=True)
        return True
    print(f"{label} — расхождение, код {process.returncode}", file=sys.stderr)
    sys.stderr.writelines(unified_diff(expected.splitlines(True), result.splitlines(True),
                                        fromfile="expected", tofile=label, n=1))
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", action="store_true", help=" ".join(PINS))
    parser.add_argument("names", nargs="*", help=" ".join(LOCAL))
    args = parser.parse_args()
    menu = PINS if args.sources else LOCAL
    names = list(dict.fromkeys(args.names or menu))
    if any(name not in menu for name in names):
        parser.error("Choose from " + ", ".join(menu))
    failed = []
    for name in names:
        if not args.sources:
            script = HERE / LOCAL[name]
            extra = ["--issued"] if name == "issued" else []
            report = {"issued": "issued_expected.txt", "two": "two_expected.txt",
                      "independence": "independence_expected.txt",
                      "origin": "origin_expected.txt",
                      "spatial": "spatial_expected.txt",
                      "tetra": "tetra_expected.txt",
                      "time_so3": "time_so3_expected.txt",
                      "one_level": "one_level_expected.txt",
                      "full_s": "full_s_expected.txt",
                      "one_net": "one_net_expected.txt",
                      "three_moments": "three_moments_expected.txt",
                      "shift": "shift_expected.txt",
                      "all_shift": "all_shift_expected.txt",
                      "boost": "boost_expected.txt",
                      "scale_check": "scale_check_expected.txt",
                      "curl_rate": "curl_rate_expected.txt",
                      "local_split": "local_split_expected.txt",
                      "wave_planes": "wave_planes_expected.txt",
                      "missing": "missing_expected.txt",
                      "iterate": "iterate_expected.txt",
                      "order_drift": "order_drift_expected.txt",
                      "one_meter": "one_meter_expected.txt",
                      "hidden": "hidden_expected.txt",
                      "local_price": "local_price_expected.txt",
                      "dissipation": "dissipation_expected.txt",
                      "finite_moments": "finite_moments_expected.txt",
                      "first_cube": "first_cube_expected.txt",
                      "orbit_small": "orbit_small_expected.txt",
                      "return": "return_expected.txt",
                      "occupied": "occupied_expected.txt",
                      "one_table": "one_table_expected.txt",
                      "few_sources": "few_sources_expected.txt",
                      "directions": "directions_expected.txt",
                      "form_window": "form_window_expected.txt",
                      "form_nest": "form_nest_expected.txt",
                      "form_gauge": "form_gauge_expected.txt",
                      "form_limit": "form_limit_expected.txt",
                      "one_bit": "one_bit_expected.txt",
                      "gaps": "gaps_expected.txt",
                      "origin_row": "origin_row_expected.txt",
                      "parity": "parity_expected.txt",
                      "slice_filter": "slice_filter_expected.txt",
                      "raised": "raised_expected.txt",
                      "form_tangent": "form_tangent_expected.txt",
                      "form_fixed": "form_fixed_expected.txt",
                      "form_packet": "form_packet_expected.txt",
                      "form_six": "form_six_expected.txt",
                      "contracted": "contracted_expected.txt",
                      "distance": "distance_expected.txt",
                      "form_six_energy": "form_six_energy_expected.txt",
                      "form_six_weak": "form_six_weak_expected.txt",
                      "form_regular": "form_regular_expected.txt",
                      "availability": "availability_expected.txt",
                      "walsh": "walsh_expected.txt",
                      "one_order": "one_order_expected.txt",
                      "two_signs": "two_signs_expected.txt",
                      "two_ends": "two_ends_expected.txt",
                      "fixed_a": "fixed_a_expected.txt",
                      "one_origin": "one_origin_expected.txt",
                      "total_drift": "total_drift_expected.txt",
                      "three_totals": "three_totals_expected.txt",
                      "calibrated": "calibrated_expected.txt",
                      "scalar_sum": "scalar_sum_expected.txt",
                      "scale": "scale_expected.txt",
                      "corners": "corners_expected.txt",
                      "ricci": "ricci_expected.txt",
                      "depth": "depth_expected.txt",
                      "children": "children_expected.txt",
                      "radical": "radical_expected.txt",
                      "null_row": "null_row_expected.txt",
                      "average": "average_expected.txt",
                      "name_bit": "name_bit_expected.txt",
                      "two_lines": "two_lines_expected.txt",
                      "one_source": "one_source_expected.txt",
                      "edges": "edges_expected.txt",
                      "sparse": "sparse_expected.txt",
                      "free": "free_expected.txt",
                      "trace": "trace_expected.txt",
                      "capacity": "capacity_expected.txt",
                      "passive_transfer": "transfer_expected.txt",
                      "twenty_four": "twenty_four_expected.txt"}
            expected = script.with_name(report.get(name, "expected.txt"))
            if not check(script.parent, script.name, extra, expected.read_text(), name):
                failed.append(name)
            continue
        print(name, PINS[name], flush=True)
        try:
            with TemporaryDirectory(prefix="d0-read-") as temp:
                where = obtain(Path(temp), name)
                for label in CHOICES[name].split():
                    script, expected = reference(where, name, label)
                    if not check(where, script, [], expected, name+"/"+label, name == "D8"):
                        failed.append(name+"/"+label)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(exc, file=sys.stderr)
            failed.append(name)
    if failed:
        raise SystemExit("Не воспроизведены " + ", ".join(failed))
    print("Конечные расчёты сверены. Необходимость предпосылок из этого не следует.")


if __name__ == "__main__":
    main()
