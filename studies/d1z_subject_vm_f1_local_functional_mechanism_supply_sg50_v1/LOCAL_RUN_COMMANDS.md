# SG-50 development — direct full rerun

```bash
OUT="$(se-workspace path result)/subject_vm_f1_local_functional_mechanism_supply_sg50_development"

rm -rf "$OUT"

python studies/d1z_subject_vm_f1_local_functional_mechanism_supply_sg50_v1/run_development_fresh_processes.py \
  --project . \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` is execution-only.  Do not change the two source/trait/ecology seed triplets, eight stable variants/source, identity/zero-content common-garden modes, 128 cycles, exact 8 founders/variant ecology balance, or mutation-free conditional-sorting contract.  The operator requires an empty output directory and never resumes partial evidence.
