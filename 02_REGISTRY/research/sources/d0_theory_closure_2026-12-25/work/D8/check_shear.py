"""Д8. Поперечное ребро до и после двух сдвигов, (1)–(4) CHANGE_RU.md."""

from check_record import Q, issued, original

diagonal = (1, 0, 0, 1)
first = (1, 1, 0, 1)
second = (2, 1, 1, 1)
twice = (1, 2, 0, 1)


def test(markers, n, layer, change=second, c=1, power=1):
    m = n**6
    x0, x1, y0, y1 = change
    assert x0 * y1 - y0 * x1 == 1

    def sample(x):
        t = 2 * layer + x0 * x[0] + x1 * x[1]
        bump = (m // (2 * n) ** power) * abs(t) * t ** (power - 1)
        b = m + c * bump
        value = [0] * 74
        value[0], value[1], value[4], value[5] = b * x0, b * x1, m * y0, m * y1
        value[10] = value[15] = value[64] = value[65] = m
        return tuple(value)

    def b(t):
        return 1 + Q(c * abs(t) * t ** (power - 1), n**power)

    def omega(t):
        return Q(n, 4) * (b(t + 2) - b(t - 2) - 2 * b(t + 1) + 2 * b(t - 1))

    rows, cap, gain, missed = issued(n, markers, sample)
    orientation = int(change == second) - int(change == twice)
    raw_k = orientation * n * omega(layer)
    raw_y = -orientation * (omega(layer + 1) + omega(layer - 1)) / 8
    predicted = [0] * 74
    for k in (31, 38, 55, 62):
        predicted[k] = raw_k
    for k in (67, 71):
        predicted[k] = raw_y
    assert missed[0] == missed[1] == [i for i, v in enumerate(predicted) if abs(v) * gain > cap]
    for i, (left, right) in enumerate(rows):
        for val, sign in ((left, -1), (right, 1)):
            err = abs(Q(val, gain) - sign * predicted[i])
            if i in (31, 38, 55, 62, 67, 71):
                assert err == 0, (n, layer, change, i, err)
            assert err <= 32 * Q(1, n**4)
    if change == second and (layer == 1 or power == 2 or (layer == 2 and (c == 3 or n == 1024))):
        print(
            "n=%d layer=%d c=%d power=%d K31=%s omega31=%s y67=%s rejected=%s"
            % (n, layer, c, power, raw_k, raw_k / n, raw_y, missed[0])
        )


if __name__ == "__main__":
    table = original.late_marker_table()
    for n in (64, 256):
        for change in (diagonal, first, second):
            for layer in range(-3, 4):
                test(table, n, layer, change)
            test(table, n, 0, change, power=2)
        for layer in (-2, -1, 1, 2):
            test(table, n, layer, twice)
        test(table, n, 2, c=3)
    for layer in (-2, 2):
        test(table, 1024, layer)
    print("four bases, 60 local preparations, each with 148 integer comparisons")
