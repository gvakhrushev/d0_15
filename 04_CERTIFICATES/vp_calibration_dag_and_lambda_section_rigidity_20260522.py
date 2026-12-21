#!/usr/bin/env python3
"""D0-METRO-002. Check Book 03 §§03.16–20 for the stated cycle and SI inputs."""
import json
import math
from pathlib import Path


BOOKS = Path(__file__).resolve().parents[1] / "01_BOOKS"
# Ordinary exponents of mass, length, time. With c,h fixed the energy power is a-b-d.
DIMENSIONS = {
    "rest energy": (1, 2, -2),
    "beta Q-value": (1, 2, -2),
    "decay rate": (0, 0, -1),
    "tick/time": (0, 0, 1),
    "line length": (0, 1, 0),
    "Planck length from depth": (0, 1, 0),
    "Newton bridge": (-1, 3, -2),
    "cross-section area": (0, 2, 0),
    "trace probabilities and entropy weights": (0, 0, 0),
}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def read_powers(book):
    """Match every named row in the unique scale table, without using line numbers."""
    header = "| object | formula | scale power |"
    require(book.count(header) == 1, "missing or duplicated scale table")
    rows = book.split(header)[1].strip().split("\n\n", 1)[0].splitlines()
    values = {}
    for row in rows[1:]:
        name, formula, power = (s.strip() for s in row.strip("|").split("|"))
        require(name not in values and formula, f"duplicate or empty row: {name}")
        values[name] = int(power)
    require(values == {k: a-b-d for k, (a, b, d) in DIMENSIONS.items()}, values)
    return [values[k] for k in DIMENSIONS]


def outputs(electron, slots, depth, extra_energy=1.0):
    """Use unit dimensionless factors. extra_energy perturbs only the beta sector."""
    c = 299792458
    h = 6.62607015e-34 / 1.602176634e-13  # MeV s
    energy = slots * electron
    time = h / energy
    length = c * time
    planck = length / depth
    return (energy, energy * extra_energy, 1/time, time, length, planck,
            planck**2 * c**3 / (h / (2 * math.pi)), length**2, 1.0)


def main():
    book = next(BOOKS.glob("BOOK_03_*.md")).read_text(encoding="utf-8")
    powers = read_powers(book)
    for path in BOOKS.glob("BOOK_*.md"):
        text = path.read_text(encoding="utf-8")
        require("\x0c" not in text and r"=\right)" not in text, f"broken LaTeX: {path}")

    phi = (1 + math.sqrt(5)) / 2
    delta0 = (math.sqrt(5) - 2) / 2
    cell = (math.sqrt(10)/20)**2 * delta0**3 / 24
    q_mass = 1/(1+delta0**3)
    pi0 = (6/5)*phi**2
    depth = 8 * phi**(9*11) * (1 + delta0/13)
    require(abs(delta0 - 1/(2*phi**3)) < 1e-15, "delta0")
    require(abs(cell - 1.7129710281803203e-06) < 1e-20, "I_B")
    require(abs(q_mass - 0.9983582475962778) < 1e-15, "q_mass")
    require(abs(pi0 - 3.141640786499874) < 1e-15, "pi0")
    require(math.isclose(depth, 3.951771012845559e+21, rel_tol=1e-14), "D_L")

    # Input graph rank and convention. Charge one turn, in each of two orientations.
    gamma, remainder = divmod(9 + 11 + 13 - 3, 3)
    forward = list(range(1, gamma + 1))
    slots = 2 * len(forward + forward[-2::-1])
    require(remainder == 0 and slots == 38, "two equal lists of visits with one turn each")
    electron = 0.5109989506917533  # frozen calibration in MeV
    base = outputs(electron, slots, depth)
    energy, time, length = base[0], base[3], base[4]
    for value, target in ((energy, 19.417960126286623), (time, 2.129815732459607e-22),
                          (length, 6.38502693521136e-14)):
        require(math.isclose(value, target, rel_tol=1e-15), (value, target))
    require(abs(length / time - 299792458.0) < 1e-3, "speed")
    require(abs(energy/38 - electron) < 1e-15, "electron slot")
    for s in (2, 3):
        scaled = outputs(s * electron, slots, depth)
        require(all(math.isclose(y/x, s**p, rel_tol=1e-13)
                    for x, y, p in zip(base, scaled, powers)), f"scale change {s}")
    # The physical rank claim is only about this table. A second scale changes
    # the beta row independently, giving a nonzero 2 x 2 minor on the first rows.
    extra = outputs(electron, slots, depth, extra_energy=2)
    second = [round(math.log2(y/x)) for x, y in zip(base, extra)]
    require(powers[0] * second[1] != powers[1] * second[0], "second scale undetected")
    status = "PASS_CALIBRATION_DAG_AND_LAMBDA_SECTION_RIGIDITY"
    print(json.dumps(dict(status=status, Lambda_act_MeV=energy, electron_rest_slot_MeV=energy/38,
                          tau0_seconds=time, ell0_meters=length, c_from_ell0_over_tau0=length/time,
                          I_B=cell, q_mass=q_mass, pi0=pi0, lambda_power_passport=powers,
                          nonzero_scale_rank=int(any(powers))), indent=2))
    print(status)


if __name__ == "__main__":
    main()
