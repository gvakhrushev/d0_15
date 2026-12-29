"""Check the published December snapshot against its unmodified branch inputs."""
import csv
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
TAG = 'd0-research-snapshot-20261229'
SNAPSHOT = 'c960eb28be4f761e6c70a8186432046906b8c3ba'
PACKAGE = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/'
CORE = 'refactor/core-and-gr-closure-20261228'
FRONT = 'control/d0-closure-b44-front-20261227'


def git(*args):
    return subprocess.check_output(
        ['git', '--no-replace-objects', *args], cwd=HERE.parents[1], text=True
    ).strip()


def require(ok, error):
    if not ok:
        raise SystemExit(error)


def changes(base, head):
    return set(git('diff', '--no-renames', '--name-only', '-z', base, head, '--').split('\0')) - {''}


def verify():
    table = HERE / 'published-20261229.tsv'
    rel = table.relative_to(HERE.parents[1]).as_posix()
    require(git('hash-object', '--path=' + rel, str(table)) == '4d3789fe7bdb16f0eff5e361b21fdf72e4df113c',
            'Published branch list changed')
    with table.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    heads = {row['branch']: row['commit'] for row in rows}
    prs = {int(r['pr']): r['commit'] for r in rows if r['pr']}
    require(len(heads) == len(rows) == 36, 'Missing or repeated published branch')
    require(all(re.fullmatch('[0-9a-f]{40}', h) for h in heads.values()), 'Bad commit id')
    require(set(prs) == {488, 489, *range(491, 514)}, 'Unexpected PR list')
    require(git('rev-parse', 'refs/tags/' + TAG + '^{commit}') == SNAPSHOT, 'Unexpected tag')
    missing = git('rev-list', '--max-count=1', *heads.values(), '--not', SNAPSHOT)
    require(not missing, f'Unreachable branch history at {missing}')
    # The outer commit retains three older experiments with incompatible inputs.
    full, *originals = git('show', '-s', '--format=%P', SNAPSHOT).split()
    require(originals == [heads['handoff/' + name + '-20261223'] for name in
                          ('d0-independent-letter', 'd0-physical-realization', 'd0-gr-tower-growth')],
            'Experiment revisions differ')
    require(not changes(full, SNAPSHOT), 'History anchor changed the combined files')
    joint, core = git('show', '-s', '--format=%P', full).split()
    require(core == heads[CORE], 'Core Paper revision differs')
    # Replay the ownership of every added or changed path, oldest branch first.
    # A child may have started with outdated copies of its base's other files.
    chain = git('rev-list', '--first-parent', '--reverse', joint, '--not', heads['main']).splitlines()
    sources = [prs[489], *(prs[i] for i in range(491, 514)), heads[FRONT]]
    require(len(chain) == len(sources), 'Unexpected number of source integrations')
    seen = set()
    base = heads['main']
    for commit, head in zip(chain, sources):
        require(git('show', '-s', '--format=%P', commit).split() == [base, head],
                f'Wrong parents for {commit}')
        paths = changes(git('merge-base', base, head), head)
        require(paths and paths.isdisjoint(seen) and paths == changes(base, commit),
                f'Unexpected delta for {head}')
        require(not git('diff', '--no-renames', '--name-only', head, full, '--', *sorted(paths)),
                f'Published paths changed after integration of {head}')
        seen.update(paths)
        base = commit
    package = {p for p in seen if p.startswith(PACKAGE)}
    require(seen == package | {'02_REGISTRY/research/README.md',
                               '02_REGISTRY/research/D0_RESEARCH_MAP_RU.md'}, 'Unexpected path')
    require(len(package) == 3320 and changes(heads['main'], joint) == seen, 'Wrong source set')
    extra = changes(core, full) - seen
    require(extra == changes(git('merge-base', core, heads['main']), heads['main']),
            'Unexpected differences from the Core Paper tree')
    require(not git('diff', '--name-only', heads['main'], full, '--', *sorted(extra)),
            'Index from PR 486 changed')
    print(f'{len(heads)} branch tips retained, {len(sources)} source branches, '
          f'{len(package)} files and two navigation entries match')
    print('The snapshot preserves drafts. Scientific acceptance is separate.')


if __name__ == '__main__':
    verify()
