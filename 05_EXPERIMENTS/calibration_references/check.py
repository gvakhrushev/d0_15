"""Pinned numerical references for §07.7, α⁻¹ and the three PMNS entries.

Offline, standard library only. Decimal outputs in JSON are strings.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal as D, localcontext, InvalidOperation
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CERTS = ROOT / "04_CERTIFICATES"
AUDIT = ROOT / "02_REGISTRY/audit_2026_12_29/inputs/controls.json"
SOURCE_HASHES = {
    HERE / "codata.csv": "d9bbf393441ce19887a7146ab858c693f02f97256731f95876d70aa5ea35ea63",
    HERE / "nufit.csv": "a8cd3c7721bab74b9e5e5218f7d360afce2801cf750ea92e356bb209aab8edae",
    HERE / "juno.csv": "4921917e10d11012d8e7783da616af0a786e29bccd72056aeeb74ab9ac9b5f77",
    AUDIT: "95b6e965d178cfac4ee547980ec0a7b265da4776585205fb063215777624ccb9",
    CERTS / "vp_phi99_depth_forcing.py": "03400d5b2c05a93df81b16b733e64416074e7f7e3b79d4963942af68ccfa5ddb",
    CERTS / "vp_single_section_gravity_completion.py": "df7f243494d306e5f311e8955440b57ab7127d4f9221ef74737e975b364d0cbe",
    CERTS / "vp_seam_holonomy_alpha.py": "384a13eb7cabb446b51d5fc7901e5783c4a6de92219adcae0e9eb4c97accb764",
    CERTS / "vp_alpha_measurement_limit.py": "ebee4718a0cd385acf20ed0234e3833d50c5a1be2673c978efcd0ed3a0e290d5",
    CERTS / "vp_pmns_delta0_nufit.py": "d9ad3887dea66582ef0813224e3f70f7979e752471d63531eaaffa74ceddf654",
}
CENTRE, REACH = D("137.035999151"), D("0.000000093")
UNITS = dict(h="J Hz^-1", c="m s^-1", me="kg", G="m^3 kg^-1 s^-2",
             alpha="1", inverse_alpha="1")
CUTS = {"2018": "2019-05-20", "2022": "2024-05-20"}
RELEASES = {"6.0": ("2024-09", "IC19_without_SK"), "6.1": ("2025-11", "IC23_without_SK")}
ANGLES = ("s12", "s13", "s23")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def pinned(path, digest):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, f"SHA-256 mismatch: {path}")
    return raw.decode("utf-8")


def table(name):
    path = HERE / name
    return list(csv.DictReader(io.StringIO(pinned(path, SOURCE_HASHES[path]))))


def number(x):
    try:
        value = D(x)
    except (ValueError, TypeError, InvalidOperation) as exc:
        raise ValueError(f"invalid decimal {x!r}") from exc
    require(value.is_finite(), f"nonfinite decimal {x!r}")
    return value


def codata(rows):
    data = {key: {} for key in CUTS}
    for row in rows:
        ed, k = row["edition"], row["quantity"]
        require(ed in data and row["available"] == CUTS[ed], "edition/date mismatch")
        require(k in UNITS and row["unit"] == UNITS[k], f"incorrect unit for {k}")
        require(k not in data[ed], "duplicate quantity")
        x = number(row["value"])
        raw = row["standard_uncertainty"]
        require((raw == "exact") == (k in ("h", "c")), "exactness changed")
        u = None if raw == "exact" else number(raw)
        require(x > 0 and (u is None or 0 < u < x), "invalid reference")
        data[ed][k] = (x, u)

    for ed, values in data.items():
        require(set(values) == set(UNITS), "incomplete edition")
        require(values["h"][0] == D("6.62607015e-34") and values["c"][0] == 299792458,
                "SI definition mismatch")
        require(D("9e-31") < values["me"][0] < D("1e-30") and
                D("6e-11") < values["G"][0] < D("7e-11"), "mass or gravity scale")
        a, b = values["alpha"][0], values["inverse_alpha"][0]
        require(a < 1 < b and abs(a*b-1) < D("2e-11"), "inverse or rounding mismatch")
    return data


def atan_inverse(q):
    x = D(1)/q
    term, result = x, x
    for n in range(1, 80):
        term *= -x*x
        result += term/(2*n+1)
    return result


def sine(x):
    term, result = x, x
    for n in range(1, 55):
        term *= -x*x/((2*n)*(2*n+1))
        result += term
    return result


def constants():
    phi = (D(5).sqrt()+1)/2
    delta = 1/(2*phi**3)
    pi = 16*atan_inverse(5) - 4*atan_inverse(239)
    depth = 8*phi**99*(1+delta/13)
    # Algebraic reduction of 359φ⁻² − φ⁻⁵ bypasses the original power expression.
    inv = 726-364*phi + (1+phi.ln()*sine(D(12)/5))/phi**17
    s = dict(s12=D(1)/3-2*delta**2, s13=1/(4*phi**5), s23=(1+delta)/2)
    return pi, depth, inv, s


def deviation(value, ref):
    x, u = ref
    require(value.is_finite() and x.is_finite() and u is not None and
            u.is_finite() and x > u > 0, "need a measured nonzero reference")
    return dict(value=value, reference=x, standard_uncertainty=u,
                relative=value/x-1, percent=100*(value/x-1), reference_units=(value-x)/u)


def gravity(values, pi, depth):
    h, c, me = (values[k][0] for k in ("h", "c", "me"))
    u = values["me"][1]

    def calculate(m):
        return 2*pi*h*c/(38*m*depth)**2

    result = deviation(calculate(me), values["G"])
    result.update(ell0=h/(38*me*c), ell_planck=h/(38*me*c*depth), depth=depth,
                  electron_only_range=[calculate(me+u), calculate(me-u)])
    return result


def reaches(x, center=CENTRE, reach=REACH):
    # Integer comparison of finite decimals even for an input very close to a boundary.
    require(all(d.is_finite() for d in (x, center, reach)) and reach > 0, "invalid band")
    return abs(Fraction(x)-Fraction(center)) < Fraction(reach)


def future(raw):
    x = number(raw)
    require(x > 1, "supply inverse alpha, not alpha")
    # First reject clearly outside values without constructing enormous powers of ten.
    return D(137) < x < D(138) and reaches(x)


def historical(data, inv):
    x, y = (data[ed]["inverse_alpha"][0] for ed in CUTS)
    require(x < inv < y and y-x == REACH and round(inv, 9) == CENTRE, "bracket changed")
    for a in (CENTRE, (x+y)/2, (3*x+y)/4, (x+99*y)/100):
        require(reaches(a, x) and reaches(a, y), "interior comparison")
    for edge in (CENTRE-REACH, CENTRE+REACH):
        require(not reaches(edge), "threshold must be strict")
    return dict(low_excluded=CENTRE-REACH, high_excluded=CENTRE+REACH,
                center=CENTRE, reach=REACH, historical_identification=False, next_edition=None)


def marginal(value, row):
    best, minus, plus = (number(row[k]) for k in ("best", "minus", "plus"))
    lo, hi = best-minus, best+plus
    require(value.is_finite() and 0 < value < 1 and 0 < lo < best < hi < 1, "sin² interval")
    result = dict(value=value, center=best, one_sigma=[lo, hi], inside_one=lo <= value <= hi,
                  signed_side_widths=(value-best)/(plus if value >= best else minus))
    if "low_3sigma" in row:
        left, right = (number(row[k]) for k in ("low_3sigma", "high_3sigma"))
        require(0 < left <= lo < hi <= right < 1, "inconsistent published ranges")
        result.update(three_sigma=[left, right], inside_three=left <= value <= right)
    return result


def nufit(rows, s):
    groups = {}
    for row in rows:
        version, variant, order = (row[k] for k in ("release", "atmosphere", "ordering"))
        require(version in RELEASES and row["cut"] == RELEASES[version][0] and
                variant in (RELEASES[version][1], "IC24_with_SK") and order in ("NO", "IO"),
                "unknown fit selection")
        group = groups.setdefault(f"{version} {variant.replace('_', ' ')} {order}", {})
        k = row["observable"]
        require(k in ANGLES and k not in group, "wrong or duplicate PMNS entry")
        group[k] = marginal(s[k], row)
    require(len(groups) == 8 and all(set(v) == set(ANGLES) for v in groups.values()),
            "missing fit or angle")
    return groups


def juno(rows, s):
    results = {}
    for r in rows:
        key = r["preprint"]
        require(r["ordering"] == "NO" and r["observable"] == "s12" and key not in results,
                "JUNO solar observable or ordering")
        result = marginal(s["s12"], r)
        result["center_in_project_window"] = D("0.300") <= result["center"] <= D("0.311")
        results[key] = result
    require(set(results) == {"2511.14593v1", "2609.37895v2"}, "JUNO version mismatch")
    return results



def cross_check(result, data, rows, junorows):
    # These are comparisons after computing the predictions, not numerical inputs.
    sys.path.insert(0, str(CERTS))
    try:
        import vp_single_section_gravity_completion as g
        import vp_alpha_measurement_limit as band
        import vp_seam_holonomy_alpha as alpha
        import vp_pmns_delta0_nufit as pmns
    finally:
        sys.path.pop(0)
    edition = data["2022"]
    require(all(D(str(x)) == edition[k][0]
                for k, x in zip(("h", "c", "me", "G"), (g.H, g.C, g.ME, g.G_REF)))
            and D(str(g.U_REF)) == edition["G"][1], "G reference no longer maps")
    require((g.V9, g.V11, g.V13, g.Omega8) == (9, 11, 13, 8), "depth changed")
    g22 = result["CODATA"]["2022"]["G"]
    actual = g.prediction(g.V9*g.V11)
    for x, k in zip(actual, ("depth", "ell_planck", "value")):
        require(abs(D(str(x))/g22[k]-1) < D("2e-13"), f"gravity owner {k}")
    for ed, ref in zip(CUTS, (alpha.CODATA_2018, alpha.CODATA_2022)):
        require(data[ed]["inverse_alpha"] == (D(str(ref)), D(str(alpha.REFERENCE_U))),
                "wrong edition of inverse alpha")
    require(abs(D(str(alpha.holonomy_alpha_inv())) -
                result["CODATA"]["2022"]["inverse_alpha"]["value"]) < D("2e-13"),
            "holonomy owner")
    require((CENTRE, REACH) == (band.CENTRE, band.REACH), "future band changed")
    for gap in (-94, -93, -92, 0, 92, 93, 94):
        x = CENTRE + D(gap)*D("1e-9")
        require(band.within_reach(x) == reaches(x), "strict edge disagrees with owner")
    require(all(abs(D(str(x))-result["predicted"][k]) < D("1e-15")
                for k, x in zip(ANGLES, pmns.VALUES)) and len(pmns.VALUES) == 3,
            "PMNS formulas disagree")
    source = {}
    for r in rows:
        if r["ordering"] == "NO":
            key = r["release"]+" "+r["atmosphere"].replace("_", " ")
            source.setdefault(key, {})[r["observable"]] = tuple(
                number(r[k]) for k in ("best", "minus", "plus", "low_3sigma", "high_3sigma"))
    require({k: tuple(t[i] for i in ANGLES) for k, t in source.items()} ==
            {k: tuple(tuple(D(str(x)) for x in r) for r in t) for k, t in pmns.NUFIT.items()},
            "NuFIT NO tables disagree")
    require([(D(str(c)), D(str(u)), D(str(u))) for c, u in pmns.JUNO] ==
            [tuple(number(r[k]) for k in ("best", "minus", "plus")) for r in junorows],
            "JUNO data disagree")
    prior = json.loads(pinned(AUDIT, SOURCE_HASHES[AUDIT]))["measured"]
    ledger = dict(G=g22["value"], G_offset_reference_units=g22["reference_units"],
                  G_percent=g22["percent"], inverse_alpha=result["CODATA"]["2022"]["inverse_alpha"]["value"],
                  JUNO_offset=result["JUNO"]["2609.37895v2"]["signed_side_widths"],
                  NuFIT13_offset=result["NuFIT"]["6.1 IC24 with SK NO"]["s13"]["signed_side_widths"])
    ledger.update({"sin2theta"+k[1:]: v for k, v in result["predicted"].items()})
    for k, v in ledger.items():
        require(abs(v/D(prior[k])-1) < D("1e-46"), f"original control {k}")
    for ed in CUTS:
        u = result["CODATA"][ed]["inverse_alpha"]["reference_units"]
        require(abs(u-D(prior["alpha_"+ed]["gap_in_u"])) < D("1e-44"), "alpha offset")


def evaluate():
    for path, digest in SOURCE_HASHES.items():
        pinned(path, digest)
    with localcontext() as ctx:
        ctx.prec = 72
        pi, depth, inv, s = constants()
        data, nf, ju = codata(table("codata.csv")), table("nufit.csv"), table("juno.csv")
        editions = {}
        for ed, v in data.items():
            editions[ed] = dict(G=gravity(v, pi, depth),
                                inverse_alpha=deviation(inv, v["inverse_alpha"]),
                                alpha=deviation(1/inv, v["alpha"]))
        report = dict(CODATA=editions, band=historical(data, inv), predicted=s,
                      NuFIT=nufit(nf, s), JUNO=juno(ju, s), joint_significance=None)
        cross_check(report, data, nf, ju)
        for ed, goal in zip(CUTS, ("3.19", "-1.24")):
            g = editions[ed]["G"]
            require(round(g["reference_units"], 2) == D("-28.46") and abs(g["percent"]) < D("0.1"),
                    "gravity offset")
            require(round(editions[ed]["inverse_alpha"]["reference_units"], 2) == D(goal),
                    "holonomy offset")
        for name, group in report["NuFIT"].items():
            outside = [k for k in ANGLES if not group[k]["inside_one"]]
            expected = [] if name.endswith(" IO") else ["s13" if "IC19" in name else "s23"]
            require(outside == expected and all(r["inside_three"] for r in group.values()),
                    f"published interval mismatch: {name}")
        require(all(v["center_in_project_window"] and v["inside_one"] for v in report["JUNO"].values()),
                "JUNO marginal interval mismatch")
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--future-inverse-alpha", metavar="VALUE",
                        help="test a supplied decimal against the fixed band, independently of the archive")
    args = parser.parse_args()
    report = evaluate()
    if args.future_inverse_alpha is not None:
        try:
            verdict = future(args.future_inverse_alpha)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(dict(supplied_value=args.future_inverse_alpha, within_strict_band=verdict)))
        return 0 if verdict else 1
    print(json.dumps(report, indent=2, default=str, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
