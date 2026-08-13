```bash
PYTHONPATH=src python -m se.experiments.subject_vm_heritable_value_interpretation_g1 \
  --config configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json \
  --output "$(se-workspace path result)/sg11g1_formal" \
  --target protocols/targets/subject_vm_heritable_value_interpretation_g1_v1.json \
  --max-workers 4 --overwrite

PYTHONPATH=src python -m se.analysis.subject_vm_heritable_value_interpretation_g1 \
  --target protocols/targets/subject_vm_heritable_value_interpretation_g1_v1.json \
  --study "$(se-workspace path result)/sg11g1_formal/study_report.json" \
  --output "$(se-workspace path result)/sg11g1_assessment.json"
```
