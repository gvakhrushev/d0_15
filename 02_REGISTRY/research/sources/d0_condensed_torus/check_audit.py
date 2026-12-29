#!/usr/bin/env python3
"""Re-evaluate the audit inputs in isolation and compare with the torus protocol."""
from csv import DictReader
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_decoder import P, Q, R, check, collisions, table

INPUT = Path(__file__).resolve().parents[3] / 'audit_2026_12_29' / 'inputs'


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
