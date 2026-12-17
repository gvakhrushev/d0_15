"""UR: exact H.1 replay and polynomial receipts. No prior q supplied to replay."""
from fractions import Fraction as F
from math import comb, factorial

from check_archive_port import writer, telescope, scalar
from check_local_work import (B, G, S, f, compile_word, flags, swap, models,
                              a, p, one, zero, inverse, add, neg, mul, need, effect)
from check_single_sign_clock_gauge import scatter
from check_zero_return_probe import dark, light


def cx(i, j):
    return ("C", i, j)


def execute(word):
    # Four sparse true columns, no removal of a failure component.
    active = f.eye(4)
    for gate in word:
        n = len(active.dst)
        cols = []
        for col in active.cols:
            out = {}
            for j, v in col.items():
                if gate == B:
                    scatter(out, j, mul(a, v))
                    scatter(out, j+n, mul(p, v))
                elif gate[0] == "G":
                    bit = gate[1]
                    scatter(out, j, mul(a, v))
                    scatter(out, j ^ bit, mul(neg(p) if j & bit else p, v))
                elif gate == S:
                    scatter(out, j ^ int(bool(j & 4)), neg(v) if j & 4 and j & 1 else v)
                else:
                    need(gate[0] == "C", "primitive letter")
                    scatter(out, j ^ gate[2] if j & gate[1] else j, v)
            cols.append(out)
        active = f.plain(cols, 2*n if gate == B else n)
    return active


def rename(g, mapping):
    return (g[0],)+tuple(mapping.get(b, b) for b in g[1:])


def reverse(word):
    return [step for g in reversed(word) for step in inverse(g)]


def replay(w, n, r, t):
    h, k = 4 << n, 8 << n
    steps = [rename(g, {r: h, t: k}) for g in w]
    need(all(g != B for g in steps), "square processor only")
    return (inverse(("G", h))+inverse(("G", k))+[cx(r, h)]
            +swap(t, k)+reverse(steps)+[cx(h, k)]*10)


def compare(tag, body, n, expect_dark=False):
    r, t = 16, 32
    raw = [B]*n+body
    w = [B]*(n+2)+body
    post = replay(body, n, r, t)
    y0 = execute(raw)
    need(not any(i & 48 == 48 for col in y0.cols for i in col), "code support")
    q = effect(y0, r).cols[0][0]
    need(effect(y0, r) == scalar(4, q), "actual effect on all Spin inputs")
    stop = f.join(telescope([0]*n).adj(), y0)
    if expect_dark:
        need(stop == scalar(4, zero), "literal zero of the incoming writer")
    if n == 4:
        need(f.serial(compile_word(raw)) == y0, "independent matrix execution")
        # Full dirty columns of the replayed inverse, including SourceI.
        proc = [rename(g, {r: 64, t: 128}) for g in body]
        need(f.serial(compile_word(proc+reverse(proc), 256)) == f.eye(256),
             "inverse on every column")
    out = execute(w+post)
    need(effect(out, r) == scalar(4, q), "effect exactly preserved")
    need(f.join(out.adj(), out) == f.eye(4), "all inputs preserved")
    need(all(not i & t for col in out.cols for i in col), "unread external tail zero")
    c0, c1 = mul(p, add(one, neg(q))), mul(mul(a, p), q)
    for b, c in enumerate((c0, c1)):
        sub = f.plain([{i: v for i, v in col.items() if bool(i & r) == b}
                       for col in out.cols], len(out.dst))
        need(f.join(telescope([0]*(n+2)).adj(), sub) == scalar(4, c),
             "conditional compression uses q once")
    for d in models():
        need(flags(w+post, d) == [0]*(n+2), "all three work parities")
    need(add(c0, c1) != zero, "restored signal")
    # Same time, widths and last real CX. Idle pads may use the live port.
    h, k = 4 << n, 8 << n
    kh = [cx(4, h), cx(h, k)]*2+[cx(4, k)]
    idle = (kh if len(post) % 2 else [])
    idle += [cx(h, k)]*(len(post)-len(idle))
    need(execute(w+idle) == execute(w) and len(idle) == len(post), "neutral competitor")
    print(tag, "N", len(w+post), "q", q, "return", add(c0, c1))
    return q


def circuits():
    e, r = writer(4)[4:], writer(16)[4:]
    base = e[:4]+e[5:-4]+e[-3:]
    # Unaltered KA4 = read, two port signs and the literal inverse, then encode.
    from check_local_work import program
    need(compile_word([B]*4+base) == program(4)[0], "literal KA4")
    q = compare("KA4", base, 4)
    need(q == compare("KA7e", e, 4) == compare("KA7r", r, 4), "three equal effects")
    # On a disjoint live quartet, route its first address to the sole SourceI port.
    route = swap(4, 64)
    moved = [rename(g, {8: 128, 16: 256, 32: 512}) for g in dark]
    need(q == compare("KA7e+ZD-null", e+route+moved+route, 8, True),
         "dark writer with same effect")
    # An odd SourceI entangles the processor with Spin, without altering the code.
    need(q == compare("KA7r+S", r+[S], 4), "nonreal scalar sector")
    # Hostile variation of the inverse. The same effect need not give the same root.
    ext = [B]*6+e+replay(e, 4, 16, 32)
    y = execute(ext)
    branch = [("G", 32)]*2+[cx(16, 32)]
    bad = execute(ext+branch*2)
    bra = telescope([0]*6).adj()
    need(effect(bad, 16) == effect(y, 16) and
         f.join(bra, bad) != f.join(bra, y), "independent completion detected")

    # Same time, same calls and answer. A live, separate quartet realizes
    # either complete loss or the positive response on the same initial cut.
    from collections import Counter
    wire = swap(4, 256)
    prefixes = [B]*10+e+replay(e, 4, 16, 32)
    need(Counter(dark) == Counter(light), "matched calls")
    for tail, response in ((dark, scalar(4, zero)), (light, f.join(bra, y))):
        moved = [rename(g, {8: 512, 16: 1024, 32: 2048}) for g in tail]
        full = prefixes+wire+moved+wire
        Y = execute(full)
        need(effect(Y, 16) == scalar(4, q), "UR19 keeps the report")
        need(f.join(telescope([0]*10).adj(), Y) == response, "UR19 paired test")
        for d in models():
            need(flags(full, d) == [0]*10, "same canonical rows")


def coefficients(n):
    return [F(comb(2*k, k), 4**k) for k in range(n+1)]


def bounds():
    # Entire tail n>=16: both majorants decrease by their successive ratios.
    p_hi, j = F(5, 8), 16
    for n in (j, 18, 30, 50):
        b = coefficients(n)
        need(all(2*(k+1)*b[k+1] == (2*k+1)*b[k] for k in range(n)), "RP6")
        need(F(2*n+3, 2*n+1)*p_hi < 1 and
             F(n+2, n+1)**3 < 2, "geometric majorants")
        need((2*n+4)*p_hi**n/2 < F(1, 100), "branch derivative error")
        need(4*(n+1)**3*F(1, 2**(n+10)) < F(1, 1000), "compiled derivative")
        need(3*p_hi**(n+1) < F(1, 500), "branch amplitude error")
    # Positive margin of the exact two-helper competitor even with both heat traces.
    x, L, z = F(2, 55), 10, F(1, 2**20)
    h2 = F(352*L, 359)*x**L/factorial(L)/(1-x*x)/(1-x/L)
    need(h2 < F(1, 10**18) and 4*z*F(1, 4)-h2 > F(9, 10**7), "one-block gap")


def phase_test(n):
    # Numerical factorization of the ideal plane response, independent of the
    # exact native tests above. No finite SK net is being certified here.
    import mpmath as mp
    mp.mp.dps = 105
    b = coefficients(n)
    conv = [sum(b[k]*b[j-k] for k in range(max(j-n, 0), min(n, j)+1))
            for j in range(2*n+1)]+[F(0)]
    R = [conv[j]-conv[j+1] for j in range(2*n+1)]
    need(R[:n] == [0]*n and R[n] > 0, "exact endpoint multiplicity")
    def real(u):
        return mp.mpf(u.numerator)/u.denominator
    roots = mp.polyroots([real(x) for x in R[n:][::-1]], maxsteps=1000,
                         extraprec=300)
    plus = [z for z in roots if z.imag > 0]
    need(len(plus) == n//2, "roots off real axis")
    Q = [mp.mpc(0)]*(n//2)+[real(b[n])]
    for root in plus:
        Q = [v-root*w for v, w in zip([0]+Q, Q+[0])]
    def lift(poly, shift):
        v = [mp.mpc(0)]*(2*n+1+shift)
        for k, u in enumerate(poly):
            for l in range(k+1):
                v[2*l+shift] += (-1)**l*comb(k, l)*u
        return v
    P, Q = lift([real(x) for x in b], 1), lift(Q, 0)
    phases = []
    tol = mp.mpf("1e-60")
    while len(P) > 1:
        need(abs(abs(P[-1])-abs(Q[-1])) < tol and abs(P[-1]) > tol,
             "leading norm")
        t = mp.exp(mp.j*mp.arg(P[-1]/Q[-1])/2)
        phases.append(t)
        A = [v/t for v in P]
        B1 = [v*t for v in Q]
        P = [v+w-u for v, w, u in zip([0]+A, B1+[0, 0], [0, 0]+B1)]
        Q = [w-v for v, w in zip(A, [0]+B1)]
        need(max(map(abs, P[-2:]+Q[-2:])) < tol, "phase cancellation")
        P, Q = P[:-2], Q[:-2]
    need(abs(abs(P[0])-1) < tol and len(phases) == 2*n+1, "unit base")
    worst = mp.mpf(0)
    for k in range(81):
        q = mp.mpf(k)/80
        x, y = mp.sqrt(q), mp.sqrt(1-q)
        # Reconstruct a product by right multiplication with W and actual phases.
        u, v = P[0], mp.mpc(0)
        for t in reversed(phases):
            u, v = (u*x+v*mp.j*y)*t, (u*mp.j*y+v*x)/t
        expected = x*sum(real(b[l])*(1-q)**l for l in range(n+1))
        worst = max(worst, abs(u-expected), abs(abs(u)**2+abs(v)**2-1))
    need(worst < tol, "factorization on full interval grid")
    print("ideal plane numerical check", n, "worst error", mp.nstr(worst, 4))


if __name__ == "__main__":
    circuits()
    bounds()
    for degree in (2, 4, 16):
        phase_test(degree)
    print("UR: exact native replay and bounds, numerical phase controls OK")
