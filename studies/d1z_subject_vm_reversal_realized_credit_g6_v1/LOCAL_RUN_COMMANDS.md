```bash
TARGET=protocols/targets/subject_vm_reversal_realized_credit_g6_v1.json
OUT="$(se-workspace path result)/sg11g6_formal"
PYTHONPATH=src python -m se.experiments.subject_vm_reversal_realized_credit_g6 --target "$TARGET" --output "$OUT" --max-workers 8 --overwrite
PYTHONPATH=src python -m se.analysis.subject_vm_reversal_realized_credit_g6 --report "$OUT/study_report.json" --target "$TARGET" --g4-report studies/d1z_subject_vm_value_action_context_generalization_g4_v1/final/sg11g4_study_report.json --output "$OUT/assessment.json"
```
