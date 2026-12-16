"""Literal-address check of the stopping charge in expected branch calls."""
from check_whole_word_cost import Z, p, P, one, zero, need

E, R, T, Y, B, W, C = (1 << i for i in range(7))
source = [('SourceI', E)]
ze = source*2
swap = [('CX', (E, C)), ('CX', (C, E)), ('CX', (E, C))]
zc = swap+ze+swap


def schedule(late, inverse=True):
    bits = (E, T, Y, B, W, C) if late else (E, R, T, Y, B, W)
    front = [('birth', bit) for bit in bits]
    gc = [('G', C)]
    pre = source+[('A', E)]+gc+[('birth', R)] if late else source+[('A', E)]
    post = (zc+gc+zc if inverse else gc) if late else []
    return (front+pre+[('CX', (E, R)), ('CX', (E, B))]+ze+post+
            ze+[('B', E)]+ze+source*3+
            [('G', B), ('CX', (R, T)), ('G', T), ('CX', (R, T))])


mu, small, high = one+P[2], one+p+P[3], one-P[4]


def code(lengths, marks, signed, cost, direct):
    # D and d are opposite direct signs, X and x opposite cross signs.
    stack, masses, length = [0], dict.fromkeys('DdXx', zero), zero
    leaves = []
    for n, label in zip(lengths, marks):
        j = stack.pop()
        while j < n:
            stack.append(j+2)
            j += 1
        need(j == n, "prefix length")
        masses[label] += P[n]
        length += Z(n)*P[n]
        leaves.append((P[n], n, int(label in 'Xx')))
    need(not stack and sum(masses.values(), zero) == one, "complete tree")
    need((masses['D']-masses['d'], masses['X']-masses['x']) == signed, "signs")
    need(masses['D']+masses['d'] == direct and length == mu*cost, "positive price")
    return cost, direct, leaves


# h=6. Both extreme S masses cost B. Unsplit p forces L mass r by
# (p-p^2)+p^4=p^2. Splitting p costs >=1+p, and R_direct >=p^2.
s, l = (P[5], P[4]), (P[2], P[4])
gold = ((code((2, 4, 5, 2), 'DXDd', s, small, high),
         code((2, 4, 5, 2), 'XXDx', s, small, P[5])),
        (code((1, 3, 4), 'DdX', l, mu, high),
         code((2, 3, 2), 'DxX', l, one+p, P[2])))
other = (code((2, 4, 6, 7, 2), 'DDXdd', (Z(2)*P[6], P[6]), small+P[5], one-P[6]),
         code((1, 3, 5, 6), 'DdDX', (Z(2)*P[3], P[6]), mu+P[4], one-P[6]))
mono = code((1, 2), 'Dd', (P[3], zero), one, one)


def solve(word, initial, switch, k):
    n = 0
    types = {0: initial}   # S=0, L=1
    layers = []
    for op, bit in word:
        if op == 'birth':
            for x, t in types.items():
                need(not x & bit and t == (initial+n+bin(x).count('1')) % 2, "H at birth")
            n += 1
        layer, after = {}, {}
        for x, h in types.items():
            if op in ('SourceI', 'CX'):
                z = x if op == 'SourceI' else x ^ (bit[1] if x & bit[0] else 0)
                ends, tags, options = (z, z), (h, h), (mono,)
            else:
                if op != 'birth':
                    need(types[x ^ bit] == 1-h, "two input types")
                ends, tags = (x, x ^ bit), (1-h, h)
                replace = op in switch and not x & Y
                options = (other[h],) if replace else gold[h]
            for z, t in zip(ends, tags):
                need(after.setdefault(z, t) == t, "inconsistent type transport")
            layer[x] = ends, options
        layers.append(layer)
        types = after
    need(set(types) == set(range(1 << n)), "terminal addresses")

    need(all(t == (initial+n+bin(x).count('1')) % 2
             for x, t in types.items()), "final H")
    # Backward through the literal gates. Both 10 and 11 stop.
    values = {x: zero if x & R else Z(k) for x in types}
    policy = []
    for layer in reversed(layers):
        selected, prior = {}, {}
        for x, ((d, c), options) in layer.items():
            scores = [a+b*values[d]+(one-b)*values[c] for a, b, _ in options]
            prior[x] = min(scores)
            selected[x] = options[scores.index(prior[x])]
        policy.append(selected)
        values = prior

    # Independent positive leaf sum, carried in length units until the last check.
    mass, length = {0: one}, zero
    for layer, chosen in zip(layers, reversed(policy)):
        out = {}
        for x, q in mass.items():
            for w, size, cross in chosen[x][2]:
                z = layer[x][0][cross]
                out[z] = out.get(z, zero)+q*w
                length += q*w*Z(size)
        need(sum(out.values(), zero) == one, "mass")
        mass = out
    need(len(mass) == 1 << n and all(zero < q for q in mass.values()), "full support")
    extra = sum((q for x, q in mass.items() if not x & R), zero)
    need(length+Z(k)*extra*mu == mu*values[0], "forward and backward disagree")
    return values[0]


def signs():
    # SourceI has order four. Z_c must undo both swaps on each full address.
    for bit, gates in ((E, ze), (C, zc)):
        for x in range(128):
            z, phase = x, 0
            for op, a in gates:
                if op == 'CX':
                    z ^= a[1] if z & a[0] else 0
                else:
                    phase += int(bool(z & a))
            need(z == x and phase == 2*bool(x & bit), "paid sign")
    # Normalized columns (sqrt(p)y,x), (-x,sqrt(p)y). Z G Z reverses
    # precisely the off-diagonal signs. The two inputs use the same angle.
    for y, x in ((one, p), (p+p, P[3])):
        need(p*y*y+x*x == one and y*x-x*y == zero, "inverse block")


def compare(late, k, inverse=True):
    word = schedule(late, inverse)
    fixed = sum(op in ('CX', 'SourceI') for op, _ in word)
    need(fixed == 14+late*16*inverse, "common paid gates")
    costs = {}
    for c in ('', 'A', 'B', 'AB'):
        cs, cl = (solve(word, h, c, k) for h in (0, 1))
        need(cl < cs, "orientation")
        costs[c] = cs, cl
        if c:
            need(cs > costs[''][0], "S comparison")
            wins = not late and k == 4 and 'A' in c
            need(cl < costs[''][1] if wins else cl > costs[''][1], "L comparison")
    print("late, charge, common =", late, k, fixed, "S,L in order gold,A,B,AB:",
          list(costs.values()))
    return costs


if __name__ == "__main__":
    signs()
    q0 = Z(2)*P[3]
    q1 = p*(P[2]+P[9])+P[2]*q0
    need(zero < q1 < q0 and Z(2)*q0 < one, "distinct initialized responses")
    for cross, expected in ((p, q0), (P[3], P[2]+P[9])):
        need(p*cross*cross+P[2]*(one-cross*cross) == expected, "phase before rotation")
    need((one-Z(2)*P[2]) == P[3], "copy coefficient")
    for k in (1, 4):
        old = compare(False, k)
        late = compare(True, k)
        plain = compare(True, k, False)
        need(all(d-e == Z(16) for c in late for d, e in zip(late[c], plain[c])),
             "positive law with and without paid helper inversion")
    need(old['AB'][1]-old[''][1] == Z(34478743962, -55787779620), "early defect")
