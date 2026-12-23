"""Read the indexed files only. Never run archived programs or follow links."""
import csv
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(relative):
    name = Path(relative)
    if (not relative or name.is_absolute() or '..' in name.parts
            or name.as_posix() != relative):
        raise SystemExit(f"Invalid path: {relative}")
    file = ROOT / name
    if file.resolve() != file or not file.is_file():
        raise SystemExit(f"Missing file or symlink: {relative}")
    return file.read_bytes()


def verify():
    seen = set()
    kinds = Counter()
    with (ROOT / 'sources.tsv').open(encoding='utf-8', newline='') as src:
        for item in csv.DictReader(src, delimiter='\t'):
            name = item['file']
            data = read(name)
            blob = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
            if blob != item['blob'] or name in seen:
                raise SystemExit(f"Content mismatch or repeated file: {name}")
            seen.add(name)
            kinds[item['scope']] += 1
    items = {f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*')
             if f.is_file() and '__pycache__' not in f.parts}
    extra = items - {'README.md', 'sources.tsv', 'verify.py'} - seen
    if not seen or extra:
        raise SystemExit(f"Check the index. Unlisted files: {sorted(extra)}")
    sums = 0
    for folder in ('edition', 'deliveries/474_review_20261223'):
        for entry in read(f'{folder}/SHA256SUMS').decode().splitlines():
            expected, name = entry.split('  ', 1)
            path = f'{folder}/{name}'
            if path not in seen or sha256(read(path)).hexdigest() != expected:
                raise SystemExit(f"Original checksum mismatch: {path}")
            sums += 1
    print(len(seen), 'Git blobs checked against the source index,', sums,
          'original SHA-256 entries checked')
    for scope, count in sorted(kinds.items()):
        print(scope, count)


if __name__ == '__main__':
    verify()
