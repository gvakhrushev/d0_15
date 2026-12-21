#!/usr/bin/env python3
"""Exact left action and axis cycle in the Q8Terminal basis.

The terminal order is (1,i,j,k,-1,-i,-j,-k). The Hamilton table and the
adjacent ordering come from vp_omega8_center_collapse.
"""

from sympy import Matrix, eye, zeros

from vp_omega8_center_collapse import Q8, qmul


def perm(p):
    return eye(len(p))[:, list(p)]


def main():
    units = [Q8[i] for i in (0,2,4,6,1,3,5,7)]
    left = [perm([units.index(qmul(x,y)) for y in units]) for x in units]
    cycle = [0,2,3,1,4,6,7,5]
    a = perm(cycle)
    swap = [0,2,1,3,4,6,5,7]
    i8 = eye(8)
    even = (i8+left[4])/2
    e0 = sum(left, zeros(8))/8
    e3, e4 = even-e0, i8-even
    axes = []
    for r in (1,2,3):
        v = Matrix([1 if i % 4 in (0,r) else -1 for i in range(8)])
        axes.append(v*v.T/8)
    # D0.UnifiedFiniteCore.TerminalReturn.Umu and Utau in column convention.
    umu = Matrix([[0,0,0,1],[1,0,0,0],[0,1,0,0],[0,0,1,0]])
    utau = Matrix([[0,0,1],[1,0,0],[0,1,0]])
    subgroup = [0,1,4,5]
    action = Matrix(3,3,lambda i,j: (axes[i]*a*axes[j]*a.T).trace())

    def intertwines(p):
        u = perm(p)
        return all(u*g == left[p[k]]*u for k,g in enumerate(left))

    checks = {
        "axis automorphism": a**3 == i8 and intertwines(cycle) and not intertwines(swap),
        "blocks": all(a*e == e*a and e*e == e and e.trace() == k
                      for e,k in ((e0,1),(e3,3),(e4,4))),
        "character cycle": sum(axes,zeros(8)) == e3 and action == utau,
        "translation": left[1]**4 == i8 and left[1]**2 == left[4] != i8,
        "invariant restriction": left[1]*i8[:,subgroup] == i8[:,subgroup]*umu,
        "fixed line": left[1]*e0 == a*e0 == e0,
        "orientation odd": left[4]*e4 == -e4 and a*e4 != e4,
        "role classes": even.trace() == 4 and left[4]*even == even and even*e4 == zeros(8),
        "unique involution": [k for k,g in enumerate(left) if k and g**2 == i8] == [4],
    }
    for name, passed in checks.items():
        if not passed:
            raise AssertionError(name)
    print("PASS_Q8_HOLOMORPH_MODULE", *checks)


if __name__ == "__main__":
    main()
