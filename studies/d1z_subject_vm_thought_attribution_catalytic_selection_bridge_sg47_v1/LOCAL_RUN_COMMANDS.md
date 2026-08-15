# SG-47 formal — direct full rerun

```bash
TARGET="protocols/targets/subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1.json"
OUT="$(se-workspace path result)/subject_vm_thought_attribution_catalytic_selection_bridge_sg47_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_thought_attribution_catalytic_selection_bridge_formal_sg47 \
  verify-target \
  --project . \
  --target "$TARGET"

python studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` is execution-only and may be adjusted for the local machine. Do not modify the target, seeds, 512-founder scale, 1024-cycle horizon, experience density, Thought modes, shared-world pairing or selection gate. Run the whole frozen panel directly; no resume cache is required.

Upload the full `$OUT` after all 16 worlds complete.
