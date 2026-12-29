"""Fixed certificates only: six bases and one limitation of the linear step."""
from fractions import Fraction

# Each pair (a,b) denotes the word (-a,b). Signed indices use ±1,...,±4.
# The omitted column is indexed from zero as in the proof.
words = {
    "a": (1, 4, 3), "b": (1, -4, 0),
    "c": (2, 4, 1), "d": (2, -4, 1),
    "e": (3, 4, 2), "f": (3, -4, 2),
    "u": (-1, 2, 2), "v": (-2, 3, 3), "w": (-3, 1, 0),
}
bases = {"01": "efau", "02": "cdav", "03": "cdeu",
         "12": "abvw", "13": "efbu", "23": "cdbw"}


def direction(a, b):
    return [int(b == i)-int(b == -i)-int(a == i)+int(a == -i)
            for i in range(1, 5)]


def determinant(rows):
    matrix = [[Fraction(x) for x in row] for row in rows]
    result = 1
    for i in range(4):
        r = next(r for r in range(i, 4) if matrix[r][i])
        if i != r:
            matrix[r], matrix[i] = matrix[i], matrix[r]
            result *= -1
        pivot = matrix[i][i]
        result *= pivot
        for j in range(i+1, 4):
            q = matrix[j][i] / pivot
            matrix[j] = [x-q*y for x, y in zip(matrix[j], matrix[i])]
    return result


def coverage():
    for pair, names in bases.items():
        rows = []
        for name in names:
            a, b, p = words[name]
            assert str(p) not in pair
            rows.append(direction(a, b))
        d = determinant(rows)
        # det = ±2 implies the lattice contains twice each coordinate vector.
        assert abs(d) == 2
        print(f"H[{pair}] cells {names}, determinant {d}")


# Exact tuples x + y*zeta, where zeta^2 + zeta + 1 = 0.
def minus(p, q):
    return p[0]-q[0], p[1]-q[1]


def times(p, q):
    x, y = p
    s, t = q
    return x*s-y*t, x*t+y*s-y*t


def lost_column():
    # Drop column 3 of u=(+0,+1) in addition to its omitted column 2.
    # g=diag(1,-1,-1,-1), X is the infinitesimal rotation in axes 2,3.
    # P_i=p_i X satisfies compatibility with delta H=0.
    z = (0, 1)
    one, zero = (1, 0), (0, 0)
    zinv = times(z, z)
    assert times(z, zinv) == one
    phase = {1: z, 2: z, 3: zinv, 4: z}
    p = {1: minus(zero, zinv), 2: minus(zero, zinv), 3: one, 4: one}
    for i in range(1, 5):
        phase[-i] = times(phase[i], phase[i])
        p[-i] = minus(zero, times(phase[-i], p[i]))
    signal = {}
    for name, (a, b, col) in words.items():
        # S_{-a,b} = (1-z_a/z_b) z_{-a} (P_b-P_a).
        c = times(minus(one, times(phase[a], phase[-b])),
                  times(phase[-a], minus(p[b], p[a])))
        if c != zero:
            signal[name] = c
    assert signal == {"u": (1, 2)} and words["u"][2] == 2
    print("Linear step, only (+0,+1) survives with (1+2*zeta) X.")
    print("X annihilates columns 0 and 1. No claim about the 148 field tests.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python optimization")
    coverage()
    lost_column()
