# D0 local history recovery anchor

This tag preserves the local Git object store captured on 2026-12-04, including historical branch and worktree heads, local checkpoints, unreachable commits and otherwise unattached source objects. `refs.json.gz` records the original reference names and object IDs; `unattached_trees` and `unattached_blobs` retain objects that had no current commit reference.

The history contains drafts, discarded experiments and conflicting versions. It is an archive, not an accepted research result, an update to main, or evidence that any research task was completed. Original source revisions retain their own scope and validation status. For the current project, use main.

The Git stores of other independent local D0 copies and original archives containing embedded Git metadata are not represented by this tag. A separate, filtered source intake is prepared for main.
