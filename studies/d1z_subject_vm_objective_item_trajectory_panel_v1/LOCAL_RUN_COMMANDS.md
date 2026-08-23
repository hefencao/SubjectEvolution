# Local run

```bash
conda activate se
PYTHONPATH=src python studies/d1z_subject_vm_objective_item_trajectory_panel_v1/run_observation.py \
  --output-root /tmp/se-objective-item-panel/seed_92001 \
  --seed 92001 \
  --ticks 256
```
这是 recording-only 运行；正式结果目录、resume/assemble 与验证命令仍服从
`docs/WORKFLOW_PROFILES.md` 和 `docs/TESTING.md`，本文件不冻结结果数字。

对已生成的 reports 做 target-switch observer 分析：

```bash
conda activate se
PYTHONPATH=src python studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_target_switch.py \
  /tmp/se-objective-item-panel/seed_92001/observation_report.json \
  --output /tmp/se-objective-item-panel/target_switch_analysis.json
```

该分析只读 report，不修改运行时；固定结果与解释边界见
`docs/results/SUBJECT_NN_WORLD_INTENT_TARGET_SWITCH_OBSERVER.md`。
