#!/usr/bin/env python3
"""Reify exact owner paths and even/odd block row-major coordinates; no Lean run."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

P = Path(__file__).resolve().parent
DEFAULT_HISTORIES = P.parent / 'original_future_selector_1009_2026-11-05' / 'histories.canonical.json'
EXPECTED = '7da6c5e307a8afac819f4096a8c173576b2498f9faede3e316ec21e7b0485e3a'

def sha(b): return hashlib.sha256(b).hexdigest()

def rendered(history_path=DEFAULT_HISTORIES):
    raw = history_path.read_bytes()
    if sha(raw) != EXPECTED:
        raise ValueError('historical path digest mismatch')
    paths = json.loads(raw)
    if (json.dumps(paths, separators=(',', ':')).encode() != raw or len(paths) != 128 or
        len({tuple(p) for p in paths}) != 128 or
        collections.Counter(map(len, paths)) != {1:11, 2:111, 3:6} or
        any(type(k) is not int or not 0 <= k < 128 for p in paths for k in p)):
        raise ValueError('historical path format/shape mismatch')
    even = [i for i in range(16) if bin(i).count('1') % 2 == 0]
    odd = [i for i in range(16) if bin(i).count('1') % 2 == 1]
    coord = [(i,j) for i in even for j in even] + [(i,j) for i in odd for j in odd]
    if len(coord) != 128 or len(set(coord)) != 128:
        raise ValueError('parity coordinates')
    coord_bytes = json.dumps(coord, separators=(',', ':')).encode()
    path_lines = ',\n'.join('  [' + ', '.join(str(k) for k in path) + ']' for path in paths)
    coord_lines = ',\n'.join(f'  ({i}, {j})' for i,j in coord)
    code = f'''import Mathlib.Data.ZMod.Basic

set_option maxRecDepth 4096

/-! Reification of the 128 owner-selected slot paths and the coordinates of
`parity_vector`: even×even row-major, then odd×odd row-major. The pinned
historical bytes and deterministic generator are in the adjacent receipt.
This is data, not a matrix-equality or rank proof. -/

namespace D0.Algebra.OriginalEffectRankInputs

def pathData : Array (List (Fin 128)) := #[
{path_lines}
]

theorem pathData_size : pathData.size = 128 := by decide

def paths (i : Fin 128) : List (Fin 128) :=
  pathData[i.val]'(by simpa only [pathData_size] using i.isLt)

def coordinateData : Array (Fin 16 × Fin 16) := #[
{coord_lines}
]

theorem coordinateData_size : coordinateData.size = 128 := by decide

def coord (i : Fin 128) : Fin 16 × Fin 16 :=
  coordinateData[i.val]'(by simpa only [coordinateData_size] using i.isLt)

end D0.Algebra.OriginalEffectRankInputs
'''.encode()
    return raw, coord_bytes, code

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--verify', action='store_true'); parser.add_argument('--histories', type=Path, default=DEFAULT_HISTORIES); args=parser.parse_args()
    raw, coords, code = rendered(args.histories)
    outputs={'coordinates.canonical.json':coords, 'CanonicalInputs.lean':code}
    for name, data in outputs.items():
        file=P/name
        if args.verify:
            if file.read_bytes()!=data: raise ValueError('reified byte mismatch: '+name)
        else:
            with file.open('xb') as f: f.write(data)
    print(json.dumps({'status':'verified' if args.verify else 'generated','histories_sha256':sha(raw),'coordinates_sha256':sha(coords),'lean_sha256':sha(code),'count':128,'parity_order':'even×even row-major, odd×odd row-major'},ensure_ascii=False,sort_keys=True))

if __name__ == '__main__': main()
