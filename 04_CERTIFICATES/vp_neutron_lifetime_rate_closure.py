#!/usr/bin/env python3
"""D0-NEUTRON-002. Test the proposed beta law on the same proton and clock."""

import math

from vp_proton_terminal_destructive_readout import nucleon_inputs, terminal

if not __debug__:
    raise RuntimeError("Run this certificate with assertions enabled")

CORE, delta0, LAMBDA_ACT_MEV = nucleon_inputs()
LAMBDA_P = CORE - float(terminal(13))
LAMBDA_N = LAMBDA_P + 2 * math.sqrt(10) + delta0
TAU0_S = (6.62607015e-34 / 1.602176634e-13) / LAMBDA_ACT_MEV
TAU_N_REF_S = 878.4  # frozen comparison in seconds
WEAK_UNLOCK_DEPTH = 2 * 10 - 1
TERMINAL_SLOT = 14


def main() -> int:
    assert abs(LAMBDA_N - 2341.241179437959) < 2e-11
    assert abs(TAU0_S - 2.129815732459607e-22) < 1e-35
    rest_slot = 1.0 / 38
    q_mass = 1.0 / (1 + delta0 ** 3)

    eps = math.sqrt(LAMBDA_N) - math.sqrt(LAMBDA_P) - rest_slot
    assert eps > 0, "the beta window epsilon_beta must be positive"
    Q = LAMBDA_ACT_MEV * eps
    assert 0.7 < Q < 0.85, f"Q_beta = Lambda_act*eps must be in the beta band: {Q}"
    print(f"PASS_BETA_WINDOW  eps_beta = sqrt(ln)-sqrt(lp)-1/38 = {eps:.6f}; Q_beta = {Q:.6f} MeV")

    gamma_tau0 = eps ** 5 * delta0 ** WEAK_UNLOCK_DEPTH * q_mass ** TERMINAL_SLOT
    tau_n = TAU0_S / gamma_tau0
    assert tau_n > 0, "tau_n must be positive"
    rel = tau_n / TAU_N_REF_S - 1
    assert abs(rel) < 2e-3, f"tau_n must match the benchmark within 0.2%: {tau_n:.2f}s rel={rel:.2e}"
    print(f"PASS_TAU_N_BENCHMARK  tau_n(D0) = {tau_n:.2f} s vs ~{TAU_N_REF_S} s (benchmark not input); rel={rel:.2e}")

    # negative control: a wrong unlock depth (delta0^18 instead of ^19) misses by a factor 1/delta0
    tau_wrong = TAU0_S / (eps ** 5 * delta0 ** 18 * q_mass ** TERMINAL_SLOT)
    assert abs(tau_wrong / TAU_N_REF_S - 1) > 0.5, "control: delta0^18 depth must miss the lifetime"
    print("FAIL_WRONG_UNLOCK_DEPTH_18_MISSES_THE_LIFETIME")
    print("The chosen transition law, exponents and calibration are inputs.")
    print("PASS_NEUTRON_LIFETIME_BETA_ARCHIVE_UNLOCK_RATE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
