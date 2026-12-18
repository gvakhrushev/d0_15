"""Rank required by two sharp receipts on the original clock.

Exact ring Q[a], a^4+a^2=1. A field reduction is used only to exhibit
nonzero minors. The separate numerical section tests unrestricted phases,
early activation of name subspaces and a matrix realization of the return.
"""
from fractions import Fraction

from check_archive_tick import power
from check_first_opening import val
from check_tag_selection import (
    D, ID, I, Z, P, A, ROOT, add, apply, certificate, check,
    complement, cut_data, inner, mul, paid_clock, proj, scale,
)


def sq(x):
    return mul(x, x)


def monomial(x, k):
    return mul(x, power(P, k))


def image_mod(x):
    # a -> 27, a^4+a^2-1 = 0 in F_101.
    return sum(c*27**j for j, c in enumerate(x)) % 101


def row_rank(a):
    piv = {}
    for row in a:
        x = [image_mod(r) for r in row]
        for i in range(len(x)):
            if x[i] == 0:
                continue
            if i not in piv:
                piv[i] = [c*pow(x[i], -1, 101) % 101 for c in x]
                break
            x = [(c-x[i]*b) % 101 for c, b in zip(x, piv[i])]
    return len(piv)


def sharp_inputs(steps):
    # Start from the actual old |0> and keep all three normalizations.
    x = ROOT
    for u in steps[:4]:
        x = apply(u, x)
    t, f0, f1 = steps[3][1], ID[0], ID[2]
    weights = [sq(inner(v, x)) for v in (t, f0, f1)]
    check(weights == [sq(P), sq(P), power(P, 3)] and add(*weights) == I,
          "both issued input weights p^2, plus the entire unused f1")
    return [t, f0]


def response(steps, cuts, x):
    # Q at stage 4, then the same real schedule. There is no later
    # reinjection of P, even when it would agree with the old answer.
    q = list(map(complement, cuts))
    y = apply(q[4], x)
    stopped = inner(apply(cuts[4], x), apply(cuts[4], x))
    hits = [Z]
    for k in range(1, 359):
        u = (k+3) % len(steps)
        stage = (u+1) % len(steps)
        z = apply(steps[u], y)
        pz = apply(cuts[stage], z)
        hits.append(inner(ROOT, pz) if stage == 0 else Z)
        stopped = add(stopped, inner(pz, pz))
        y = apply(q[stage], z)
        check(add(stopped, inner(y, y)) == I, "no discarded or renewed history")
    return hits


def check_pattern(hits):
    a, f = hits
    t_expected, f_expected = {}, {}
    for j in range(4):
        t_expected[84+88*j] = scale(-1, power(P, j+1))
        f_expected[73+88*j] = power(P, j+2)
        f_expected[84+88*j] = P if not j else scale(-1, power(P, j+2))
    for k, (u, v) in enumerate(zip(a, f)):
        check(u == t_expected.get(k, Z), "completed b=1 train")
        check(v == f_expected.get(k, Z), "sharp f=0 trains")
    check(27**4 % 101 == (1-27**2) % 101, "field map")
    q = 172
    table = [[s[i+j+1] for s in hits for j in range(187)] for i in range(q)]
    check(row_rank(table) == q, "actual full archive minor")
    # The 7 larger blocks and the 4 smaller ones use disjoint columns.
    for r in range(11):
        rows = list(range(r, q, 11))
        cols = list(range((6-r) % 11, 187, 11))
        v = [[s[i+j+1] for s in hits for j in cols] for i in rows]
        check(len(cols) == 17 and len(rows) == (16 if r < 7 else 15),
              "clock residues")
        check(row_rank(v) == len(rows), "all archived positions")
        for row in rows:
            check(all(s[row+j+1] == Z for j in range(187) if j not in cols
                      for s in hits), "chronology")
    print("First root only: 172 independent rows on 176 original positions")
    for name, s in zip(("t", "f0"), hits):
        print(name, [(k, round(val(sq(u)), 12)) for k, u in enumerate(s) if u != Z])


def original():
    steps, raw = paid_clock()
    check(len(steps) == 11 and len(raw) == 336, "unchanged data clock")
    launch = sharp_inputs(steps)
    for kind in (0, 4, 8, "after", "last"):
        extra = kind if kind in (4, 8) else 0
        _, _, _, cuts = cut_data(steps, extra, kind == "after")
        if kind == "last":
            cuts[2] = proj(ROOT, ID[14])
        else:
            certificate(steps, extra, kind == "after")
        hits = [response(steps, cuts, x) for x in launch]
        if not kind:
            check_pattern(hits)
            ref = hits
            continue
        differs = [j for j in range(len(hits[0])) if any(
            sq(s[j]) != sq(t[j]) for s, t in zip(hits, ref))]
        check(differs and differs[0] <= 348, "a frequency must differ")
        print("Extra", kind, "first different mass at", differs[0])
        if kind in (4, 8):
            check(differs[0] == 161 and hits[1][161] == Z, "not an early-detection test")
    # Reversing only the closing sign is genuinely outside the
    # same-raw-matrix class. It cannot be seen by any of our masses.
    negative = paid_clock(-1)[0]
    other = [response(negative, cut_data(negative, 0)[3], x) for x in launch]
    check([sq(z) for row in ref for z in row] == [sq(z) for row in other for z in row]
          and other[0][84] == scale(-1, ref[0][84]), "invisible seam sign")
    # A shorter test when f remains coherent on the continuing answer.
    silent = cut_data(steps, 0)[3]
    u = response(steps, silent, steps[3][0])
    check([(j, x) for j, x in enumerate(u[:344]) if x != Z] ==
          [(84, A), (172, scale(-1, monomial(A, 2))),
           (260, scale(-1, monomial(A, 3)))], "unread two-by-two minors")
    check(add(power(P, 4), scale(-1, power(P, 5))) == power(P, 6), "phase gap")
    lo, hi = Fraction(618, 1000), Fraction(619, 1000)
    check(lo+lo**2 < 1 < hi+hi**2 and lo**6 > Fraction(1, 20)
          and hi+2*hi**5+hi**7 < 1, "unread singular value bound")


def lower_bounds():
    from itertools import product
    import numpy as np

    # The long complex test. These inequalities also document the
    # slack in a deliberately conservative perturbation argument.
    lo, hi = Fraction(618, 1000), Fraction(619, 1000)
    check(lo+lo**2 < 1 < hi+hi**2, "positive root interval")
    delta = Fraction(1, 2**78)
    err = 5*delta
    check(1/lo < 2 and 2*hi*delta+delta < 1 and 2*(hi+hi**2)*delta+delta < err,
          "eliminating T")
    check(lo**4 > Fraction(1, 8) and 2*hi**3 < Fraction(1, 2)
          and 2*hi**4 < Fraction(3, 10), "adjacent coefficients")
    check(Fraction(1, 4**7)-8*err/3 > Fraction(1, 2**15)
          and Fraction(1-56*err, 8)-err > Fraction(3, 40)
          and Fraction(1, 32)-err > Fraction(1, 64), "nonzero ends")
    check(3*(576+33*32) < 2**13 and 2*hi*16 < 32 and 576*err < 1,
          "recurrence error")
    check(lo**2 > Fraction(1, 4) and lo**5 > Fraction(1, 16)
          and 2**26*err < Fraction(1, 2**48), "strict obstruction")
    # For real data the two input columns have independent overall
    # signs. Set T0 and A0 positive. Certify an approximate rational
    # left inverse for every remaining sign pattern. No floating
    # point value enters the pass/fail inequalities.
    from math import isqrt
    div = 10**45
    floor = isqrt(5*div**2)
    lo, hi = Fraction(floor-div, 2*div), Fraction(floor+1-div, 2*div)
    check(lo+lo**2 < 1 < hi+hi**2, "tight positive root interval")
    scale_inv = 2**24
    n = 0
    for signs in product((-1, 1), repeat=5):
        t, z = [Z]*23, [Z]*23
        t[7], t[15] = P, scale(signs[0], sq(P))
        z[6], z[7] = sq(P), scale(signs[1], P)
        z[14], z[15], z[22] = [scale(x, power(P, k)) for x, k in
                                zip(signs[2:], (3, 3, 4))]
        h = [[v[i+j] for v in (t, z) for j in range(8)] for i in range(16)]
        rough = np.linalg.inv(np.array([[val(a) for a in row] for row in h]))
        b = [[round(float(a)*scale_inv) for a in row] for row in rough]
        check(sum(a*a for row in b for a in row) < (45000*scale_inv)**2,
              "rational inverse budget")
        residual = Z
        for i, row in enumerate(b):
            for j, col in enumerate(zip(*h)):
                u = add(*(scale(a, x) for a, x in zip(row, col)),
                        scale(-scale_inv if i == j else 0, I))
                residual = add(residual, sq(u))
        x, y, w, v = residual
        check(y == v == 0, "real residual in Q(p)")
        check(100*(x+w*(hi if w >= 0 else lo)) < scale_inv**2,
              "left inverse residual norm strictly below 0.1")
        n += 1
    print("Exact phase bounds: complex 2^-80, real >1/50000 on", n, "patterns")


def quaternion():
    import numpy as np
    from check_unread_cut import near

    # Real 4-by-4 matrices for left multiplication. Every output mass
    # sums its four components, with no reference direction for Spin.
    def left(x):
        a, b, c, d = x
        return np.array([[a, -b, -c, -d], [b, a, -d, c],
                         [c, d, a, -b], [d, -c, b, a]])

    rng = np.random.default_rng(2708)
    unit = np.eye(4)
    p = (5**.5-1)/2

    def pick():
        v = rng.normal(size=4)
        return left(v/np.linalg.norm(v))

    n = 0
    for g in (2, 3, 5, 8):
        for _ in range(12):
            tau = np.zeros((7*g, 4, 4))
            z = np.zeros_like(tau)
            for k in range(7):
                tau[g-1+k*g] = p**(k+1)*pick()
                z[g-2+k*g] = p**(k+2)*pick()
                z[g-1+k*g] = (p if not k else p**(k+2))*pick()
            arr = np.add.outer(np.arange(2*g), np.arange(5*g+1))
            tests = np.hstack([tau[arr], z[arr]])
            tests = tests.transpose(0, 2, 1, 3).reshape(8*g, -1)
            check(np.linalg.svd(tests, compute_uv=False)[-1] > 1.e-8,
                  "noncommuting spin test")
            n += 1
    for _ in range(64):
        c, r, v, b = p*pick(), rng.uniform(.3, .9)*pick(), pick(), pick()
        e = p*p
        m = np.linalg.norm(v[:, 0])**2
        x = b@v.T
        for _ in range(7):
            b = c@b+v
            v = r@v
            predicted = (c@x+m*unit)@r.T
            near(b@v.T, predicted, "five real linear coordinates")
            x = predicted
            m *= np.linalg.norm(r[:, 0])**2
            near(v@v.T, m*unit, "squared norm recurrence")
            near((c@b+v).T@(c@b+v)-e*b.T@b,
                 (m+2*(c@x)[0, 0])*unit, "observed residual")
    print("Spin:", n, "panels and 64 noncommuting recurrences")

def energy(c, r, z0, z1, z2, z3):
    # Polynomial identity used to eliminate completely unknown phases.
    s = lambda x: abs(x)**2
    e, t, j = s(c), s(r), 2*(r*c.conjugate()).real
    left = s(z3)-(e+j)*s(z2)+(e*j+e*t)*s(z1)-t*e**2*s(z0)
    return left-t*(t-e)*s(z1-c*z0)


def pointer():
    from check_tag_selection import combine, parity
    from check_signed_register import physical

    m = 512
    sh = [(i+1, 1) for i in range(m-1)]+[(0, -1)]
    check(sorted(j for j, _ in sh) == list(range(m)), "full signed permutation")
    for i in range(m):
        s, j = 1, i
        for _ in range(m):
            j, sign = sh[j]
            s *= sign
        check((j, s) == (i, -1), "no fixed vector on the seam")
    steps = paid_clock()[0]

    def follow(state, stages, filters):
        out = state
        for t in stages:
            p, q = filters[t], complement(filters[t])
            data = {}
            for n, x in out.items():
                u, sign = sh[n]
                for a, y in [(u, combine((scale(sign, I), apply(p, x)))), (n, apply(q, x))]:
                    if y:
                        data[a] = combine((I, data.get(a, {})), (I, y))
            out = {n: apply(steps[t], x) for n, x in data.items() if x}
        return out

    for kind in (0, 8):
        gates, _, j1 = physical(kind)
        # The signed 2-cycle in the checked 24 steps is replaced by one
        # signed m-cycle. All data layers, parities and held cuts are repeated.
        check(len(gates) == 24 and j1 == (2 if not kind else 6), "physical reference")
        cuts = cut_data(steps, kind)[3]
        issued = follow({0: ROOT}, range(4), cuts)
        check(set(issued) == {3, 4}, "both old count positions")
        sharp = sharp_inputs(steps)
        check(issued[3] == combine((P, sharp[0])) and issued[4].get(0) == P,
              "same two sharp branches on the old launch")
        for old, x in zip((3, 4), sharp):
            ref = response(steps, cuts, x)
            state = {old: x}
            for k in range(1, 349):
                state = follow(state, [(k+3) % 11], cuts)
                if (k+4) % 11 == 0:
                    check(state.get(old, {}).get(0, Z) == ref[k],
                          "one terminal test of no earlier admission")
                check(old <= min(state) <= max(state) <= old+k < m, "no overflow")
            check(add(*(inner(s, s) for s in state.values())) == I, "all branches retained")
        for t, gate in enumerate(gates):
            if all(len(col) == 1 for col in gate):
                check(all(parity(i % D) == parity(next(iter(c)) % D)
                          for i, c in enumerate(gate)), "permutation parity")
    size = 24*m*D*4
    edges = 576*m
    check((edges, size, 425*size) == (294912, 786432, 334233600), "full heat")
    print("Coherent clock: 24 slots, signed 512-cycle,", edges,
          "edges per Spin,", 425*size, "heat modes")


def factorization(left, seam, active, u, g, s, stage, table):
    # Check the past and the future separately by chronological
    # propagation. The cut at the splitting point occurs exactly once.
    import numpy as np
    from check_unread_cut import mm, near

    d, count = u.shape
    m = len(active)
    tau = (stage-s) % m
    eye = np.eye(d)
    transfers = [(eye if j else seam) for j in range(m)]
    refuse = [mm(eye-active[j], transfers[j]) for j in range(m)]
    go = []
    state = mm(eye-active[s], left)
    for k in range(tau+2*g*m+1):
        if k >= tau and (k-tau) % m == 0:
            go.append(state)
        state = mm(refuse[(s+k+1) % m], state)
    go = np.stack(go, axis=2).reshape(d, -1)

    rows = []
    for i in range(count):
        shift = int(tau >= m-s+i)
        first = m-s+i-tau+shift*m
        check(1 <= first <= m, "next position")
        h = u[:, i:i+1].conj().T
        # Pull back from the receipt, just before P there, to the
        # output of the archive at the splitting point.
        val = mm(h, transfers[i])
        for j in range(first+(2*g-shift-1)*m):
            if j+1 >= first and (j+1-first) % m == 0:
                rows.append(val)
            val = mm(val, refuse[(i-1-j) % m])
    near(mm(np.vstack(rows), go), table, "factorization with separate past and future")


def numeric():
    import numpy as np
    from check_unread_cut import mm, near, projector

    p = (5**.5-1)/2
    a = p**.5
    rng = np.random.default_rng(334271)
    tests = 0
    phases = 0

    def phase_vec(n):
        return np.exp(2j*np.pi*rng.uniform(size=n))

    def hankel(y, g):
        return np.hstack([c[np.add.outer(np.arange(2*g), np.arange(2*g+1))]
                          for c in y])

    def spectrum(v):
        return np.linalg.svd(v, compute_uv=False)

    for g in (2, 3, 4, 5, 8, 12):
        for count in (1, 2, 4):
            d = 2*count*g
            eye = np.eye(d, dtype=complex)
            l, t, y = (eye[:, m:m+count] for m in (0, count, 2*count))
            for trial in range(8):
                # Real or complex rotations of the *first activation*
                # basis on H. The working c basis itself is unchanged.
                mix = rng.normal(size=(count, count))
                if trial % 2:
                    mix = mix+1j*rng.normal(size=(count, count))
                V = np.linalg.qr(mix)[0]
                q = rng.uniform(.2, .8, size=count)
                x = np.full(count, -p)
                y0 = np.full(count, a)
                if trial >= 4:
                    # Orthonormal first-appearance basis obtained by
                    # one reflection. The two probabilities for c are
                    # paired by q -> 1-q. Orientation is not fixed.
                    V = np.eye(count)-2*projector(V[:, :1])
                    q = np.array([.524 if j % 2 == 0 else .476 for j in range(count)])
                    if trial in (5, 7):
                        q = 1-q
                    x, y0 = np.sqrt(q), np.sqrt(1-q)
                b = rng.uniform(p*p, p, size=count)
                h = l*np.sqrt(1-q)+t*np.sqrt(q)
                w = -l*np.sqrt(q)+t*np.sqrt(1-q)
                u = mm(h, V)
                s = count+2
                length = s+3
                # A new direction at 0,...,count-1; hold H, then L.
                active = [projector(u[:, :min(i+1, count)]) for i in range(count+1)]
                active.extend([projector(l)]+[0*eye]*3)
                check(len(active) == length and np.allclose(active[s], 0), "issue position")
                seam = np.roll(eye, 2*count, axis=0)
                # Put t into Y, l into the other part of this next level.
                seam[:, :count], seam[:, count:2*count] = (
                    seam[:, count:2*count].copy(), seam[:, :count].copy())
                # The order of columns on the last level is now t, l.
                seam[:, -2*count:-count] = x*u+y0*w
                seam[:, -count:] = y0*u-x*w
                if trial >= 4:
                    m = mm(*([seam]*g))
                    block = np.hstack([h, w])
                    target = np.block([[V, 0*V], [0*V, np.eye(count)]])
                    near(mm(m, block), mm(block, target), "fixed spectrum in moving bases")
                    near(mm(m, m), eye, "whole clock seam period")
                    grad = rng.normal(size=(2*count, 2*count))+1j*rng.normal(
                        size=(2*count, 2*count))
                    grad -= grad.conj().T
                    for n in (1, 2, 5):
                        check(abs(np.trace(mm(grad, *([target]*n))).real)
                              < 1.e-10, "first heat moments on the shift family")
                near(mm(seam, t), y, "actual extra f direction")
                near(mm(seam.conj().T, seam), eye, "paid data operators")
                # No interference is used between these two old outcomes.
                left = np.hstack([t, l*np.sqrt(1-b)-y*np.sqrt(b)])
                current = left
                data = np.zeros((count, 2*count, 4*g), dtype=complex)
                for k in range(4*g):
                    current = mm(seam, current)
                    for j, cut in enumerate(active):
                        if j < count:
                            data[j, :, k] = mm(u[:, j:j+1].conj().T, current)[0]
                        current = mm(eye-cut, current)
                    if k == 0:
                        c = seam
                        for cut in active:
                            c = mm(eye-cut, c)
                # No loss of dark unitary modes in the archive.
                check(max(abs(np.linalg.eigvals(c))) < 1-1.e-5, "archive resolvent")
                for i in range(count):
                    expected = np.zeros((2*count, 4*g), dtype=complex)
                    rho = y0[i]*(1-q[i])**.5
                    for j in range(4):
                        expected[i, g-1+g*j] = x[i]*rho**j
                        expected[i+count, g-2+g*j] = -x[i]*np.sqrt(b[i])*rho**j
                        expected[i+count, g-1+g*j] = np.sqrt(1-b[i])*(
                            y0[i] if not j else -x[i]**2*np.sqrt(1-q[i])*rho**(j-1))
                    near(data[i], expected, "sharp branch signatures even after nested H")
                    for _ in range(4):
                        # Remove every phase relation between nonzero coefficients.
                        obs = [data[i, k]*phase_vec(4*g) for k in (i, i+count)]
                        v = hankel(obs, g)
                        check(spectrum(v)[-1] > 1.e-10, "rank with unknown phases")
                        phases += 1
                for k in range(length):
                    rows = []
                    for i in range(count):
                        shift = int(i <= k < s)
                        panel = hankel(data[i], g)
                        rows.append(panel[shift:])
                    table = np.vstack(rows)
                    need = d-round(np.trace(active[k]).real)
                    check(table.shape[0] == need and spectrum(table)[-1] > 1.e-7,
                          "actual rank at each paid position")
                    if g <= 3 or count == 1:
                        factorization(left, seam, active, u, g, s, k, table)
                tests += 1

    for _ in range(300):
        c, r, v, w = [i*j for i, j in zip(rng.uniform(.1, .9, size=4), phase_vec(4))]
        z = c*w+r*(w-c*v)
        y0 = c*z+r*(z-c*w)
        check(abs(energy(c, r, v, w, z, y0)) < 1.e-11, "complex energy recurrence")

    g = 8
    # Inactive law with no strict first coefficient gap. Triggering a
    # real probability at arbitrarily late times does not certify rank.
    t0 = np.zeros(4*g)
    f0 = np.zeros_like(t0)
    for j in range(4):
        t0[g-1+g*j] = p**(j+1)
        f0[g-1+g*j] = p**(j+2)
        f0[g-2+g*j] = p**(j+3)
    check(np.linalg.matrix_rank(hankel([t0, f0], g)) == g, "missing first gap")
    print("Clock families", tests, "independent phase assignments", phases,
          "energy checks 300, rank on the no-gap control", g)


if __name__ == "__main__":
    original()
    lower_bounds()
    pointer()
    numeric()
    quaternion()
