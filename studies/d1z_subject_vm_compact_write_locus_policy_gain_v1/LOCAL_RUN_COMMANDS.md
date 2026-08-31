# Local formal commands

Run only after the frozen preregistration commit, from absent result/log roots, with outer full-FD detach.

```bash
python studies/d1z_subject_vm_compact_write_locus_policy_gain_v1/run_panel.py \
  --target studies/d1z_subject_vm_compact_write_locus_policy_gain_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_compact_write_locus_policy_gain_v1 \
  --log-dir /home/unkloser/projects/SubjectEvolution-results/subject_vm_compact_write_locus_policy_gain_v1_logs \
  --max-workers 16
```

After 16/16 final mechanical completeness, run `independent_assessment.py` exactly once. No resume, rerun, horizon extension, seed addition, or parameter tuning is allowed.
