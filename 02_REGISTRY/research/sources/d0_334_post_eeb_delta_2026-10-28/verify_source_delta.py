#!/usr/bin/env python3
"""Verify the exact #334 source range snapshot; does not replay its mathematics."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess

PACKET = Path('02_REGISTRY/research/sources/d0_334_post_eeb_delta_2026-10-28')
BASE = 'eebcb5e467742df3e9cf7fa9702042d7294aa742'
HEAD = '726192353504a81a9ab2b751f9b6c7866271e75a'
MANIFEST_SHA256 = '56480d93524cd9bafa4758c993c6a200d6ff1fe480585cfe9332c344b0187b6c'


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_regular(root: Path, relative: Path) -> bytes:
    current = root
    for part in relative.parts[:-1]:
        require(part not in ('', '.', '..') and '\\' not in part,
                f'Unsafe path component: {part}')
        current = current / part
        require(stat.S_ISDIR(current.lstat().st_mode), f'Expected directory: {current}')
    target = current / relative.parts[-1]
    require(stat.S_ISREG(target.lstat().st_mode), f'Expected regular file: {target}')
    return target.read_bytes()


def git_blob_sha1(data: bytes) -> str:
    header = b'blob ' + str(len(data)).encode('ascii') + b'\0'
    return hashlib.sha1(header + data).hexdigest()


def verify(root: Path, verify_source_objects: bool = False) -> dict[str, object]:
    manifest_bytes = read_regular(root, PACKET / 'MANIFEST.json')
    require(hashlib.sha256(manifest_bytes).hexdigest() == MANIFEST_SHA256,
            'Manifest SHA-256 mismatch')
    manifest = json.loads(manifest_bytes)
    require(manifest['schema'] == 'd0-pr-source-range-intake-v1' and
            manifest['repository'] == 'gvakhrushev/d0_15' and
            manifest['owner_pr'] == 334, 'Unexpected source identity')
    require(manifest['source_range']['base_commit'] == BASE and
            manifest['source_range']['head_commit'] == HEAD,
            'Unexpected source range')
    rows = manifest['source_files']
    paths = [row['upstream_path'] for row in rows]
    require(len(rows) == 70 and len(paths) == len(set(paths)) and paths == sorted(paths),
            'Changed-source path inventory mismatch')

    for row in rows:
        rel = Path(row['snapshot_path'])
        data = read_regular(root, PACKET / rel)
        require(len(data) == row['bytes'] and
                hashlib.sha256(data).hexdigest() == row['sha256'] and
                git_blob_sha1(data) == row['git_blob_sha1'],
                f'Source snapshot mismatch: {row["upstream_path"]}')

    patch = read_regular(root, PACKET / 'UPSTREAM.patch')
    patch_meta = manifest['source_patch']
    require(len(patch) == patch_meta['bytes'] and
            hashlib.sha256(patch).hexdigest() == patch_meta['sha256'],
            'Source patch mismatch')
    commits = read_regular(root, PACKET / 'COMMITS.tsv')
    require(hashlib.sha256(commits).hexdigest() == manifest['commit_list']['sha256'] and
            len(manifest['source_commits']) == 34,
            'Commit range metadata mismatch')

    if verify_source_objects:
        def git(*args: str) -> bytes:
            return subprocess.check_output(['git', *args], cwd=root)
        require(git('rev-parse', BASE).decode().strip() == BASE and
                git('rev-parse', HEAD).decode().strip() == HEAD,
                'Pinned source commits are unavailable')
        expected_patch = git('diff', '--binary', '--full-index', BASE, HEAD)
        require(expected_patch == patch, 'Patch differs from pinned source commits')
        for row in rows:
            upstream = git('show', f'{HEAD}:{row["upstream_path"]}')
            snapshot = read_regular(root, PACKET / Path(row['snapshot_path']))
            require(upstream == snapshot, f'Git tree bytes differ: {row["upstream_path"]}')
        require(len(git('rev-list', '--reverse', f'{BASE}..{HEAD}').splitlines()) == 34,
                'Commit count differs from pinned source range')

    summary = manifest['change_summary']
    require(summary['changed_paths'] == 70 and summary['added_lines'] == 15782 and
            summary['deleted_lines'] == 0, 'Source diff summary mismatch')
    return {
        'status': 'PASS_SOURCE_BYTES_ONLY',
        'owner_pr': 334,
        'source_range': f'{BASE}..{HEAD}',
        'changed_paths': len(rows),
        'source_snapshot_bytes': summary['snapshot_bytes'],
        'source_object_check': verify_source_objects,
        'owner_checkers_replayed_by_this_verifier': False,
        'physical_admission': False,
        'scientific_acceptance': False,
        'GR_closed': False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-source-objects', action='store_true')
    args = parser.parse_args()
    root = next((parent for parent in Path(__file__).resolve().parents
                 if (parent / '00_WORK' / 'manifest.json').is_file()), None)
    require(root is not None, 'Cannot locate repository root')
    print(json.dumps(verify(root, args.verify_source_objects), indent=2,
                     ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
