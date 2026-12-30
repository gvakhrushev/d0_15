#!/usr/bin/env python3
"""A single 0/10 archive for all cuts of an ordered K(9,11,13) path.

Vertices 0..8, 9..19 and 20..32 are the three zones. The start vertex is
known on both sides. A layer of tape is finalized by the NEXT source block.
No approximation to the real Perron probabilities is used for a decision.
"""
import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache

SIZES = (9, 11, 13)
ZONE = tuple(i for i, size in enumerate(SIZES) for _ in range(size))
VERTICES = tuple(tuple(t for t in range(len(ZONE)) if ZONE[t] != i) for i in range(3))


def check_vertex(v):
    if not 0 <= v < len(ZONE):
        raise ValueError(f"Нет вершины {v}")
    return ZONE[v]


def block(j):
    if j < 1:
        raise ValueError("Первый блок имеет номер 1")
    return 4+j.bit_length()  # ceil(log_2(j+1)) = bit_length(j) for positive j


@lru_cache(maxsize=None)
def stop(j):
    return sum(block(i) for i in range(1, j+1))


@lru_cache(maxsize=None)
def fib(n):
    if n < 0:
        raise ValueError("Отрицательный индекс")
    a, b = 0, 1
    for digit in bin(n)[2:]:
        a, b = a*(2*b-a), a*a+b*b
        if digit == "1":
            a, b = b, a+b
    return a


def width(m):
    if m < 1:
        raise ValueError("Пустой список")
    lo, hi = -1, 2*m.bit_length()
    while hi-lo > 1:
        mid = (lo+hi)//2
        if fib(mid+1) >= m:
            hi = mid
        else:
            lo = mid
    return hi


@lru_cache(maxsize=None)
def counts(n):
    """Number of paths from a fixed vertex of each zone to a given zone."""
    rows = tuple(tuple(int(i == j) for j in range(3)) for i in range(3))
    for _ in range(n):
        agg = [sum(SIZES[i]*rows[i][j] for i in range(3)) for j in range(3)]
        rows = tuple(tuple(agg[j]-SIZES[i]*rows[i][j] for j in range(3)) for i in range(3))
    return rows


@lru_cache(maxsize=None)
def ticks(j):
    if j == 0:
        return 0
    return 6+width(max(map(sum, counts(stop(j))))*(j+1)**2)


def order_rank(zone, path):
    last = check_vertex(path[-1])
    rank = 0
    for i, vertex in enumerate(path):
        check_vertex(vertex)
        if ZONE[vertex] == zone:
            raise ValueError(f"Внутреннее ребро в зоне {zone}")
        n = len(path)-i-1
        rank += sum(counts(n)[ZONE[t]][last] for t in VERTICES[zone] if t < vertex)
        zone = ZONE[vertex]
    return last, rank


def order_unrank(zone, last, rank, n):
    if not 0 <= rank < counts(n)[zone][last]:
        raise ValueError("Неверный номер пути")
    out = []
    for left in range(n-1, -1, -1):
        for v in VERTICES[zone]:
            k = counts(left)[ZONE[v]][last]
            if rank < k:
                zone = ZONE[v]
                out.append(v)
                break
            rank -= k
        else:
            raise ArithmeticError("Нарушен подсчёт рёбер")
    return tuple(out)


def write_tape(n, s, t, rank):
    """n new bits; pending zero at the entrance (s) or exit (t)."""
    left = n-s-t
    if not 0 <= rank < fib(left+1):
        raise ValueError("Неверный номер ячейки")
    bits = ["0"*s]
    while left:
        if rank < fib(left):
            bits.append("0")
            left -= 1
        else:
            bits.append("10")
            rank -= fib(left)
            left -= 2
    return "".join(bits)+"1"*t


def read_tape(bits, s):
    if not bits or (s and bits[0] != "0") or set(bits)-{"0", "1"} or "11" in bits:
        raise ValueError("Невозможное продолжение ленты")
    t = int(bits[-1] == "1")
    result = 0
    pos, end = s, len(bits)-t
    while pos < end:
        if bits[pos] == "1":
            result += fib(end-pos)
            pos += 2
        else:
            pos += 1
    return t, result


@lru_cache(maxsize=None)
def rho_power(n):
    """Positive coordinates in the basis 1, rho, rho^2."""
    a, b, c = 1, 0, 0
    for _ in range(n):
        a, b, c = 2574*c, a+359*c, b
    return a, b, c


@lru_cache(maxsize=None)
def enclosure(bits):
    q = 1 << bits
    a, b = 21*q, 22*q
    while b-a > 1:
        x = (a+b)//2
        if x**3 < 359*x*q*q+2574*q**3:
            a = x
        else:
            b = x
    u, v = q, 2*q
    while v-u > 1:
        x = (u+v)//2
        if x*x < x*q+q*q:
            u = x
        else:
            v = x
    return F(a, q), F(b, q), F(u, q), F(v, q)


@lru_cache(maxsize=None)
def quota(j, origin, last, phase):
    """Number of cells of one kind promised to each source child.
    Endpoints are rational bounds. The exact value being rounded cannot
    be an integer: the cubic field contains no irrational quadratic.
    """
    a, b, c = rho_power(stop(j))
    m = ticks(j)+phase
    d = F(j+2, 2*j+2)

    def value(r, f, y):
        return d*(r+SIZES[origin])*(fib(m)*f+fib(m-1))/((y+SIZES[last])*(a+b*y+c*y*y))

    bits = 32
    while True:
        r, R, f, u = enclosure(bits)
        lo, hi = value(r, f, R), value(R, u, r)
        if lo//1 == hi//1:
            return lo//1+1
        bits *= 2


@dataclass(frozen=True)
class Row:
    last: int
    first_path: int
    size: int
    parent: int
    phase: int
    first_cell: int
    width: int


def packing(j, origin, zone, phase, bins):
    """First-fit in canonical order. Equal-size child sets use a single row.
    A child never straddles two parent cells or two outgoing phases.
    """
    remaining = counts(block(j))[zone]
    n = ticks(j)-ticks(j-1)
    last, rank = 0, 0
    for parent in range(bins):
        for t in (0, 1):
            capacity = fib(n-phase-t+1)
            used = 0
            while last < 3:
                if rank == remaining[last]:
                    last, rank = last+1, 0
                    continue
                size = quota(j, origin, last, t)
                fit = min(remaining[last]-rank, (capacity-used)//size)
                if not fit:
                    break
                yield Row(last, rank, fit, parent, t, used, size)
                rank += fit
                used += fit*size
            if last == 3:
                return
    raise ArithmeticError("Недостаточная вместимость следующего слоя")


def encode(start, vertices):
    """A finite preview is required; return only the tape already decided."""
    zone = origin = check_vertex(start)
    pending, bins, previous, j = 0, 1, None, 1
    while stop(j) <= len(vertices):
        path = vertices[stop(j-1):stop(j)]
        last, rank = order_rank(zone, path)
        for row in packing(j, origin, zone, pending, bins):
            if row.last == last and row.first_path <= rank < row.first_path+row.size:
                break
        else:
            raise ArithmeticError("Вход не получил ячейку")
        if previous is not None:
            n, s, base = previous
            yield write_tape(n, s, pending, base+row.parent)
        previous = (ticks(j)-ticks(j-1), pending,
                    row.first_cell+(rank-row.first_path)*row.width)
        zone, pending, bins = last, row.phase, row.width
        j += 1


def decode(start, tape):
    """No use of digits beyond the current completed layer."""
    zone = origin = check_vertex(start)
    phase, bins, parent, j = 0, 1, 0, 1
    while ticks(j) <= len(tape):
        t, rank = read_tape(tape[ticks(j-1):ticks(j)], phase)
        for row in packing(j, origin, zone, phase, bins):
            if row.parent == parent and row.phase == t:
                k = rank-row.first_cell
                if 0 <= k < row.size*row.width:
                    offset, parent = divmod(k, row.width)
                    break
        else:
            raise ValueError(f"В слое {j} выбран неиспользуемый адрес")
        yield order_unrank(zone, row.last, row.first_path+offset, block(j))
        zone, phase, bins = row.last, t, row.width
        j += 1


# The next reader is for the one-sided replay experiment. It has a
# continuous decoder on its domain. It needs no online choice of a tape.
@lru_cache(maxsize=None)
def price(n):
    return width(max(map(sum, counts(n))))


@lru_cache(maxsize=None)
def reserve(i, numerator, denominator, initial):
    """initial + ceil((numerator/denominator)*log_phi(i+1))."""
    if denominator <= 0 or min(i, numerator, initial) < 0:
        raise ValueError("Недопустимый запас")
    if i == 0:
        return 0
    goal = (i+1)**numerator
    lo, hi = -1, 2*goal.bit_length()
    while hi-lo > 1:
        k = (hi+lo)//2
        n = k*denominator
        # phi^n = F(n+1) + p F(n), 2p+1 = sqrt(5).
        f = fib(n)
        u = 2*(fib(n+1)-goal)-f
        if u >= 0 or u*u <= 5*f*f:
            hi = k
        else:
            lo = k
    return initial+hi


def deadline(i, clock):
    return price(i)+reserve(i, *clock)


def expand(a, b, d):
    if d < 0:
        # M^{-1} (a,b) = (b,a-b) for M = [[1,1],[1,0]].
        k = -d
        sign = (-1)**k
        return (sign*(fib(k-1)*a-fib(k)*b),
                sign*(fib(k+1)*b-fib(k)*a))
    if not d:
        return a, b
    return fib(d+1)*a+fib(d)*b, fib(d)*a+fib(d-1)*b


@lru_cache(maxsize=8192)
def shares(units, zone):
    """Round cumulative P10 fractions, preserving the exact integer total."""
    if units == 0:
        return (0,)*len(VERTICES[zone])
    left, right = (j for j in range(3) if j != zone)

    def take(n, other):
        # A proper cumulative interval is a multiple of q_left
        # or one minus a multiple of q_right. Each q is irrational.
        if n == 0:
            return 0
        k = n*units
        bits = 32
        while True:
            lo, hi, _, _ = enclosure(bits)
            low = k*(hi+SIZES[zone])/(hi*(hi+SIZES[other]))
            high = k*(lo+SIZES[zone])/(lo*(lo+SIZES[other]))
            if low//1 == high//1:
                return low//1
            bits *= 2

    ends = [take(i, left) for i in range(SIZES[left]+1)]
    ends.extend(units-1-take(i, right) for i in range(SIZES[right]-1, 0, -1))
    ends.append(units)
    return tuple(b-a for a, b in zip(ends, ends[1:]))


def precision(a):
    """Largest k with F(k+2) <= a / 256."""
    if a < 256:
        raise ValueError("Для разбиения осталось слишком мало ячеек")
    k = 0
    while 256*fib(k+3) <= a:
        k += 1
    return k


def split_cells(zone, a, b):
    """Subdivide both integer counts with small error in a + p b."""
    if not (b <= a <= 2*b):
        raise ValueError("Недопустимое соотношение двух видов ячеек")
    k = precision(a)
    x, y = expand(a, b, k)
    return tuple(expand(u, v, -k) for u, v in zip(shares(x, zone), shares(y, zone)))


def old_encode(start, path, clock, final_phase=0, final_rank=0):
    """One witness for a finite path. Only the decoder must respect deadlines."""
    zone = check_vertex(start)
    cells = (1, 0)
    steps = []
    for i, v in enumerate(path, 1):
        d = deadline(i, clock)-deadline(i-1, clock)
        offset = (0, 0)
        children = split_cells(zone, *expand(*cells, d))
        for vertex, size in zip(VERTICES[zone], children):
            if vertex == v:
                steps.append((d, cells[0], offset))
                cells, zone = size, ZONE[v]
                break
            offset = offset[0]+size[0], offset[1]+size[1]
        else:
            raise ValueError(f"Недоступная вершина {v} из зоны {zone}")
    t, rank = final_phase, final_rank
    if t not in (0, 1) or not 0 <= rank < cells[t]:
        raise ValueError("Недопустимая конечная ячейка")
    chunks = []
    for d, free, offset in reversed(steps):
        rank += offset[t]
        boundary = free*fib(d+1-t)
        s = int(rank >= boundary)
        rank, local = divmod(rank-s*boundary, fib(d+1-s-t))
        chunks.append(write_tape(d, s, t, local))
        t = s
    if (t, rank) != (0, 0):
        raise ArithmeticError("Неверная корневая ячейка")
    return "".join(reversed(chunks))


def old_decode(start, tape, clock):
    """Use only the paid prefix. Cells of each phase have a canonical order."""
    zone = check_vertex(start)
    cells = (1, 0)
    i, s, rank = 1, 0, 0
    while deadline(i, clock) <= len(tape):
        bits = tape[deadline(i-1, clock):deadline(i, clock)]
        d = len(bits)
        t, local = read_tape(bits, s)
        rank = s*cells[0]*fib(d+1-t)+rank*fib(d+1-s-t)+local
        children = split_cells(zone, *expand(*cells, d))
        for vertex, size in zip(VERTICES[zone], children):
            if rank < size[t]:
                yield vertex
                cells, zone = size, ZONE[vertex]
                break
            rank -= size[t]
        else:
            raise ArithmeticError("Ранг вне разбиения")
        i, s = i+1, t


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("start", type=int, help="Начальная вершина от 0 до 32")
    arg = cli.add_mutually_exclusive_group(required=True)
    arg.add_argument("--encode", nargs="+", type=int, help="Последующие вершины")
    arg.add_argument("--decode", help="Оплаченные знаки ленты")
    cli.add_argument("--old", nargs=3, type=int, metavar=("NUM", "DEN", "EXTRA"),
                     help="Старая подстановка с запасом EXTRA + ceil(NUM/DEN log_phi(i+1))")
    args = cli.parse_args()
    try:
        if args.encode is not None:
            zone = check_vertex(args.start)
            for v in args.encode:
                other = check_vertex(v)
                if zone == other:
                    raise ValueError(f"Внутреннее ребро в зоне {zone}")
                zone = other
            if args.old:
                print(old_encode(args.start, args.encode, tuple(args.old)))
                return
            parts = list(encode(args.start, args.encode))
            print("".join(parts))
            print("Рёбер к выдаче", stop(len(parts)), "прочитано для выбора адреса",
                  stop(len(parts)+1) if len(args.encode) >= block(1) else 0)
        else:
            if set(args.decode)-{"0", "1"} or "11" in args.decode:
                raise ValueError("Невозможное продолжение ленты")
            if args.old:
                print(*old_decode(args.start, args.decode, tuple(args.old)))
            else:
                print(*(v for chunk in decode(args.start, args.decode) for v in chunk))
    except ValueError as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
