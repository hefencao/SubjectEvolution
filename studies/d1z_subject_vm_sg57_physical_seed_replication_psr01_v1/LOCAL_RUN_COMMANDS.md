# PSR-01 independent physical-seed replication

```bash
OUT="$(se-workspace path result)/sg57_independent_physical_seed_replication_psr01"
python studies/d1z_subject_vm_sg57_physical_seed_replication_psr01_v1/run_replication_processes.py \
  run --project . --output-root "$OUT" --max-workers 24
```
