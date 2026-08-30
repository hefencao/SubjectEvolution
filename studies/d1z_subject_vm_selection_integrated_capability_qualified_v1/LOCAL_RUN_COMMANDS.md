# Local formal commands — execute only from the clean preregistration commit

The output root and runner log directory must both be absent before launch. Do not pre-create the runner log directory. Controller stdout/stderr should be redirected outside that directory.

```bash
source ~/anaconda3/etc/profile.d/conda.sh
conda activate se
cd /home/unkloser/projects/SubjectEvolution
python studies/d1z_subject_vm_selection_integrated_capability_qualified_v1/run_panel.py \
  --target studies/d1z_subject_vm_selection_integrated_capability_qualified_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_integrated_capability_qualified_v1 \
  --log-dir /tmp/subjectevolution_v0349_execution \
  --max-workers 16
```

Only after the runner reports exactly 32 final arm directories, 32 observation reports, 32 arm manifests and zero partials may the independent raw-only assessor be invoked exactly once:

```bash
python studies/d1z_subject_vm_selection_integrated_capability_qualified_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_selection_integrated_capability_qualified_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_integrated_capability_qualified_v1
```

No partial resume, arm rerun, second assessment, seed rescue, horizon extension, pair rescheduling or outcome-adaptive donor/pair replacement is authorized.
