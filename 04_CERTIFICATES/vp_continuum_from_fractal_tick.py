"""D0-IM-003. Independent numerical replay of the transfer in Book 06."""
from math import log, sqrt

import numpy as np
from scipy.linalg import expm


def check(left, right):
    np.testing.assert_allclose(left, right, atol=2e-13, rtol=2e-13)


def main():
    phi = (1 + sqrt(5)) / 2
    q, k = 1 / phi, log(phi)
    generator = np.array([[-k, 0], [k, 0]])
    discrete = np.array([[q, 0], [q*q, 1]])

    def flow(t):
        return expm(t * generator)

    check(flow(1), discrete)
    for n in range(9):
        check(flow(n), np.linalg.matrix_power(discrete, n))
    for t in (0, 0.25, 0.5, 1.25, 3.5):
        m = flow(t)
        check(m, [[q**t, 0], [1 - q**t, 1]])
        check(m.sum(axis=0), [1, 1])
        check(np.einsum("ij,jk->ik", m, flow(0.25)), flow(t + 0.25))
        check(np.einsum("ij,jk->ik", m, flow(-t)), np.eye(2))
        check(np.einsum("ij,j->i", m, [2., 3.]), [2*q**t, 5 - 2*q**t])
    # Reversing the transfer loses both the tick and the conservation law.
    bad = generator.copy()
    bad[1, 0] *= -1
    if np.allclose(expm(bad), discrete) or np.allclose(expm(bad).sum(axis=0), 1):
        raise ArithmeticError("wrong sign survived")
    print("PASS_TICK_MAP_EQUALS_EXP_GENERATOR")
    print("PASS full transfer, composition, inverse and column sums")


if __name__ == "__main__":
    main()
