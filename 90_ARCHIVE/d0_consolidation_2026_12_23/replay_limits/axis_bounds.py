"""Bound the minimum in the last sampled row of the frozen axis.py.
The bound applies to one specified binary64 matrix. Results can vary with BLAS.
Requires NumPy and python-flint. Local generation takes place in a temporary
directory. The archived inputs are read only.
"""

from pathlib import Path
import argparse
import lzma
import contextlib
import hashlib
import io
import os
import sys
import tempfile

from flint import arb, acb, acb_mat, ctx
import numpy as np

REV = "7331f53ccca2369fb58315d5258a080f412f0330"
SOURCES = (
    Path(__file__).resolve().parents[3]
    / "02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/scripts/"
)
PINS = {
    "axis.py": "4263d5edbad5a261dd05a1be0cfb5a641c1b7d101991c679396f77f89c8208c0",
    "disp3.py": "a5b6b7df0213065443b426836c623f908de03a35fc3ddebc93a2ab44b84dc7ea",
    "sigma.py": "a82060186f26306bf0b93e0b246e159c63ae0d2093d763548b66b69ad09ae8c9",
    "lattice_spectrum.py": "0b5a8e9c56fa2456898c73972d79cd9f6232beb4737dffc8be13b80268baab44",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def source(f):
    raw = (SOURCES / f).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PINS[f], f"Changed source: {f}")
    return raw


def matrix():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp).resolve()
        for name in PINS:
            (path / name).write_bytes(source(name))
        prev = Path.cwd()
        entries = sys.path[:]
        try:
            os.chdir(path)
            sys.path.insert(0, str(path))
            with contextlib.redirect_stdout(io.StringIO()):
                from sigma import S, F
            for f in ("sigma", "disp3", "lattice_spectrum"):
                require(Path(sys.modules[f].__file__).resolve().parent == path, f)
            p = np.array([0.6, -0.4, 0.5])
            q = 0.1
            k = q * np.array([1, *(p / np.linalg.norm(p))])
            h = S.T @ F(k) @ S
            require(h.shape == (45, 45) and np.isfinite(h).all(), "binary64 sample")
            return h, q**4
        finally:
            os.chdir(prev)
            sys.path[:] = entries


def real(x):
    a, b = float(x).as_integer_ratio()
    return arb(a) / b


def convert(v):
    return acb_mat([[acb(real(z.real), real(z.imag)) for z in row] for row in v])


def norm(v):
    return sum(abs(z) ** 2 for z in v.entries()).sqrt()


def star(a):
    return a.transpose().conjugate()


def bound(h, scale):
    a = h[:, [j for j in range(45) if j != 16]]
    b = -h[:, 16]
    u, s, vh = np.linalg.svd(a, full_matrices=False)
    mu0 = 1e-14**2
    terms = s * (u.conj().T @ b) / (s**2 + mu0)
    cap = 10**6
    require(np.linalg.norm(terms) <= cap, "different cap regime")
    orig = vh.conj().T @ terms
    print("NumPy residual / q^4", np.linalg.norm(a @ orig - b) / scale)
    ctx.prec = 384
    scale = real(scale)
    a = convert(a)
    b = convert(b[:, None])
    old = convert(orig[:, None])
    require(norm(old) < cap, "original solution inadmissible")
    print("Same vector, reevaluated", (norm(a * old - b) / scale).str(12))
    # A positive regularization is used to propose a vector. Neither
    # feasibility nor optimality rely on the accuracy of this solve.
    gram = star(a) * a
    target = star(a) * b

    def solve(mu):
        lhs = acb_mat(gram)
        for i in range(44):
            lhs[i, i] += mu
        return lhs.solve(target).mid()

    x = solve(real(mu0))
    require(norm(x) < cap, "new solution inadmissible")
    print("Same regularization at higher precision", (norm(a * x - b) / scale).str(12))
    # For every admissible z and nonzero w,
    # ||Az-b|| >= (|w* b| - cap ||w* A||) / ||w||.
    # The other inequality uses one explicit feasible vector.
    x = solve(arb(2) ** -300)
    if not norm(x) < cap:
        lo, hi = arb(2) ** -300, real(mu0)
        for _ in range(80):
            m = (lo * hi).sqrt()
            if norm(solve(m)) < cap:
                hi = m
            else:
                lo = m
        x = solve(hi)
    require(norm(x) < cap, "primal constraint")
    r = b - a * x
    w = r.mid()
    require(norm(w) > 0, "dual vector")
    lower = (abs((star(w) * b)[0, 0]) - cap * norm(star(w) * a)) / (norm(w) * scale)
    upper = norm(r) / scale
    print("Norm of feasible witness", norm(x).str(14))
    print("Certified minimum / q^4", lower.str(15), upper.str(15))
    require(lower > 0 and upper < arb("1e-9") and upper - lower < arb("1e-18"), "inconclusive")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--frozen", action="store_true", help="Use the exact matrix retained from the audit"
    )
    args = parser.parse_args()
    if args.frozen:
        payload = Path(__file__).with_name("axis-h.xz").read_bytes()
        require(
            hashlib.sha256(payload).hexdigest()
            == "2c1ea20fce53c78e9542caa869b279b0b317a9f888fa42b34f0338c339283567",
            "archive bytes",
        )
        data = lzma.decompress(payload)
        require(
            hashlib.sha256(data).hexdigest()
            == "5111da91e39a6e889381484706d072618b0173e14da814c0d3f63a4958e0beec",
            "H bytes",
        )
        h = np.frombuffer(data, dtype="<c16").reshape(45, 45)
        scale = 0.1**4
    else:
        h, scale = matrix()
    print(
        "Mode",
        "stored matrix" if args.frozen else "local generation",
        "source revision",
        REV,
        "NumPy",
        np.__version__,
    )
    print(
        "H little-endian complex128 SHA-256", hashlib.sha256(h.astype("<c16").tobytes()).hexdigest()
    )
    bound(h, scale)


if __name__ == "__main__":
    main()
