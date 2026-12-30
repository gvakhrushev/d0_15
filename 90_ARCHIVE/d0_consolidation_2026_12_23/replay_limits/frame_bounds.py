"""Check the three reported frame-row examples and nine alternative runs.

The log only retains three-decimal coordinates.
Here each stored cell must contain a zero of the inner determinant with the
reported all-row singular value rounded to three decimals. The input matrices
are local binary64 samples. The proof uses Arb balls for the displayed
expressions in frame_rows.py. The original log check stays unchanged. NumPy's
candidate vectors and change of basis never determine a pass by themselves.
Requires numpy, scipy, sympy and python-flint, from the Git repository root.
"""

import csv
import hashlib
from itertools import combinations, product
from pathlib import Path
import re
import sys
import tempfile

from flint import arb, arb_mat, ctx
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCES = HERE.parents[2] / "02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/scripts/"
PINS = {
    "frame_rows.py": "078a707c4658e3cbbcfe4064244b0f49b1f5054ec9634cb8a9eb5a8a7a8e7415",
    "finite_loops.py": "9626c31fc8a6b412137c3b2e7e4505d9a3a1c2b2e11bda17c2a25309e96157c2",
    "expected/frame_rows.txt": "441b5e23d34156963c5a167de7321eec4766102fa91341cd7b0cd84d91544056",
}
D = range(4)
N = range(28)
PAIRS = list(combinations(D, 2))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def source(name):
    data = (SOURCES / name).read_bytes()
    require(hashlib.sha256(data).hexdigest() == PINS[name], f"Changed source: {name}")
    return data


def number(x):
    a, b = float(x).as_integer_ratio()
    return arb(a) / b


def ball_matrix(values):
    return arb_mat([[number(x) for x in row] for row in values])


def vector(r, p, q):
    if p == q:
        return {}
    i = 6 * r + PAIRS.index((min(p, q), max(p, q)))
    return {i: 1 if p < q else -1}


def shifted(g, r, p, t):
    return {i: sign * g[m][t] for m in D for i, sign in vector(r, p, m).items()}


def fixed(g):
    # The time-independent block of the 28 by 28 matrix.
    x = arb_mat(28, 28)
    for r, t, m in product(D, repeat=3):
        for a, b, factor in (
            (shifted(g, r, r, m), vector(t, m, t), 1),
            (shifted(g, t, r, m), vector(r, m, t), -1),
        ):
            for i, u in a.items():
                for j, v in b.items():
                    x[i, j] += factor * u * v
    return (x + x.transpose()) / 2


def evaluate(g, x, k, full=True):
    s = [u.sin() for u in k]
    c = [u.cos() for u in k]
    t = [(u / 2).tan() for u in k]
    q = arb_mat(28, 28)
    for r, m in product(D, repeat=2):
        if m == r:
            continue
        for j, u, a, b in [(m, r, t[r], 1), (r, m, t[r], -1)]:
            for i, v in shifted(g, r, u, m).items():
                q[i, 24 + j] += 2 * c[m] * b * v
            for i, v in shifted(g, r, u, r).items():
                q[i, 24 + j] -= a * s[m] * b * v
    inner = x + (q + q.transpose()) / 4
    if not full:
        return inner
    # The remaining 17 rows. R[n,m] is a vector of 28 coefficients.
    cs = [(u / 2).cos() ** 2 for u in k]
    rmap = {}
    for n, m in product(D, repeat=2):
        values = [arb(0) for _ in N]
        for j in D:
            for i, v in vector(j, n, j).items():
                values[i] += s[m] * v
            for i, v in vector(m, n, j).items():
                values[i] -= s[j] * v
        rmap[n, m] = values
    denom = max(range(4), key=lambda j: float(abs(s[j]).mid()))
    power = abs(s[denom])
    require(
        power > arb("1e-9") and all(power > abs(s[j]) for j in D if j != denom), "normalization"
    )
    rows = inner.tolist()
    for n, m in product(D, repeat=2):
        vals = [2 * u for u in rmap[n, m]]
        vals[24 + n] += cs[n] * s[m]
        if m == n:
            for j in D:
                vals[24 + j] -= cs[n] * s[j]
                for i, v in enumerate(rmap[j, j]):
                    vals[i] -= v
        rows.append([v / power for v in vals])
    rows.append([arb(0)] * 24 + [-s[j] * (sum(cs) - cs[j]) / power for j in D])
    return arb_mat(rows)


def determinant_sign(matrix):
    # Precondition at the midpoint. For every matrix in the same box the
    # preconditioned matrix has positive diagonal and strict row dominance.
    # Hence the determinant cannot cross zero on a segment to the midpoint.
    middle = matrix.mid()
    fixed_test = middle.inv().mid() * matrix
    for i in N:
        require(
            fixed_test[i, i] > sum(abs(fixed_test[i, j]) for j in N if i != j),
            ("sign enclosure", i),
        )
    return middle.det()


def enclose(matrix, approx, thousandths):
    # Positive definiteness below the lower edge by strict row dominance
    # after congruence. The upper edge is excluded by one Rayleigh test.
    lo = arb(2 * thousandths - 1) / 2000
    hi = arb(2 * thousandths + 1) / 2000
    gram = matrix.transpose() * matrix
    for i in N:
        gram[i, i] -= lo**2
    pre = ball_matrix(
        np.linalg.inv(np.linalg.cholesky(approx.T @ approx - float(lo) ** 2 * np.eye(28)))
    )
    test = pre * gram * pre.transpose()
    for i in N:
        require(test[i, i] > sum(abs(test[i, j]) for j in N if i != j), ("lower edge", i))
    v = ball_matrix([np.linalg.svd(approx, full_matrices=False)[2][-1]]).transpose()
    q = matrix * v
    require((q.transpose() * q)[0, 0] < hi**2 * (v.transpose() * v)[0, 0], "upper edge")


def printed():
    selected = {}
    for row in source("expected/frame_rows.txt").decode().splitlines():
        m = re.fullmatch(r"\s+([123]) \[([^]]+)\]\s+\S+\s+(\S+)", row)
        if m:
            n = int(m[1])
            require(n not in selected, n)
            selected[n] = (
                [round(float(v) * 1000) for v in m[2].split()],
                round(float(m[3]) * 1000),
            )
    require(sorted(selected) == [1, 2, 3], "published cases")
    return selected


def test(case, rows, metrics):
    i, j = int(case["metric"]), int(case["start"])
    g = np.array([[float.fromhex(case[f"g{a}{b}"]) for b in D] for a in D])
    k = np.array([float.fromhex(case[f"k{a}"]) for a in D])
    approx = rows.full(g, k)
    # Sanity check only. The proof below is for the archived test vector g
    # in frame-points.tsv with a 1e-14 coordinate enclosure.
    require(np.max(abs(metrics[i] - g)) < 1e-12, (i, "generator"))
    # Include both the stored coefficients and the symmetric part.
    exact = [[number(v) + arb(0, "1e-14") for v in row] for row in g]
    require(
        all(exact[a][b].contains(number(g[b, a])) for a, b in product(D, repeat=2)), "transpose"
    )
    steady = fixed(exact)
    center = [number(v) for v in k]
    axis = int(case["axis"])
    require(axis in D and all(abs(v) < arb("2.6") for v in center), "box")
    ds = []
    sides = []
    for delta in [-1, 1]:
        side = list(center)
        side[axis] += delta * arb("1e-10")
        sides.append(side[axis])
        ds.append(determinant_sign(evaluate(exact, steady, side, False)))
    require(ds[0] * ds[1] < 0, (i, j, "opposite signs", ds))
    band = list(center)
    band[axis] += arb(0, "1e-10")
    require(
        sides[0] < sides[1] and all(band[axis].contains(z) for z in sides), "endpoint enclosure"
    )
    require(all(abs(v) < arb("2.6") for v in band), "outside")
    envelope = evaluate(exact, steady, band)
    for row, col in product(range(45), N):
        require(
            (envelope[row, col] + arb(0, "1e-12")).contains(number(approx[row, col])),
            ("pinned formula", i, j, row, col),
        )
    value = int(case["milli_sigma"])
    require(value > 0, "positive lower edge required")
    enclose(envelope, approx, value)
    rounded = [round(1000 * x) for x in k]
    require(all(abs(1000 * x - m) < arb(1) / 2 for x, m in zip(band, rounded)), (i, j, "rounding"))
    return i, j, (rounded, value)


def main():
    ctx.prec = 192
    expected = printed()
    samples_path = HERE / "frame-points.tsv"
    require(
        hashlib.sha256(samples_path.read_bytes()).hexdigest()
        == "4b6725fc77177802b5c426a9770686de54af646603b169a2b0798b7f5c2e4fb7",
        "archived points",
    )
    with samples_path.open(encoding="ascii", newline="") as f:
        samples = list(csv.DictReader(f, delimiter="\t"))
    require(
        [(int(t["metric"]), int(t["start"])) for t in samples]
        == list(product(range(1, 4), range(1, 5))),
        "sample set",
    )
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("finite_loops.py", "frame_rows.py"):
            (Path(tmp) / f).write_bytes(source(f))
        sys.path.insert(0, tmp)
        try:
            import frame_rows as rows

            for module in ("frame_rows", "finite_loops"):
                require(
                    Path(sys.modules[module].__file__).resolve().parent == Path(tmp).resolve(),
                    module,
                )
        finally:
            sys.path.pop(0)

        gen = np.random.default_rng(4)
        for _ in range(3):
            gen.normal(size=(4, 4))
            gen.uniform(-2.5, 2.5, 4)
            gen.normal(size=28)
        metrics = {}
        for i in range(1, 4):
            metrics[i] = rows.metric(0.5 * gen.normal(size=16), [1, -1, -1, -1])
            for _ in range(4):
                gen.normal(size=4)
        hits = {}
        values = {}
        for case in samples:
            i, j, obs = test(case, rows, metrics)
            print(
                "metric",
                i,
                "start",
                j,
                "inner sign change, all-row least singular value rounded",
                obs[1] / 1000,
            )
            values[i, j] = obs[1]
            if obs == expected[i]:
                require(i not in hits, i)
                hits[i] = j
        require(hits == {1: 3, 2: 4, 3: 3}, hits)
        require((values[2, 3], values[2, 4]) == (290, 357), "second metric")
        print("Stored cells covered", hits, "Original log comparison unchanged.")


if __name__ == "__main__":
    main()
