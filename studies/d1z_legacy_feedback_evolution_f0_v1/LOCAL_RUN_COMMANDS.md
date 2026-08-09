# 本地运行：Legacy feedback-network evolution F0

```bash
TARGET="protocols/targets/legacy_feedback_evolution_f0_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_legacy_feedback_evolution_f0_v1/final"
mkdir -p "$RESULT_ROOT"
```

## 1. 校验冻结 target 与 source

```bash
PYTHONPATH=src python -m se.experiments.legacy_feedback_evolution_f0 \
  verify-target \
  --target "$TARGET" \
  | tee "$RESULT_ROOT/target_verification.json"
```

只有顶层 `passed=true` 才继续。

## 2. 可选短 smoke

smoke seed `17200` 仅用于机制检查，不进入资格证据：

```bash
PYTHONPATH=src python -m se.experiments.legacy_feedback_evolution_f0 \
  smoke \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT/smoke" \
  --overwrite
```

## 3. 正式六 seed paired long run

这是较大规模长程部分。每个 seed 都从同一 D1-O source/config 与同一 seed 开始，`se.cmd.run` 自动生成 `baseline/` 与 `intervention/` 两臂。某个 seed 若中断，只重跑该 seed；不得从 baseline checkpoint 重新创建 shuffle arm，因为 intervention 必须从 tick 0 就存在。

```bash
for SEED in 4288819349 3908090716 4093660330 1676404253 2131111858 359732805; do
  OUT="$RESULT_ROOT/seed_${SEED}"
  if [ -e "$OUT" ]; then
    echo "refusing existing output: $OUT" >&2
    exit 2
  fi
  PYTHONPATH=src python -m se.cmd.run \
    --config studies/d1o_budgeted_offspring_investment_v1/frozen/qualification/source_config.json \
    --seed "$SEED" \
    --until-tick 1920 \
    --checkpoint-ticks 480,960,1440,1920 \
    --output "$OUT" \
    --backend cpu \
    --counterfactual shuffle-knowledge-feedback-correspondence \
    --intervention-tick 0
done
```

本协议没有基于结果的 3840-tick 自动延长。1920 tick 不成熟就是 F0 prerequisite failure，而不是延长 horizon 救结果。

## 4. 查看状态

```bash
PYTHONPATH=src python -m se.experiments.legacy_feedback_evolution_f0 \
  status \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  | tee "$RESULT_ROOT/status.json"
```

只有 `complete_seed_count=6` 才进入 assemble。

## 5. 组装 F0 prerequisite 报告

```bash
PYTHONPATH=src python -m se.experiments.legacy_feedback_evolution_f0 \
  assemble \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --output "$RESULT_ROOT/f0_report.json"
```

`f0_ready=true` 只授权下一步 genotype-only common-garden F1 的设计与执行；不授权自然选择、适应、Subject VM feedback migration 或 SG-11 重开。

## 6. 打包上传

```bash
PYTHONPATH=src python -m se.experiments.legacy_feedback_evolution_f0 \
  pack-results \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --report "$RESULT_ROOT/f0_report.json" \
  --output "$(se-workspace path result)/legacy_feedback_evolution_f0_results.zip"
```
