# Local run

The result root must remain outside the repository.  Build/verify the frozen
target first, then run each seed:

```bash
for SEED in 91901 91902 91903 91904 91905 91906 91907 91908; do
PYTHONPATH=src python studies/d1z_subject_vm_e6_natural_joint_exposure_long_horizon_rerun_v1/run_probe.py \
  --target studies/d1z_subject_vm_e6_natural_joint_exposure_long_horizon_rerun_v1/target.json \
  --output-root <project-external-result-root>/seed_${SEED} \
  --seed ${SEED}
done
```

The report is a recording-only instrumented rerun; it cannot be used as
Exposure-gate closure, E6 learning qualification or catalytic screening.
