# Frozen local commands after preregistration commit

Formal runner (single use; output root and runner log directory must both be absent):

```bash
python studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/run_panel.py \
  --target studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/target.json \
  --output-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1 \
  --log-dir /tmp/subjectevolution_v0364_policy_phase_trace_execution \
  --max-workers 16
```

Only after mechanical completeness is exactly 16 final worlds / 0 partial worlds / 16 observation reports / 16 world manifests, invoke the assessor exactly once:

```bash
python studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/independent_assessment.py \
  --target studies/d1z_subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1/target.json \
  --result-root /home/unkloser/projects/SubjectEvolution-results/subject_vm_sampled_policy_cross_owner_policy_phase_trace_v1
```

No resume, rerun, seed substitution, target edit, or reassessment is authorized after formal execution begins.
