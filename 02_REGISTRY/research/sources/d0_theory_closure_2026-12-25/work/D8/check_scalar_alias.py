"""Д8. Локальное тождество для подписанной амплитуды, три сетки."""

from itertools import combinations
import sympy as sp

x = sp.symbols("x:4")
F = [v * (v - 1) * (sum(x) - v) for v in x]


def W(v):
    return v * (v - 1) * (v + 1) * (v + 2) * (2 * v + 1)


def R(v):
    return (v - 1) * (v - 49) * (v - 289) * (v - 2401)


def child(v):
    return (8 * v * v - 8 * v + 1) ** 2


def basis(generators):
    return sp.groebner(generators, *x, order="grevlex", domain=sp.QQ)


def times(G, a, b):
    return G.reduce(sp.expand(a * b))[1]


def main():
    assert sp.rem(R(child(x[0])), W(x[0]), x[0]) == 0
    ideal = basis(F)
    first = times(ideal, W(x[0]), W(x[1]))
    assert sp.total_degree(first) == 4
    assert times(ideal, first, first) == 0
    print("Child basis size", len(ideal), "first remainder degree 4, second remainder 0")
    J = basis(F + [sum(x[1:])])
    pairs = []
    for u, v in combinations(x, 2):
        pair = times(J, R(u), R(v))
        J = basis(list(J) + [times(J, pair, pair)])
        pairs.append((u, v))
        if list(J) == [1]:
            break
    assert list(J) == [1]
    print("Parent ideal is the unit ideal, pairs", pairs)


if __name__ == "__main__":
    main()
