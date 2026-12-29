"""Exact controls for NORMAL and ONE_BIT. The two price issuers come from D8."""

import subprocess
import sys
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from pathlib import Path
from types import ModuleType

import mpmath as mp
import sympy as sp

D8_SHA = "adc6a230e4130bbe3d68e541c40464ffe816ed66"
SOURCE = "02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8"


def d8_module(name):
    source = subprocess.check_output(
        ["git", "show", f"{D8_SHA}:{SOURCE}/{name}.py"],
        cwd=Path(__file__).resolve().parent,
    )
    module = ModuleType(name)
    module.__file__ = str(Path(__file__).with_name(name + ".py").resolve())
    sys.modules[name] = module
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module


def normal():
    # x_old = x + 2t, u = 3t+x, R = 1/(1+max(u,0)^2).
    V = sp.eye(4)
    V[1, 0] = 2
    nu = V.T * sp.Matrix([1, 1, 0, 0])
    eta = V.T * sp.diag(1, -1, -1, -1) * V
    z = sp.Symbol("u", positive=True)
    for R in (sp.S.One, 1 / (1 + z**2)):
        g = eta * R**2
        gi = g.inv()
        rho = R**4
        assert g[0, 0].is_negative and gi[0, 0].is_positive
        N = (gi[:, 0] / gi[0, 0]).applyfunc(sp.simplify)
        W = rho * (-g[1:, 1:]).inv()
        assert N == sp.Matrix([1, -2, 0, 0])
        assert (W - sp.eye(3) * R**2).applyfunc(sp.simplify) == sp.zeros(3)
        q = sp.diff(R, z) / R
        F = 2 * (q**2 - sp.diff(q, z)) * nu * nu.T
        assert sp.simplify(sp.trace(gi * F)) == 0
        J = rho * gi * F * N
        assert sp.simplify(J[0] - sp.trace(W * F[1:, 1:])) == 0
        assert sp.simplify((nu.T * J)[0]) == 0
        assert sp.simplify(J[0] - (0 if R == 1 else 4 * R**3)) == 0
        grad = sp.Matrix(sp.symbols("w:4"))
        cross = (gi[0, :] * grad)[0]
        lhs = rho * (cross**2 / gi[0, 0] - (grad.T * gi * grad)[0] / 2)
        rhs = rho * cross**2 / (2 * gi[0, 0]) + (grad[1:, :].T * W * grad[1:, :])[0] / 2
        assert sp.simplify(lhs - rhs) == 0
    # Blindly replacing J by the time-axis current can even reverse its sign.
    mu = V.T * sp.Matrix([1, -1, 0, 0])
    assert (mu.T * eta.inv() * mu)[0] == 0
    assert (eta.inv() * mu * mu.T)[0, 0] == -1
    print(
        "tilted time axis g00=-3R^2, N=(1,-2,0,0), normal flux jump 0 to 4; wrong-axis control -1"
    )


def schedules():
    select = [i for i in range(1, 1601) if i % 7 in (0, 1, 3)]
    offsets = {i: [] for i in range(7)}
    for k, j in enumerate(select, 1):
        a = (k & -k).bit_length() - 1
        if a in offsets:
            offsets[a].append(j)
    gaps = [max(b - a for a, b in zip(v, v[1:])) for v in offsets.values()]
    assert all(z <= 4 * 2 ** (i + 1) for i, z in enumerate(gaps))
    print("last readings, maximum gaps", gaps)
    # Check clipping at fixed precision even when the root log is very large.
    for l in range(1, 8):
        for center in (Q(1, 4097), Q(1, 3), Q(1, 2), Q(4096, 4097)):
            d = 2**l
            approx = max(
                [Q(0)]
                + [
                    Q(k, d)
                    for k in range(1, d)
                    if center + (-1) ** k * Q(1, 32) >= Q(k, d)
                ]
            )
            assert abs(approx - center) <= Q(1, d) + Q(1, 32)
    # Tents between the allowed releases, and the largest invisible return.
    for m in (1, 3, 8, 17):
        k = [Q(min(i, 2 * m * m - i), m) for i in range(2 * m * m + 1)]
        assert k[0] == k[-1] == 0 and max(k) == m
        assert max(abs(b - a) for a, b in zip(k, k[1:])) == Q(1, m)
    print("tent heights 1,3,8,17; endpoint differences 0")


def estimates():
    # Spatial cube [0,1]^3, W^{-1}_{11} = 1+x.
    # first field = x+x^2/2, second field = x+x^2+x^3/3
    # mean gradients in a cell via the two face values
    def energy(n):
        total = Q()
        for i in range(n):
            a, b = Q(i, n), Q(i + 1, n)
            v = (b - a) + (b**2 - a**2) / 2
            w = b - a + (b**2 - a**2) + (b**3 - a**3) / 3
            total += (v * v + w * w) / v
        return total

    # exact energy 3/2 + integral (1+x)^3
    exact = Q(21, 4)
    seq = [energy(2**i) for i in range(9)]
    assert all(a < b < exact for a, b in zip(seq, seq[1:]))
    print("cell energies", *[str(v) for v in seq[:4]], "<", exact)
    # A_rj = defect + transient, the moving diagonal r=j at level j
    # misses all positive peaks. A_{r,j} remains nonincreasing in r.
    for L in (Q(0), Q(3, 8), Q(5, 4)):
        counters = {}
        once = set()
        outputs = []
        for j in range(1, 351):
            kmax = min(6, 1 + j // 12)
            visible = j % 5 == 0
            for p in range(1, kmax * 2**kmax + 1):
                q = Q(p, 2**kmax)
                r = 1 + counters.get(q, 0)
                a = (
                    (L if visible else Q()) + Q(1, 2 ** (r + 1)) - Q(1, j + 1)
                    if r * r <= j
                    else -1
                )
                counters[q] = r - 1 + int(a > q)
            out = Q()
            for k in range(1, kmax + 1):
                for p in range(1, k * 2**k + 1):
                    q = Q(p, 2**k)
                    if counters[q] < k:
                        break
                    if (k, q) not in once:
                        once.add((k, q))
                        out = max(out, q)
            outputs.append(out)
        assert max((q for k, q in once if k == 6), default=Q()) == L
        assert all((6, Q(p, 64)) in once for p in range(1, int(64 * L) + 1))
        print(
            "diagonal -1, intended maximum",
            L,
            "largest k=6 output",
            max((q for k, q in once if k == 6), default=Q()),
        )


def lifted(n, k, basis):
    M = n**6
    unit = 2 * isqrt(n)

    @lru_cache(None)
    def sample(twice, digits):
        with mp.workdps(digits):
            u = mp.mpf(n // 4 + twice) / (2 * n)
            c = mp.mpf(1) / 16
            gamma = mp.sqrt(mp.mpf(3) / 2) * c
            R = 1 / mp.cosh(gamma * u)
            q = -gamma * mp.tanh(gamma * u)

            def value(x):
                return (
                    mp.expj(k * mp.exp(1 - 1 / (8 * x)))
                    if x > 0 and k
                    else mp.mpc(1, 0)
                )

            wave = value(u)
            primitive = c * mp.quad(value, [0, u]) if k else c * u
            row = [0] * 74

            def odd(z):
                return 2 * int(mp.nint((z - 1) / 2)) + 1

            for i in (0, 5, 10, 15):
                row[i] = odd(M * R)
            for label, coord in enumerate((mp.re, mp.im)):
                b = c * coord(wave)
                row[64 + label] = odd(M * mp.exp(coord(primitive)))
                row[66 + 4 * label] = unit * int(mp.nint(4 * b * M / (R * unit)))
                row[67 + 4 * label] = -row[66 + 4 * label]
                for i, js in enumerate(basis):
                    for a in js:
                        z = M * (q + b) / n
                        row[16 + 24 * label + 6 * i + a] = (
                            odd(z) if i < 2 else int(mp.nint(z))
                        )
            return tuple(row)

    def read(x):
        twice = x[0] + x[1]
        row = sample(twice, 55)
        assert row == sample(twice, 75)
        return row

    return read


def prices():
    rec = d8_module("check_record")
    drift = d8_module("check_drift")
    price = d8_module("check_same_price")
    markers = rec.original.late_marker_table()
    for j in (4, 5, 6, 8):
        n = 4**j
        shared = None
        for k in (0, 1, 2, 4):
            read = lifted(n, k, drift.basis)
            rows, slots, _, missed = rec.issued(n, markers, read)
            assert bool(any(missed)) == (j <= 5 and k == 4)
            same = read(rec.zero)[:16]
            active = []
            for a in (0, 1):
                table = price.inspect(n, read, markers, a, central=True)
                assert len(table) == 48 and sum(table.values()) == 0
                active.append(sum(bool(v) for v in table.values()))
            if k == 0:
                shared = (same, rows)
                diff = 0
            else:
                assert same == shared[0]
                diff = sum(
                    v != w
                    for pair, base in zip(rows, shared[1])
                    for v, w in zip(pair, base)
                )
                assert diff > 0
            print(
                "n",
                n,
                "peak",
                k,
                "passed %d/148 | nonzero words" % (148 - sum(map(len, missed))),
                active,
                "sums 0,0 | changed individual prices",
                diff,
                "| max/tolerance %.8f"
                % (max(abs(v) for pair in rows for v in pair) / slots),
            )


if __name__ == "__main__":
    normal()
    schedules()
    estimates()
    prices()
