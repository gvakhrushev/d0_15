"""Compare uncompressed tracked bytes, counting each path, including copies."""
from pathlib import PurePosixPath
import subprocess
import sys

LIMIT = 20 * 1024**2


def tree(ref):
    raw = subprocess.check_output(['git', 'ls-tree', '-rlz', ref])
    files = {}
    for row in raw.split(b'\0'):
        if row:
            meta, path = row.split(b'\t', 1)
            _, kind, _, size = meta.split()
            if kind == b'blob':
                files[PurePosixPath(path.decode(errors='surrogateescape'))] = int(size)
    return files


def check(base, head):
    growth = sum(head.values()) - sum(base.values())
    print(f'Net growth {growth:+,} bytes, limit {LIMIT:,}')
    for path in head.keys() - base.keys():
        if path.match('BOOK_0[0-9]*.md') and path.parent != PurePosixPath('01_BOOKS'):
            raise SystemExit(f'Use a pinned reference for historical book {path}')
        if path.parts[0] == '90_ARCHIVE' and (
                path.suffix == '.gzchunk' or 'snapshots' in path.parts):
            raise SystemExit(f'Publish snapshot separately and index it: {path}')
    if growth > LIMIT:
        raise SystemExit('Tracked growth exceeds 20 MiB')


if __name__ == '__main__':
    base, head = sys.argv[1:]
    fork = subprocess.check_output(['git', 'merge-base', base, head], text=True).strip()
    check(tree(fork), tree(head))
