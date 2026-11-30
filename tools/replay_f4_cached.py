#!/usr/bin/env python3
"""Replay one immutable F4 owner with bounded, exact-value memoization.

The certificate bytes, assertions and printed output are untouched. The cache
keys snapshot every matrix the corresponding pinned pure function reads;
returned mutable matrices are copied. Any owner change disables this route.
"""
from __future__ import annotations

import ast
import hashlib
from pathlib import Path
import sys

OWNER_RELATIVE = Path('02_REGISTRY/research/certificates/a4d_resolved_curved_stationary_f4_check.py')
OWNER_SHA256 = '071f252223065327fd827b1f8c279e349a49bef066ac62055edb83e624d7f253'

HELPERS = {
    'plaquette': '''
from collections import OrderedDict as _D0OrderedDict
_pl_orig = plaquette
_pl_cache = _D0OrderedDict()
def plaquette(links, x, r, s):
    edges = ((x,r),(site_add(x,r),s),(site_add(x,s),r),(x,s))
    key = (x,r,s,tuple(sp.ImmutableMatrix(links[e]) for e in edges))
    cached = _pl_cache.get(key)
    if cached is not None:
        _pl_cache.move_to_end(key)
        return cached.copy()
    result = _pl_orig(links,x,r,s)
    _pl_cache[key] = result.copy()
    if len(_pl_cache)>16384:
        _pl_cache.popitem(last=False)
    return result
''',
    'based_holonomy': '''
_hol_orig = based_holonomy
_hol_cache = _D0OrderedDict()
def based_holonomy(links, bfield, x, r, s):
    edges = ((x,r),(site_add(x,r),s),(x,s),(site_add(x,s),r))
    key = (x,r,s,tuple((sp.ImmutableMatrix(links[e]),sp.ImmutableMatrix(bfield[e])) for e in edges))
    cached = _hol_cache.get(key)
    if cached is not None:
        _hol_cache.move_to_end(key)
        return tuple(v.copy() for v in cached)
    result = _hol_orig(links,bfield,x,r,s)
    _hol_cache[key] = tuple(v.copy() for v in result)
    if len(_hol_cache)>16384:
        _hol_cache.popitem(last=False)
    return result
''',
    'joint_residual': '''
_joint_orig = joint_residual
_joint_cache = _D0OrderedDict()
def joint_residual(P1, t1, P2, t2):
    key = tuple(sp.ImmutableMatrix(v) for v in (P1,t1,P2,t2))
    cached = _joint_cache.get(key)
    if cached is not None:
        _joint_cache.move_to_end(key)
        return cached.copy()
    result = _joint_orig(P1,t1,P2,t2)
    _joint_cache[key] = result.copy()
    if len(_joint_cache)>32768:
        _joint_cache.popitem(last=False)
    return result
''',
    'four_channel_I': '''
_four_orig = four_channel_I
_four_cache = _D0OrderedDict()
def four_channel_I(links, bfield):
    key = tuple((sp.ImmutableMatrix(links[x,r]),sp.ImmutableMatrix(bfield[x,r])) for x in SITES for r in range(4))
    cached = _four_cache.get(key)
    if cached is not None:
        _four_cache.move_to_end(key)
        return cached
    result = _four_orig(links,bfield)
    _four_cache[key] = result
    if len(_four_cache)>256:
        _four_cache.popitem(last=False)
    return result
''',
}


def owner_tree(source: bytes, filename: str, *, optimized: bool, prefix: bool = False) -> ast.Module:
    if hashlib.sha256(source).hexdigest() != OWNER_SHA256:
        raise ValueError('F4 owner bytes do not match the pinned certificate')
    tree=ast.parse(source,filename=filename)
    body=[]
    seen=[]
    for node in tree.body:
        if prefix and node.lineno >= 268:
            break
        body.append(node)
        if optimized and isinstance(node,ast.FunctionDef) and node.name in HELPERS:
            body.extend(ast.parse(HELPERS[node.name]).body)
            seen.append(node.name)
    if optimized and seen != list(HELPERS):
        raise ValueError('F4 owner function layout changed')
    tree.body=body
    return ast.fix_missing_locations(tree)


def main() -> None:
    root=Path(__file__).resolve().parents[1]
    owner=root/OWNER_RELATIVE
    code=compile(owner_tree(owner.read_bytes(),str(owner),optimized=True),str(owner),'exec')
    sys.argv=[str(owner)]
    exec(code,{'__name__':'__main__','__file__':str(owner)})


if __name__=='__main__':
    main()
