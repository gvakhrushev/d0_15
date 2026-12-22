#!/usr/bin/env python3
"""D0-ARCHIVE-NEUMANN-TICK-OWNER-001. Count factors in actual block words.

Use matrix order from left to right. PUP is separate from the k=0
archive term PUQ QUP. They have zero internal QUQ factors in common.
"""


def require(test, reason):
    if not test:
        raise AssertionError(reason)


def check_split(active, archive):
    zones = (9, 11, 13)
    return active == len(zones) and archive == sum(n - 1 for n in zones)


def archive_path(order):
    if not isinstance(order, int) or order < 0:
        raise ValueError("Expected nonnegative Neumann order")
    return ("PUQ",) + ("QUQ",) * order + ("QUP",)


def circulation_count(word):
    if word == ("PUP",):
        return 0
    if len(word) < 2 or word[0] != "PUQ" or word[-1] != "QUP" or any(
            block != "QUQ" for block in word[1:-1]):
        raise ValueError("Invalid active-to-active archive path")
    return word.count("QUQ")


def tick_index(k):
    return circulation_count(archive_path(k))


def main():
    require(check_split(3, 30) and not check_split(3, 32), "Zone decomposition")
    require(archive_path(0) != ("PUP",), "A return must enter the archive")
    require(tick_index(0) == circulation_count(("PUP",)) == 0, "Zero circulations")
    for cutoff in (0, 3, 30):
        terms = [archive_path(k) for k in range(cutoff + 1)]
        counts = [circulation_count(w) for w in terms]
        require(counts == list(range(cutoff + 1)), "Exactly one term per order")
        for k, word in enumerate(terms):
            require(len(word) == k + 2, "Count both boundary crossings")
            require(counts[k] not in (k - 1, k + 1, 2*k + 5), "Wrong index")
            if k:
                require(counts[k] > 0 and counts[k] != 2*k, "Positive delay")
    for bad in ((), ("PUQ",), ("QUP", "PUQ"), ("PUQ", "PUP", "QUP")):
        try:
            circulation_count(bad)
        except ValueError:
            continue
        raise AssertionError(f"Invalid block product accepted: {bad}")
    print("PASS_ARCHIVE_NEUMANN_TICK_OWNER  archive order k counts k internal factors and k+2 uses of U")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
