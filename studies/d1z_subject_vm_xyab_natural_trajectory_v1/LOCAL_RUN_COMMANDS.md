# Local run

```bash
source /home/unkloser/anaconda3/etc/profile.d/conda.sh
conda activate se
PYTHONPATH=src python studies/d1z_subject_vm_xyab_natural_trajectory_v1/run_observation.py \
  --output-root /tmp/se-xyab-natural-trajectory/seed_92101 \
  --seed 92101 \
  --ticks 512
```

正式 panel 固定使用 preregistered seeds `92101..92116`，结果目录置于仓库外；不得按中途
transition/relation 命中率调整 seed、tick、capacity、ports、graph 或 learning。对 reports 的
analyzer 仍复用：

```bash
PYTHONPATH=src python studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_candidate_trajectory.py \
  /tmp/se-xyab-natural-trajectory/seed_92101/observation_report.json \
  --output /tmp/se-xyab-natural-trajectory/seed_92101/analysis.json
```

该运行与分析均 recording-only；relation bridge、failure/residual 条件和 lifecycle 缺失只作
描述性证据，不构成自然 `X/Y→A→B` 资格。
