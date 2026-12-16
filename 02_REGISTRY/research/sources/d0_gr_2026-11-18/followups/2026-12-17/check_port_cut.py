"""Exact port and marked-cut test on KA4, KA7(e), KA7(r) in Z[a].

The supplied miniature KA words start with Spin4 alone. They birth e,b,r,t.
An explicit AD2 is prepended here. The archived bit stays a spectator.
SourceI on the newly born e uses paid routing through the original port.
The test concerns open amplitudes. No heat or equality of clock costs is
asserted between the original words and their routed extensions.
"""
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
base = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups")
for path in (here, here.parent/"2026-12-15", base/"2026-12-15"):
    if (path/"check_coherent_copy.py").is_file():
        sys.path.insert(0, str(path))
        break

from check_coherent_copy import effect, f, program, test_record
from check_single_sign_clock_gauge import a, add, mul, need, neg, one, p, scatter, zero

PORT, ARCH, E, B, R, T = 4, 8, 16, 32, 64, 128


def swap(n, x, y):
    xy, yx = f.cx(n, x, y)[0], f.cx(n, y, x)[0]
    return [xy, yx, xy]


def slot(i, bits):
    # Low two bits are Spin, then port and archive, then the original WORK.
    return (i & 3) + 4*bits + 4*(i & ~3)


def lift(gate):
    cols = [{} for _ in range(4*len(gate.src))]
    for j, col in enumerate(gate.cols):
        for bits in range(4):
            cols[slot(j, bits)] = {slot(i, bits): u for i, u in col.items()}
    return f.plain(cols, 4*len(gate.dst))


def spectator(gate, bit):
    # Commutation with both bit tests detects control as well as overwrite.
    for j, col in enumerate(gate.cols):
        if any((i ^ j) & bit for i in col):
            return False
        if gate.cols[j ^ bit] != {i ^ bit: u for i, u in col.items()}:
            return False
    return True


def expected(K):
    # AD3 on both old inputs, including their relative phase. A fresh
    # canonical amplitude stays on the port, independent of the KA births.
    cols = []
    for j in range(8):
        cols.append({slot(i, 2*(j//4)+s): mul(u, v)
                     for i, u in K.cols[j % 4].items() for s, v in enumerate((a, p))})
    return f.plain(cols, 4*len(K.dst))


def extend(word):
    need(word[:4] == [f.birth(n)[0] for n in (4, 8, 16, 32)], "literal four KA births")
    need(all(len(g.src) == len(g.dst) == 64 for g in word[4:]), "KA square suffix")
    need(word[-1] == f.cx(64, 16, 32)[0], "last paid writer CX")
    steps = [f.birth(8)[0]]+swap(16, PORT, ARCH)
    need(f.serial(steps) == expected(f.eye(4)), "AD2 on all eight columns")
    n = 256
    route = swap(n, PORT, E)
    source = f.source(n)[0]
    # Identify the actual non-SourceI gates by their complete matrices.
    square = [(f.golden(64, x)[0], f.golden(n, 4*x)[0]) for x in (4, 8, 32)]
    square += [(f.cx(64, x, y)[0], f.cx(n, 4*x, 4*y)[0])
               for x, y in ((4, 16), (4, 8), (16, 8), (16, 32))]
    for gate in word:
        if len(gate.dst) > len(gate.src):
            physical = [f.birth(4*len(gate.src))[0]]
        elif gate == f.source(64)[0]:
            physical = route+[source]+route
        else:
            physical = [new for old, new in square if gate == old]
            need(len(physical) == 1, "identified physical gate")
        need(f.serial(physical) == lift(gate), "full interface after each KA letter")
        need(all(spectator(g, ARCH) for g in physical), "old qubit never addressed")
        steps.extend(physical)
    need(len(steps) == len(word)+4+36, "six independently routed SourceI calls")
    need(not spectator(f.cx(n, ARCH, E)[0], ARCH), "hidden old-bit control detected")
    return steps


def take(A, r):
    return f.plain(A.cols[:r], len(A.dst))


def scale(c, A):
    return f.plain([{i: mul(c, v) for i, v in col.items()} for col in A.cols], len(A.dst))


def subtract(A, B):
    need(A.src == B.src and A.dst == B.dst, "subtraction shape")
    cols = [dict(col) for col in A.cols]
    for col, sub in zip(cols, B.cols):
        for i, value in sub.items():
            scatter(col, i, neg(value))
    return f.plain(cols, len(A.dst))


def sector(Y, head):
    return f.plain([{i: v for i, v in col.items() if bool(i & R) == head}
                    for col in Y.cols], len(Y.dst))


def gram(Y):
    return f.join(Y.adj(), Y)


def defect(n):
    # Orthogonal complement of the real R2, not a second preparation.
    return f.plain([{i: neg(p), i+n: a} for i in range(n)], 2*n)


def reverse(steps, Y):
    bad = []
    for j in reversed(range(len(steps))):
        g = steps[j]
        x = f.join(g.adj(), Y)
        if len(g.src) < len(g.dst):
            residual = f.join(defect(len(g.src)).adj(), Y)
            failed = any(residual.cols)
            need(failed == (f.join(g, x) != Y), "birth residual iff outside range")
            if failed:
                bad.append(j)
        Y = x
    return bad, Y


def cuts(prefix, last, mix, q):
    # Before the last actual CX, P_r = X_r X_r*. The child may keep more
    # than the image of P_r. Its projector for m>=r is B_m B_m*/(1-q).
    c = add(one, neg(q))
    X = f.join(prefix, mix)
    Y = f.join(last, X)
    C, A = sector(Y, False), sector(Y, True)
    need(gram(X) == f.eye(8), "eight input isometry")
    need(gram(C) == scale(c, f.eye(8)) and gram(A) == scale(q, f.eye(8)), "effects")
    need(all(i & (R | T) != R | T for col in Y.cols for i in col), "11 absent")
    for r in range(1, 9):
        yr, ar = take(Y, r), take(A, r)
        for m in (r, 8):
            child = take(C, m)
            held = f.join(child, f.join(child.adj(), yr))
            loss = subtract(scale(c, yr), held)
            need(loss == scale(c, ar), "only the stopped output leaks")
            need(gram(loss) == scale(mul(mul(c, c), q), f.eye(r)), "F=qI on P")
            # Thus det(I-zF)=(1-zq)^r exactly, at any 0<z<1.
        short = take(C, r-1)
        lost = subtract(scale(c, yr), f.join(short, f.join(short.adj(), yr)))
        wrong = scale(q, f.eye(r))
        wrong.cols[-1] = {r-1: one}
        need(gram(lost) == scale(mul(c, c), wrong), "one lost continuation costs j(1)")


def check(name, word, q):
    physical = extend(word)
    steps, last = physical[:-1], physical[-1]
    mix = f.serial([f.golden(8, PORT)[0], f.source(8)[0]])
    need(gram(mix) == f.eye(8), "input frame")
    need(all(len(col) == 2 and len({i//4 for i in col}) == 2
             and len({i % 4 for i in col}) == 2 for col in mix.cols), "old-Spin mixing")
    prefix = f.eye(8)
    parasites = {}
    for j, g in enumerate(steps):
        if len(g.src) != len(g.dst):
            need(g == f.birth(len(g.src))[0], "actual R2")
            parasites[j] = f.join(defect(len(g.src)), take(prefix, 1))
        prefix = f.join(g, prefix)
    need(list(parasites) == [0, 4, 5, 6, 7], "archive, e, b, r, t births")
    need(f.join(last, prefix) == expected(f.serial(word)), "full AD2-KA transport")
    bad, recovered = reverse(steps, f.join(prefix, mix))
    need(not bad and recovered == mix, "every input passes all five reverse tests")
    cuts(prefix, last, mix, q)
    # A residual at each possible birth separately. Subsequent operations
    # are the actual suffix. No phase-independent replacement of a gate.
    for j, v in parasites.items():
        for g in steps[j+1:]:
            v = f.join(g, v)
        need(gram(v) == f.eye(1) and not any(f.join(prefix.adj(), v).cols),
             "unit extra column orthogonal to all eight port inputs")
        bad, back = reverse(steps, v)
        need(bad == [j] and not any(back.cols), "unique defect found backwards")
        out = f.join(last, v)
        if j == 6:
            need(not any(i & (R | T) == R | T for i in out.cols[0]), "valid record")
            need(gram(sector(out, True)) == scale(add(one, neg(q)), f.eye(1)),
                 "wrong head birth changes terminal probability to 1-q")
            wider = f.plain(prefix.cols+v.cols, len(prefix.dst))
            need(gram(wider) == f.eye(9), "full port plus a ninth direction")
            # Hold the entire head-zero subspace in the child.
            F = gram(sector(f.join(last, wider), True))
            need(F != scale(q, f.eye(9)) and F.cols[8][8] == add(one, neg(q)),
                 "full continuation alone cannot repair the ninth direction")
        if j == 0:
            need(gram(sector(out, True)) == scale(q, f.eye(1)),
                 "same scalar alone does not certify the birth")
        if j == 7:
            need(any(i & (R | T) == R | T for i in out.cols[0]), "tail defect gives 11")
    print(name, "KA steps", len(word), "with AD2 and routing", len(physical),
          "old-Spin ranks 1..8, five birth defects distinguished")


def main():
    original, by_e = program(4)
    other, by_r = program(16)
    need(original == other and by_e != by_r, "three literal words")
    test_record([original, by_e, by_r])
    A = f.serial([f.birth(4)[0]]+[f.golden(8, 4)[0]]*3)
    Q = effect(A, 4).cols[0][0]
    q = add(f.ap(4), mul(f.ap(6), Q))
    need(q not in (zero, one, add(one, neg(q))), "two nonempty branches and q != 1-q")
    for name, word in (("KA4", original), ("KA7(e)", by_e), ("KA7(r)", by_r)):
        check(name, word, q)
    print("q in Z[a]", q, "F=qP, missing one continuation replaces q by 1")


if __name__ == "__main__":
    main()
