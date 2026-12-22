"""Limited phrase checks used by the book guards."""
import re

NEG = re.compile(
    r"\b(?:no|not|never|without|cannot|neither|rejects?|forbids?|\w+n't)"
    r"\s+(?:(?:claim(?:s|ing)?|say(?:ing)?|write|assert(?:ing)?|mean|conclude|that|the phrase|the|a)\s+)*$",
    re.I,
)


def affirmative_hits(prose, forbidden):
    """Local spelling and negation check, with no carryover between sentences."""
    text = re.sub(r"\s+", " ", re.sub(r"[*`]", "", prose))
    return [phrase for phrase in forbidden
            if any(not NEG.search(text[:m.start()])
                   for m in re.finditer(re.escape(phrase), text, re.I))]


def check_books(phrases):
    """Check the listed spellings in each book, including a control per spelling."""
    from pathlib import Path

    books = list((Path(__file__).resolve().parents[1] / "01_BOOKS").glob("BOOK_*.md"))
    if not books:
        raise ValueError("no books to scan")
    for path in books:
        hits = affirmative_hits(path.read_text(encoding="utf-8"), phrases)
        if hits:
            raise ValueError(f"{path.name} {hits}")
    for phrase in phrases:
        if phrase not in affirmative_hits("No gaps. " + phrase, phrases):
            raise AssertionError(f"missed {phrase}")
        if affirmative_hits("Do not claim that " + phrase, [phrase]):
            raise AssertionError(f"missed local negation of {phrase}")
    print(f"PASS_PHRASES {len(phrases)} expressions in {len(books)} books")
    print("FAIL_PLANTED_PHRASES_CAUGHT")
