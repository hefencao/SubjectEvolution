# SUBJECT-NN-E6 neutral argument proposal contract

This is a study-local controlled contract for the unresolved E6 producer seam.
The fixture contains one graph operation row with one `SHARE` Action and two
positive argument ports, plus a supplied stable target sidecar.  The contract
enumerates both arguments structurally, materializes only one proposal at a
time, and sends each proposal through the existing exact E4 binding.

The declared argument-port order is serialization order only.  The contract
does not rank arguments, compare residuals, inspect success, override the
ordinary policy Action, or join rows/ticks.  It does not modify `src/` and does
not claim natural producer exposure, E6 lifetime learning, lifecycle selection,
or catalytic readiness.

Run the focused contract test with:

```bash
PYTHONPATH=src pytest -q \
  studies/d1z_subject_vm_e6_neutral_argument_proposal_v1/test_contract.py
```
