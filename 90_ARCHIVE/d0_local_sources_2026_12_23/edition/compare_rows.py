"""Повторный расчёт всех чисел CSV по файлам из черновика №478."""
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here/"draft-478/05_EXPERIMENTS/CausalIntervals"))
import check_price as c


def same(ok, where):
    if not ok:
        raise ArithmeticError(where)


def replay():
    with (here/"readings.csv").open(encoding="utf-8-sig", newline="") as f:
        data = list(csv.DictReader(f))
    sheet = {(x["profile"], int(x["study_row"]), int(x["side_in_study"])): x for x in data}
    same(len(data) == len(sheet) == 740, "Число строк")
    c.paper.mp.dps = 70
    n = 1024
    t = n**12 * isqrt(n)
    length = 16*t
    g = 288*c.PATHS*length**3*(n//16)**4
    cap = Q(9, 256)
    marks = c.clock.literal_retention()
    for kind in ("line", "transverse", "circle", "radiation", "extra"):
        base = c.issued_base(kind, n)
        raw = c.raw_rows(marks, base, n, t)
        counts, unit = c.signature_gaps(kind, n)
        table = list(c.study_order(raw))
        same(len(table) == 74, kind)
        for i, pair in enumerate(table):
            j = c.ORDER[i]
            reverse = i >= 26 and c.SIGNS[(i-26) % 6] < 0
            for s, v in enumerate(pair):
                key = (kind, i, 2*s-1)
                r = sheet.pop(key)
                delta = counts[i][s]
                same(int(r["clock_row"]) == j and int(r["reverse_basis"]) == reverse, key)
                same(v == (-raw[j][1-s] if reverse else raw[j][s]), key)
                same(g == int(r["group_size"]) and delta == int(r["signed_gap"]), key)
                same(v == Q(int(r["W_num"]), int(r["W_den"])) == Q(delta, g)*cap, key)
                a = c.inspect_gap(length, g, delta, refine=False, unit=unit)
                b = c.inspect_gap(length, g, delta, refine=True, unit=unit)
                same(a.marks == b.marks == int(r["interior_marks"]), key)
                same((a.calls, b.calls) == (int(r["calls_coarse"]), int(r["calls_refined"])), key)
                same(int(r["over_limit"]) == (abs(v) > cap) == (b.marks > 0), key)
                if b.marks:
                    same(b.minimum == b.maximum and b.sign*b.minimum == v/cap, key)
                else:
                    same(b.sign is None and b.minimum == 0 and b.maximum == 1, key)
        print(f"{kind}    совпали обе стороны всех 74 проб")
    same(not sheet, "Лишние строки")


if __name__ == "__main__":
    replay()
