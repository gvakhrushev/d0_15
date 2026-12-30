"""Exact finite checks for the event comparison proof. Python 3.9+, stdlib."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb


def profile(weights):
    """Class of every proper event, including separate words of equal mass."""
    masks = range(1, (1 << len(weights)) - 1)
    mass = [sum(w for i, w in enumerate(weights) if (m >> i) & 1) for m in masks]
    # Row of comparisons to every possible later event.
    rows = {tuple(x == y for y in mass) for x in mass}
    assert len(rows) == len(set(mass))
    return len(rows)


def options(a, b, c, d):
    """Rows HH, HL, LH, LL. Try both branches before fixing a split."""
    return profile([c+d, a, b]), profile([a+b, c, d])


def audit_tables(bound):
    tested = passed = exceptional = 0
    for n in range(4, bound+1):
        for u, v, w in combinations(range(1, n), 3):
            a, b, c, d = u, v-u, w-v, n-w
            x, y = a+b, a+c
            if 2*x < n or 2*y < n:
                continue
            tested += 1
            ij, ji = options(a,b,c,d), options(a,c,b,d)
            if 4 not in ij or 4 not in ji:
                continue
            assert 2*x != n and 2*y != n
            # The next gate excludes a tied marginal after the chosen split.
            if (ij[0] != 4 or a == b) and (ij[1] != 4 or c == d):
                continue
            if (ji[0] != 4 or a == c) and (ji[1] != 4 or b == d):
                continue
            assert ij[0] == ji[0] == 4
            assert (ij[1] != 4 or c == d) and (ji[1] != 4 or b == d)
            passed += 1
            hi, lo = max(x,y), min(x,y)
            assert a == n-lo and 2*a > hi
            if hi == lo:
                assert 3*hi < 2*n
            else:
                exceptional += 1
                assert 3*hi > 2*n and lo == 2*(n-hi)
    assert passed > exceptional > 0
    return tested, passed, exceptional


def finite_law(n):
    # u_s = F_(2n+2-s)/F_(2n+2) keeps all needed ratios strictly positive.
    fib = [0, 1]
    for _ in range(2*n+1):
        fib.append(sum(fib[-2:]))
    u = [fib[2*n+2-s] for s in range(2*n+1)]
    assert all(u[s] == u[s+1]+u[s+2] for s in range(2*n-1))
    assert all(z > 0 for z in u)
    assert sum(comb(n,k)*u[n+k] for k in range(n+1)) == u[0]
    assert u[0]*u[2] != u[1]**2
    # A partial history with a heavier and b lighter outcomes costs a+2b.
    # Exchangeability reduces the two orders and all unused pairs to this table.
    for k in range(n-1):
        for b in range(k+1):
            s = k+b
            assert u[s+1] > u[s+2]
            pair = (u[s+2],u[s+3],u[s+3],u[s+4])
            assert sum(pair) == u[s] and options(*pair)[0] == 4
    if n <= 8:
        # Also form all 3^n histories from fully specified words independently.
        words = list(product((0,1), repeat=n))
        masses = {w: u[n+sum(w)] for w in words}
        counts = Counter()
        for w in words:
            for h in product(*[(None,bit) for bit in w]):
                counts[h] += masses[w]
        assert len(counts) == 3**n
        for h, m in counts.items():
            assert m == u[h.count(0)+2*h.count(1)]
            for i,j in combinations([r for r,b in enumerate(h) if b is None], 2):
                def read(a,b):
                    v = list(h)
                    v[i],v[j] = a,b
                    return counts[tuple(v)]
                table = [read(a,b) for a,b in product((0,1), repeat=2)]
                assert sum(table) == m
                assert options(*table)[0] == 4
                assert options(table[0],table[2],table[1],table[3])[0] == 4
    lo, hi = interval(n)
    y = F(u[1],u[0])
    assert lo < y < hi and lo**2+lo < 1 < hi**2+hi
    assert hi-lo == F(1,lo.denominator*hi.denominator)
    return y,lo,hi


def interval(n):
    lo, hi = F(1,2), F(2,3)
    for _ in range(n-3):
        lo, hi = 1/(1+hi), 1/(1+lo)
    return lo, hi


def robust(n):
    """One common hidden choice, then independent trials at the chosen bias."""
    eps, kappa = F(1,1000), F(1,10)
    p0, p1 = F(6179,10000), F(6182,10000)

    def word(h,l):
        return (p0**h*(1-p0)**l + p1**h*(1-p1)**l)/2

    def count(values, gap):
        # Greedy cover by intervals of length gap. The left endpoints
        # simultaneously witness a packing with all distances > gap.
        left = []
        for x in sorted(values):
            if not left or x > left[-1]+gap:
                left.append(x)
        return len(left)

    assert word(2,0) > word(1,0)**2
    states = 0
    for size in range(n-1):
        for h in range(size+1):
            l = size-h
            mass = word(h,l)
            a,b,c,d = [word(h+k,l+2-k)/mass for k in (2,1,1,0)]
            assert min(a,b,c,d) >= kappa and a+b+c+d == 1
            row = [a,b,c+d]
            vals = row + [1-w for w in row]
            assert count(vals,eps) <= 4 and count(vals,kappa/2) >= 4
            if n-size >= 4:
                lo,hi = interval(n-size)
                assert lo-F(6,5)*eps <= a+b <= hi+F(6,5)*eps
            states += 1
    lo,hi = interval(n)
    assert hi-lo+F(6,5)*eps < F(123,100000)
    # Enclose p by rational bisection, then certify whole-word errors
    # without evaluating an irrational number in floating point.
    a,b = F(1,2), F(2,3)
    for _ in range(60):
        c = (a+b)/2
        if c+c*c < 1:
            a = c
        else:
            b = c
    for k in range(1,n-2):
        lo,hi = interval(n-k+1)
        for l in range(k+1):
            w = word(k-l,l)
            bound = 2**l*k*(hi-lo+F(6,5)*eps)
            assert max(abs(w-v**(k+l)) for v in (a,b)) <= bound
    assert count([F(1,2), F(1,4), F(3,4)], kappa/2) == 3
    return states, word(2,0)-word(1,0)**2


def controls():
    # p^2,p^2,p^3 in Z[p] have coordinates (1,-1),(1,-1),(-1,2).
    # Subset sums represented exactly as pairs, no rounding.
    leaves = [(1,-1),(1,-1),(-1,2)]
    assert {tuple(sum(v[k] for v in s) for k in (0,1))
            for n in (1,2) for s in combinations(leaves,n)} == {
                (1,-1),(-1,2),(2,-2),(0,1)}
    assert profile([1,1,1,1,1]) == 4
    assert all(profile([1,1,1,1,k]) > 4 for k in (2,3,4))
    assert options(1,1,1,1) == (3,3)  # fair, if the bound were only "at most"
    # A hidden fair choice between iid biases 2/5 and 4/5 passes every root pair.
    # Condition on H and test again. Both splits now fail.
    def mixture(h):
        return [sum(a**(h+k)*(5-a)**(2-k) for a in (2,4)) for k in (2,1,1,0)]
    assert options(*mixture(0))[0] == 4
    assert 4 not in options(*mixture(1))
    assert profile([0,2,3]) == 4  # a zero-probability leaf spoofs the count
    assert options(4,2,2,1)[0] != 4  # iid 2/3
    assert options(3,1,1,3)[0] != 4  # tied one-point marginals


def verify_lines():
    # One common preparation, one reader lists paths, the other counts fibres.
    words = tuple(product((0,1), repeat=2))
    seen = []
    for read in (lambda x: x[0], lambda x: x[0] | x[1]):
        for branch in (1,0):
            counts = Counter(0 if read(i) != branch else 1 + (read(j) != branch)
                             for i,j in product(words, repeat=2))
            x = sum(read(i) == branch for i in words)
            w = (4*(4-x), x*x, x*(4-x))
            assert tuple(counts[i] for i in range(3)) == w
            m = [sum(counts[i] for i in range(3) if (test >> i)&1)
                 for test in range(1,7)]
            # The second reader can compare two sums independently on each input.
            for u,v in product(range(1,7), repeat=2):
                diff = sum(w[k]*(((u >> k)&1)-((v >> k)&1)) for k in range(3))
                assert (m[u-1] == m[v-1]) == (diff == 0)
            seen.append(profile(w))
    assert seen == [3,3,6,6]
    return seen


def triple_control():
    pairs = []
    after = []
    for a,b,c,d in [(9,6,3,3),(10,5,4,2)]:
        table = {w: (a,b,c,d)[sum(w)] for w in product((0,1), repeat=3)}
        assert sum(table.values()) == 39
        for i,j in product(range(3), repeat=2):
            if i == j:
                continue
            q = [sum(n for w,n in table.items() if (w[i],w[j]) == e)
                 for e in product((0,1), repeat=2)]
            assert q == [15,9,9,6] and options(*q)[0] == 4
            pairs.append(q)
        after.append(options(a,b,c,d))
    assert after == [(4,4),(6,6)]
    return pairs[0], after


def masses_in_ring(items):
    # Each mass a+b*p is represented by (a,b), p^2=1-p and p irrational.
    return tuple(map(sum, zip(*items)))


def conditional_check(depth):
    def power(k):
        a,b = 1,0
        for _ in range(k):
            a,b = b,a-b
        return a,b

    def cut(leaves):
        terms = [masses_in_ring(s) for k in (1,2) for s in combinations(leaves,k)]
        return len(set(terms))

    n = depth+1
    delta = power(2*n+2)
    old = {w: power(n+sum(w)) for w in product((0,1), repeat=n)}
    new = {w: (a+(-1)**sum(w)*delta[0], b+(-1)**sum(w)*delta[1])
           for w,(a,b) in old.items()}
    assert masses_in_ring(new.values()) == masses_in_ring(old.values()) == (1,0)
    # Every proper marginal follows by summing a table with one position omitted.
    for i in range(n):
        for w in product((0,1), repeat=depth):
            keys = [w[:i]+(b,)+w[i:] for b in (0,1)]
            assert masses_in_ring(old[k] for k in keys) == masses_in_ring(new[k] for k in keys)
    seen = []
    for tab in (old,new):
        a,b,c,d = [tab[(0,)*(n-2)+w] for w in product((0,1), repeat=2)]
        assert masses_in_ring([a,b,c,d]) == power(n-2)
        # A common positive denominator cannot change equality of masses.
        seen.append((cut([masses_in_ring([c,d]),a,b]),
                     cut([masses_in_ring([a,b]),c,d])))
    assert seen == [(4,6),(6,6)]
    return seen


def memory_after_split():
    def archive(w):
        # On the three leaves L, HH, HL compare total and retained portions.
        signatures = set()
        for m in range(1,7):
            def part(indices):
                return masses_in_ring([w[i] for i in indices if (m >> i)&1] + [(0,0)])
            signatures.add((part(range(3)), part((1,2))))
        return len({s[0] for s in signatures}),len(signatures)
    golden = archive(((1,-1),(1,-1),(-1,2)))
    fair = archive(((2,0),(1,0),(1,0)))
    assert (golden,fair) == ((4,6),(3,4))
    return golden,fair


def low_capacity():
    # Build all permutations of the two possible leaf multisets at T <= 3.
    # Scale by 12. The common child is the intersection of the selected events.
    from itertools import permutations
    choices = {(r+s,r) for vals in [(4,4,4),(6,3,3)]
               for _,r,s in permutations(vals)}
    both = {(u,v,r) for (u,r),(v,t) in product(choices,repeat=2)
            if r == t and r > u+v-12}
    assert both == {(6,6,3)}
    return both


def copy_refresh():
    """Enumerate independent two-bit instructions. Compare to the closed pair law."""
    cases = 0
    for d in range(1,8):
        paths = Counter()
        for first in (0,1):
            for instructions in product(range(4), repeat=d):
                last = first
                for code in instructions:
                    if code >= 2:  # otherwise carry the previous sign
                        last = code % 2
                paths[first,last] += 1
        k = 2**d
        for s,t in product((0,1), repeat=2):
            assert 2*paths[s,t] == k*(k+(1 if s == t else -1))
        for order in (False,True):
            for s in (0,1):
                w = [0,0,0]
                for (i,j),count in paths.items():
                    if order:
                        i,j = j,i
                    w[0 if i != s else 1+(j != s)] += count
                assert profile(w) == 5 and 2*w[0] == sum(w)
                cases += 1
    # Conditional on the last revealed sign, the next two positions.
    assert options(9,3,1,3) == (6,6)
    return cases


def no_fair_after_any_event():
    """Independently test masses of all old events and fair splits of every union."""
    cases = 0
    for n in range(2,6):
        for w in product(range(1,5), repeat=n):
            mass = [sum(w[i] for i in range(n) if a >> i & 1) for a in range(1 << n)]
            fair = any(2*mass[sub] == mass[total]
                       for total in range(1,len(mass)) for sub in range(1,total)
                       if sub & total == sub)
            assert fair == (len(set(mass)) != len(mass))
            if not fair:
                assert profile(w) == (1 << n)-2
            if n == 3:
                # Two bits require a tie between leaves; a fair union then exists.
                assert (profile(w) <= 4) == (len(set(w)) < 3)
            cases += 1
    return cases


def or_no_half():
    """Bit s of 'possible' marks an attainable mass numerator s on the OR tape."""
    for n in range(1,10):
        possible = 1
        for k in range(n+1):
            for _ in range(comb(n,k)):
                possible |= possible << (3**k)
        assert possible.bit_length() == 4**n+1
        assert not ((possible >> (4**n//2)) & 1)
    return n


def verify_switch():
    """Read the actual intermediate registers of a reversible comparator."""
    words = tuple(product((0,1), repeat=2))
    leaf = [0 if not any(i) else 1 if any(j) else 2 for i,j in product(words, repeat=2)]
    swap = (1,0,2)
    mass = [sum((e >> k) & 1 for k in leaf) for e in range(8)]
    moved = [sum((e >> swap[k]) & 1 for k in leaf) for e in range(8)]
    assert [mass[m] for m in (1,2,4)] == [4,9,3]
    assert [moved[m] for m in (1,2,4)] == [9,4,3]
    assert max(abs(mass[m]-moved[m]) for m in range(8)) == 5

    def change(mask):
        return sum(((mask >> k) & 1) << swap[k] for k in range(3))

    def gate(k,e,f,z):
        a,b = change(e),change(f)
        return swap[k],a,b,z ^ (mass[a] != mass[b])

    for e,f in product(range(8), repeat=2):
        assert moved[e] == mass[change(e)]
        assert (mass[e] == mass[f]) == (moved[e] == moved[f])
        for k,z in product(leaf,(0,1)):
            j,a,b,t = gate(k,e,f,z)
            assert (a >> j) & 1 == (e >> k) & 1
            assert (b >> j) & 1 == (f >> k) & 1
            assert t == z ^ (mass[e] != mass[f])
            assert gate(j,a,b,t) == (k,e,f,z)
    return mass[1], moved[1], max(abs(a-b) for a,b in zip(mass,moved))


def tilings(size):
    if size == 0:
        yield ()
    for tile in (1,2):
        if tile <= size:
            for rest in tilings(size-tile):
                yield (tile,) + rest


def tile_swap(w, order):
    """Move the two selected tiles to the end of the first n, then undo the order.
    Each tile carries a tuple of site marks. A board of size 2n+1 has >= n+1 tiles.
    """
    n = len(order)
    t = tuple(w[i] for i in order) + w[n:]
    k = n-2
    if len(t[k]) == 2:
        a,b = t[k]
        t = t[:k] + ((a,),(b,)) + t[k+1:]
    elif len(t[k+1]) == 1:
        t = t[:k] + (t[k]+t[k+1],) + t[k+2:]
    return tuple(t[order.index(i)] for i in range(n)) + t[n:]


def verify_tiles():
    """The same physical switch on freely marked and constrained boards."""
    checked = 0
    for n in range(2,6):
        size = 2*n+1
        boards = list(tilings(size))
        totals = [1, 1]
        for _ in range(2,size+1):
            totals.append(totals[-2]+totals[-1])
        assert len(boards) == totals[size]
        for i,j in product(range(n), repeat=2):
            if i == j:
                continue
            other = tuple(k for k in range(n) if k not in (i,j))
            order = other + (i,j)
            counts = Counter()
            for w in boards:
                k = 0 if w[i] == 2 else w[j]
                for h in product((0,1),repeat=n-2):
                    fixed = tuple(w[x] if keep else 0 for x,keep in zip(other,h))
                    counts[fixed,k,0] += 1
                    counts[fixed,k,1] += 2**len(w)
                cells = iter(range(size))
                v = tuple(tuple(next(cells) for _ in range(x)) for x in w)
                u = tile_swap(v,order)
                assert tile_swap(u,order) == v
                assert all(u[x] == v[x] for x in other)
                assert (0 if len(u[i]) == 2 else len(u[j])) == (1,0,2)[k]
                assert sorted(b for t in u for b in t) == list(range(size))
                checked += 1
            for h in product((0,1,2),repeat=n-2):
                a,b,c = [counts[h,k,0] for k in range(3)]
                assert a == b == totals[size-sum(h)-2]
                assert c == totals[size-sum(h)-3]
                d,e,f = [counts[h,k,1] for k in range(3)]
                assert e == 2*d and d*f > 0
    return checked


def audit_tags(n):
    """Independently enumerate all binary site marks. Check the sharp deficit."""
    size = 2*n+1
    order = tuple(range(2,n)) + (0,1)

    def live(v):
        return all(t[0] == t[-1] for t in v)

    before, after = Counter(), Counter()
    misses = 0
    for w in tilings(size):
        for bits in product((0,1),repeat=size):
            cells = iter(bits)
            v = tuple(tuple(next(cells) for _ in range(x)) for x in w)
            u = tile_swap(v,order)
            assert tile_swap(u,order) == v
            k = 0 if w[0] == 2 else w[1]
            m = 0 if len(u[0]) == 2 else len(u[1])
            assert m == (1,0,2)[k]
            if live(v):
                before[k] += 1
                after[m] += 1
                if not live(u):
                    assert k == 1 and u[0][0] != u[0][1]
                    misses += 1
    assert before[1] == 2*before[0] == after[0]
    assert before[1] - before[0] == misses > 0
    return tuple(before[k] for k in range(3)), misses


def late_pair_checks():
    """One old pair. Find the largest accepted domain among all small encoders."""
    pairs = tuple(product(range(2),repeat=2))
    cases = 0
    for b in range(1,5):
        for k in (1,2):
            best = 0
            for table in product(range(b*k),repeat=4):
                # The two possible late questions can both be answered precisely
                # on a subset containing at most one input per output value.
                best = max(best,len(set(table)))
                cases += 1
            assert best == min(4,b*k)
    # A one-bit receipt exactly saturates the rate bound for each block.
    for n in range(1,7):
        outputs = set()
        for word in product(pairs,repeat=n):
            visible = tuple((x,x) for x,y in word)
            receipt = tuple(x ^ y for x,y in word)
            out = tuple((a,b ^ e) for (a,b),e in zip(visible,receipt))
            assert out == word
            outputs.add((visible,receipt))
        assert len(outputs) == 4**n == 2**n * 2**n
    # Physical grouping on the full preparation. With no auxiliary record
    # the six states admit a partial exchange, including two fixed points.
    omega = {(t,x,y) for t,x,y in product(range(2),repeat=3) if t or x == y}

    def exchange(p):
        t,x,y = p
        return (t ^ (x == y),x,y)

    assert len(omega) == 6 and {exchange(p) for p in omega} == omega
    assert all(exchange(exchange(p)) == p and exchange(p)[1:] == p[1:] for p in omega)
    assert sum(exchange(p)[0] == 0 for p in omega if p[0]) == 2
    return cases


def repeated_fibres():
    """Enumerate all marked addresses independently of the overlap formula.
    Perfect-square multiplicities make the square-root bound an integer.
    """
    tables = [w for w in product((0,1,4),repeat=3) if sum(w)]
    roots = {0:0,1:1,4:2}
    cases = 0
    for n in range(1,5):
        visits = {}
        for w in tables:
            alphabet = [i for i,k in enumerate(w) for _ in range(k)]
            visits[w] = Counter(product(alphabet,repeat=n))
            assert sum(visits[w].values()) == sum(w)**n
        for d,s in product(tables,repeat=2):
            overlap = sum(roots[x]*roots[y] for x,y in zip(d,s))
            m = max(sum(d),sum(s))
            assert (overlap == m) == (d == s)
            assert overlap <= m
            for k in (1,2,4):
                cap = sum(min(v,k*visits[s][u]) for u,v in visits[d].items())
                assert cap <= min(sum(d)**n,k*sum(s)**n)
                assert cap**2 <= k * overlap**(2*n)
                if k == 1:
                    assert (cap == m**n) == (d == s)
                cases += 1
    return cases


def growing_archive():
    """A streaming device discards the leading zeroes of the parity record.
    The length is known from the tiles. Check old answers even on refusals.
    """
    inputs = 0
    for n in range(1,8):
        visits = Counter()
        groups = [set() for _ in range(n+1)]
        first_hit = 0
        words = tuple(product((0,1),repeat=n))
        for x,y in product(words,repeat=2):
            record = ()
            hit = False
            for u,v in zip(x,y):
                e = u ^ v
                if record or e:
                    record += (e,)
                hit |= not record
            first_hit += int(hit)
            # The second reader knows the number of tiles and the suffix.
            full = (0,)*(n-len(record)) + record
            assert tuple(u ^ e for u,e in zip(x,full)) == y
            visits[x,record] += 1
            for k in range(n+1):
                if len(record) <= k:
                    groups[k].add((x,record))
            inputs += 1
        # The visible word and the final record have the full product law.
        assert len({r for x,r in visits}) == 2**n
        assert len(visits) == 4**n and set(visits.values()) == {1}
        assert 2*first_hit == 4**n
        for k,group in enumerate(groups):
            assert len(group) == 2**(n+k)
            assert len({r for x,r in group}) == 2**k
            assert F(len(group),4**n) == F(2**k,2**n)
    return inputs


def reset_machines(depth):
    """Two internal states, four inputs, two output symbols. A missing edge
    leaves the input in an archive from which a reset is no longer possible.
    All returning edges are invertible from the destination and the symbol.
    """
    cases = mixed = sharp = 0
    for inverse in product(range(-1,8),repeat=4):
        edges = [u for u in inverse if u >= 0]
        if len(set(edges)) != len(edges):
            continue  # deterministic on state and input
        # Source address is 4*state + letter, destination 2*state + tile.
        transitions = Counter((u//4,j//2) for j,u in enumerate(inverse) if u >= 0)
        frontier = [1,0]
        hits = []
        for _ in range(depth):
            back,live = [sum(frontier[c]*transitions[c,t] for c in range(2))
                         for t in range(2)]
            hits.append(back)
            frontier = [0,live]
        kraft = sum(F(h,2**i) for i,h in enumerate(hits,1))
        reached = sum(F(h,4**i) for i,h in enumerate(hits,1))
        assert kraft <= 1 and reached <= kraft/2
        mixed += sum(h > 0 for h in hits) >= 2
        sharp += reached == F(1,2)
        cases += 1
    assert mixed and sharp
    # A suffix code suffices. With the alternative 00 the word 00 could
    # mean either two one-step returns or a different two-step input.
    good = ('0','01','11')
    assert good[1].startswith(good[0])
    assert all(not a.endswith(b) for a in good for b in good if a != b)
    assert sum(F(1,2**len(x)) for x in good) == 1
    assert sum(F(1,4**len(x)) for x in good) == F(3,8)
    bad = ('0','00','11')
    assert bad[0]+bad[0] == bad[1]
    return cases,mixed,sharp


def quarter_examples():
    """One preparation, three output letters at the boundary and a separate
    three-state delay device with four output letters and no positive return.
    """
    pairs = tuple(product((0,1),repeat=2))
    checked = 0
    for n in range(1,8):
        hit = [0]*4
        lagged = Counter()
        for word in product(pairs,repeat=n):
            # 3 never fits on the tile. Its positions restore exactly the old input.
            u = tuple(2*x+y for x,y in word)
            locations = {j for j,t in enumerate(u) if t == 3}
            tiles = tuple(t % 3 for t in u)
            assert tuple(3 if j in locations else t for j,t in enumerate(tiles)) == u
            for k in range(4):
                # k one-step words, the other admitted words take two steps.
                hit[k] += u[0] < k or (u[0] < 3 and n >= 2 and u[1] < 3)
            # Initial state differs operationally from both occupied states.
            pending = None
            outputs = []
            for x,y in word:
                outputs.append((x ^ y,0) if pending is None else (x,pending))
                pending = y
            old_y = tuple(t[1] for t in outputs[1:]) + (pending,)
            old_x = (outputs[0][0] ^ old_y[0],) + tuple(t[0] for t in outputs[1:])
            assert tuple(zip(old_x,old_y)) == word
            lagged[tuple(outputs),pending] += 1
            checked += 1
        assert all(v == 1 and lagged[word,1-bit] == 1
                   for (word,bit),v in lagged.items())
        for k in range(4):
            assert F(hit[k],4**n) == (F(k,4) if n == 1 else F(9+k,16))
        assert 4*hit[3] == 3*4**n
    return checked


def return_by_incoming(relaxed=False):
    """Count all balanced transition multiplicities of up to three states.
    Test every initial state by propagation of words without a return.
    """
    cases = 0
    for m in range(1,4):
        rows = [r for r in product(range(5),repeat=m) if sum(r) == 4]
        for table in product(rows,repeat=m):
            counts = tuple(map(sum,zip(*table)))
            for root in range(m):
                if relaxed:
                    if any(counts[j] > 4 for j in range(m) if j != root):
                        continue
                elif any(z != 4 for z in counts):
                    continue
                alive = [int(j == root) for j in range(m)]
                total = list(map(F,alive))
                for n in range(1,4*m-2):
                    alive = [0 if j == root else sum(alive[i]*table[i][j] for i in range(m))
                             for j in range(m)]
                    total = [z+F(count,4**n) for z,count in zip(total,alive)]
                    assert max(total) <= 1
                    assert n*sum(alive) <= (m-1)*4**n
                assert 4*sum(alive) < 4**(4*m-3)
                cases += 1
    return cases


def tape_locality():
    """Forward and backward verification, same tick collisions, both input labellings."""
    checked = 0
    for swap in (False,True):
        rows = (((0,0),(0,1),(1,0),(2,0)),
                ((1,1),(2,1),(3,1),(3,2)),
                ((0,2),(2,2),(0,1),(1,2)) if swap else
                ((0,2),(0,1),(2,2),(1,2)))
        assert len({row[2][0] for row in rows}) == 3
        outputs = Counter(edge for row in rows for edge in row)
        assert len(outputs) == 11 and outputs[0,1] == 2
        assert [sum(t == i for row in rows for z,t in row) for i in range(3)] == [3,5,4]

        def run(word):
            state,hit = 0,False
            tape = []
            for x in word:
                z,state = rows[state][x]
                tape.append(z)
                hit |= state == 0
            return tuple(tape),state,hit

        def restore(tape,state):
            word = []
            for i in reversed(range(len(tape))):
                possible = (1,2) if 3 in tape[:i] else (0,1)
                (state,x), = [(s,x) for s in possible for x in range(4)
                              if rows[s][x] == (tape[i],state)]
                word.append(x)
            assert state == 0
            return tuple(reversed(word))

        for n in range(1,8):
            by_tape = {}
            hit = 0
            for word in product(range(4),repeat=n):
                tape,state,reached = run(word)
                old_states = by_tape.setdefault(tape,set())
                assert state not in old_states
                old_states.add(state)
                assert restore(tape,state) == word
                hit += int(reached)
                checked += 1
            assert 4*hit == 3*4**n
            for tape,states in by_tape.items():
                assert states <= ({1,2} if 3 in tape else {0,1})
                assert len({rows[s][x] for s in states for x in range(4)}) == 4*len(states)
            if n == 2:
                assert by_tape[0,0] == {0,1} and by_tape[0,3] == {1,2}
        for k in range(6):
            old = (0,0)+(0,)*k
            other = (1,3)+(0,)*k
            assert run(old)[1] == 0 and run(other)[1] == 2
            a,t,_ = run(old+(1,))
            b,u,_ = run(other+(2 if swap else 1,))
            assert a != b and a[2:] == b[2:] == (0,)*(k+1) and t == u == 1
    return checked


def three_rights():
    """Same visible L/HL/HH reader, changing a single physical obligation."""
    letters = tuple(product(range(2),repeat=2))
    tested = 0
    for n in range(1,8):
        extra = {}
        restricted = set()
        leaf_only = Counter()
        for word in product(letters,repeat=n):
            # Read the second coordinate at the visible port only after H.
            tape = tuple((1+y) if x else 0 for x,y in word)
            hidden = tuple(y for x,y in word if not x)
            bits = iter(hidden)
            recovered = tuple((1,t-1) if t else (0,next(bits)) for t in tape)
            assert recovered == word
            extra.setdefault(tape,set()).add(hidden)
            if (0,1) not in word:
                assert tape not in restricted
                restricted.add(tape)
                assert tuple((1,t-1) if t else (0,0) for t in tape) == word
            leaf_only[tape] += 1
            tested += 1
        assert max(map(len,extra.values())) == 2**n
        assert len(restricted) == len(leaf_only) == 3**n
        assert leaf_only[(0,)*n] == 2**n
    return tested


def variable_memory():
    """Independent specification of old answers before choosing any tile code."""
    def questions(m,s,x):
        if x == 2 and s == m-1:
            return None
        # Ask which input occurred and the required old counter class.
        return (x,0 if x == 3 and s < 2 else s)

    def position(m,s,x):
        return (s,m+s,2*m+s,3*m-1+max(0,s-1))[x]

    rows = 0
    for m in range(2,65):
        classes = {}
        by_rank = {}
        for s,x in product(range(m),range(4)):
            answer = questions(m,s,x)
            if answer is None:
                continue
            index = position(m,s,x)
            assert classes.setdefault(answer,index) == index
            assert by_rank.setdefault(index,answer) == answer
            rows += 1
        assert sorted(classes) == [by_rank[i] for i in range(len(classes))]
        assert set(by_rank) == set(range(4*m-2))
        codes = {divmod(j,m+1) for j in by_rank}
        assert len(codes) == len(classes)
        assert (max(z for z,t in codes) >= 3) == (m >= 6)
        if m >= 5:
            assert {t for z,t in codes if z == 0} == set(range(m+1))

    # A predeclared logical state update, independent of the write protocol.
    # The logical record keeps the first quotient and the second answer.
    old = sorted({q for s,x in product(range(5),range(4))
                  if (q := questions(5,s,x)) is not None})
    histories = Counter()
    encodings = {}
    for s,x,y in product(range(5),range(4),range(4)):
        first = questions(5,s,x)
        if first is None:
            continue
        label,current = divmod(old.index(first),6)
        second = questions(6,current,y)
        if second is None:
            continue
        profile = label,second
        histories[profile] += 1
        code = label,divmod(position(6,current,y),7)
        assert encodings.setdefault(code,profile) == profile
    assert len(old) == 3*6 == 18
    assert 3**2 * 7 < len(histories) == len(encodings) == 66
    assert max(z for (_, (z,_)) in encodings) == 3
    return rows,sum(histories.values()),len(histories)


def prefix_capacity(depth=8):
    """Compute actual maximal remaining ambiguity from every printed prefix."""
    least, block = [1], [1]
    for n in range(1,depth+1):
        least.append((4*least[-1]+2)//3)
        block.append((4**n+3**n-1)//3**n)
    assert (least[2],block[2]) == (3,2)
    tested = 0
    for width,alphabet in ((least,3),(block,4)):
        for n in range(1,depth+1):
            sizes = Counter()
            seen = set()
            for word in product(range(4),repeat=n):
                s = 0
                tape = []
                for i,x in enumerate(word,1):
                    z,s = divmod(4*s+x,width[i])
                    assert z < alphabet
                    tape.append(z)
                sizes[tuple(tape)] += 1
                seen.add((tuple(tape),s))
                back = []
                for i in range(n,0,-1):
                    s,x = divmod(tape[i-1]*width[i]+s,4)
                    back.append(x)
                assert s == 0 and tuple(reversed(back)) == word
                tested += 1
            assert max(sizes.values()) == sizes[(0,)*n] == width[n]
            assert len(seen) == 4**n <= 3**n * width[n]
            if n == 2 and alphabet == 4:
                assert {t[1] for t in sizes if t[0] == 0} == set(range(4))
    return tested,tuple(least),tuple(block)


def periodic_labels():
    """Enumerate admissible marked boards by filtering all tile labels.
    Check every ordered pair and every partial assignment of other observed tiles.
    """
    boards = questions = exchanges = 0
    small = None
    for n in range(2,5):
        m,r = 2*n+1,n+1
        marked = set()
        for shape in tilings(m):
            total = 0
            for bits in product(range(2),repeat=len(shape)):
                if bits[r:] != bits[:-r]:
                    continue
                total += 1
                marked.add((shape,bits))
            assert total == 2**r
        boards += len(marked)
        # The actual exchange on the first two cells preserves the physical suffix.
        for w,t in marked:
            if w[0] == 2:
                v,u = (1,1)+w[1:],(t[r-1],)+t
                assert (v,u) in marked and (2,)+v[2:] == w and u[1:] == t
                exchanges += 1
            elif w[:2] == (1,1):
                v,u = (2,)+w[2:],t[1:]
                assert (v,u) in marked and t == (u[r-1],)+u
        # Records on one fixed shape with the middle r-2 labels frozen.
        tail = (1,)+(2,)*(n-1)
        rows = set()
        for w,t in marked:
            if w == (1,1)+tail and not any(t[2:-1]):
                v,u = (2,)+tail,t[1:]
                assert (v,u) in marked
                pair = t[:2]
                joint = (u[-1],u[0])
                assert joint == pair
                rows.add((pair,joint,u[0]))
        assert len(rows) == len({joint for _,joint,_ in rows}) == 4
        assert Counter(local for _,_,local in rows) == {0:2,1:2}
        # Second reader computes leaf counts from the unmarked recursion.
        z = [1,1]
        for _ in range(2,m+1):
            z.append(z[-1]+z[-2])
        assert len(marked) == z[m]*2**r
        for i,j in product(range(n),repeat=2):
            if i == j:
                continue
            rest = tuple(k for k in range(n) if k not in (i,j))
            counts = Counter()
            for w,t in marked:
                leaf = 0 if w[i] == 2 else w[j]
                label = (t[i],) if leaf == 0 else (t[i],t[j])
                for flags in product(range(2),repeat=n-2):
                    h = tuple((w[k],t[k]) if f else (0,0) for k,f in zip(rest,flags))
                    counts[h,leaf,label] += 1
            for h in product(((0,0),(1,0),(1,1),(2,0),(2,1)),repeat=n-2):
                remaining = m-sum(a for a,b in h)
                k = sum(a != 0 for a,b in h)
                masses = []
                for leaf in range(3):
                    length = 1 if leaf == 0 else 2
                    freq = [counts[h,leaf,label] for label in product(range(2),repeat=length)]
                    assert min(freq) == max(freq) > 0
                    masses.append(sum(freq))
                a,b,c = masses
                assert a == b == 2**(r-k)*z[remaining-2]
                assert c == 2**(r-k)*z[remaining-3] < a
                assert profile(masses) == 4
                if n == 2:
                    small = tuple(masses)
                questions += 1
    assert small == (24,24,16)
    return boards,questions,exchanges,small



def tick_edges(m):
    """A unit of time permits any family of disjoint local interchanges.
    Enumerate actual changed boundaries on the board, without using Z.
    """
    for shape in tilings(m):
        cuts = {0}
        for a in shape:
            cuts.add(max(cuts)+a)
        sites = [i for i in range(1,m) if i-1 in cuts and i+1 in cuts]
        for choose in product(range(2),repeat=len(sites)):
            move = tuple(i for i,t in zip(sites,choose) if t)
            if any(a+1 == b for a,b in zip(move,move[1:])):
                continue
            new = sorted(cuts.symmetric_difference(move))
            other = tuple(b-a for a,b in zip(new,new[1:]))
            yield shape,other,move


def full_turn(edges):
    """Make one periodic clock with no prescribed initial phase."""
    graph = {}
    for u,v,move in edges:
        graph.setdefault(u,[]).append((u,v,move))
    path = [(None, next(iter(graph)), None)]
    tour = []
    while path:
        at = path[-1][1]
        if graph[at]:
            path.append(graph[at].pop())
        else:
            tour.append(path.pop())
    tour = list(reversed(tour[:-1]))
    assert Counter(tour) == Counter(edges)
    assert all(a[1] == b[0] for a,b in zip(tour,tour[1:]+tour[:1]))
    return tour


def turn_check():
    visits = contexts = 0
    example = None
    z = [1,1]
    for m in range(2,11):
        z.append(z[-1]+3*z[-2])
        if m < 3:
            continue
        edges = list(tick_edges(m))
        assert len(edges) == len({(a,b) for a,b,d in edges}) == z[m]
        assert set(edges) == {(b,a,d) for a,b,d in edges}
        tour = full_turn(edges)
        visits += len(tour)
        counts = Counter()
        cross = Counter()
        rate = Counter()
        for u,v,d in tour:
            if 1 in d:
                rate[u[0]] += 1
            for j in range(len(u)+1):
                prefix = u[:j]
                counts[prefix] += 1
                if u[j:j+2] == (1,1):
                    k = sum(prefix)
                    cross[prefix] += int(k in d or k+2 in d)
        assert rate[1] == rate[2] == z[m-2]
        def ab(alpha):
            a,b = 1,0
            for x in alpha:
                a,b = (a+b,a) if x == 1 else (2*a,0)
            return a,b
        for h in list(counts):
            q = sum(h)
            if q+3 > m:
                continue
            a,b = ab(h)
            s,d,r = (counts[h+w] for w in ((2,),(1,1),(1,2)))
            assert counts[h] == a*z[m-q]+b*z[m-q-1] == s+d+r
            assert s == 2*a*z[m-q-2]
            assert d-s == b*z[m-q-2]+(a+b)*z[m-q-3] == cross[h] > 0
            contexts += 1
        # Omitting every self-transition leaves a closed clock and the same defect.
        active = full_turn([e for e in edges if e[2]])
        def masses(run):
            names = Counter(0 if u[0] == 2 else u[1] for u,v,d in run)
            return tuple(names[x] for x in (0,1,2))
        before,after = masses(tour),masses(active)
        assert before == (2*z[m-2],2*z[m-2]+z[m-3],2*z[m-3])
        assert after[1]-after[0] == z[m-3]
        if m == 5:
            example = before,after,rate[1],rate[2]
            assert example == ((14,18,8),(11,15,6),7,7)
            assert profile(before) == 6
    return visits,contexts,example


def two_endpoints():
    """Independently sum exact full-word multiplicities over partial readings."""
    conditions = orders = 0
    fib = [0,1]
    for _ in range(18):
        fib.append(fib[-1]+fib[-2])
    for n in range(2,9):
        ends = []
        for a,b in ((1,0),(0,1),(2,1)):
            v = [b,a]
            for _ in range(2*n-1):
                v.append(v[-1]+v[-2])
            agg = Counter()
            for w in product((1,2),repeat=n):
                num = v[w.count(1)]
                for flags in product((0,1),repeat=n):
                    agg[tuple(x*f for x,f in zip(w,flags))] += num
            assert agg[(0,)*n] == fib[2*n]*a+fib[2*n-1]*b
            for h,c in agg.items():
                assert c == v[2*n-sum(h)]
                conditions += 1
                for i,j in combinations([k for k,t in enumerate(h) if not t],2):
                    def val(x,y):
                        q = list(h)
                        q[i],q[j] = x,y
                        return agg[tuple(q)]
                    assert val(2,0) == val(1,1) == val(0,2)
                    orders += 2
            ends.append([F(v[2*n-s],v[-1]) for s in range(2*n+1)])
        for s in range(2*n+1):
            x,y,z = (e[s] for e in ends)
            assert min(x,y) <= z <= max(x,y)
            assert abs(x-y) == F(fib[s],fib[2*n]*fib[2*n-1])
    return conditions,orders



def reset_probes():
    """Identical tapes with different choices of which completed runs to compare."""
    from math import gcd
    def score(word):
        return sum((x == (1,1))-(x[0] == 0) for x in word)

    symbols = tuple(product(range(2),repeat=2))
    trials = different = clocks = 0
    for n in range(1,8):
        for c in product(symbols,repeat=n):
            first = c+c, c+c
            other = c, c+c+c
            assert first[0]+first[1] == other[0]+other[1] == c*4
            old = [score(x) == score(y) for x,y in (first,other)]
            assert old == [True,score(c) == 0]
            trials += 1
            different += int(old[0] != old[1])
    assert score(((1,1),(1,1),(0,0),(1,0))) == 1
    for n,m in product(range(1,10),repeat=2):
        for a,b in product(range(-n,n+1),range(-m,m+1)):
            # Compare two blocks of duration nm, made by independent repetition.
            if m*a == n*b:
                assert (a*gcd(n,m)) % n == 0
                if gcd(n,m) == 1 and abs(a) < n:
                    assert a == b == 0
            clocks += 1
    return trials,different,clocks


def one_sided():
    """All ordered pairs, all mixed contexts, no preassigned probabilities."""
    fib = [0,1]
    for _ in range(17):
        fib.append(fib[-1]+fib[-2])
    cases = signs = 0
    witness = None
    for n in range(2,9):
        # Word entries are 1=H, 2=L. Each number is a multiplicity per full word.
        counts = [(2**n+1)*fib[j+1]-(-1)**j*2**(n-j) for j in range(n+1)]
        assert min(counts) > 0
        if n == 2:
            witness = counts
        mass = Counter()
        for word in product((1,2),repeat=n):
            for keep in product((0,1),repeat=n):
                mass[tuple(a*b for a,b in zip(word,keep))] += counts[word.count(1)]
        all_visits = mass[(0,)*n]
        assert all_visits == (2**n+1)*fib[2*n+1]-1
        for h in mass:
            open_set = [k for k,x in enumerate(h) if x == 0]
            a,b = h.count(1),h.count(2)
            for i,j in product(open_set,repeat=2):
                if i == j:
                    continue

                def extend(x,y):
                    w = list(h)
                    w[i],w[j] = x,y
                    return mass[tuple(w)]

                d = extend(1,1)-extend(2,0)
                assert (-1)**a*d == 2**b
                if not b:
                    assert abs(d) == 1
                    tail = tuple(t or (0 if k in (i,j) else 2) for k,t in enumerate(h))
                    k = n-a-2
                    assert abs(d) <= mass[tail]
                    assert 2**k*mass[tail] <= all_visits
                    signs += 1
                if not a:
                    assert 2*extend(2,0) <= mass[h]
                cases += 1
    assert witness == [1,7,9]
    return cases,signs,witness



def nested_comparisons():
    """Count complete ordered comparator calls with no assigned branch weights."""
    args = tuple(product(range(2),repeat=2))
    hist = []
    for calls in (1,2,3,4):
        bundles = tuple(product(args,repeat=calls))
        def forward(t):
            return sum(i != j for i,j in t)
        def back(t):
            return calls-sum(i == j for i,j in reversed(t))
        f = Counter(map(forward,bundles))
        assert f == Counter(map(back,bundles))
        assert all(f[i] == 2**calls*comb(calls,i) for i in range(calls+1))
        votes = Counter(forward(x) != back(y) for x,y in product(bundles,repeat=2))
        q = F(votes[True],sum(votes.values()))
        assert q == 1-F(comb(2*calls,calls),4**calls)
        hist.append(q)
        if calls == 2:
            assert f == {0:4,1:8,2:4}
            assert votes == {False:96,True:160}
            bits = [forward(x) != back(y) for x,y in product(bundles,repeat=2)]
            masses = Counter(0 if not x else (1 if y else 2) for x,y in product(bits,repeat=2))
            assert tuple(masses[j] for j in (0,1,2)) == (24576,25600,15360)
            assert profile([masses[j] for j in (0,1,2)]) == 6
            assert q*q-(1-q) == F(1,64) and q*(q*q-(1-q)) == F(5,512)
    return tuple(hist)



def comparison_signs():
    """Read the primitive inequality bit both directly and by preimage sizes."""
    labels = (tuple(min(i,2) for i in range(5)),tuple(i%3 for i in range(5)))
    pairs = tuple(product(range(5),repeat=2))
    counts = []
    for table in labels:
        n = sum(table[i] != table[j] for i,j in pairs)
        assert n == 25-sum(m*m for m in Counter(table).values())
        counts.append(n)
    assert counts == [14,16]
    tested = []
    for x,y in product(labels,repeat=2):
        c = Counter()
        for (i,j),(k,l) in product(pairs,repeat=2):
            c[x[i] != x[j],y[k] != y[l]] += 1
        triples = []
        for branch in (True,False):
            w = c[not branch,False]+c[not branch,True],c[branch,True],c[branch,False]
            assert profile(w) == 6
            triples.append(w)
        tested.append(triples[0])
    return tested


def all_orientations():
    """A single integer preparation per size, including both selector positions
    for every depth. Sum complete words directly, then compare to the formula.
    """
    fib = [0,1]
    for _ in range(24):
        fib.append(fib[-2]+fib[-1])

    def full_counts(n, d):
        # Invert the H-only restrictions by inclusion-exclusion.
        u = [0,0]
        for a,x in enumerate(d):
            u.append(2**a*x + u[a] - u[a+1])
        c = 8*3**n
        v = [c*fib[j+3]+sum((-1)**k*comb(n-j,k)*u[j+k]
                              for k in range(n-j+1)) for j in range(n+1)]
        assert min(v) > 0
        assert sum(comb(n,j)*v[j] for j in range(n+1)) == c*fib[2*n+3]
        return v

    select = ((0,0),(0,1),(1,0),(1,1))
    branches = patterns = tables = 0
    for n in range(2,7):
        c = 8*3**n
        observed = {}
        for sel in product(select,repeat=n-1):
            d = tuple(x-y for x,y in sel)
            v = full_counts(n,d)
            branches += 1
            measures = 2**sum(x+y for x,y in sel)
            choices = [tuple(z for z,b in ((1,x),(-1,y)) if b) for x,y in sel]
            for eps in product(*choices):
                weights = observed.setdefault(eps,[0]*(n+1))
                for j,num in enumerate(v):
                    weights[j] += measures*num

        assert len(observed) == 2**(n-1)
        for eps,weights in observed.items():
            patterns += 1
            factor = 6**(n-1)
            assert weights == [factor*(w+2*c*fib[j+3])//3
                               for j,w in enumerate(full_counts(n,eps))]
            agg = Counter()
            for w in product((1,2),repeat=n):
                count = weights[w.count(1)]
                for flags in product(range(2),repeat=n):
                    agg[tuple(x*y for x,y in zip(w,flags))] += count
            assert agg[(0,)*n] == factor*c*fib[2*n+3]
            for i in range(n):
                assert agg[tuple(int(k == i) for k in range(n))] == factor*c*fib[2*n+2]
            for h in agg:
                a,b = h.count(1),h.count(2)
                free = [k for k,x in enumerate(h) if x == 0]
                for i,j in combinations(free,2):
                    def cell(x,y):
                        r = list(h)
                        r[i],r[j] = x,y
                        return agg[tuple(r)]
                    hh,hl,lh,ll = [cell(x,y) for x,y in product((1,2),repeat=2)]
                    assert min(hh,hl,lh,ll) > 0
                    assert hl == lh and hh+hl+lh+ll == agg[h]
                    assert hh+hl > lh+ll
                    # Each equality decision matrix is the 6 by 6 identity.
                    assert options(hh,hl,lh,ll) == (6,6)
                    d = hh-lh-ll
                    assert d != 0
                    assert 3*d == factor*2**a*sum(comb(b,k)*(-2)**k*eps[a+k]
                                                  for k in range(b+1))
                    if not b:
                        assert (d > 0) == (eps[a] > 0)
                    tables += 2
    return branches,patterns,tables


def atom_or_no_atom():
    """Exact arithmetic in Z[p] with p^2=1-p. A word with H letters kills
    the all-L component. Only the unconditioned comparison sees its weight.
    """
    powers = [(1,0)]
    for _ in range(25):
        a,b = powers[-1]
        powers.append((b,a-b))
    checked = 0
    for n in range(2,9):
        for atom,live in ((0,1),(1,1),(1,9),(3,2)):
            cnt = {}
            for w in product((1,2),repeat=n):
                x,y = powers[sum(w)]
                x,y = live*x+atom*int(1 not in w),live*y
                for flags in product(range(2),repeat=n):
                    h = tuple(a*b for a,b in zip(w,flags))
                    a,b = cnt.get(h,(0,0))
                    cnt[h] = a+x,b+y
            assert cnt[(0,)*n] == (live+atom,0)
            for h in cnt:
                if 2 in h:
                    continue
                for i,j in combinations([k for k,x in enumerate(h) if x == 0],2):
                    q,l = list(h),list(h)
                    q[i] = q[j] = 1
                    l[i] = 2
                    diff = tuple(x-y for x,y in zip(cnt[tuple(q)],cnt[tuple(l)]))
                    assert diff == (-atom*int(1 not in h),0)
                    checked += 1
    return checked



def birth_rules():
    """Classify every cheapest exact repair on six unordered input pairs."""
    names = "ABC"
    one = dict(zip(names, (1, 1, 0)))
    both = dict(zip(names, (1, 0, 0)))
    pairs = [(a, b) for a in names for b in names if a <= b]
    options = []
    for a, b in pairs:
        feasible = [(i, j) for i, j in product(range(2), repeat=2)
                    if (i != j) == (both[a] != both[b])]
        edits = {(i, j): (i != one[a]) + (j != one[b]) for i, j in feasible}
        options.append([ij for ij in feasible if edits[ij] == min(edits.values())])
    rules = [dict(zip(pairs, row)) for row in product(*options)]
    assert len(rules) == 4
    assert {(m["A", "B"], m["B", "C"]) for m in rules} == set(
        product([(1, 0), (0, 1)], [(0, 0), (1, 1)]))

    def read(m, a, b):
        return m[a, b] if a <= b else m[b, a][::-1]

    # Two physical labels compared on all ordered inputs. Both mechanisms
    # receive the same extra two verdicts, unused by the first mechanism.
    comparisons = [int(i == j) for i, j in product(range(2), repeat=2)]
    blocks = list(product(comparisons, repeat=2))
    sizes = Counter("A" if i and j else "B" if i else "C" for i, j in blocks)
    assert sizes == {"A": 4, "B": 4, "C": 8}
    flags = [(i, j) == (0, 0) for i, j in blocks]
    totals = []
    for policy in (False, True, None):
        ones = total = 0
        for (i, j), (k, l), flag in product(blocks, blocks, flags):
            a = "A" if i and j else "B" if i else "C"
            b = "A" if k and l else "B" if k else "C"
            choose_low = flag if policy is None else policy
            m = next(m for m in rules if m["A", "B"] == (0, 1)
                     and m["B", "C"][0] == int(not choose_low))
            u, v = read(m, a, b)
            assert (u != v) == (((i, j) == (1, 1)) != ((k, l) == (1, 1)))
            assert (i != u) + (k != v) == ((i != k) != (u != v))
            ones += u + v
            total += 2
        totals.append(F(ones, total))
    assert totals == [F(9, 16), F(5, 16), F(1, 2)]

    # Bounds for the deterministic three-step controller
    # and the variant with three extra comparisons. Work in Q[q].
    def move(x, r):
        return x+x*(1-x)*((1-2*r)*(1-x)-x*x)

    side = list(product(comparisons, repeat=3))
    rare = F(side.count((0, 0, 0)), len(side))
    assert rare == F(1, 8)
    assert move(F(5, 8), 0) == F(5, 8)-F(15, 4096)
    for u, v, r in [(F(1, 3), F(9, 20), 0), (F(9, 20), F(8, 15), 0),
                    (F(8, 15), F(1, 3), 1)]:
        assert move(u, r) > v

    def quad(z):
        return 4*z*z+3*z-3

    lo, hi = F(1, 2), F(5, 8)
    assert quad(lo) < 0 < quad(hi)
    for _ in range(6):
        assert lo < move(lo, rare) < move(hi, rare) < hi
        lo, hi = move(lo, rare), move(hi, rare)
        assert quad(lo) < 0 < quad(hi)

    # (u + v*q)*q with q^2 = 3/4 - 3*q/4. Evaluate all truth tables
    # using integer counts at each Hamming weight, up to four letters.
    def next_h(z):
        u, v = z
        return 3*v/4, u-3*v/4

    def next_l(z):
        h0, h1 = next_h(z)
        return z[0]-h0, z[1]-h1

    weights = [(F(1), F(0))]
    for size in range(1, 5):
        weights = [next_l(weights[0])] + [next_h(z) for z in weights]
        for counts in product(*(range(comb(size, i)+1) for i in range(size+1))):
            value = tuple(sum(k*z[j] for k, z in zip(counts, weights)) for j in range(2))
            assert value != (F(1, 2), F(0))


    # Keep the input pair itself on each side of the replay. If we
    # permit two unnecessary edits just on AA, fair input stays fair.
    fixed = next(m for m in rules if m["B", "C"] == (1, 1))
    costly = dict(fixed)
    costly["A", "A"] = (0, 0)
    for u, v in product(names, repeat=2):
        i, j = read(costly, u, v)
        assert (i != j) == (both[u] != both[v])
        assert read(fixed, u, u) == (one[u], one[u])
    assert sum(sizes[u]*sizes[v]*sum(read(costly, u, v))
               for u, v in product(names, repeat=2)) == sum(sizes.values())**2

    checks = 0
    # Integer tables after any given prefix, including dependent children.
    for total in range(3, 33):
        for a in range(1, total-1):
            for b in range(1, total-a):
                c = total-a-b
                w = dict(zip(names, (a, b, c)))
                x, y = F(a+b, total), F(a, a+b)
                direct = {}
                for m in rules:
                    n = sum(w[i]*w[j]*sum(read(m, i, j))
                            for i, j in product(names, repeat=2))
                    r = 1-m["B", "C"][0]
                    z = F(n, 2*total**2)
                    assert z == x+x*(1-y)*((1-2*r)*(1-x)-x*y)
                    assert 0 < z < 1 and (not r or z < x)
                    direct[r] = z
                    checks += 1
                for r in (F(1, 8), F(1, 4), F(3, 4)):
                    z = (1-r)*direct[0]+r*direct[1]
                    assert (x-z+x*(1-y)*(1-x-x*y))/(2*x*(1-y)*(1-x)) == r
    return len(rules), checks, tuple(str(z) for z in totals)


def birth_tree():
    """A finite causal cone. At each update verify actual product counts."""
    depth = 8
    q = {w: F(1+sum((i+1)*(1+b) for i, b in enumerate(w)) % 4, 5)
         for n in range(depth+1) for w in product(range(2), repeat=n)}
    assert q[(0,)] != q[(1,)]
    checked = 0
    for t in range(depth):
        new = {}
        for w, x in q.items():
            if w+(1,) not in q:
                continue
            y = q[w+(1,)]
            a, b, c = x*y, x*(1-y), 1-x
            r = F((sum(w)+t) % 3, 4*(1+t))
            z = a*a + a*b + a*c + b*b + 2*(1-r)*b*c
            assert z == x+b*((1-2*r)*c-a) and 0 < z < 1
            new[w] = z
            checked += 1
        q = new
    assert list(q) == [()]
    return checked



def delivery_channels():
    """The decoder sees one old key and the new comparison."""
    old = dict(A=1, B=1, C=0)
    refined = dict(A=1, B=0, C=0)
    bits = list(product((0, 1), repeat=2))
    situations = {}
    for u, v in product("ABC", repeat=2):
        pair = old[u], old[v]
        reply = refined[u] != refined[v]
        outs = {(a, b) for a, b in bits if (a != b) == reply
                and (a != pair[0]) + (b != pair[1]) <= 1}
        situations[pair, reply] = outs
    assert situations[(1, 1), False].isdisjoint(situations[(1, 1), True])
    assert situations[(1, 1), False].isdisjoint(situations[(0, 0), False])
    seen = []
    for states in range(1, 5):
        attainable = set()
        for labels in product(range(states), repeat=4):
            key = dict(zip(bits, labels))
            allowed = {(i, j): set(bits) for i in range(states) for j in (False, True)}
            for (pair, reply), values in situations.items():
                allowed[key[pair], reply] &= values
            if not all(allowed.values()):
                continue
            for a, b in product(allowed[key[1, 0], False], allowed[key[0, 1], False]):
                if key[1, 0] == key[0, 1] and a != b:
                    continue
                attainable.add(int(a == (0, 0)) + int(b == (0, 0)))
        seen.append(sorted(attainable))
    assert seen == [[], [1], [0, 1, 2], [0, 1, 2]]
    return seen


def prior_pair(x, y, m):
    """Two ordered probes. A fourth input class distinguishes two sources of C.
    Read old and refined answers directly instead of applying the recurrence.
    """
    data = [(1, 1, False, x*y), (1, 0, False, x*(1-y)),
            (0, 0, False, 1-x-m), (0, 0, True, m)]
    assert all(row[3] >= 0 for row in data)
    high = tagged = new_diff = lost_diff = old_mass = F(0)
    for (i, k, source, w), (j, l, other, z) in product(data, repeat=2):
        pair = [i, j]
        before = i != j
        after = k != l
        if before != after:
            if before:
                # The disagreement disappears. The history of the L input
                # chooses which member of the old pair to preserve.
                use_low = other if i else source
                pair = [int(not use_low)]*2
                lost_diff += w*z
            else:
                pair = [1-k, 1-l]
                new_diff += w*z
        assert (pair[0] != pair[1]) == after
        assert (i != pair[0]) + (j != pair[1]) == (before != after)
        old_mass += (i+j)*w*z/2
        high += sum(pair)*w*z/2
        if before and after:
            tagged += (2-sum(pair))*w*z/2
    assert old_mass == x
    assert new_diff == 2*x*x*y*(1-y)
    assert lost_diff == 2*x*(1-y)*(1-x)
    assert tagged == x*y*(1-x)
    assert high == x + x*(1-y)*(1-x-x*y-2*m)
    assert 0 < high < 1 and 0 <= tagged <= min(1-high, F(1, 4))
    return high, tagged


def prior_replay():
    depth = 6
    size = 0
    for initial in (F(1, 2), F(5, 8), None):
        law = {}
        for n in range(depth+1):
            for w in product(range(2), repeat=n):
                k = sum((i+1)*(1+b) for i, b in enumerate(w)) % 6
                law[w] = (initial or F(1+k, 7)), F(0)
        for t in range(depth):
            new = {}
            for w, (x, m) in law.items():
                if w+(1,) not in law:
                    continue
                y = law[w+(1,)][0]
                new[w] = prior_pair(x, y, m)
                size += 1
            law = new
            if t == 0 and initial == F(1, 2):
                assert law[()] == (F(9, 16), F(1, 8))
                assert law[()][1]/(1-law[()][0]) == F(2, 7)
    assert prior_pair(F(1, 2), F(1, 2), F(1, 8)) == (F(1, 2), F(1, 8))
    return size


def origin_audit():
    count = 0
    for x, y in product((F(1, 5), F(1, 2), F(5, 8), F(7, 8)), repeat=2):
        a, b, c = x*y, x*(1-y), 1-x
        for n in range(1, 13):
            for i, j in product(range(n+1), repeat=2):
                # Independent re-pairing of retained addresses at fixed order.
                d = F(i*(n-i)+j*(n-j), n*n)
                r = F(i+j, 2*n)
                z = x-a*b+(1-2*r)*b*c
                assert d == 2*r*(1-2*r)+F(2*i*j, n*n)
                assert 2*r*(z-x+a*b) <= d <= 2*r
                assert d or (i in (0, n) and j in (0, n))
                count += 1
    return count



if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the assertions are enabled.")
    controls()
    print("old key sizes 1..4, possible doubled LL fractions =", delivery_channels())
    print("updates using the two earlier comparisons =", prior_replay())
    print("independent re-pairings of origins =", origin_audit())
    print("birth rules, integer tests, three outputs =", birth_rules())
    print("conditional birth updates =", birth_tree())
    print("nested comparison frequencies =", nested_comparisons())
    print("primitive comparison pairs =", comparison_signs())
    print("selector states, sign patterns, ordered readings =", all_orientations())
    print("mixture checks =", atom_or_no_atom())
    print("reset tests, differing answers, clocks =", reset_probes())
    print("mixed checks, strict one-sided tests, two positions =", one_sided())
    print("directed moves, prefix counts, five-cell result =", turn_check())
    print("cylinder counts and ordered tests =", two_endpoints())
    print("prefix test: words, causal width, block width =", prefix_capacity())
    print("periodic boards, conditions, exchanges, first counts =", periodic_labels())
    print("three separate obligations: inputs =", three_rights())
    print("variable memory: rows, histories, profiles =", variable_memory())
    print("tape, independent reverse reading: inputs =", tape_locality())
    print("quarter boundary and zero return: inputs =", quarter_examples())
    print("balanced transition tables with initial state =", return_by_incoming())
    print("noninitial column bound: cases =", return_by_incoming(relaxed=True))
    print("growing archive: input words =", growing_archive())
    print("reset machines: total, mixed times, sharp =", reset_machines(8))
    print("late reading: encoders checked =", late_pair_checks())
    print("repeated marked addresses: cases =", repeated_fibres())
    print("OR switch: before, after, sharp excess =", verify_switch())
    print("board, ordered pair checks =", verify_tiles())
    for size in (2, 3, 4):
        print(f"constrained marks N={size}, counts and outside =", audit_tags(size))
    print("copy or refresh: ordered choices checked =", copy_refresh())
    print("conditional balance: weight tables =", no_fair_after_any_event())
    print("OR tests without half through depth", or_no_half())
    print("first bit, OR (two splits each) =", verify_lines())
    print("same pair, two conditional profiles =", triple_control())
    print("total and retained, golden and fair =", memory_after_split())
    print("at most three classes, denominator 12 =", sorted(low_capacity()))
    for depth in range(2,11):
        conditional_check(depth)
    print("indistinguishable marginals checked at depths 2 to 10")
    print("pair tables, survivors, unequal survivors =", audit_tables(42))
    print("noise check: states and covariance =", robust(12))
    for size in (4, 5, 8, 12, 24, 64):
        y, lo, hi = finite_law(size)
        print(f"N={size}: {lo} < {y} < {hi}, width={hi-lo}")
