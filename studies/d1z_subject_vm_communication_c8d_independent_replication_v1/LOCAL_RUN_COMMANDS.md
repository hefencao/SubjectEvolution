# COMM-C8d independent new-source replication — user-local formal run

**Status: completed.**

```bash
TARGET="protocols/targets/subject_vm_communication_c8d_independent_replication_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_communication_c8d_independent_replication_v1/final"
mkdir -p "$RESULT_ROOT"
```

先验证冻结 target；输出 registry 必须与 target 内记录完全一致：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency verify-target --target "$TARGET"
```

32-tick smoke 使用非正式 seed `16000`，`smoke_report.json` 必须保持 `formal_evidence=false`：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency smoke --target "$TARGET" --output-root "$RESULT_ROOT/smoke" --overwrite
```

正式 panel 先准备 6 个 immutable shared-source checkpoints，再运行 12 branches：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency prepare-sources --target "$TARGET" --output-root "$RESULT_ROOT" --max-workers 6
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency run-all --target "$TARGET" --output-root "$RESULT_ROOT" --max-workers 6
```

中断/续跑合同：完成的 `branch_record.json` 会直接复用；未完成 branch 在每个注册 checkpoint `480/960/1440` 写 canonical `branch_progress.json` + full checkpoint，重跑同一 `run-all` 会先验证 target/source/progress/checkpoint identity 后从最近注册 checkpoint 续跑。首个 checkpoint 前中断则从 immutable paired source checkpoint 确定性重启。禁止删除或手改 progress 来绕过 identity mismatch。

完整性、assemble、离线 assessment 与最终轻量包：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency status --target "$TARGET" --output-root "$RESULT_ROOT"
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency assemble --target "$TARGET" --output-root "$RESULT_ROOT" --output "$RESULT_ROOT/study_report.json"
PYTHONPATH=src python -m se.analysis.subject_vm_communication_c8d_role_free_lineage_frequency --study-report "$RESULT_ROOT/study_report.json" --target "$TARGET" --output "$RESULT_ROOT/assessment.json" --summary-output "$RESULT_ROOT/summary.md"
PYTHONPATH=src python -m se.experiments.subject_vm_communication_c8d_role_free_lineage_frequency pack-final --target "$TARGET" --output-root "$RESULT_ROOT" --output "$RESULT_ROOT/../d1z_subject_vm_communication_c8d_independent_replication_v1_final.zip"
```

上传最后一个 canonical ZIP 即可。raw branch/checkpoint 目录只作为可选审计材料。原 C8d `15551～15556` 不得混入本复制的 assemble/pass-fail。
