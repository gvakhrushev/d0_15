#!/usr/bin/env python3
"""Check the two independent width series without any D0 dependencies."""
from argparse import ArgumentParser
from collections import defaultdict
from csv import DictReader
from fractions import Fraction
from math import isqrt
from pathlib import Path


def check(ok, context):
    if not ok:
        raise ValueError(context)


def compare(path, n):
    pairs = defaultdict(dict)
    failures = [0, 0]
    counts = [0, 0]
    with path.open(newline='') as f:
        for row in DictReader(f):
            i, x, y, d, k, s = key = tuple(int(row[t]) for t in
                ('n','2nx','2ny','defect','coordinate','step_sign'))
            scale = int(row['T/M^2'])
            check(i == n and d == 1 and 0 <= k < 74 and s in (-1,1), key)
            check(x%2 and y%2 and max(abs(x), abs(y)) < n//16, key)
            check(scale in (1,isqrt(n)) and scale not in pairs[key], key)
            v, w, cap = (Fraction(row[t]) for t in ('price_density','W_density','capacity'))
            check(v == -w and cap == Fraction(9,8*scale), key)
            failed = abs(v) > cap
            check(failed == (int(row['passes']) == 0) == (scale>1 and k in (1,5)), key)
            index = int(scale>1)
            counts[index] += 1
            failures[index] += int(failed)
            pairs[key][scale] = v
    size = (n//16)**2*148
    check(len(pairs) == size and counts == [size, size], 'incomplete grid')
    for key, values in pairs.items():
        check(values[1] == values[isqrt(n)], ('unequal normalized densities', key))
    print(f'n={n} identical_pairs={size} failures={failures}')
    return size


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path, nargs='?', default=Path('.'))
    target = p.parse_args().directory
    total = sum(compare(target/f'n{n}.csv', n) for n in (64,256))
    print(f'exact matches across the two scales = {total}')
