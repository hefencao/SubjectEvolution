# SUBJECT-NN-E6-REPEATED-CONSUMPTION-LIFETIME

This is a study-local controlled contract over the existing E6 lifecycle.  It
runs two real `SubjectVMRuntime.activate()` rounds.  Each round emits the
controlled graph operation, passes through ordinary target materialization,
physical `SHARE` settlement and `ObjectiveEvent`, and stages one E6 envelope
for the next activation.

The contract records serial, staged/consumed tick, row, cognition ordinal,
matched index, source event and owner identities.  It captures the support
passed to `execute_activation` separately from the ordinary feedback-plasticity
batch.  The `ordinary_feedback_cut` arm keeps the E6 settlement batch intact
but zeroes only the ordinary feedback content, so a support/lifecycle result is
not mistaken for an E6 learning result.

This study does not add a shared-runtime owner, natural producer, selector,
value/reward, Goal, candidate comparison or lifecycle selection.  It supports
only a repeated structural lifecycle-consumption contract.  Natural lifetime
learning, ordinary-consequence cross-generation selection and catalytic
qualification remain `HOLD`.

Run from the project root after verifying the frozen target:

```bash
PYTHONPATH=src pytest -q \
  studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/test_contract.py
result_root=$(mktemp -d /tmp/se-subject-nn-e6-repeat.XXXXXX)
python studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/run_controlled.py \
  --target studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/target.json \
  --output-root "$result_root"
```

The report root is project-external and is not part of the committed study
artifact.
