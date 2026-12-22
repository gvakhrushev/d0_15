#!/usr/bin/env python3
"""D0-PHI-FRACTAL-TICK-DYNAMICS-OWNER-001. A split at each step."""
import sympy as sp


def main():
    p, t = sp.symbols("p t", real=True)
    a = sp.Symbol("a", positive=True)
    phi = (1 + sp.sqrt(5))/2
    roots = [r for r in sp.solve(p + p**2 - 1, p) if 0 < r < 1]
    if roots != [(sp.sqrt(5) - 1)/2]:
        raise ArithmeticError(roots)
    q, half = roots[0], sp.Rational(1, 2)
    if half + half**2 == 1 or sp.simplify(q - half) <= 0:
        raise ArithmeticError("1/2 survived")
    rate = sp.log(phi)

    def env(x):
        return a * sp.exp(-rate*x)

    active = a
    for n in range(9):
        if sp.simplify(active - env(n)) != 0:
            raise ArithmeticError(f"envelope fails at tick {n}")
        active = sp.simplify(active * q)
    if sp.simplify(env(t+1) - env(t)*q) != 0:
        raise ArithmeticError("one real step changed the ratio")
    # Same initial split, then p=1/2, conserving the total at both steps.
    second = q * half
    archived = q**2 + q * (1-half)
    if sp.simplify(second + archived) != 1 or sp.simplify(q**2 - second) <= 0:
        raise ArithmeticError("conservation alone must allow a different second step")
    if sp.simplify(env(2).subs(a, 3) - env(2).subs(a, 1)) <= 0:
        raise ArithmeticError("initial amount lost")
    print("PASS_PHI_FRACTAL_TICK_DYNAMICS  repeated split required")


if __name__ == "__main__":
    main()
