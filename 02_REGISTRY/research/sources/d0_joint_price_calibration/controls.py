"""Small independent decisions for the same finite mask experiments. Standard library."""
from heapq import heappop, heappush
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from check_criteria import audit


def require(condition, message):
    if not condition:
        raise ValueError(message)


def size(s):
    return bin(s).count("1")


def compare(k, price, include_full=True):
    """Return minimum (no full step, at least one full step), all words and two ticks."""
    last = 1 << (2 * k)
    full, goal = 2 * last - 1, last - 1
    masks = [s for s in range(1, full) if size(s) <= k]
    if include_full:
        masks.append(full)
    # Dijkstra on actual states with one extra flag used only for reporting.
    queue = [(0, 0, False)]
    best = {(0, False): 0}
    while queue:
        cost, x, flag = heappop(queue)
        if best[x, flag] != cost:
            continue
        for s in masks:
            charge = price(x, s)
            require(type(charge) is int and charge > 0, "invalid price")
            key = x ^ s, flag or s == full
            new = cost + charge
            if key not in best or new < best[key]:
                best[key] = new
                heappush(queue, (new, *key))
    # Enumerate ordered pairs separately. The initial state is zero.
    by_pair = {False: [], True: []}
    for a, b in product(masks, repeat=2):
        if a ^ b == goal:
            by_pair[full in (a, b)].append(price(0, a) + price(a, b))
    flags = (False, True) if include_full else (False,)
    return tuple(best[goal, f] for f in flags), tuple(min(by_pair[f]) for f in flags)


def controls():
    linear = lambda x, s: 4 * size(s)
    for k, expected in [(1, ((8, 16), (8, 10))), (2, ((16, 24), (16, 15)))]:
        discounted = lambda x, s: min(4 * size(s), 3 * k + size(s))
        for p, costs in zip((linear, discounted), expected):
            require(compare(k, p) == (costs, costs), "wrong endpoint example")
            require(compare(k, p, False) == ((8*k,), (8*k,)), "small-only disagreement")

    # k=2. A uses masks 3 and 12, B uses 31 and 16. Each line changes
    # one premise of the mask-only criterion. The paired controls retain
    # all other bounds, the permitted masks, the target and two ticks.
    cases = [
        (11, {}, (16, 15)),
        (11, {5: 6}, (14, 15)),                  # one non-anchor pair below the floor
        (11, {16: 6}, (16, 17)),                 # restoration no longer tight
        (13, {}, (16, 17)),
        (13, {s: 4*size(s) + 2 for s in range(1, 31) if s != 16}, (20, 17)),
    ]
    for q, overrides, expected in cases:
        p = lambda x, s: q if s == 31 else overrides.get(s, 4 * size(s))
        require(compare(2, p) == (expected, expected), f"mask control {q}, {overrides}")

    # Same little prices. The full operation can have a different price
    # at the two ends. Verify all triangle inequalities, even on pairs
    # that are not enabled as single moves.
    table = ["case,goal,initial_above_12,restoration_above_12"]
    states = range(32)
    for first, second in product((11, 12, 13), repeat=2):
        def price(x, s):
            d = size(s)
            if d < 5:
                return (0, 4, 8, 9, 10)[d]
            if x in (0, 31):
                return first
            if x in (16, 15):
                return second
            return 13

        matrix = [[price(x, x ^ y) for y in states] for x in states]
        require(all(matrix[x][y] == matrix[y][x] and (matrix[x][y] == 0) == (x == y)
                    for x, y in product(states, repeat=2)), "not symmetric or separated")
        require(all(matrix[x][z] <= matrix[x][y] + matrix[y][z]
                    for x, y, z in product(states, repeat=3)), "triangle violation")
        arbitrary, two = compare(2, price)
        require(arbitrary == two == (16, 4 + min(first, second)), "wrong stateful decision")
        # The goal label is the path search result. Neither criterion labels it.
        goal = int(arbitrary[0] < arbitrary[1])
        table.append(f"{first}-{second},{goal},{int(first > 12)},{int(second > 12)}")
    check = audit("\n".join(table))
    require(check["ok"], str(check))
    print("\n".join(table))
    print("Independent omissions:", check["loss_if_removed"])

    # k=4, positive symmetric charges without the triangle constraint.
    # The edge 1 <-> 510 makes 0 --> 1 --> 510 --> 255 cost 31.
    # The next two cases give a tie and an unchanged decision even
    # though the same directed triangle test fails. Compare the state
    # criterion with the independently computed path minima.
    for middle in (19, 20, 21):
        def interior(x, s):
            if s == 511:
                return middle if x in (1, 510) else 31
            return 4 * size(s)

        require(interior(0, 511) > interior(0, 1) + interior(1, 511) + interior(510, 1),
                "expected violation of the triangle bound")
        unlimited, fixed = compare(4, interior)
        via = min(4*size(z) + interior(z, 511) + 4*size(z ^ 511 ^ 255) for z in range(512))
        require((unlimited, fixed) == ((32, middle + 12), (32, 35)), "bad interior decision")
        require(min(unlimited) == min(32, via) and (unlimited[1] > 32) == (via > 32),
                "state and path tests disagree")
        print("Interior", middle, "All words:", unlimited, "Two ticks:", fixed)


if __name__ == "__main__":
    controls()
