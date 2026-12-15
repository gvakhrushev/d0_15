"""JU24. Independent, retained address and mask blocks on the ideal JU13 law.

Check the joint experiment before conditioning on any success. Only the
reversible Boolean target is specified here, with no new access by the
reader, no JU14 accuracy transfer and no claim of a physical price.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb

from check_compact_julia import K, ONE, ZERO, load, require


p = K(0, 1)
raw = p**2
n = 22
names = 4*80
d = F(1, 64)
b = 29-75*raw
w = n*p**30*(7+6*p+p**2)
idle = ONE-names*w
step = 2*d*w


def selectors():
    # Partition the first full cyclic orbits in combinations() order.
    # Both selectors use this same table on disjoint sets of 22 bits.
    taken = set()
    on = [ZERO]*names
    pinned = [[ZERO, ZERO] for _ in range(names)]
    for k, count in ((8, 7), (9, 6), (10, 1)):
        needed = names*count
        short = comb(11, k//2) if k % 2 == 0 else 0
        require(comb(n, k)-short >= n*needed, "enough free orbits")
        assigned = 0
        for subset in combinations(range(n), k):
            x = sum(1 << j for j in subset)
            if x in taken:
                continue
            orbit = {((x << i) | (x >> (n-i))) & ((1 << n)-1) for i in range(n)}
            if len(orbit) != n:
                continue
            require(orbit.isdisjoint(taken), "distinct words")
            taken.update(orbit)
            # Every bit sees k ones on these n cyclic shifts.
            require(all(sum((y >> j) & 1 for y in orbit) == k for j in range(n)),
                    "per-bit incidence")
            label = assigned//count
            on[label] += n*p**(n+k)
            pinned[label][0] += (n-k)*p**(n+k-1)
            pinned[label][1] += k*p**(n+k-2)
            assigned += 1
            if assigned == needed:
                break
        require(assigned == needed, "actual orbits")
    require(len(taken) == n*14*names and set(on) == {w} and
            all(z == [w, w] for z in pinned), "all single-bit conditionals")
    require(ONE-sum(on, ZERO) == idle and idle.sign() > 0, "unused words retained")
    # The first nominal label need not survive fixing TWO raw bits.
    both = sum((p**(n+k-4)*c*k*(k-1) for k, c in ((8, 7), (9, 6), (10, 1))), ZERO)
    require(both != (n-1)*w, "pair-averaged conditional differs")


def masks():
    # Four disjoint JT7 blocks. Check every one-bit pin, and a bad pair.
    def prob(pins):
        return sum((p**(6+sum(row)-sum(1+i for i in pins.values()))
                    for row in product((0, 1), repeat=6)
                    if sum(row) in (2, 5, 6) and all(row[i] == v for i, v in pins.items())),
                   ZERO)
    require(prob({}) == b and all(prob({i: v}) == b for i in range(6) for v in (0, 1)),
            "JT7 diagonal conditionals")
    require(prob({0: 1, 1: 1}) != b, "two-bit mask control")
    table = load("round12/TEN_SIGN_REPORT_PALETTE.json")
    coeff = load("round12/SELECTOR_COMPILATION.json")["original_report_coefficients"]["-1"]
    cf, cq = (K(*coeff[j]) for j in ("1,0", "0,1"))
    scale = 4*b**2*(ONE-b)**2
    for s, t, run in product((0, 1), repeat=3):
        chi, leak = ZERO, ZERO
        for row in product((0, 1), repeat=4):
            a, ap, h, hp = row
            weight = b**sum(row)*(ONE-b)**(4-sum(row))
            j = 1023 ^ (1-s) ^ ((1-t) << 2) ^ (15*a) ^ (10*h)
            require(table["palette_keys"][j] == [-1, j], "actual A12 orientation")
            beta = K(*table["partitions"][j]["weights"][0])
            # LR = 0 on failure. No reader access to a, h or selector labels.
            toggle = (a ^ ap)*(h ^ hp)*(1-2*a)*beta
            chi += weight*(a+run*toggle)
            leak += weight*(a+run*toggle*(1-a))
        require(chi == b+run*scale*(cf*(2*s-1)+cq*(2*t-1)), "A12 all outcomes")
        if run:
            require(leak != chi, "mask-dependent readiness breaks the law")
    return cf, cq, scale


def response():
    # A single group, one SAM coordinate. Test a basis of arbitrary
    # (center I, even term B_C, slope D_j I) for both signs. The center
    # occurs just once globally. The terms linear in directions add over
    # all coordinates by JU17. No factorization within SAM is needed.
    def one(x, r, center, even, slope, shared=False):
        value, mark = idle*center, ZERO
        for sam, fresh in product((0, 1), repeat=2):
            weight = (x if sam else ONE-x)*(r if fresh else ONE-r)
            for i, direction in enumerate((2*sam-1, 1-2*fresh, 1, -1)):
                field = even+d*direction*slope
                for allow, mass in ((1, idle), (0, ONE-idle)):
                    # When sharing the selector the active case always fails.
                    value += weight*w*mass*allow*(not shared)*(1 if i < 2 else -1)*field
                    mark += weight*w*mass*d*direction
        return value, mark

    for center, even, slope in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        for x in (ZERO, ONE, raw):
            samples = [one(x, r, center, even, slope) for r in (ZERO, ONE, raw)]
            for r, (val, mark) in zip((ZERO, ONE, raw), samples):
                require(mark == step*(x-r) and val == idle*(center+mark*slope),
                        "second independent selector gates only the active response")
            # The two endpoints give the exact derivative in Pr(r=1).
            dv = samples[1][0]-samples[0][0]
            dz = samples[1][1]-samples[0][1]
            require(dz == -step and dv == idle*dz*slope, "zero r-row at fixed mark")
    val, mark = one(ONE, raw, 0, 0, 1, shared=True)
    require(val == ZERO and (idle*mark).sign() > 0, "shared selector loses slope")


def gain(cf, cq, scale):
    # n=32 via repeated angle doubling. Bound every sign pair and any
    # common READY probability, including zero, before contracting JU17.
    kappa = raw
    for _ in range(5):
        kappa = 4*kappa*(ONE-kappa)
    base = raw+p**3*kappa*b
    span = p**3*kappa*scale*(cf.absolute()+cq.absolute())
    require((base-span-F(39, 100)).sign() > 0 and (F(44, 100)-base-span).sign() > 0,
            "whole output band")
    tau = F(1833540453013061829267, 2361183241434822606848)
    ready = (1-(1-tau)**7)**2*(ONE-(ONE-2*p**3)**28)**1788
    g = p**3*kappa*scale*ready*cf*F(1, 2**55)
    require(cf.sign() > 0 and cq.sign() < 0 and g.sign() > 0, "oriented gain")

    def check(label, value, lo, hi):
        require((value-F(lo)).sign() > 0 and (F(hi)-value).sign() > 0, label)
        print(label, "in", lo, hi)

    check("JU13 READY", ready, ".999913940327", ".999913940329")
    check("q_base", base, ".41418024883008", ".41418024883009")
    check("g", g, "1.5829589855065e-28", "1.5829589855066e-28")
    check("a*g", idle*g, "1.5165309643480e-28", "1.5165309643481e-28")
    check("a*g*s", idle*g*step, "6.2148833039397e-34", "6.2148833039399e-34")


if __name__ == "__main__":
    selectors()
    response()
    gain(*masks())
