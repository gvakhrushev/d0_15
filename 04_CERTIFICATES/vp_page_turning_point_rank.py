#!/usr/bin/env python3
"""D0-PAGE-TURNING-POINT-RANK-THEOREM-001. Smaller dimension of a direct sum."""


def rank_support(a, D):
    if not 0 <= a <= D:
        raise ValueError("Invalid split.")
    return min(a, D-a)


def argmax_and_value(D):
    curve = [rank_support(a, D) for a in range(D+1)]
    peak = max(curve)
    return {i for i, value in enumerate(curve) if value == peak}, peak, curve


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    for D in range(65):
        maxima, peak, curve = argmax_and_value(D)
        turn = D//2
        assert maxima == {turn, D-turn} and peak == turn
        assert curve == curve[::-1]
        assert curve[:turn+1] == list(range(turn+1))
        if D >= 2:
            assert 0 not in maxima and D not in maxima
            assert max(range(D+1)) > peak
    for D in (8, 33):
        maxima, peak, _ = argmax_and_value(D)
        print(f"D={D}, maximum={peak}, maximizing active dimensions={sorted(maxima)}")
    print("PASS_PAGE_TURNING_POINT_RANK")


if __name__ == "__main__":
    main()
