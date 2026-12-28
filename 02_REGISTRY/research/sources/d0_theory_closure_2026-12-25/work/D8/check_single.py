"""Д8. Два раскрытия исходной цены и вариация на всех столбцах репера.

Проверяем формулы (8), (12)–(14) SINGLE на неортогональной метрике.
Объекты Python сохраняют все произведения целых точно, без модуля.
"""

from itertools import permutations, product

import numpy as np

from check_pressure import at, compact, transpose, shift


axes = range(4)
eye = np.eye(4, dtype=object)


def expand(B, v, U, inv, Y, omit=False):
    """Умножаем (12)+(13) на 16. Две части угла оставлены раздельно."""
    total = 0
    for i, j in permutations(axes, 2):

        def centered(a):
            b = a + shift(a, j)
            return shift(b, i) - shift(b, i, -1)

        w = centered(v)
        b = centered(B)
        z = U[j] @ (w[..., None, None] * inv - b @ inv - inv @ transpose(b))
        total -= 4 * (z[..., i, j] - z[..., j, i]).sum()
        for p, q in product((1, -1), repeat=2):
            if omit and (i, j, p, q) == (0, 1, 1, 1):
                continue
            pos = np.zeros(4, dtype=int)
            linear, quad = np.zeros_like(B), np.zeros_like(B)
            affine = np.zeros_like(Y)
            for k, s in ((i, p), (j, q), (i, -p), (j, -q)):
                end = pos.copy()
                end[k] += s
                V = s * at(U[k], pos if s == 1 else end)
                quad += linear @ V
                linear += V
                if s < 0:
                    quad += V @ V
                affine -= V @ (pos + end).astype(object)
                pos = end
            A = 2 * quad @ inv + affine[..., :, None] * Y[..., None, :]
            total += p * q * (A[..., i, j] - A[..., j, i]).sum()
    return int(total)


def derivative(fun):
    """Точный линейный коэффициент многочлена степени не выше четырёх."""
    raw = 8 * (fun(1) - fun(-1)) - (fun(2) - fun(-2))
    assert raw % 12 == 0
    return raw // 12


def cases():
    # Симметричный целый тензор сигнатуры (1,3) с целой обратной матрицей.
    eta = np.diag([1, -1, -1, -1]).astype(object)
    L = np.triu(np.array([[0, 1, -1, 2], [0, 0, 1, 0], [0, 0, 0, -1], [0, 0, 0, 0]], dtype=object))
    e = eye + L
    p = eye - L + L @ L - L @ L @ L
    G, inv = e.T @ eta @ e, p @ eta @ p.T
    assert np.array_equal(G @ inv, eye)
    rng = np.random.default_rng(211)

    def data(size):
        return rng.integers(-2, 3, size=size).astype(object)

    for shape in [(2, 2, 2, 2), (3, 1, 4, 2), (1, 3, 3, 1)]:
        B = data(shape + (4, 4))
        B[..., 3, 3] = 0
        B[..., 3, 3] = -np.trace(B, axis1=-2, axis2=-1)
        v = 2 * data(shape)
        c = data(shape)
        Y = data(shape + (4,))
        W = data((4,) + B.shape)
        X = W - transpose(W)
        A = B + c[..., None, None] * eye
        U = np.array([shift(A, i) - A + X[i] @ G for i in axes])
        b = B + (v // 2)[..., None, None] * eye
        psi = c - v // 2
        yield shape, G, inv, B, v, X, U, Y, b, psi


def compare():
    bad = 0
    nonzero = 0
    for shape, G, inv, B, v, X, U, Y, b, psi in cases():
        full = expand(B, v, U, inv, Y)
        assert full == sum(compact(G, b, psi, X, Y))
        if expand(B, v, U, inv, Y, omit=True) != full:
            bad += 1
        for i, j in product(axes, repeat=2):
            J = np.outer(eye[i], eye[j])
            dg = J.T @ G + G @ J
            di = -J @ inv - inv @ J.T
            dB = B @ J - J @ B
            dX = -J @ X - X @ J.T
            dU = U @ J - J @ U
            lhs = derivative(lambda t: expand(B + t * dB, v, U + t * dU, inv + t * di, Y))
            # Параметры при G постоянны, проверяем не пропущенную часть K_D.
            inner = derivative(lambda t: sum(compact(G, b + t * dB, psi, X + t * dX, Y)))
            angle, _, _, coupling = compact(dg, b, psi, X, Y)
            assert lhs == inner + angle + coupling, (shape, i, j, lhs, inner, angle, coupling)
            nonzero += int(angle + coupling != 0)
        print("shape", shape, "all inverse edges, equality of 16 frame derivatives, sum", full)
    assert bad and nonzero
    print(
        "Detected removal of one corner in",
        bad,
        "cases, explicit metric term in",
        nonzero,
        "directions.",
    )


if __name__ == "__main__":
    compare()
