#!/usr/bin/env python3
"""Exact finite observer for ONE_COMPARISON_RU §§6с–6у. No source probabilities."""
import argparse
import csv
import sys
from collections import Counter
from dataclasses import dataclass
from math import comb


def ticks(word):
    return len(word) + word.count("B")


def cut_size(h):
    a, b = 1, 2
    for _ in range(h):
        a, b = b, a+b
    return a


def alphabet(h):
    """Lexicographic W_h including words of price h+1."""
    pending = [("", h)]
    while pending:
        prefix, left = pending.pop()
        if left <= 0:
            yield prefix
        else:
            pending.extend(((prefix+"B", left-2), (prefix+"A", left-1)))


def number(j):
    tail = bin(j+1)[3:]
    return "B"*len(tail) + "A" + "".join("B" if x == "1" else "AA" for x in tail)


def number_cost(j):
    return 4*(j+1).bit_length()-3


def width(size):
    """Minimum b with F_(b+1) >= size."""
    price, a, b = 0, 1, 1
    while a < size:
        price, a, b = price+1, b, a+b
    return price


def address(size, rank):
    """The rank-th string with exactly width(size) ticks."""
    if not 0 <= rank < size:
        raise ValueError("Номер выходит за пределы множества адресов")
    counts = [1, 1]
    while counts[-1] < size:
        counts.append(counts[-1]+counts[-2])
    price = len(counts)-1 if size > 1 else 0
    out = []
    while price:
        if rank < counts[price-1]:
            out.append("A")
            price -= 1
        else:
            out.append("B")
            rank -= counts[price-1]
            price -= 2
    return "".join(out)


def encode_group(labels, group):
    """Self-delimiting group data including zero counts."""
    counts = Counter(group)
    header = number(len(group)) + "".join(number(counts[w]) for w in labels)
    order = sorted(counts)
    size, seen = 1, 0
    for k in counts.values():
        seen += k
        size *= comb(seen, k)
    ways, rank = size, 0
    for m, w in zip(range(seen, 0, -1), group):
        for v in order:
            if w == v:
                break
            rank += ways * counts[v] // m
        ways = ways * counts[w] // m
        counts[w] -= 1
    return header + address(size, rank)


def packet(h, group):
    return "BA" + encode_group(alphabet(h), group)


@dataclass(frozen=True)
class Trial:
    word: str
    first: int
    end: int
    reply: str = ""


def read_trials(stream, h, *, both=False):
    if h < 1:
        raise ValueError("h должно быть положительным")
    rows = csv.reader(stream)
    if next(rows, None) != ["word", "reply", "first", "ticks"]:
        raise ValueError("Нужны столбцы word,reply,first,ticks")
    trials = []
    if both and h != 1:
        raise ValueError("В непрерывном опыте одна строка соответствует одной команде")
    for idx, row in enumerate(rows, 2):
        if len(row) != 4:
            raise ValueError(f"Строка {idx}, ожидаются четыре поля")
        word, reply, f, t = row
        if not word or set(word) - set("AB") or not ticks(word[:-1]) < h <= ticks(word):
            raise ValueError(f"Строка {idx}, слово вне среза")
        if len(reply) != len(word) or set(reply) - set("AB"):
            raise ValueError(f"Строка {idx}, неполный или неверный ответ")
        if both and trials and (word == reply) != (trials[0].word == trials[0].reply):
            raise ValueError(f"Строка {idx}, ответы несовместимы с одним неизменным битом")
        if not both and word != reply:
            raise ValueError(f"Строка {idx}, расхождение. Подтверждать равенство этим протоколом нельзя")
        first, end = int(f), int(t)
        if (first < 2*ticks(word[0]) or end-first < 2*ticks(word[1:])
                or (len(word) == 1 and first != end)):
            raise ValueError(f"Строка {idx}, несовместимые часы")
        trials.append(Trial(word, first, end, reply))
    if not trials:
        raise ValueError("Нет завершённых запусков")
    return trials


@dataclass(frozen=True)
class Edge:
    cost: int
    start: int
    kind: str


def explain(h, trials):
    """Minimum consumed signs at each boundary, plus partial two-copy packets."""
    n = len(trials)
    v = trials[0].word
    spent = [None]*(n+1)
    spent[1] = Edge(ticks(v), 0, "literal")
    partial = [None]*(n+1)
    slots = trials[0].end-ticks(v)
    count = cut_size(h)
    for i in range(1, n):
        w = trials[i].word
        deadline = slots + trials[i].first-ticks(w[0])
        slots += trials[i].end-ticks(w)
        if spent[i] is None:
            continue
        base = spent[i].cost
        if base+1 <= deadline and w == v:
            partial[i+1] = Edge(base+1, i, "A")
            if i+2 <= n and trials[i+1].word == v:
                if spent[i+2] is None or spent[i+2].cost > base+1:
                    spent[i+2] = partial[i+1]
        # Extending a BA packet never reduces any count, address width or k.
        # If it is the last packet, it suffices to encode the observed words.
        header, mult, freq = 3+count, 1, Counter()
        for j in range(i+1, n+1):
            z = trials[j-1].word
            freq[z] += 1
            header += number_cost(freq[z])-number_cost(freq[z]-1)
            k = j-i
            mult = mult*k//freq[z]
            cost = base + header + number_cost(k) + width(mult)
            if cost > deadline:
                break
            if spent[j] is None or spent[j].cost > cost:
                spent[j] = Edge(cost, i, "BA")
    failed = next((j for j in range(1, n+1) if not spent[j] and not partial[j]), None)
    if failed:
        return failed, []
    plan = []
    edge = min((z for z in (spent[n], partial[n]) if z), key=lambda z: z.cost)
    j = n
    while edge:
        plan.append((edge.kind, edge.start, j))
        j = edge.start
        edge = spent[j]
    return None, plan[::-1]


def witness(h, trials, plan):
    pieces = []
    for kind, i, j in plan:
        if kind == "literal":
            pieces.append(trials[0].word)
        elif kind == "A":
            pieces.append("A")
        else:
            pieces.append(packet(h, [t.word for t in trials[i:j]]))
    return "".join(pieces) + "BB"


def complete_blocks(size):
    for i in range(2**size):
        yield format(i, f"0{size}b").translate(str.maketrans("01", "AB"))


def stream_path(prior, trials):
    """One stream, §6ч. Every trial here is a single command.
    The prefix prior is public. An old packet covers k groups of r commands.
    Only the final group of the final packet can have an unseen suffix.
    """
    if set(prior)-set("AB"):
        raise ValueError("Предыдущий ответ записывается буквами A и B")
    stream = "".join(t.reply or t.word for t in trials)
    n, m = len(trials), len(prior)
    for a, b in zip(prior, stream):
        if a != b:
            return None
    if m >= n:
        return []
    slots, credit = 0, []
    for t in trials:
        slots += t.end-ticks(t.word)
        credit.append(slots)
    # An edge consists of cumulative cost, start, block width, full contents.
    seen = [None]*(n+1)
    seen[m] = (0, 0, 0, "")
    tail = None
    for i in range(m, n):
        if seen[i] is None:
            continue
        available = credit[i]-seen[i][0]
        # A zero count alone uses a sign at each one of the 2^r positions.
        for r in range(1, available.bit_length()):
            setup = 2+number_cost(r)+2**r
            if setup > available:
                continue
            freq, ways, k = Counter(), 1, 0
            for j in range(i, n, r):
                k += 1
                fragment = stream[j:j+r]
                found = False
                for suffix in complete_blocks(r-len(fragment)) if len(fragment) < r else ("",):
                    z = fragment+suffix
                    new_count = freq[z]+1
                    mult = ways*k//new_count
                    header = setup+number_cost(new_count)-number_cost(new_count-1)
                    cost = header+number_cost(k)+width(mult)
                    if cost > available:
                        continue
                    found = True
                    end = min(j+r, n)
                    edge = (seen[i][0]+cost, i, r, stream[i:j]+z)
                    if end == n:
                        tail = edge
                        break
                    if seen[end] is None or seen[end][0] > edge[0]:
                        seen[end] = edge
                    freq[z] += 1
                    ways, setup = mult, header
                if tail or not found:
                    break
            if tail:
                break
        if tail:
            break
    if tail is None:
        return None
    path = []
    while tail[2]:
        _, i, r, word = tail
        path.append((r, word))
        tail = seen[i]
    return path[::-1]


def stream_explain(prior, trials):
    plan = stream_path(prior, trials)
    if plan is not None:
        return None, plan
    # A partial r-block at an earlier boundary may have had a different
    # unseen suffix. Recompute that boundary without looking at later rows.
    lo, hi = 0, len(trials)
    while hi > lo+1:
        mid = (hi+lo)//2
        if stream_path(prior, trials[:mid]) is None:
            hi = mid
        else:
            lo = mid
    return hi, []


def stream_witness(plan):
    out = []
    for r, word in plan:
        group = [word[i:i+r] for i in range(0, len(word), r)]
        out.extend(("B", number(r), encode_group(complete_blocks(r), group)))
    return "".join(out)+"A"


def main():
    cli = argparse.ArgumentParser(description="Проверка согласного журнала по (247) в моделях §6т и §6ч")
    cli.add_argument("csv", help="Журнал word,reply,first,ticks или -")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--height", type=int, help="Цена среза h, серии §6т")
    mode.add_argument("--prior", help="Открытый прежний ответ, по одной команде на строку, §6ч")
    cli.add_argument("--tape", action="store_true", help="Напечатать старую ленту, если она существует")
    args = cli.parse_args()
    height = args.height if args.prior is None else 1
    both = args.prior is not None
    try:
        if args.csv == "-":
            trials = read_trials(sys.stdin, height, both=both)
        else:
            with open(args.csv, encoding="utf-8-sig", newline="") as file:
                trials = read_trials(file, height, both=both)
        if args.prior is not None:
            failed, plan = stream_explain(args.prior, trials)
        else:
            failed, plan = explain(height, trials)
    except (ValueError, OSError, csv.Error) as error:
        cli.error(str(error))
    if args.prior is not None:
        if failed:
            claim = "равенство" if trials[0].word == trials[0].reply else "неравенство"
            print(f"По (247) в модели §6ч {claim} доказано к концу команды {failed}.")
        else:
            print("Подтверждения нет. Старый источник допускает весь журнал.")
            if args.tape:
                print("Лента после открытого ответа с концом A", stream_witness(plan))
    elif failed:
        print(f"По (247) в модели §6т равенство доказано к концу запуска {failed}.")
    else:
        print("Подтверждения нет. Старый источник допускает весь журнал.")
        print("Разбор", " ".join(f"{kind}[{i+1}..{j}]" for kind, i, j in plan))
        if args.tape:
            print("Лента с концом BB", witness(args.height, trials, plan))
    print("Проверены переданные завершённые строки. Сам физический канал здесь не проверяется.")


if __name__ == "__main__":
    main()
