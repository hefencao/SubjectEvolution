# FB-I3 本地正式运行

FB-I3 为 3 seed × 2 arm × 480-tick 真实生态 turnover panel。上一 ChatGPT 执行环境未在工具窗口内完成，因此正式 panel 交由用户本地执行；这只是执行环境记录，不表示该实验固有耗时较长。不要修改 target、seed、horizon、scaffold、mutation、health contract 或 physical scale。

```bash
TARGET="protocols/targets/subject_vm_feedback_ingress_fbi3_ecological_turnover_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_feedback_ingress_fbi3_ecological_turnover_v1/final"
mkdir -p "$RESULT_ROOT"
```

## 1. 验证冻结 target

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover \
  verify-target --target "$TARGET" \
  | tee "$RESULT_ROOT/target_verification.json"
```

只有 `passed=true` 才继续。

## 2. 正式 panel

runner 会先为 3 个 seed 并行创建 behavior-neutral shared source，再并行执行 6 个 formal branches。每个 seed 的两个 arm 从同一 immutable source checkpoint 出发。

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover \
  run \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --overwrite
```

不要因运行较慢把 480 tick 缩短，也不要根据中途 120/240/360 tick 的 soft warning 修改参数。只有 D1-N hard-stop 才属于运行失败；最终资格由 480-tick required checkpoint 决定。

## 3. 查看完成状态

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover \
  status \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  | tee "$RESULT_ROOT/status.json"
```

只有 `complete=true` 才打包。`qualified=false` 也是合法正式负结果，必须原样上传，不得 rescue。

## 4. 生成轻量正式结果包

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover \
  pack-results \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT" \
  --output "$(se-workspace path result)/subject_vm_feedback_ingress_fbi3_ecological_turnover_results.zip"
```

上传该 ZIP 即可。包内只含冻结 target、3 个 canonical seed record、`study_report.json` 与 manifest；大型 source/branch checkpoints 保留在本地用于深度取证。
