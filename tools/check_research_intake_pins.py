#!/usr/bin/env python3
"""Verify historical draft-intake bytes without changing their scientific status."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path('02_REGISTRY/research/sources')


def verify_file(root: Path, relative: str, digest: str) -> None:
    path=Path(relative)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('invalid intake path: '+relative)
    resolved=(root/path).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError('intake path escapes root: '+relative)
    if hashlib.sha256(resolved.read_bytes()).hexdigest()!=digest:
        raise ValueError('intake digest mismatch: '+relative)


def main() -> None:
    old=SOURCE/'d0_draft_334_intake_2026_11_29'
    active=SOURCE/'d0_active_exp_intake_2026_11_29'
    proof=SOURCE/'d0_proof_architecture_intake_2026_11_29'
    old_data=json.loads((ROOT/old/'SOURCE_SHA256.json').read_text())
    old_meta=json.loads((ROOT/old/'INPUTS.json').read_text())
    active_data=json.loads((ROOT/active/'INPUTS.json').read_text())
    proof_data=json.loads((ROOT/proof/'INPUTS.json').read_text())
    if (old_data['source_head']!=old_meta['draft_head'] or
            len(old_data['files'])!=old_meta['source_files_verified_against_git_blobs']):
        raise ValueError('draft 334 source manifest does not match its owner')
    if len(proof_data['files'])!=81 or {k:len(v) for k,v in active_data['files'].items()}!={'resonance':4,'curved':54}:
        raise ValueError('research intake file count changed')
    files=list(old_data['files'])+list(proof_data['files'])
    for group in active_data['files'].values():
        files.extend(group)
    if len({item['path'] for item in files})!=len(files):
        raise ValueError('duplicate intake source path')
    for item in files:
        verify_file(ROOT,item['path'],item['sha256'])
    verify_file(ROOT,str(old/'SHARED_FILES_DRAFT.patch'),old_meta['unapplied_patch_sha256'])
    for name,digest in active_data['patch_sha256'].items():
        verify_file(ROOT,str(active/name),digest)
    print(f'PASS {len(files)} historical source pins and 3 unapplied patch pins')
    print('SCOPE: byte preservation only; research statuses and GR remain unchanged')


if __name__=='__main__':
    main()
