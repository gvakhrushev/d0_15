"""Independent finite controls for the comparison and the single blank.
Run with python3 -I -B -OO. No float thresholds or external data.
"""
from itertools import product
from pathlib import Path
import runpy


board = runpy.run_path(str(Path(__file__).with_name("board.py")))
basis, tick, play, script, plane, flip, target = (
    board[k] for k in "basis tick play script plane flip target".split()
)
I, O, T, P, total, require = (board[k] for k in "I O T P total require".split())
slots = range(4)
letters = "MWXYAB"


def routes():
    """Check all literal menus. A spectator is untouched on every step."""
    edges = tuple(product(range(2), range(2, 4), range(2)))
    chosen = {e for e in edges if not e[2] or e[0] + 2 == e[1]}
    require(len(chosen) == 6, "wrong reduced menu")
    counts = [0]*9
    for mask in range(256):
        menu = {e for n, e in enumerate(edges) if (mask >> n) & 1}
        usable = True
        for k in slots:
            sub = {(i, j, u) for i, j, u in menu if k not in (i, j)}
            covers = len({(i, j) for i, j, u in sub}) == 2
            # Can a choice of local axes make all acting rotations real?
            aligned = any(all((a[i] ^ a[j]) == u for i, j, u in sub)
                          for a in product((0, 1), repeat=4))
            require((covers and not aligned) == (len(sub) >= 3), "missed obstruction")
            usable &= covers and not aligned
        counts[len(menu)] += int(usable)
        require(menu != chosen or usable, "missing control")
    require(counts == [0]*6 + [8, 8, 1], "classification by number of blocks")
    for e in chosen:
        word = script(*e)
        require(len(word) == (10 if e[0] + 2 == e[1] else 12), "clock")
        for k, u in product(slots, repeat=2):
            v = basis(k, u)
            z = play(v, word)
            for offset in (0, 2):
                require(plane(z, offset) == target(plane(v, offset), *e), "wrong rotation")
    print("256 menus, 8 viable minima of size 6 for literal spectator control, 96 columns")


def times_t(x):
    # Coefficients modulo two, t^4=t^2+1. This ring is not a field.
    return ((x << 1) & 15) ^ (5 if x & 8 else 0)


def residue(z):
    return tuple(sum((a % 2) << n for n, a in enumerate(total(row).coeff())) for row in z)


def step(u, letter):
    if letter == "W":
        return u[0], u[1], u[3], u[2]
    if letter == "M":
        return tuple(times_t(x) ^ times_t(times_t(u[i ^ 2])) for i, x in enumerate(u))
    return u


def orbit():
    for i, j, letter in product(slots, slots, letters):
        v = basis(i, j)
        require(residue(tick(v, letter)) == step(residue(v), letter), "projection")
    s = basis(0, 0)
    seen, stack = set(), [residue(s)]
    while stack:
        v = stack.pop()
        if v not in seen:
            seen.add(v)
            stack.extend(step(v, c) for c in letters)
    require(seen == {(1, 0, 0, 0), (2, 0, 4, 0), (2, 0, 0, 4), (4, 5, 8, 8)},
            "unreachable or missing state")
    require(all(v[0] for v in seen), "blank went dark")
    require(residue(flip(s))[0] == 0 and residue(flip(s)) not in seen, "free NOT accepted")
    print("96 generator columns, 4 reachable residues, second stored input outside")


def price():
    v = basis(0, 0)
    root = T*(I+P)
    require(root.sq() == I+P and root.sign() == 1, "square root")
    rate, scale = I+P+root, I
    # Raw words may leave the terminal slice. Test the lower bound
    # on *every* nonzero component, not just on the first address.
    current, m, checked = v, 0, 0
    for c in "MWMXYMBXAWMYAB" * 11:
        current = tick(current, c)
        if c == "M":
            m += 1
            scale = scale*rate
        require(residue(current)[0] != 0, "lost blank")
        for i, row in enumerate(current):
            for x in row:
                if x != O:
                    a, b, d, e = x.coeff()
                    require((not a and not d) if (m + i//2) % 2 else (not b and not e),
                            "wrong component parity")
                    require(((x*scale).sq()-I).sign() >= 0, "conjugate floor")
                    checked += 1
    # One decoder, 0 maps to the first state, all other labels to the second.
    # Check both mixed comparisons and the much harder equal second pair.
    best, records = I, []
    scale = I
    for n in range(1, 146):
        v = play(v, script(0, 2, False))
        scale = scale*rate.sq()
        x = total(tuple(z.sq() for z in v[0]))
        require((x*scale.sq()-I).sign() >= 0 and x.sign() > 0, "false exact transfer")
        worst = 2*x*(I-x)
        require((2*x-worst).sign() >= 0, "bad union bound")
        if (best-x).sign() > 0:
            records.append(n)
            best = x
    require(records == [1, 6, 13, 46, 79, 112, 145], "wrong recurrence")
    require((10**6*x-2*I).sign() > 0 and (3*I-10**6*x).sign() > 0, "missed target")
    require((5*I-10**6*worst).sign() > 0 and (worst-x).sign() > 0, "comparison error")
    print(checked, "component bounds, 145 powers, 290 mixers give all four errors < 5/10^6")


def comparisons():
    """Rational numerators. No sampling, including the negative branch."""
    den = 4
    boxes = list(product(range(den+1), repeat=4))
    signals = [x for x in boxes if sum(x) == den]
    # In these loops x,d,C have denominator den. Outputs have denominator den^2.
    width = den**2
    cases, negative, laws = 0, 0, 0
    events = [tuple(j for j in slots if (i >> j) & 1) for i in range(16)]
    for d in boxes:
        c = den-sum(d)
        if min(d)+c < 0:
            continue
        laws += 1
        negative += int(c < 0)
        require(-den <= 3*c and c <= den, "invalid gain")
        table = []
        for x in signals:
            y = tuple(den*a+c*b for a, b in zip(d, x))
            require(min(y) >= 0 and sum(y) == width, "not normalized")
            table.append((x, y, [sum(y[j] for j in event) for event in events]))
        for (x, a, left), (z, b, right) in product(table, repeat=2):
            w = sum(min(u, v) for u, v in zip(x, z))
            shared = sum(min(u, v) for u, v in zip(a, b))
            require(shared == width - abs(c)*(den-w), "overlap identity")
            require(shared >= den*w and ((shared == den*w) == (x == z or c == den)),
                    "unexpected contraction")
            exact = False
            for p, q in zip(left, right):
                # All four cases, same decoder and independent labels.
                hh, gg = 2*p*(width-p), 2*q*(width-q)
                hg = p*q+(width-p)*(width-q)
                require(hh + hg >= width*shared, "one-sided overlap")
                require(hh + gg + 2*hg >= 2*(width**2-(width-shared)**2), "four errors")
                exact |= max(hh, gg, hg) == 0
            require(exact == (shared == 0), "exact comparison boundary")
            cases += 1
    require(negative > 0, "missing negative branch")
    print(laws, "laws including", negative, "negative,", cases, "pairs,", 16*cases, "tables")


def sharp():
    """Tight examples on the class allowing independent basis inputs."""
    for n in range(1, 41):
        for k in range(n+1):
            # c=k/n, background (1-c)/2 on each of slots 0 and 1.
            # Compare two basis inputs with decoder "slot 0 / rest".
            width = 2*n
            errors = [2*(n-k)*(n+k), (n+k)*(n-k)+(n-k)*(n+k)]
            require(all(2*e == width**2-4*k*k for e in errors), "lost equality")
            on_third = 2*(n-k)
            require((width-on_third)**2 == width**2-2*max(errors), "event gap")
    # At c=-1/3 the observation is any other address, uniformly.
    # Under a split into 12 versus 03 the conditional errors are exactly 4/9.
    for i, j in product((0, 1), repeat=2):
        mistakes = sum(((a in (1, 2)) != (b in (1, 2))) != (i != j)
                       for a, b in product(slots, repeat=2) if i != a and j != b)
        require(mistakes == 4, "threshold control")
    # One coupled fair bit can reproduce comparisons with identical marginals.
    for i, j in product((0, 1), repeat=2):
        for draw in (0, 1):
            require(((i ^ draw) != (j ^ draw)) == (i != j), "coupled-bit control")
        require(sum(((i ^ a) != (j ^ b)) != (i != j)
                    for a, b in product((0, 1), repeat=2)) == 2, "independence lost")
    print("860 gains with equality, 4/9 endpoint obstruction, shared-bit control")


if __name__ == "__main__":
    routes()
    orbit()
    price()
    comparisons()
    sharp()
