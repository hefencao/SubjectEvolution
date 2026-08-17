# PSR-01C exact-equivalent sign-class physical-seed replication

```bash
OUT="$(se-workspace path result)/sg57_sign_class_physical_seed_replication_psr01c"
python studies/d1z_subject_vm_sg57_physical_seed_replication_psr01c_v1/run_replication_processes.py \
  run --project . --output-root "$OUT" --max-workers 12
```
