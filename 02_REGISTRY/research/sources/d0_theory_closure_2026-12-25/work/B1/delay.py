"""Signed one-address witnesses on the original clock (DELAY, UNIT and ZERO).
Integer arithmetic only. --compare also runs the earlier implementation.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt
from pathlib import Path
import contextlib
import io
import sys

from probe import adj, clock, origin, shift
from transfer import address, recover


def standard(M):
    a = [0]*74
    for i in (0, 5, 10, 15, 64, 65):
        a[i] = M
    return a


def triangle(x):
    return x*(x+1)//2


def lattice(n, C):
    """Me at the centre, integer digits and the polynomial in (Е2)."""
    M, r, B = n**6, isqrt(n), n**3
    a = standard(M)
    a[4] = a[2] = a[11] = 1
    a[13] = B
    P, det = adj(tuple(tuple(a[i:i+4]) for i in range(0, 16, 4)))
    assert det == M**4-B
    c, v = divmod(C, 8)
    digits = {}
    for j, (s, i, sign) in enumerate(((1, 3, -1), (2, 0, -1), (1, 2, 1),
                                       (2, 1, 1), (1, 0, -1), (3, 1, -1),
                                       (1, 1, 1))):
        assert P[s][i] == sign*B**j
        if j < 6:
            c, d = divmod(c, B)
        else:
            d = c
        digits[s, i] = d*sign
    assert 8*sum(P[s][i]*d for (s, i), d in digits.items())+v == C

    @lru_cache(None)
    def read(x):
        if any(k % 2 for k in x):
            return tuple(a)  # Only mid-edge K is read.
        t, X = x[0]//2, x[1]//2
        u = list(a)
        for (s, i), d in digits.items():
            u[4*i+s] += r*d*t
        u[13] -= r*(digits[1, 3]*t*t+v*triangle(t)*triangle(X))
        return tuple(u)
    return read


def atom(n, slope=0, corner=1):
    M, r = n**6, isqrt(n)

    @lru_cache(None)
    def read(x):
        a = standard(M)
        if all(k % 2 == 0 for k in x):
            t, X = x[0]//2, x[1]//2
            for i in (0, 5, 10, 15):
                a[i] += r*slope*X
            a[1] = a[6] = a[11] = 1
            a[13] = r*corner*triangle(t)*triangle(X)
        return tuple(a)
    return read


def replace(sample, pos, i, sign):
    a = list(sample(pos))
    a[i] += sign
    return lambda x: tuple(a) if x == pos else sample(x)


def evaluate(sample, pos, loops, cell):
    return tuple(-sum(cell(w, a, sample) for w in loops(pos)) for a in (0, 1))


def units(n, M, T, loops, cell):
    I = 36*n**22
    J = 3*n**4//2
    for slope, corner in product((0, J), (-1, 0, 1)):
        base = atom(n, slope, corner)
        assert evaluate(base, origin, loops, cell) == (0, 0)
        for sign in (-1, 1):
            test = replace(base, origin, 67, sign)
            C, C1 = evaluate(test, origin, loops, cell)
            assert C1 == 0
            assert C == sign*(24*M**3*slope+corner), (slope, corner, C)
            assert address(n, T, C) == (abs(C) <= I)
    trial = {0, 1, 7, 8, n**3-1, 8*n**3, 8*n**15+3, I-1, I, I+1, 2*I, 6*n**22*isqrt(n)}
    trial |= {I*i//23+i for i in range(1, 23)}
    for goal in sorted(trial | {-v for v in trial}):
        base = lattice(n, goal)
        assert evaluate(base, origin, loops, cell) == (0, 0)
        for sign in (-1, 1):
            test = replace(base, origin, 66, sign)
            C, C1 = evaluate(test, origin, loops, cell)
            assert C == sign*goal and C1 == 0, (n, goal, C, sign)
            assert address(n, T, C) == (abs(goal) <= I)
            recover(n, T, C, 6*n**22*isqrt(n))
    print(f'n={n}: exact one-sign synthesis ({2*len(trial)-1} targets x 2), '
          'atom 0,+/-1; I-1 YES, I YES, I+1 NO', flush=True)

def background(n, region, uniform=False, small=False):
    """Interior germs of two plateaus. Taper away from either germ is not sampled."""
    M = n**6
    base = atom(n)

    @lru_cache(None)
    def access(x):
        a = list(base(x)) if region != 'B' else standard(M)
        if small:
            # Only node data are used for a measure. The slope is n^(-9/2).
            a[65] += isqrt(n)*x[0]//2
        elif region == 'B' or uniform:
            a[65] += M*x[0]//(8*n)
        return tuple(a)
    return access


def flag(n, sample, x):
    """Three positions on each shifted lattice, including the central reading."""
    centre = sample(x)
    for delta in product((-2, 0, 2), repeat=4):
        pt = tuple(a+b for a,b in zip(x, delta))
        v = sample(pt)
        if any(abs(v[k]-centre[k]) > n**3 for k in (*range(16),64,65)):
            return False
        if any(abs(v[k]) > n**3 for k in range(66,74)):
            return False
        for r in range(4):
            u = sample(shift(pt,r,1))
            if any(abs(u[16+24*j+6*r+k]) > n**3 for j in (0,1) for k in range(6)):
                return False
    return True


def collapsed(num, enabled):
    return 0 if abs(num) == 1 and enabled else num


def star_value(i, I, differences):
    # One-copy valuation. Guard both sides, even at the inclusive threshold.
    return collapsed(i, all(abs(v) not in (I, I+1) for v in differences))


def compare_germ(n, M, T, loops, cell, ref, region, uniform=False, small=False):
    old = background(n, region, uniform, small)
    if ref:
        c, markers = ref
        reference = c.issued_differences(n, old, markers, widths=(M,T), separate=True)
    I = 36*n**22
    incident = {}
    before = {}
    sites = (origin,) + tuple(shift(origin,r,1) for r in range(4))
    for x in product((-2,0,2),repeat=4):
        # All W_x vanish on the entire central preparation. A gate alone
        # cannot change a zero cell. Include every geometrically affected loop.
        for w in loops(x):
            pts = {p for step in w[0] for p in step[:2]}
            for pos in pts.intersection(sites):
                incident.setdefault(pos, []).append((x,w))
                if w not in before:
                    before[w] = tuple(cell(w, a, old) for a in (0,1))
        assert evaluate(old, x, loops, cell) == (0,0)
    delta = {}
    for row, sign in product(range(74), (-1,1)):
        pos = origin if not 16 <= row < 64 else shift(origin, ((row-16)//6)%4, 1)
        new = replace(old, pos, row, sign)
        cells = {}
        for x,w in incident[pos]:
            t = cells.setdefault(x,[0,0])
            for a in (0,1):
                t[a] += before[w][a]-cell(w, a, new)
        dc = tuple(sum(z[a] for z in cells.values()) for a in (0,1))
        if ref:
            q = reference[row][int(sign>0)]
            assert all(int(q[a]) == -2*(2*T//M)**3*dc[a] for a in (0,1))
        C = sum(dc)
        if not uniform:
            changed = sum(collapsed(sum(z), abs(sum(z)) == 1 and flag(n,new,x))
                          for x,z in cells.items())
            assert address(n, T, C) == (abs(changed) <= I)
            if region == 'B':
                assert C == changed and C % M**3 == 0
            if region == 'A' and row == 67:
                assert (dc, changed) == ((sign,0), 0)
                assert cells[origin] == [sign,0]
            if region == 'A':
                assert abs(C) < I//2
        if small:
            assert abs(C) < I//2 and flag(n,new,origin)
        elif uniform or region == 'B':
            if row == 70:
                assert abs(C) > 2*I
            else:
                assert abs(C) < I//2
        if region == 'B' and row == 70:
            assert C == sign*(24*M**3 if small else 6*n**22*isqrt(n))
        if region == 'A' and row == 67:
            assert C == sign
        delta[row,sign] = C
    assert len(delta) == 148
    return delta


def flat_flag(n, values):
    """All distinct raw vectors in the whole copy, including the collar."""
    M = n**6
    B = Q(1)
    for v in values:
        E = tuple(v[j:j+4] for j in range(0,16,4))
        cofactor, det = adj(E)
        B = max(B, Q(max(sum(map(abs,row)) for row in E), M),
                Q(M*max(sum(map(abs,row)) for row in cofactor),det),
                *(Q(v[i],M) for i in (64,65)), *(Q(M,v[i]) for i in (64,65)))
    spread = max(max(c)-min(c) for k,c in enumerate(zip(*values))
                 if k < 16 or k in (64,65))
    size = max(abs(v[k]) for v in values
               for k in (*range(16,64),*range(66,74)))
    d = Q(1+max(size,spread),M)
    test = n >= 4096 and B <= 2 and d <= Q(2,M)
    if test:
        assert B**6*d <= Q(1,n**5)
    return test


def almost_constant(n):
    M, r = n**6, isqrt(n)
    H = (2*r*M+r-1)//(2*r-1)
    assert abs(2*r*M-(2*r-1)*H)*r < M
    assert H < 2*M-2
    left = shift(origin,3,-n//32)
    right = shift(origin,3,n//32)
    a = standard(M)
    a[5] = H
    a[1] = a[6] = a[11] = 1
    changes = {shift(shift(left,0,2),1,2): (13,1),
               shift(shift(right,2,2),1,2): (13,1)}
    def field(switch):
        sites = dict(changes)
        if switch:
            # An independent preparation with a different remote measure.
            sites[origin] = (65, n**2)
        @lru_cache(None)
        def read(x):
            v = list(a)
            if x in sites:
                i, delta = sites[x]
                v[i] += delta
            return tuple(v)
        return read, set(sites) | {left,right,shift(origin,1,-6)}
    return H,(left,right),field


def flat_bound(n):
    # Upper bound on every comparison incident on the flat region (Ц7).
    # Denominator cleared, including the two units of correction in (Ц8).
    r, M, T = isqrt(n), n**6, n**12*isqrt(n)
    assert n >= 4096 and 64*2 <= n
    assert 384*64**3*8*r*4 < 9*n**3
    assert 768*8*4*r < 9*n**4
    assert 8 < 36*n**22
    assert T == M*M*r
    h = Q(1,n)
    # In a physical comparison all values stay strictly below saturation.
    rotation = (1+3*h**6)/(1-3*h**6)
    ratio = (1+4*h**6)/(1-4*h**6)
    linear = rotation*ratio
    assert linear < 1+h and (1+linear)*(2+2*h**6)/2 < 3
    assert 2/(1-16*h**6) < 3 and 3*(1+4*h)**4 < 8


def same_patch(n, M, T, loops, cell, ref):
    flat_bound(n)
    H, nodes, field = almost_constant(n)
    for switch in (False, True):
        old, support = field(switch)
        assert flat_flag(n, [old(x) for x in support]) == (not switch)
        # Off the two germs and the remote marker, the raw record is constant.
        # y=K=0 ensures every unperturbed oriented total vanishes.
        assert all(evaluate(old,x,loops,cell) == (0,0) for x in support)
        for pos,unit in zip(nodes,(1,H*M)):
            if ref and not switch:
                c, markers = ref
                def centred(x):
                    return old(tuple(a+b for a,b in zip(x,pos)))
                baseline = c.issued_differences(n,centred,markers,widths=(M,T),separate=True)
            for sign in (-1,1):
                new = replace(old,pos,67,sign)
                enabled = flat_flag(n,[new(x) for x in support])
                assert enabled == (not switch)
                C, C1 = evaluate(new, pos, loops, cell)
                assert C1 == 0 and C == sign*unit
                assert all(evaluate(new,x,loops,cell) == (0,0)
                           for x in support if x != pos)
                assert collapsed(C,enabled) == (0 if unit == 1 and not switch else C)
                assert address(n,T,C) and address(n,T,collapsed(C,enabled))
                if ref and not switch:
                    raw = baseline[67][int(sign>0)]
                    assert int(raw[0]) == -2*(2*T//M)**3*C and int(raw[1]) == 0
    # A second equal corner, on the same smooth centre. The identical
    # unit at O is free or double depending on a previously paid unit.
    old, support = field(False)
    extra = shift(origin,1,n//32)
    corner = shift(shift(extra,0,2),1,2)
    base = replace(old,corner,13,1)
    support |= {extra,corner}
    square = {}
    for x,y in product((0,1),repeat=2):
        read = replace(replace(base,nodes[0],67,x),extra,67,y)
        enabled = flat_flag(n,[read(z) for z in support])
        assert enabled
        total = sum(sum(evaluate(read,z,loops,cell)) for z in support)
        assert total == x+y
        square[x,y] = collapsed(total,enabled)
    assert square[1,0]-square[0,0] == 0
    assert square[1,1]-square[0,1] == 2
    assert 1 < H*M < 36*n**22
    print('  one copy: row 67 at O and B gives 1 and M H; '
          'flat valuation 0 and M H, remote change 1 and M H (both signs); '
          'extra corner: same positive unit costs 0 or 2')


def guard_checks():
    for I in (1,2,3,4,19):
        for x,y in product(range(-I-3,I+4),repeat=2):
            for u,v in product((I,0),repeat=2):
                a = star_value(x,I,(y-x,u))
                b = star_value(y,I,(x-y,v))
                assert (abs(b-a)<=I) == (abs(y-x)<=I)
        # Hostile controls for the unguarded scalar rule.
        assert abs(collapsed(1, True)-collapsed(1+I, True)) > I
        assert abs(collapsed(1, True)-collapsed(-I, True)) <= I


def square(n, M, T, loops, cell):
    # Crossed probes on the same smooth centre. Measure the four full prices
    # on the union of starts affected by either change, retaining both sectors.
    r = isqrt(n)
    def reading(a,b):
        @lru_cache(None)
        def sample(x):
            z = standard(M)
            if all(k%2 == 0 for k in x):
                t = x[0]//2
                z[64] += 1 + r//2*((t+1)*t*(2-t)//2)
                z[66] = -(3*M*t//(2*r*n))
                z[64] += a*int(x == (2,0,0,0))
                z[66] += b*int(x == origin)
            return tuple(z)
        return sample
    totals = {}
    for a,b in product((0,1),repeat=2):
        read = reading(a,b)
        totals[a,b] = sum(sum(evaluate(read, (2+t,X,u,z),loops,cell))
                          for t,X,u,z in product((-2,0,2),repeat=4)
                          if (t,X,u,z).count(0) >= 2)
    I = 36*n**22
    assert [v-totals[0,0] for v in totals.values()] == [0,0,I,I+12*M**3]
    for a,b in product((0,1),repeat=2):
        assert address(n, T, totals[a,1]-totals[a,0])
        assert address(n, T, totals[1,b]-totals[0,b]) == (b == 0)
    assert r//2*M*2 < r*(M+1) < (r+1)*M


def macro(n,M,T,loops,cell):
    # A subwindow of (Е4), including simultaneous old offsets, is enough
    # to check all eight signed and ordered contributions per starting point.
    r, I = isqrt(n), 36*n**22
    for L in (1,7):
        for unit in (0, 1, -1, M//16):
            def field(x):
                v = standard(M)
                v[5] += L*M*x[0]//(2*n)
                v[66] = unit
                return tuple(v)
            for x in (origin,(2,0,0,0),(-2,0,0,0)):
                C,other = evaluate(field,x,loops,cell)
                assert C == 8*L*n**22*r*unit and other == 0
    # Common background 1, then one genuine signed probe of size I or I+1.
    for goal, side in ((I,1),(I+1,-1)):
        base = lattice(n,goal)
        new = replace(base,origin,66,side)
        C = sum(evaluate(new,origin,loops,cell))
        assert address(n,T,C) != (abs(collapsed(1+C,True)-collapsed(1,True)) <= I)


def order_tests():
    # All short integer price assignments on two overlapping triples of
    # control experiments. No monotone law is imposed on the assignment.
    for P in (1,2):
        support = range(-3,4)
        def separates(x,y,z):
            return any(max(abs(x-v),abs(y-v)) <= P < abs(z-v) for v in support)
        triples = {(x,y,z) for x,y,z in product(support,repeat=3)
                   if separates(x,y,z) and separates(z,y,x)}
        assert triples
        for x,y,z in triples:
            assert x < y < z or x > y > z
            for w in support:
                if (y,z,w) in triples:
                    assert x < y < z < w or x > y > z > w
    for I in (3,5,12):
        eps = Q(1,10**6)
        def value(j):
            return j + (eps-1)*int(j%I == 1)
        for j,d in product(range(-I,I+1),range(1,4*I+2)):
            delta = value(j+d)-value(j)
            assert delta > 0 and (delta <= I) == (d <= I)
            assert d//(I+1)*I <= delta <= ((d+I-1)//I)*I
            assert abs(delta-d) <= I*(1+Q(d,I*(I+1)))
    print('unit controls: overlapping triples, periodic price, '
          'threshold and chord bounds, hostile removal of guards')


def run(n, ref):
    def experiment(n, M, T, loops, cell):
        units(n, M, T, loops, cell)
        macro(n,M,T,loops,cell)
        square(n, M, T, loops, cell)
        same_patch(n,M,T,loops,cell,ref)
        A = compare_germ(n,M,T,loops,cell,ref,'A')
        B = compare_germ(n,M,T,loops,cell,ref,'B')
        C = compare_germ(n,M,T,loops,cell,ref,'A',True)
        D = compare_germ(n,M,T,loops,cell,ref,'A',small=True)
        E = compare_germ(n,M,T,loops,cell,ref,'B',small=True)
        for sign in (-1,1):
            assert A[67,sign] == C[67,sign] == sign
            assert B[70,sign] == sign*6*n**22*isqrt(n)
            assert D[67,sign] == sign and E[70,sign] == sign*24*M**3
        print('  square 0,0,I,I+12 M^3; 5 x 148 signed probes: '
              'local A row 67 +/-1 -> 0, B row 70 = 3/16, '
              'uniform-slope A far from cutoff; small slope A,B: '
              'YES throughout, B row 70 = 24 M^3 units',flush=True)
    clock(n, (), experiment=experiment)


if __name__ == '__main__':
    ref = None
    if '--compare' in sys.argv:
        here = Path(__file__).resolve().parents[3]
        sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
        import check_gr_execution as c
        with contextlib.redirect_stdout(io.StringIO()):
            ref = c, c.literal_retention()
    guard_checks()
    order_tests()
    for n in (4096,65536,1048576):
        run(n, ref)
