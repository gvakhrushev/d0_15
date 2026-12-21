"""Check independence, product risk and the exact finite capacity comparison.

The proof for all budgets, weights and capacities is finite_cost_selector
in D0.Synthesis.ZoneCountCompleteness. This replay compares rational powers.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb

# Book 03 reuses the two table identities by file path, including when
# this directory is absent from the caller's import path. The capacity
# and variance computations below load their helpers where needed.


def ingredients(table):
    rows = list(map(sum, table))
    cols = [sum(row[j] for row in table) for j in range(len(table[0]))]
    joint = sum(x * x for row in table for x in row)
    mixed = sum(
        table[i][j] * rows[i] * cols[j]
        for i in range(len(rows))
        for j in range(len(cols))
    )
    independent = sum(x*x for x in rows) * sum(y*y for y in cols)
    delta = sum(
        (table[i][j] - rows[i] * cols[j]) ** 2
        for i in range(len(rows))
        for j in range(len(cols))
    )
    if delta != joint - 2 * mixed + independent:
        raise AssertionError("independence identity")
    return rows, cols, joint, mixed, independent, delta


def sample_check(table, L):
    from comparison_statistics import moment, predicted_variance as variance, require

    rows, cols, J, M, K, delta = ingredients(table)
    outcomes = [(i, j) for i in range(len(rows)) for j in range(len(cols))]
    pairs = list(combinations(range(L), 2))
    mean = square_mean = F(0)
    for sample in product(outcomes, repeat=L):
        probability = F(1)
        for i, j in sample:
            probability *= table[i][j]
        ua = F(sum(sample[a][0] == sample[b][0] for a, b in pairs), comb(L, 2))
        ub = F(sum(sample[a][1] == sample[b][1] for a, b in pairs), comb(L, 2))
        estimate = ua * ub
        mean += probability * estimate
        square_mean += probability * estimate**2
    expected_bias = -2 * (1 - F(2, L)) * (M - K) - (1 - F(2, L * (L - 1))) * delta
    require(mean - J == expected_bias, "product bias")
    if delta == 0:
        va, vb = variance(rows, L), variance(cols, L)
        ka, kb = moment(rows, 2), moment(cols, 2)
        expected_var = (ka * ka + va) * (kb * kb + vb) - ka * ka * kb * kb
        require(square_mean - mean * mean == expected_var, "product variance")
        joint_var = variance([x for row in table for x in row], L)
        require(expected_var <= joint_var and (L == 2 or expected_var < joint_var), "joint risk")


def four_record_check(table):
    rows, cols, J, M, K, delta = ingredients(table)
    outcomes = [(i, j) for i in range(len(rows)) for j in range(len(cols))]
    expected = F(0)
    for s in product(outcomes, repeat=4):
        probability = F(1)
        for i, j in s:
            probability *= table[i][j]
        j = int(s[0][0] == s[1][0] and s[0][1] == s[1][1])
        m = int(s[0][0] == s[1][0] and s[0][1] == s[2][1])
        k = int(s[0][0] == s[1][0] and s[2][1] == s[3][1])
        expected += probability * (j - 2 * m + k)
    if expected != delta:
        raise AssertionError("four-record identity")


def relative_risk(parts, n):
    from comparison_statistics import moment, predicted_variance as variance, probabilities, require

    p = probabilities(parts)
    k = moment(p, 2)
    require(k == F(371, 1089), "pair probability changed")
    r = F(sum(parts) * moment(parts, 3), moment(parts, 2)**2)
    risk = variance(p, n) / k**2
    require(r >= 1 and risk >= 0, "negative variance")
    require(risk == (2 * F(718, 371) + 4*(n-2)*(r-1)) / (n*(n-1)), "Lean normalization")
    return risk


def compare_costs(core):
    from comparison_statistics import constrained_partitions, require

    partitions = list(constrained_partitions(33, 371))
    require(len(partitions) == 17, "fixed-capacity comparison")
    require(len({relative_risk(p, 2) for p in partitions}) == 1, "L=2 should tie")
    require(relative_risk(core, 3) == F(90686, 137641), "smallest budget")
    other = (61, 83, 87)
    require(relative_risk(other, 3) < relative_risk(core, 3), "capacity term matters")
    for n in (3, 4, 10, 50):
        require(relative_risk(core, n) < 1, "cost barrier at 66")
        for weight in (F(1, 10), F(1, 2), F(1)):
            d, a = weight.denominator, weight.numerator

            def score(p):
                # exp(d C) is strictly increasing in C.
                return sum(p)**d * (1 + relative_risk(p, n))**a

            rivals = partitions + [(18, 22, 26), other]
            require(score(core) < 66**d, "cost gap")
            require(all(score(core) < score(p) for p in rivals if p != core), (n, weight))


def main():
    from comparison_statistics import require

    independent = [[F(2, 15), F(3, 15)], [F(4, 15), F(6, 15)]]
    dependent = [[F(4, 10), F(1, 10)], [F(2, 10), F(3, 10)]]
    for table in (independent, dependent):
        four_record_check(table)
        for L in range(2, 6):
            sample_check(table, L)

    core = (9, 11, 13)
    table = [[F(a * b, 1089) for b in core] for a in core]
    require(ingredients(table)[-1] == 0, "factorization test")
    for i, n in enumerate((73, 145, 153)):
        table[i][i] = F(n, 1089)
    require(ingredients(table)[-1] == F(294003328, 1406408618241), "factorization test")

    # Parity example is pairwise independent, but AB and C are dependent.
    xor_table = [
        [F(1, 4), 0],
        [0, F(1, 4)],
        [0, F(1, 4)],
        [F(1, 4), 0],
    ]
    require(ingredients(xor_table)[-1] == F(1, 8), "factorization test")

    compare_costs(core)
    print("PASS independence defect, four-record contrast, product variance and bias")
    print("PASS exact capacity comparison for 17 partitions and larger rivals")


if __name__ == "__main__":
    main()
