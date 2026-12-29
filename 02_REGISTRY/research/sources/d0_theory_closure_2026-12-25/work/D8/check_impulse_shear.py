"""Same null wave, active change of the first two coordinate steps."""

from fractions import Fraction as Q
from functools import lru_cache

from check_impulse import read_at
from check_record import original, issued


def rewrite(n, layer, change):
    field = read_at(n, layer)
    a, b, c, d = change
    assert a * d - b * c == 1

    @lru_cache(None)
    def read(x):
        point = a * x[0] + b * x[1], c * x[0] + d * x[1], x[2], x[3]
        answer = list(field(point))
        # Only e changes its columns. All 0 and 1 angular words are identity.
        assert not any(answer[16:28]) and not any(answer[40:52])
        for k in (0, 4):
            u, v = answer[k], answer[k + 1]
            answer[k], answer[k + 1] = a * u + c * v, b * u + d * v
        return tuple(answer)

    return read


def check():
    markers = original.late_marker_table()
    for n in (64, 1024, 65536):
        for change in ((2, 1, 1, 1), (1, 2, 0, 1), (-2, 1, -1, 0), (1, -2, 0, 1)):
            a, b, _, _ = change

            # Retain determinant one, including the reversal test.
            def sign(r):
                return (r > 0) - (r < 0)

            alpha = a * sign(b) - b * sign(a)
            expected = n * Q(alpha, 8)
            rows, slots, gain, miss = issued(n, markers, rewrite(n, 0, change))
            left, right = rows[15]
            assert 15 in miss[0] and 15 in miss[1]
            assert (left - right) == 2 * expected * gain
            assert max(abs(left - expected * gain), abs(right + expected * gain)) * n**4 < gain
            assert abs(left) > slots
            print(
                f"n={n} null-step row {a, b}, both refuse coordinate 15, half-difference/gain={expected}"
            )


if __name__ == "__main__":
    check()
