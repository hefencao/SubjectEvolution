# SG-11R11 local formal run

```bash
TARGET="protocols/targets/subject_vm_thought_event_sg11r11_selected_locus_causal_write_v1.json"
RESULT="$(se-workspace path result)/subject_vm_thought_event_sg11r11_selected_locus_causal_write_result.json"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r11_selected_locus_causal_write \
  verify-target --target "$TARGET"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_event_sg11r11_selected_locus_causal_write \
  run --target "$TARGET" --output "$RESULT" --max-workers 8
```
