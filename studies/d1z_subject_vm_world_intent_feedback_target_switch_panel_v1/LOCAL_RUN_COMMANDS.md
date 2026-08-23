# Local run

```bash
conda activate se
PYTHONPATH=src python studies/d1z_subject_vm_world_intent_feedback_target_switch_panel_v1/run_observation.py \
  --output-root /tmp/se-feedback-target-switch-panel/seed_92001 \
  --seed 92001 \
  --ticks 256
```

这是 recording-only paired panel；正式结果目录、resume/assemble 与验证命令服从
`docs/WORKFLOW_PROFILES.md` 和 `docs/TESTING.md`。

分析已生成的 reports：

```bash
PYTHONPATH=src python studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_target_switch.py \
  /tmp/se-feedback-target-switch-panel/seed_92001/observation_report.json \
  --output /tmp/se-feedback-target-switch-panel/target_switch_analysis.json
```
