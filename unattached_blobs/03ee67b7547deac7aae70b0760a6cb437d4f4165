"""ТЗ-Д. Negative controls on placements of the seam angle.

The owned diagnostic assigned theta0 = 12/5 to four L=8 cycles and treated the
momentum orbit (0,0,0,7) as a finite-temperature root. An interval separating
functional rejected that root. This script extends that named class.

It does not produce operators U, V and does not call any cycle a placement.
Every separation below is computed from a matrix built from the shift
definition, or from exact rational arithmetic. Closed forms are checks, not
inputs. Mutations at theta = 0 and holonomy 1 must NOT show a break.
"""

from __future__ import annotations

import itertools
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 50
L = 8
THETA = Fraction(12, 5)
OUT = Path(__file__).with_suffix(".json")


class Fail(Exception):
    pass


def require(cond, msg):
    if not cond:
        raise Fail(msg)


def mpc_abs2(z):
    return mp.re(z) ** 2 + mp.im(z) ** 2


def almost_equal(a, b, tol=mp.mpf("1e-30")):
    return abs(mp.mpf(a) - mp.mpf(b)) < tol


# ---------------------------------------------------------------------------
# Exact enclosure of pi, used only to separate 12/5 from the L=8 characters.
# Identity: x^4(1-x)^4/(1+x^2) integrates to 22/7 - pi. Derived by division.
# ---------------------------------------------------------------------------

def pi_enclosure():
    # p(x) = x^4 (1-x)^4 = x^4 - 4x^5 + 6x^6 - 4x^7 + x^8
    # Divide by 1+x^2 from the top.
    coeffs = [0, 0, 0, 0, 1, -4, 6, -4, 1]  # degree 0..8
    # polynomial division by 1 + 0 x + 1 x^2
    q = [0] * 7  # degree <= 6
    rem = coeffs[:]
    for deg in range(8, 1, -1):
        lead = rem[deg]
        q[deg - 2] = lead
        rem[deg] -= lead
        rem[deg - 2] -= lead
    # rem must be degree <= 1
    require(all(rem[k] == 0 for k in range(2, 9)), ("remainder", rem))
    a, b = rem[1], rem[0]  # ax + b
    # integrate q on [0,1]
    integ_q = sum(Fraction(q[k], k + 1) for k in range(7))
    # ∫ (ax+b)/(1+x^2) dx = (a/2) log(1+x^2) + b arctan x
    require(a == 0, ("log coefficient must vanish", a, b, q, rem))
    # integral = integ_q + b * (pi/4) = 22/7 - pi, solved after we identify it
    # Compute integ_q + b*(pi/4) symbolically as A + B*pi and match 22/7 - pi.
    B = Fraction(b, 4)
    A = integ_q
    # We claim A + B*pi = 22/7 - pi, i.e. A = 22/7 and B = -1.
    require(A == Fraction(22, 7) and B == -1, ("integral shape", A, B, q))
    # Strict bounds: 0 < integrand < x^4(1-x)^4 on (0,1], so
    # 0 < 22/7 - pi < ∫ x^4(1-x)^4 dx = B(5,5) = 1/630.
    beta = Fraction(math.factorial(4) ** 2, math.factorial(9))
    require(beta == Fraction(1, 630), beta)
    pi_lo = Fraction(22, 7) - beta  # strict lower bound is larger; this is safe
    pi_hi = Fraction(22, 7)  # strict upper bound is smaller
    require(pi_lo == Fraction(1979, 630), pi_lo)
    require(pi_lo > 3 and pi_hi > pi_lo, (pi_lo, pi_hi))
    return pi_lo, pi_hi


def angle_not_full_turn(pi_lo):
    # 0 < 12/5 < 2*pi, so exp(i*12/5) != 1.
    require(THETA > 0, THETA)
    require(THETA < 2 * pi_lo, (THETA, 2 * pi_lo))


def not_an_eighth_root(pi_lo, pi_hi):
    """exp(i*12/5) equals an 8th root of unity iff pi equals one of 7 rationals."""
    hits = []
    for k in range(L):
        # 12/5 = 2*pi*k/L + 2*pi*m. For |12/5| < 2*pi the only possible m is 0,
        # so 12/5 = pi*k/4, pi = 48/(5k) for k != 0. k = 0 gives 12/5 = 0.
        if k == 0:
            hits.append({"k": 0, "separated": True, "reason": "theta != 0"})
            continue
        candidate = Fraction(48, 5 * k)
        separated = candidate <= pi_lo or candidate >= pi_hi
        hits.append({"k": k, "pi_candidate": str(candidate), "separated": separated})
        require(separated, ("L=8 character not separated", k, candidate, pi_lo, pi_hi))
    return hits


# ---------------------------------------------------------------------------
# Operators on C^L. Matrices are built from the shift, then diagonalized.
# ---------------------------------------------------------------------------

def c(z):
    return mp.mpc(z)


def eye():
    M = mp.matrix(L)
    for i in range(L):
        M[i, i] = 1
    return M


def zeros():
    return mp.matrix(L)


def shift_flat():
    U = zeros()
    for x in range(L):
        U[x, (x + 1) % L] = 1
    return U


def shift_seam(h):
    """Owned seam-local shift: (U f)(x) = f(x+1), and h*f(0) at x = -1."""
    U = zeros()
    for x in range(L):
        factor = h if x == (L - 1) else mp.mpc(1)
        U[x, (x + 1) % L] = factor
    return U


def shift_bloch(theta):
    """Uniform per-step phase. Not the owned seam-local shift."""
    U = zeros()
    step = mp.exp(mp.j * theta / L)
    for x in range(L):
        U[x, (x + 1) % L] = step
    return U


def dagger(U):
    Uh = zeros()
    for i in range(L):
        for j in range(L):
            Uh[i, j] = mp.conj(U[j, i])
    return Uh


def defect_against(U, target):
    """(U - target I)^† (U - target I), built as a product, not from a formula."""
    D = U - target * eye()
    return dagger(D) * D


def fourier_mode(k):
    v = mp.matrix(L, 1)
    scale = mp.sqrt(L)
    for x in range(L):
        v[x] = mp.exp(2 * mp.pi * mp.j * k * x / L) / scale
    return v


def rayleigh(K, v):
    Kv = K * v
    num = 0
    den = 0
    for i in range(L):
        num += mp.conj(v[i]) * Kv[i]
        den += mp.conj(v[i]) * v[i]
    return mp.re(num / den)


def hermitize(K):
    return (K + dagger(K)) / 2


def normalize(v):
    nrm2 = mp.mpf(0)
    for i in range(L):
        nrm2 += mpc_abs2(v[i])
    nrm = mp.sqrt(nrm2)
    out = mp.matrix(L, 1)
    for i in range(L):
        out[i] = v[i] / nrm
    return out


def residual_norm(K, lam, v):
    Kv = K * v
    res2 = mp.mpf(0)
    for i in range(L):
        res2 += mpc_abs2(Kv[i] - lam * v[i])
    return mp.sqrt(res2)


def spectral_certificate(K, label):
    """Rayleigh-quotient iteration from a float64 hermitian solve.

    The float64 solve is only a seed. Acceptance is the mpmath residual:
    for a hermitian matrix, dist(lam, spectrum) <= residual.
    """
    import numpy as np

    K = hermitize(K)
    nK = np.zeros((L, L), dtype=np.complex128)
    for i in range(L):
        for j in range(L):
            nK[i, j] = complex(K[i, j])
    nK = 0.5 * (nK + nK.conj().T)
    evals, evecs = np.linalg.eigh(nK)
    pairs = []
    for j in range(L):
        v = mp.matrix(L, 1)
        for i in range(L):
            v[i] = mp.mpc(str(evecs[i, j].real), str(evecs[i, j].imag))
        v = normalize(v)
        lam = rayleigh(K, v)
        for _ in range(4):
            A = K - lam * eye()
            # Shift off the current Rayleigh value by a fixed tiny amount so
            # the solve stays nonsingular; the direction still locks onto v.
            A = A + mp.mpf("1e-20") * eye()
            w = mp.lu_solve(A, v)
            v = normalize(w)
            lam = rayleigh(K, v)
        res = residual_norm(K, lam, v)
        require(res < mp.mpf("1e-25"), (label, "residual", j, res, lam))
        pairs.append((lam, v, res))
    pairs.sort(key=lambda t: t[0])
    return pairs


def overlap_sq(v, w):
    s = mp.mpc(0)
    for i in range(L):
        s += mp.conj(v[i]) * w[i]
    return mpc_abs2(s)


def shell_mass(v, modes):
    return sum(overlap_sq(v, fourier_mode(k)) for k in modes)


def lowest_positive(pairs, floor):
    pos = [(lam, v, res) for lam, v, res in pairs if lam > floor]
    require(pos, "no positive eigenvalue")
    lam0 = pos[0][0]
    block = [(lam, v, res) for lam, v, res in pos if abs(lam - lam0) <= mp.mpf("1e-20")]
    return block


def dump_lam(lam):
    return mp.nstr(lam, 25)


# ---------------------------------------------------------------------------
# Exact quadratic price on the flat reference.
# ---------------------------------------------------------------------------

def flat_prices():
    # sin^2(pi/8) = (2-sqrt(2))/4
    # K-eigenvalue on one cycle, mode k=1: 4 sin^2(pi/L) = 2-sqrt(2)
    # Delta = L^2 K, so R = 64*(2-sqrt(2)) = 128 - 64*sqrt(2)
    # Compare with 12/5: (128 - 64*sqrt(2)) - 12/5 = (628 - 320*sqrt(2))/5
    # 628^2 - 320^2*2 = 394384 - 204800 = 189584 != 0
    gap_sq = 628 ** 2 - (320 ** 2) * 2
    require(gap_sq == 189584 and gap_sq > 0, gap_sq)
    # 320*sqrt(2) < 628, so R_shell > 12/5 > 0 = R_kernel
    return {
        "R_kernel": "0",
        "R_first_shell": "128 - 64*sqrt(2)",
        "theta0": "12/5",
        "shell_minus_theta_numerator_square_gap": gap_sq,
        "shell_exceeds_theta0": True,
        "kernel_equals_theta0": False,
    }


# ---------------------------------------------------------------------------
# Main comparisons
# ---------------------------------------------------------------------------

def main():
    pi_lo, pi_hi = pi_enclosure()
    angle_not_full_turn(pi_lo)
    eighth = not_an_eighth_root(pi_lo, pi_hi)

    theta = mp.mpf(THETA.numerator) / mp.mpf(THETA.denominator)
    h = mp.exp(mp.j * theta)
    require(abs(h * mp.conj(h) - 1) < mp.mpf("1e-40"), "h not unitary")

    U0 = shift_flat()
    K0 = defect_against(U0, mp.mpc(1))
    # Closed form is a check against the matrix, not the source of the matrix.
    flat_pairs = spectral_certificate(K0, "flat")
    for k in range(L):
        formula = 4 * mp.sin(mp.pi * k / L) ** 2
        got = rayleigh(K0, fourier_mode(k))
        require(almost_equal(formula, got), ("flat formula mismatch", k, formula, got))
    require(almost_equal(flat_pairs[0][0], 0), flat_pairs[0][0])
    require(shell_mass(flat_pairs[0][1], [0]) > mp.mpf("1") - mp.mpf("1e-20"), "flat kernel not constant")
    flat_pos = lowest_positive(flat_pairs, mp.mpf("1e-18"))
    flat_shell_modes = [1, L - 1]
    for _, v, _ in flat_pos:
        require(shell_mass(v, flat_shell_modes) > mp.mpf("1") - mp.mpf("1e-18"), "flat first shell")

    # --- S_seam: owned seam-local holonomy h = exp(i*12/5) on one cycle ---
    Us = shift_seam(h)
    # Owned identity U^L = h I, checked on the matrix, not assumed in the defect.
    power = mp.eye(L)
    for _ in range(L):
        power = Us * power
    seam_power_err = max(abs(power[i, j] - (h if i == j else 0)) for i in range(L) for j in range(L))
    require(seam_power_err < mp.mpf("1e-30"), seam_power_err)
    Ks = defect_against(Us, mp.mpc(1))
    seam_pairs = spectral_certificate(Ks, "seam")
    seam_min, seam_vec, seam_res = seam_pairs[0]
    require(seam_min - seam_res > mp.mpf("1e-4"), ("seam kernel not separated from 0", seam_min, seam_res))
    seam_on_constant = rayleigh(Ks, fourier_mode(0))
    require(seam_on_constant > mp.mpf("1e-2"), seam_on_constant)
    seam_shell = shell_mass(seam_vec, flat_shell_modes)
    seam_const = overlap_sq(seam_vec, fourier_mode(0))
    require(seam_pairs[1][0] - seam_min > mp.mpf("1e-3"), ("seam ground not simple", seam_pairs[1][0], seam_min))
    require(seam_shell < mp.mpf("1") - mp.mpf("1e-6"), ("seam ground fell into the flat shell", seam_shell))
    require(abs(seam_const - 1) > mp.mpf("1e-6"), ("seam ground is the constant", seam_const))
    require(seam_on_constant - seam_min > mp.mpf("1e-3"),
            ("constant is the seam ground", seam_on_constant, seam_min))

    # --- S_bloch: uniform per-step phase, a different representation ---
    Ub = shift_bloch(theta)
    power_b = mp.eye(L)
    for _ in range(L):
        power_b = Ub * power_b
    target_full = mp.exp(mp.j * theta)
    bloch_power_err = max(
        abs(power_b[i, j] - (target_full if i == j else 0)) for i in range(L) for j in range(L)
    )
    require(bloch_power_err < mp.mpf("1e-30"), bloch_power_err)
    Kb = defect_against(Ub, mp.mpc(1))
    bloch_pairs = spectral_certificate(Kb, "bloch")
    # Independent closed form, required to match the matrix Rayleigh quotients.
    bloch_formula = []
    for k in range(L):
        formula = abs(mp.exp(mp.j * (theta + 2 * mp.pi * k) / L) - 1) ** 2
        got = rayleigh(Kb, fourier_mode(k))
        require(almost_equal(formula, got, mp.mpf("1e-28")), ("bloch formula", k, formula, got))
        bloch_formula.append((formula, k))
    bloch_formula.sort()
    require(bloch_formula[0][0] > mp.mpf("1e-3"), bloch_formula[0])
    require(bloch_formula[1][0] - bloch_formula[0][0] > mp.mpf("1e-3"), "bloch minimizer not unique")
    bloch_kmin = bloch_formula[0][1]
    # Representation split: constant-vector prices differ.
    bloch_on_constant = bloch_formula[0][0] if bloch_kmin == 0 else rayleigh(Kb, fourier_mode(0))
    require(abs(seam_on_constant - bloch_on_constant) > mp.mpf("1e-2"),
            ("seam and bloch agree on the constant", seam_on_constant, bloch_on_constant))
    # Same total holonomy on a single L-cycle: both matrices have characteristic
    # polynomial x^L - h, so the DEFECT SPECTRUM coincides. Eigenvectors need not.
    spectrum_gap = max(abs(seam_pairs[j][0] - bloch_formula[j][0]) for j in range(L))
    require(spectrum_gap < mp.mpf("1e-20"), ("seam/bloch spectra differ", spectrum_gap))

    # --- S_eigen: flat cycle, defect against exp(i*theta), not against 1 ---
    Ke = defect_against(U0, h)
    eigen_formula = []
    for k in range(L):
        omega = mp.exp(2 * mp.pi * mp.j * k / L)
        formula = abs(omega - h) ** 2
        got = rayleigh(Ke, fourier_mode(k))
        require(almost_equal(formula, got, mp.mpf("1e-28")), ("eigen formula", k))
        eigen_formula.append((formula, k))
    eigen_formula.sort()
    require(eigen_formula[0][0] > mp.mpf("1e-4"), eigen_formula[0])
    require(eigen_formula[1][0] - eigen_formula[0][0] > mp.mpf("1e-3"), "eigen minimizer not unique")
    eigen_kmin = eigen_formula[0][1]
    require(eigen_kmin not in (0, 1, L - 1), ("eigen ground is a flat kernel or shell mode", eigen_kmin))

    # --- S_snap: replace the angle by the nearest 8th root and use that target ---
    snap_k = eigen_kmin  # nearest because |omega - h|^2 was minimized; still not a placement
    omega_snap = mp.exp(2 * mp.pi * mp.j * snap_k / L)
    Ksnap = defect_against(U0, omega_snap)
    snap_kernel_mass = rayleigh(Ksnap, fourier_mode(snap_k))
    require(snap_kernel_mass < mp.mpf("1e-24"), snap_kernel_mass)
    snap_constant = rayleigh(Ksnap, fourier_mode(0))
    require(snap_constant > mp.mpf("1e-2"), ("snap kernel contains the constant", snap_constant))
    # Lowest positive layer of the snapped defect: neighbors snap_k ± 1.
    snap_neighbors = {(snap_k + 1) % L, (snap_k - 1) % L}
    require(snap_neighbors != {1, L - 1}, ("snap shell equals the flat shell", snap_neighbors))
    # The flat first shell is two modes. They are not one price level of Ksnap.
    old_shell_prices = {k: rayleigh(Ksnap, fourier_mode(k)) for k in flat_shell_modes}
    new_shell_price = rayleigh(Ksnap, fourier_mode((snap_k + 1) % L))
    require(abs(old_shell_prices[1] - 2) < mp.mpf("1e-20"), old_shell_prices[1])
    require(abs(old_shell_prices[L - 1] - 4) < mp.mpf("1e-20"), old_shell_prices[L - 1])
    require(abs(old_shell_prices[1] - old_shell_prices[L - 1]) > 1, old_shell_prices)
    for k, price in old_shell_prices.items():
        require(abs(price - new_shell_price) > mp.mpf("1e-2"),
                ("snap does not move the price of an old shell mode", k, price, new_shell_price))

    # --- four-cycle spectral ground of the uniform Bloch defect ---
    # Each role adds an independent symbol. Unique 1D minimizer => unique 4-tuple.
    four_tuple = (bloch_kmin,) * 4
    four_energy = 4 * bloch_formula[0][0]
    # Flat first-shell tuples are permutations of (±1, 0, 0, 0).
    require(four_tuple != (0, 0, 0, 7), four_tuple)
    require(bloch_kmin != 0 or four_tuple == (0, 0, 0, 0), four_tuple)

    # --- S_gibbs replay, plus comparison with the spectral tuple ---
    gibbs = gibbs_replay(theta)
    require(gibbs["selected_is_unique_gap_gt_7"], gibbs)
    require(tuple(gibbs["spectral_tuple"]) != tuple(gibbs["selected_orbit"]),
            "spectral ground and V-orbit coincided; the distinction would be empty")

    # --- S_phase: state phase does not move K or R ---
    phase = h
    v = fourier_mode(1)
    pv = phase * v
    r_plain = rayleigh(K0, v)
    r_phased = rayleigh(K0, pv)
    require(almost_equal(r_plain, r_phased), (r_plain, r_phased))

    prices = flat_prices()

    # Prices of prepared layers, in units of Delta = L^2 K (one twisted role).
    scale = mp.mpf(L) ** 2
    R_seam_ground = scale * seam_min
    R_bloch_ground_one = scale * bloch_formula[0][0]
    R_eigen_ground = scale * eigen_formula[0][0]
    R_flat_shell = scale * (4 * mp.sin(mp.pi / L) ** 2)
    R_theta = mp.mpf(12) / 5
    require(abs(R_flat_shell - (128 - 64 * mp.sqrt(2))) < mp.mpf("1e-20"), R_flat_shell)
    for name, val in (
        ("seam", R_seam_ground),
        ("bloch", R_bloch_ground_one),
        ("eigen", R_eigen_ground),
    ):
        require(val > mp.mpf("1e-2"), (name, val))
        require(abs(val - R_flat_shell) > mp.mpf("1e-2"), (name, "matches flat shell price", val))
        require(abs(val - R_theta) > mp.mpf("1e-2"), (name, "matches theta0", val))

    # --- mutations that must not look like breaks ---
    Um = shift_seam(mp.mpc(1))
    mut_err = max(abs(Um[i, j] - U0[i, j]) for i in range(L) for j in range(L))
    require(mut_err == 0, mut_err)
    gibbs0 = gibbs_replay(mp.mpf(0))
    require(not gibbs0["selected_is_unique_gap_gt_7"],
            "theta=0 mutation still isolated (0,0,0,7); the test cannot fail")

    report = {
        "status": "PASS",
        "placement_claimed": False,
        "U_derived": False,
        "V_derived": False,
        "L": L,
        "theta0": "12/5",
        "pi_enclosure_open": {"lo": "1979/630", "hi": "22/7", "strict": True},
        "exp_i_theta_equals_1": False,
        "exp_i_theta_is_L8_character": False,
        "eighth_root_separations": eighth,
        "flat_kernel": "constants, simple, eigenvalue 0",
        "flat_first_shell_modes": flat_shell_modes,
        "substitutions": {
            "S_gibbs": {
                "kind": "owned diagnostic, replayed",
                "orbit": gibbs["selected_orbit"],
                "gap_gt_7": True,
                "orbits": gibbs["orbits"],
                "modes": gibbs["modes"],
                "spectral_bloch_tuple": list(four_tuple),
                "spectral_tuple_equals_orbit": False,
                "kernel_property_broken": "exact support",
                "preparation_changes": True,
                "note": "The orbit is an exposed face of the V-moment polytope. It is not the kernel and not the spectral ground tuple of the Bloch defect.",
            },
            "S_seam": {
                "kind": "seam-local holonomy on one role",
                "lambda_min": dump_lam(seam_min),
                "residual": dump_lam(seam_res),
                "kernel_nontrivial": False,
                "rayleigh_on_constant": dump_lam(seam_on_constant),
                "ground_mass_on_flat_shell": dump_lam(seam_shell),
                "ground_mass_on_constants": dump_lam(seam_const),
                "R_ground": dump_lam(R_seam_ground),
                "ground_price_equals_bloch_ground_price": True,
                "spectrum_distance_to_bloch": dump_lam(spectrum_gap),
                "limit_projector_equals_flat_first_shell": False,
                "kernel_property_broken": "nontrivial exact annihilation",
                "preparation_changes": True,
                "note": "The defect spectrum matches the uniform Bloch spectrum because both shifts are single L-cycles with weight product h. The ground vector does not. Equal price is not equal preparation.",
            },
            "S_bloch_one": {
                "kind": "uniform per-step phase on one role",
                "minimizing_fourier_index": int(bloch_kmin),
                "lambda_min": dump_lam(bloch_formula[0][0]),
                "kernel_nontrivial": False,
                "ground_is_constant": bool(bloch_kmin == 0),
                "ground_in_flat_first_shell": False,
                "rayleigh_on_constant": dump_lam(bloch_on_constant),
                "constant_price_differs_from_seam": True,
                "R_ground": dump_lam(R_bloch_ground_one),
                "kernel_property_broken": "exact annihilation of the phase-constant sector",
                "preparation_changes": True,
                "index_is_not_a_placement": True,
            },
            "S_bloch_four": {
                "kind": "same uniform phase on all four roles",
                "spectral_tuple": list(four_tuple),
                "equals_diagnostic_orbit": False,
                "equals_flat_first_shell_tuple": False,
                "kernel_property_broken": "joint kernel equals the phase-constant sector",
                "preparation_changes": True,
                "tuple_is_not_a_placement": True,
            },
            "S_eigen": {
                "kind": "flat cycle, defect against exp(i*12/5)",
                "minimizing_fourier_index": int(eigen_kmin),
                "lambda_min": dump_lam(eigen_formula[0][0]),
                "kernel_nontrivial": False,
                "ground_in_flat_kernel_or_shell": False,
                "R_ground": dump_lam(R_eigen_ground),
                "kernel_property_broken": "exact annihilation",
                "preparation_changes": True,
                "index_is_not_a_placement": True,
            },
            "S_snap": {
                "kind": "nearest 8th root used as the defect target",
                "snapped_index": int(snap_k),
                "kernel_is_phase_constant": False,
                "kernel_mode": int(snap_k),
                "new_positive_shell": sorted(snap_neighbors),
                "old_shell_rayleigh_by_mode": {str(k): dump_lam(v) for k, v in old_shell_prices.items()},
                "old_shell_is_one_price_level": False,
                "new_shell_rayleigh": dump_lam(new_shell_price),
                "kernel_property_broken": "phase-constancy",
                "preparation_changes": True,
                "snap_is_not_a_placement": True,
            },
            "S_phase": {
                "kind": "global phase of the state",
                "rayleigh_difference": "0",
                "kernel_changes": False,
                "preparation_changes": False,
                "kernel_property_broken": None,
                "rejection": "inert: the kernel is not a state-phase",
            },
            "S_price": prices | {
                "kind": "replace the quadratic value by 12/5",
                "preparation_state_changes": False,
                "kernel_property_broken": "zero locus of R",
                "rejection": "neither the kernel value 0 nor the first-shell value equals 12/5",
            },
            "S_rename": {
                "kind": "keep the flat defect and call the angle placed",
                "flat_kernel_nontrivial": True,
                "theta_defect_kernel_nontrivial": False,
                "preparation_changes": False,
                "kernel_property_broken": None,
                "rejection": "the history still excludes ker(K_0), which is not the empty theta-eigenvalue kernel",
            },
        },
        "necessary_kernel_property": {
            "name": "nontrivial exact annihilation by the same defect the preparation diagonalizes: the kernel is the phase-constant sector",
            "sufficient_for_placement": False,
            "scope": "L=8 named substitutions above; not a universal quantifier over all operators",
            "reopening_hook": "A defect whose kernel is trivial or nonconstant, but whose kernel-excluding history nevertheless returns the flat first-shell projector and the flat shell price, would reopen the claim that every loss of this property changes the preparation.",
        },
        "mutations": {
            "seam_holonomy_1_equals_flat_shift": True,
            "theta_0_does_not_isolate_orbit_0007": True,
        },
    }
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print("PASS_TZ_D")
    print("bloch_kmin", bloch_kmin, "eigen_kmin", eigen_kmin, "four_tuple", four_tuple)
    print("seam_min", dump_lam(seam_min), "seam_shell_mass", dump_lam(seam_shell), "seam_const", dump_lam(seam_const))
    print("gibbs_orbit", gibbs["selected_orbit"], "spectral", four_tuple)
    print("R_flat_shell", dump_lam(R_flat_shell))
    print("R_seam", dump_lam(R_seam_ground))
    print("R_bloch", dump_lam(R_bloch_ground_one))
    print("R_eigen", dump_lam(R_eigen_ground))


def gibbs_replay(theta):
    """Replay of the owned separating-functional test, plus the spectral tuple."""
    iv = mp.iv
    iv.dps = 25
    L_iv = 8
    th = iv.mpf(mp.nstr(mp.mpf(theta), 40))
    re = [L_iv * (iv.cos((2 * iv.pi * k + th) / L_iv) - 1) for k in range(L_iv)]
    im = [L_iv * iv.sin((2 * iv.pi * k + th) / L_iv) for k in range(L_iv)]

    def energy(ks):
        A = sum(re[k] ** 2 + im[k] ** 2 for k in ks)
        Sre = sum(re[k] for k in ks)
        Sim = sum(im[k] for k in ks)
        return iv.mpf(4) / 5 * A + (Sre * Sre + Sim * Sim) / 5

    chosen = (0, 0, 0, 7)
    E0 = energy(chosen)
    modes = 0
    orbits = 0
    gap_ok = True
    worse = None
    for ks in itertools.combinations_with_replacement(range(8), 4):
        mult = math.factorial(4)
        for n in Counter(ks).values():
            mult //= math.factorial(n)
        modes += mult
        orbits += 1
        if ks == chosen:
            continue
        gap = energy(ks) - E0
        if not (gap > iv.mpf(7)):
            gap_ok = False
            worse = ks
            break
    if gap_ok:
        require(modes == 4096 and orbits == 330, (modes, orbits))
    # spectral Bloch tuple at this theta, from the same angle, independent matrix path
    if isinstance(theta, mp.mpf) and theta == 0:
        spectral = [0, 0, 0, 0]
    else:
        formulas = []
        th_m = mp.mpf(mp.nstr(theta, 40)) if not isinstance(theta, mp.mpf) else theta
        for k in range(8):
            formulas.append((abs(mp.exp(mp.j * (th_m + 2 * mp.pi * k) / 8) - 1) ** 2, k))
        formulas.sort()
        spectral = [formulas[0][1]] * 4
    return {
        "selected_orbit": list(chosen),
        "selected_is_unique_gap_gt_7": gap_ok and worse is None,
        "first_failure": None if worse is None else list(worse),
        "orbits": orbits,
        "modes": modes,
        "spectral_tuple": spectral,
        "E0": str(E0),
    }


if __name__ == "__main__":
    try:
        main()
    except Fail as exc:
        print("FAIL_TZ_D", exc)
        raise SystemExit(1)
