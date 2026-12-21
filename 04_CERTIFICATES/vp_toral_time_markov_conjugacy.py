#!/usr/bin/env python3
"""Legacy entry point for D0-TORAL-TIME-MARKOV-CONJUGACY-001.

The raw topological conjugacy has a negative answer. Retain the old
prefix check and route the matrix test to the registered certificate.
"""
from vp_phi_sturmian_profinite_code_conjugacy import main as check_prefix
from vp_toral_sft_conjugacy_nogo import main as check_matrices


def main():
    return check_prefix() or check_matrices()


if __name__ == "__main__":
    raise SystemExit(main())
