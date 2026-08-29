# Local execution commands (frozen, not executed by v0.290)

Run from the repository root in the `se` Conda environment only after the
preregistration commit is accepted.

```bash
TARGET=studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v1/target.json
RESULT_ROOT="$(se-workspace path result)/subject_vm_e6_learning_substrate_diagnostic_v1"

for SEED in $(seq 95301 95316); do
  python studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v1/run_probe.py \
    --target "$TARGET" --output-root "$RESULT_ROOT" --seed "$SEED" || exit 1
done

python studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v1/run_probe.py \
  --target "$TARGET" --output-root "$RESULT_ROOT" --assess-panel
```

If any `_partial_seed_*` directory appears, stop. Do not delete it, rerun that
seed, extend the seed list, change the 64-tick early window, or assess a partial
panel. Those actions require a new governed contract.
