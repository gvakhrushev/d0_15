"""Exact controls for paid return. Run with python3 -B -W error.
KR5 root and adjoint, sharp histories and logical clocks are checked separately.
No truncation of the thermal action and no floating point acceptance test.
"""
from fractions import Fraction as Q
from check_retained_batch import Z, p, one, zero, need, real_words, bits


def power(k):
    x = p if k >= 0 else one+p
    y = one
    for _ in range(abs(k)):
        y = y*x
    return y


def segment():
    for w in bits(7):
        if not any(x*y for x, y in zip(w, w[1:])):
            yield w


def name(i):
    # Fixed local width for this one command. L,R act on the left.
    a, b, c, d = 1, 0, 0, 1
    for ch in f"{i:07b}":
        if ch == "0":
            a, b = a+c, b+d
        else:
            c, d = c+a, d+b
    need(a*d-b*c == 1 and max(a, b, c, d) < 256, "ZB2 invertible")
    return a, b, c, d


def kr():
    # Arbitrary tail beyond beta is unchanged. For the identity monomial
    # every path multiplies by +1 or central -1 on Q8. Its own order shift
    # and its inverse preserve the constant, with all four odd pairs kept.
    words = list(segment())
    need(len(words) == 34, "h=6")
    names = {name(2*i+sign) for i in range(len(words)) for sign in (0, 1)}
    need(len(names) == 68, "actual distinct tag permutations")
    need(p+power(2) == one and p-power(2) == power(3), "KR5 complete")
    for x in range(8):
        for spin in range(4):
            def odd(y):
                return Z(int(y == spin)-int(y == spin+4))
            need(p*odd(x)+power(2)*odd(x ^ 4) == power(3)*odd(x),
                 "KR5 action on every Q8 coordinate")
    mass = [one, zero]
    for j in range(9):
        nxt = [zero, zero]
        support = [w for w in words if mass[w[0]] != zero]
        need(len(support) == (21 if j == 0 else 34), "rooted support")
        for w in support:
            a, b = w[0], w[-1]
            f = one
            for u, v in zip(w, w[1:]):
                f = f*((p, power(2)), (one, zero))[u][v]
            need(f == power(6+b-a), "R2 forward")
            nxt[b] += mass[a]*f
        need(nxt[0]+nxt[1] == one and
             nxt[1]*(one+power(2)) == power(2)*(one-power(12*(j+1))),
             "true boundary law")
        for d in (0, 1):
            # Work with squared entries and clear the positive denominator.
            # S_in^2 p^6 / S_out^2 must equal b_j(w) on EACH column.
            # This tests the adjoint too, not just its average on one input.
            for w in support:
                a, b = w[0], w[-1]
                sin = power(3*d-a)*mass[a]
                sout = power(3*d-b)*nxt[b]
                need(not sin < power(5),
                     "I_in upper limit")
                need(not one < sin and not one < sout and not sout < power(5),
                     "KR6 frame")
                t = mass[a]*power(6+b-a)*sout
                need(sin*power(6)*nxt[b] == t, "KR7 coefficient and adjoint")
                need(sin*power(4)*nxt[b] != t, "hostile missing sign")
        mass = nxt
    print("KR5: 21 root and 34 later segments, both d, 68 names, all odd pairs")


def transpose(a):
    return [list(row) for row in zip(*a)]


def mul(a, b):
    return [[sum(x*y for x, y in zip(u, v)) for v in transpose(b)] for u in a]


def add(a, b, s=1):
    return [[x+s*y for x, y in zip(u, v)] for u, v in zip(a, b)]


def eye(n):
    return [[Q(i == j) for j in range(n)] for i in range(n)]


def gram(a):
    return mul(transpose(a), a)


def clocks():
    # Coordinates of dimension two in the order x, live child, y, y', r, r'.
    # The mixed branch matters. Testing only a full leak misses the cross term.
    i = eye(12)
    flag = gram(i[8:])
    for u, w in ((Q(0), Q(1)), (Q(3, 5), Q(4, 5))):
        first = [[u*a+w*b for a, b in zip(row, col)]
                 for row, col in zip(i[2:4], i[4:6])]
        columns = first+i[6:8]+i[8:]+i[8:]
        v = transpose(columns)
        for turn in (0, 1):
            a = add(i[8:10], [i[5], [-x for x in i[4]]], turn)
            proj = add(gram(i[:4]+i[10:]), gram(a), Q(1, 1+turn**2))
            q = add(i, proj, -1)
            need(mul(proj, proj) == proj and gram(mul(v, proj)) == proj, "KS6")
            need((mul(proj, flag) == mul(flag, proj)) == (turn == 0), "flag")
            d = mul(q, mul(v, q))
            first_q = add(q, gram(i[6:8]), -1)
            need(gram(d) == add(first_q, first_q, -Q(1, 1+turn**2)),
                 "strict contraction in this example")
            leakage = mul(q, mul(v, proj))
            effect = gram(leakage)
            lam = (w*w+turn**2)/(1+turn**2)
            # K K* has the same nonzero spectrum as K* K, including cross terms.
            need(gram(transpose(leakage)) == add(gram(i[6:8]), first_q, lam),
                 "full spectrum of both cuts")
            need((lam == w*w) == (turn == 0 or w == 1), "mixed branch control")
            if not turn:
                k0 = mul(proj, mul(v, leakage))
                need(gram(k0) == effect and mul(d, leakage) == [[0]*12 for _ in i],
                     "IB43 including k=0")
                need(effect == add(gram(i[2:4]), gram(i[:2]), w*w), "true F")
        bad = add(gram(v), i, -1)
        need(bad[4:8] == i[8:] and mul(v, flag) == flag, "fixed defect")
        v3 = mul(v, mul(v, v))
        need(mul(v, v3) == v3 and mul(flag, v3) == v3, "finite hold")
        swapped = transpose(columns[:4]+i[9:10]+i[8:9]+columns[6:])
        need(gram(add(i, v, -1)) == gram(add(i, swapped, -1)), "terminal wiring")
        different = transpose(columns[:4]+i[9:10]+columns[5:])
        need(gram(add(i, v, -1)) != gram(add(i, different, -1)), "lost Gram")
    print("clock: KS6, full return, fixed defect, skew cut, terminal Gram")


def serial():
    # Use both actual reset/copy programs of ZB. Change exactly one bank
    # at each probe, with all 31 independent positions retained.
    lo, hi = real_words()
    nodes = [u for k in range(5) for u in bits(k)]
    active = []
    def factors(changed, late):
        out = []
        for u in bits(4):
            mass = hi if u == changed else lo
            stop = [sum(u)+b >= 3 for b in (0, 1)]
            if late:
                out.extend([one, one])
            else:
                leak = (one-mass if stop[0] else zero)+(mass if stop[1] else zero)
                if leak != zero:
                    out.append(leak)
                out.extend([one]*stop.count(False))
        # R contributes only factors 1. K0* K0 is identical by KR7.
        return out
    def det(f):
        ans = one
        for x in f:
            ans = ans*(Z(2**20)-x)
        return ans*ans*ans*ans  # r=4, common denominator for paired layouts
    base = factors(None, False)
    need(base.count(one) == 21 and base.count(lo) == 6, "true ranks")
    late = factors(None, True)
    need(late == [one]*32, "all mandatory late")
    for u in nodes:
        plus = factors(u, False)
        need(len(plus) == len(base), "fixed denominator")
        if det(plus) < det(base):
            active.append(u)
        else:
            need(det(plus) == det(base), "no extra direction")
        need(factors(u, True) == late, "late hostile control")
    need(active == [u for u in bits(4) if sum(u) == 2], "all independent sites")
    print("5 reports: 31 local probes, 6 changed determinants, 21 full leaks")
    print("late control: 32 full leaks and 0 changing probes")


if __name__ == "__main__":
    kr()
    clocks()
    serial()
