"""Deterministic calculations for the C3 signal exchange problem."""

from pathlib import Path
from subprocess import run
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    for script in ("exchange_geometry.py", "exchange_cell.py", "exchange_master.py", "exchange_jets.py",
                   "exchange_flux.py", "exchange_red.py", "exchange_local.py", "exchange_cartan.py",
                   "exchange_tube.py", "exchange_mass.py", "exchange_spin.py", "exchange_time.py",
                   "exchange_rate.py", "exchange_front.py", "exchange_delay.py", "exchange_clock.py",
                   "exchange_target.py", "exchange_long.py", "exchange_cone.py",
                   "exchange_one.py", "exchange_ray.py", "exchange_charge.py", "exchange_net.py", "exchange_shear.py",
                   "exchange_high.py", "exchange_slide.py", "exchange_weak.py", "exchange_scales.py", "exchange_witten.py", "exchange_true.py", "exchange_max.py", "exchange_lapse.py", "exchange_chart.py", "exchange_path.py", "exchange_gate.py", "exchange_carry.py", "exchange_life.py", "exchange_bridge.py", "exchange_restart.py", "exchange_push.py", "exchange_spread.py", "exchange_shape.py", "exchange_reduce.py", "exchange_balance.py", "exchange_cell_flow.py", "exchange_space.py", "exchange_track.py", "exchange_compare.py", "exchange_dini.py", "exchange_drift.py", "exchange_sweep.py", "exchange_cap.py", "exchange_ricci.py", "exchange_conform.py", "exchange_critical.py", "exchange_integral.py", "exchange_zero.py", "exchange_reach.py", "exchange_meet.py", "exchange_accel.py", "exchange_pass.py", "exchange_in.py", "exchange_linear.py", "exchange_strong.py", "exchange_block.py", "exchange_order.py", "exchange_log.py",
                   "exchange_power.py", "exchange_relay.py", "exchange_proper.py",
                   "exchange_elliptic.py", "exchange_morrey.py", "exchange_launch.py",
                   "exchange_budget.py", "exchange_kick.py", "exchange_retime.py", "exchange_readout.py", "exchange_angle.py", "exchange_h1.py", "exchange_onlytime.py", "exchange_follow.py", "exchange_edge.py", "exchange_radial.py", "exchange_l2time.py", "exchange_outercut.py", "exchange_multipole.py", "exchange_lateslice.py", "exchange_virial.py", "exchange_annulus.py", "exchange_weyl.py", "exchange_spatial.py", "exchange_gradonly.py", "exchange_sharp.py", "exchange_reclock.py", "exchange_echo.py", "exchange_outtrace.py", "exchange_bandread.py", "exchange_unsync.py", "exchange_gaugesign.py", "exchange_moderay.py", "exchange_collarjet.py", "exchange_direction.py", "exchange_slowcut.py", "exchange_burn.py", "exchange_burn_clock.py", "exchange_sinc.py", "exchange_seven.py", "exchange_passive.py", "exchange_joint.py", "exchange_impedance.py", "exchange_angular.py", "exchange_inward.py", "exchange_rewave.py", "exchange_lags.py", "exchange_surface.py", "exchange_four.py", "exchange_exposure.py", "exchange_variance.py", "exchange_nested.py", "exchange_difference.py", "exchange_slowname.py", "exchange_gauss.py", "exchange_ringwork.py", "exchange_ripple.py", "exchange_storage.py", "exchange_static.py", "exchange_uniform.py", "exchange_beam.py", "exchange_excess.py", "exchange_box.py", "exchange_band.py", "exchange_past.py"):
        print(f"== {script} ==", flush=True)
        run([sys.executable, "-B", "-W", "error", str(root/script)], cwd=root, check=True)
