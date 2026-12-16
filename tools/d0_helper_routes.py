"""Assign already eligible helper work without changing the assembly or its owners."""

from pathlib import PurePosixPath
import unicodedata


def _route_paths(row):
    """Canonical repository-relative POSIX names, preserving directory markers."""
    paths = []
    for name in row["paths"]:
        if not isinstance(name, str) or not name.strip() or "\\" in name or "\x00" in name:
            raise ValueError(f"unsafe repository path: {name!r}")
        path = PurePosixPath(name)
        if (not path.parts or path.is_absolute() or ".." in path.parts
                or any(part.casefold().rstrip(" .") in (".git", "nul") for part in path.parts)):
            raise ValueError(f"unsafe repository path: {name!r}")
        paths.append(path.as_posix() + ("/" if name.endswith("/") else ""))
    return paths


def _overlap(left, right):
    return any(a.startswith(b) or b.startswith(a) for a in left for b in right)


def _reservations(paths):
    # Include the separator so "work" never blocks "workbench".
    return tuple(unicodedata.normalize("NFC", name.rstrip("/").casefold()) + "/" for name in paths)


def assign(rows, workers, busy=()) -> list[dict]:
    """Find the best conflict-free batch for a small pool of interchangeable workers.

    The caller checks needs and depends before scheduling. Busy rows reserve their
    worker, id, semantic key and entire output subtrees, even outside this pool.
    Maximize batch size, total priority, then new (owner, role) combinations.
    Minimize total cost next. Break remaining ties in priority, cost, id order.
    """
    busy = tuple(busy)
    free = sorted(set(workers).difference(row["worker"] for row in busy))
    taken_ids = {row["id"] for row in busy}
    taken_keys = {row["key"] for row in busy}
    taken_paths = _reservations(p for row in busy for p in _route_paths(row))
    covered = {(row["owner"], row["role"]) for row in busy}
    candidates = []
    for row in rows:
        names = _route_paths(row)
        if (row["id"] not in taken_ids and row["key"] not in taken_keys
                and not _overlap(_reservations(names), taken_paths)):
            candidates.append(dict(row, paths=names))
    if not free or not candidates:
        return []
    candidates.sort(key=lambda row: (-row["priority"], row["cost"], row["id"]))
    if len({row["id"] for row in candidates}) != len(candidates):
        raise ValueError("duplicate helper id")

    paths = [_reservations(row["paths"]) for row in candidates]
    roles = [(row["owner"], row["role"]) for row in candidates]
    # Each group is a clique of pairwise conflicts, so at most one row can run.
    # Its earliest available member bounds the priority and tie breaks of a pick.
    conflicts = [set() for _ in candidates]
    groups = []
    group_of = []
    for j, row in enumerate(candidates):
        for i in range(j):
            if row["key"] == candidates[i]["key"] or _overlap(paths[i], paths[j]):
                conflicts[i].add(j)
        for number, group in enumerate(groups):
            if all(j in conflicts[i] for i in group):
                group.append(j)
                break
        else:
            number = len(groups)
            groups.append([j])
        group_of.append(number)

    def score(batch, diversity):
        return (len(batch), sum(candidates[i]["priority"] for i in batch),
                diversity, -sum(candidates[i]["cost"] for i in batch),
                tuple(-i for i in batch))

    best = ()
    best_score = score(best, 0)

    def search(batch, available, added):
        nonlocal best, best_score
        current = score(batch, len(added))
        if current > best_score:
            best, best_score = batch, current
        slots = len(free) - len(batch)
        if not slots:
            return
        for pos, i in enumerate(available):
            suffix = available[pos:]
            if len(batch) + min(slots, len(suffix)) < len(best):
                break
            # Bound this entire suffix, relaxing conflicts between groups.
            leaders = {}
            for j in suffix:
                leaders.setdefault(group_of[j], j)
                if len(leaders) == slots:
                    break
            head = tuple(leaders.values())
            possible = {roles[j] for j in suffix} - covered - added
            upper = score(batch + head, len(added) + min(len(head), len(possible)))
            if upper <= best_score:
                break
            rest = tuple(j for j in suffix[1:] if j not in conflicts[i])
            search(batch + (i,), rest, added | ({roles[i]} - covered))

    search((), tuple(range(len(candidates))), set())
    return [dict(candidates[i], worker=worker) for i, worker in zip(best, free)]
