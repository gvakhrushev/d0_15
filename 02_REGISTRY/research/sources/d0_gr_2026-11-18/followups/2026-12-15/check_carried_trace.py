"""KC2–KC10 on one carrier. All scalar arithmetic is exact in Z[a]."""
from itertools import product
from pathlib import Path
import sys

import check_cylinder_clock as f
from check_first_halt import analyse
from check_single_sign_clock_gauge import a, add, mul, need, neg, one, p, power, total, zero

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "d0_native_execution_domain_2026-10-24"))
import native_execution as native


def norm2(vector):
    return total(mul(c, c) for c in vector)


def golden_weight(bits):
    return f.ap(len(bits) + sum(bits))


def cut(n, k):
    def expand(prefix):
        if len(prefix) == n or len(prefix) + sum(prefix) >= k:
            yield prefix
        else:
            for i in (0, 1):
                yield from expand(prefix + (i,))
    return tuple(expand(()))


def trace_on_cut(carrier, columns):
    # R = sum of outer products. Do not assume it commutes with projection.
    n = len(next(iter(columns[0])))
    results = {}
    for x in carrier:
        tail = list(product((0, 1), repeat=n-len(x)))
        results[x] = norm2(total(mul(col[x+y], golden_weight(y)) for y in tail)
                           for col in columns)
    return results


def test_cuts():
    n = 3
    leaves = list(product((0, 1), repeat=n))
    cuts = [cut(n, k) for k in range(1, 2*n+1)]
    need(cuts[0] == ((0,), (1,)) and list(cuts[-1]) == leaves, "full cuts")
    for k, (old, new) in enumerate(zip(cuts, cuts[1:]), 1):
        w = (1,)*((k+1)//2) if k % 2 else (0,) + (1,)*(k//2)
        need(w in old and w in new, "carried leaf")
    count = 0
    for flips in product((0, 1), repeat=2**n-1):
        rows, _ = analyse(n, flips)
        root = rows.adj().cols[0]
        for j, word in enumerate(leaves):
            i, expected = 0, one
            for bit in word:
                expected = mul(expected, (a, p)[flips[i] ^ bit])
                i = 2*i + 1 + bit
            need(expected == root[j], "order of physical addresses")
        col = dict(zip(leaves, (root[j] for j in range(len(leaves)))))
        tables = [trace_on_cut(c, [col]) for c in cuts]
        need(total(tables[-1].values()) == one, "unit root")
        retained = True
        for lhs, rhs in zip(tables, tables[1:]):
            common = set(lhs).intersection(rhs)
            need(common and all(lhs[x] == rhs[x] != zero for x in common), "same numerator")
            kept = total(lhs.values()) == total(rhs.values())
            if kept:
                for x, y in rhs.items():
                    parent = next(t for t in lhs if x[:len(t)] == t)
                    need(y == mul(lhs[parent], power(golden_weight(x[len(parent):]), 2)),
                         "all children determined")
            retained &= kept
        need(retained == (not any(flips[1:])), "KC5 including first freedom")
        count += int(retained)
    need(count == 2, "two first angles in the discrete test")
    return count


def test_raw_counterexample():
    leaves = tuple(product((0, 1), repeat=2))
    v, h = (a, p), (neg(p), a)
    columns = [{(i, j): mul(v[i], v[j]) for i, j in leaves}]
    for x in (0, 1):
        columns.append({(i, j): mul(v[x], h[j]) if x == i else zero for i, j in leaves})
    old, mid, final = (trace_on_cut(cut(2, k), columns) for k in (1, 2, 4))
    need(old == {(0,): p, (1,): power(p, 2)}, "compressed old detector")
    for i in (0, 1):
        for j in (0, 1):
            need(final[i, j] == old[i,], "each final letter fair")
    need(total(final.values()) == add(one, one), "trace doubles")
    need(mid[1,] == old[1,] and total(mid.values()) == add(one, p),
         "B numerator unchanged but probability changed")
    mixed = {(i, j): mul(v[i], v[j ^ i]) for i, j in leaves}
    for i in (0, 1):
        need(norm2(mixed[i, j] for j in (0, 1)) == old[i,], "classical agreement")
    projected = trace_on_cut(cut(2, 1), [mixed])
    need(projected[0,] == p and projected[1,] != old[1,], "rank-one obstruction")


def cx(i, j):
    return native.Gate("CX", (i, j))


def swap(i, j):
    return [cx(i, j), cx(j, i), cx(i, j)]


def check_prefix():
    x, y, z, d, e, g, q = range(2, 9)
    call = native.Gate("SourceI", (y, 0, 1))
    body = ([cx(x, y), cx(x, z), native.Gate("G", (x,)), cx(x, z), cx(x, y),
             cx(x, d), cx(x, e), cx(x, g)] +
            swap(x, y) + [call] + swap(x, y) +
            [native.Gate("G", (j,)) for j in range(y, q)])
    shift = swap(y, q)
    sealed = (x, z, d, e, g)

    def legal(n, gates, old):
        job = native.Execution(n, (), old, tuple(gates), native.G_CX_SOURCE_I, y, (0, 1))
        return native.is_member(job, max_qubits=n, max_expanded_stages=len(gates))

    need(legal(q, body, ()) and legal(q+1, shift, sealed), "native stages")
    need(not legal(q+1, shift+[cx(y, x)], sealed), "no sealed access")

    def action(size, gate):
        indices = gate.wires
        if gate.op == "G":
            return f.golden(size, 1 << indices[0])[0]
        if gate.op == "CX":
            return f.cx(size, 1 << indices[0], 1 << indices[1])[0]
        need(gate == call, "fixed port")
        cols = []
        for j in range(size):
            if j & (1 << y):
                s = j % 4
                cols.append({j-s+t: one if zeta == 1 else neg(one)
                             for t, zeta in enumerate(native.L_I[:, s]) if zeta})
            else:
                cols.append({j: one})
        return f.plain(cols, size)

    def evaluate(gates):
        word = [f.birth(1 << i)[0] for i in range(2, q)]
        word.extend(action(1 << q, h) for h in gates)
        before = f.serial(word)
        word += [f.birth(1 << q)[0]] + [action(1 << (q+1), h) for h in shift]
        after = f.serial(word)
        for A in (before, after):
            need(f.join(A.adj(), A) == f.eye(4), "whole Spin isometry")
        for col, result in zip(before.cols, after.cols):
            expected = {}
            for idx, value in col.items():
                dst = (idx & ~(1 << y)) | (((idx >> y) & 1) << q)
                for bit, weight in enumerate((a, p)):
                    expected[dst | (bit << y)] = mul(value, weight)
            need(result == expected, "AD2 exact handoff")
        # Tensor contraction only. No outcome has been selected or measured.
        for A, width in ((before, q), (after, q+1)):
            cols = []
            for col in A.cols:
                row = {}
                for idx, value in col.items():
                    rest = tuple((idx >> j) & 1 for j in range(3, width))
                    f.scatter(row, idx % 8, mul(golden_weight(rest), value))
                cols.append(row)
            compressed = f.plain(cols, 8)
            if A is before:
                original = compressed
            else:
                need(original == compressed, "KC8 unchanged under AD2")
        return compressed, len(word), sum(len(h.src) for h in word)

    active, stages, dim = evaluate(body)
    baseline, _, _ = evaluate([h for h in body if h != call])
    need((stages, dim) == (30, 7164), "all pre-stage widths")
    P = f.plain([{i: one} if i < 4 else {} for i in range(8)], 4)
    Q = f.plain([{i-4: one} if i >= 4 else {} for i in range(8)], 4)
    for A in (active, baseline):
        U, V = f.join(P, A), f.join(Q, A)
        want = f.plain([{j: f.ap(18)} for j in range(4)], 4)
        need(U == f.plain([{j: f.ap(9)} for j in range(4)], 4), "KC8 direct")
        need(f.join(U.adj(), U) == want == f.join(V.adj(), V), "equal squares")
        cross = f.join(U.adj(), V)
        if A is active:
            need(V == f.plain([{j ^ 1: neg(f.ap(9)) if j & 1 else f.ap(9)}
                               for j in range(4)], 4), "KC8 return")
            need(all(add(cross.cols[i].get(j, zero), cross.cols[j].get(i, zero)) == zero
                     for i, j in product(range(4), repeat=2)), "cross term vanishes")
        else:
            need(cross == want, "without the phase the first freedom returns")
    return stages, dim


if __name__ == "__main__":
    test_raw_counterexample()
    print("KC | retained orientations", test_cuts(), "of 128 | stages and dimension",
          check_prefix(), "| Gram p^9 I for every first weight")
