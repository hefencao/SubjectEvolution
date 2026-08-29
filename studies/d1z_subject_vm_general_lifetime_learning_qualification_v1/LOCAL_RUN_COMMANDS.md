# Local run commands

Preregistration validation only (does not run simulation):

```bash
source /home/unkloser/anaconda3/etc/profile.d/conda.sh
conda activate se
cd /home/unkloser/projects/SubjectEvolution
pytest -q studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/test_contract.py
```

Formal execution is reserved for the next governed unit. Use a fresh project-external result root and operational log directory:

```bash
python studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/run_panel.py \
  --target studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_general_lifetime_learning_qualification_v1 \
  --log-dir /tmp/subject_vm_general_lifetime_learning_qualification_v1_logs \
  --max-workers 16
```

After and only after runner completeness succeeds:

```bash
python studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_general_lifetime_learning_qualification_v1
```

`--max-workers 0` is also allowed and resolves to at most 16 processes. Worker count is execution metadata only.
