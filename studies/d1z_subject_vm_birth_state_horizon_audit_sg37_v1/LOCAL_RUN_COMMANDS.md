# SG-37 formal horizon audit — direct full rerun

```bash
TARGET="protocols/targets/subject_vm_birth_state_horizon_audit_sg37_v1.json"
OUT="$(se-workspace path result)/subject_vm_birth_state_horizon_audit_sg37_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_birth_state_horizon_audit_sg37 \
  verify-target \
  --target "$TARGET"

python studies/d1z_subject_vm_birth_state_horizon_audit_sg37_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 只是 execution metadata，可按本机 CPU 调整。科学规模固定为 8 seeds × 8 placements × 3 arms = 192 worlds；每 world 跑到 600 tick并记录300/450/600 checkpoint。不要修改target、seed、placement、arm、checkpoint、world/lifecycle/value。

本轮按直接整轮重跑设计，不需要 resume cache。若中断，最简单的做法是再次 `rm -rf "$OUT"` 后重跑整轮。
