"""Limited phrase checks used by the two book guards."""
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
