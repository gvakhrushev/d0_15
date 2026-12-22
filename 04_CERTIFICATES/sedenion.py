"""Shared signed Cayley–Dickson table for Book 04 §04.8."""
from functools import lru_cache


@lru_cache(None)
def basis_mul(level: int, i: int, j: int) -> tuple[int, int]:
    """Return (sign,k) with e_i*e_j = sign*e_k in CD^level(Z)."""
    if level == 0:
        return (1, 0)
    half = 1 << (level - 1)

    def basis_conj(k: int) -> tuple[int, int]:
        return (1 if k == 0 else -1, k)

    if i < half and j < half:
        return basis_mul(level - 1, i, j)
    if i < half <= j:
        # (a,0)(0,d) = (0,d*a)
        s, k = basis_mul(level - 1, j - half, i)
        return (s, k + half)
    if j < half <= i:
        # (0,b)(c,0) = (0,b*conj(c))
        sc, cj = basis_conj(j)
        s, k = basis_mul(level - 1, i - half, cj)
        return (sc * s, k + half)

    # (0,b)(0,d) = (-conj(d)*b,0)
    sd, dj = basis_conj(j - half)
    s, k = basis_mul(level - 1, dj, i - half)
    return (-sd * s, k)


TABLE = tuple(tuple(basis_mul(4, i, j) for j in range(16)) for i in range(16))


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)
