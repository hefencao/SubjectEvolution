# Exact Patch Replay v1

This directory is a self-contained replay payload for the historical C5 linear exploration/promotion series. The guarded entry point is `replay.py`; it supports `--dry-run`, normal replay against `--project <path>`, and optional `--report <path>` output.

Concrete operator commands belong in the project workflow/runbook and in each iteration's final delivery instructions, not in embedded README files. The replay script hard-fails on a dirty worktree, wrong main baseline, branch conflicts, patch checksum drift, or any reconstructed commit/tree SHA mismatch. It creates branches with normal Git commands and integrates main with `git merge --ff-only`, so branch/main reflogs are ordinary local Git reflogs.
