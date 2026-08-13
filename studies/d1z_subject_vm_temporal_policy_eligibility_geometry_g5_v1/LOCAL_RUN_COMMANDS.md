# SG-11G5 local commands

Development only:

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_temporal_policy_eligibility_geometry_g5 \
  --output "$(se-workspace path result)/sg11g5_development" \
  --max-workers 2 \
  --overwrite
```

Formal target / assessment commands are added only after the development implementation and source hash are frozen.

Formal trajectory-matched G4-panel audit:

```bash
TARGET="protocols/targets/subject_vm_temporal_policy_eligibility_geometry_g5_v1.json"
PYTHONPATH=src python -m se.experiments.subject_vm_temporal_policy_eligibility_geometry_g5 \
  --target "$TARGET" \
  --output "$(se-workspace path result)/sg11g5_formal" \
  --max-workers 8 \
  --overwrite

PYTHONPATH=src python -m se.analysis.subject_vm_temporal_policy_eligibility_geometry_g5 \
  --report "$(se-workspace path result)/sg11g5_formal/study_report.json" \
  --target "$TARGET" \
  --output "$(se-workspace path result)/sg11g5_formal/assessment.json"
```
