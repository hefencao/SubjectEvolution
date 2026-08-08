# COMM-C8d user-local formal run

**Status: completed.** These commands are retained for reproducibility of the completed C8d formal study.

```bash
TARGET="protocols/targets/subject_vm_communication_c8d_role_free_lineage_frequency_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_communication_c8d_role_free_lineage_frequency_v1/final"
mkdir -p "$RESULT_ROOT"
```

Verify the frozen target:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency verify-target \
  --target "$TARGET"
```

Optional 32-tick smoke uses nonformal seed 15550:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency smoke \
  --target "$TARGET" --output-root "$RESULT_ROOT/smoke" --overwrite
```

Prepare the six shared sources:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency prepare-sources \
  --target "$TARGET" --output-root "$RESULT_ROOT" --max-workers 6
```

Run 12 formal branches (6 seeds × 2 arms). Adjust `--max-workers` downward if needed:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency run-all \
  --target "$TARGET" --output-root "$RESULT_ROOT" --max-workers 6
```

Check completeness:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency status \
  --target "$TARGET" --output-root "$RESULT_ROOT"
```

Then assemble and assess:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency assemble \
  --target "$TARGET" --output-root "$RESULT_ROOT" --output "$RESULT_ROOT/study_report.json"

PYTHONPATH=src python -m se.analysis.subject_vm_communication_c8d_role_free_lineage_frequency \
  --study-report "$RESULT_ROOT/study_report.json" --target "$TARGET" \
  --output "$RESULT_ROOT/assessment.json" --summary-output "$RESULT_ROOT/summary.md"
```

Finally package the lightweight canonical result:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency pack-final \
  --target "$TARGET" --output-root "$RESULT_ROOT" \
  --output "$RESULT_ROOT/../d1z_subject_vm_communication_c8d_role_free_lineage_frequency_v1_final.zip"
```

Upload that final ZIP. Raw checkpoints/branch directories are optional extra audit data, not required for canonical reassessment when the assembled report is complete.

## Interruption / resume contract

The runner now writes a canonical `branch_progress.json` plus a full checkpoint at each registered non-final checkpoint (`480/960/1440`). Re-running the same `run-all` command reuses completed branch records and resumes an incomplete branch only after verifying target registry, shared-source identity, progress checksum and checkpoint file checksum. An interruption before the first registered checkpoint deterministically restarts that branch from its immutable shared-source checkpoint.

The authoritative upload remains the single ZIP produced by `pack-final`; its required payload is `status.json`, `study_report.json`, `assessment.json`, `summary.md` and `RESULT_BUNDLE_MANIFEST.json`. Raw runtime/checkpoint directories are optional audit material.
