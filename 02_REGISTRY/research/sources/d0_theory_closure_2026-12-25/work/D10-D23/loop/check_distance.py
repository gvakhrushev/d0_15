"""Distance on common old chords, with integer profiles from GAPS."""
from fractions import Fraction as Q
from math import isqrt
from check_gaps import price, profile


def exact_cell(old, young, j, k, offset, time):
    n, m = 4**j, 4**k
    step = 2**j
    # t+x is the null coordinate. Transverse shifts leave every letter intact.
    def segment(read, count):
        data = read((0, offset*count, 0, 0))
        end = read((0, offset*count+2*count//step, 0, 0))
        assert end == read((2*count//step, offset*count, 0, 0))
        return (
            Q(data[0], count**6),
            [step*(Q(end[64+a], data[64+a])-1) for a in range(2)],
            [Q(data[66+4*a]*data[0], 4*count**12) for a in range(2)],
        )
    r, u, p = segment(old, n)
    _, v, q = segment(young, m)
    multiplier = (1+int(time))/(r*r)
    distance = 2*multiplier*sum(x*(x-y) for x, y in zip(u, v))
    reference = multiplier*sum((x-y)**2 for x, y in zip(p, q))
    return distance, reference


def run(j, s_power, first, second, k):
    s = 2**s_power
    count = s//128
    old, young = first, second
    assert count > 0 and s % 2**j == 0 and 4**j % s == 0
    total = [0, 0]
    scale = 10**12
    for u in range(count):
        pair = exact_cell(old, young, j, k, Q(2*u, s), s_power > j)
        for l, value in enumerate(pair):
            total[l] += (scale*value).__floor__()
    # The normalization by volume cancels the count on each transverse axis.
    return [Q(z, count*scale) for z in total]


def main():
    cases = {}
    for j, flag in ((8, 0), (9, 0), (10, 0), (10, 1), (11, 1), (12, 1)):
        n = 4**j
        assert isqrt(n)**2 == n
        a = profile(n, flag, 64)
        b = profile(n, flag, 84)

        def read(x, lo=a, hi=b):
            assert all(int(z) == z for z in x)
            x = tuple(map(int, x))
            assert lo(x) == hi(x)
            return hi(x)

        for mark in (0, 1):
            price(n, read, mark)
        cases[j, flag] = read
    for mode in ("tan", "full"):
        errors = []
        for j in (8, 9, 10):
            v, w = run(j, j if mode == "tan" else 2*j-7,
                       cases[j, 0], cases[j+2, 1], j+2)
            error = abs(v-w)+Q(1, 10**12)
            assert v > Q(1, 200) and w > Q(1, 200)
            assert error <= Q(1, 2**j)
            errors.append(error)
            print(mode, j, j+2, "distance and reference per volume, ppm:",
                  (v*10**6).__floor__(), (w*10**6).__floor__())
        assert errors[-1] < errors[0]
    near, w = run(8, 8, cases[8, 0], cases[10, 0], 10)
    assert abs(near)+abs(w) < Q(1, 10**9)
    print("Same height: distance below 1e-9. Central sums vanish on all six samples.")


if __name__ == "__main__":
    main()
