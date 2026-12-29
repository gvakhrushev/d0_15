"""DESI DR2 radial data, projection and scale sensitivity with rational certificates."""

import math
from dataclasses import dataclass
from fractions import Fraction as F

from frozen import LEAN, PINS, RC, RD, checked, chi_tail, close, inputs, require

Z = tuple(map(F, ("0.51", "0.706", "0.934", "1.321", "1.484", "2.33")))
RADIUS2 = F(25)
SLOPE = F("1.09")
GAP = F(1, 400)


@dataclass(frozen=True)
class Point:
    z: F
    mean: F
    var: F


def radial_points(means, covariance):
    raw = [line.split() for line in means.splitlines() if line and not line.startswith("#")]
    expected = [(F("0.295"), "DV_over_rs")]
    for z in Z:
        order = ("DH", "DM") if z == Z[-1] else ("DM", "DH")
        expected.extend((z, name + "_over_rs") for name in order)
    require([(F(z), kind) for z, value, kind in raw] == expected, "DESI row types and order")
    values = [F(value) for z, value, kind in raw]
    require(all(x > 0 for x in values), "positive BAO values")
    cov = [list(map(F, line.split())) for line in covariance.splitlines() if line.strip()]
    n = len(expected)
    require(len(cov) == n and all(len(row) == n for row in cov), "full covariance dimension")
    # This release consists of one scalar and six correlated pairs.
    for i, row in enumerate(cov):
        require(row[i] > 0 and all(row[j] == cov[j][i] for j in range(n)), "covariance symmetry/diagonal")
        require(all(not row[j] for j in range(n) if (i+1)//2 != (j+1)//2), "unexpected cross-bin term")
    for i in range(1, n, 2):
        require(cov[i][i]*cov[i+1][i+1] > cov[i][i+1]**2, "positive definite covariance")
    ids = [i for i, (z, kind) in enumerate(expected) if kind == "DH_over_rs"]
    gains = [1 + expected[i][0] for i in ids]
    matrix = [[t*u*cov[i][j] for u, j in zip(gains, ids)] for t, i in zip(gains, ids)]
    require(all(matrix[i][j] == 0 for i in range(6) for j in range(i)), "radial marginal")
    return [Point(t-1, t*values[i], matrix[k][k]) for k, (t, i) in enumerate(zip(gains, ids))]


def constant_fit(points):
    w = sum(1/p.var for p in points)
    c = sum(p.mean/p.var for p in points)/w
    q = sum((p.mean-c)**2/p.var for p in points)
    df = len(points)-1
    return dict(best_fit_C=float(c), sigma_C=math.sqrt(1/w), chi2=float(q), dof=df, p_value=chi_tail(q, df))


def compare_fits(points, reference):
    main = reference["desi_radial_bao_primary"]
    fit = constant_fit(points)
    for key, value in fit.items():
        close(value, main, key)
    require(fit["p_value"] < main["alpha"] == 0.001 and len(main["measurements"]) == 6, "shape test")
    controls = reference["controls"]
    deletions = []
    for p, measurement, omission in zip(points, main["measurements"], controls["leave_one_out"]):
        close(p.z, measurement, "z")
        close(p.mean/(1+p.z), measurement, "DH_over_rd_observed")
        close(math.sqrt(p.var)/float(1+p.z), measurement, "marginal_sigma")
        close(p.mean, measurement, "transformed_one_plus_z_times_DH_over_rd")
        close(p.z, omission, "omitted_z")
        reduced = constant_fit([x for x in points if x != p])
        for key in ("best_fit_C", "chi2", "dof", "p_value"):
            close(reduced[key], omission, key)
        deletions.append(dict(omitted_z=float(p.z), **reduced))
    require(len(deletions) == 6, "leave-one-out coverage")
    g = deletions[-1]
    pull = (float(points[-1].mean)-g["best_fit_C"])/math.hypot(math.sqrt(points[-1].var), g["sigma_C"])
    close(pull, controls["galaxy_calibration_lyalpha_holdout"], "lyalpha_holdout_pull")
    require(g["p_value"] > 0.001 and all(d["p_value"] < 0.001 for d in deletions[:-1]), "holdout decision")
    return dict(joint=fit, leave_one_out=deletions, lyalpha_prediction_pull=pull)


def lean_inputs(p, q):
    # Check the mapping to the existing theorem, without importing an archived computation.
    checked(LEAN, PINS[LEAN])
    X, Y, a, b = p.mean, q.mean, p.var, q.var
    require((p.z, q.z) == (Z[2], Z[-1]) and X == F("1.934")*F("17.64149464")
            and Y == F("3.33")*F("8.631545674846294")
            and a == F("1.934")**2*F("0.0404183878")
            and b == F("3.33")**2*F("0.0102136194"), "DriftBound parameters")
    widths = [RADIUS2*t for t in (a, b, a+b, a+SLOPE**2*b)]
    require(all(w < F(limit) for w, limit in zip(widths, ("3.78", "2.84", "6.62", "7.15"))),
            "outward squared widths")
    require(Y > 0 and Y**2 > widths[1] and Y < F("30.5") and (F("30.5")-Y)**2 > widths[1], "y bounds")
    require(X > SLOPE*Y and (X-SLOPE*Y)**2 > widths[3], "strict ratio")
    floor = (1 - 1/SLOPE)/F("30.5")
    require(floor > GAP, "inverse gap")
    return dict(support_squared=widths, strict_gap_floor=floor)


def coverage():
    half = RADIUS2/2
    numerator = 1+half+half**2/2
    exp_lower = sum(half**k/math.factorial(k) for k in range(33))
    require(numerator/exp_lower < F("0.000342"), "six-dimensional coverage")
    return dict(df=6, Q=25, tail=chi_tail(RADIUS2, 6), upper_tail_bound="0.000342")


def failure_cost(front, last, ratio, gap):
    """Nearest simultaneous failure of 1/y - ratio/x_i > gap, bounded with rationals."""
    y0, b = last.mean, last.var
    maximum = max(p.mean for p in front)
    require(gap >= 0 and ratio >= 1 and 2*gap*maximum < ratio and gap*y0 < 1, "convex domain")
    lo, hi = ratio*y0/(1-gap*y0), maximum
    require(0 < lo < hi, "centre already permits failure")

    def f(s):
        return s/(ratio + gap*s)

    def first(s):
        return sum(max(0, p.mean-s)**2/p.var for p in front)

    def final(s):
        return (f(s)-y0)**2/b

    def derivative_half(s):
        return (sum(min(0, s-p.mean)/p.var for p in front)
                + (f(s)-y0)*ratio/(b*(ratio+gap*s)**2))

    for _ in range(72):
        mid = (lo+hi)/2
        if derivative_half(mid) < 0:
            lo = mid
        else:
            hi = mid
    require(derivative_half(lo) <= 0 <= derivative_half(hi), "minimum bracket")
    # First decreases, final increases. The upper bound is attained at lo.
    return first(hi)+final(lo), first(lo)+final(lo), [min(p.mean, lo) for p in front] + [f(lo)]


def thresholds(front, last, brackets):
    """Prove impossibility on the left and give a witness on the right of each bracket."""
    result = {}
    for key, (lower, upper) in brackets.items():
        def parameters(t):
            if key == "gap":
                return F(1), t
            return t, GAP if key == "scale_for_gap" else F(0)

        lo, hi = F(lower), F(upper)
        require(lo < hi, "threshold order")
        least, _, _ = failure_cost(front, last, *parameters(lo))
        ratio, gap = parameters(hi)
        _, attained, witness = failure_cost(front, last, ratio, gap)
        require(least > RADIUS2 > attained, "straddling Q=25 " + key)
        require(all(x > 0 for x in witness)
                and max(1/witness[-1] - ratio/x for x in witness[:-1]) == gap, "failure witness")
        require(sum((x-p.mean)**2/p.var for x, p in zip(witness, front+[last])) == attained,
                "attained failure cost")
        if key == "scale_for_constant":
            require(max(witness)/min(witness) == ratio, "scale range for a common rate")
        result[key] = dict(interval=[lower, upper], Q_lower_bound_at_left=least,
                           Q_witness_at_right=attained, witness=witness)
    return result


def sharp_limits(points):
    x, y = points[2], points[-1]
    pair = thresholds([x], y, {
        "gap": ("0.00286769385455", "0.00286769385456"),
        "scale_for_gap": ("1.01204719195", "1.01204719196"),
        "scale_for_constant": ("1.09387951533", "1.09387951534"),
    })
    all_six = thresholds(points[:-1], y, {
        "gap": ("0.00289196181442", "0.00289196181443"),
        "scale_for_gap": ("1.01288864239", "1.01288864240"),
        "scale_for_constant": ("1.09504471475", "1.09504471476"),
    })
    # Coincidence with a separate exact support calculation for the linear target.
    ratio_cost = (x.mean-SLOPE*y.mean)**2/(x.var+SLOPE**2*y.var)
    left, right, _ = failure_cost([x], y, SLOPE, F(0))
    require(left <= ratio_cost <= right and F("27.21701724") < ratio_cost < F("27.21701725"),
            "distance to x=1.09 y")
    left, right, _ = failure_cost([x], y, F(1), GAP)
    require(F("32.54662282") < left <= right < F("32.54662283"), "distance to gap failure")
    return dict(pair=pair, all_six=all_six, critical_Q_ratio=ratio_cost,
                critical_Q_gap=["32.54662282", "32.54662283"])


def adverse(p, q):
    report = []
    for x, y, limit, passes in [(F("32.6"), F(30), 30, True), (F("32.4"), F(30), 34, False)]:
        first, second = (x-p.mean)**2/p.var, (y-q.mean)**2/q.var
        require(max(first, second) < RADIUS2 < first+second < limit, "loosened set")
        require(x < SLOPE*y and (1/y-1/x > GAP) == passes, "negative control outcome")
        report.append(dict(x=x, y=y, Q=first+second, gap=1/y-1/x))
    return report


def run(direct_fit):
    manifest, reference = inputs(RC, "d0_rdec_01")
    linked = manifest["direct_drift_verdict"]
    require(linked["local_path"] == RD + "d0_rd_01_verdict.json"
            and linked["sha256"] == PINS[linked["local_path"]], "same direct input")
    shared = reference["direct_drift_cross_block"]
    close(direct_fit["p_shape"], shared, "constant_shape_p_value")
    close(direct_fit["upper_ticks_per_year"], shared, "upper_rho_ticks_per_year_99_9pct")
    source = manifest["desi_dr2_radial_bao"]
    points = radial_points(*(checked(source[k+"_local_path"], source[k+"_sha256"]).decode()
                             for k in ("mean", "covariance")))
    require(all(p.mean**2 > RADIUS2*p.var for p in points), "positive coordinates throughout")
    return dict(points=[vars(p) for p in points], fits=compare_fits(points, reference), coverage=coverage(),
                lean=lean_inputs(points[2], points[-1]), sharp=sharp_limits(points),
                negative_controls=adverse(points[2], points[-1]))
