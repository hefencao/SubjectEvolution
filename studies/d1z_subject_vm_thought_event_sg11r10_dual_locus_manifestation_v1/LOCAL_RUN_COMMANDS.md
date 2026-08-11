# SG-11R10 local formal run

```bash
TARGET="protocols/targets/subject_vm_thought_event_sg11r10_dual_locus_manifestation_v1.json"
RESULT="$(se-workspace path result)/subject_vm_thought_event_sg11r10_dual_locus_manifestation_result.json"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r10_dual_locus_manifestation \
  verify-target --target "$TARGET"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r10_dual_locus_manifestation \
  run --target "$TARGET" --output "$RESULT" --max-workers 8
```
