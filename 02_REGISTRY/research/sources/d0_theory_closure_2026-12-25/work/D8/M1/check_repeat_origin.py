"""Finite checks for REPEAT_ORIGIN_RU.md. Python 3.9+, --field uses the D8 dependencies."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from math import comb, cos, isclose, pi, sin, sqrt


def need(ok, name):
    if not ok:
        raise ArithmeticError(name)


def mean(law, values):
    need(len(law) == len(values), "different history spaces")
    return sum((w * f for w, f in zip(law, values)), F(0))


def capacity(controls, beta, budget):
    """Fractional test (1), with a certificate from the dual bound (2)."""
    need(len(controls) == 3 and budget >= 0, "arity or budget")
    for law in (*controls, beta):
        need(len(law) == len(beta) and sum(law) == 1 and min(law) >= 0, "law")
    price = [min(row) for row in zip(*controls)]
    f = [F(int(not cost)) for cost in price]
    remaining = budget
    paid = [i for i, cost in enumerate(price) if cost]
    for i in sorted(paid, key=lambda i: beta[i] / price[i], reverse=True):
        f[i] = min(F(1), remaining / price[i])
        remaining -= f[i] * price[i]
    need(0 <= mean(price, f) <= budget and min(f) >= 0 and max(f) <= 1, "primal")
    slopes = [F(0)] + [beta[i] / price[i] for i in paid]
    dual = min(t * budget + sum(max(b - t * c, F(0)) for b, c in zip(beta, price))
               for t in slopes)
    need(mean(beta, f) == dual, "dual certificate")
    return f, dual


def exercise(controls, beta, budget, r):
    f, best = capacity(controls, beta, budget)
    if best > r:
        f = [t * r / best for t in f]
    # Conditional errors in order e, xi_0, xi_1, then the yes rate on Omega.
    # The exact-origin/no-event branch contributes zero to all four.
    actions = ((1, 0, 0, 1), (0, 1, 0, 1), (0, 0, 1, 1))
    probabilities = []
    for h, t in enumerate(f):
        branch = min(range(3), key=lambda i: controls[i][h])
        probabilities.append(tuple(t * a for a in actions[branch]))
    result = [mean(law, outcomes) for law, outcomes in zip((*controls, beta),
                                                         zip(*probabilities))]
    need(result[3] == min(r, best), "attainability")
    need(sum(result[:3]) <= budget, "aggregate error")
    if not budget:
        missing = sum(b for b, *masses in zip(beta, *controls) if 0 in masses)
        need(missing == best, "zero-budget support")
    return best


def finite():
    laws = [(F(i, 4), 1 - F(i, 4)) for i in range(5)]
    count = 0
    for *controls, beta in product(laws, repeat=4):
        for budget in (F(0), F(1, 12), F(1, 4), F(1)):
            exercise(controls, beta, budget, F(2, 3))
            count += 1
    # Each control has its own missing atom. Checking e alone loses two.
    controls = [tuple(F(i != j, 3) for i in range(4)) for j in range(3)]
    beta = (F(1, 4),) * 4
    cap = exercise(controls, beta, F(0), F(3, 4))
    need(cap == F(3, 4), "union of three null sets")
    need(exercise([controls[0]] * 3, beta, F(0), F(1)) == F(1, 4), "e alone")
    # Forget the four different labels. Every mode now sees the same past.
    unit = (F(1),)
    need(exercise([unit] * 3, unit, F(0), F(1)) == 0, "coarsening")
    need(exercise([unit] * 3, unit, F(1, 9), F(1)) == F(1, 9), "common law")
    need(exercise([(F(1, 3), F(2, 3))] * 3, laws[2], F(0), F(1)) == 0,
         "different positive laws")
    print("finite tables with budgets", count, "union", cap, "e alone 1/4, coarse 0")


def trials():
    p = (sqrt(5) - 1) / 2
    q = 1 - p
    r = 0.375
    need(isclose(q, p * p), "golden calibration")
    # Book 01, exact origins with the same past. Check both corners and ties.
    for u, v in product((0., .25, r, 1.), repeat=2):
        e, b = p*u + q*v, q*u + p*v
        need(q*b <= p*e + 1e-14 and max(e, abs(b-r)) >= q*r - 1e-14,
             "blind lower bound")
    need(isclose(max(q*r, r-p*r), q*r), "attained at u=0, v=r")
    print("blind, exact origin: minimum error %.8f" % (q*r))
    for eta in (0., .125):
        x = q + eta * (1 - 2*q)
        y = 1 - x
        ratio = 2 * sqrt(x*y)
        total = 0.
        for m in range(256):
            vote = [float(2*k > m) + .5 * (2*k == m) for k in range(m+1)]
            def yes(z):
                return r * sum(comb(m, k) * z**k * (1-z)**(m-k) * v
                               for k, v in enumerate(vote))
            err = yes(x)
            need(abs(err + yes(y) - r) < 1e-12, "two inputs")
            need(err <= r * ratio**m + 1e-14, "majority upper bound")
            total += err
            need(total <= r / (1 - ratio), "including all earlier trials")
            if m == 255:
                need(err < .001 and total/(m+1) < q*r, "tag from previous trials")
                print("same mode, flip %.3f, trial 256 %.8f, mean %.8f"
                      % (eta, err, total/(m+1)))
        if eta:
            need(all(0 < z < 1 for z in (x, y, eta, 1-eta)), "all cylinders positive")


def conditional_measurements():
    # A rotated binary projection at each of two histories. Each outcome
    # may trigger the extra event. Direct Born probabilities, not (3).
    p = (sqrt(5) - 1) / 2
    q = 1 - p
    xi0, xi1 = (sqrt(p), sqrt(q)), (-sqrt(q), sqrt(p))
    C = (sqrt(p) + sqrt(2))**2 / q
    options = []
    for theta in (0., .3, .64, .67, pi/2):
        basis = ((cos(theta), sin(theta)), (-sin(theta), cos(theta)))
        def probability(v, i):
            return sum(x*y for x, y in zip(v, basis[i]))**2
        for flags in product((0, 1), repeat=2):
            e, b = [sum(flags[i]*probability(v, i) for i in range(2))
                    for v in ((1, 0), (0, 1))]
            options.append((e, probability(xi0, 1), probability(xi1, 0), b))
    checks = 0
    for weights in ((.5, .5, .5, .5), (.05, .1, .2, .95), (1., 0., .4, .6)):
        for x, y in product(options, repeat=2):
            E, err0, err1, B = [w*a+(1-w)*b for w, a, b in zip(weights, x, y)]
            delta = max(E, err0, err1)
            low, high = min(weights[:3]), max(weights[:3])
            cost = low*x[3] + (1-high)*y[3]
            need(cost <= C*delta + 1e-12, "conditional measurement")
            for L in (0, 1, 2, 10):
                tail = max(0, weights[3]-L*low) + max(0, 1-weights[3]-L*(1-high))
                need(B <= L*C*delta + tail + 1e-12, "four laws with dual bound")
            checks += 1
    print("conditional two-outcome instruments", checks)


def orders():
    # Two rank tables on four places. One final place is exempt.
    tables = list(product((0, 1), repeat=4))
    weights = (F(1, 8), F(1, 4), F(5, 8))
    least = {}
    for a, b in product(tables, repeat=2):
        key = sum(a), sum(b)
        r = mean(weights, [int(i != j) for i, j in zip(a[:-1], b[:-1])])
        least[key] = min(least.get(key, F(1)), r)
        excess = max(0, abs(key[0] - key[1]) - 1)
        need(sum(weights[:excess]) <= r, "weight of distinct witnesses")
        for budget in (F(0), F(1, 8), F(1, 4), F(3, 8), F(1)):
            d = max(k for k in range(4) if sum(weights[:k]) <= budget)
            if r <= budget:
                need(abs(key[0] - key[1]) <= 1+d, "finite rank allowance")
        if abs(key[0] - key[1]) > 1:
            need(r >= min(weights), "every ordering has a witness")
    for key, r in least.items():
        need((not r) == (abs(key[0] - key[1]) <= 1), "pairing criterion")
    # Equality in (7) is not enough for exclusion in the statistical model.
    witness = least[2, 0]
    shared = (F(1), F(0))
    beta = (1 - witness, witness)
    need(witness == F(1, 8) == exercise([shared] * 3, beta, F(0), witness),
         "leak at equality")
    print("rank pairs", len(tables)**2, "sharp example r=s=", witness)


def repeated_slots():
    """A signed witness fixes spectator bits. Count it once per visible mark."""
    weights = (F(1, 8), F(1, 4), F(5, 8))
    tables = list(product((0, 1), repeat=4))
    failed_old_bound = False
    for width in (2, 3, 8):
        for a, b in product(tables, repeat=2):
            # The last mark is exempt. The same rank rule holds for all
            # fillings, but only one standardized filling witnesses a failure.
            left = {(u, z): bit for u, bit in enumerate(a) for z in range(width)}
            right = {(u, z): bit for u, bit in enumerate(b) for z in range(width)}
            gap = abs(sum(left.values()) - sum(right.values()))
            marks = {u for u, z in left if u < 3 and left[u, z] != right[u, z]}
            mass = sum((weights[u] for u in marks), F(0))
            d = max(k for k in range(4) if sum(weights[:k]) <= mass)
            excess = max(0, gap - width)
            need((excess + width - 1) // width <= len(marks) <= d,
                 "multiplicity of standardized witnesses")
            need(gap <= width + width*d, "corrected finite bound")
            if (width, gap, d) == (2, 4, 1):
                failed_old_bound = gap > width + d
    need(failed_old_bound, "missing hostile control for duplicate witnesses")
    print("repeated slots: G=2, d=1, gap=4, uncorrected bound 3, corrected 4")


def cyclic():
    # One reader multiplies matrices, the other follows three signed paths.
    def matrix(g):
        k, signs = g
        return tuple(tuple(signs[i] * int(j == (i+k) % 3)
                           for j in range(3)) for i in range(3))

    def read(x, y):
        X, Y = matrix(x), matrix(y)
        return sum(X[i][j] * Y[j][i] for i, j in product(range(3), repeat=2))

    def follow(x, y):
        k, a = x
        l, b = y
        return sum(a[i] * b[(i+k) % 3] for i in range(3) if (i+k+l) % 3 == i)

    signs = [(a, b, a*b) for a, b in product((1, -1), repeat=2)]
    group = list(product(range(3), signs))
    table = [[F(read(x, y)) for y in group] for x in group]
    need(all(read(x, y) == follow(x, y) for x, y in product(group, repeat=2)),
         "two cyclic readers")
    rank = 0
    for col in range(len(group)):
        pivot = next((i for i in range(rank, len(group)) if table[i][col]), None)
        if pivot is None:
            continue
        table[rank], table[pivot] = table[pivot], table[rank]
        row = table[rank]
        for i in range(rank+1, len(group)):
            t = table[i][col] / row[col]
            table[i] = [a-t*b for a, b in zip(table[i], row)]
        rank += 1
    need(rank == 9, "nine readings")
    print("two cyclic readers, 12 x 12, exact rank", rank)


def field():
    import check_m1 as m

    n = 4096
    labels = ("straight", "hidden0", "hidden1")
    records = [m.register(n, tag)(m.corner) for tag in labels]
    need(len(set(records)) == 3, "the actual retained records differ")
    m.independent(records)
    m.regular_identity()
    samples = [m.sample(n, label) for label in labels]
    (_, straight), (a, x), (b, y) = samples
    need(straight[1, 1] == 0 and x[1, 1] == -4 and y[1, 1] < -3,
         "straight and two hidden defects")
    need(a == b and len(a) == 74 and all(len(pair) == 2 for pair in a),
         "equal signed differences, distinct full inputs")
    print("two readers, three records, n", n, "equal hidden differences", 2*len(a))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--field", action="store_true", help="also run the original D8 pair")
    args = parser.parse_args()
    cyclic()
    finite()
    trials()
    conditional_measurements()
    orders()
    repeated_slots()
    if args.field:
        field()
