#!/usr/bin/env python3
"""Paired command records, equations (219)-(221), (242)-(243) in ONE_COMPARISON_RU.md.

No raw input or answer is needed. Each row is one disjoint pair of
independent runs of the same preparation. Prespecify h, K and the number
of pairs. The calculation cannot establish the experimental assumptions.
"""
import argparse
import csv
from fractions import Fraction as F
from math import isqrt
import sys

from check_observations import Golden as G, ONE, PHI

UNIT = 10**6


def power(n):
    """phi**n in Q[p]. Only nonnegative exponents are needed."""
    if n < 0:
        raise ValueError("negative power")
    out, factor = ONE, PHI
    while n:
        if n % 2:
            out *= factor
        factor *= factor
        n //= 2
    return out


def data(file, height, states, deadlines):
    rows = csv.reader(file, strict=True)
    fields = ["same_old", "same_word", "ticks"]
    if deadlines:
        fields.insert(1, "late_count")
    if next(rows, None) != fields:
        raise ValueError("нужны столбцы " + ",".join(fields))
    n = constant = exact = over = 0
    for i, row in enumerate(rows, 2):
        if deadlines:
            if (len(row) != 4 or row[0] not in {"0", "1"}
                    or row[1] not in {"0", "1", "2"}):
                raise ValueError(f"строка {i}, нужны бит совпадения и число пропусков 0, 1 или 2")
            late = int(row.pop(1))
            if late:
                if row[1:] != ["", ""] or (states == 1 and row[0] != "1"):
                    raise ValueError(f"строка {i}, неверная метка или заполнены поля при пропуске")
                constant += late if row[0] == "1" else 1
                n += 1
                continue
        if (len(row) != 3 or row[0] not in {"0", "1"} or row[1] not in {"0", "1"}
                or row[2] not in {str(height), str(height+1)}):
            raise ValueError(f"строка {i}, нужны два бита и длительность h либо h+1")
        old, word, ticks = map(int, row)
        if states == 1 and not old:
            raise ValueError(f"строка {i}, заявлено только одно старое состояние")
        n += 1
        constant += 1-old
        exact += old*word*int(ticks == height)
        over += old*word*int(ticks == height+1)
    if not n:
        raise ValueError("нет пар испытаний")
    return n, constant, exact, over


def first_true(test, ceiling):
    """Find the first true point of an increasing predicate, including zero."""
    lo, hi = -1, ceiling
    if not test(hi):
        raise ArithmeticError("неверная верхняя граница")
    while hi-lo > 1:
        mid = (lo+hi)//2
        if test(mid):
            hi = mid
        else:
            lo = mid
    return hi


def bounds(n, estimate, cap, risk, states, height, deadlines=False):
    """Invert n*risk*(estimate-x)^2 <= x*(cap-x), with x = 1 + A."""
    def outside(x):
        d = estimate-x
        return G(n*risk)*d*d > x*(cap-x)

    if outside(ONE) and estimate < ONE:
        return None  # confidence set does not meet the model x >= 1

    def x_at(q):
        return ONE + G(F(q, UNIT))

    # cap.a and cap.b are nonnegative integers and p < 1.
    ceiling = (cap.a+cap.b)*UNIT
    lower = first_true(lambda q: x_at(q) >= estimate or not outside(x_at(q)), ceiling)
    upper = first_true(lambda q: x_at(q) > estimate and outside(x_at(q)), ceiling)
    low = max(0, lower-1)
    root = isqrt(states*upper*UNIT)
    if root*root < states*upper*UNIT:
        root += 1
    tv = min(UNIT, (root+1)//2)
    gain = min((height+1)*UNIT, (17*root+7)//8)
    if deadlines:
        # For subprobabilities the missing mass contributes too. Use
        # D_phi <= (h+1) * TV / (1 - 1/cap) only for an eventual full word.
        tv = min(UNIT, root)
        gain = first_true(
            lambda q: G(q)*(cap-ONE) >= G((height+1)*tv)*cap or q == (height+1)*UNIT,
            (height+1)*UNIT)
    return low, upper, tv, gain, outside(ONE)


def measure(file, height, states, risk, deadlines=False):
    if height < 1 or states < 1 or not 0 < risk < 1:
        raise ValueError("нужны h ≥ 1, K ≥ 1 и риск между 0 и 1")
    n, constant, exact, over = data(file, height, states, deadlines)
    base = power(height)
    cap = base*PHI
    estimate = (G(constant) + G(exact)*base + G(over)*cap)*G(F(1, n))
    return n, bounds(n, estimate, cap, risk, states, height, deadlines)


def decimal(q):
    return f"{q//UNIT}.{q%UNIT:06d}"


def batch(file, height):
    """All ordered pairs, diagonal included. No sampling model."""
    from collections import Counter
    if height < 1:
        raise ValueError("нужна цена среза h ≥ 1")
    rows = csv.reader(file, strict=True)
    if next(rows, None) != ["old", "word", "ticks"]:
        raise ValueError("нужны столбцы old,word,ticks")
    old, late, hits = Counter(), Counter(), Counter()
    for i, row in enumerate(rows, 2):
        if len(row) != 3 or not row[0].strip():
            raise ValueError(f"строка {i}, нужны непустая метка и два поля результата")
        y, w, ticks = row
        old[y] += 1
        if not w and not ticks:
            late[y] += 1
            continue
        if (not w or any(a not in "AB" for a in w)
                or not (ticks.isascii() and ticks.isdecimal())):
            raise ValueError(f"строка {i}, нужны полное слово из A, B и число тактов")
        cost = len(w)+w.count("B")
        if not cost-(1 if w[-1] == "A" else 2) < height <= cost:
            raise ValueError(f"строка {i}, слово не заканчивается на первом пересечении h")
        if int(ticks) < 2*cost:
            raise ValueError(f"строка {i}, нарушена нижняя цена двух чтений")
        if int(ticks) > 2*cost:
            late[y] += 1
        else:
            hits[y, w] += 1
    n = sum(old.values())
    if not n:
        raise ValueError("нет запусков")
    base = power(height)
    cap = base*PHI
    value = G(sum(k*(2*late[y]-k) for y, k in old.items()))
    for (_, w), k in hits.items():
        value += G(k*k)*(base if len(w)+w.count("B") == height else cap)
    value *= G(F(1, n*n))
    ceiling = (cap.a+cap.b)*UNIT
    hi = first_true(lambda q: G(F(q, UNIT)) >= value, ceiling)
    lo = hi-int(G(F(hi, UNIT)) != value)
    tv = first_true(lambda q: q == UNIT or G(F(q*q, UNIT*UNIT)) >= G(len(old))*value, UNIT)
    return n, len(old), sum(late.values()), lo, hi, tv


def main():
    cli = argparse.ArgumentParser(description="Парная проверка (219)–(221) или (242)–(243) для одного среза.")
    cli.add_argument("csv", help="файл с заголовком same_old,same_word,ticks или -")
    cli.add_argument("--height", type=int, required=True, help="цена среза h")
    cli.add_argument("--states", type=int,
                     help="верхняя граница K числа возможных старых состояний")
    cli.add_argument("--risk", help="риск ошибки интервала, например 1/20")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--batch", action="store_true", help="вся серия по (246), без допущения независимости")
    mode.add_argument("--deadlines", action="store_true",
                     help="считать все пропуски срока по столбцу late_count")
    args = cli.parse_args()
    try:
        if args.batch:
            if args.risk is not None or args.states is not None:
                cli.error("в режиме --batch число состояний берётся из серии, риск не задаётся")
            if args.csv == "-":
                result = batch(sys.stdin, args.height)
            else:
                with open(args.csv, newline="", encoding="utf-8-sig") as file:
                    result = batch(file, args.height)
            n, states, late, lo, hi, tv = result
            print(f"Серия из {n} запусков, состояний {states}, пропусков {late}.")
            print(f"Отклонение A в [{decimal(lo)}, {decimal(hi)}], вариация ≤ {decimal(tv)}.")
            print("Оценка только для данной серии. Перенос на будущие запуски не проверен.")
            return 0
        if args.states is None:
            cli.error("для пар укажите --states")
        risk = F(args.risk if args.risk is not None else "1/20")
        if args.csv == "-":
            n, result = measure(sys.stdin, args.height, args.states, risk, args.deadlines)
        else:
            with open(args.csv, newline="", encoding="utf-8-sig") as file:
                n, result = measure(file, args.height, args.states, risk, args.deadlines)
    except (OSError, csv.Error, ValueError, ZeroDivisionError) as exc:
        cli.error(str(exc))
    print(f"Пар {n}, глубина {args.height}, K ≤ {args.states}, риск ≤ {risk}.")
    if result is None:
        print("Интервал несовместим с моделью. Проверьте условия опыта и данные.")
        return 1
    lo, hi, tv, gain, excluded = result
    print(f"Отклонение A в [{decimal(lo)}, {decimal(hi)}].")
    if args.deadlines:
        print(f"Доля пропусков срока и полная вариация не выше {decimal(tv)} каждая.")
        print(f"Если запись всегда завершается и Info равна длине, средний разрыв Info − H ≤ {decimal(gain)} такта.")
    else:
        print(f"Полная вариация ≤ {decimal(tv)}, средний разрыв Info − H ≤ {decimal(gain)} такта.")
    if excluded:
        print("Нулевое отклонение исключено на данном уровне риска.")
    else:
        print("Нуль не исключён. Конечная выборка не доказывает точного равенства.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
