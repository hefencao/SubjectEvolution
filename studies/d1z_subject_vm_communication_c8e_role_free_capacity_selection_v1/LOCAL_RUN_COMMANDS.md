# COMM-C8e user-local formal run

```bash
TARGET="protocols/targets/subject_vm_communication_c8e_role_free_capacity_selection_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_communication_c8e_role_free_capacity_selection_v1/final"
mkdir -p "$RESULT_ROOT"
```

Verify the frozen target:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency verify-target \
  --target "$TARGET"
```

Optional 32-tick smoke uses nonformal seed `16020` and is never formal evidence:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency smoke \
  --target "$TARGET" --output-root "$RESULT_ROOT/smoke" --overwrite
```

Prepare eight shared sources:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency prepare-sources \
  --target "$TARGET" --output-root "$RESULT_ROOT" --max-workers 8
```

Run 16 formal branches (8 seeds × 2 arms). The runner registers a full checkpoint at every formal checkpoint. Re-running without `--overwrite` resumes an exact registered prefix; a completed branch record is reused.

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency run-all \
  --target "$TARGET" --output-root "$RESULT_ROOT" --max-workers 8
```

Check completeness:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency status \
  --target "$TARGET" --output-root "$RESULT_ROOT"
```

Expected formal status is 16/16 complete, `missing=[]`, `invalid=[]`, `ready_to_assemble=true`. An interrupted branch may be resumed from its registered `branch_progress.json` checkpoint; do not edit progress/checkpoint files or switch target identity between attempts.

Assemble, assess offline, and pack the canonical lightweight result:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency assemble \
  --target "$TARGET" --output-root "$RESULT_ROOT" --output "$RESULT_ROOT/study_report.json"

PYTHONPATH=src python -m se.analysis.subject_vm_communication_c8e_role_free_capacity_selection \
  --study-report "$RESULT_ROOT/study_report.json" --target "$TARGET" \
  --output "$RESULT_ROOT/assessment.json" --summary-output "$RESULT_ROOT/summary.md"

PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency pack-final \
  --target "$TARGET" --output-root "$RESULT_ROOT" \
  --output "$RESULT_ROOT/../d1z_subject_vm_communication_c8e_role_free_capacity_selection_v1_final.zip"
```

上传最后一个 canonical ZIP 即可。raw branch/checkpoint 目录只作为可选审计材料。
