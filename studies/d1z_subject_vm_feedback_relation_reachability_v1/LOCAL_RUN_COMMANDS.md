# Clean-graph feedback relation reachability

该 study 固定 population 且 `selection_enabled=false`，只验证 SG-06A topology + FB-I2 feedback mutation 的联合 relation search space 是否从空图可达。

```bash
TARGET="protocols/targets/subject_vm_feedback_relation_reachability_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_feedback_relation_reachability_v1/final"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_relation_reachability verify-target --target "$TARGET"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_relation_reachability run --target "$TARGET" --output-root "$RESULT_ROOT" --overwrite
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_relation_reachability status --target "$TARGET" --output-root "$RESULT_ROOT"
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_relation_reachability pack-results --target "$TARGET" --output-root "$RESULT_ROOT" --output "$(se-workspace path result)/subject_vm_feedback_relation_reachability_results.zip"
```
