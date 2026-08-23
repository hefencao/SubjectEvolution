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

观察更宽的 graph candidate trajectory（control/treatment reports 可混合分析）：

```bash
conda activate se
PYTHONPATH=src python studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_candidate_trajectory.py \
  /tmp/se-objective-item-panel/seed_92001/observation_report.json \
  /tmp/se-feedback-target-switch-panel/seed_92001/observation_report.json \
  --output /tmp/se-candidate-trajectory/summary.json
```

该 analyzer 仍是 recording-only；治理与冻结结果见
`docs/迭代/v0.239_实体WorldIntent中性candidate轨迹观察治理.md`。
