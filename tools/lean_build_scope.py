#!/usr/bin/env python3
"""Check cumulative committed Lean inputs without skipping earlier PR changes."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess


def changed(repo: Path, base: str, head: str, paths: list[str]) -> bool:
    result = subprocess.run(['git','-C',str(repo),'diff','--quiet',base,head,'--',*paths],
                            stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    if result.returncode not in (0,1):
        raise RuntimeError(result.stderr.decode('utf-8',errors='replace').strip())
    return result.returncode == 1


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path('.'))
    parser.add_argument('--base',required=True)
    parser.add_argument('--head',required=True)
    parser.add_argument('paths',nargs='+')
    args=parser.parse_args()
    print('true' if changed(args.repo,args.base,args.head,args.paths) else 'false')


if __name__=='__main__':
    main()
