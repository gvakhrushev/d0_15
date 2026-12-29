#!/usr/bin/env python3
"""Re-evaluate the audit inputs in isolation and compare with the torus protocol."""
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_decoder import (P, Q, R, ZERO, check, close, collisions, decode, encode,
                           position, power, table, to_plane, wrap)

INPUT = Path(__file__).resolve().parents[3] / 'audit_2026_12_29' / 'inputs'


def reference():
    """Cross-check each rectangle, label and edge against #521 at af24c8a99."""
    source = Path(__file__).resolve().parents[1] / 'd0_condensed_observations_2026-12-29'
    script = source / 'check_observations.py'
    revision = '1f739590c049b8371f6b8e5d4eda86353231744fa6d1da6973eb7b1a61b9acae'
    check(sha256(script.read_bytes()).hexdigest() == revision, 'reference version')
    ref = run_path(str(script))
    r, phi, golden = ref['R'], ref['PHI'], ref['Golden']
    shifts = [(r*golden(i)+golden(j), phi*golden(i)-golden(j))
              for i in range(-1, 2) for j in range(-2, 3)]
    shifts = [(x, y) for x, y in shifts if -phi <= x <= phi and -phi <= y <= phi]
    check(len(shifts) == 7, 'reference shifts')

    def convert(x):
        return Q(2*x.a-x.b, x.b, 2)

    words, pairs, edges = 0, 0, 0
    for h in range(1, 11):
        rows = table(h)
        boxes = []
        for i, (word, colour, box) in enumerate(rows):
            original = ref['rect'](word)
            check(box == tuple(map(convert, original)), 'reference box', word)
            check(colour == ref['colour'](h, i, word), 'reference tag', word)
            boxes.append(original)
            words += 1
        for i, j in combinations(range(len(rows)), 2):
            ref_edge = ref['same_point_possible'](boxes[i], boxes[j], shifts)
            check(ref_edge == any(collisions(rows[i][2], rows[j][2])), 'reference edge', h, i, j)
            pairs += 1
            edges += ref_edge
    check((words, pairs, edges) == (374, 16588, 1452), 'reference coverage')
    print('#521 af24c8a99 | blocks, labels and boxes:', words, '| pairs:', pairs, '| edges:', edges)


def fixed_tree(depth):
    """Pair-specific tests of one message promised before knowing the horizon."""
    # ABBB and BAAAAA have equal coded length and lie on opposite sides
    # of the shared endpoint ABBB... = BAAA... in the p coordinate.
    words = ['0000']
    for _ in range(depth):
        words = [u+t for u in words for t in ('0101010', '1000000')]
    points = {v: wrap(*to_plane(position(v), ZERO)) for v in words}
    tested, pairs = set(), 0
    for s, t in combinations(words, 2):
        i = next(k for k, (x, y) in enumerate(zip(s, t)) if x != y)
        h = i+1
        check(h >= 5 and (h-5) % 7 == 0 and h <= 5+7*(depth-1), 'tree split', h)
        y = wrap(*to_plane(position(s[:i]+'1'), ZERO))
        eps = power(h+1)*Q(1, 0, 4)
        check(s[:h] != t[:h] and encode(s[:h]) != encode(t[:h]), 'two answers', h)
        for v in s, t:
            check(close(points[v], y, eps), 'common report', h, v)
            u = v[:h]
            if u not in tested:
                check(decode(h, encode(u), y, eps) == u, 'adaptive label', h, u)
                tested.add(u)
        pairs += 1
    check(len(words) == 2**depth and pairs == len(words)*(len(words)-1)//2, 'tree size')
    check(len(tested) == 2*len(words)-2, 'tree nodes')
    horizons = ','.join(str(5+7*i) for i in range(depth))
    print('Fixed message | horizons:', horizons, '| words:', len(words),
          '| conflicting pairs:', pairs, '| horizon-specific readings:', len(tested))


def thresholds(path):
    """Convert the audit's normalized widths on z to absolute gaps on p = z/r."""
    seen = set()
    with path.open(encoding='utf-8-sig', newline='') as source:
        for data in DictReader(source):
            h, n, k, a, b, overlap = map(int, data.values())
            rows = table(h)
            check(n == len(rows) and (h, k) not in seen, 'blocks', h, k)
            seen.add((h, k))
            gap = min(rows[i+k][2][0] - rows[i][2][1] for i in range(n-k))
            check(gap == P[h-1]*(Q(a)+Q(b)*R), 'positive gap', h, k)
            start, peak = 0, 0
            for j, (_, _, v) in enumerate(rows):
                while rows[start][2][1] + gap < v[0]:
                    start += 1
                peak = max(peak, j-start+1)
            check(peak == overlap == k+1, 'closed overlap', h, k)
    check(seen == {(h, k) for h in range(1, 13) for k in range(1, len(table(h)))}, 'coverage')
    # An exact lift allows parity, but parity collides on the quotient.
    x, y = table(4)[0], table(4)[2]
    check(x[2][1] < y[2][0] and any(collisions(x[2], y[2])), 'lost lift')
    print('Positive-coordinate thresholds:', len(seen), '| rank 0 vs 2 needs the lift at h=4')


def check_moments(report):
    check(report['configurations'] == 8190, 'moment family')
    for row in report['records']:
        n, lam = row['n'], Fraction(row['lambda_value'])
        check(Fraction(row['threshold']) == 6*lam**3, 'price of resolution', n)
        ks = row['K_at_multiples_of_threshold']
        check(ks[-1] == 4**n, 'unreadable moment', n)
        if n == 3:
            check(ks == [24, 48, 56, 64], 'moment thresholds')
            print('Extra moment, n=3:', ks, '| torus, h=4 with independent 3-bit answer:', 6*2**n)
    print('Moment configurations:', report['configurations'], '| separation 12*lambda^3 per count')


def main():
    reference()
    fixed_tree(6)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name in ('label_thresholds.py', 'moment_access.py'):
            shutil.copyfile(INPUT / name, work / name)
        run = [sys.executable, '-B', '-W', 'error']
        subprocess.run(run+['label_thresholds.py'], cwd=work, check=True, stdout=subprocess.DEVNULL)
        file = 'label-thresholds.csv'
        check((work / file).read_text() == (INPUT / file).read_text(), file)
        thresholds(work / file)
        report = json.loads(subprocess.check_output(run+['moment_access.py'], cwd=work))
        check(report == json.loads((INPUT / 'moment_access.json').read_text()), 'moment trace')
        check_moments(report)


if __name__ == '__main__':
    main()
