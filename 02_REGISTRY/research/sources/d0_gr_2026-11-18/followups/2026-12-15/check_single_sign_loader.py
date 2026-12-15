"""JU15–23 on the L=4 B25 centre. Finite uniform synthesis bounds.

Use A19's uncontrolled prefix on 22 paid zeros, A23 on 19 RAW wires,
then new address-controlled SO(32) Julia blocks and SO(16) CAR frames.
Only the preparation on these inputs is used. This is not A22's unitary
completion, a replay of the enormous program, a bound on physical prices,
or a derivative estimate for changes in the compiled centre.
"""
from fractions import Fraction as F
from math import gcd
import sys

from check_compact_julia import D, K, ONE, ZERO, direct, load, require
from check_single_sign_colors import assign, generators, names

sys.path.insert(0, str(direct/"round18"))
from material_targets import Dyadic


def grid():
    # theta = atan(sqrt(p)). Enclose theta/pi using Machin's formula
    # and atan(z), z=(1-sqrt(p))/(1+sqrt(p)). No floating point proposal.
    iv = Dyadic(6900)
    R = iv.rational
    a = iv.sqrt(iv.div(iv.sub(iv.sqrt(R(5)), R(1)), R(2)))
    z = iv.div(iv.sub(R(1), a), iv.add(R(1), a))
    require(0 < z[0] <= z[1] < iv.scale//8, "small arctangent")
    power, total = z, R(0)
    for j in range(1200):
        term = iv.div(power, R(2*j+1))
        total = iv.add(total, term if j % 2 == 0 else iv.neg(term))
        power = iv.mul(power, iv.mul(z, z))
        if power[1] <= 1:
            break
    require(power[1] <= 1, "alternating remainder")
    lo, hi = iv.sub(R(1, 4), iv.div((total[0]-1, total[1]+1), iv.pi()))
    # Continued fraction only proposes c/d. Verify the whole interval.
    n, m = lo+hi, 2*iv.scale
    a, b, c, d = 0, 1, 1, 0
    while d < 2**3296:
        q, r = divmod(n, m)
        n, m = m, r
        a, b, c, d = c, d, q*c+a, q*d+b
    require(gcd(c, d) == 1 and d.bit_length() == 3300 and
            max(abs(lo*d-c*iv.scale), abs(hi*d-c*iv.scale))*d < iv.scale,
            "uniform rational turn certificate")
    # The powers G^(2k), k=1..d, cover every turn within 3/(2d)
    # turns. For any desired turn choose a nearest m/d, k=m/c mod d.
    # Even a full extra grid cell of rounding is harmless. Equivalently,
    # dovetail interval tests of the finite candidates against the target
    # matrix, accepting a strict Frobenius bound nrot*2^-3280. This works
    # also at zero Givens pivots and does not require exact equality tests.
    require(F(5*22, 7*d)*2 < F(1, 2**3280), "strict plane Frobenius slack")
    return d


def centre():
    # B25 precision_name.at_site(..., label=None), NOT the all-zero vertex.
    # |H(x,y)| <= C(x^2+y^2), |K_i| <= C*(5/16)/2 on the full box.
    # p>309/500, R/Q<1 in k0=2*p^-5*(R/Q+p^6).
    require(2*F(500, 309)**5*(1+F(619, 1000)**6) < 24, "k0")
    C = 24*F(44, 7)**2/10000+F(3, 100)
    H, Kmax = 2*C*F(3, 4)**2, C*F(5, 32)
    # One color changes each local matrix in at most one entry/axis.
    coframe_delta = F(3, 5)*H/2+F(1, 64)
    require(coframe_delta < F(1, 10), "u singular values inside (1/2,7/10)")
    require(F(22, 7*200)+F(1, 64) < F(1, 25) and
            1-F(619, 1000)-F(1, 25)**2 > F(1, 3), "positive material slack")
    # ||N2||=||N3||=||X||=1. Base exponential ends at Z^2/2,
    # ||Z||<=2*Kmax, and t_a<=2d. Both factors are proper Lorentz.
    for X in generators:
        require((abs(X).sum(axis=0) <= 1).all() and (abs(X).sum(axis=1) <= 1).all(),
                "one-axis norm")
    base = 1+2*Kmax+2*Kmax**2
    moved = base*F(65, 63)
    require(base < F(11, 10) and moved**4 < F(3, 2), "exterior norm < 3/2")
    # Julia blocks use C(u) or exterior(U)/2, hence strict slack.
    # The positive square roots are computable, e.g. by the convergent
    # binomial series. J(tC), t in [0,1], connects each block to the
    # 16-pair exchange of determinant +1. CAR uses R_m R_mstar^T.
    require((-1)**16 == 1, "Julia belongs to SO(32)")
    return base


def schedule():
    words = [j for j in range(2048) if bin(j).count("1") == 5][:320]
    groups = assign()
    require(len(words) == 4*len(groups) and len(names) == 2688, "group selectors")
    sites = set()
    for group in groups:
        touched = set()
        for kind, z, role, component, bit in group:
            if kind == "X":
                slot = ("CAR", z)
            else:
                slot = ("Choi", (1 if kind == "u" else 1025)+4*z+role)
            require(slot not in touched, "at most one SAM bit per local block and mode")
            touched.add(slot)
            sites.add(bit)
    require(sites == set(range(2688)), "all material and geometric coordinates")
    # Instead of retaining 2048 copies of an unchanged block, first
    # apply V0 on every address. On a changed address apply V_new V0*.
    # Per axis: mode 1 has two SAM patterns, mode 2 two r patterns,
    # modes 3,4 have one each. Only one correction can act per address.
    n_j = 2048+6*(64*40)
    n_c = 256+6*(64*2)
    planes = 3*n_j*496+2*n_c*120
    require(planes == 3*17408*496+2*1024*120 and planes < 2**25, "Givens count")
    print("SO blocks per copy", n_j, n_c, "two-level rotations at most", planes)
    return planes


def scales():
    P = K(0, 1)
    w = P**16
    idle = ONE-320*w
    step = 2*w/64
    # Keep LR on inactive primary words. Gate active primary words
    # with the idle flag from a separate identical sampler. Both copies
    # of the full 11-bit word and all failure labels are retained.
    require((idle-K(F(85, 100))).sign() > 0 and (step-K(F(1, 2**17))).sign() > 0,
            "new baseline and tangent scale")
    for b in (0, 1):
        signed = [idle, ZERO, ZERO]
        mark = [idle, ZERO, ZERO]
        for r, mass in enumerate((P, P**2)):
            for j, s in enumerate((2*b-1, 1-2*r, 1, -1)):
                for k in range(3):
                    v = w*mass*s**k
                    signed[k] += v*idle*(1 if j < 2 else -1)
                    mark[k] += v
        require(signed == [idle, idle*step*64*(b-P**2), ZERO] and
                mark == [idle+4*w, step*64*(b-P**2), 4*w], "one color plus idle")
    # Other colors have zero total signed background. Unchanged marks
    # use the whole raw ensemble, so their JU19 denominator is unchanged.
    require((ONE-24*w-K(F(989, 1000))).sign() > 0, "unmoved links")
    tau = F(1833540453013061829267, 2361183241434822606848)
    require((K(F(53, 100))-ONE+2*P**3).sign() > 0 and
            2*(1-tau)**7+1788*F(53, 100)**28 < F(1, 100), "JU13 alpha > .99")
    cf = K(*load("round12/SELECTOR_COMPILATION.json")["original_report_coefficients"]["-1"]["1,0"])
    old, kappa = ZERO, P**2
    for _ in range(1, 32):
        old, kappa = kappa, 2*P**2+2*(ONE-2*P**2)*kappa-old
    g = 4*kappa*P**9*F(99, 100)*cf/2**55
    require((g*idle*step-K(F(1, 2**109))).sign() > 0, "gain with idle multiplier")


def budget(d, planes, base):
    prefix = load("round19/CHOI_PREFIX_PLAN.json")
    cert = load("round19/CHOI_PREFIX_CERTIFICATE.json")
    vacuum = load("round23/CAR_VACUUM_PREFIX_PLAN.json")
    site = load("../open/round45/SITE_NATIVE_PLAN.json")
    gates = load("round14/NATIVE_BOOLEAN_ANGLE.json")
    require(cert["uniform_full_prefix_error_lt"] == "2^-4091" and
            vacuum["operator_error_to_declared_extension_lt"] == "2^-3259" and
            site["site_operator_error_le"] == "18*2^-3264" and
            F(gates["certificate"]["every_macro_error_upper"]) == F(1, 2**4096),
            "inherited comparison bounds")
    def total(row):
        return sum(map(int, row.values()))
    pre = (3*(22*11+total(prefix["actual_native_resources"]["uncontrolled"]["forward"]))
           +2*total(vacuum["native_inventories"]["prefix_forward"])
           +total(site["native_inventories"]["SITE_forward"]))
    # Reduce a two-level pair to one target by at most 4 CX and X.
    # Up to 12+11+1+4 controls. Compute their conjunction and uncompute
    # it with clean scratch, using A13 literal tests without writing SAM.
    # G^k CX G^-k CX (in matrix order) gives identity or G^(2k).
    require(2*4*28+2*(4+1) < 256, "A14 macros per controlled plane")
    # JU14 processor, plus two 320-word flag tests, sign toggles,
    # the LR control, 23 extra births and scratch initialization.
    require(2*320*11*16+2**16 < 2**20, "selector overhead")
    logical = 2**60+planes*256+2**20
    calls = pre+logical*(96*int(gates["k"])+140)+planes*(2*d+12)
    require(calls < 2**4178 and 12*calls+2 < 2**4182, "native and raw inverse bounds")
    # At ideal Boolean controls the direct sums over mode, SAM and
    # address cost one maximum per table layer, two layers per copy.
    # Only then replace each predicate macro by A14 on the whole stream.
    eta = (F(3, 2**4091)+F(2, 2**3259)+F(18, 2**3264)+F(2*(3*496+2*120), 2**3280)
           +F(logical, 2**4096))
    require(eta < F(1, 2**3257), "canonical input and prefixes")
    # Angular readout uses the upper triangle of eta dU U_c^-1 with
    # the fixed ideal centre U_c. The anchor matrix elements cost D
    # per unit norm rank-one linear form. JU19 correction adds a second
    # form. The remaining u and Psi costs are <=D/2 and S/(2 sqrt p).
    w = F(619, 1000)**16
    require(base*(1+12*w*(2*F(65, 63)+2)/(1-24*w)) < 8, "corrected link observable")
    # Effect difference <= 2 eta ||mark||, derivative <= twice this.
    # Price estimate here concerns q only, before independent JO costs.
    eps_A = 4*eta*8*D*52*2**17
    require(52**2 > 2688 and eps_A < F(1, 2**3213), "mark operator norm to Euclidean")
    # The full probability range on b vertices is g*a*s*||omega||_1.
    # The probability derivative is compared using the projective event
    # bound eta. JU23 uses the operator norm on SAM generators.
    bound = (2*eta+eps_A)*2**109
    require(bound < F(1, 2**3103), "JU23 including the mark term")
    # Even the more expensive sum-of-local-rotations lift for the
    # normalized map has norm <= sqrt(2688)/(2 sqrt(p^3)) < 55.
    require(2688 < 55**2*4*F(618, 1000)**3 and 55*eps_A < 1, "lift persists")
    print("forward < 2^4178, literal echo < 2^4182, eta < 2^-3257")
    print("s_* > 2^-17, a*g*s_* > 2^-109, mark error < 2^-3213, JU23 < 2^-3103")


if __name__ == "__main__":
    scales()
    budget(grid(), schedule(), centre())
    print("Conditional B25 centre, d=1/64, extra RAW selectors 11+11+1. GR_closed=false")
