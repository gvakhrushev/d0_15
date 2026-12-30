"""Pinned CORE13 inputs and measurement perturbations for the unmodified owner."""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import linecache
import math
import sys
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch

if not __debug__:
    raise SystemExit("CORE13 relies on the original assertions. Run without -O or -OO.")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PDG = HERE.parent
DATA = PDG / "data/mass_width_2025.mcd"
OWNER = ROOT / "04_CERTIFICATES/vp_core13_shell_geometry_passport.py"
GRID = PDG / "coverage/exact_grid.py"
PROTOCOL = PDG / "core13_geometry_protocol.json"
MANIFEST = PDG / "pdg_dataset_manifest.json"
PINS = {
    OWNER: "0059f76a614bf85b9c5af0d2386177ee416f916a33761a8dced7ebd0a8802bd0",
    GRID: "9f2fb7659e16d79df28f9c091667974d1eec03aedf5d0f086425b0bf237c756b",
    PROTOCOL: "f11498845c5ce4a41993c9bf22bc4e947355983784d4b6a7b76d37df659dfe42",
    MANIFEST: "1cbba36dcee8826101090b7a544c6cf8cb8a7313784adf8d3e53b49fdb597aba",
    DATA: "7073c02222f08c19f5c40e422c5a54e9f9a75622b9e10b1b64096144e262d4b5",
}
IDS = (0, 5, 1, 15, 24, 13, 3, 4, 23, 11, 2, 6, 25)
GROUPS = {"A": [1, 2, 3, 10, 11], "B": [4, 5, 8, 9], "C": [2, 3, 12, 13]}
CORNERS = [(4183, "4.70"), (4184, "4.70"), (4183, "4.65"), (4184, "4.65")]
MIXED = [{5: 4184, 1: "4.769"}, {5: 4184, 1: "4.769", 6: 172850, 25: 125300}]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pinned(path):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == PINS[path], "SHA-256 mismatch " + path.name)
    return data


def module(path, name):
    pinned(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def mass_table(text):
    """Read decimal fields directly by the fixed-column specification in the PDG header."""
    result = {}
    for row in text.splitlines():
        if not row.strip() or row.startswith("*"):
            continue
        for pid in map(abs, map(int, row[:32].split())):
            if pid not in IDS[1:]:
                continue
            require(pid not in result, "duplicate fundamental PDGID")
            m, pos, neg = [F(row[i:j].strip()) * 1000 for i, j in ((33, 51), (52, 60), (61, 69))]
            require(m > pos > 0 and neg == -pos, "expected symmetric quoted errors")
            result[pid] = (m, pos)
    require(set(result) == set(IDS[1:]), "missing fundamental mass")
    return result


def inputs():
    manifest = json.loads(pinned(MANIFEST))
    require(ROOT / manifest["expected_data_path"] == DATA and manifest["sha256"] == PINS[DATA], "data link")
    protocol = json.loads(pinned(PROTOCOL))
    require(protocol["fundamental_pdgids"] == sorted(IDS[1:])
            and protocol["legacy_core_pdgids"] == [12, *IDS[1:]]
            and protocol["shell_defs"] == GROUPS, "frozen node labels")
    table = mass_table(pinned(DATA).decode())
    require(table[1] == (F("4.70"), F("0.07")) and table[5] == (4183, 7), "units")
    owner = module(OWNER, "_core13_owner")
    grid = module(GRID, "_core13_grid")
    rows = owner.parse_mcd(DATA)
    require(sorted(abs(rec.pdgid) for rec in rows if abs(rec.pdgid) in IDS[1:]) == sorted(IDS[1:]),
            "owner multiplicity")
    require(all(rec.mass_gev == float(table[abs(rec.pdgid)][0]/1000)
                for rec in rows if abs(rec.pdgid) in table), "owner parsing")
    return owner, grid, table


class PerturbedTable:
    """Transient table for counterfactual parser tests. Only the mass field may change."""

    def __init__(self, table, changes, reverse):
        lines = pinned(DATA).decode().splitlines()
        pending = dict(changes)
        for j, line in enumerate(lines):
            if line.startswith("*") or not line.strip():
                continue
            ids = list(map(abs, map(int, line[:32].split())))
            for pid in ids:
                if pid in pending:
                    value = pending.pop(pid)
                    m, err = table[pid]
                    require(ids == [pid] and abs(F(value)-m) <= err, "inadmissible perturbation")
                    field = str(Decimal(str(value)).scaleb(-3))
                    require(len(field) <= 18 and F(field)*1000 == F(value), "field width or units")
                    lines[j] = line[:33] + field.ljust(18) + line[51:]
        require(not pending, "unapplied perturbation")
        self.text = "\n".join(reversed(lines) if reverse else lines)
        after = mass_table(self.text)
        require(after == {pid: (F(changes.get(pid, m)), e) for pid, (m, e) in table.items()},
                "unexpected table difference")

    def read_text(self, **kwargs):
        return self.text


def replay(owner, table, changes=None, *, reverse=False):
    """Exercise run_certificate itself. Accept a failure only at its specific v test."""
    parse, fit = owner.parse_mcd, owner.fit_circle_ls
    data = DATA if changes is None and not reverse else PerturbedTable(table, changes or {}, reverse)
    radii, coordinates = [], {}
    log = io.StringIO()

    def read(path):
        require(path == DATA, "unexpected owner input")
        return parse(data)

    def observe(x, y):
        group = list(GROUPS.values())[len(radii)]
        require(len(group) == len(x) == len(y), "group length")
        for i, xx, yy in zip(group, x, y):
            pt = (int(xx), float(yy))
            require(xx == int(xx) and coordinates.setdefault(i, pt) == pt, "shared nodes")
        matrix = owner.np.column_stack((2*x, 2*y, owner.np.ones_like(x)))
        require(owner.np.linalg.matrix_rank(matrix) == 3, "binary rank")
        answer = fit(x, y)
        radii.append(answer[-1])
        return answer

    passed = False
    with contextlib.redirect_stdout(log), patch.object(owner, "parse_mcd", read), \
            patch.object(owner, "fit_circle_ls", observe):
        try:
            owner.run_certificate()
            passed = True
        except AssertionError as exc:
            trace = exc.__traceback__
            while trace.tb_next:
                trace = trace.tb_next
            statement = linecache.getline(str(OWNER), trace.tb_lineno).strip()
            if trace.tb_frame.f_code is not owner.run_certificate.__code__ or \
                    statement != "assert 0.5 < ratioC < 1.5":
                raise
    require(len(radii) == 3 and passed == (owner.PASS_TOKEN in log.getvalue()), "owner exit")
    a, b, c = radii
    scale = b/owner.PHI**2
    u, v = a/(owner.PHI**4*scale), c/(owner.PHI**6*scale)
    require(0.5 < u < 1.5 and passed == (0.5 < v < 1.5), "owner inequalities")
    return dict(pair=[coordinates[i][0] for i in (2, 3)], radii=radii, u=u, v=v,
                passed=passed, coordinates=coordinates)


def trials(owner, table):
    stock = replay(owner, table)
    cases = [{5: b, 1: d} for b, d in CORNERS] + MIXED
    answers = [replay(owner, table, change) for change in cases]
    require(stock == answers[0], "central decimal transcription")
    require([a["passed"] for a in answers] == [True, True, True, False, False, True], "corner decisions")
    for change, answer in zip(cases, answers):
        require(answer == replay(owner, table, change, reverse=True), "row order dependence")
    return cases, answers


def selector(owner, gev):
    winner = owner.fit_lattice_log10(math.log10(1000*gev))
    return winner.n, winner.k, winner.kappa


def adjacent(owner, center_mev, left, right):
    """Locate an actual transition in this process, starting near the real boundary."""
    x = float(center_mev)/1000
    start = selector(owner, x)
    require(start in (left, right), "unexpected transition")
    toward = math.inf if start == left else 0.0
    for _ in range(256):
        y = math.nextafter(x, toward)
        if selector(owner, y) != start:
            a, b = sorted((x, y))
            require(selector(owner, a) == left and selector(owner, b) == right,
                    "neighbours select other representations")
            return [a, b]
        x = y
    raise ValueError("no local transition")


def machine_controls(owner):
    lower, upper, d_low, d_high = [adjacent(owner, *args) for args in (
        (4183.383618513217, (0, 10, 34), (16, -8, 3)),
        (4185.501956987409, (16, -8, 3), (0, 12, 13)),
        (4.651965874753792, (11, -16, 5), (-7, 11, 3)),
        (4.768339409096548, (-7, 6, 34), (9, -12, 3)),
    )]
    probes = [g for pair in (lower, upper, d_low, d_high) for g in pair] + [0.004667, 0.004670]
    codes = [selector(owner, g) for g in probes]
    # Lattice row order, independently of the MCD row order.
    with patch.object(owner, "BASIS", owner.BASIS[::-1]):
        require(codes == [selector(owner, g) for g in probes], "basis order dependence")
    repeats = [(4, -4, 2), (5, -4, 1), (2, -4, 8)]
    logs = {str((n, k, c)): value.hex() for n, k, c, value, cost in owner.BASIS
            if (n, k, c) in repeats}
    require(len(logs) == 3 and all(code in repeats for code in codes[-2:]), "repeated value")
    return dict(gev_transitions=[lower, upper, d_low, d_high], repeated_logs=logs,
                repeated_codes=codes[-2:])


def serialization(owner, table, cells):
    """Two 18-column decimal GeV fields on opposite sides of each exact b switch."""
    examples = []
    for values, expected in [(("4183.3836185132169", "4183.3836185132170"), [0, 16]),
                             (("4185.5019569874093", "4185.5019569874094"), [16, 0])]:
        masses, fits = [], []
        for value in values:
            change = {5: value, 1: "4.65"}
            field = PerturbedTable(table, change, False)
            record, = [r for r in owner.parse_mcd(field) if r.pdgid == 5]
            z = record.mass_gev
            lo = (F(z)+F(math.nextafter(z, 0.0)))/2
            hi = (F(z)+F(math.nextafter(z, math.inf)))/2
            require(lo < F(value)/1000 < hi, "rounding cell")
            masses.append(z)
            fits.append(replay(owner, table, change))
        branches = [abs(cells.choose(cells.indices(F(x)))[0]) for x in values]
        require(branches == expected and abs(cells.choose(cells.indices(F("4.65")))[0]) == 11,
                "exact switch inside rounding cell")
        require(masses[0] == masses[1] and fits[0] == fits[1], "rounded owner identity")
        examples.append(dict(b_mev=values, shared_gev=masses[0].hex(), exact_b=branches,
                             actual_b=fits[0]["pair"][0], actual_v=fits[0]["v"], passed=fits[0]["passed"]))
    return examples
