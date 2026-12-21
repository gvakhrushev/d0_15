#!/usr/bin/env python3
"""The equality of total dimensions leaves the multiplicities different."""
from scene_history import check
from vp_vnext_af_scene_anchor_dimension_audit import PARTS, dimension
from vp_vnext_af_d0_spectral_invariant_comparison import profiles


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a+b
    return a


def main():
    check([b-a for a, b in zip(PARTS, PARTS[1:])] == [2, 2], "zone gaps")
    for n in range(1, 7):
        total = sum(fib(2*k) for k in range(1, n+1))
        check(total+1 == fib(2*n+1) == dimension(n-1), ("partial sum", n))
    af, scene = profiles()
    check(af == tuple(fib(k) for k in (2, 4, 6, 8)) == (1, 3, 8, 21), "increments")
    check(sum(af) == sum(scene) == sum(PARTS) == fib(9)-1 == dimension(3)-1 == 33,
          "total dimensions")
    check(af != scene, "equal profiles")
    print("PASS_SCENE_DIM_EVEN_FIBONACCI_FORCING  common total only")


if __name__ == "__main__":
    main()
