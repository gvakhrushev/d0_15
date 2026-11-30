#!/usr/bin/env python3
"""Replay both draft resonance candidates without modifying pinned ledgers."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = Path('02_REGISTRY/research')
SOURCE = RESEARCH / 'sources/a4d_resonance_divisor_geometric_component'
CERTS = RESEARCH / 'certificates'


def main() -> None:
    originals = [SOURCE / name for name in
                 ('check.py','results.json','stratum_check.py','stratum_results.json')]
    originals += [CERTS / name for name in
                  ('a4d_resonance_divisor_chiral_numerator.json','A_and_mixed_symbol_entries.json')]
    saved = {path: (ROOT / path).read_bytes() for path in originals}
    with tempfile.TemporaryDirectory(prefix='d0-resonance-candidates-') as tmp:
        copied_root = Path(tmp)
        for path, data in saved.items():
            dest = copied_root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        for script, receipt in (('check.py','results.json'),
                                ('stratum_check.py','stratum_results.json')):
            subprocess.run([sys.executable,'-B',str(copied_root / SOURCE / script)],
                           cwd=copied_root, check=True, timeout=900)
            if (copied_root / SOURCE / receipt).read_bytes() != saved[SOURCE / receipt]:
                raise AssertionError('replayed receipt differs: '+receipt)
        for path, data in saved.items():
            if (ROOT / path).read_bytes() != data:
                raise AssertionError('original input mutated: '+str(path))
    print('PASS candidate replays match both pinned receipts; original inputs unchanged')


if __name__ == '__main__':
    main()
