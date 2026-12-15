"""A five-preparation projective frame for one live G / SourceI port.

The device has a single linear operation per letter with positive traces on
the tests. Equality of its normalized outputs to the target rays is an input.
The argument holds for any linear map on Hermitian matrices, hence for CP maps.
"""
import sympy as sp

from check_word_correlation import G, S, a, born, conjugation, coordinates, exact, need, same


def preparation(word):
    """Read words in chronological order, starting at the actual birth."""
    rho = born
    for letter in word:
        gate = {"G": G, "S": S}[letter]
        rho = (gate * rho * gate.H).expand()
    return coordinates(rho)


def main():
    words = ("", "G", "S", "GG", "SG")
    columns = exact(sp.Matrix.hstack(*(preparation(w) for w in words)))
    basis, extra = columns[:, :4], columns[:, 4:]
    trace = exact(sp.Matrix([[1, 0, 0, 0]]))
    same(trace * columns, exact(sp.ones(1, 5)), "unit trace")
    need(basis.rank() == 4, "four independent projectors")
    p = a**2
    weights = [16*p - 10, 9 - 14*p, 1, 1 - 2*p]
    coeff = exact(sp.Matrix(weights))
    same(basis * coeff, extra, "extra preparation in the frame")
    need(all(row[0] for row in coeff.to_list()), "all four weights nonzero")

    # Row i imposes λ_i = λ_extra. For an arbitrary linear Φ the equation
    # Φ(X_extra) = Σ c_i Φ(X_i) gives Y diag(c) [I | -1] λ = 0, where
    # Y_i are the four normalized target images and λ_j = Tr Φ(X_j).
    differences = exact(sp.eye(4).row_join(-sp.ones(4, 1)))
    diagonal = exact(sp.diag(*weights))
    common = exact(sp.ones(5, 1))
    zero = exact(sp.zeros(4, 1))
    for letter, gate in (("G", G), ("S", S)):
        targets = exact(sp.Matrix.hstack(*(preparation(w + letter) for w in words)))
        operation = exact(conjugation(gate))
        same(operation * columns, targets, "all five literal images")
        affine = basis.inv() * targets
        same(basis * affine, targets, "all five images in the original frame")
        same(exact(sp.ones(1, 4)) * affine, exact(sp.ones(1, 5)), "affine coefficients")
        frame, last = targets[:, :4], targets[:, 4:]
        same(frame * coeff, last, "same affine relation after the letter")
        # The constraints are computed directly from the five output rays.
        system = (frame * diagonal).hstack(-last)
        same(system, frame * diagonal * differences, "trace defect factorization")
        need(system.rank() == 4, "one-dimensional trace kernel")
        same(system * common, zero, "common trace scale")
        same(frame * basis.inv(), operation, "unique map after removing the scale")

        # This linear map is not required to be CP. The four basis tests
        # alone admit positive unequal scales, rejected by the fifth test.
        scales = exact(sp.diag(1, 2, 1, 1))
        hostile = frame * scales * basis.inv()
        same(hostile * basis, frame * scales, "four projective matches")
        trial = hostile * extra
        # p < 2/3 since (2/3)^2 + 2/3 > 1, so 10 - 14 p > 0.
        same(trace * trial, exact(sp.Matrix([[10 - 14*p]])), "positive fifth trace")
        need(trial.hstack(last).rank() == 2, "extra ray detects unequal scales")

    print("Exact d=2 frame: empty, G, S, GG and SG. Both trace kernels are "
          "constant, unequal scales rejected. GR_closed=false")


if __name__ == "__main__":
    main()
