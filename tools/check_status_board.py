"""Compare the published counts and review questions with the source registries."""
from collections import Counter
import csv
import json
from pathlib import Path

REG = Path(__file__).resolve().parents[1] / '02_REGISTRY'


def rows(filename):
    with (REG / filename).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    board = (REG / 'STATUS_BOARD.md').read_text(encoding='utf-8')
    claims = rows('claims.csv')
    lean = Counter(r['lean_status'] for r in claims)
    release = Counter(r['release_status'] for r in claims)
    missing = sum(not r['book_mentions'] for r in rows('book_claim_coverage.csv'))
    bridges = sum(r['uses_bridge_assumptions'] == 'True' for r in claims)
    phrases = [
        '# GR_closed=false',
        f'contains {len(claims)} claims:',
        f"{lean['LEAN_PROVED']} with status LEAN_PROVED",
        f"{lean['PYTHON_CERTIFIED']} with PYTHON_CERTIFIED",
        f"{lean['LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS']} with LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS",
        f"\n{bridges} claims use bridge assumptions",
        f"contains {len(rows('assumptions.csv'))} entries",
        f"{release['EMPIRICAL-PASSPORT']} empirical passports",
        f"{release['NO-GO'] + release['NO_GO_PROVED']} negative results (NO-GO).",
        f'{missing} rows have no literal claim ID',
    ]
    for phrase in phrases:
        if phrase not in board:
            raise SystemExit(f'Stale status board, expected {phrase!r}')
    print(f'Status counts match ({len(claims)} claims, {len(rows("assumptions.csv"))} assumptions)')


if __name__ == '__main__':
    main()
