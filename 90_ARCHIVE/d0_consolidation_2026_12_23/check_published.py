"""Check the published December snapshot against its unmodified branch inputs."""
import argparse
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


# Reviewed draft heads. Later base synchronizations retain these as ancestors.
DRAFTS = {
    'B': '0afe2a74764b5a713abd7325eaef7e8b8cd494fb',
    'C': '0bf8c5857af7321c8bb031e1c1e7fa948b1a0ae8',
    'D': '8162c320f43bb13fb5260f6e141981bda0e7030a',
}


def check_integrated(rev, joint, sources):
    """Check the first complete delivery against the original, unedited study."""
    commit = git('rev-parse', '--verify', '--end-of-options', rev + '^{commit}')
    absent = git('rev-list', '--max-count=1', *sources, '--not', commit)
    require(not absent, f'Source history missing at {absent}')
    notices = {PACKAGE + f'DRAFT_{series}_RU.md': head for series, head in DRAFTS.items()}
    delta = git('diff', '--no-ext-diff', '--no-renames', '--name-only', '-z',
                joint, commit, '--', PACKAGE)
    changed = set(delta.split('\0')) - {''}
    require(changed == set(notices),
            f'Unexpected study delta at {commit}: {sorted(changed ^ set(notices))[:5]}')
    for name, head in notices.items():
        meta = git('ls-tree', commit, '--', name)
        require(meta.startswith('100644 blob '), f'Missing regular draft notice at {name}')
        text = git('show', f'{commit}:{name}')
        require('> **Исследовательский черновик.** Научной приёмки нет. `GR_closed=false`.'
                in text.splitlines(), f'Missing scientific status at {name}')
        require(meta == git('ls-tree', head, '--', name), f'Draft notice changed at {name}')
    missing = git('rev-list', '--max-count=1', *DRAFTS.values(), '--not', commit)
    require(not missing, f'Missing delivery history at {missing}')
    maps = ('02_REGISTRY/research/README.md', '02_REGISTRY/research/D0_RESEARCH_MAP_RU.md')
    require(not git('diff', '--no-ext-diff', '--name-only', DRAFTS['B'], commit, '--', *maps),
            'Study navigation differs from the B delivery')
    print(f'{commit}: all {len(sources)} histories, original files, three notices and both maps verified')
    return commit


def check_followups(first, rev):
    """Verify the December corrections and the two original local captures."""
    commit = git('rev-parse', '--verify', '--end-of-options', rev + '^{commit}')
    b4 = '9a3c7f70a656d4014a8e3eabc643b9fca79032fc'
    additions = '35b2c6d1ef8d13b2ce7f1ae2d4ba044b22912ffa'
    width = '138f34311367dd34e9aae856a6bc237e08b9517b'
    replay = '7331f53ccca2369fb58315d5258a080f412f0330'
    b42 = '205298ca1fa0415805c85443537e8dff8ea1f1ba'
    absent = git('rev-list', '--max-count=1', first, b4, additions, width, replay, b42,
                 '--not', commit)
    require(not absent, f'Missing follow-up history at {absent}')

    # The unedited ten files precede two editorial corrections and the replay.
    # The seven width files live only in the historical tower, the fourth parent.
    for raw, count in ((additions + '^', 10), (width + '^4', 7)):
        require(len(changes(raw + '^', raw)) == count, f'Wrong original capture at {raw}')
    notice = '90_ARCHIVE/d0_consolidation_2026_12_23/GR_WIDTH_RU.md'
    old = '90_ARCHIVE/d0_m1_necessity_2026_12_23/'
    require(not git('diff', '--no-renames', '--name-only', width, commit, '--', notice),
            'Width notice changed')
    require(not git('diff', '--no-renames', '--name-only', first, commit, '--', old),
            'Historical sources must stay in their own revisions')

    seen = set()
    for head, count in ((b4, 4), (additions, 12), (replay, 4), (b42, 2)):
        paths = changes(git('merge-base', first, head), head)
        require(len(paths) == count and seen.isdisjoint(paths), f'Wrong delivery at {head}')
        require(not git('diff', '--no-renames', '--name-only', head, commit, '--', *sorted(paths)),
                f'Changed files from {head}')
        seen.update(paths)
    actual = git('diff', '--no-renames', '--name-only', '-z', first, commit, '--', PACKAGE)
    require(set(actual.split('\0')) - {''} == seen, 'Unexpected change in corrected study')
    print(f'{commit}: 17 original files in history, 22 study paths and width notice verified')


def verify(integrated=None, followups=None):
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
    if integrated is not None:
        first = check_integrated(integrated, joint, sources)
        if followups is not None:
            check_followups(first, followups)
    print(f'{len(heads)} branch tips retained, {len(sources)} source branches, '
          f'{len(package)} files and two navigation entries match')
    print('The snapshot preserves drafts. Scientific acceptance is separate.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--integrated', metavar='REV',
                        help='also check the main revision that first contained the three batches')
    parser.add_argument('--followups', metavar='REV',
                        help='also check the first revision with the five December follow-ups')
    args = parser.parse_args()
    if args.followups is not None and args.integrated is None:
        parser.error('--followups requires --integrated')
    verify(args.integrated, args.followups)
