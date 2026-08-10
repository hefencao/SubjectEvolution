# FB-I4 本地正式运行

```bash
TARGET="protocols/targets/subject_vm_feedback_ingress_fbi4_correspondence_selection_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_feedback_ingress_fbi4_correspondence_selection_v1/final"
mkdir -p "$RESULT_ROOT"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi4_correspondence_selection verify-target --target "$TARGET"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi4_correspondence_selection run --target "$TARGET" --output-root "$RESULT_ROOT" --overwrite
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi4_correspondence_selection status --target "$TARGET" --output-root "$RESULT_ROOT" | tee "$RESULT_ROOT/status.json"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi4_correspondence_selection pack-results --target "$TARGET" --output-root "$RESULT_ROOT" --output "$(se-workspace path result)/subject_vm_feedback_ingress_fbi4_correspondence_selection_results.zip"
```

`qualified=false` 是合法正式负结果，必须原样上传。不得根据中途人口、path prevalence 或 contribution 调整 seed、1920 tick horizon、mutation/cost 或 7/8 gate。
