#!/usr/bin/env python3
"""The X5 interpretation uses the same operator restrictions as the five inputs."""
from vp_five_primitive_operator_type_firewall import verify


if __name__ == "__main__":
    verify()
    print("PASS_X5_OPERATOR_TYPE_FIREWALL")
