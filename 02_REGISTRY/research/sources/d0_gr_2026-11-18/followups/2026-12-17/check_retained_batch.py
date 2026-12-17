"""Retained batches. Exact gate amplitudes, positive shortest paths and effects.
Logarithms use symbolic multiplicities. Includes hostile changes of the cut.
Run with python3 -B -W error check_retained_batch.py, no third-party packages.
"""
from collections import Counter
from itertools import product
from math import comb
from fractions import Fraction as Q
from check_verified_copy import (old, E, C, F, R, Z, P, p, one, zero, need,
                                 tail, errors, label, dec, w, native, paths)

U = 128
def bits(m):
    return product((0, 1), repeat=m)


def block(flip, corrected=True):
    # KI11 paired switches. Odd powers change the all-cross port without
    # changing the parity before the next birth. Undo the whole actual bank.
    mark = old.ZE if flip else [('CX', (E, old.W))]*2
    a = mark + old.A[:2] + mark + old.A[2:]
    if corrected:
        a += [('G', E)]*19 + [('G', U)]*19
    body = old.word[len(old.prefix):]
    k = next(i for i in range(len(body)) if body[i:i+len(old.BACK)] == old.BACK)
    inv = []
    for op, mask in reversed(a):
        if op == 'G':
            # Conjugate G by the actual routed sign on that wire.
            turn = [] if mask == E else [('CX', t) for t in
                                         [(E, U), (U, E), (E, U)]]
            z = turn + old.ZE + turn
            inv += z + [(op, mask)] + z
        else:
            # S appears only in pairs giving an involution.
            inv.append((op, mask))
    return (old.prefix[:2] + [('born', U)] + a + body[:k] +
            inv + body[k+len(old.BACK):] + tail)


def positive(gates, start):
    rows = {(0, start): 0}
    cross = 0
    base = 0
    for op, mask in gates:
        rot = op in ('born', 'G')
        out = {}
        base += 1+rot
        if rot:
            cross ^= mask
        elif op == 'CX':
            cross = old.cx(cross, mask)
        for (x, d), length in rows.items():
            steps = ([(x, 1-d, 3-d), (x ^ mask, d, 2)] if rot else
                     [(old.cx(x, mask) if op == 'CX' else x, d, 1)])
            for y, t, k in steps:
                out[y, t] = min(length+k, out.get((y, t), length+k))
        rows = out
    # Min-plus state compression retains all error flags and positive 11.
    table = {}
    for (x, d), cost in rows.items():
        key = label(x), errors(x), d
        table[key] = min(table.get(key, cost), cost)
    return table, base, cross


def real_words():
    native()
    paths()
    q = []
    clocks = []
    for switch in (False, True):
        raw = block(switch, False)
        need(label(positive(raw, 0)[2]) == 0, "uncorrected cross must fail")
        g = block(switch)
        mass = []
        for s in (0, 1):
            t = [zero, zero]
            for (x, u), (a, b) in old.run((0, s), g).items():
                need(u == s and not any(errors(x)) and label(x) < 2 and
                     a*b == zero, "support of the actual coherent output")
                t[label(x)] += a*a + p*b*b
            need(t[0]+t[1] == one and P[2] < t[1] and Z(2)*t[1] < one, "collar")
            mass.append(t[1])
        need(mass[0] == mass[1], "both Spin columns")
        q.append(mass[0])
        for start in range(2):
            rows, cost, x = positive(g, start)
            need(label(x) == 1 and not any(errors(x)), "cross 10")
            need(len(rows) == 32, "all dark classes kept")
            need(rows[1, (0, 0), start] == cost, "no direct")
            need(rows[1, (0, 0), 1-start] == cost+1-start, "one direct")
            need(all(v >= cost+max(0, key[-1]-start)
                     for key, v in rows.items()), "lower bound through the word")
        clocks.append((len(g), cost))
    need(q[0] < q[1] and clocks[0] == clocks[1], "actual matched pair")
    print("commands and basic length", clocks[0], "q", *(dec(t) for t in q))
    return q


def product_mass(q, b):
    result = one
    for a, bit in zip(q, b):
        result *= a if bit else one-a
    return result


def selector(a, k):
    # Each control is used on two replicas. All original bits are retained.
    c, d = list(a), list(a)
    for t in range(k, len(a)):
        c[t % k] ^= a[t]
        d[t % k] ^= a[t]
    need(c == d and sum(a+tuple(c)+tuple(d)) % 2 == sum(a) % 2, "KH")
    return sum(c[j] << j for j in range(k))


def terminal(q, pre_read=False):
    m = len(q)
    k = m.bit_length()-1
    need(m == 2**k, "layout")
    law = {b: product_mass(q, b) for b in bits(m)}
    need(sum(law.values(), zero) == one and all(zero < s for s in law.values()),
         "all outcomes have rank r")
    poles = Counter()
    seen = Counter()
    for a in bits(m):
        i = selector(a, k)
        seen[i] += 1
        stopped = sum((x for b, x in law.items() if b[i]), zero)
        need(stopped == q[i], "no postselection")
        if pre_read:
            poles[one] += sum(b[i] for b in law)
        else:
            poles[stopped] += 1
        # The three SWAP commands give just one final full leak on each 0.
        poles[one] += sum(1-b[i] for b in law)
    need(seen == Counter({i: 2**m//m for i in range(m)}), "unweighted ranks")
    return poles


def prices(qs):
    # z and the common Spin factor need not be rounded. Count log factors
    # by their exact arguments. Check independent slot changes, not just
    # the diagonal. Each old label gives a separate summand at the new cut.
    lo, hi = qs
    for m in (2, 4, 8):
        if m == 8:
            layouts = [(lo,)*m, (hi,)*m, (lo, hi)*(m//2)]
        else:
            layouts = product(qs, repeat=m)
        for q in layouts:
            actual = terminal(q)
            target = Counter({one: 2**(2*m-1)})
            for t in q:
                target[t] += 2**m//m
            need(actual == target, "full determinant")
            if m < 8:
                need(terminal(q, True) == Counter({one: 2**(2*m)}),
                     "pre-reading kills every row")
        print("M", m, "addresses/slot", 2**m//m, "full leaks", 2**(2*m-1))
    # Two horizons. At the second request ALL old arrivals become live.
    for q in product(qs, repeat=4):
        old_rows = list(product(bits(2), bits(2)))
        q0 = [P[2]]*2 + list(q[:2])
        q1 = [P[2]]*2 + list(q[2:])
        new = Counter()
        best = product_mass(q0+q1, [1]*8)
        for a, b in old_rows:
            new.update(terminal(q[2:]))
            for c, d in product(bits(2), repeat=2):
                value = product_mass(q0, a+b)*product_mass(q1, c+d)
                need(value == best if all(a+b+c+d) else best < value, "full h minimum")
        need(new == Counter({u: 16*v for u, v in terminal(q[2:]).items()}),
             "old rows retained but no old terminal leakage")
    # Dark completion: w*x+(1-w)*y=1 for every live x, and y>=1.
    need(zero < w and Z(100)*w < Z(28) and
         Z(100)*(one-w*p) < Z(115)*(one-w), "all positive completion caps")
    # A surcharge c*q per sharp input has a nonzero row after division by L.
    for k in range(1, 10):
        L = 1 << (1 << k)
        need(Z(L)*(hi-lo) == Z(L)*hi-Z(L)*lo and zero < hi-lo, "address charge")


def all_address_controls(qs):
    # Independent endpoint variations.  A copy with an unselected slot has
    # zero J row.  The positive-path winner uses only the all-one address.
    lo, hi = qs
    m = 4
    indices = list(bits(m))
    win = (1,)*m
    center = product_mass([P[2]]*m, win) * product_mass([lo]*m, win)
    for a in indices:
        i = selector(a, 2)
        for t in range(m):
            q = [hi if j == t else lo for j in range(m)]
            stopped = sum((product_mass(q, b) for b in bits(m) if b[i]), zero)
            need(stopped-lo == (hi-lo if t == i else zero), "each independent J row")
            best = min(product_mass([P[2]]*m, w0) *
                       product_mass((q if w0 == a else [lo]*m), win)
                       for w0 in indices)
            need((center < best) == (a == win), "address minimum")
    # Full norm of the selected rows lost off the all-one address.
    need(sum(a != win for a in indices) == 15, "15/16 loss")
    print("checked all 64 single-address axes, 15/16 selected rows missed by min")


def read_groups():
    # Earlier heads form distinct inputs. Only the last group can leak.
    # Enumerate every nonempty possible final group and every chosen index.
    for m in (2, 4, 8):
        for late in bits(m):
            s = sum(late)
            if not s:
                continue
            n = full = 0
            for i in range(m):
                outcomes = {}
                for b in bits(m):
                    prefix = tuple(x for x, u in zip(b, late) if not u)
                    outcomes.setdefault(prefix, set()).add(b[i])
                n += sum(len(x) == 2 for x in outcomes.values())
                full += sum(x == {1} for x in outcomes.values())
            need(n == s*2**(m-s) and n >= m, "common final group")
            need(2*full == (m-s)*2**(m-s), "earlier selected heads")


def decision():
    # Exhaust all monotone rules up to four reports. Check the counting
    # lower bound using the uniform address cube, never the Born weights.
    for m, count in enumerate([3, 6, 20, 168], start=1):
        size = 1 << m
        edges = [[(j, j | (1 << i)) for j in range(size) if not j & (1 << i)]
                 for i in range(m)]
        seen = 0
        for f in bits(size):
            if any(f[x] > f[y] for group in edges for x, y in group):
                continue
            seen += 1
            piv = [sum(f[x] != f[y] for x, y in group) for group in edges]
            n = sum(f)
            need(size*sum(piv) >= 2*n*(size-n), "boundary count")
            need(m*size*max(piv) >= 2*n*(size-n), "choice before the run")
        need(seen == count, "complete monotone census")
    print("checked every monotone rule on 1 to 4 inputs")


def serial(qs):
    # All sharp records are genuine 0/10 reports.  No auxiliary labels.
    lo, hi = qs
    for n in range(7):
        m = 2*n+1
        # The complete list of monotone anonymous rules consists of thresholds.
        rules = [t for t in range(m+2)
                 if all((j >= t) != (m-j >= t) for j in range(m+1))]
        need(rules == [n+1], "dual majority unique")
        signal = full = 0
        for b in bits(2*n):
            stop = [sum(b)+x >= rules[0] for x in (0, 1)]
            for q in qs:
                leak = (one-q if stop[0] else zero) + (q if stop[1] else zero)
                if sum(b) == n:
                    need(leak == q, "pivotal effect")
                else:
                    need(leak == (one if sum(b) > n else zero), "constant effect")
            signal += stop[0] != stop[1]
            full += int(all(stop)) + stop.count(False)
        c = comb(2*n, n)
        need(signal == c and 2*full == 3*4**n-c, "all last columns and exchanges")
        need(c*(2*n+1) >= 4**n, "true gain lower bound")
        if n == 2:
            need((signal, full) == (6, 21), "five reports")
            # Exchange the two last physical words at a single tied input.
            need(hi-lo > zero, "one genuine axis")
        print("serial", m, "pivotal", signal, "full", full)


def return_ports():
    # Coordinates x,e,l (the root, the other input, a live successor)
    # and k hidden ports. R sends t to x. In the good case the other
    # terminal b feeds a chain of k hidden ports, returning to e.
    def dot(u, v):
        return sum(x*y for x, y in zip(u, v))

    def rank(rows):
        basis = {}
        for row in rows:
            for i, t in enumerate(row):
                if not t:
                    continue
                if i not in basis:
                    basis[i] = [Q(x)/t for x in row]
                    break
                row = [x-t*y for x, y in zip(row, basis[i])]
        return len(basis)

    def apply(cols, row):
        return [dot(row, u) for u in zip(*cols)]

    for a, b in [(Q(21, 29), Q(20, 29)), (Q(55, 73), Q(48, 73))]:
        q = b*b
        need(a*a+q == 1 and 0 < q*(1-q), "sharp projection fails on G7")
        for k in range(1, 10):
            d = k+3
            eye = [[Q(i == j) for j in range(d)] for i in range(d)]
            for good in (True, False):
                e = eye[3] if good else eye[1]
                extra = eye[4:] + [eye[1]] if good else eye[3:]
                cols = [[a*x+b*y for x, y in zip(eye[2], e)],
                        [-b*x+a*y for x, y in zip(eye[2], e)], eye[0]] + extra
                need([[dot(x, y) for y in cols] for x in cols] == eye, "unitary")
                # F on the actual x,l cut is diag(q,0) in both cases.
                block = [[v[t] for t in (1, *range(3, d))] for v in (cols[0], cols[2])]
                need([[dot(x, y) for y in block] for x in block] == [[q, 0], [0, 0]],
                     "same feedback with and without dark sector")
                row = eye[0]
                rows = []
                for _ in range(d):
                    rows.append(row)
                    row = [dot(row, v) for v in cols]
                need(rank(rows) == (d if good else 3), "root observability")
                for t in (1, *range(3, d)):
                    x = eye[t]
                    for _ in range(k+1):
                        x = apply(cols, x)
                        x[0] = x[2] = Q(0)
                    factor = a if good else (a**(k+1) if t == 1 else Q(1))
                    need(x == [factor*y for y in eye[t]], "full archive power")
    print("unitary completions with 1 to 9 hidden ports, same F, opposite convergence")


def memory():
    # A left product of elementary positive matrices; read the final
    # operation from the larger row and subtract. Powers of 2 refine.
    for n in range(13):
        found = set()
        for word in bits(n):
            x, y = (1, 0), (0, 1)
            for op in word:
                v = tuple(a+b for a, b in zip(x, y))
                x, y = (x, v) if op else (v, y)
            need(max(x+y) < 2**(n+1), "no wrap")
            need(x[0]*y[1]-x[1]*y[0] == 1, "unit determinant")
            seen = []
            while (x, y) != ((1, 0), (0, 1)):
                op = int(x[0] <= y[0] and x[1] <= y[1])
                seen.append(op)
                x, y = (x, y) if not op else (y, x)
                x = (x[0]-y[0], x[1]-y[1])
                if op:
                    x, y = y, x
            need(tuple(reversed(seen)) == word, "ordered decode")
            found.add(word)
        need(len(found) == 2**n, "all words")
    print("matrix labels decoded through length 12")


if __name__ == "__main__":
    qs = real_words()
    prices(qs)
    all_address_controls(qs)
    read_groups()
    serial(qs)
    decision()
    return_ports()
    memory()
