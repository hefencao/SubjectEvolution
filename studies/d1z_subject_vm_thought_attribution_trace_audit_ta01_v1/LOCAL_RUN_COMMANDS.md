# TA-01 local audit

```bash
OUT="$(se-workspace path result)/thought_attribution_trace_audit_ta01"
python studies/d1z_subject_vm_thought_attribution_trace_audit_ta01_v1/run_audit_processes.py \
  run --project . --output-root "$OUT" --max-workers 8
```
