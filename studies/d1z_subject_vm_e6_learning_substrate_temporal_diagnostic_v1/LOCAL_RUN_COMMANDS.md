# Local execution commands (frozen, not executed by v0.296)

Run from repository root in Conda environment `se` only after the preregistration commit is accepted and target verification succeeds exactly.

```bash
TARGET=studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/target.json
RESULT_ROOT="$(se-workspace path result)/subject_vm_e6_learning_substrate_temporal_diagnostic_v1"
EXEC_LOG_ROOT=/tmp/subjectevolution_temporal_diagnostic_v1_execution

python studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/run_panel.py \
  --target "$TARGET" --output-root "$RESULT_ROOT" \
  --log-dir "$EXEC_LOG_ROOT" --max-workers 16

python studies/d1z_subject_vm_e6_learning_substrate_temporal_diagnostic_v1/run_probe.py \
  --target "$TARGET" --output-root "$RESULT_ROOT" --assess-panel
```

`--max-workers 0` is also frozen as auto=`min(16, os.cpu_count() or 1, 16 seeds)`; `16` is the explicit cap. The requested/resolved worker count is execution metadata only and is not scientific identity.

The panel runner launches each seed in an independent Python subprocess. On the first child failure it terminates active children and preserves all partial artifacts. Any `_partial_seed_*` permanently halts this target: do not delete, resume, rerun, extend seeds, change horizon/predicate, or assess. The runner never auto-assesses; the second command is legal only after 16 final pairs / 32 arm reports / zero partials.

Never use 940xx, 953xx or 954xx under this target. Never add a narrow neural path, hard-coded target/action/argument/window, oracle route, or second solver to make this diagnostic pass.
