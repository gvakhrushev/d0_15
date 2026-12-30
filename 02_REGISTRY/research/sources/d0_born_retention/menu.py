"""Exact finite menu for depth one. Use --emit to print each repeatable probe.

The search that suggested words.json is irrelevant to acceptance. Expand
the four commands from the checked 16-component board, compare the maps
on a basis, then evaluate whole paths over Z[t] with no floating point.
All errors and charges below are measured in units of 1/360.
"""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

DIR = Path(__file__).resolve().parent
PARENT = DIR.with_name("d0_born_splitter")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def pinned(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, path)
    return raw


pinned(PARENT / "controls.py", "14a4726d674ca8b2b64433f04ba703e692a6aeab6537a936d89e25c7e089f9d6")
pinned(PARENT / "board.py", "ed9859d9ca41c71b5ae73da89afa629f8d5293c2b0ddd5563a93f19ec3c7c4df")
board = runpy.run_path(str(PARENT / "board.py"))
O, I, P, T = (board[k] for k in ("O", "I", "P", "T"))
EDGES = dict(zip("abcd", [(0, 2), (0, 3), (1, 2), (1, 3)]))
SPELL = {a: board["script"](i, j, False) for a, (i, j) in EDGES.items()}
C, S = 2*P-I, 2*(P*T)
START = (I, O, O, O)
A = range(4)
UNITS = 360
CLAIM = 135  # 3/8 of the trials


def run(z, word, fixed=None):
    x = list(z)
    for a in word:
        i, j = EDGES[a]
        require(fixed not in (i, j), ("visited", word, fixed))
        x[i], x[j] = C*x[i] - S*x[j], S*x[i] + C*x[j]
    require(sum((v.sq() for v in x), O) == I, "norm")
    return tuple(x)


def on_basis():
    require(C.sq() + S.sq() == I, "unit turn")
    for a in EDGES:
        for k in A:
            z = board["basis"](k, 0)
            out = board["play"](z, SPELL[a])
            predicted = run(tuple(row[0] for row in z), a)
            require(out == tuple((v, O, O, O) for v in predicted), (a, k))


def reaches_cell(z):
    # The real components of record 1 are (3,0,0,0).
    for v, w in zip(z, START):
        gap = 6*(v-w)
        require((I-gap).sign() > 0 and (I+gap).sign() > 0, "outside start cell")


def forces(weights, i):
    # An exact test against ALL subsets omitting i. The original question
    # has mass weights[i] because every operation on this leg avoids i.
    paid = [UNITS*x for x in weights]
    goal = (UNITS+1)*I
    x = paid[i]
    require((2*x-goal).sign() > 0 or any(
        a != i and (paid[a]-x-I).sign() > 0 and (2*x+paid[a]-goal).sign() > 0
        for a in A), ("no margin", i))
    for mask in range(16):
        if mask >> i & 1:
            continue
        mass = sum((weights[a] for a in A if mask >> a & 1), O)
        diff = UNITS*(mass - weights[i])
        require((diff-I).sign() > 0 or (-diff-I).sign() > 0, ("ambiguous", i, mask))


def label(word):
    return "".join(SPELL[a] for a in word)


def visit(tree, z, prefix, i, j, k, emit):
    def leg(z, w, addr, before):
        y = run(z, w, addr)
        require(z[addr] == y[addr], "moved")
        if w:
            forces([a.sq() for a in y], addr)
            emit((addr, before, w))
        return y
    if isinstance(tree, str):
        require(i != 0, "terminal address")
        reaches_cell(leg(z, tree, i, prefix))
        # Empty continuation already in the start cell. No test needed.
        return I if tree else O
    u, v, left, right = tree
    a = leg(z, u, i, prefix)
    b = leg(a, v, k, prefix+u)
    next_prefix = prefix + u + v
    fourth = 6 - i - j - k
    extra = (int(bool(u))+int(bool(v)))*I + UNITS*b[fourth].sq()
    return (extra + visit(left, b, next_prefix, i, j, k, emit)
            + visit(right, b, next_prefix, j, i, k, emit))


def check(row):
    (i, j, k), start, (left, right) = row
    require(len({i, j, k}) == 3 and {i, j, k} <= set(A) and i*j != 0, "triple")
    z = run(START, start)
    probes = []
    charge = UNITS*(I - z[i].sq() - z[j].sq())
    charge += visit(left, z, start, i, j, k, probes.append)
    charge += visit(right, z, start, j, i, k, probes.append)
    require((CLAIM*I-charge).sign() > 0, "unpaid")
    require(len(probes) == len(set(probes)), "duplicate test")
    cap = next(b for b in range(CLAIM+1) if (b*I-charge).sign() > 0)
    return probes, cap


def main():
    require(sys.argv[1:] in ([], ["--emit"]), "usage: menu.py [--emit]")
    raw = pinned(DIR / "words.json",
                 "e7e710c80abb61b2e4f18475ab731690377cd02fb6c8634305b64f454a46ebe5")
    rows = json.loads(raw)
    require(sorted(tuple(sorted(r[0])) for r in rows) == list(combinations(A, 3)), "coverage")
    on_basis()
    if "--emit" in sys.argv:
        print("triple\taddress\tprefix\tcontinuation\traw_prefix\traw_continuation")
    else:
        print(SPELL)
        print("triple  tests  max blocks  max letters  stop strictly below")
    for row in rows:
        probes, cap = check(row)
        key = "".join(map(str, sorted(row[0])))
        if "--emit" in sys.argv:
            for i, a, b in probes:
                print(key, i, a, b, label(a), label(b), sep="\t")
        else:
            blocks = max(len(a+b) for _, a, b in probes)
            letters = max(len(label(a+b)) for _, a, b in probes)
            print(f"{key:6} {len(probes):6} {blocks:11} {letters:12}  {cap}/360")


if __name__ == "__main__":
    main()
