# Local execution commands (frozen, not executed by v0.293)

Run from the repository root in the `se` Conda environment only after the
preregistration commit is accepted and the target verifies exactly.

```bash
TARGET=studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/target.json
RESULT_ROOT="$(se-workspace path result)/subject_vm_e6_learning_substrate_diagnostic_v2"

for SEED in $(seq 95401 95416); do
  python studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/run_probe.py \
    --target "$TARGET" --output-root "$RESULT_ROOT" --seed "$SEED" || exit 1
done

python studies/d1z_subject_vm_e6_learning_substrate_diagnostic_v2/run_probe.py \
  --target "$TARGET" --output-root "$RESULT_ROOT" --assess-panel
```

If any `_partial_seed_*` directory appears, stop. Do not delete it, resume or
rerun that seed, extend the seed list, change the 64-tick early window, or assess
a partial panel. Never use `94001..94016` or `95301..95316` under this target.
Those actions require another governed contract.
