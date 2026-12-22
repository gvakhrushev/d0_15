#!/usr/bin/env python3
"""Check the band obstruction and a short list of forbidden affirmative phrases."""
import re
from pathlib import Path

from vp_vnext_af_d0_spectral_invariant_comparison import profiles

BOOKS = Path(__file__).resolve().parents[1] / "01_BOOKS"
FORBIDDEN = (
    '34 minus 1 proves the d0 scene',
    'af tower is now the d0 physical carrier',
    'af tower is the d0 physical carrier',
    'dirac scale is phi^n by definition',
    'af quotient derives alpha',
    'af quotient predicts n_s',
    'af quotient predicts ns',
    'af quotient derives higgs vev',
    'smooth manifold follows automatically',
    'all vnext+1 fronts closed',
    'all vnext+1 fronts are closed',
)
NEGATION = re.compile(r"\b(?:no|never|without|not|no primitive)\b")


def hits(text):
    # Normalize soft wraps and keep a negation inside its own clause.
    for clause in re.split(r"[.;!?]|\n\s*\n|\b(?:but|however|yet)\b", text.lower()):
        line = " ".join(clause.split())
        for phrase in FORBIDDEN:
            for match in re.finditer(re.escape(phrase), line):
                if not NEGATION.search(line[max(0, match.start()-40):match.start()]):
                    yield phrase


def main():
    af, scene = profiles()
    if len(af) >= len(scene) or sum(af) != sum(scene):
        raise AssertionError("expected fewer bands at equal total size")
    paths = sorted(BOOKS.glob("BOOK_*.md"))
    if len(paths) != 10:
        raise AssertionError("check all ten books")
    for path in sorted(BOOKS.rglob("*.md")):
        findings = sorted(set(hits(path.read_text(encoding="utf-8"))))
        if findings:
            raise AssertionError((path, findings))
    for phrase in FORBIDDEN:
        if list(hits("we do not claim the " + phrase)):
            raise AssertionError(("negation", phrase))
        if list(hits("no match. the " + phrase.replace(" ", "\n", 1))) != [phrase]:
            raise AssertionError(("missed positive", phrase))
    print("PASS_VNEXT33_NO_OVERCLAIM  profile mismatch and named wording checks")


if __name__ == "__main__":
    main()
