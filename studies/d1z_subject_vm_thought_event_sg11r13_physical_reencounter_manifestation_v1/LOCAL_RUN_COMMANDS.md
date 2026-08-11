# SG-11R13 local formal run

```bash
TARGET="protocols/targets/subject_vm_thought_event_sg11r13_physical_reencounter_manifestation_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_subject_vm_thought_event_sg11r13_physical_reencounter_manifestation_v1"
mkdir -p "$RESULT_ROOT"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r13_physical_reencounter_manifestation \
  verify-target --target "$TARGET"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r13_physical_reencounter_manifestation \
  run --target "$TARGET" \
  --output "$RESULT_ROOT/formal_result.json" \
  --max-workers 8

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r13_physical_reencounter_manifestation \
  assess --result "$RESULT_ROOT/formal_result.json" \
  --output "$RESULT_ROOT/formal_assessment.json"
```

并行等价复核可另用 `--max-workers 4` 输出到不同文件，比较时只忽略 `execution.max_workers`。
