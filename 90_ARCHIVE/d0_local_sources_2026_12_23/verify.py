"""Read the indexed files only. Never run archived programs or follow links."""
import csv
import io
import tarfile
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


def git_id(data):
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def verify_collection(name):
    """Each source is stored once even if used by several pull requests."""
    table = read(f'versions/{name}.tsv').decode('utf-8')
    pending = {}
    for row in csv.DictReader(io.StringIO(table), delimiter='\t'):
        if name == 'pulls' and row['status'] != 'source':
            continue
        blob = row['blob']
        if pending.setdefault(blob, row['sha256']) != row['sha256']:
            raise SystemExit(f"Conflicting checksums in {name}: {blob}")
    count = len(pending)
    payload = read(f'versions/{name}.tar.xz')
    with tarfile.open(fileobj=io.BytesIO(payload), mode='r|xz') as archive:
        for entry in archive:
            blob = entry.name[:-4]
            if not entry.isfile() or entry.name != blob + '.txt' or blob not in pending:
                raise SystemExit(f"Unexpected or repeated entry in {name}: {entry.name}")
            data = archive.extractfile(entry).read()
            if git_id(data) != blob or sha256(data).hexdigest() != pending.pop(blob):
                raise SystemExit(f"Content mismatch in {name}: {entry.name}")
    if not count or pending:
        raise SystemExit(f"Incomplete collection: {name}")
    print(name, count, 'originals match both Git and SHA-256')


def verify():
    seen = set()
    kinds = Counter()
    with (ROOT / 'sources.tsv').open(encoding='utf-8', newline='') as src:
        for item in csv.DictReader(src, delimiter='\t'):
            name = item['file']
            data = read(name)
            blob = git_id(data)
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
    for name in ('prose', 'pulls'):
        verify_collection(name)
    for scope, count in sorted(kinds.items()):
        print(scope, count)


if __name__ == '__main__':
    verify()
