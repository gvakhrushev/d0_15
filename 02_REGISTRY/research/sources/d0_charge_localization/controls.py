"""Exact witness checks for Book 04 §04.11. Python 3.9+, standard library.

These finite substitutions exercise the hypotheses of Application.lean.
They neither prove the all-rational classification nor assign physical states.
"""

from fractions import Fraction as F


def require(condition, message):
    if not condition:
        raise ValueError(message)


def row(*values, unit=1):
    return tuple(F(x, unit) for x in values)


# Left-handed order q, u^c, d^c, l, e^c, nu^c. Integer numerators are literal.
Y = row(1, -4, 2, -3, 6, 0, unit=6)
BL = row(1, -1, -1, -3, 3, 3, unit=3)
SWAPPED = row(1, 2, -4, -3, 6, 0, unit=6)
ALT = row(1, 2, -4, -3, 0, 6, unit=6)
MULT = (6, 3, 3, 2, 1, 1)
SITES = range(33)
ZONES = (range(9), range(9, 20), range(20, 33))
ZERO = row(0, 0, 0)


def combo(a, b):
    return tuple(a * y + b * t for y, t in zip(Y, BL))


def anomalies(x):
    q, u, d, lepton, _, _ = x
    return {
        "grav": sum(m * v for m, v in zip(MULT, x)),
        "SU2": 3 * q + lepton,
        "SU3": 2 * q + u + d,
        "cubic": sum(m * v**3 for m, v in zip(MULT, x)),
    }


def zone(i):
    return 0 if i < 9 else 1 if i < 20 else 2


ADJ = tuple(tuple(int(zone(i) != zone(j)) for j in SITES) for i in SITES)


def rank(matrix):
    """Rational elimination without relying on the distinguished tag positions."""
    rows = [list(map(F, r)) for r in matrix]
    k = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(k, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[k], rows[pivot] = rows[pivot], rows[k]
        for i in range(k + 1, len(rows)):
            if rows[i][j]:
                scale = rows[i][j] / rows[k][j]
                rows[i] = [x - scale * y for x, y in zip(rows[i], rows[k])]
        k += 1
    return k


def prepare(x, *, spill=False):
    """A freely chosen tagged witness, with an optional extra unit at site 9."""
    states = [[F(0)] * 33 for _ in range(6)]
    for i, charge in enumerate(x):
        states[i][0] = charge - 1
        states[i][i + 1] = F(1)
    if spill:
        states[5][9] += 1
    require(rank(states) == 6, f"dependent states for {x}")
    profiles, kernels = [], []
    for i, v in enumerate(states):
        sums = tuple(sum(v[j] for j in z) for z in ZONES)
        require(sums == (x[i], int(spill and i == 5), 0), f"profile {i} for {x}")
        # Form all 33 adjacency equations directly, separately from the zone sums.
        product = tuple(sum(a * w for a, w in zip(line, v)) for line in ADJ)
        expected = tuple(sum(sums) - sums[z] for z, sites in enumerate(ZONES) for _ in sites)
        require(product == expected, f"adjacency action on label {i} for {x}")
        kernels.append(not any(product))
        profiles.append(sums)
    return tuple(profiles), kernels[5]


def first(p):
    return p[0]


def read(sample, probe=first):
    return tuple(map(probe, sample[0]))


def fits(sample, x, probe=first):
    return sample[1] and probe(ZERO) == 0 and read(sample, probe) == x


def check_preparations():
    require(rank(ADJ) == 3 and set(map(sum, ADJ)) == {20, 22, 24}, "K(9,11,13)")
    reference = prepare(Y)
    twice = combo(2, 0)
    require(fits(reference, Y) and not fits(reference, twice), "fixed labels and probe")
    require(fits(prepare(twice), twice), "free state variation")
    require(fits(reference, twice, lambda p: 2 * p[0]), "gain variation")
    require(fits(prepare(SWAPPED), SWAPPED), "other neutral line")
    # Every combo has b=X[5], a=X[4]-X[5], leaving no further freedom.
    require(combo(SWAPPED[4] - SWAPPED[5], SWAPPED[5]) != SWAPPED, "unexpected plane fit")
    require(ALT == combo(-1, 1) and not any(anomalies(ALT).values()), "charged alternative")
    require(ALT == tuple(Y[i] for i in (0, 2, 1, 3, 5, 4)), "double swap")
    require(not fits(reference, ALT), "fixed labels lost")

    charged = prepare(ALT)
    require(read(charged) == ALT and not charged[1] and first(ZERO) == 0, "drop kernel")
    spill = prepare(Y, spill=True)
    require(read(spill) == Y and not spill[1] and spill[0][5] == (0, 1, 0), "missed spill")
    shifted = prepare(tuple(x - 1 for x in ALT))

    def affine(p):
        return p[0] + 1

    require(shifted[1] and read(shifted, affine) == ALT and affine(ZERO) != 0, "drop zero")
    missing = prepare(ALT[:5] + (F(0),))
    require(missing[1] and read(missing)[:5] == ALT[:5] and read(missing)[5] != ALT[5],
            "drop sixth comparison")
    print("K(9,11,13) rank 3, six independent states per sample. Fixed probe rejects 2Y and ALT.")


def check_sign():
    for x in (Y, SWAPPED, combo(2, 0), combo(-1, 0), combo(0, 0), row(0, 1, -1, 0, 0, 0)):
        sample = prepare(x)
        require(fits(sample, x) and not any(anomalies(x).values()), f"neutral witness {x}")
        q, u, _, _, _, nu = read(sample)
        require(nu == 0 and (q * u < 0) == (q != 0 and x == combo(6 * q, 0)),
                f"strict sign for {x}")
        if q == F(1, 6):
            require((u < 0) == (x == Y), f"calibrated sign for {x}")
    require(sorted(Y) == sorted(SWAPPED) and Y[1] < 0 < SWAPPED[1], "label separation")

    # Restrict attention to this pair. Exactly the projections containing
    # at least one of 1,2 distinguish it. In particular 0,3,5 do not.
    for mask in range(64):
        labels = [i for i in range(6) if mask & (1 << i)]
        differs = any(Y[i] != SWAPPED[i] for i in labels)
        require(differs == (1 in labels or 2 in labels), f"label projection {labels}")

    # The candidate Y satisfies the anomaly equations. Its three checked
    # coordinates do not force the unchecked readings to agree with it.
    for i in (2, 3, 4):
        sample = prepare(Y[:i] + (F(0),) + Y[i + 1:])
        observed = read(sample)
        different = [j for j in range(6) if observed[j] != Y[j]]
        require(sample[1] and different == [i] and not fits(sample, Y), f"hidden label {i}")
        require(any(anomalies(observed).values()), f"unexpected anomaly-free change of {i}")

    x = combo(F(1, 3), F(1, 3))
    require(not any(anomalies(x).values()) and x[0] == Y[0] and x[3] == Y[3]
            and x[0] * x[1] < 0 and x[5] == F(1, 3), "drop neutrality")
    print("Strict sign distinguishes Y and SWAPPED. Labels 0,1,5 alone do not certify a full fit.")


def check_omissions():
    # Check the gravitational equation explicitly even with a missing test.
    # Residuals below are given before scaling the rows to q = 1/6.
    witnesses = (
        ("SU2", (1, -1, -1, 0, 0, 0), 3),
        ("SU3", (12, -31, 40, -36, -27, 0), 33),
        ("cubic", (1, -1, -1, -3, 6, 0), 162),
    )
    for omitted, raw, residual in witnesses:
        factor = 6 * raw[0]
        x = row(*raw, unit=factor)
        require(x != Y and x[0] == F(1, 6) and x[1] < 0 and fits(prepare(x), x),
                f"localization and calibration without {omitted}")
        errors = {key: value for key, value in anomalies(x).items() if value}
        expected = F(residual, factor**(3 if omitted == "cubic" else 1))
        require(errors == {omitted: expected}, f"wrong residuals {errors}")
        print(f"Omit {omitted} only. Its residual is {expected} on {raw}/{factor}.")


def check_real_exception():
    """Use the real row (1,-1,-1,-3,0,0)/6 with e^c replaced by c = ∛(1/4).

    For a rational c, the reduced denominator of c³ must be a perfect cube.
    Here the denominator is 4. This real example therefore cannot be used
    against neutral_anomalies over the rationals. The general rational
    argument uses Fermat's theorem for cubes in Lean.
    """
    base = row(1, -1, -1, -3, 0, 0, unit=6)
    q, u, _, _, e, nu = base
    residual = anomalies(base)
    require(q * u < 0 and e == nu == residual["SU2"] == residual["SU3"] == 0,
            "real example lost a retained equation")
    # Only the two residuals below change, by c³ and c respectively.
    cube = F(1, 4)
    left, right = 4 * q + u, 2 * q - u
    require(left**3 + right**3 == cube == -residual["cubic"], "real cubic equation")
    require(1**3 < cube.denominator < 2**3, "denominator must not be a cube")
    require(F(1, 2)**3 < cube < (-residual["grav"])**3 == 1, "real gravity residual")
    print("Real extension only. c^3=1/4, 1/2<c<1, gravitational residual c-1<0.")


if __name__ == "__main__":
    check_preparations()
    check_sign()
    check_omissions()
    check_real_exception()
