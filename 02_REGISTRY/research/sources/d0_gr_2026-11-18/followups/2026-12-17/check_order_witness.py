"""Order witnesses and the complete quadratic term of the two open words.

Use signed integral matrices (small entries, up to five occurrences in
each matrix product). Only the constant, linear and quadratic coefficients
are retained. No continuum field equation is inserted into an answer.
"""
from itertools import permutations, combinations, product

import numpy as np

rng = np.random.default_rng(6567)


def need(good, label):
    if not good:
        raise ArithmeticError(label)


def witness(first, second):
    t = next(j for j, (x, y) in enumerate(zip(first, second)) if x != y)
    i, j = first[t], second[t]
    need(second.index(i) > t and first.index(j) > t, "exhibited inversion")
    return i, j


def inversions(first, second):
    pos = {v: i for i, v in enumerate(second)}
    return [(i, j) for i, j in combinations(first, 2) if pos[i] > pos[j]]


def all_orders():
    count = 0
    for n in range(2, 8):
        first = tuple(range(n))
        for second in permutations(first):
            if first == second:
                continue
            count += 1
            i, j = witness(first, second)
            pairs = inversions(first, second)
            need((i, j) in pairs, "reversed order")
            # Four trials only. All other occurrence orientations can be fixed.
            actual = {pair: 0 for pair in pairs}
            for s, t in product((-1, 1), repeat=2):
                angle = [(-1)**k for k in first]
                angle[i], angle[j] = s, t
                for l, r in pairs:
                    actual[l, r] += s*t*angle[l]*angle[r]
            need(actual.pop((i, j)) == 4 and not any(actual.values()), "sign filter")
    print("all relative orders 2..7:", count)


def law():
    # Equal totals on each antipodal pair, no equiprobability inside a pair.
    trials = list(product((-1, 1), repeat=2))
    cases = 0
    for charges in product(range(6), repeat=4):
        moments = [sum(a*k for a, k in zip(chars, charges)) for chars in
                   ([s for s, _ in trials], [t for _, t in trials], [s*t for s, t in trials])]
        need((not any(moments)) == (len(set(charges)) == 1), "only uniform class totals")
        cases += 1
    # Exact linear response to insertion of one unmarked inversion.
    examples = [((0, 1, 2), (1, 2, 0), (0, 2)), ((0, 2, 1), (1, 0, 2), (2, 1)),
                ((0, 1, 2, 3), (1, 0, 3, 2), (2, 3))]
    for first, second, supplementary in examples:
        need(witness(first, second) == (0, 1), "unchanged first disagreement")
        need(set(inversions(first, second)) == {(0, 1), supplementary},
             "only one additional term")
    print("charge controls", cases, "three isolated comparisons")


def matrix_checks():
    unit = np.eye(5, dtype=np.int64)
    # Infinitesimal Lorentz generators and translations after locally
    # conjugating away the change of unit. Gradients are arbitrary.
    def affine():
        x = rng.integers(-4, 5, (4, 4), dtype=np.int64)
        z = np.zeros_like(unit)
        z[:4, :4] = np.diag([1, -1, -1, -1]) @ (x-x.T)
        z[:4, 4] = rng.integers(-3, 4, 4, dtype=np.int64)
        return z

    a = [affine() for _ in range(4)]
    d = [[affine() for _ in range(4)] for _ in a]
    f = [[d[i][j]-d[j][i]+a[i]@a[j]-a[j]@a[i] for j in range(4)] for i in range(4)]
    need(all(np.any(f[i][j]) for i, j in permutations(range(4), 2)), "all curvatures")
    nwords = 0
    for n in range(2, 6):
        first = tuple(range(n))
        # The regular quadratic term includes self terms and different
        # calibrated losses of all individual occurrences.
        loss = rng.integers(-9, 0, n)
        for second in permutations(first):
            if first == second:
                continue
            u, v = witness(first, second)
            for i, j in product(range(4), repeat=2):
                indices = [(i+3*j+k) % 4 for k in range(n)]
                indices[u], indices[v] = i, j
                projected = np.zeros_like(unit)
                for s, t in product((-1, 1), repeat=2):
                    signs = [(-1)**k for k in first]
                    signs[u], signs[v] = s, t
                    step = [(indices[k], signs[k]) for k in first]

                    def open_route(seq):
                        linear = np.zeros_like(unit)
                        twice = np.zeros_like(unit)
                        position = [0]*4
                        for k in seq:
                            m, q = step[k]
                            # Coefficient of h^2 multiplied by two.
                            twice += (a[m]@a[m]+d[m][m]+2*loss[k]*unit+
                                      2*linear@(q*a[m]))
                            for b, offset in enumerate(position):
                                twice += 2*q*offset*d[b][m]
                            linear += q*a[m]
                            position[m] += q
                        return linear, twice, position

                    x, m, one = open_route(first)
                    y, k, two = open_route(second)
                    need(np.array_equal(x, y) and one == two, "identical first jets")
                    prediction = sum(2*signs[c]*signs[b]*f[indices[c]][indices[b]]
                                     for c, b in inversions(first, second))
                    need(np.array_equal(m-k, prediction), "all inverted pairs")
                    projected += s*t*(m-k)
                    nwords += 1
                need(np.array_equal(projected, 8*f[i][j]), "only the marked pair remains")
    print("exact noncommuting affine comparisons:", nwords)


def main():
    all_orders()
    law()
    matrix_checks()
    print("PASS relative orders and full two-jet including translations.")


if __name__ == "__main__":
    main()
