# 1920-tick 正式面板：本地分片运行

以下命令在项目根目录执行。正式面板固定为 6 source × 2 condition × 5 arm，共 60 个 shard；不要修改 registry、seed、任务时点、hazard、support floor 或 thought-cost scale。

```bash
REGISTRY=protocols/targets/subject_vm_thought_chain_long_horizon_effectiveness_v2.json
OUT=analyses/d1z_subject_vm_thought_chain_long_horizon_effectiveness_v2/final
mkdir -p "$OUT"
```

## 1. 快速烟雾

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness smoke \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --seed 14201 \
  --condition delayed-single-cue \
  --arm intact-chain
```

烟雾记录带有 `formal_evidence=false`，不会被正式 assemble 接受。

## 2. 生成 source 与任务计划

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness prepare-sources \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --max-workers 6

PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness plan \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --output "$OUT/shard_plan.json"
```

## 3A. 内置并行执行

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness run-all \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --max-workers 6 \
  --resume
```

`--resume` 会从每个 shard 最近的 480-tick checkpoint 继续。

## 3B. GNU parallel / 多机调度

```bash
jq -r '.shards[].command' "$OUT/shard_plan.json" \
  | parallel -j 6 --joblog "$OUT/parallel-joblog.tsv"
```

也可以把 `shard_plan.json` 中不同命令分配到多台机器；每个 shard 只写自己的目录。合并前需把所有 `branches/seed_*/.../branch_record.json` 与对应 source record 放回同一 `OUT`。

## 4. 检查缺失或损坏分片

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness status \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  | tee "$OUT/status.json"
```

只有 `complete=60`、`invalid=[]`、`ready_to_assemble=true` 才能继续。

## 5. 组装与正式评估

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness assemble \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --output "$OUT/study_report.json"

PYTHONPATH=src python -m \
  se.analysis.subject_vm_thought_chain_long_horizon_effectiveness \
  --study-report "$OUT/study_report.json" \
  --registry "$REGISTRY" \
  --output "$OUT/assessment.json" \
  --summary-output "$OUT/summary.md"
```

## 6. 生成轻量回传包

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness pack-results \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --assessment "$OUT/assessment.json" \
  --output "$OUT/thought_chain_long_horizon_results.zip"
```

该 ZIP 默认不包含大型 checkpoint，只包含 registry、6 个 source records、60 个 canonical branch records、study report 与 assessment，足够离线复核和继续项目迭代。保留完整 `OUT` 目录用于断点续跑和深度取证。
