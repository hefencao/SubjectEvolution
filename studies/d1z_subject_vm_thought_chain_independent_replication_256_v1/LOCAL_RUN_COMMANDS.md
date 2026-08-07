# 本地运行：256-founder 思维链独立复现

```bash
REGISTRY="protocols/targets/subject_vm_thought_chain_independent_replication_256_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_thought_chain_independent_replication_256_v1/final"
mkdir -p "$RESULT_ROOT"
```

## 必须先验证输入身份

该命令会解析 registry 所在项目根目录，校验基础 turnover、Subject VM 与 task 配置，并将 256-founder turnover 配置从冻结的 128-founder source + `world.initial_entities=256` 规范化材料化。本地派生副本若只是格式变化或旧文件残留，会被报告但不会用于执行；基础配置的真实语义变化仍会拒绝。

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness verify-inputs \
  --registry "$REGISTRY" \
  | tee "$RESULT_ROOT/input_verification.json"
```

确认顶层 `passed=true` 后再继续。Smoke/prepare-sources 还会把同一报告写入：

```text
$RESULT_ROOT/registry_input_verification.json
```

## 可选短烟雾

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness smoke \
  --registry "$REGISTRY" \
  --output-root "$RESULT_ROOT/smoke" \
  --seed 14301 \
  --condition delayed-single-cue \
  --arm intact-chain \
  --overwrite
```

## 生成六个共享 source

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness prepare-sources \
  --registry "$REGISTRY" \
  --output-root "$RESULT_ROOT" \
  --max-workers 6
```

## 运行或续跑全部 60 shards

根据本机 CPU、内存与显存情况调整 `--max-workers`。中断后重复同一命令即可从每 480 tick checkpoint 续跑。

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness run-all \
  --registry "$REGISTRY" \
  --output-root "$RESULT_ROOT" \
  --max-workers 8 \
  --resume
```

## 查看状态

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness status \
  --registry "$REGISTRY" \
  --output-root "$RESULT_ROOT" \
  | tee "$RESULT_ROOT/status.json"
```

只有 `complete=60`、`invalid=[]`、`ready_to_assemble=true` 才能继续。

## 组装与评估

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness assemble \
  --registry "$REGISTRY" \
  --output-root "$RESULT_ROOT" \
  --output "$RESULT_ROOT/study_report.json"

mkdir -p "$RESULT_ROOT/assessment"
PYTHONPATH=src python -m \
  se.analysis.subject_vm_thought_chain_independent_replication \
  --study-report "$RESULT_ROOT/study_report.json" \
  --registry "$REGISTRY" \
  --scale-assessment tests/fixtures/subject_vm_thought_chain_support_scale_256_v1.json \
  --output "$RESULT_ROOT/assessment/assessment.json" \
  --summary-output "$RESULT_ROOT/assessment/summary.md"
```

## 打包上传

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness pack-results \
  --registry "$REGISTRY" \
  --output-root "$RESULT_ROOT" \
  --assessment "$RESULT_ROOT/assessment/assessment.json" \
  --output "$(se-workspace path result)/thought_chain_independent_replication_256_results.zip"
```
