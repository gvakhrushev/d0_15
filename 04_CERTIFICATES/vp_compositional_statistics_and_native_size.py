"""Pair statistics under independent draws with replacement.

Uniform replication preserves label probabilities. A comparison-only policy can
be coupled on the very same labels, even if its next choice depends on past
matches. Naming atoms or drawing without replacement changes this experiment.
"""
from fractions import Fraction as F
from functools import reduce
from itertools import combinations, product
from math import comb, gcd

from comparison_statistics import moment, predicted_variance, probabilities, require


def exact_sample_variance(weights, sample_size):
    L = sample_size
    pairs = tuple(combinations(range(L), 2))
    mean = square_mean = F(0)
    for sample in product(range(len(weights)), repeat=L):
        chance = F(1)
        for x in sample:
            chance *= weights[x]
        estimate = F(sum(sample[a] == sample[b] for a, b in pairs), comb(L, 2))
        mean += chance * estimate
        square_mean += chance * estimate**2
    require(mean == moment(weights, 2), "pair estimator bias")
    return square_mean - mean**2


def main():
    core = (9, 11, 13)
    w = probabilities(core)
    kappa = F(371, 1089)
    require(moment(w, 2) == kappa, "pair rate")
    require(moment(w, 3) - kappa * kappa == F(2840, 1185921), "shared-index covariance")

    checks = 0
    for parts in [(1, 1), (1, 2, 3), core, (3, 4, 11, 15)]:
        p = probabilities(parts)
        for L in range(2, 6):
            require(exact_sample_variance(p, L) == predicted_variance(p, L), (parts, L))
            checks += 1

    for scale in (1, 2, 3, 7):
        require(probabilities(tuple(scale*n for n in core)) == w, "replication")
    for n in range(1, 200):
        require(((kappa*n*n).denominator == 1) == (n % 33 == 0), n)
    require(moment((3, 4, 11, 15), 2) == 371, "pair rate alone is insufficient")

    larger = (61, 83, 87)
    rival = probabilities(larger)
    require(reduce(gcd, larger) == 1 and sum(larger) == 231, "primitive source")
    require(moment(rival, 2) == kappa, "rival pair rate")
    require(moment(w, 3) - moment(rival, 3) == F(320, 1369599), "third moment gap")
    for n in (3, 4, 10, 100):
        require(predicted_variance(rival, n) < predicted_variance(w, n), "variance ranking")

    for t in (F(0), F(-1), F(-2), F(-3), F(-4), F(-11, 3), F(-37, 10)):
        d = 1 + t + t*t
        x, y, z = 2*(1-t*t)/d, 2*t*(t+2)/d, -2*(1+2*t)/d
        require(x+y+z == 0 and x*x+y*y+z*z == 8, "rational family")
        weights = tuple((11+a)/33 for a in (x, y, z))
        require(min(weights) > 0 and moment(weights, 2) == kappa, "rational probabilities")

    tensor = tuple(sorted(a*b for a in core for b in core))
    competitor = (73, 99, 99, 117, 117, 143, 143, 145, 153)
    for parts in (tensor, competitor):
        require(sum(parts) == 1089 and moment(parts, 2) == 137641, "joint moments")
        require(reduce(gcd, parts) == 1, "primitive joint source")
    require((moment(tensor, 3), moment(competitor, 3)) == (18122049, 18011457), "cubes")
    require(moment(tensor, 3) - moment(competitor, 3) == 110592, "joint gap")
    require((kappa**2).denominator == 33**4, "joint denominator")
    joint = probabilities(tensor)
    for k in range(2, 6):
        require(moment(joint, k) == moment(w, k)**2, "factor moments")
    ratio = moment(w, 3) / moment(w, 2)**2
    require(moment(joint, 3) / moment(joint, 2)**2 == ratio**2, "joint ratio")
    print(f"PASS {checks} exact variance checks, same P2 and smaller P3 at 231")
    print("PASS joint competitor lowers the cube sum by 110592 at fixed N and P2")


if __name__ == "__main__":
    main()
