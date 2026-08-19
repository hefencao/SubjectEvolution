# PRED-MS0 local run commands

状态：**PREREGISTRATION SOURCE PREPARATION — FORMAL NOT AUTHORIZED UNTIL TARGET FREEZE**。

Diagnostic family `717xx` 已全部使用并明确排除于 formal evidence。正式 development 仅允许 canonical target freeze 后的 fresh `71801..71804`。

Target freeze 后执行：

```bash
TARGET=studies/d1z_subject_vm_prediction_bounded_cognitive_microstep_pms0_v1/target.json
OUT="$(se-workspace path result)/pred_ms0_development"

PYTHONPATH=src python studies/d1z_subject_vm_prediction_bounded_cognitive_microstep_pms0_v1/run_development.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 4 \
  --overwrite

PYTHONPATH=src python studies/d1z_subject_vm_prediction_bounded_cognitive_microstep_pms0_v1/independent_assessment.py \
  --target "$TARGET" \
  --raw-root "$OUT/raw" \
  --output "$OUT/independent_assessment.json"
```

不得 resume `717xx` diagnostic cache；不得在 formal 运行后修改 microstep budget、stop rule、query geometry、learning-write suppression 或 target-bound source。
