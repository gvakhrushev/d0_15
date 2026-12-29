"""Use the existing renderers to check or update dependent files together."""
from pathlib import Path

import assumption_review
import book_claim_coverage
import generate_lean_views


def render(root: Path) -> dict[Path, str]:
    """Resolve every input before opening an output for writing."""
    registry = root / "02_REGISTRY"
    lean = root / "03_FORMALIZATION/D0"
    coverage, aliases, *_ = book_claim_coverage.render_views(root)
    return {
        registry / "aliases.csv": aliases,
        registry / "book_claim_coverage.csv": coverage,
        registry / "assumption_review.csv": assumption_review.render(root)[0],
        lean / "All.lean": generate_lean_views.render_all(registry),
        lean / "TheoremLedger/ClaimMap.lean": generate_lean_views.render_claimmap(registry),
    }


def synchronize(root: Path, *, refresh: bool) -> list[Path]:
    expected = render(root)
    stale = [path for path, content in expected.items()
             if not path.exists() or path.read_text(encoding="utf-8") != content]
    if refresh:
        for path in stale:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected[path].encode("utf-8"))
    return [path.relative_to(root) for path in stale]
