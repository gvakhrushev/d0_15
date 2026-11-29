"""Exact checks for fixed retained-record echo and SITE recovery bounds."""
from dataclasses import dataclass
from fractions import Fraction as F
import json


def require(condition, label):
    if not condition:
        raise ArithmeticError(label)


@dataclass(frozen=True)
class Golden:
    """a+b*p in the physical embedding p=(sqrt(5)-1)/2."""
    a: F = F(0)
    b: F = F(0)

    def __add__(self, other):
        other = as_golden(other)
        return Golden(self.a + other.a, self.b + other.b)

    __radd__ = __add__

    def __neg__(self):
        return Golden(-self.a, -self.b)

    def __sub__(self, other):
        return self + (-as_golden(other))

    def __rsub__(self, other):
        return as_golden(other) + (-self)

    def __mul__(self, other):
        other = as_golden(other)
        return Golden(self.a * other.a + self.b * other.b,
                      self.a * other.b + self.b * other.a - self.b * other.b)

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = as_golden(other)
        norm = other.a**2 - other.a * other.b - other.b**2
        return self * Golden((other.a - other.b) / norm, -other.b / norm)

    def positive(self):
        # Sign of (2a-b) + b*sqrt(5), exactly over Q.
        left, right = 2 * self.a - self.b, self.b
        if left >= 0 and right >= 0:
            return left > 0 or right > 0
        if left <= 0 and right <= 0:
            return False
        if left > 0:
            return left**2 > 5 * right**2
        return 5 * right**2 > left**2


def as_golden(value):
    return value if isinstance(value, Golden) else Golden(F(value))


def chebyshev(degree, value):
    previous, current = as_golden(1), value
    for _ in range(1, degree):
        previous, current = current, 2 * value * current - previous
    return current


def transpose(matrix):
    return tuple(zip(*matrix))


def multiply(left, right):
    return tuple(tuple(sum(a * b for a, b in zip(row, column))
                       for column in transpose(right)) for row in left)


def add(left, right, sign=1):
    return tuple(tuple(a + sign * b for a, b in zip(row, other))
                 for row, other in zip(left, right))


def trace(matrix):
    return sum(row[i] for i, row in enumerate(matrix))


def run():
    identity = ((1, 0), (0, 1))
    k0 = ((F(3, 5), 0), (0, F(4, 5)))
    k1 = ((F(4, 5), 0), (0, F(3, 5)))
    v = k0 + k1
    require(multiply(transpose(v), v) == identity, "complete rational Stinespring isometry")
    e0 = multiply(transpose(k0), k0)
    e1 = multiply(transpose(k1), k1)
    ret0, ret1 = multiply(e0, e0), multiply(e1, e1)
    require(add(ret0, ret1) == ((F(337, 625), 0), (0, F(337, 625))), "fixed echo on all columns")
    require(sum(trace(k)**2 for k in (k0, k1)) / 4 == F(49, 50), "polar Choi fidelity")
    require(add(ret1, ret0, -1) == add(e1, e0, -1), "binary complement cancellation")

    e0 = ((F(3, 8), 0), (0, F(1, 8)))
    e1 = ((F(1, 4), F(1, 8)), (F(1, 8), F(1, 4)))
    e2 = add(identity, add(e0, e1), -1)
    require(multiply(e0, e1) != multiply(e1, e0), "noncommuting fine archive")
    for effect in (e0, e1, e2):
        require(effect[0][0] > 0 and effect[0][0] * effect[1][1] > effect[0][1]**2,
                "strictly positive fine effect")
    coarse = add(e0, e1)
    fine_squares = add(multiply(e0, e0), multiply(e1, e1))
    missing = add(multiply(coarse, coarse), fine_squares, -1)
    require(missing == add(multiply(e0, e1), multiply(e1, e0)) and trace(missing) > 0,
            "fine records prevent replacing sum of squares by a grouped square")

    p = Golden(b=F(1))
    p2, p3 = p * p, p * p * p
    golden_echo = p2 + p2 * p2
    require(golden_echo == 1 - 2 * p3, "complete Golden h collision probability")
    refined_h0 = (p / 3, 2 * p / 3)
    refined_h1 = (p2 / 2, p2 / 2)
    require((golden_echo - sum(value * value for value in refined_h0 + refined_h1)).positive(),
            "keeping finer actual h records cannot improve this fixed echo")
    require(p + p2 == as_golden(1), "polar branch correction is perfect for scalar h")
    # One global reached prior gamma; actual return failures remain in the ambient law.
    gamma, q = F(7, 12), F(5, 11)
    r0, r1 = gamma * (1-q)**2, gamma * q**2
    require((gamma + r1 - r0) / 2 == gamma * q, "unconditional accepted mass")

    z = F(1, 2**20)
    amplitude_sq = p2 * (1 - chebyshev(712, p3)) / 2
    b = amplitude_sq / 32  # Lambda=1 is a numerical diagnostic, not an admitted norm.
    require(b.positive() and (F(1, 64) - b).positive(), "physical nonconstant field within the band")

    def report(y):
        u = p + p2 * y
        b_op = 4 * u * u * (1 - u * u)
        a_op = 4 * p3 + (1 - 4 * p3) * b_op
        return 1 - (1 - z * b_op) * (1 - z * a_op)

    r_minus, r0, r_plus = report(-b), report(as_golden(0)), report(b)
    require(all(value.positive() for value in (r_minus, r0-r_minus, r_plus-r0, 1-r_plus)),
            "strictly distinct conditional SITE probabilities")
    numerator = (r_plus-r_minus) * (r_plus-r_minus)
    lower, upper = F(1, 10**20), F(1, 10**18)
    require((numerator - 64*lower*r_plus).positive() and (64*upper*r_plus - numerator).positive(),
            "exact rational interval for the strict SITE fidelity defect bound")

    print(json.dumps({
        "exact_arithmetic": "Q and Q(p), p^2+p=1",
        "actual_fixed_echo_golden_bound": "p^2+p^4 = 1-2p^3",
        "golden_scalar_conditional_polar_return_can_be_exact": True,
        "example_fixed_echo_return": "337/625",
        "example_optimal_choi_fidelity": "49/50",
        "binary_return_contrast_unconditional_with_real_ready": True,
        "noncommuting_fine_record_correction_nonzero": True,
        "shared_SITE_strict_bound_at_diagnostic_Lambda_one": "(1e-20,1e-18)",
        "Book03_absolute_weight_identified": False,
        "GR_closed": False,
    }, indent=2))


if __name__ == "__main__":
    run()
