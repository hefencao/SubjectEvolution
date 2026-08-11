# SG-11R9 本地正式运行

```bash
TARGET="protocols/targets/subject_vm_thought_event_sg11r9_causal_ancestry_manifestation_v1.json"
OUT="$(se-workspace path result)/subject_vm_thought_event_sg11r9_causal_ancestry_manifestation_result.json"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r9_causal_ancestry_manifestation verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r9_causal_ancestry_manifestation run \
  --target "$TARGET" \
  --output "$OUT" \
  --max-workers 8
```
