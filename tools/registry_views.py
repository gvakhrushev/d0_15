"""Use the existing renderers to check or update dependent files together."""
from pathlib import Path

import assumption_review
import book_claim_coverage
import book_ownership_index
import generate_lean_views
import render_work_status


def render(root: Path) -> dict[Path, str]:
    """Resolve every input before opening an output for writing."""
    registry = root / "02_REGISTRY"
    lean = root / "03_FORMALIZATION/D0"
    coverage, aliases, *_ = book_claim_coverage.render_views(root)
    status, readme, status_path, readme_path = render_work_status.generate_views(root)
    return {
        registry / "aliases.csv": aliases,
        registry / "book_claim_coverage.csv": coverage,
        registry / "book_ownership_index.csv": book_ownership_index.render(registry / "claims.csv")[0],
        registry / "assumption_review.csv": assumption_review.render(root)[0],
        lean / "All.lean": generate_lean_views.render_all(registry),
        lean / "TheoremLedger/ClaimMap.lean": generate_lean_views.render_claimmap(registry),
        status_path: status,
        readme_path: readme,
    }


def synchronize(root: Path, *, refresh: bool) -> list[Path]:
    expected = render(root)
    stale = [path for path, content in expected.items()
             if not path.exists() or path.read_text(encoding="utf-8") != content]
    if refresh:
        # aliases.csv contains human judgments. Only its line references
        # are computed. The README renderer owns just the status block.
        for path in stale:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected[path].encode("utf-8"))
    return [path.relative_to(root) for path in stale]
