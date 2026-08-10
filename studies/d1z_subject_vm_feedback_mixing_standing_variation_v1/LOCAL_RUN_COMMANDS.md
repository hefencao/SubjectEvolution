# FB mixing standing variation local commands

```bash
TARGET="protocols/targets/subject_vm_feedback_mixing_standing_variation_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_feedback_mixing_standing_variation_v1/final"
RESULT_BUNDLE="$(se-workspace path result)/subject_vm_feedback_mixing_standing_variation_results.zip"
mkdir -p "$RESULT_ROOT"

PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_standing_variation verify-target --target "$TARGET"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_standing_variation run --target "$TARGET" --output-root "$RESULT_ROOT" --overwrite
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_standing_variation status --target "$TARGET" --output-root "$RESULT_ROOT"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_mixing_standing_variation pack-results --target "$TARGET" --output-root "$RESULT_ROOT" --output "$RESULT_BUNDLE"
```
