# PRED-OA0 local commands

canonical `target.json` 必须先冻结并复核；fresh panel 只能写入项目外的全新
output root。`--max-workers` 仅是执行元数据，不属于 scientific identity。

```bash
conda run --no-capture-output -n se python studies/d1z_subject_vm_objective_process_assessor_poa0_v1/run_diagnostic.py \
  --output /tmp/pred_oa0_diagnostic_report.json \
  --max-workers 4

conda run --no-capture-output -n se python studies/d1z_subject_vm_objective_process_assessor_poa0_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_objective_process_assessor_poa0_v1/target.json \
  --output-root /tmp/pred_oa0_development_live \
  --max-workers 4

conda run --no-capture-output -n se python studies/d1z_subject_vm_objective_process_assessor_poa0_v1/independent_assessment.py \
  --project . \
  --target studies/d1z_subject_vm_objective_process_assessor_poa0_v1/target.json \
  --raw-root /tmp/pred_oa0_development_live/raw \
  --output /tmp/pred_oa0_development_live/independent_assessment.json
```

不得复用 diagnostic output root、混用 diagnostic/fresh seeds，或在 fresh source
开始后修改 target、seed、arm、horizon、score 或 gate。
