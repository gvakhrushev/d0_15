#!/usr/bin/env python3
"""Finite, exact checks for SCALE_MEMORY_RU and READINESS_RU. No floating point."""
from collections import defaultdict
from itertools import combinations, product
from math import factorial

from check_precision_cost import (
    G, ONE, P, PHI, ZERO, absolute, code, length, prefix, require, scale, square, total, words,
)


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a+b
    return a


def sensor(bits):
    return tuple(total(scale(j) for j in range(c, len(bits), 2) if bits[j] == "1")
                 for c in (0, 1))


def distance(u, v):
    return max(absolute(x-y) for x, y in zip(u, v))


def meter(limit=12):
    # Both displayed input rows are multiplied by an exact common denominator.
    # The cases below use zero extensions. Error comparisons allow every tail.
    den = factorial(limit+3)
    count, letters = 0, 0
    for linear in (False, True):
        raw = [G(den//(j+1) if linear else den) for j in range(limit+2)]
        delay = [next(k for k in range(20) if scale(-k)*x >= G(den)) for x in raw]
        for H in range(1, limit+1):
            worst = 0
            for w in words(H):
                bits = code(w)
                y = tuple(total(raw[j]*scale(j) for j in range(c, len(bits), 2)
                                if bits[j] == "1") for c in (0, 1))
                t = j = 0
                for letter in w:
                    while t < j+delay[j]:
                        t += 1
                        y = (PHI*y[0], PHI*y[1])
                    require(t == j+delay[j], "scheduled decision")
                    b = scale(-delay[j])*raw[j]
                    require(G(den) <= b < G(den)*PHI, "bounded range")
                    require(G(3)*(ONE-P)*b > G(den), "margin for infinite tails")
                    # Compare to b*(1+p)/2 after adding/subtracting den/6.
                    if letter == "A":
                        require(G(6)*y[0]+G(den) < G(3)*b*PHI, "low decision")
                    else:
                        require(G(6)*y[0]-G(den) > G(3)*b*PHI, "high decision")
                    for bit in code(letter):
                        y = (PHI*y[1], PHI*(y[0]-(b if bit == "1" else ZERO)))
                        j += 1
                        t += 1
                    letters += 1
                require(y == (ZERO, ZERO), "residual after a finite word")
                worst = max(worst, t)
                count += 1
            require(worst == H+1+delay[H-1], "deadline")
            for b in range(H+1):
                # Closed midpoint at d-1 ticks, separated at d.
                first = next(s for s in range(H+1) if G(3)*scale(H+2-b-s) > ONE)
                require(first == H-b, "partial recovery")
    print(f"meter | {count} words | {letters} issued letters | normalized states and delays")


def accounts(limit=12):
    for H in range(1, limit+1):
        keep, reset, both = ZERO, ZERO, ZERO
        for word in words(H):
            mass = scale(length(word))
            k = r = gross = credit = 0
            for h in range(H):
                i, x = prefix(word, h), prefix(word, h+1)
                left = length(x)-length(i)
                require(left in (1, 2) if length(i) == h else left == 0, "carry")
                restarted = length(x) if left else 0
                k += left
                r += restarted
                gross += left+length(x)
                credit += length(x)
            require(k == length(word) == gross-credit, "same joint stop")
            keep = keep + mass*G(k)
            reset = reset + mass*G(r)
            both = both + mass*G(gross)
        expect = G(H) + G(fib(H))*scale(H+1)
        spent = total(G(h*fib(h+1))*scale(h) for h in range(H))
        fresh = total(G(j)+G(fib(j))*scale(j+1) for j in range(1, H+1))
        require(keep == expect and reset == keep+spent and both == keep+fresh, "full account")
        old = words(H)
        carried = total(scale(length(i)) for i in old if length(i) == H+1)
        active = total(scale(length(i)) for i in old if length(i) == H)
        # Compute the new numerator/denominator directly on all children.
        stable, restarted = ZERO, ZERO
        for x in words(H+1):
            i = prefix(x, H)
            stable = stable + scale(length(i)+length(x)-length(i))
            restarted = restarted + scale(length(i)+(length(x) if x != i else 0))
        require(stable == ONE and carried+active == ONE, "all parents")
        require(carried == G(fib(H))*scale(H+1), "old witness")
        require(restarted == carried+active*scale(H) < ONE, "renormalization bias")
        if H == 1:
            require(G(2)*carried == restarted, "predicted one half")
    print(f"clocks | H=1..{limit} | total gross, credited, net, early carry")


def paired_blocks():
    blocks = ("100000", "001010")
    gap = distance(*map(sensor, blocks))
    require(G(2)*gap == ONE-scale(6), "block diameter")
    tapes = ["".join(w) for w in product(blocks, repeat=8)]
    readings = list(map(sensor, tapes))
    count = 0
    for i, j in combinations(range(len(tapes)), 2):
        r = next(t for t, (a, b) in enumerate(zip(tapes[i], tapes[j])) if a != b)
        require(r % 6 == 0 and G(2)*distance(readings[i], readings[j]) <= scale(r),
                "separation on arbitrary later blocks")
        count += 1
    require(G(3)*P < G(2), "one missing tick")
    print(f"hidden labels | {count} pairs of eight blocks | collision at first different block")


def block_law():
    # Rows/columns 0 = ready and 1 = compulsory zero. Directly compare
    # the two-state calculation with the partition into equal-mass classes.
    p2, p6 = square(P), scale(6)
    def step(a, b):
        return a*P+b, a*p2
    def tilt(a, b):
        start = a
        for _ in range(6):
            a, b = step(a, b)
        return a-start*p6, b
    bound = ONE-G(8)*scale(11)
    for state in ((ONE, ZERO), (ZERO, ONE)):
        require(total(tilt(*tilt(*state))) <= bound < ONE, "two-block contraction")
    row = (ONE, ZERO)
    for n in range(1, 4):
        row = tilt(*row)
        classes = defaultdict(list)
        for word in words(6*n):
            u = code(word)[:6*n]
            key = []
            for j in range(0, len(u), 6):
                part = u[j:j+6]
                replace = (not j or u[j-1] == "0") and part in ("100000", "001010")
                key.append("*" if replace else part)
            classes[tuple(key)].append(length(word))
        moment, weighted, mass = ZERO, ZERO, ZERO
        for key, lengths in classes.items():
            m = key.count("*")
            require(len(lengths) == 2**m and len(set(lengths)) == 1, "orbit structure")
            cell = scale(lengths[0])
            mass = mass + G(2**m)*cell
            moment = moment + G(m*(2**m))*cell
            weighted = weighted + cell
        predicted = G(2)*p6*total(G(fib(6*j+1))*scale(6*j) for j in range(n))
        require(mass == ONE and weighted == total(row) and predicted == moment,
                "marked-block mean and exponential moment")
    print(f"signal law | {len(words(18))} words at N=18 | conditional classes and transfer")



def readiness():
    tests = 0
    for den in (6, 8, 9, 12, 20, 50):
        # delta=1/den, q and D found by strict upper/lower comparisons.
        q = next(j for j in range(50) if G(den)*scale(j) <= ONE)
        d = next(j for j in range(50) if G(den)*scale(j+2) <= G(2))-1
        if den == 6:
            require((q, d) == (4, 0), "sharp six and five")
        require(d >= 0 and G(den)*scale(d+2) > G(2), "surviving separation")
        require(G(den)*scale(d+3) <= G(2), "closed post-request collision")
        # Every old history has a completed raw prefix of length q or q+1.
        for w in words(q):
            r = length(w)
            require(r < q+2 and G(den)*scale(r) <= ONE, "old masking")
            # Both endpoint histories, distances before and after the shared prefix.
            for target in ((P, ZERO), (ONE, ZERO)):
                for corner in product((ZERO, PHI), (ZERO, ONE)):
                    require(distance(target, corner) <= ONE, "masked rectangle")
            require(distance((P, ZERO), (ONE, ZERO)) == square(P), "endpoint gap")
        # A near-maximal observation of one coordinate forces the shorter answer.
        c = (q-1) % 2
        maximal = ONE if c else PHI
        pattern = "".join(str(int(j % 2 == c)) for j in range(q+1))
        require(G(den)*scale(q-1) > ONE, "marker really fires")
        for w in words(q+1):
            bits = code(w)[:q+1]
            if bits == pattern:
                continue
            # Enlarge the set of continuations by filling all later same-parity digits.
            first = q+1 if (q+1) % 2 == c else q+2
            upper = sensor(bits)[c]+scale(first-1)
            require(upper <= maximal-scale(q-1), "shorter certified record")

        for n in range(13):
            for boost in (1, 2):
                attainable = []
                for history in product((0, 1), repeat=n):
                    balance = 0
                    for paid in history:
                        balance += boost*paid-1
                        if G(den)*scale(2-balance) <= G(2):
                            break
                    else:
                        attainable.append(sum(history))
                    tests += 1
                due = (max(0, n-d)+boost-1)//boost
                require(min(attainable) == due, (den, n, boost))
                # This single schedule attains the bound at every possible call.
                paid = 0
                for t in range(n):
                    paid += int(t >= d and (t-d) % boost == 0)
                    require(G(den)*scale(2+t+1-boost*paid) > G(2), "readout on demand")
                require(paid == due, "attaining schedule")
    print(f"readiness | {tests} schedules | 6 tolerances | sharp delay and old-value controls")


def timed_issue():
    # The unfinished name must occur with all the resolved timed names.
    for N in (1, 4, 6):
        prior = None
        for m in range(1, 13):
            release = ["A"*j+"B"+v for j in range(m) for v in words(N)]
            leaves = ["A"*m] + release
            ordered = sorted(leaves)
            require(all(not y.startswith(x) for x, y in zip(ordered, ordered[1:])), "prefix")
            law = {x: scale(length(x)) for x in leaves}
            require(total(law.values()) == ONE, "whole timed law")
            if prior:
                projected = defaultdict(lambda: ZERO)
                for x, weight in law.items():
                    y = "A"*(m-1) if x.startswith("A"*(m-1)) else x
                    projected[y] = projected[y]+weight
                require(projected == prior, "earlier scheduled cuts")
            for j in range(m):
                mass = total(law[x] for x in release if x.startswith("A"*j+"B"))
                require(mass == scale(j+2), "exit probability")
            # An extra tick on opening or removal of pending histories loses mass.
            done = total(law[x] for x in release)
            require(done < ONE and scale(m) + P*done < ONE, "missing and delayed branches")
            prior = law
    print("timing | pending outcomes included | m=1..12 | three depths | projective marginals")


def single_release():
    # Two policies read the very same fresh trigger letters. The release
    # clock pays A per wait and B upon opening in both policies.
    for policy in (0, 1):
        a, b = ((1, 2), (2, 1))[policy]
        mean = (PHI, P)[policy]
        require(scale(a)+scale(b) == ONE and scale(b)*mean == scale(a), "renewal")
        for j in range(18):
            letter_cost = j+2
            time_credit = a*j+b
            bill = 2*letter_cost-time_credit
            require(bill == (letter_cost, 3)[policy], "actual action")
            require(letter_cost-min(j+2, 2*j+1) == int(j == 0), "same capped credit")
        for n in range(19):
            atom = [scale(a*j+b) for j in range(n)]
            tail = scale(a*n)
            require(total(atom)+tail == ONE, "first release")
            observed = total(G(j)*ps for j, ps in enumerate(atom))+G(n)*tail
            require(observed+mean*tail == mean, "truncated waiting work")
            require(observed >= G(n)*tail, "unresolved-work bound")
            # A frozen price for the same terminal labels, in either policy.
            fixed = mean+G(2)+scale(b)
            require(fixed == (G(4), G(2)*PHI)[policy], "fixed rule comparison")
    require(G(3) < PHI+G(2) and G(2)*PHI < G(4), "opposite optimizer")
    for n in range(19):
        z = total(scale(j+2) for j in range(n+1))
        require(z == ONE-scale(n+1), "bounded deadline Kraft deficit")
        force = [scale(j+2) for j in range(n)] + [scale(n)]
        require(total(force) == ONE, "forced release by n")
        loss = total(G(j+2-(j+2 if j < n else n))*ps for j, ps in enumerate(force))
        require(loss == G(2)*scale(n), "exact forced-last premium")
        for j in range(n):
            require(force[j] == scale(j+2), "old scheduling decisions")
    # A hard end with the first-question distribution fixed; tilting the
    # clock leaves every content marginal intact, without a new preparation.
    for h in (0, 3, 6):
        for w in words(h):
            p = scale(length(w))
            for a, b in ((1, 2), (2, 1)):
                joint = total(scale(a*j+b)*p for j in range(10))+scale(10*a)*p
                require(joint == p, "content at the same preparation")
    print("single release | finite work, two policies, fixed credits and deadlines N=0..18")


def priced_future():
    # Old task: recover v, with no prior claim on its stopping time.
    # The first line executes and delivers; the cold line reads the whole receipt.
    z = scale(3)
    require(z == square(P)*z + scale(4) and z*P == scale(4), "active completion price")
    for n in range(19):
        done = total(scale(2*j+4) for j in range(n))
        require(done == z*(ONE-scale(2*n)), "hard deadline")
        require(done + scale(2*n)*z == z, "same active price")
        if n:
            require(z < done + scale(2*n) < ONE, "unfinished address is different")
            require(scale(4) == P*z and P*done < scale(4), "hard deadline biases opening")
        for h in (0, 1, 3, 7):
            best = ZERO
            wrong = ZERO
            for j in range(n):
                for v in words(h):
                    ell = length(v)
                    net = 2*(j+2+ell)-ell
                    q = scale(2*j+1+ell)
                    back = scale(j+2+ell)
                    require(q*z == scale(net), "net pair law")
                    best += square(q)*scale(-net)
                    wrong += square(back)*scale(-net)
            require(best == scale(-3)*(ONE-scale(2*n)), "collision floor")
            require(wrong == G(n), "one extra unit per deadline")
    print("completion | paid content, absolute mass, pending debt and collision divergence")


if __name__ == "__main__":
    priced_future()
    meter()
    accounts()
    paired_blocks()
    block_law()
    readiness()
    timed_issue()
    single_release()
