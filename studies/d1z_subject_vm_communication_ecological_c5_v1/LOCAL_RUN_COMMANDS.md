# C5 本地分片运行

完整面板为 `6 source × 2 conditions × 6 arms = 72` 个 480-tick ecological branches。较大/较长运行按项目约定默认本地执行。runner 每 120 tick 保存可恢复 checkpoint；`run-all --resume` 会复用已完成 canonical shard，并从最近进度 checkpoint 续跑未完成 shard。

```bash
TARGET="protocols/targets/subject_vm_communication_ecological_c5_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_communication_ecological_c5_v1/final"
```

## 1. 验证冻结 target

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 \
  verify-target --target "$TARGET"
```

## 2. 可选短 smoke

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 \
  smoke --target "$TARGET" --output "$RESULT_ROOT/smoke" --overwrite
```

Smoke 只有 96 tick、1 seed、1 branch、2 task episodes，`formal_evidence=false`。

## 3. 准备六个共享 source

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 \
  prepare-sources \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT/formal" \
  --max-workers 6
```

## 4. 运行/续跑全部 72 shards

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 \
  run-all \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT/formal" \
  --max-workers 8 \
  --resume
```

可按本机资源调整 `--max-workers`，但不要修改 scientific target 参数。若单一 shard损坏，先用 `status` 确认，再单独重跑该 shard；不要删除其他已完成 shard。

## 5. 查看完整性

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 \
  status \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT/formal" \
  | tee "$RESULT_ROOT/status.json"
```

正式组装前必须：

```text
expected = 72
complete = 72
missing = []
invalid = []
ready_to_assemble = true
```

## 6. 组装 canonical study

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 \
  assemble \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT/formal" \
  --output "$RESULT_ROOT/study_report.json"
```

## 7. Assessment

```bash
PYTHONPATH=src python -m se.analysis.subject_vm_communication_ecological_c5 \
  --study-report "$RESULT_ROOT/study_report.json" \
  --target "$TARGET" \
  --output "$RESULT_ROOT/assessment.json" \
  --summary-output "$RESULT_ROOT/summary.md"
```

不要在看到结果后修改 seed、pair-support floor、wrong-choice consequence、C4b carrier/receiver threshold、sender cost、资源供给或 lineage保护规则。C5 即使通过，也只资格化固定 C4b 科学仪器进入真实生态的桥，不等于语言或自然演化通信。

## 轻量正式结果打包

完成 `status / assemble / assessment` 后：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_ecological_c5 pack-final \
  --target "$TARGET" \
  --result-root "$RESULT_ROOT" \
  --output "$RESULT_ROOT/../d1z_subject_vm_communication_ecological_c5_v1_final.zip"
```

该 zip 固定包含 `status.json`、`study_report.json`、`summary.md`、`assessment.json` 与 `RESULT_BUNDLE_MANIFEST.json`；通常上传这一份即可重放正式 assessment。
