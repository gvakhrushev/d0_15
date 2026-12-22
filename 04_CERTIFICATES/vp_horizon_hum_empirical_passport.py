#!/usr/bin/env python3
"""Validate the saved HORIZON_HUM target and control list, without an empirical verdict."""
from gw_protocols import check


if __name__ == "__main__":
    raise SystemExit(check("HORIZON_HUM"))
