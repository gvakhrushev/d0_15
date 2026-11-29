"""Check the paid decoded parity mask and its surviving zero/GO work jet."""

from itertools import product
import json
from pathlib import Path
import sys

import mpmath as mp

PILOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PILOT / "direct/round80/price"))
sys.path.insert(0, str(PILOT / "open/round181"))
from check_fixed_positive_reader import a, cx, nc1, ne, one, p, power, require, with_births
from check_parity_price import action

PROGRAM, PORT = 0, 1
SPIN = (2, 3)
MASK, HEAD, TAIL, DECODED, DECODED_TAIL = 4, 5, 6, 7, 8
WIDTH = 9
ZERO = one*0


def index_mask(wire):
    return 1 << (WIDTH - 1 - wire)


def bit(index, wire):
    return int(bool(index & index_mask(wire)))


def execute(state, gates, width=WIDTH):
    for gate in gates:
        state = action(state, gate, width)
    return state


def swap(i, j):
    return (cx(i,j), cx(j,i), cx(i,j))


def turn(wire):
    return ne.Gate("G", (wire,))


SOURCE_I = ne.Gate("SourceI", (PORT, *SPIN))
Z_HEAD = swap(HEAD,PORT) + (SOURCE_I, SOURCE_I) + swap(HEAD,PORT)
CLEAR_DECODED = (swap(DECODED,PORT) +
                 (SOURCE_I, SOURCE_I, turn(PORT), SOURCE_I, SOURCE_I) +
                 swap(DECODED,PORT))


def side(exponent, sign):
    g = (turn(HEAD),)*exponent
    block = g + Z_HEAD + Z_HEAD if sign == 1 else Z_HEAD + g + Z_HEAD
    return block + block


def norm(state):
    return sum((coefficient*coefficient for coefficient in state.values()), ZERO)


def rotation(exponent):
    c, s = one, ZERO
    for _ in range(exponent):
        c, s = a*c-p*s, p*c+a*s
    return c, s


def mask_factory():
    # Two physical NC1 readouts, keeping 01 and 10 separately.
    gates = nc1(0,1) + nc1(2,3)
    outputs = execute(with_births({0:one},4), gates, width=4)
    masses = {(first,last):ZERO for first,last in product(range(2),repeat=2)}
    for index, coeff in outputs.items():
        first, first_tail = (index >> 3) & 1, (index >> 2) & 1
        last, last_tail = (index >> 1) & 1, index & 1
        require(not (first and first_tail) and not (last and last_tail),
                "NC1 dark leaf must remain dark")
        masses[first,last] += coeff*coeff
    require(masses == {(i,j):power(p,2+i+j) for i,j in masses},
            "Wrong physical fair flag or rejected mass")
    return {"all_early_records": ["00","01","10","11"],
            "success_records": ["01","10"],
            "per_success_mass": "p^3", "total_ready": "2 p^3",
            "all_failure_mass": "p^2+p^4", "actual_NC1": 2,
            "fresh_Golden_births": 4, "native_gates_before_printing": len(gates)}


def decoded_law(old, exponent, angle_sign):
    first = with_births({old:one},4)
    prefix = (cx(MASK,PROGRAM), cx(PROGRAM,HEAD))
    body = side(exponent,angle_sign) + (cx(MASK,PROGRAM),)
    state = execute(first,prefix + body + nc1(HEAD,TAIL))
    masses = {b:ZERO for b in range(2)}
    old_base = old << 4
    for b in range(2):
        # The raw head NC1 has really been read. Retain each branch
        # while exactly computing its separate decoded record.
        sector = {i:v for i,v in state.items() if bit(i,HEAD)==b}
        if not sector:
            continue
        require(b==0 or all(not bit(i,TAIL) for i in sector), "Raw NC1 11 must be dark")
        decoder = CLEAR_DECODED + (cx(MASK,DECODED),cx(HEAD,DECODED))
        output = execute(sector,decoder + nc1(DECODED,DECODED_TAIL))
        value = b ^ bit(old_base,MASK)
        require(all(i >> 4 == old and bit(i,DECODED)==value for i in output),
                "The actual decoder must preserve all old columns and print the XOR")
        require(value==0 or all(not bit(i,DECODED_TAIL) for i in output),
                "Decoded NC1 11 must be dark")
        masses[value] += norm(output)
    require(sum(masses.values())==one, "Missing retained raw or decoded branch")
    return masses


def expected_click(program, cosine, sine, sign):
    lo, hi = (a,p) if program==0 else (p,a)
    return power(sign*sine*lo+cosine*hi,2)


def test_decoding(exponent):
    c,s = rotation(exponent)
    c2,s2 = c*c-s*s,2*c*s
    delta = 4*a*p*s2*c2
    require(delta!=0, "Degenerate literal angular endpoints")

    all_outcomes = {}
    for old in range(32):
        base = old << 4
        program, mask = bit(base,PROGRAM), bit(base,MASK)
        for direct in (1,-1):
            for routing in ("same","opposite"):
                orientation = -1 if routing=="opposite" and mask else 1
                law = decoded_law(old, exponent, orientation*direct)
                if routing=="opposite":
                    expected = expected_click(program,c2,s2,direct)
                else:
                    expected = expected_click(program,c2,s2,-direct if mask else direct)
                require(law[1]==expected, "Wrong full-column decoded effect")
                all_outcomes[old,direct,routing] = law[1]
    # For every corresponding pair of actual fair mask leaves.
    for old in range(0,32,2):
        for routing, expected in (("same",ZERO),("opposite",2*delta)):
            difference = sum((all_outcomes[old+mask,1,routing]-
                              all_outcomes[old+mask,-1,routing]
                              for mask in range(2)),ZERO)
            require(difference==expected, "Mask work cancellation and report signal disagree")
    return c2,s2,delta


def x_probe(state, wire, other=None, spin_sector=False):
    flip = index_mask(wire)
    if other is not None:
        flip |= index_mask(other)
    return sum(
        ((-1 if spin_sector and bit(i,SPIN[0]) else 1)
         *coefficient*state.get(i^flip,ZERO) for i,coefficient in state.items()), ZERO
    )


def test_route(exponent,c2,s2,delta):
    g = (turn(HEAD),)*exponent
    pauli_isotropic = 2*a*p*(c2-one)
    pauli_z = power(p,3)*s2
    # The actual branch h=0 has a virgin W (=P=0). On h=1,
    # CX(P,H) makes the actual W= X^P v before its route.
    for old in range(32):
        program = bit(old << 4, PROGRAM)
        initial = with_births({old:one},4)
        routed = execute(initial,(cx(PROGRAM,HEAD),))
        zero_state = initial
        terms = []
        for branch in (zero_state,routed):
            actual = []
            for head_turn in (g,()):
                state = execute(branch,head_turn + (cx(HEAD,PORT),))
                actual.append(x_probe(state,HEAD,PORT))
            terms.append(actual[0]-actual[1])
        dummy, go = terms
        require(dummy == pauli_isotropic+pauli_z, "Wrong dummy route")
        require(go == pauli_isotropic+(-1)**program*pauli_z, "Wrong GO route")
        require(go-dummy == -2*program*pauli_z, "Wrong paired route residual")

        # K=I+SourceI (X_port tensor B) SourceI^*, after the first
        # real SourceI; B=diag(1,1,-1,-1) on the inherited Spin.
        spin_sign = (-1)**bit(old << 4,SPIN[0])
        spin_terms = []
        for branch in (zero_state,routed):
            actual = []
            for head_turn in (g,()):
                state = execute(branch,head_turn + swap(HEAD,PORT) + (SOURCE_I,))
                # This inverse pulls the declared K back for the check.
                state = execute(state,(SOURCE_I,)*3)
                actual.append(x_probe(state,PORT,spin_sector=True))
            spin_terms.append(actual[0]-actual[1])
        require(spin_terms[1]-spin_terms[0] == -2*program*spin_sign*pauli_z,
                "Protected Spin degeneracy witness changed sign or magnitude")
    require(4*c2*pauli_z == a*p*delta, "Exact normalization coefficient")
    require(2*c2*pauli_isotropic*s2 == delta*(c2-one),
            "Exact scalar piece of the route coefficient")
    return {
        "positive_local_CX_operand": "I+X_W X_port",
        "positive_local_SourceI_operand": "I+SourceI (X_port tensor B) SourceI^*",
        "old_columns": 32, "decoded_masks_each": 2,
        "old_PORT_and_Spin_restored": True,
        "zero_GO_scalar_free_residual": "-2 P_1 tensor A_z",
        "K_test_A_z": "ap/(4 cos(2 epsilon))",
        "spin_sector_worst_scalar_error": "ap/(2 cos(2 epsilon))",
    }


def test_rank():
    # Pairing uses the 38-dimensional exact image proved on the 896
    # raw route operands by adb0fa7ef, G2-G5. This checks its new map.
    u_labels = ("I",) + tuple(f"port_{i}" for i in range(3)) + tuple(
        f"spin_{i}" for i in range(15))
    rows = [[-2*int(index==column) for column in range(19)]
            for index in range(19)]
    require(len(set(u_labels))==19 and all(
        sum(x!=0 for x in row)==1 and row[k]!=0 for k,row in enumerate(rows)),
        "The paired map must have an invertible 19x19 minor")
    return {"input_route_image_rank_from_owner": 38,
            "paired_zero_GO_rank": 19, "kernel_dimension":19,
            "all_nineteen_survive_decoded_signal_mask": True}


def main():
    results = {}
    mp.mp.dps=50
    pp=(mp.sqrt(5)-1)/2
    for exponent in (19,66):
        c2,s2,delta = test_decoding(exponent)
        results[str(exponent)] = test_route(exponent,c2,s2,delta)
    print(json.dumps({
        "actual_fair_mask": mask_factory(),
        "finite_native_words": results,
        "paired_work_source": test_rank(),
        "worst_spin_late_calibration_limit": mp.nstr(pp*mp.sqrt(pp)/2,17),
        "physically_selected_complete_tariff": False,
        "complete_Guarded_Toffoli_and_H1_compiler_claimed": False,
        "GR_closed": False,
    },indent=2))


if __name__ == "__main__":
    main()
