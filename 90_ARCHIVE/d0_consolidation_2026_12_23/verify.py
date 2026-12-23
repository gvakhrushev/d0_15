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


def verify_versions(commits):
    """Check the actual program at both the original and the replay revision."""
    table = git('show', f'{SNAPSHOT}:{ARCHIVE}/versions/checks.tsv')
    versions = list(csv.DictReader(table.splitlines(), delimiter='\t'))
    requests = {}
    for row in versions:
        for field in ('original', 'replay'):
            rev = row[field]
            require(rev in commits, f'Unindexed {field} revision: {rev}')
            key = f"{rev}:{row['path']}"
            require(requests.setdefault(key, row['blob']) == row['blob'],
                    f'Conflicting versions for {key}')
    require(requests, 'Missing historical programs')
    objects = git('rev-parse', *requests).splitlines()
    require(objects == list(requests.values()), 'Historical program content changed')
    print(len(versions), 'historical programs match their original and replay revisions')


def verify():
    require(re.fullmatch('[0-9a-f]{40}', SNAPSHOT), "Bad snapshot id")
    require(git('rev-parse', '--is-shallow-repository') == 'false',
            'This check needs the full history. Run git fetch --unshallow origin main.')
    require(not git('rev-list', '--max-count=1', SNAPSHOT, '--not', 'HEAD'),
            'The snapshot is outside this checkout history')
    rel = HERE.relative_to(ROOT).as_posix()
    for name, location in [('heads.tsv', rel), ('programs.tsv', rel), ('sources.tsv', ARCHIVE)]:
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
    verify_versions(ids)
    programs = rows('programs.tsv')
    seen = set()
    for row in programs:
        name = row['file']
        key = (row['bundle'], name.casefold())
        require(re.fullmatch(r'[\w.-]+', row['bundle'])
                and re.fullmatch(r'(?:\w[\w.+-]*/)*\w[\w.+-]*\.(?:py|lean)', name)
                and key not in seen, f'Invalid or repeated source: {key}')
        seen.add(key)
    # Partial clones can omit historical file contents until extraction.
    reachable = git('rev-list', '--objects', '--no-object-names',
                    '--missing=print', SNAPSHOT).splitlines()
    blobs = {row['blob'] for row in programs}
    absent = blobs.difference(line.lstrip('?') for line in reachable)
    require(blobs and not absent, f'Unreachable sources: {sorted(absent)}')
    print(len(programs), 'source paths,', len(blobs), 'distinct objects in',
          len({r['bundle'] for r in programs}), 'bundles')
    return heads, programs


def new_directory(path):
    target = Path(path).expanduser().absolute()
    require(not target.exists() and not target.is_symlink(),
            'Choose a path that does not yet exist')
    require(ROOT not in target.resolve().parents, 'Choose a directory outside this checkout')
    return target


def extract(programs, bundle, path):
    selected = [r for r in programs if r['bundle'] == bundle]
    require(selected, 'Unknown source set. See the first column of programs.tsv.')
    target = new_directory(path)
    # Read the entire set before creating any files. Never execute its contents.
    contents = {r['file']: subprocess.check_output(
        ['git', '--no-replace-objects', '-C', str(ROOT), 'cat-file', 'blob', r['blob']]
    ) for r in selected}
    target.mkdir()
    for name, data in contents.items():
        file = target / name
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open('xb') as out:
            out.write(data)
    print(target, bundle, len(contents), 'Python and Lean files')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--worktree', type=Path, help='Check out a version in a new directory')
    mode.add_argument('--bundle', nargs=2, metavar=('NAME', 'DIRECTORY'),
                      help='Restore only the Python and Lean sources of one original set')
    parser.add_argument('--commit', help='Use an indexed commit instead of the combined replay')
    args = parser.parse_args()
    if args.commit and not args.worktree:
        parser.error('--commit requires --worktree')
    heads, programs = verify()
    if args.bundle:
        extract(programs, *args.bundle)
    if args.worktree:
        rev = args.commit or SNAPSHOT
        require(rev == SNAPSHOT or rev in {row['commit'] for row in heads},
                'Specify a full commit id from heads.tsv')
        target = new_directory(args.worktree)
        git('worktree', 'add', '--detach', str(target), rev)
        print(target, rev)


if __name__ == '__main__':
    main()
