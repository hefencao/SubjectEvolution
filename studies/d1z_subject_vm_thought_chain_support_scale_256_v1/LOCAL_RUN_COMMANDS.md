# 256-founder support-scale panel：本地分片运行

在项目根目录执行。该面板仍为 6 source × 2 condition × 5 arm = 60 shards，1920 tick。唯一 changed factor 是生态 founder 从 128 增至 256、固定 16 个 reservoir 的宽度从 8 增至 16。

```bash
REGISTRY=protocols/targets/subject_vm_thought_chain_support_scale_256_v1.json
BASELINE_ASSESSMENT=tests/fixtures/subject_vm_thought_chain_long_horizon_effectiveness_v2.json
OUT=analyses/d1z_subject_vm_thought_chain_support_scale_256_v1/final
mkdir -p "$OUT"
```

## Verify smoke and source identity

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness smoke \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --seed 14201 \
  --condition delayed-single-cue \
  --arm intact-chain

python - <<'PY'
import json
p='analyses/d1z_subject_vm_thought_chain_support_scale_256_v1/final/sources/seed_14201/source_record.json'
x=json.load(open(p))
assert x['initial_alive'] == 256
assert len(x['reservoirs']) == 16
assert all(len(item['lineage_ids']) == 16 for item in x['reservoirs'])
print('source identity ok')
PY
```

## Prepare and run

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness prepare-sources \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --max-workers 6

PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness run-all \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --max-workers 6 \
  --resume
```

也可先生成 `shard_plan.json` 后交给 GNU parallel 或多机调度：

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness plan \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --output "$OUT/shard_plan.json"

jq -r '.shards[].command' "$OUT/shard_plan.json" \
  | parallel -j 6 --joblog "$OUT/parallel-joblog.tsv"
```

## Status, assemble, assess and pack

```bash
PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness status \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  | tee "$OUT/status.json"

PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness assemble \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --output "$OUT/study_report.json"

PYTHONPATH=src python -m \
  se.analysis.subject_vm_thought_chain_support_scale_adequacy \
  --study-report "$OUT/study_report.json" \
  --registry "$REGISTRY" \
  --baseline-assessment "$BASELINE_ASSESSMENT" \
  --output "$OUT/assessment.json" \
  --summary-output "$OUT/summary.md"

PYTHONPATH=src python -m \
  se.experiments.subject_vm_thought_chain_long_horizon_effectiveness pack-results \
  --registry "$REGISTRY" \
  --output-root "$OUT" \
  --assessment "$OUT/assessment.json" \
  --output "$OUT/thought_chain_support_scale_256_results.zip"
```

不要修改 support floor=8、seed、任务时点、hazard、thought-cost scale、资源或 max_entities。历史 128-founder assessment 必须保持原 SHA，不得重新分类为通过。
