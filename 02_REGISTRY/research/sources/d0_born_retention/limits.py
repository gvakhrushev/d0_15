"""Remove one restriction at a time. No numerical steering or new physical assumptions."""
from itertools import combinations, product


A = range(4)
PAIRS = list(combinations(A, 2))


def require(value, *info):
    if not value:
        raise ValueError(info)


def choose(pair, r):
    """A question-dependent device. Its high bit still transmits s versus v."""
    if pair == (0, 1):
        return 0 if r[0] == 9 else 1 if r[1] == -9 else 2
    if pair == (2, 3):
        return 2 if r[2] >= 4 else 3 if r[3] == -9 else 0
    i, j = pair
    return i if r[i] == -9 else j if r[j] == -9 else (1-i if r[0] == 9 else 5-j)


def different_laws():
    cells = 0
    s = (9, 0, 0, 0)
    v = (6, -3, 4, 4)
    marks = {}
    for r in product(range(-9, 10), repeat=4):
        # Superset of feasible rounded real parts. Ignore imaginary parts
        # and include tied endpoints to test a stronger requirement.
        if sum(max(0, 2*abs(a)-1)**2 for a in r) > 18**2:
            continue
        cells += 1
        for pair in PAIRS:
            y = choose(pair, r)
            require(y in A, pair, r)
            for a in pair:
                key = pair, a, r[a]
                require(marks.setdefault(key, a == y) == (a == y), key)
    for pair in PAIRS:
        for a in pair:
            observed = {b for (p, i, _), b in marks.items() if p == pair and i == a}
            require(observed == {True, False}, pair, a)
        require(choose(pair, s) < 2 <= choose(pair, v), pair)
    require(len({choose(pair, s) for pair in PAIRS}) > 1, "same law")
    return cells


def no_termination():
    cases = empty = 0
    for den in range(1, 9):
        for x in product(range(den+1), repeat=4):
            if sum(x) != den:
                continue
            for i, j in PAIRS:
                m = x[i] + x[j]
                for left in range(m+1):
                    y = list(x)
                    y[i], y[j] = left, m-left
                    # Joint law with an integer denominator, even when m = 0.
                    scale = m or 1
                    J = [[0]*4 for _ in A]
                    for a in A:
                        if a in (i, j):
                            for b in (i, j):
                                J[a][b] = x[a]*y[b]
                        else:
                            J[a][a] = scale*x[a]
                    require([sum(row) for row in J] == [scale*a for a in x], x, y)
                    require([sum(col) for col in zip(*J)] == [scale*a for a in y], x, y)
                    for a in A:
                        if a not in (i, j):
                            require(J[a][a] == scale*y[a], i, j, x, y, a)
                    cases += 1
                    empty += m == 0
    return cases, empty


def receipt():
    # A bit after a known binary question, a four-way receipt before it.
    require(all((j, a == i) != (j, b == i) for j, i, a, b in product(A, repeat=4)
                if a == i and b != i), "lost old answer")
    for triple in combinations(A, 3):
        answers = [tuple(a == i for i in triple) for a in A]
        for size in (1, 2, 3, 4):
            possible = any(len(set(zip(mapping, answers))) == len(set(mapping))
                           for mapping in product(range(size), repeat=4))
            require(possible == (size == 4), triple, size)


def main():
    receipt()
    cells = different_laws()
    rows, empty = no_termination()
    require((cells, rows, empty) == (47449, 12468, 264), cells, rows, empty)
    print("Question-dependent cells:", cells, "pairs:", len(PAIRS))
    print("Transfers:", rows, "zero touched mass:", empty)


if __name__ == "__main__":
    main()
