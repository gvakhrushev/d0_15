"""Reconstruct the measurement-level direct sample, then test both D0-RD-01 legs."""

import csv
import io
import math
import re
import tarfile
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from fractions import Fraction as F
from statistics import NormalDist

from frozen import RD, checked, chi_tail, close, inputs, require

C = 299792458
PHI = (1 + math.sqrt(5)) / 2
YEAR = F("365.25")
ALPHA = 0.001
Q999 = NormalDist().inv_cdf(1 - ALPHA)
HEADER = ("group,object,z,baseline_days,dotz_per_year,sigma_dotz_per_year,"
          "dv_mps_per_year,sigma_dv_mps_per_year,role,source").split(",")


@dataclass(frozen=True)
class Rate:
    group: str
    name: str
    z: F
    days: F
    dz: F
    sz: F
    dv: F
    sv: F
    role: str
    source: str


def source_text(source, member):
    data = checked(source["local_path"], source["sha256"])
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        item, = [m for m in archive if m.name == member and m.isfile()]
        return archive.extractfile(item).read().decode()


def columns(line):
    return [s.strip() for s in line.split("&")]


def value_error(text):
    plain = text.replace("$", "").replace(r"\times10^{", "e").replace("}", "").removesuffix(r"\\").strip()
    match = re.fullmatch(r"([+-]?\d+\.\d)\((\d+\.\d)\)(e-\d+)?", plain)
    require(match, "GBT number " + text)
    value, error, exponent = match.groups()
    scale = F("1" + (exponent or ""))
    return F(value) * scale, F(error) * scale, scale / 20


def units(row, half_z, half_v):
    # Compare rounding intervals for the two printed rates and their errors.
    require(row.sv > 0 and row.sz > 0 and row.days > 0 and row.z >= 0, "measurement domain")
    gain = C / (1 + row.z)
    for z, v in ((row.dz, row.dv), (row.sz, row.sv)):
        require(z * v > 0 and abs(gain*z - v) <= gain*half_z + half_v, "units or sign " + row.name)


def darling(text):
    rows = []
    for line in text.splitlines():
        if not line.startswith(r"{\bf ") or "&" not in line:
            continue
        label, z, lines, epochs, _, days, zdot, vdot = columns(line)
        name = label[5:-1].replace("$-$", "-").replace(" ", "_")
        if name == "0738+313_B":
            require((lines, epochs) == ("1", "2"), "two-epoch single component")
        dz, sz, half_z = value_error(zdot)
        dv, sv, half_v = value_error(vdot)
        row = Rate("GBT_HI", name, F(z.split("(")[0]), F(days), dz, sz, dv, sv,
                   "primary", "arXiv:1211.4585 Table 1")
        units(row, half_z, half_v)
        rows.append(row)
    require(len(rows) == len({r.name for r in rows}) == 10, "ten GBT absorbers")
    return rows


def dates(text):
    labels = [str(k) + chr(65+i) for k, n in enumerate((5, 8, 10), 1) for i in range(n)]
    observations, utc, mismatch = {}, {}, []
    for line in text.splitlines():
        fields = columns(line)
        if len(fields) != 10 or not re.fullmatch(r"[123][A-Z]", fields[2]):
            continue
        name, day, mjd = fields[2], date.fromisoformat(fields[3].split()[0]), F(fields[4])
        sn = F(fields[9].split()[0])
        require(name not in observations and sn > 0, "exposure " + name)
        observations[name] = (mjd, sn)
        # Diagnostic reading of the anomalous separator in the printed 1E start.
        stamp = datetime.fromisoformat(fields[3].replace("00:54.53", "00:54:53"))
        utc[name] = F((stamp-datetime(1858, 11, 17)) // timedelta(seconds=1), 86400)
        if day != date(1858, 11, 17) + timedelta(days=int(mjd)):
            mismatch.append(name)
    require(list(observations) == labels, "exposure set")
    require(mismatch == ["1D", "1E"], "unexpected MJD/calendar discrepancy")
    starts = [mjd for mjd, sn in observations.values()]
    require((min(starts), max(starts)) == (starts[0], starts[-1]), "endpoints")
    require(r"$509 - 603~\nm$" in text and 509*F(8, 5) > 603, "forest window after a phi step")
    require("weighting the observation dates of the individual exposures by their S/N" in text,
            "exposure weights")
    epochs, calendar = [], []
    for k in ("1", "2", "3"):
        batch = [obs for label, obs in observations.items() if label.startswith(k)]
        weight = sum(w for t, w in batch)
        epochs.append(sum(t*w for t, w in batch) / weight)
        calendar.append(sum(utc[n]*w for n, (t, w) in observations.items() if n.startswith(k)) / weight)
    quoted = re.findall(r"\\Delta t_([23])=\s*([\d.]+) ~\{\\rm yr\}", text)
    require(quoted == [("2", "0.87"), ("3", "1.96")], "reported epochs")
    utc_years = [(e-calendar[0])/YEAR for e in calendar[1:]]
    require([round(v, 2) for v in utc_years] == [F(v) for k, v in quoted], "UTC epoch check")
    return dict(days_1A_3J=starts[-1] - starts[0], calendar_mismatch=mismatch,
                utc_days=utc["3J"]-utc["1A"], utc_years=utc_years,
                printed_sn_years=[(e - epochs[0]) / YEAR for e in epochs[1:]],
                quoted_years=[F(v) for k, v in quoted])


def espresso(text, csv_days):
    text = "\n".join(line.split("%", 1)[0] for line in text.splitlines())
    timing = dates(text)
    timing["csv_days"] = csv_days
    timing["csv_minus_table_seconds"] = 86400 * (csv_days - timing["days_1A_3J"])
    require(timing["csv_minus_table_seconds"] == F("0.014688"), "CSV exposure duration")
    z, = re.findall(r"\\dot\{v\}_\{\\Lambda \\rm CDM\}\(z=([\d.]+)\)", text)
    require(F(z) == F("3.57") and "J052915.80-435152.0 (SB2" in text, "forest redshift")
    rows = []
    for section, suffix, role, source in [
        ("Pixel-by-pixel method", "pixel", "primary", "Sections 2 and 4.2"),
        ("Model likelihood correlation", "likelihood", "correlated_control", "Section 4.3"),
    ]:
        _, content = text.split(r"\subsection{" + section + "}")
        block = content.split(r"\subsection{")[0].replace(" ", "")
        (dv, sv), = re.findall(r"\\dot\{v\}=(-?[\d.]+)\\pm([\d.]+)~\\msyr", block)
        (dz, sz), = re.findall(r"\\dot\{z\}=\\left\((-?[\d.]+)\\pm([\d.]+)\\right\)"
                               r"\\times10\^\{-8\}", block)
        row = Rate("ESPRESSO_LYA", "SB2_" + suffix, F(z), csv_days, F(dz)*F("1e-8"),
                   F(sz)*F("1e-8"), F(dv), F(sv), role, "arXiv:2603.02318 " + source)
        units(row, F("5e-11"), F("0.005"))
        rows.append(row)
    return rows, timing


def reconcile(data, low_text, high_text):
    header, *records = csv.reader(io.StringIO(data), strict=True)
    require(header == HEADER and len(records) == 12 and all(len(r) == 10 for r in records),
            "direct CSV layout")
    actual = [Rate(*r[:2], *map(F, r[2:8]), *r[8:]) for r in records]
    low = darling(low_text)
    high, timing = espresso(high_text, actual[-2].days)
    for got, expected in zip(actual, low + high):
        require(got == expected, "transcription " + expected.name)
    return low, high, timing


def one_jump(row, years):
    envelope = (abs(row.dz) + 5*row.sz) * years
    ratio = envelope / (1 + row.z)
    require(ratio > 0 and ratio*(1 + ratio) < 1, "one tick vs envelope " + row.name)
    return (PHI - 1) / float(ratio)


def discrete(low, high, timing, ref):
    csv_sample = low + high[:1]
    gbt = {r.name: one_jump(r, r.days / YEAR) for r in low}
    require([r["object"] for r in ref["rows"]] == [r.name for r in csv_sample], "registered rows")
    for row, published in zip(csv_sample, ref["rows"]):
        close(one_jump(row, row.days / YEAR), published, "separation_factor")
    minimum = min(gbt, key=gbt.get)
    close(gbt[minimum], ref, "minimum_separation_factor")
    lengths = dict(csv=timing["csv_days"] / YEAR, first_last=timing["days_1A_3J"] / YEAR,
                   epochs=timing["quoted_years"][-1], printed_sn=timing["printed_sn_years"][-1],
                   utc=timing["utc_days"]/YEAR, utc_epochs=timing["utc_years"][-1])
    tests = {r.name: {label: one_jump(r, years) for label, years in lengths.items()} for r in high}
    require(all(min(values.values()) > gbt[minimum] for values in tests.values()), "binding row")
    return dict(binding=minimum, minimum=gbt[minimum], low=gbt, high=tests)


def response_control(low, high, timing):
    # If labelled z lies between first and last usable redshifts, a complete
    # phi step has amplitude >= (1-1/phi)*(1+z) > (3/8)*(1+z).
    margin = []
    for r in low + high:
        years = (r.days if r in low else max(timing["csv_days"], timing["utc_days"])) / YEAR
        envelope = (abs(r.dz) + 5*r.sz)*years
        margin.append(F(3, 8)*(1+r.z)/envelope)
    require(min(margin) > 30000, "conservative single-step margin")
    # Three times (0,1/2,1), errors represented by weights (eps,1,1).
    # A jump just after the first time is weakly visible to the fitted slope.
    eps = F("1e-8")
    response = 6*eps/(1+5*eps)
    row, = [r for r in low if r.name == "B0218+357"]
    envelope = (abs(row.dz) + 5*row.sz)*row.days/YEAR
    require(response*(1+row.z) < envelope, "small slope despite a full step")
    return dict(conservative_margin=min(margin), three_epoch_response=response)


def tails(z):
    return dict(z=z, p_exclude=math.erfc(-z/math.sqrt(2)) / 2, p_positive=math.erfc(z/math.sqrt(2)) / 2)


def sensitivity(mean, sigma):
    upper = float(mean) + Q999*sigma
    rate = upper / (C*math.log(PHI))
    return dict(A=float(mean), sigma=sigma, **tails(float(mean)/sigma), upper_A=upper,
                upper_ticks_per_year=rate if rate >= 0 else None,
                lower_years_per_tick=1/rate if rate > 0 else None)


def fit(rows):
    require(len({r.name for r in rows}) == len(rows) and sum(r.group == "ESPRESSO_LYA" for r in rows) <= 1,
            "dependent repeats")
    weight = sum(1/r.sv**2 for r in rows)
    numerator = sum(r.dv/r.sv**2 for r in rows)
    mean = numerator / weight
    chi2 = sum(((r.dv - mean)/r.sv)**2 for r in rows)
    df = len(rows) - 1
    return dict(**sensitivity(mean, math.sqrt(1/weight)), chi2=float(chi2), df=df, p_shape=chi_tail(chi2, df))


def rounding(rows):
    # All printed v and sigma values vary independently by half a unit in the last place.
    nlo = nhi = wlo = whi = F(0)
    for r in rows:
        h = F("0.05") if r.group == "GBT_HI" else F("0.005")
        require(r.sv > h, "positive lower error")
        values = [(r.dv + u)/(r.sv + v)**2 for u in (-h, h) for v in (-h, h)]
        nlo += min(values)
        nhi += max(values)
        wlo += 1/(r.sv + h)**2
        whi += 1/(r.sv - h)**2
    require(nhi < 0, "negative numerator throughout")
    return float(nlo)/math.sqrt(wlo), float(nhi)/math.sqrt(whi)


def compare_direct(g, residual, pull, f, ref):
    for key, value in {
        "gbt_only_A_mps_per_year": g["A"], "gbt_only_sigma_A_mps_per_year": g["sigma"],
        "gbt_only_chi2": g["chi2"], "gbt_only_dof": g["df"], "gbt_only_p_value": g["p_shape"],
        "espresso_holdout_prediction_residual_mps_per_year": residual, "espresso_holdout_pull": pull,
        "joint_unrestricted_A_mps_per_year": f["A"], "joint_sigma_A_mps_per_year": f["sigma"],
        "joint_z_score": f["z"], "constant_shape_chi2": f["chi2"], "constant_shape_dof": f["df"],
        "constant_shape_p_value": f["p_shape"], "positive_detection_p_value": f["p_positive"],
        "nonnegative_family_exclusion_p_value": f["p_exclude"], "upper_A_mps_per_year": f["upper_A"],
        "upper_rho_ticks_per_year": f["upper_ticks_per_year"],
        "lower_time_per_phi_tick_years": f["lower_years_per_tick"],
    }.items():
        close(value, ref, key)


def continuous(low, high, ref):
    pixel, alternate = high
    calibration = fit(low)
    residual = float(pixel.dv) - calibration["A"]
    pull = residual / math.hypot(calibration["sigma"], float(pixel.sv))
    primary = low + [pixel]
    joint = fit(primary)
    compare_direct(calibration, residual, pull, joint, ref)
    ranges = {r.name: rounding(low + [r]) for r in high}
    require(all(-Q999 < left < right < 0 for left, right in ranges.values()), "rounding bound")
    deletions = {r.name: fit([s for s in primary if s != r]) for r in primary}
    require(all(min(f["p_exclude"], f["p_positive"]) > ALPHA for f in deletions.values()), "deletions")
    return dict(gbt=calibration, holdout_pull=pull, joint=joint, alternate=fit(low + [alternate]),
                weight_share={r.name: (joint["sigma"]/float(r.sv))**2 for r in primary},
                leave_one_out=deletions, rounding_z=ranges)


def pair_control(rows, corr):
    """Hypothetical GBT A/B correlation. Keep the fixed statistic separate from a GLS refit."""
    a, b, *others = rows
    require((a.name, b.name) == ("0738+313_A", "0738+313_B") and abs(corr) < 1, "A/B block")
    w = sum(1/r.sv**2 for r in rows)
    n = sum(r.dv/r.sv**2 for r in rows)
    fixed = sensitivity(n/w, math.sqrt(w + 2*corr/(a.sv*b.sv))/float(w))
    p, q = 1/a.sv, 1/b.sv
    wp = p*(p - corr*q)/(1 - corr**2)
    wq = q*(q - corr*p)/(1 - corr**2)
    total = wp + wq + sum(1/r.sv**2 for r in others)
    mean = (wp*a.dv + wq*b.dv + sum(r.dv/r.sv**2 for r in others))/total
    u, v = p*(a.dv - mean), q*(b.dv - mean)
    chi2 = (u*u - 2*corr*u*v + v*v)/(1 - corr**2) + sum(((r.dv - mean)/r.sv)**2 for r in others)
    gls = sensitivity(mean, math.sqrt(1/total))
    return dict(fixed=fixed, gls=gls, gls_weight_B=float(wq/total), gls_chi2=float(chi2))


def covariance_controls(low, high):
    primary = low + high[:1]
    tests = {r: pair_control(primary, F(r)) for r in ("-0.8", "0", "0.5")}
    require(tests["-0.8"]["fixed"]["p_exclude"] < ALPHA
            < tests["0.5"]["fixed"]["p_exclude"]
            and tests["0.5"]["gls"]["p_exclude"] < ALPHA
            and tests["0.5"]["gls_weight_B"] < 0, "correlation controls")
    # Worst variance of the registered weights over all GBT correlations, with independent SB2.
    w = sum(1/r.sv**2 for r in primary)
    worst_var = (sum(1/r.sv for r in low)**2 + 1/high[0].sv**2)/w**2
    worst = sensitivity(fit(primary)["A"], math.sqrt(worst_var))
    # Minimax unbiased linear estimate for that covariance class, selected by errors only.
    best = min(low, key=lambda r: r.sv)
    require(all(best.sv + F("0.10") < r.sv for r in low if r != best), "unique smallest GBT error")
    robust = {r.name: fit([best, r]) for r in high}
    intervals = {r.name: rounding([best, r]) for r in high}
    require(all(hi < -Q999 for lo, hi in intervals.values()), "exploratory minimax sensitivity")
    # Also stress the independence assumption with the two chosen weights held fixed.
    sb = high[0].sv
    total = 1/best.sv**2 + 1/sb**2
    variance = (total + 2*F("0.13")/(best.sv*sb))/total**2
    cross = sensitivity(robust[high[0].name]["A"], math.sqrt(variance))
    require(cross["p_exclude"] > ALPHA, "instrument independence matters")
    return dict(hypothetical_pair=tests, fixed_worst_case=worst, minimax_gbt=best.name,
                fixed_pair_at_cross_correlation_013=cross,
                exploratory_minimax=robust, minimax_rounding_z=intervals)


def run():
    manifest, reference = inputs(RD, "d0_rd_01")
    csv_data = checked(manifest["data_local_path"], manifest["data_sha256"]).decode()
    source1, source2 = manifest["sources"]
    low, high, timing = reconcile(csv_data, source_text(source1, "ms-emulapj.tex"),
                                  source_text(source2, "ESPRESSO_DRIFT_3.tex"))
    return dict(timing=timing, discrete=discrete(low, high, timing, reference["leg_a_literal_discrete_tick"]),
                response=response_control(low, high, timing),
                registered=continuous(low, high, reference["leg_b_continuous_si_bridge"]),
                exploratory=covariance_controls(low, high))
