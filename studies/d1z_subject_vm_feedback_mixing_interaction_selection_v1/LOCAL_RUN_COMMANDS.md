# FB-M1 本地正式运行

本研究已在任何正式结果产生前冻结。不要修改 seed、1920 tick horizon、endpoint sample、probe domain 或 7/8 方向门。

```bash
TARGET="protocols/targets/subject_vm_feedback_mixing_interaction_selection_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_feedback_mixing_interaction_selection_v1/final"
RESULT_ZIP="$(se-workspace path result)/subject_vm_feedback_mixing_interaction_selection_results.zip"
mkdir -p "$RESULT_ROOT"

PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_interaction_selection \
  verify-target --target "$TARGET"

PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_interaction_selection \
  run --target "$TARGET" --output-root "$RESULT_ROOT" --overwrite

PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_interaction_selection \
  status --target "$TARGET" --output-root "$RESULT_ROOT" \
  | tee "$RESULT_ROOT/status.json"

PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_interaction_selection \
  pack-results --target "$TARGET" --output-root "$RESULT_ROOT" --output "$RESULT_ZIP"
```

`qualified=false` 是正式结果，不进行 rescue，仍直接上传 `RESULT_ZIP`。
