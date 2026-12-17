"""A synchronized clock, LB46 endpoints and a regular archive transport.

Z[sqrt(p)] for the two physical small report laws.  A prime reduction is
used for the large exact nonzero observability minor and regression checks.
Congruences by themselves do not certify equalities over the reals.
"""
from itertools import product
from math import isqrt
from check_retained_batch import block, old, zero, one, p, need, dec, tail

MOD, A = 1000039, 370275
P = A*A % MOD


def pair(x, y, sign=1):
    return ((A*x-sign*P*y) % MOD, (sign*P*x+A*y) % MOD)


def rank(rows):
    basis = {}
    for row in rows:
        for i, t in enumerate(row):
            if t % MOD == 0:
                continue
            if i not in basis:
                a = pow(t, -1, MOD)
                basis[i] = [(a*x) % MOD for x in row]
                break
            row = [(x-t*y) % MOD for x, y in zip(row, basis[i])]
    return len(basis)


def xor(x, gate):
    a, b = gate
    return x ^ (b if x & a else 0)


def layer(gates, copies=64):
    # For every input and output, keep (coefficient, actual binary length).
    cols = []
    for x in range(copies):
        t = {x: (1, 0)}
        for gate in gates:
            new = {}
            for y, (c, l) in t.items():
                if isinstance(gate, tuple):
                    z = xor(y, gate)
                    need(z not in new, "permutation")
                    new[z] = c, l
                else:
                    bit = abs(gate)
                    b = (1 if gate > 0 else -1)*(-1 if y & bit else 1)
                    need(y not in new and (y ^ bit) not in new, "one route per entry")
                    new[y] = A*c % MOD, l+1
                    new[y ^ bit] = b*P*c % MOD, l+2
            t = new
        cols.append(t)
    return cols


def step(cols, v):
    out = [0]*len(cols)
    for x, c in enumerate(v):
        if c:
            for y, (u, _) in cols[x].items():
                out[y] += u*c
    return [t % MOD for t in out]


def inner(x, y):
    return sum(a*b for a, b in zip(x, y)) % MOD


def close_gate(g):
    return tuple(a if isinstance(a, tuple) else -a for a in reversed(g))


def power_bank(n):
    # Each requested G is accompanied by three other rotations. Two
    # consecutive layers give G^2 and the three exact identities.
    out = []
    for j in range(n):
        extra = [1 << i for i in range(n) if i != j][:3]
        out.extend([(1 << j, *extra), (1 << j, *[-x for x in extra])]*(1 << j))
    return out


def paid_check(word, d):
    powers = [pow(P, j, MOD) for j in range(12)]
    cnt = 0
    start = d[:]
    for gates in word:
        cols = layer(gates)
        out = [None]*len(cols)
        for x, col in enumerate(cols):
            need(sum(powers[k] for _, k in col.values()) % MOD == 1, "Born partition")
            for y, (a, k) in col.items():
                cnt += 1
                iy = (d[x]+k) % 2
                need(out[y] in (None, iy), "single info on each row")
                out[y] = iy
                c = (d[x]+iy+k)//2
                raw = c-d[x]-iy
                need(raw >= 1 and 2*c == d[x]+iy+k, "positive path code")
                b = powers[raw]*pow(A, d[x]+iy, MOD) % MOD
                need(a in (b, (-b) % MOD), "one signed coefficient")
        need(None not in out, "covers all columns")
        d = out
    need(start == d, "boundary grade")
    return cnt


def clock():
    need(all(MOD % j for j in range(2, isqrt(MOD)+1)), "prime")
    need((A**4 + A**2 - 1) % MOD == 0, "ring homomorphism")
    # r,t,u.  e.g. query with q=p^2, t starts in v.  u is a clean
    # receiving port, synthesized by G then inverse.  Guards are 8,16,32.
    actions = [4, -4, 1, 2, (1, 2), 2, (1, 2), (2, 4), (4, 2), (2, 4)]
    forward = [(g, 8, 16, 32) if j % 2 == 0 else (g, -8, -16, -32)
               for j, g in enumerate(actions)]
    back = [close_gate(g) for g in reversed(forward)]
    mixer = power_bank(6)
    word = forward + back + mixer
    d = [bin(x).count("1") % 2 for x in range(64)]
    count = paid_check(word, d)
    eye = [[int(i == j) for j in range(64)] for i in range(64)]
    v = eye[0]
    active = []
    for j, g in enumerate(forward):
        active.append(v[:] if j < 7 else (w[:] if j < 9 else None))
        v = step(layer(g), v)
        need(inner(v, v) == 1, "paid input norm")
        if j == 6:
            # Heads are registered here, first input of CX(t,u).
            one_row = [a if i & 1 else 0 for i, a in enumerate(v)]
            zero_row = [(a-b) % MOD for a, b in zip(v, one_row)]
            need(inner(one_row, one_row) == P*P % MOD, "first leakage")
            need(inner(zero_row, zero_row) == P, "still active")
            need(not any(a for i, a in enumerate(one_row) if i & 6), "10 already done")
            need(any(a for i, a in enumerate(zero_row) if i & 2), "0 tail live")
            w = zero_row
        if j in (7, 8):
            w = step(layer(g), w)
            need(inner(w, w) == P, "full leak on final 0, normalized by p")
            need(bool(any(a for i, a in enumerate(w) if i & 2)) == (j == 7),
                 "first joint completion after the second XOR")
    need(all(not a or not i & 2 for i, a in enumerate(v)), "port clear")

    # Compute the full Gram on each active input, including the moving
    # projector at the seventh interface and the true disappearance at nine.
    def leakage(a, b, step_data):
        image = step(step_data, a)
        norm = inner(a, a)
        kept = 0 if b is None else inner(image, b)**2 * pow(inner(b, b), -1, MOD)
        return (inner(image, image)-kept)*pow(norm, -1, MOD) % MOD
    observed_f = [leakage(active[j], active[j+1], layer(forward[j])) for j in range(9)]
    need(observed_f == [0]*6 + [P*P % MOD, 0, 1], "complete active Gram")

    def circuit(seq):
        mat = eye
        for gates in seq:
            u = layer(gates)
            mat = [step(u, x) for x in mat]
        return mat

    need(circuit(forward+back) == eye, "inverse on every column")
    # A true change to a column pair on the same layout: reflected forward
    # programmes have the same monodromy even on all unprepared columns.
    variant = forward[:]
    variant[4] = ((2, 1), *forward[4][1:])
    need(circuit(variant) != circuit(forward), "different forward word")
    need(circuit(variant+list(map(close_gate, reversed(variant)))) == eye,
         "full inverse also on changed word")
    need(circuit(variant+back) != eye, "a frozen inverse is not a reflection")
    s = circuit(mixer)
    # Independent formula for the tensor product of six powers.
    rot = []
    for j in range(6):
        a, b = 1, 0
        for _ in range(2 << j):
            a, b = pair(a, b)
        rot.append((a, b))
    for x, row in enumerate(s):
        for y, t in enumerate(row):
            val = 1
            for j, (a, b) in enumerate(rot):
                c = 1 << j
                val = val*(a if not (x ^ y) & c else (-b if x & c else b)) % MOD
            need(t == val, "full monodromy")
    # Rank 64 mod a prime proves rank 64 over the actual number field.
    def observed(op):
        row = eye[0]
        rows = []
        for _ in range(64):
            rows.append(row)
            row = [inner(row, col) for col in op]
        return rank(rows)
    need(observed(s) == 64, "cyclic on the whole fibre")
    # Only signed returns of the one prepared axis. Invert their Gram
    # to recover the full one-period matrix in a (nonorthogonal) cyclic basis.
    x = eye[0]
    moments = []
    for _ in range(65):
        moments.append(x[0])
        x = [inner(x, col) for col in s]
    g = [[moments[abs(j-i)] for j in range(64)] for i in range(64)]
    k = [[moments[abs(j+1-i)] for j in range(64)] for i in range(64)]
    need(rank(g) == 64, "full signed return Gram from one axis")
    z = [a + b for a, b in zip(g, k)]
    for i in range(64):
        j = next(j for j in range(i, 64) if z[j][i])
        z[j], z[i] = z[i], z[j]
        inv = pow(z[i][i], -1, MOD)
        z[i] = [v*inv % MOD for v in z[i]]
        for j in range(64):
            if j != i:
                factor = z[j][i]
                z[j] = [(u-factor*v) % MOD for u, v in zip(z[j], z[i])]
    rec = [v[64:] for v in z]
    need([v[:64] for v in z] == eye, "computed inverse")
    # rec is similar to s, not equal in the displayed coordinates.
    need(sum(rec[i][i] - s[i][i] for i in range(64)) % MOD == 0, "trace")
    need(sum(rec[i][j]*rec[j][i]-s[i][j]*s[j][i]
             for i, j in product(range(64), repeat=2)) % MOD == 0, "trace square")
    need(moments[1] and [c*c % MOD for c in moments] ==
         [(((-1)**j)*c)**2 % MOD for j, c in enumerate(moments)], "phase loss")
    print("65 signed root returns, invertible Gram, two full traces recovered")
    need(observed(eye) == 1, "bare inverse is dark for the root")
    bad = circuit([tuple(1 << i for i in (0, 1, 2, 3))]*2)
    need(observed(bad) < 64, "equal powers fail")
    print("full clock", len(word), "layers x 64 slots,", count,
          "paid arrows; root rank 64, plain inverse 1")


def real_reports():
    # Physical bank on both Spin columns, apart from the tensor guards,
    # whose state is common to the two outcomes. New receiving cell 256.
    u = 256
    hand = [('CX', (old.T, u)), ('CX', (u, old.T)), ('CX', (old.T, u))]
    rates = []
    for flip in (False, True):
        base = block(flip)[:-len(tail)]
        masses = []
        for spin in (0, 1):
            t = old.run((0, spin), base)
            # Blank u is implicit |0> here. G^-1 v=|0> is checked separately.
            q = zero
            for (x, z), (a, b) in t.items():
                need(z == spin and a*b == zero, "real branch")
                if x & old.R:
                    need(not x & old.T, "sharp 10")
                    q += a*a+p*b*b
            masses.append(q)
            for k in range(4):
                r = old.run((0, spin), base+hand[:k])
                need(any(x & old.T and not x & old.R for x, _ in r) == (k < 2),
                     "otherwise hidden tail")
                need(not any(x & old.R and x & (old.T | u) for x, _ in r),
                     "10 needs no handoff")
                if k >= 2:
                    expect = {(x ^ (old.T | u) if x & old.T else x, s): a
                              for (x, s), a in t.items()}
                    need(r == expect, "unmeasured coherent transfer")
        need(masses[0] == masses[1], "Spin independence")
        rates.append(masses[0])
    need(rates[0] < rates[1] and p*p < rates[0], "sensitivity")
    print("actual LB46 effects", *(dec(q) for q in rates))


def role():
    # Coordinates +/- 1,i,j,k encoded by a sign and two unit bits.
    # Distinguish eight formal group basis elements on a disjoint test sector.
    def mult(x, y):
        i, j = x & 3, y & 3
        sign = (x ^ y) & 4
        if i and j and (i == j or (i, j) in [(2, 1), (3, 2), (1, 3)]):
            sign ^= 4
        return sign | (i ^ j)
    odd = [x for x in range(16) if bin(x).count("1") % 2]
    action = [[odd[mult(g, odd.index(x))] if x in odd else x
               for x in range(16)] for g in range(8)]
    for g, h in product(range(8), repeat=2):
        need([action[g][x] for x in action[h]] == action[mult(g, h)], "group law")
        need(sorted(action[g]) == list(range(16)) and action[g][0] == 0, "monomial")
        need(all((x in odd) == (action[g][x] in odd) for x in range(16)), "grade")
    need(len({c[odd[0]] for c in action}) == 8, "eight independent columns on test")
    need(action[1][odd[2]] != action[2][odd[1]], "noncommutation")
    print("full eight-class test on odd sector, untouched zero address")


def port_cycle():
    # Coordinates (payload, parity). The initial zero address is (0,0).
    # All pairs rotate on both layers, only pair zero accumulates G^2.
    for n in range(1, 8):
        m = 1 << (n-1)
        dim = 2*m
        def phase(layer_no, j):
            return 1 if not layer_no or not j else -1

        # Test all cells on the two layers, then both parity cycles.
        for layer_no, j, b, t in product(range(2), range(m), range(2), range(2)):
            i, o = 2+(b ^ layer_no), 2+(t ^ (layer_no ^ 1))
            k = 1+(b != t)
            c = (i+o+k)//2
            need(c > 0 and 2*c == i+o+k, "paired integer charge")
            s = phase(layer_no, j)
            v = pair(1-b, b, s)[t]
            need(v*v % MOD == pow(P, k, MOD), "pair charge and orientation")
        need(sorted(2*((j+1) % m)+b for j, b in product(range(m), range(2)))
             == list(range(dim)), "parity wiring")

        def advance(x):
            y = [0]*dim
            for j in range(m):
                a, b = x[2*j:2*j+2]
                for layer_no in range(2):
                    a, b = pair(a, b, phase(layer_no, j))
                k = 2*((j+1) % m)
                y[k:k+2] = [a, b]
            return y

        x = [1]+[0]*(dim-1)
        orbit = []
        for j in range(dim):
            orbit.append(x)
            x = advance(x)
        h = P**3 % MOD
        need(x[0] == (2*h*h-1) % MOD, "second seam crossing")
        gram = [[inner(u, v) for u in orbit] for v in orbit]
        for j, row in enumerate(gram):
            expect = [0]*dim
            expect[j] = 1
            expect[(j+m) % dim] = h
            need(row == expect, "two-block root Gram")
        need(rank(gram) == dim, "stable cyclic rank")
    print("three archive layers: exact Gram pattern for 2..128 slots")


def regular_transport():
    # Finite quotient of the KJ8 relabelling. Two independent phase
    # switches on the first wire, an exit Y, a full CX to R and empty
    # storage. The bit flags are first-degree characters, not a claim
    # of faithfulness of this quotient to arbitrarily long words.
    # Q8 coordinates 0..7 use xor 4 for central multiplication by -1.
    def column(x, setting):
        stage, wires, g, flags = x
        if stage == 3:
            return {x: one}
        control = wires & 1
        switch = (1 << stage) if stage < 2 and control else 0
        minus = bool(setting & switch)
        out = wires ^ (2*control if stage == 2 else 0)
        return {(stage+1, out, g ^ (4 if minus != leaf else 0),
                 flags ^ switch ^ (leaf << (2+stage))): weight
                for leaf, weight in enumerate((p, p*p))}

    def perm(x, setting, skip_r=False):
        stage, wires, g, flags = x
        if skip_r and stage == 3:
            return x
        sign = bin(flags & setting).count("1") % 2
        return stage, wires, g ^ (4*sign), flags

    states = list(product(range(4), range(4), range(8), range(32)))
    for setting in range(4):
        stale = 0
        for x in states:
            u = perm(x, setting)
            need(perm(u, setting) == x, "regular permutation")
            source = column(x, 0)
            need(sum(source.values(), zero) == one, "positive columns")
            target = column(u, setting)
            need({perm(y, setting): w for y, w in source.items()} == target,
                 "whole positive step including CX and stored columns")
            # Deliberately omit the conjugation on the passive store.
            broken = {perm(y, setting, True): w for y, w in source.items()}
            stale += broken != column(perm(x, setting, True), setting)
        need((stale > 0) == bool(setting), "stale archive frame detected")
    print("full regular conjugacy with archive CX:", len(states),
          "columns x 4 settings, stale frame rejected")


def changes():
    # Two independent future gate settings, including a change on the
    # conditional 0 branch. Feedback is an unweighted sum over reached rows.
    q0, q1 = p*p, p*p+p*p*p*p*p
    for a, b in product((q0, q1), repeat=2):
        need((one-a)+a == one and (one-b)+b == one, "all live")
        need((a+b)-(q0+q0) == (a-q0)+(b-q0), "independent trace moments")
    # Conditional frame signs for the marker using three phase calls.
    for x, y in product((0, 1), repeat=2):
        need((x+y-(x ^ y)) % 4 == 2*x*y, "path marker")
    # All marker histories can be recovered, no rank counted at blank input.
    for i in range(16):
        for j in range(16):
            need(sum((-1)**bin(k & (i ^ j)).count("1") for k in range(16))
                 == 16*int(i == j), "formal sums of ordered labels")
    print("path markers and single-address changes checked")


if __name__ == "__main__":
    real_reports()
    clock()
    role()
    port_cycle()
    regular_transport()
    changes()
