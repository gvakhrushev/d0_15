"""Single marked input at each square G in the actual KA fixtures, in Z[a].

The mark is a fresh R2 birth and a CX from the target. Each check branches
from the original prefix. It does not keep a measured copy in later gates.
Applying the result to the original word requires the same local response
for both flag values and for the corresponding unmarked gate.
"""
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
base = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups")
for directory in (here, here.parent/"2026-12-15", base/"2026-12-15"):
    if (directory/"check_coherent_copy.py").is_file():
        sys.path.insert(0, str(directory))
        break

from check_coherent_copy import f, program, test_record
from check_single_sign_clock_gauge import a, add, mul, need, neg, one, p, zero


def sub(x, y):
    return add(x, neg(y))


def sq(x):
    return mul(x, x)


def rotate(x, y):
    return sub(mul(a, x), mul(p, y)), add(mul(p, x), mul(a, y))


def coherent(cols):
    # Twice the normalized input (1,1,1,1)/2. Keep the common numerator.
    out = {}
    for col in cols:
        for i, x in col.items():
            need(i not in out, "overlapping Spin contributions in the same row")
            out[i] = x
    return out


def observe(prior, tagged, after, u, v, n):
    x, y = prior.get(u, zero), prior.get(v, zero)
    # Only the target and the fresh flag vary, all spectators fixed.
    before = [(mul(a, x), mul(p, y)), (mul(p, x), mul(a, y))]
    result = []
    for h in (0, 1):
        entries = (u+h*n, v+h*n)
        need(tuple(tagged.get(i, zero) for i in entries) == before[h], "fresh flag")
        pair = tuple(after.get(i, zero) for i in entries)
        need(pair == rotate(*before[h]), "actual G on the tagged input")
        need(add(*map(sq, pair)) == add(*map(sq, before[h])), "old joint mass")
        result.append(pair)
    (s, t), (d, e) = result
    det = sub(mul(sq(s), sq(e)), mul(sq(t), sq(d)))
    xy = mul(x, y)
    dif = sub(sq(x), sq(y))
    need(det == mul(f.ap(12), mul(xy, add(add(dif, dif), xy))), "exact determinant")
    if x == y == zero:
        need(det == zero, "dark background")
        return 0
    need(x != zero and y != zero and det != zero, "unresolved bright pair")
    return 1


def check_word(word, name, expected):
    prefix = f.eye(4)
    active, inactive, common, steps = 0, 0, 0, 0
    for gate in word:
        n = len(gate.src)
        if len(gate.dst) == n and len(gate.cols[0]) == 2:
            steps += 1
            mask = max(gate.cols[0])
            need(gate == f.golden(n, mask)[0], "exact square rotation")
            birth = f.birth(n)[0]
            copy = f.cx(2*n, mask, n)[0]
            rotation = f.golden(2*n, mask)[0]
            tagged = f.join(copy, f.join(birth, prefix))
            after = f.join(rotation, tagged)
            # If the mark is not read, there is a coherent eraser G CX G*.
            # Only operator equality is checked; its implementation has costs.
            eraser = f.join(rotation, f.join(copy, rotation.adj()))
            need(f.join(eraser, after) == f.join(rotation, f.join(birth, prefix)),
                 "unread witness transport")
            whole = tuple(coherent(M.cols) for M in (prefix, tagged, after))
            for u in range(n):
                if u & mask:
                    continue
                v = u ^ mask
                hits = sum(observe(col, tag, post, u, v, n)
                           for col, tag, post in zip(prefix.cols, tagged.cols, after.cols))
                hit = observe(*whole, u, v, n)
                need(hits == hit, "single coherent coverage")
                active += hits
                inactive += 4-hits
                common += hit
        prefix = f.join(gate, prefix)
    need((steps, active, inactive) == expected and active == common, "coverage")
    print(name, steps, "G steps;", active, "bright pairs;", inactive,
          "dark Spin/background pairs; same bright support on one coherent column")


def controls():
    # One-sided x=1,y=0 leaves proportional rows; f=(p^2,2) is not identity.
    for t in (a, p):
        s, u = rotate(t, zero)
        need(add(mul(sq(s), sq(p)), mul(sq(u), add(one, one))) == sq(t),
             "one-sided counterexample")
    # x=y=1, omitting the common input normalization on both sides.
    # Different output scales for each flag evade the two constraints.
    s, t = rotate(a, p)
    d, e = rotate(p, a)
    A, B, C, D = sq(s), sq(t), sq(d), sq(e)
    need(s != zero and t != zero and d == zero and e == one, "fixture")
    need(add(A, B) == one, "first flag norm")
    # First flag only: f=(1+B,1-A) with 1-A=B>0. Second flag unchanged.
    need(add(mul(A, add(one, B)), mul(B, sub(one, A))) == one,
         "flag-dependent scales keep both totals")
    need(mul(A, B) != zero, "changed logical mass")
    # A single total, without resolving the flag, is insufficient as well.
    r, q = add(A, C), add(B, D)
    need(add(mul(r, add(one, q)), mul(q, sub(one, r))) == add(one, one),
         "unresolved total")
    need(mul(r, q) != zero, "total-only counterexample")
    print("controls: one-sided input, flag-dependent frames, unresolved total")


if __name__ == "__main__":
    old, by_event = program(4)
    _, by_head = program(16)
    test_record((old, by_event, by_head))
    check_word(old, "KA4", (7, 224, 672))
    check_word(by_event, "KA7(e)", (8, 256, 768))
    check_word(by_head, "KA7(r)", (8, 248, 776))
    controls()
