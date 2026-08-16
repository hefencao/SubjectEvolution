# SG-50 formal local run

```bash
TARGET="protocols/targets/subject_vm_f1_local_functional_mechanism_supply_sg50_v1.json"
OUT="$(se-workspace path result)/subject_vm_f1_local_functional_mechanism_supply_sg50_formal"

rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.subject_vm_f1_local_functional_mechanism_supply_formal_sg50 \
  verify-target \
  --project . \
  --target "$TARGET"

python studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` is execution-only.  Do not change the eight source/trait/ecology triplets, eight stable variants/source, identity/zero-content modes, 128-cycle common garden or ecology, exact 8 founders/variant ecology balance, or mutation-frozen conditional-sorting contract.  The operator requires an empty output directory and never resumes partial evidence.
