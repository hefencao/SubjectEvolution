# Local run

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
