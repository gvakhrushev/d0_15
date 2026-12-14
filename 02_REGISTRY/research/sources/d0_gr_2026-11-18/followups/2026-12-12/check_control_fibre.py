#!/usr/bin/env python3
"""Signed registered operation, independent control, actual A86/A87 coframe row."""
import argparse
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path
import runpy

import check_terminal_gain as base
import check_controller_transport as transport
from check_paired import I, check, prior

DRAFT = "84ae7a98122b41b2945ed9cd00005d95e608600a"
K = tuple(range(-39, 40, 2))
P = (I(5).sqrt()-1)/2
Z = base.Z
delta = P**(3*base.N)
w = (1+delta)/2
A = 4*P**3
r = w*A+(1-w)*(1-A)
heat = F("1e-68")
work = 7*delta.hi*25000


def signed(j):
    s, c = base.sincos(abs(j), P)
    return (-s if j < 0 else s), c


def inside(x, a, b, label):
    check(F(a) < x.lo <= x.hi < F(b), label)
    return [a, b]


def equal_band(x, y, label):
    z = x-y
    check(z.lo <= 0 <= z.hi and z.hi-z.lo < F("1e-45"), label)


def log_core(x):
    # 1 <= midpoint <= 2 after range reduction. Positive on the entire band.
    v = (x-1)/(x+1)
    check(max(-v.lo, v.hi) < F(".34"), "log domain")
    u = v*v
    y = I(0)
    for i in reversed(range(18)):
        y = F(2, 2*i+1)+u*y
    err = 2*F(".34")**37/(37*(1-F(".34")**2))
    return v*y+I(-err, err)


LN2 = log_core(I(2))
LNPHI = log_core(1+P)


def log_phi(x):
    check(x.lo > 0, "positive probability")
    n = 0
    while x.hi < 1:
        x = 2*x
        n += 1
    return (log_core(x)-n*LN2)/LNPHI


def experiment(k, ell):
    # g_1 carries the relative sign, even when the arms cross a quadrant.
    def g(j):
        s, c = signed(j)
        return (c**2, s*c, s**2)
    x, y = g(k+1), g(k+1+ell)
    a, b = x[2], y[2]
    h = [((1-r)*i**2+r*j**2) for i, j in zip(x, y)]
    mu = (1-r)*a+r*b
    equal_band(h[0]+2*h[1]+h[2], 1, "mass")
    equal_band(h[1]+h[2], mu, "archive event")
    equal_band(h[2]-mu**2, r*(1-r)*(a-b)**2, "second moment")
    check(all(t.lo > 0 for t in h), "occupied branches required for RC3")
    lam = (P**2, P**3*(1+P**6), P**8)
    gram = sum(f*((1-A)*i+A*j)**2/m for f, i, j, m in zip(lam, x, y, h))
    # Drop only k,ell-independent terms (including the entropy of X).
    price = delta*(mu+2*h[1])+sum(c*t*log_phi(t) for c, t in zip((1, 2, 1), h))
    return (a, b, mu, gram, price, x, y)


def gap_j(g0, g1):
    # J(new)-J(old), the 56 untouched factors cancel.
    def d(g):
        return 1-Z+Z*P**26*w**3*g
    t = (d(g0)-d(g1))/d(g1)
    return 8*I(t.lo/(1+t.lo), t.hi)


def check_word(lib):
    cert = base.face(lib)
    # Opposite field coefficient on the identical A88 rails.
    count = 0
    for digits in product((0, 1), repeat=2):
        pos, neg = (lib["compile_product"](digits, [0, 1], j) for j in (257, -257))
        check([(op, abs(i)) for op, i in pos] == [(op, abs(i)) for op, i in neg], "slots")
        for h, b in product((0, 1), range(32)):
            for ops, sign in ((neg, -1), (lib["reverse"](neg), 1)):
                check(lib["run_column"](ops, h, b) ==
                      (b, 0, sign*1028*h*digits[0]*digits[1]), "opposite column")
                count += 1
    check(cert["columns_in_both_directions"] == count == 512, "coverage")
    # Exact dihedral multiplication on all common words (G^j Z^b).
    for k in K:
        order = [1]*((39+k)//2)+[-1]*((39-k)//2)
        j = b = 0
        for seq, want in ((order, k), ([-i for i in order[::-1]], 0)):
            for i in seq:
                for op in ("ZZG" if i == 1 else "ZGZ"):
                    if op == "Z":
                        j, b = -j, 1-b
                    else:
                        j += 1
            check((j, b) == (want, 0), "signed inverse")
    check(base.bounds()["paid_stages_in_difference_le"]+12+2*38*11 <= 25000 and
          work < F("5e-23"), "full difference budget")


def future_comparisons(tab):
    # A single blank tail at the end, not part of the original price.
    # G on H, inverse G on its parity tag, CX from H to both that tag
    # and source number one. Then choose a real H basis per retained j.
    phases = []
    for power in range(-16, 17):
        s, c = signed(2*power)
        phases.append((s, c))
    chi = P.sqrt()*P*(1-2*A)
    def score(k, q):
        x, y = tab[k, 1][5:7]
        upper, lower = I(0), F(0)
        for a, b, weight in zip(x, y, (1, 2, 1)):
            d0 = (1-r)*(2*q-1)*a**2
            d1 = r*(q*a**2-(1-q)*b**2)
            d = d0+d1
            X = 2*chi*(q*a**2-(1-q)*a*b)
            Z0 = d0-d1
            choices = [d]+[c*Z0-s*X for s, c in phases]
            lower += weight*max(max(v.lo, -v.hi) for v in choices)
            # Zero amplitudes are kept, in particular k=-1 at the origin.
            disc = d**2+4*q*(1-q)*r*(1-r)*a**2*(a-b)**2
            upper += weight*I(max(0, disc.lo), disc.hi).sqrt()
        check(lower <= upper.hi, "trace bound")
        return upper.hi, lower
    fwd = (F(".48"), F(".465"))
    rev = (F(".505"), F(".36"), F(".46"), F(".7"))
    ref = {q: score(1, q) for q in fwd+rev}
    to_ref, from_ref = [], []
    for k in K:
        if k != 1:
            to_ref.append(max(ref[q][1]-score(k, q)[0] for q in fwd))
            from_ref.append(max(score(k, q)[1]-ref[q][0] for q in rev))
    check(min(to_ref) > F(".000012") and min(from_ref) > F(".00008"), "both directions")
    return {"distinct_competitors": len(to_ref), "rotation_bound": 16,
            "to_reference_error_gt": "0.000006", "from_reference_error_gt": "0.00004"}


def optimize():
    tab = {(k, sign): experiment(k, 1028*sign) for k in K for sign in (-1, 1)}
    separation = min(max((tab[i, 1][2]-tab[j, 1][2]).lo, (tab[j, 1][2]-tab[i, 1][2]).lo)
                     for i, j in combinations(K, 2))
    check(separation > F(".00073884738"), "global orientation gap")
    ref = tab[1, 1]
    near = min(max((ref[2]-tab[i, 1][2]).lo, (tab[i, 1][2]-ref[2]).lo)
               for i in K if i != 1)
    check(near > F(".01235300928"), "fixed operation")
    for k in K[:-1]:
        left, right = tab[k, 1], tab[-k-2, -1]
        for j in range(5):
            check((left[j].lo, left[j].hi) == (right[j].lo, right[j].hi), "reflected bands")
        for i in (5, 6):
            for j in range(3):
                equal_band(left[i][j], (-1)**j*right[i][j], "full signed arm")
    bg = experiment(1, 0)
    equal_band(bg[2], experiment(-3, 0)[2], "ambiguous zero")
    good = gap_j(bg[3], ref[3])
    bad = gap_j(bg[3], tab[-3, 1][3])
    check(good.lo <= transport.full_return(True).hi and transport.full_return(True).lo <= good.hi,
          "rank-eight agreement with determinant")
    check((A-tab[-3, 1][1]).lo > F(".01299") and tab[-3, 1][1].lo > F(".93") and
          4*(A-tab[-3, 1][1]).hi < 1-A.hi, "mirror arc")
    check(F(".93")*P.lo**5 > F(".07") and
          F(".01299")*F(".944")-work > F(".012"), "opposite sign with D")
    results = {}
    for sign, kc, kb in ((1, 19, 25), (-1, -21, -27)):
        c0, l0 = tab[kc, sign][4], tab[kb, sign][3]
        gap = min((tab[k, sign][4]-c0).lo for k in K if k != kc)
        dl = min((l0-tab[k, sign][3]).lo for k in K if k != kb)
        check(gap-work > F(".012") and dl > F(".036"), "strict minima")
        check(8*Z*P.lo**26*w.lo**3*dl-heat > F("1e-13"), "full J margin")
        check((tab[kb, sign][4]-c0).lo-work-1 > 1, "D cannot align minima")
        results[str(sign*1028)] = {"registered_k_zero_D": kc, "spectral_k": kb}
    return {"future": future_comparisons(tab), "minimum_event_gap_gt": "0.00073884738", "reference_gap_gt": "0.01235300928",
            "reported_change_minus3_lt": "-0.012",
            "mirror_full_J_with_heat_and_optional_work": inside(bad+I(-work-heat, work+heat),
                                                              "-3.17886e-13", "-3.17884e-13",
                                                              "mirror return"),
            "control_minima": results, "registered_gap_zero_D_gt": "0.012",
            "spectral_gap_gt": "1e-13", "registered_penalty_at_spectral_choice_unit_D_gt": 1}


def arc():
    # |du/dangle|<=1. At k=39 use the cosine bound instead.
    a = signed(20)[0]**2
    inside(a, ".47303", ".47304", "central witness")
    check(abs(signed(40)[1].lo) < F(".055") and abs(signed(40)[1].hi) < F(".055") and
          (F(".055")+F(".027"))**2 < F(".01"), "unpaired endpoint")
    check(F(".44") < a.lo-F(".027") and a.hi+F(".027") < F(".5001"), "both signs")
    def h(x):
        return -x*log_phi(x)-(1-x)*log_phi(1-x)
    check(2*h(I(".44")).lo > F("2.7") and 2*h(I(".01")).hi < F(".24"), "entropy")
    check(F("2.7")-F(".24")-1-2*delta.hi-64*Z/(1-Z)-work-heat > 1, "endpoint rejected")
    # At zero the two closest q's are one reflected pair, unique as settings.
    for k in K:
        if k not in (-21, 19):
            u = signed(k+1)[0]**2
            check(u.hi < F(".43") or u.lo > F(".57"), "zero-field competitors")
    check(2*(h(a)-h(I(".43"))).lo-2*delta.hi > F(".01"), "zero-field choice")
    # Entire short arc: M2/mu < .49 and dU/dt > .99.
    check((signed(20)[0]*signed(20)[1]).lo > 0 and
          4*F(".446")*(1-F(".446")) > F(".99")**2, "orientation")
    check(r.hi < F(".501") and a.hi+F(".501")*F(".027") < F(".487"), "mean")
    check(F(".487")+F(".027")**2/(4*F(".44")) < F(".49"), "conditional mean")
    check(log_phi(I(F(49, 51))).hi < -F(".08") and
          (F(".08")-3*delta.hi)*F(".99") > F(".07"), "strict two-ended descent")


def spectral_edge():
    # For 0 < |t| <= .027 compare m=40 against m=26 sign(t).
    for m, lo, hi in ((40, 18, 19), (26, -24, -22)):
        s, c = signed(m)
        inside((s*c)/(c**2), lo, hi, "tangent")
    x = F(".028")
    check(F(".027")/(1-F(".027")**2/2) < x, "tan t")
    check((1-19*x)**2/(1+x**2) > F(".21") and (1+24*x)**2 < F("2.8"),
          "all three ratios")
    # Bounds for R' on [.21,2.8], 1/2<r<.53.
    check(A.lo > F(".94") and r.lo > F(".5") and r.hi < F(".53"), "control densities")
    check(2*(F(".94")*F(".21"))*(F(".94")*F(".47")-F(".53")*F(".06")*F("2.8"))
          /(1+F(".53")*(F("2.8")**2-1))**2 > F(".005"), "R slope")
    check(2*F("2.8")*F(".5")/F(".47")**2 < 13, "R upper")
    check(2*(22+18)/(1+x**2) > 79 and
          (F(1, 18)+F(1, 22))*(2+x/18) < F(".21"), "ratio difference")
    check(P.lo**2*F(".005")*79-P.hi**8*13*F(".21") > F(".08"), "strict L gap")


def all_rows(src):
    # Symbolic parity before summation. The only possible link square
    # is paired at its two actual origins, with the same shared axial link.
    import sympy as sp
    o = src["old"]
    unit, v, eta, nu = o["unit"], o["actual"], o["eta"], o["nu"]
    t, d0, d15 = sp.symbols("t d0 d15", real=True)
    links = {face: o["section_links"](*face) for face in o["pairs"]}
    for i, j in product(range(4), repeat=2):
        vt = v+t*unit(i, j)
        for face, edges in links.items():
            value = sp.expand(o["proposed"](*face, vt, edges))
            check(value.subs(t, 0) == 0 and value.diff(t, 2) == 0, "geometric parity")
        value = sp.expand((vt[:, 0].T*eta*vt[:, 0])[0]*(d0**2+d15**2))
        check(value.subs(t, 0) == 0 and value.diff(t).subs(t, 0)*value.diff(t, 2) == 0,
              "coframe matter parity")
        if value.diff(t, 2) != 0:
            check(j == 0 and i in (2, 3), "quadratic support")
            check(all(sp.expand(o["proposed"](*f, vt, e)) == 0 for f, e in links.items()),
                  "no linear geometric term on matter squares")
    check((v.T*eta*v)[0, :] == sp.Matrix([[0, nu**2, 0, 0]]), "v telescope for both scalars")
    n = 0
    for g in src["link_directions"]():
        for face, edges in links.items():
            q = []
            for pos in range(4):
                variant = edges[:]
                variant[pos] = o["expnull"](t*g)*variant[pos]
                poly = sp.Poly(o["proposed"](*face, v, variant).expand(), t)
                check(poly.degree() <= 2 and poly.nth(0) == 0, "quadratic link law")
                q.append(poly.nth(2))
                n += 1
            if face in ((0, 2), (0, 3)):
                # Relabel c(z-e_i) by the very same k,l as a(z).
                pair = q[0]+q[2].subs({o["m"]: o["k"], o["n"]: o["l"]})
                check(sp.expand(pair) == 0 and q[1] == q[3] == 0, "assembled square")
            else:
                check(q == [0]*4, "no remaining squares")
    check(n == 144, "all link occurrences")
    return {"coframes": 16, "link_occurrences": n, "scalar_masks": 2,
            "requires_paired_weights_and_complete_stencils": True}


def coframe(path):
    # Reuse actual lattice face and original determinant formula, including
    # every orientation. The weights and physical k0 are not test constants.
    import sympy as sp
    src = runpy.run_path(str(path))
    o = src["old"]
    eye, unit, eta, zero = o["I"], o["unit"], o["eta"], o["Z"]
    t, d0, d15 = sp.symbols("t d0 d15", real=True)
    du = unit(0, 0)
    v = o["actual"]
    nu, hp = o["nu"], o["hprofile"]
    vt = v+t*du
    check(sp.expand(vt.det()+nu**4+hp*t*nu**3/2) == 0, "regular determinant")
    coeff = {(0, 2): nu*(o["m"]-o["k"]), (0, 3): nu*(o["n"]-o["l"])}
    for i, j in o["pairs"]:
        links = o["section_links"](i, j)
        want = coeff.get((i, j), 0)
        check(sp.expand(o["proposed"](i, j, vt, links)-t*want) == 0, "off-shell value")
        physical = o["direct_density_jet"](i, j, v, du, links, [zero]*4)
        check(sp.simplify(physical-want) == 0, "full physical row")
    diff = eye[:, 0]*sp.Matrix([[d0, d15]])
    matter = sp.trace(diff.T*vt.T*eta*vt*diff)
    check(sp.expand(matter-2*nu*t*(d0**2+d15**2)) == 0, "true matter")
    packed = vt*diff
    check(sp.expand(sp.trace(packed.T*eta*packed)-matter) == 0, "packed matter")
    Q = sp.Rational
    point = {nu: Q(1, 2), hp: 0, d0: Q(1, 8), d15: 0}
    link = o["expnull"](o["N2"]/8)
    check(link != eye and o["sharp"](link)*link == eye and link.det() == 1, "curved face")
    for sgn in (-1, 1):
        p = dict(point)
        p[t] = sgn*Q(1, 32)
        check(vt.det().subs(p) == -Q(1, 16), "admitted invertible coframe")
        check(16*matter.subs(p) == sgn*Q(1, 128), "dyadic endpoint")
        for a in (link, o["sharp"](link)):
            dens = o["proposed"](0, 2, vt, [a, eye, eye, eye]).subs(p)
            check(64*dens == -sgn*a[1, 2], "signed local curvature at perturbed cell")
    return {"assembled_parity": all_rows(src), "mesh_L": 4, "step_u00": "1/32", "geometry_02_slope_k2_1_over_8": "-4",
            "matter_slope_before_kappa_over_rho": "1/4", "weights": "symbolic",
            "original_jet_and_surrogate_checked": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_root", type=Path)
    root = parser.parse_args().main_root.resolve()
    pilot = root / base.owner.transfer.DIRECT
    a87 = pilot/"round87/assembly/check_dyadic_writer.py"
    for path, want in {
        prior.HERE/"check_three_record.py": "a8df801301eb9d6b6e9aa25e48eb5baed0b57cae",
        prior.HERE/"check_controller_transport.py": "28c8374dc48179b63417be7d545bcd0c419b6d77",
        prior.HERE/"check_terminal_gain.py": "df7d968242ed0d77dd0b4bcffce1a24433df3cce",
        pilot/"round86/assembly/check_null_single_choi.py": "41029829911ab46eefcaec03f6cb5b569a851fc3",
        a87: "d0cfbce2fd701ff04e785b6cdededc2ef5bb394c",
        root/"01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md":
            "75eb70d55e221c5837bd9cbb0068a6d2d024f8e4",
        pilot.parent/"open/round101/B101_SCOPED_TASK_FULL_SOURCE_BOUNDARY_RU.md":
            "781d738a431dd1a3c42c3e6def7d3a3ddacd1dad",
    }.items():
        check(prior.blob(path) == want, "input changed: "+str(path))
    check_word(base.pinned(root))
    arc()
    spectral_edge()
    print(json.dumps({"draft_input": DRAFT, "pilot": base.MAIN, "settings": len(K),
                      "monomial": optimize(), "null_stratum": coframe(a87),
                      "free_registered_signed_gap_constant_work": 0,
                      "descent_zero_D_per_abs_angle_gt": "0.07",
                      "either_control_task_forced": False, "GR_closed": False},
                     indent=2, sort_keys=True))
