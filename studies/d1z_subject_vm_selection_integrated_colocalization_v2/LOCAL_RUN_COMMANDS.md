# Local formal commands — execute only after the preregistration commit is clean

The output root and runner log directory must both be absent before launch. Do not pre-create the runner log directory.

```bash
source ~/anaconda3/etc/profile.d/conda.sh
conda activate se
cd /home/unkloser/projects/SubjectEvolution
python studies/d1z_subject_vm_selection_integrated_colocalization_v2/run_panel.py \
  --target studies/d1z_subject_vm_selection_integrated_colocalization_v2/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_integrated_colocalization_v2 \
  --log-dir /tmp/subjectevolution_v0337_execution \
  --max-workers 16
```

Only after the runner reports exactly 32 complete primary arm directories, 32 observation reports, 32 arm manifests and zero partials may the independent assessor be invoked exactly once:

```bash
python studies/d1z_subject_vm_selection_integrated_colocalization_v2/independent_assessment.py \
  --target studies/d1z_subject_vm_selection_integrated_colocalization_v2/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_selection_integrated_colocalization_v2
```

No partial resume, arm rerun, second assessment, seed rescue, horizon extension or outcome-adaptive pair replacement is authorized.
