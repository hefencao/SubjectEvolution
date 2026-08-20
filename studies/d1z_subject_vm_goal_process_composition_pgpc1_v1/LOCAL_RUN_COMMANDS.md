# PRED-GOAL-PC1 本地运行命令

仅在 canonical target 验证通过后执行。必须使用全新的空输出目录；不要续跑或覆盖 partial panel。

```bash
PYTHONPATH=src python studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/target.json \
  --output-root "$(se-workspace path result)/pred_goal_pc1_development" \
  --max-workers 4

PYTHONPATH=src python studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/independent_assessment.py \
  --project . \
  --target studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/target.json \
  --raw-root "$(se-workspace path result)/pred_goal_pc1_development/raw" \
  --output "$(se-workspace path result)/pred_goal_pc1_development/independent_assessment.json"
```
