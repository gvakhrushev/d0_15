#!/usr/bin/env python3
"""Test the original return at a fixed time and at the end of each clock.

The exact proof is independent of this script. At issue k the two launched
columns live on mutually disjoint time slices until the terminal G*. Their
exact cyclic subspace is a pair of cycles of length ticks+3. That statement
does NOT replace the clock by these cycles when calculating price.

Optional --compare uses the PR's S,g,R blocks on its two 'port' examples.
It also checks a separate two-level 'released' fixture. The port fixture in
the PR only implements one level. The two fixtures have different sizes.
"""
import argparse
from pathlib import Path
import subprocess
import sys

SHA = 'e2d2f3ed6a44541d5c70debd2e624999b973cd02'
SRC = '02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18'


def require(flag, msg):
    if not flag:
        raise AssertionError(msg)


def returns(L, tick):
    return int(tick % (L+3) == 0)


def exact_check():
    for small in (2, 14, 44, 10**20):
        old = small+3
        for extra in (1, 14, 44, 10**30):
            new = small+extra+3
            require((returns(small, old), returns(small+extra, old),
                     returns(small+extra, new)) == (1, 0, 1), 'return')
    print('Exact cyclic subspace: fixed old time [1,0], respective terminal times [1,1].')


def test_ports(directory):
    import numpy as np
    path = directory.resolve()
    require(subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'],
                                    text=True).strip() == SHA, 'checkout SHA')
    subprocess.run(['git', '-C', str(path), 'diff', '--quiet', 'HEAD', '--', SRC], check=True)
    sys.path.insert(0, str(path / SRC))
    import check_gr_execution as pr
    p = 2/(1+5**0.5)
    v = np.array([p**0.5, p])
    g0 = np.array([[v[0], -v[1]], [v[1], v[0]]])
    unit = np.arange(4)
    flip = np.array([0, 2, 1, 3])

    def propagate(clock, name, query):
        # Independent block propagation of the actual two initial columns.
        S, R, g = (clock[key] for key in ('S', 'R', 'g'))
        steps, D = clock['ticks'], clock['size']
        dim = 6+D+steps
        C = np.eye(2)
        first, final = np.zeros((2, 2)), np.zeros((2, 2))
        word, waiting = np.zeros((D, 2)), np.zeros((steps, 2))
        maxerr = 0.
        values = {}
        for tick in range(1, steps+4):
            tail = g @ word[S.shape[1]:]
            dec = R @ tail
            next_word = S @ word[:S.shape[1]] + dec
            b = v @ dec[:2]
            next_word[:2] += np.outer(v, first[1]-b)
            C, first, final, word, waiting = (
                g0.T @ final, g0 @ C, np.array([waiting[-1], b]),
                next_word, np.vstack([first[0], waiting[:-1]]))
            gram = sum(a.T @ a for a in (C, first, final, word, waiting))
            target = np.eye(2)*returns(steps, tick)
            maxerr = max(maxerr, np.max(np.abs(gram-np.eye(2))), np.max(np.abs(C-target)))
            if tick in query or tick == steps+3:
                values[tick] = C.copy()
        require(maxerr < 1.e-11, (name, maxerr))
        print(name, 'dim', dim, 'first', steps+3, 'max_error', round(float(maxerr), 15),
              'C*U^tC', {k: np.round(val, 10).tolist() for k, val in values.items()})
        return values

    for turn, target in enumerate((unit, flip)):
        launch = pr.complete_birth([unit, unit, target], turn, mode='port')
        require(launch['ticks'] == 44, 'original port length')
        propagate(launch, 'port'+str(turn), (46,))
    # A smaller stack from actual_birth. Different internal controller from
    # 'port', same paid growth, same root splitting, and same single exit.
    prev = pr.complete_birth([unit, flip], 1, mode='released')
    more = pr.complete_birth([unit, unit], 0, prev, (11, [unit, flip], 1), 'released')
    t = prev['ticks']+3
    old = propagate(prev, 'short release', ())
    new = propagate(more, 'continued release', (t,))
    require(np.allclose(old[t], np.eye(2)) and np.all(new[t] == 0), 'fixed time')
    require(np.allclose(old[t], new[more['ticks']+3]), 'rescheduled')
    print('The continued test changes only if the terminal time is held fixed.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--compare', type=Path)
    args = p.parse_args()
    exact_check()
    if args.compare:
        test_ports(args.compare)
