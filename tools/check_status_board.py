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
    tests = (REG / 'REVIEW_TESTS.md').read_text(encoding='utf-8')
    claims = rows('claims.csv')
    lean = Counter(r['lean_status'] for r in claims)
    release = Counter(r['release_status'] for r in claims)
    missing = sum(not r['book_mentions'] for r in rows('book_claim_coverage.csv'))
    bridges = sum(r['uses_bridge_assumptions'] == 'True' for r in claims)
    phrases = [
        '# GR_closed=false',
        f'contains {len(claims)} claims',
        f"{lean['LEAN_PROVED']} have status `LEAN_PROVED`",
        f"{lean['PYTHON_CERTIFIED']} are `PYTHON_CERTIFIED`",
        f"{lean['LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS']} are `LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS`",
        f"\n{bridges} use bridge assumptions",
        f"contains {len(rows('assumptions.csv'))} entries",
        f"Empirical passports: {release['EMPIRICAL-PASSPORT']};",
        f"negative results: {release['NO-GO'] + release['NO_GO_PROVED']}.",
        f'{missing} rows lack a literal ID',
    ]
    for phrase in phrases:
        if phrase not in board:
            raise SystemExit(f'Stale status board, expected {phrase!r}')
    apps = json.loads((REG / 'gr_assembly/applications.json').read_text())['applications']
    expected = {a['obligation'] for a in apps if a['review']['state'] in {'proposed', 'accepted'}
                and a['result'] in {'two-verdicts-same-clock-price', 'one-history-operational-realization'}}
    expected.update(r['claim_id'] for r in claims
                    if r['book'] == 'BOOK_04' and r['release_status'] == 'PROOF-TARGET')
    actual = [line.split('|')[1].strip() for line in tests.splitlines()
              if line.startswith('| ')][1:]
    actual.remove('Target')
    if Counter(actual) != Counter(expected):
        raise SystemExit(f'Review coverage mismatch: {Counter(expected)-Counter(actual)}, '
                         f'{Counter(actual)-Counter(expected)}')
    print(f'Status counts and {len(actual)} review questions match')


if __name__ == '__main__':
    main()
