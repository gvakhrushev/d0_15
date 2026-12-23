"""Verify the published histories and the bytes of the indexed D0 sources."""
import argparse
import csv
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = '90_ARCHIVE/d0_local_sources_2026_12_23'
SNAPSHOT = (HERE / 'SNAPSHOT').read_text(encoding='ascii').strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def git(*args):
    return subprocess.check_output(
        ['git', '--no-replace-objects', '-C', str(ROOT), *args], text=True
    ).strip()


def rows(name):
    with (HERE / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def verify():
    require(re.fullmatch('[0-9a-f]{40}', SNAPSHOT), "Bad snapshot id")
    require(git('rev-parse', '--is-shallow-repository') == 'false',
            'This check needs the full history. Run git fetch --unshallow origin main.')
    require(not git('rev-list', '--max-count=1', SNAPSHOT, '--not', 'HEAD'),
            'The snapshot is outside this checkout history')
    rel = HERE.relative_to(ROOT).as_posix()
    for name, location in [('heads.tsv', rel), ('sources.tsv', ARCHIVE)]:
        oid = git('hash-object', str(HERE / name))
        require(oid == git('rev-parse', f'{SNAPSHOT}:{location}/{name}'),
                f'Index differs from the snapshot: {name}')
    heads = rows('heads.tsv')
    ids = {row['commit'] for row in heads}
    require(ids and all(re.fullmatch('[0-9a-f]{40}', oid) for oid in ids),
            'Empty or invalid branch history index')
    missing = git('rev-list', '--max-count=1', *sorted(ids), '--not', SNAPSHOT)
    require(not missing, f'History missing from snapshot: {missing}')
    print(len(heads), 'index entries,', len(ids), 'distinct commits retained')

    # Use NUL termination so Git never quotes an original Cyrillic path.
    listing = git('ls-tree', '-rz', SNAPSHOT, '--', ARCHIVE)
    tree = {}
    for line in listing.rstrip('\0').split('\0'):
        meta, path = line.split('\t', 1)
        mode, kind, oid = meta.split()
        require((mode, kind) == ('100644', 'blob'), f'Unexpected type: {path}')
        tree[path[len(ARCHIVE)+1:]] = oid
    for row in rows('sources.tsv'):
        name = row['file']
        require(tree.pop(name, None) == row['blob'], f'Missing or changed source: {name}')
    require(set(tree) == {'README.md', 'sources.tsv', 'verify.py'}, 'Unexpected archive content')
    print(len(rows('sources.tsv')), 'archive paths match the indexed Git objects')
    return heads


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worktree', type=Path, help='Check out a version in a new directory')
    parser.add_argument('--commit', help='Use an indexed commit instead of the combined replay')
    args = parser.parse_args()
    if args.commit and not args.worktree:
        parser.error('--commit requires --worktree')
    heads = verify()
    if args.worktree:
        rev = args.commit or SNAPSHOT
        require(rev == SNAPSHOT or rev in {row['commit'] for row in heads},
                'Specify a full commit id from heads.tsv')
        target = args.worktree.expanduser().absolute()
        require(not target.exists() and not target.is_symlink(),
                'Choose a path that does not yet exist')
        require(ROOT not in target.resolve().parents, 'Choose a directory outside this checkout')
        git('worktree', 'add', '--detach', str(target), rev)
        print(target, rev)


if __name__ == '__main__':
    main()
