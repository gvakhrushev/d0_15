#!/usr/bin/env python3
"""D0-CONTINUOUS-TIME-SEMIGROUP-ENVELOPE-001. Real clock in units of ticks."""
import sympy as sp


def main():
    phi = (1 + sp.sqrt(5)) / 2
    a = sp.Symbol("a", positive=True)
    s, t = sp.symbols("s t", real=True)

    def f(x):
        return a * sp.exp(-x * sp.log(phi))

    for residual in (f(0) - a, f(s + t) - f(s)*f(t)/a, f(t + 1) - f(t)/phi,
                     sp.diff(f(t), t) + sp.log(phi)*f(t)):
        if sp.simplify(residual) != 0:
            raise ArithmeticError(residual)
    # This positive function agrees at every integer but fails composition.
    def perturbed(x):
        return f(x) * sp.exp(sp.sin(2 * sp.pi * x))

    n = sp.Symbol("n", integer=True)
    if sp.simplify(perturbed(n) - f(n)) != 0:
        raise ArithmeticError("perturbation changed integer data")
    h = sp.Rational(1, 4)
    if sp.simplify(perturbed(h)**2 / (a * perturbed(2*h))) != sp.exp(2):
        raise ArithmeticError("expected a definite composition defect")
    for k in range(8):
        if sp.simplify(f(k) - a * ((sp.sqrt(5) - 1)/2)**k) != 0:
            raise ArithmeticError(f"restriction at {k}")
    linear_second = 2*f(1) - a
    if not (sp.simplify((f(2) - linear_second)/a) > 0
            and sp.simplify(f(2)/a - sp.Rational(1, 4)) > 0):
        raise ArithmeticError("linear continuation or base two survived")
    print("PASS_CONTINUOUS_TIME_SEMIGROUP_ENVELOPE  defect e^2 for the perturbed law")


if __name__ == "__main__":
    main()
