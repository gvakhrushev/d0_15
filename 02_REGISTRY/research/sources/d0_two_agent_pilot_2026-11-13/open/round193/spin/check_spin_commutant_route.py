"""Exact protected-Spin commutant and guarded SourceI prefix checks."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import sys

import sympy as sp


PIN = "222eafaffa4b30f175919a32c940534b82f3a2b9af89c7897d318dd004a2007c"
P_WIRE, PORT, SPIN_HI, SPIN_LO, H, TAIL, D, W, REPORT = range(9)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def load_native():
    sources = Path(__file__).resolve().parents[4]
    path = sources / "d0_native_execution_domain_2026-10-24" / "native_execution.py"
    require(sha256(path.read_bytes()).hexdigest() == PIN, "Pinned native capability")
    spec = spec_from_file_location("d0_b193_native", path)
    native = module_from_spec(spec)
    sys.modules[spec.name] = native
    spec.loader.exec_module(native)
    return native


def check_commutants(native):
    li = native.L_I
    lj = sp.Matrix([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]])
    require(li*li == -sp.eye(4) and lj*lj == -sp.eye(4) and li*lj == -lj*li,
            "Actual left quaternion multiplication and the additional j axis")

    def unit(i, j):
        matrix = sp.zeros(4)
        matrix[i, j] = 1
        return matrix

    diagonal = [unit(i, i) for i in range(4)]
    symmetric = diagonal + [unit(i, j)+unit(j, i) for i in range(4) for j in range(i+1, 4)]
    skew = [unit(i, j)-unit(j, i) for i in range(4) for j in range(i+1, 4)]

    def kernel_size(basis, axes):
        equations = [[entry for axis in axes for entry in matrix*axis-axis*matrix]
                     for matrix in basis]
        return len(basis)-sp.Matrix(equations).rank()

    sym_i, skew_i = (kernel_size(basis, [li]) for basis in (symmetric, skew))
    sym_ij, skew_ij = (kernel_size(basis, [li, lj]) for basis in (symmetric, skew))
    diag_i = kernel_size(diagonal, [li])
    require((sym_i, skew_i, diag_i, sym_ij, skew_ij) == (4, 4, 2, 1, 3), "Exact ranks")

    pi = sp.diag(1, 1, 0, 0)
    projector = sp.kronecker_product(sp.diag(0, 1), pi)
    require(projector*projector == projector and projector.T == projector, "Positive local mark")
    retained = sp.kronecker_product(sp.eye(2), pi)
    require(retained*native.SOURCE_I_LOCAL == native.SOURCE_I_LOCAL*retained, "Thin-gate invariant")
    for gate in (native.Gate("G", (SPIN_HI,)), native.Gate("CX", (W, SPIN_LO))):
        execution = native.Execution(9, (), (), (gate,), native.G_CX_SOURCE_I,
                                     PORT, (SPIN_HI, SPIN_LO))
        require(not native.is_member(execution, max_qubits=9, max_expanded_stages=1),
                "The actual native validator rejects direct G/CX on protected Spin")
    return {
        "SourceI_complex_Hermitian": sym_i+skew_i,
        "SourceI_real_symmetric": sym_i,
        "SourceI_computational_diagonal": diag_i,
        "left_Q8_complex_Hermitian_if_j_available": sym_ij+skew_ij,
        "left_Q8_real_symmetric_if_j_available": sym_ij,
    }


class GoldenPrefix:
    def __init__(self, native):
        self.field = native.GOLDEN_FIELD
        self.zero, self.one = self.field.zero, self.field.one
        self.a = self.field.from_sympy(native.A)
        self.p = self.a**2
        self.li = native.L_I

    @staticmethod
    def toggle(vector, controls, target):
        mask = sum(1 << wire for wire in controls)
        return {k ^ ((1 << target) if k & mask == mask else 0): value
                for k, value in vector.items()}

    def birth(self, vector, wire):
        out = {}
        for key, value in vector.items():
            require(not key & (1 << wire), "Fresh physical birth")
            out[key] = self.a*value
            out[key | (1 << wire)] = self.p*value
        return out

    def rotation(self, vector, wire, cosine, sine):
        out = {}
        for key, value in vector.items():
            other = key ^ (1 << wire)
            sign = -1 if key & (1 << wire) else 1
            out[key] = out.get(key, self.zero) + cosine*value
            out[other] = out.get(other, self.zero) + sign*sine*value
        return out

    def ng(self, vector, wire):
        return self.rotation(vector, wire, self.a, self.p)

    def nc1(self, vector):
        vector = self.toggle(vector, (H,), TAIL)
        vector = self.ng(vector, TAIL)
        return self.toggle(vector, (H,), TAIL)

    def fredkin(self, vector, first, second):
        vector = self.toggle(vector, (second,), first)
        vector = self.toggle(vector, (H, first), second)
        return self.toggle(vector, (second,), first)

    def exchange(self, vector):
        vector = self.toggle(vector, (W,), PORT)
        vector = self.toggle(vector, (PORT,), W)
        return self.toggle(vector, (W,), PORT)

    def source_i(self, vector):
        out = {}
        for key, value in vector.items():
            if key & (1 << PORT):
                col = 2*((key >> SPIN_HI) & 1) + ((key >> SPIN_LO) & 1)
                row = next(row for row in range(4) if self.li[row, col])
                key ^= (((col ^ row) >> 1) << SPIN_HI) | (((col ^ row) & 1) << SPIN_LO)
                value *= int(self.li[row, col])
            out[key] = value
        return out

    def prefix(self, root, h):
        vector = {root: self.one}
        for wire in (H, TAIL):
            vector = self.birth(vector, wire)
        vector = {k: v for k, v in self.nc1(vector).items() if (k >> H) & 1 == h}
        for wire in (D, W):
            vector = self.birth(vector, wire)
        vector = self.fredkin(vector, P_WIRE, D)
        vector = self.birth(vector, REPORT)
        vector = self.toggle(vector, (D,), REPORT)
        return self.fredkin(vector, REPORT, W)

    def power(self, steps):
        cosine, sine = self.one, self.zero
        for _ in range(steps):
            cosine, sine = self.a*cosine-self.p*sine, self.p*cosine+self.a*sine
        return cosine, sine

    def mark(self, vector):
        return sum((value*value for k, value in vector.items()
                    if k & (1 << PORT) and not k & (1 << SPIN_HI)), self.zero)


def check_source(native):
    word = GoldenPrefix(native)
    for bits in product((0, 1), repeat=4):
        root = sum(value << wire for value, wire in zip(bits, (W, PORT, SPIN_HI, SPIN_LO)))
        vector = word.exchange({root: word.one})
        vector = word.source_i(word.source_i(vector))
        require(word.exchange(vector) == {root: (-1 if bits[0] else 1)*word.one},
                "Actual complete Z route returns arbitrary old port/Spin")

    checked = 0
    for q in (19, 66, 613):
        c, s = word.power(q)
        contrast = (word.a*s+word.p*c)**2-word.p**2
        sin4 = 4*c*s*(c*c-s*s)
        signal = 2*word.a*word.p**3*sin4
        require(signal != word.zero and contrast != word.zero, "Actual nonzero native secant")
        for port, spin_hi, spin_lo in product((0, 1), repeat=3):
            root = (port << PORT) | (spin_hi << SPIN_HI) | (spin_lo << SPIN_LO)
            difference = word.zero
            for h in (0, 1):
                pref = word.prefix(root, h)
                plus = word.source_i(word.exchange(word.rotation(pref, W, c, s)))
                minus = word.source_i(word.exchange(pref))
                delta = word.mark(plus)-word.mark(minus)
                require(delta == word.p**(1+h)*(1-spin_hi)*contrast,
                        "Both actual h masses at first physical SourceI")
                difference += delta
                checked += 1
            require(difference/signal == (1-spin_hi)*contrast/signal,
                    "Exact normalized positive work on every classical old column at P=0")
    return checked


def main():
    native = load_native()
    print(json.dumps({
        "commutants": check_commutants(native),
        "guarded_field_branches_checked": check_source(native),
        "native_powers": [19, 66, 613],
        "normalized_limit_difference": "1/(4*p^2)",
        "guard_Toffoli_factories_expanded": False,
        "actual_tariff_chosen": False,
        "GR_closed": False,
    }, indent=2))


if __name__ == "__main__":
    main()
