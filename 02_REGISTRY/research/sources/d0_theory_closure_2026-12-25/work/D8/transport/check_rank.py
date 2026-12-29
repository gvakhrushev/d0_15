"""Four close carrier frequencies, one limiting line. Exact Fourier coefficients."""
import sympy as s


def check():
    # eps = 1/N^2. Frequencies N^2 + l*N have distinct positive integer labels.
    N = s.Symbol("N", positive=True)
    i = s.I
    V = s.Matrix([[1, i, 0, 2], [0, 1, -i, 0], [0, 0, 1, 1], [0, 0, 0, 1]]) / 64
    D = V * V.H
    assert D.rank() == 4 and D[0, 1] == i/4096
    norm = D.trace()
    # Exact period averages. Store all complex coefficients, including conjugates.
    waves = {}
    for j in range(4):
        k = N**2 + (j + 1) * N
        v = N**2 / k * V[:, j]
        waves[k], waves[-k] = v, v.conjugate()
    assert len(waves) == 8
    # The products at difference zero are exactly the orthogonal terms.
    derivatives = {k: i*k/N**2*v for k, v in waves.items()}
    average = sum(z.dot(derivatives[-k]) for k, z in derivatives.items())
    assert s.simplify(average - 2*norm) == 0
    covariance = sum((z*z.H for k, z in waves.items() if k.is_positive), s.zeros(4))
    assert covariance.applyfunc(lambda x: s.limit(x, N, s.oo)) == D
    # Forgetting the intermediate frequency separation superposes amplitudes.
    single = V * s.ones(4, 1)
    assert (single*single.H).rank() == 1 and single.dot(single.conjugate()) != norm
    # Dropping r/beta leaves a bias of order sqrt(eps), larger than eps.
    uncorrected = sum(2*(1+(j+1)/N)**2 * V[:, j].dot(V[:, j].conjugate())
                      for j in range(4))
    bias = s.limit(N*(uncorrected - 2*norm), N, s.oo)
    assert bias > 0
    print(f"split rank=4, merged rank=1, mean={average.simplify()}, uncorrected bias*N -> {bias}")


if __name__ == "__main__":
    check()
