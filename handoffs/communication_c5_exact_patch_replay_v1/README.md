# Exact Patch Replay v1

This is the primary SubjectEvolution Git recovery artifact for linear exploration/promotion histories.

Dry-run:

```bash
python3 replay.py --project /path/to/SubjectEvolution --dry-run
```

Replay:

```bash
python3 replay.py --project /path/to/SubjectEvolution --report replay_report.json
```

The script hard-fails on a dirty worktree, wrong main baseline, branch conflicts, patch checksum drift, or any reconstructed commit/tree SHA mismatch. It creates branches with normal Git commands and integrates main with `git merge --ff-only`, so branch/main reflogs are ordinary local Git reflogs.
