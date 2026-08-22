# SUBJECT-NN-E1 本地运行命令

开发面板（4 seeds）：

```bash
python studies/d1z_subject_vm_emission_observer_e1_v1/run_development.py \
  --project . \
  --target studies/d1z_subject_vm_emission_observer_e1_v1/target.json \
  --output-root runs/e1_development
```

独立复评：

```bash
python studies/d1z_subject_vm_emission_observer_e1_v1/independent_assessment.py \
  --raw-root runs/e1_development/raw \
  --output runs/e1_development/independent_report.json
```

fresh formal seeds 在 target freeze 前保持未授权。
