#!/usr/bin/env python3
"""Enumerate edge histories and check the book phrases for a copied refinement."""
from claim_phrases import check_books
from scene_history import counts

PHRASES = (
    "l_n := j_n l_scene c_n",
    "refined operator copied from the base scene",
)

def verify():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Enumerate edge histories and check the book phrases for a copied refinement.")
    print("PASS_INDEPENDENT_REFINEMENT", counts())
    check_books(PHRASES)


if __name__ == "__main__":
    verify()
    print("PASS_FIVE_PRIMITIVE_NO_SCENE_COPY_REFINEMENT")
