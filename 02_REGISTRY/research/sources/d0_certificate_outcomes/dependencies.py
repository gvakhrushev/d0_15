"""Read-only comparison of explicit imports among flat 04_CERTIFICATES/*.py files.

Includes imports inside functions and conditionals, regardless of reachability.
Excludes dynamic imports, other directories, data and third-party libraries.
This never imports the inspected programs. Entry points are checked by inventory.
"""
import ast
import hashlib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
KNOWN = {"gw_protocols.py": "6dde9fe84f7ae02c3322dfddc082a6d1fa8137a625dadebce5c4823a54e0def8"}

# git show 1cc7a6992de75eafaacb1e1072604421b3f9aca2:04_CERTIFICATES/<name>
# Dependency -> (SHA-256 of bytes, direct importing files). The original edges
# survive even if an intermediate file is later missing or loses its imports.
BASE = {
    "cert_runtime.py": (
        "dd2cf1d036dff336c753ec402cbd91f709d27aa9c25ea65caa21d45540ff8ef2",
        "gw_protocols.py qso_levels.py vp_archive_heat_trace_weyl_dimension.py "
        "vp_archive_seam_curvature_action.py vp_archive_variational_field_equation.py "
        "vp_archive_weak_field_poisson.py vp_cosmology_entropy_flow_likelihood.py "
        "vp_critical_collapse_dss_echo_lattice.py vp_d0_redshift_drift_direct.py "
        "vp_finite_mincut_holographic_entropy.py vp_ftheory_lw2016_chiral_recombination_layer.py "
        "vp_ftheory_lw2016_d0_filter.py vp_ligo_discovery_negative_control.py "
        "vp_phi_qso_redshift_levels_desi_dr1.py vp_phi_qso_redshift_levels_sdss_dr16q.py "
        "vp_phi_step_h_desi_dr2.py vp_qnm_delta0_overtone_ladder.py "
        "vp_redshift_drift_expansion_coupled.py vp_si_calibration_boundary.py "
        "vp_spectral_action_eh_coefficient.py"),
    "comparison_statistics.py": (
        "e586e59657ad059a70cd410d863e297aa24d7ff2780c8400cae8bcd1ca22e5d7",
        "vp_compositional_statistics_and_native_size.py "
        "vp_preparation_factorization_and_finite_cost.py vp_step_two_and_line_count_nogo.py "
        "vp_typed_ladder_centering_and_two_channel_weld.py vp_typed_memory_and_atomicity.py"),
    "golden_arithmetic.py": (
        "198895e9575f4523ec3c6fe38c63d672917981bcf5b556242718160b74da52d6",
        "vp_alpha_alg_closed.py vp_charged_lepton_transfer_certificate.py vp_delta_alpha_exact.py "
        "vp_delta_alpha_seam_closed.py vp_gauge_mass_gap_plaquette.py "
        "vp_golden_readout_symmetrization.py vp_ktheory_gap_labels_finite.py vp_mass_chain_alpha.py "
        "vp_neutrino_mass_passport.py vp_phason_thawing.py vp_phason_wde_z_map_owner.py "
        "vp_phason_wz_explicit_function.py vp_phi_cylinder_trace_unique.py vp_pi0_discrete_angle.py "
        "vp_pmns_baseline_correction.py vp_sturmian_refinement_discharge_nogo.py"),
    "gw_protocols.py": (
        "21117e34a68cdb7b0b561d648cf6c57cabc55c9e8fb4aee5bce08a1c2a66ef6d",
        "vp_echo_no_detection_overclaim.py vp_echo_passport_negative_controls.py "
        "vp_horizon_hum_empirical_passport.py"),
    "qso_levels.py": (
        "ceee59c985c0367070f94bc940be92ffe149cc294b4c41e68915174aa5786ee0",
        "vp_phi_qso_redshift_levels_desi_dr1.py vp_phi_qso_redshift_levels_sdss_dr16q.py"),
    "scene_history.py": (
        "f8f67e9954e008caeb71fc7b4c6317447f4f60fde2e845f0a8e96295b06cfe94",
        "vp_alpha_seam_location.py vp_vnext_scene_feshbach_compression_owner.py"),
    "sedenion.py": (
        "602c2fa937b8bc2e071781cd9bd8b596def75d03106ccde30808713b85dd635c",
        "vp_sedenion_signed_basis_s3_nogo.py"),
    "vp_archive_heat_trace_expansion_fit.py": (
        "666e0554bfec3ca393928a66b6ac4c518425e9bfb52ab2f98a1c6c2ad74f0cb7",
        "vp_spectral_action_expansion_stability.py"),
    "vp_archive_heat_trace_weyl_dimension.py": (
        "a0f51333215502ffc6673477a0ac0683b656f0af7ccda10e149d30834531e8ef",
        "vp_archive_heat_trace_expansion_fit.py vp_spectral_action_eh_coefficient.py "
        "vp_spectral_action_expansion_stability.py"),
    "vp_archive_seam_curvature_action.py": (
        "0bba8856f9fbf11d8459a5c415b5a4801e35ca0daf570ca896ed4848f40286eb",
        "vp_archive_heat_trace_weyl_dimension.py vp_archive_variational_field_equation.py "
        "vp_archive_weak_field_poisson.py vp_spectral_action_eh_coefficient.py "
        "vp_spectral_action_expansion_stability.py"),
    "vp_archive_variational_field_equation.py": (
        "5aeb8f4ab67e27dae887d62f4f1f94cc5650d9caf284e7a282bedcc133790af6",
        "vp_archive_weak_field_poisson.py vp_spectral_action_eh_coefficient.py "
        "vp_spectral_action_expansion_stability.py"),
    "vp_archive_weak_field_poisson.py": (
        "95cecd4b819caf9d278d0614cf53f1d21df452d7340750be5176612ab5572e6f",
        "vp_spectral_action_eh_coefficient.py"),
    "vp_boundary_dark_survey_driver_kernel.py": (
        "663be1f077eff3344c35bc04b3213d7a107059f531527debfff15ea7774dd874",
        "vp_final_survey_likelihood_and_baryon_form_factor_closure_20260522.py"),
    "vp_connes_distance_geodesic.py": (
        "c049deb62045ff2698bfb04c3d62517184aa605e328608d87545054f6c722d8f",
        "vp_connes_graph_distance_owner.py"),
    "vp_cosmology_entropy_flow_likelihood.py": (
        "66738ebf96355008fd13c19404ff666cf5b709864865c888cb0d245e7c705f9f",
        "vp_si_calibration_boundary.py"),
    "vp_cvft_baryon_spin_flavour_40_56.py": (
        "4e69f41ae1994955b1f306e644364c3dd64d3b05975f45f5b11766dda7f1104b",
        "vp_baryon_40_56_anonymous_poles.py"),
    "vp_cvft_clifford_fock_capacity.py": (
        "750b67ee6571c5941eed6653be3d35beb1b1d9e2e0f850dfa1a95eb80d82fe0a",
        "vp_alpha_mu2_full_ledger.py"),
    "vp_delta_alpha_exact.py": (
        "e98a806dde1cd6d28f90177bbd95f7746fa429f35d785124253be91ddc78e80f",
        "vp_delta_alpha_seam_closed.py"),
    "vp_finite_spin2_wave_operator_concrete.py": (
        "e608d7ffbd0f6a7abde6d3f8bd251e66127bee413f5113cd4f088069cd89477c",
        "vp_noncommutative_solenoid_gravity.py"),
    "vp_frobenius_division_3d.py": (
        "dada0c81ed87d5c7e4ca4d1270e57fd017d5149649b04f4a1c08d33c03db40ac",
        "vp_d0_composition_real_quotient.py"),
    "vp_g_a2_einstein_obstruction.py": (
        "9bd1fd46602df0f96d7ceac2fd7c02d464b3ee1cad9d85625a32825048eb0ba9",
        "vp_fourcolor_horizon_capacity.py"),
    "vp_gap_labeling_d0_tiling_hull.py": (
        "43d637f742f231031963586852c48fb94706ce8ffa58fe5fe260b4fdbdc3f0ec",
        "vp_fibonacci_gap_labeling_owner_edge.py"),
    "vp_global_return_sterility_golden_forcing.py": (
        "2f25dcdc60eba26cb9348c684bd970b27ee8bcfc0ab7707acb72ab38e437fa3e",
        "vp_toral_return_group_origin_of_scene.py"),
    "vp_gravastar_gw_falsifier.py": (
        "838d42c30a670921459b862be5b8556540cd9c9450a116fd22378586ad372681",
        "gw_protocols.py"),
    "vp_higgs_scalar_projector_constructive.py": (
        "91646fe4a9ab10618235b90ca6cfca9993ffde64c98cd71563ad6225ac150f2c",
        "vp_higgs_cube_forcing.py"),
    "vp_inductive_spectral_triple_isometric_leg.py": (
        "96a029db079c00f964667bc2d42bf867287fe2506fcd8875fbd1ff08c0aaece1",
        "vp_inductive_spectral_triple_tower.py"),
    "vp_ktheory_gap_labels_finite.py": (
        "70faf47e61c5bba112e1593588a0fa2b77e0ee8798aa4a3fe0485a63b84bfcb0",
        "vp_fibonacci_gap_labeling_owner_edge.py vp_gap_labeling_d0_tiling_hull.py"),
    "vp_lepton_green_puiseux_operator.py": (
        "440d03f075c96db896e9266d04590976ec338ff692ca925f4439debd305bcd06",
        "vp_charged_lepton_transfer_certificate.py"),
    "vp_lepton_indirect_coefficient_owner.py": (
        "409f046607662f6be5a21f4bebd746c80028b68b52efaf1c71b8184e7c224e15",
        "vp_lepton_green_puiseux_scout.py"),
    "vp_lepton_puiseux_uniqueness_obstruction.py": (
        "794cdd72bc52e428655855320d84215b71af58ab3386a39cca6adfc2d695d45b",
        "vp_lepton_green_puiseux_operator.py vp_lepton_raw_graph_coefficient_nogo.py"),
    "vp_omega8_center_collapse.py": (
        "d8123657a68ce65ec7a6df6295706a12785f8f85fb6eedceaa58ca29ab688c38",
        "vp_colour_generation_typed_carrier_nogo.py vp_q8_holomorph_module.py"),
    "vp_phason_thawing.py": (
        "39fa8ea580c635b61ce82747ae891f503a0b0d2a9dcb4c085d003f9a40b1bf81",
        "vp_phason_wz_explicit_function.py"),
    "vp_phason_wz_explicit_function.py": (
        "43b7ba2f3488a5943cf6d72a4208d15aa540fdca08e8bae51d065afe944d9c51",
        "vp_phason_wde_z_map_owner.py vp_phason_wz_cpl_passport.py"),
    "vp_phi99_depth_forcing.py": (
        "03400d5b2c05a93df81b16b733e64416074e7f7e3b79d4963942af68ccfa5ddb",
        "vp_single_section_gravity_completion.py"),
    "vp_phi_sturmian_cylinder_conjugacy.py": (
        "1838bb9be6a023656ec6c62ab392fd3ea09f597abc56cbec0c45d52f1ce5612d",
        "vp_phi_sturmian_profinite_code_conjugacy.py"),
    "vp_pi0_discrete_angle.py": (
        "d98110fc0988397f3c5437d1532c77d33b6d4eb268509f976e9b7cbb09e6feb5",
        "vp_delta_alpha_exact.py vp_mass_chain_alpha.py"),
    "vp_pmns_delta0_nufit.py": (
        "d9ad3887dea66582ef0813224e3f70f7979e752471d63531eaaffa74ceddf654",
        "vp_pmns_baseline_correction.py"),
    "vp_proton_terminal_destructive_readout.py": (
        "f0a62aa4f7738e2ddc919ef249c7e43c3f703b65841839f353c50c25dfd07069",
        "vp_neutron_lifetime_rate_closure.py"),
    "vp_quasicrystal_carrier_forcing.py": (
        "36bdfca4d5c92d1f38b4824303bca1e22a1673d4c655fa4eebe685d6d4765de6",
        "vp_lattice_finiteness_bridge.py"),
    "vp_quasicrystal_time_sturmian.py": (
        "bf30fc11bcd98c9d0408ed0acf51636aa5c0d8d9cc220f7d6ac28f721b84c3ba",
        "vp_phi_sturmian_cylinder_conjugacy.py"),
    "vp_seam_holonomy_alpha.py": (
        "384a13eb7cabb446b51d5fc7901e5783c4a6de92219adcae0e9eb4c97accb764",
        "vp_alpha_measurement_limit.py"),
    "vp_spectral_action_eh_coefficient.py": (
        "1ba3cef50e25927a32b5cffe553bfd4a793d57ce389d3202b312347be7e6a335",
        "vp_si_calibration_boundary.py vp_spectral_action_expansion_stability.py"),
    "vp_step_two_and_line_count_nogo.py": (
        "7011a5ea9dbfdbee22afeea3550a1a9149ced2ffe79aaedcdcf434c2bf198716",
        "vp_typed_ladder_centering_and_two_channel_weld.py"),
    "vp_three_zones_seed_orbit_functor.py": (
        "86c7910ffde8b5498fa44dd32991d3bb902b0b4518db384b5b1e37cfb3aad63b",
        "vp_toral_return_group_origin_of_scene.py"),
    "vp_toral_return_group_origin_of_scene.py": (
        "fcf5e89e9b61f8e99d629f06c21f326ea3e8e27bfb7832694b5858d5e4c6522a",
        "vp_typed_ladder_centering_and_two_channel_weld.py"),
    "vp_typed_memory_and_atomicity.py": (
        "01c627d7a038bbfa792aac45d21b401d50ce2b07ca8275efed36a4ab7d33964f",
        "vp_step_two_and_line_count_nogo.py vp_typed_ladder_centering_and_two_channel_weld.py"),
    "window_forcing_check.py": (
        "631fdf15f769e717571f006599f103c88b3b30916f78c1898413ac92a2bf2b3b",
        "vp_charged_lepton_transfer_certificate.py"),
}


def _imports(raw, name):
    modules = set()
    for node in ast.walk(ast.parse(raw.decode("utf-8-sig"), filename=name)):
        if isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            modules.update(alias.name for alias in node.names)
    return {module.split(".")[0] + ".py" for module in modules}


def _closure(graph, entry):
    seen = set()
    todo = [entry]
    while todo:
        node = todo.pop()
        if node not in seen:
            seen.add(node)
            todo.extend(graph.get(node, ()))
    return seen - {entry}


def audit(bindings, root=ROOT):
    """Inspect the import closure of the historical entries, including known drift."""
    folder = Path(root) / "04_CERTIFICATES"
    entries = {b["cert"] for b in bindings}
    if any(Path(f).name != f or not f.endswith(".py") for f in entries):
        raise ValueError("expected certificate basenames")
    graph = defaultdict(set)
    for name, (_, users) in BASE.items():
        for user in users.split():
            graph[user].add(name)
    sources = entries | set().union(*(_closure(graph, f) for f in entries))
    known_names = set(BASE) | entries
    issues = []
    try:
        if folder.is_symlink():
            raise OSError("symlinked 04_CERTIFICATES directory")
        known_names.update(p.name for p in folder.iterdir() if p.suffix == ".py")
    except OSError as error:
        issues.append(f"incomplete dependency search: {error}")

    actual = {}
    pending = set(sources)
    while pending:
        name = pending.pop()
        path = folder / name
        actual[name] = None
        try:
            if folder.is_symlink() or path.is_symlink() or not path.is_file():
                raise OSError("missing, non-regular or symlinked file")
            raw = path.read_bytes()
            actual[name] = hashlib.sha256(raw).hexdigest()
            deps = _imports(raw, name) & known_names
        except (OSError, UnicodeError, SyntaxError, ValueError) as error:
            issues.append(f"{name}: cannot check imports: {error}")
            continue
        if deps != graph[name]:
            issues.append(f"{name}: local imports changed from {sorted(graph[name])} to {sorted(deps)}")
            graph[name].update(deps)
        pending.update(deps - actual.keys())

    reach = {name: _closure(graph, name) for name in sorted(entries)}
    dependencies = set().union(*reach.values())
    changed = []
    for name in sorted(dependencies):
        before = BASE[name][0] if name in BASE else None
        after = actual.get(name)
        if before is not None and before == after:
            continue
        known = name in KNOWN and after == KNOWN[name]
        changed.append(dict(name=name, expected_sha256=before, actual_sha256=after, known=known))
        if not known:
            issues.append(f"{name}: unexpected dependency SHA-256 {after}, expected {before}")
    drift = {item["name"] for item in changed}
    affected = {entry: sorted(deps & drift) for entry, deps in reach.items() if deps & drift}
    summary = dict(entries=len(entries), importing_entries=sum(bool(v) for v in reach.values()),
                   dependencies=len(dependencies), additional_files=len(dependencies - entries),
                   direct_edges=sum(len(graph[n]) for n in entries | dependencies),
                   reachable_pairs=sum(map(len, reach.values())), changed=len(changed),
                   affected=len(affected), issues=len(issues))
    return dict(changed=changed, affected=affected, issues=sorted(issues), summary=summary)
