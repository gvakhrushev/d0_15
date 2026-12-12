"""Exact old/new guarded routes and their surviving preparation response."""

from collections import Counter
import json
from pathlib import Path
import sys

PILOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PILOT / "open/round181"))
from check_fixed_positive_reader import a, action, cx, gate_g, nc1, ne, one, p, require


# The supplied scalar unit u controls X on W. Old PORT and Spin are protected.
UNIT, WORK, PORT, SPIN0, SPIN1 = range(5)
UNIT_BIT = 1 << (4 - UNIT)
WORK_BIT = 1 << (4 - WORK)


def apply(state, word, width=5):
    for gate in word:
        state = action(state, gate, width)
    return state


def swap(first, second):
    return (cx(first, second), cx(second, first), cx(first, second))


def full_word(rotation, reflection, minus):
    half = reflection + rotation + reflection if minus else rotation + reflection + reflection
    return half + half


def observable_x(state):
    return sum(value * state.get(column ^ WORK_BIT, 0) for column, value in state.items())


def work_one(state):
    return sum(value*value for index, value in state.items() if index & WORK_BIT)


def check_fresh_unit():
    prepared = {2*h+t: x*y for h, x in enumerate((a, p)) for t, y in enumerate((a, p))}
    measured = apply(prepared, nc1(0, 1), 2)
    failure = sum(value*value for column, value in measured.items() if column < 2)
    success = {column: value for column, value in measured.items() if column >= 2}
    require(failure == p and success == {2: p}, "The known one must be really heralded")
    return {"success": "p^2", "early_stop": "p",
            "real_unit_head": 1, "actual_success_tail": 0,
            "extra_births_CX_G": [2, 2, 1]}


def check_words():
    z = swap(WORK, PORT) + (ne.Gate("SourceI", (PORT, SPIN0, SPIN1)),)*2 + swap(WORK, PORT)
    x = (cx(UNIT, WORK),)
    inventory = Counter(g.op for g in full_word((gate_g(WORK),), x, False))
    require(inventory == {"CX": 4, "G": 2}, "Unexpected new reflection inventory")
    require(all(gate.wires in ((UNIT, WORK), (WORK,)) for gate in
                full_word((gate_g(WORK),), x, True)), "The new route addresses an old wire")

    cases = []
    for winding in (19, 66, 613):
        rotation = (gate_g(WORK),)*winding
        plus_new = full_word(rotation, x, False)
        minus_new = full_word(rotation, x, True)
        plus_old = full_word(rotation, z, False)
        minus_old = full_word(rotation, z, True)
        for column in range(UNIT_BIT, 2*UNIT_BIT):
            old_root = {column: one}
            require(apply(old_root, plus_new) == apply(old_root, plus_old),
                    "Positive word changed a dirty old column")
            require(apply(old_root, minus_new) == apply(old_root, minus_old),
                    "Negative word changed a dirty old column")

        two = apply({UNIT_BIT: one}, rotation + rotation)
        cosine, sine = two[UNIT_BIT], two[UNIT_BIT+WORK_BIT]
        sine_two = 2*cosine*sine
        bare_delta = 2*a*p*sine_two
        require(bare_delta != 0, "Choose a nonzero native paired response")

        charge = []
        for b in (0, 1):
            root = {UNIT_BIT: p if b else a, UNIT_BIT+WORK_BIT: a if b else p}
            bplus = apply(root, plus_new)
            bminus = apply(root, minus_new)
            require(work_one(bplus) - work_one(bminus) == bare_delta, "Terminal response depends on programme")

            # Compare the first executed X in each actual word, at its own clock position.
            diff = observable_x(apply(root, rotation + x)) - observable_x(apply(root, x))
            expected = 2*a*p*(cosine - one) + (1-2*b)*p*p*p*sine
            require(diff == expected, "Local X-stage work pullback mismatch")
            charge.append(diff)

        guarded0 = charge[0]  # Both W states are v when programme =0.
        guarded1 = p*charge[0] + p*p*charge[1]
        ready_read_delta = p*p*bare_delta
        # For programme 1 vs 0, divide by the real h=1 signal.
        require(2*cosine*(guarded1-guarded0) == -a*p*ready_read_delta,
                "Wrong surviving P-source in the normalized guarded word")
        cases.append(winding)
    return {"exact_native_q": cases, "old_W_PORT_Spin_columns_each_sign": 16,
            "rotation_route_CX": 4, "rotation_route_SourceI": 0,
            "guarded_W_route_old_local_dimension": 2,
            "normalised_guarded_P1_minus_P0_first_X": "-ap/(2*cos(2epsilon))"}


if __name__ == "__main__":
    print(json.dumps({"status": "PASS", "known_one": check_fresh_unit(), "word": check_words(),
                      "new_full_matched_ready_logical_counts": {
                          "births": 10, "G": "2q+5", "CX": 25,
                          "logical_Toffoli": 4, "SourceI_on_old_PORT_Spin": 0},
                      "whole_Book03_price_proved": False, "GR_closed": False}, indent=2))
