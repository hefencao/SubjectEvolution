# Local run commands

正式执行只允许在 preregistration clean commit 之后，并使用冻结 target 与此前不存在的项目外 result root。

```bash
conda activate se
python studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/run_panel.py \
  --target studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_objective_item_source_recall_match_natural_use_v1 \
  --max-workers 16
```

`--max-workers` 只控制执行并行度，不进入 scientific identity；允许 `0` 使用 panel seed 数作为 worker 数。不得在读到 scientific result 后 resume/rerun 某个 seed。

全部 raw pair 完成后，独立 raw-only assessment：

```bash
python studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/assess.py \
  --target studies/d1z_subject_vm_objective_item_source_recall_match_natural_use_v1/target.json \
  --raw-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_objective_item_source_recall_match_natural_use_v1 \
  --output /home/unkloser/projects/SubjectEvolution-results/subject_vm_objective_item_source_recall_match_natural_use_v1_panel_report.json
```
