"""D0-IM-004. Exact cyclic conjugation, without a halt assumption."""
from fractions import Fraction


def main():
    cycle = [(r, sign) for r in "ABCD" for sign in "+-"]
    slots = range(len(cycle))
    if len(set(cycle)) != 8 or len(set(cycle) | {("witness", "")}) != 9:
        raise ArithmeticError("incorrect set of addresses")

    def matrix(entry):
        return tuple(tuple(entry(i, j) for j in slots) for i in slots)

    def shift(m, k):
        return matrix(lambda i, j: m[(i-k) % 8][(j-k) % 8])

    def average(m):
        images = [shift(m, k) for k in slots]
        return matrix(lambda i, j: Fraction(sum(a[i][j] for a in images), 8))

    diag = matrix(lambda i, j: i + 1 if i == j else 0)
    e = average(diag)
    if e != matrix(lambda i, j: Fraction(9, 2) if i == j else 0):
        raise ArithmeticError("wrong diagonal average")
    step = matrix(lambda i, j: int(i == (j + 1) % 8))
    if average(step) != step or step[1][0] == 0:
        raise ArithmeticError("lost invariant off-diagonal step")
    if any(shift(m, k) != m for m in (e, step) for k in slots):
        raise ArithmeticError("average depends on the origin")
    print("PASS eight signed roles, nine addresses including the witness")
    print("PASS diagonal mean 9/2 and nonscalar invariant step")


if __name__ == "__main__":
    main()
