# Ordered fact-carry panel

该 panel 是 `SUBJECT-NN-WORLD-INTENT-ORDERED-FACT-CARRY` 的 recording-only 观察，使用
`objective-entity-relation-candidate-result-input-ports-v1` 与 R4 `K=2`。容量 `64`、保留
`48` ticks、每 seed `256` ticks 在运行前冻结；容量按 bounded ThoughtEvent ancestry 上限
选择，不因是否出现 `X/Y→A→B` 调整。

单 seed：

```bash
source /home/unkloser/anaconda3/etc/profile.d/conda.sh
conda activate se
PYTHONPATH=src python studies/d1z_subject_vm_ordered_fact_carry_panel_v1/run_observation.py \
  --output-root /path/out/seed_92001 --seed 92001 --ticks 256
```

原始报告应放在项目外部；提交时只回收 panel summary、source identity 与 hash。旧
`d1z_subject_vm_natural_trajectory_observation_v1` 的 91001..91008 数据不重跑、不改写。
