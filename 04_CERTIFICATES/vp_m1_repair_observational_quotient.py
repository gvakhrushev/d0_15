#!/usr/bin/env python3
"""The extension test uses independent Boolean components and explicit identifications."""
from collections import defaultdict
from itertools import product

DISCRIMINATIONS = (
    ("comparison-0", "reading"),
    ("comparison-1", "reading"),
    ("one-loop", "history"),
    ("order-memory", "op_pair"),
)


def quotient_classes(items=DISCRIMINATIONS):
    classes = defaultdict(list)
    for witness, observation in items:
        classes[observation].append(witness)
    return {k: tuple(v) for k, v in classes.items()}


def possible_values(components, observations, target):
    names = sorted(set(components.values()))
    # A component receives one Boolean assignment even when two labels share it.
    values = set()
    for bits in product((False, True), repeat=len(names)):
        state = dict(zip(names, bits))
        if all(state[components[key]] == value for key, value in observations.items()):
            values.add(state[components[target]])
    return values


def main():
    classes = quotient_classes()
    if set(classes) != {"reading", "history", "op_pair"} or len(classes) != 3:
        raise AssertionError("unexpected classes")
    if (classes["reading"] != ("comparison-0", "comparison-1")
            or len(quotient_classes(DISCRIMINATIONS[:-1])) != 2):
        raise AssertionError("lost duplicate or class-deletion control")
    components = {k: k for k in (*classes, "theta")}
    if "theta" in classes:
        raise AssertionError("extension already present")
    for bits in product((False, True), repeat=len(classes)):
        held = dict(zip(classes, bits))
        if possible_values(components, held, "theta") != {False, True}:
            raise AssertionError("disconnected label fixed by existing observations")
        for name in classes:
            if possible_values(components, {name: held[name]}, "theta") != {False, True}:
                raise AssertionError("disconnected label fixed by one reading")
            linked = dict(components, theta=name)
            if possible_values(linked, held, "theta") != {held[name]}:
                raise AssertionError("a connected component must reproduce the reading")
    print("Three classes for the given observation rule. A disconnected extra label remains free.")
    print("PASS_M1_REPAIR_OBSERVATIONAL_QUOTIENT")


if __name__ == "__main__":
    main()
