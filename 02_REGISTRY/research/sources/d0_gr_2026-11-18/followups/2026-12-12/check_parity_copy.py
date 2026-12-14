#!/usr/bin/env python3
"""Move a real parity copy. Check exact history coefficients, signed return and prices."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path

import check_prefix_price as pp
from check_paired import I, check, prior

old = pp.old
N = 44
HEAD = "b9941a4b6dbf52c23ac06d0f610983648a772fb8"
p, w, z = old.ct.p, old.w[0], old.ct.z
a = F(1, 2)


def xor_word(m):
    # The A79 macro leaves its control unchanged and marks that same bit.
    # Bit sets give the XOR on every computational column, not a census.
    gates = [("source", j) for j in range(m)]+[("copy", 0), ("A79", 0)]
    gates += [("source", j) for j in range(m, N)]
    R = T = X = 0
    for op, j in gates:
        if op == "source":
            R ^= 1 << j
        elif op == "copy":
            T ^= R
        else:
            X = R
    check(X == T == 2**m-1 and R == 2**N-1, "true dependencies")
    return Counter(gates)


def prob(n):
    return [(1+p**(3*n))/2, (1-p**(3*n))/2]


def exact_return(m):
    # At zero drive compare the direct contractions of all eight
    # normalized leaves to the closed form, including X=1.
    Fk = prior.native.GOLDEN_FIELD
    a0, p0 = map(Fk.from_sympy, (prior.native.A, prior.native.P))
    one, zero = Fk.one, Fk.zero
    def parity(n):
        x, y = one, zero
        for _ in range(n):
            x, y = p0*x+p0**2*y, p0*y+p0**2*x
        check(x-y == p0**(3*n), "actual parity")
        return (x, y)
    prefix, suffix = parity(m), parity(N-m)
    core = parity(N)[0]
    def turn(vec, k):
        x, y = vec
        s = p0 if k >= 0 else -p0
        for _ in range(abs(k)):
            x, y = a0*x-s*y, s*x+a0*y
        return (x, y)
    basis = [(one, zero), (zero, one)]
    v = (a0, p0)
    # Check that the tag contributes [complete parity=0].
    for i in (0, 1):
        col = turn(basis[i], 1)
        check(a0*col[0]+p0*col[1] == (one if not i else zero), "tag projection")
    gram, mass = zero, zero
    for x, y, b in old.bits:
        fwd = turn(basis[x], -26)[y]
        back = turn(basis[y], 26)[b]
        q = prefix[x]*(fwd*back)**2
        check(q != zero, "support")
        amp = zero
        for t in (0, 1):
            if (t ^ x) == 0:
                amp += prefix[x]*suffix[t]*core*fwd*back*p0**13*a0*v[b]*(p0**3 if y else one)
        check((amp == zero) == (m == N and x == 1), "passive support change")
        gram += amp**2/q
        mass += q
    check(mass == one, "all masses")
    exact = (one+2*p0**(3*N)+p0**(6*(N-m)))/4
    check(sum((prefix[i]*suffix[i]**2 for i in (0, 1)), zero) == exact, "suffix weights")
    check(gram == p0**26*core**2*p0*(one+p0**6)*exact, "full RC3")
    return gram


def intervals(m):
    q = prob(m)
    mismatch = prob(N-m)[1]
    shift = q[0]-w
    H = old.entropy(q)-old.entropy(old.w)
    deltaS, deltaT = -shift-H, -shift-F(3, 2)*H
    h = p**26*w**2*p*(1+p**6)*(1+2*p**(3*N)+p**(6*(N-m)))/4
    h44 = p**26*w**3*p*(1+p**6)
    x = z*(h44-h)/(1-z+z*h)
    gap = 8*I(x.lo/(1+x.lo), x.hi)+I("-1e-68", "1e-68")
    root_gain0 = old.entropy(q)+q[1]*(-1-a*pp.ell(q[0]))
    root_gain1 = old.entropy(q)-q[0]*(-1-a*pp.ell(q[0]))
    check(root_gain0.lo > 0 and root_gain0.hi < 1 and
          root_gain1.lo > 0 and root_gain1.hi < 2, "unit action at X")
    if m == 4:
        pp.band(shift, ".0015528", ".0015529")
        check((deltaS+gap).hi < -F(".00154") and (deltaT+gap).hi < -F(".00153"),
              "strictly cheaper even with Book")
        return dict(mismatch=pp.band(mismatch, ".49999", ".50001"),
                    S=pp.band(deltaS, "-.00154279", "-.00154278"),
                    T=pp.band(deltaT, "-.00153778", "-.00153777"),
                    spectral=pp.band(gap, "1.14618e-12", "1.14620e-12"))
    check(m == 43 and 0 < shift.lo and shift.hi < F("1e-26") and deltaS.hi < 0 and
          (deltaS+gap).lo > F("1e-12"), "one changed XOR, opposite scales")
    return dict(mismatch=pp.band(mismatch, ".38196", ".38197"),
                S=pp.band(deltaS, "-1e-26", "0"),
                spectral=pp.band(gap, "1.08230e-12", "1.08233e-12"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("main_root", type=Path)
    root = parser.parse_args().main_root.resolve()
    check(prior.blob(prior.HERE/"check_prefix_quantum.py") ==
          "08c56190270598ef89639ce1026cea957518ce27", "prefix threshold")
    check(prior.blob(prior.HERE/"check_prefix_price.py") ==
          "c90bba9a3dbe300f0cb6f9b79db5af77aa56270e", "prefix prices")
    check(prior.blob(root/old.ct.old.base.owner.transfer.DIRECT/
                     "round79/writer/SHARP_HISTORY_WRITER_RU.md") ==
          "01b8efc96d68a7b8a3c3fd7baed9b6d6260c66f1", "archive gate")
    check(all(xor_word(i) == xor_word(N) for i in range(N+1)), "same inventory")
    baseline = exact_return(N)
    for m in (4, 43):
        check(exact_return(m) != baseline, "changed overlap")
    print(json.dumps({"input": HEAD, "parity_size": N, "unchanged_passive_return": False,
                      "take_after_four": intervals(4), "take_before_last": intervals(43),
                      "universal_admission": False, "GR_closed": False},
                     indent=2, sort_keys=True))
